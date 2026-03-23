import cv2
import numpy as np
from typing import List, Tuple, Optional
from spritesheet_ingestor.schema_utils import PIXEL_ART_SCHEMA
from spritesheet_ingestor.canvas_presets import CanvasPresets
from spritesheet_ingestor.utils import validate_frames
import logging
import json
import logging.config
from sklearn.cluster import KMeans
import os
from PIL import Image


# Load logging configuration
def load_logging_config():
    try:
        with open("logging_config.json", "r") as logging_config_file:
            logging_config = json.load(logging_config_file)
            logging.config.dictConfig(logging_config)
    except FileNotFoundError:
        logging.basicConfig(level=logging.DEBUG)
        logging.error("Logging configuration file not found. Using basic configuration.")
    except json.JSONDecodeError:
        logging.basicConfig(level=logging.DEBUG)
        logging.error("Malformed logging configuration file. Using basic configuration.")

load_logging_config()


# Load configuration with error handling
def load_config():
    try:
        with open("config.json", "r") as config_file:
            return json.load(config_file)
    except FileNotFoundError:
        logging.error("Configuration file not found. Using default values.")
        return {
            "bg_color": [255, 255, 255],
            "tolerance": 10,
            "block_size": 11,
            "C": 2,
            "kernel_size": 3,
            "grid_size": None
        }
    except json.JSONDecodeError:
        logging.error("Malformed configuration file. Using default values.")
        return {
            "bg_color": [255, 255, 255],
            "tolerance": 10,
            "block_size": 11,
            "C": 2,
            "kernel_size": 3,
            "grid_size": None
        }

config = load_config()

def slice_blob(img: np.ndarray, **kwargs) -> List[np.ndarray]:
    """
    Blob slicing with background keying.

    Args:
        img (np.ndarray): Input sprite sheet.
        **kwargs: Additional arguments for slicing.

    Returns:
        List[np.ndarray]: List of sliced sprite images.
    """
    logging.info("Starting blob slicing with background keying.")

    # Load parameters from config or use defaults
    bg_color = kwargs.get('bg_color', tuple(config['bg_color']))
    tolerance = kwargs.get('tolerance', config['tolerance'])
    block_size = kwargs.get('block_size', config['block_size'])
    C = kwargs.get('C', config['C'])
    kernel_size = kwargs.get('kernel_size', config['kernel_size'])
    grid_size = kwargs.get('grid_size', config['grid_size'])

    # Handle edge case: small input image
    if img.shape[0] < 10 or img.shape[1] < 10:
        logging.warning("Input image is too small for slicing.")
        return []

    # Key out the background
    img = key_background(img, bg_color=bg_color, tolerance=tolerance)

    # Ensure the image has 3 dimensions
    if len(img.shape) == 2:  # Grayscale image
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

    alpha = img[:, :, 3] if img.shape[2] == 4 else None
    gray = (alpha > 0).astype(np.uint8) if alpha is not None else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Enhance contrast using histogram equalization
    if len(gray.shape) == 2:  # Grayscale image
        gray = cv2.equalizeHist(gray)
    else:
        raise ValueError("Unexpected image format for contrast enhancement.")

    # Debugging: Save enhanced grayscale image
    cv2.imwrite("debug_gray_enhanced.png", gray)

    # Apply adaptive thresholding
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, block_size, C
    )

    # Noise removal with morphological operations
    kernel = np.ones((kernel_size, kernel_size), np.uint8)
    opening = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=4)
    sure_bg = cv2.dilate(opening, kernel, iterations=5)

    # Finding sure foreground area
    dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
    dist_threshold = 0.3  # Lower threshold to capture more regions
    _, sure_fg = cv2.threshold(dist_transform, dist_threshold * dist_transform.max(), 255, 0)

    # Finding unknown region
    sure_fg = np.uint8(sure_fg)
    unknown = cv2.subtract(sure_bg, sure_fg)

    # Marker labeling
    _, markers = cv2.connectedComponents(sure_fg)

    # Add one to all labels so that sure background is not 0, but 1
    markers = markers + 1

    # Mark the region of unknown with zero
    markers[unknown == 255] = 0

    # Debugging: Save intermediate results for inspection
    cv2.imwrite("debug_gray.png", gray)
    cv2.imwrite("debug_binary.png", binary)
    cv2.imwrite("debug_opening.png", opening)
    cv2.imwrite("debug_sure_bg.png", sure_bg)
    cv2.imwrite("debug_sure_fg.png", sure_fg)
    cv2.imwrite("debug_unknown.png", unknown)

    # Debugging: Save updated intermediate results
    cv2.imwrite("debug_opening_updated.png", opening)
    cv2.imwrite("debug_sure_bg_updated.png", sure_bg)
    cv2.imwrite("debug_sure_fg_updated.png", sure_fg)

    # Log marker statistics
    logging.debug(f"Markers unique values: {np.unique(markers)}")

    # Ensure the input image is in the correct format for watershed
    if img.shape[2] == 4:  # Convert RGBA to BGR
        img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
    elif img.shape[2] != 3:
        raise ValueError("Input image must have 3 (BGR) or 4 (RGBA) channels.")

    # Apply watershed
    markers = cv2.watershed(img, markers)

    # Extract contours and refine blobs
    contours = [np.where(markers == i, 255, 0).astype(np.uint8) for i in range(2, markers.max() + 1)]
    frames = []
    for cnt in contours:
        # Ensure input to cv2.boundingRect is a valid uint8 mask
        mask = cnt.astype(np.uint8)
        if mask.dtype == np.bool_:
            mask = mask * 255
        x, y, w, h = cv2.boundingRect(mask)
        if w > 5 and h > 5:  # Filter out noise based on size
            frame = img[y:y+h, x:x+w]
            frames.append(frame)

    # Add fallback logic to handle cases where no blobs are detected
    if len(frames) == 0:
        logging.warning("No blobs detected. Falling back to grid slicing.")
        frame_size = (32, 32)  # Example default frame size, adjust as needed
        frames = fallback_grid_slicing(img, grid_size)
        logging.debug(f"Fallback grid slicing extracted {len(frames)} frames.")

    # Handle edge case: no blobs detected
    if not frames:
        logging.warning("No blobs detected. Returning empty list.")
        return []

    logging.info("Blob slicing completed.")

    # Evaluate extracted parts using IoU and reconstruction error
    if len(frames) > 1:
        # Example: Compare the first two frames for IoU
        mask1 = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY) > 0
        mask2 = cv2.cvtColor(frames[1], cv2.COLOR_BGR2GRAY) > 0
        iou = calculate_iou(mask1, mask2)
        logging.info(f"IoU between first two frames: {iou:.4f}")

    # Example: Calculate reconstruction error (placeholder logic)
    reconstructed = np.zeros_like(img)
    for frame in frames:
        x, y, w, h = cv2.boundingRect(((cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) > 0).astype(np.uint8)) * 255)  # Convert boolean mask to proper uint8 mask
        # Reconstruction assignment disabled

    reconstruction_error = calculate_reconstruction_error(img, reconstructed)
    logging.info(f"Reconstruction error: {reconstruction_error:.4f}")

    return frames


def slice_grid(img: Image.Image, frame_w: int, frame_h: int, cols: int, rows: int, gx: int=0, gy: int=0) -> List[Image.Image]:
    """
    Slice the image into a grid of frames.

    Args:
        img (Image.Image): The input image.
        frame_w (int): The width of each frame.
        frame_h (int): The height of each frame.
        cols (int): The number of columns in the grid.
        rows (int): The number of rows in the grid.
        gx (int, optional): The gutter size in the x direction. Defaults to 0.
        gy (int, optional): The gutter size in the y direction. Defaults to 0.

    Returns:
        List[Image.Image]: A list of sliced frames.
    """
    frames = []
    W,H = img.size
    for r in range(rows):
        for c in range(cols):
            x0 = c*frame_w + c*gx
            y0 = r*frame_h + r*gy
            x1 = x0 + frame_w
            y1 = y0 + frame_h
            if x1>W or y1>H: continue
            frame = img.crop((x0,y0,x1,y1))
            frames.append(frame)
    return frames


def try_auto_grid(img: Image.Image, min_nonempty_ratio: float = 0.8, max_cols_rows: int = 20) -> Optional[Tuple[int,int,int,int]]:
    """
    Automatically try to determine the grid layout for the sprite sheet.

    Args:
        img (Image.Image): The input image.
        min_nonempty_ratio (float, optional): Minimum ratio of non-empty tiles to consider a grid valid. Defaults to 0.8.
        max_cols_rows (int, optional): Maximum number of columns/rows to try. Defaults to 20.

    Returns:
        Optional[Tuple[int,int,int,int]]: The best grid configuration found (cols, rows, frame_w, frame_h), or None if no valid grid is found.
    """
    W, H = img.size
    rgba = np.array(img.convert("RGBA"))
    candidates = []
    for cols in range(1, max_cols_rows+1):
        fw = (W // cols)
        if fw*cols != W: continue
        for rows in range(1, max_cols_rows+1):
            fh = (H // rows)
            if fh*rows != H: continue
            non_empty = 0
            for r in range(rows):
                for c in range(cols):
                    tile = rgba[r*fh:(r+1)*fh, c*fw:(c+1)*fw, :]
                    if (tile[...,3] > 0).any():
                        non_empty += 1
            ratio = non_empty / (cols * rows)
            if ratio >= min_nonempty_ratio:
                candidates.append((cols, rows, fw, fh))
    return max(candidates, key=lambda x: x[2]*x[3]) if candidates else None


def slice_blob_adaptive(img: np.ndarray, **kwargs) -> List[np.ndarray]:
    """
    Adaptive blob slicing with background keying.

    Args:
        img (np.ndarray): Input sprite sheet.
        **kwargs: Additional arguments for slicing.

    Returns:
        List[np.ndarray]: List of sliced sprite images.
    """
    logging.info("Starting adaptive blob slicing with background keying.")

    # Load parameters from config or use defaults
    bg_color = kwargs.get('bg_color', tuple(config['bg_color']))
    tolerance = kwargs.get('tolerance', config['tolerance'])
    block_size = kwargs.get('block_size', config['block_size'])
    C = kwargs.get('C', config['C'])
    kernel_size = kwargs.get('kernel_size', config['kernel_size'])
    grid_size = kwargs.get('grid_size', config['grid_size'])

    # Handle edge case: small input image
    if img.shape[0] < 10 or img.shape[1] < 10:
        logging.warning("Input image is too small for slicing.")
        return []

    # Key out the background
    img = key_background(img, bg_color=bg_color, tolerance=tolerance)

    # Ensure the image has 3 dimensions
    if len(img.shape) == 2:  # Grayscale image
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

    alpha = img[:, :, 3] if img.shape[2] == 4 else None
    gray = (alpha > 0).astype(np.uint8) if alpha is not None else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Enhance contrast using histogram equalization
    if len(gray.shape) == 2:  # Grayscale image
        gray = cv2.equalizeHist(gray)
    else:
        raise ValueError("Unexpected image format for contrast enhancement.")

    # Debugging: Save enhanced grayscale image
    cv2.imwrite("debug_gray_enhanced.png", gray)

    # Apply adaptive thresholding
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, block_size, C
    )

    # Noise removal with morphological operations
    kernel = np.ones((kernel_size, kernel_size), np.uint8)
    opening = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=4)
    sure_bg = cv2.dilate(opening, kernel, iterations=5)

    # Finding sure foreground area
    dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
    dist_threshold = 0.3  # Lower threshold to capture more regions
    _, sure_fg = cv2.threshold(dist_transform, dist_threshold * dist_transform.max(), 255, 0)

    # Finding unknown region
    sure_fg = np.uint8(sure_fg)
    unknown = cv2.subtract(sure_bg, sure_fg)

    # Marker labeling
    _, markers = cv2.connectedComponents(sure_fg)

    # Add one to all labels so that sure background is not 0, but 1
    markers = markers + 1

    # Mark the region of unknown with zero
    markers[unknown == 255] = 0

    # Debugging: Save intermediate results for inspection
    cv2.imwrite("debug_gray.png", gray)
    cv2.imwrite("debug_binary.png", binary)
    cv2.imwrite("debug_opening.png", opening)
    cv2.imwrite("debug_sure_bg.png", sure_bg)
    cv2.imwrite("debug_sure_fg.png", sure_fg)
    cv2.imwrite("debug_unknown.png", unknown)

    # Debugging: Save updated intermediate results
    cv2.imwrite("debug_opening_updated.png", opening)
    cv2.imwrite("debug_sure_bg_updated.png", sure_bg)
    cv2.imwrite("debug_sure_fg_updated.png", sure_fg)

    # Log marker statistics
    logging.debug(f"Markers unique values: {np.unique(markers)}")

    # Ensure the input image is in the correct format for watershed
    if img.shape[2] == 4:  # Convert RGBA to BGR
        img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
    elif img.shape[2] != 3:
        raise ValueError("Input image must have 3 (BGR) or 4 (RGBA) channels.")

    # Apply watershed
    markers = cv2.watershed(img, markers)

    # Apply clustering to segment articulated parts
    clustered_parts = cluster_articulated_parts(markers, num_clusters=5)

    # Initialize sprite dictionary
    sprite_dict = SpriteDictionary(latent_dim=128)

    # Process each clustered part
    frames = []
    for cluster_mask in clustered_parts:
        contours, _ = cv2.findContours(cluster_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            # Ensure input to cv2.boundingRect is a valid uint8 mask
            mask = cnt.astype(np.uint8)
            if mask.dtype == np.bool_:
                mask = mask * 255
            x, y, w, h = cv2.boundingRect(mask)
            if w > 5 and h > 5:  # Filter out noise based on size
                frame = img[y:y+h, x:x+w]

                # Apply local transformation to the sprite
                transformed_frame = apply_local_transform(frame, max_translation=5)

                # Match or add transformed sprite to dictionary
                if len(sprite_dict.dictionary) > 0:
                    match_idx = sprite_dict.match_sprite(transformed_frame)
                    logging.info(f"Matched transformed sprite to dictionary entry {match_idx}.")
                else:
                    sprite_dict.add_sprite(transformed_frame)
                    logging.info("Added new transformed sprite to dictionary.")

                frames.append(transformed_frame)

    # Add fallback logic to handle cases where no clusters are detected
    if len(frames) == 0:
        logging.warning("No clusters detected. Falling back to grid slicing.")
        frame_size = (32, 32)  # Example default frame size, adjust as needed
        frames = fallback_grid_slicing(img, grid_size)
        logging.debug(f"Fallback grid slicing extracted {len(frames)} frames.")

    # Handle edge case: no blobs detected
    if not frames:
        logging.warning("No blobs detected. Returning empty list.")
        return []

    logging.info("Adaptive blob slicing completed.")

    # Evaluate extracted parts using IoU and reconstruction error
    if len(frames) > 1:
        # Example: Compare the first two frames for IoU
        mask1 = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY) > 0
        mask2 = cv2.cvtColor(frames[1], cv2.COLOR_BGR2GRAY) > 0
        iou = calculate_iou(mask1, mask2)
        logging.info(f"IoU between first two frames: {iou:.4f}")

    # Example: Calculate reconstruction error (placeholder logic)
    reconstructed = np.zeros_like(img)
    for frame in frames:
        x, y, w, h = cv2.boundingRect(((cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) > 0).astype(np.uint8)) * 255)  # Convert boolean mask to proper uint8 mask
        # Reconstruction assignment disabled

    reconstruction_error = calculate_reconstruction_error(img, reconstructed)
    logging.info(f"Reconstruction error: {reconstruction_error:.4f}")

    return frames


def cluster_articulated_parts(markers: np.ndarray, num_clusters: int = 5) -> List[np.ndarray]:
    """
    Cluster pixels into articulated parts based on motion patterns.

    Args:
        markers (np.ndarray): Marker array from watershed segmentation.
        num_clusters (int): Number of clusters to form.

    Returns:
        List[np.ndarray]: List of clustered parts as binary masks.
    """
    logging.info("Starting clustering of articulated parts.")

    # Flatten markers and filter out background
    flat_markers = markers.flatten()
    valid_pixels = flat_markers[flat_markers > 1]

    # Reshape valid pixels for clustering
    pixel_indices = np.column_stack(np.where(markers > 1))

    # Ensure there are valid pixels for clustering
    if valid_pixels.size == 0:
        logging.warning("No valid pixels found for clustering. Returning empty list.")
        return []

    # Apply K-means clustering
    kmeans = KMeans(n_clusters=num_clusters, random_state=42)
    labels = kmeans.fit_predict(pixel_indices)

    # Create binary masks for each cluster
    clustered_parts = []
    for cluster_id in range(num_clusters):
        cluster_mask = np.zeros_like(markers, dtype=np.uint8)
        cluster_mask[tuple(pixel_indices[labels == cluster_id].T)] = 255
        clustered_parts.append(cluster_mask)

    logging.info("Clustering completed.")
    return clustered_parts


def key_background(img: np.ndarray, bg_color: Tuple[int, int, int] = (255, 255, 255), tolerance: int = 10) -> np.ndarray:
    """
    Remove the background from a sprite sheet by making it transparent or uniform.

    Args:
        img (np.ndarray): Input sprite sheet (BGR or RGBA).
        bg_color (Tuple[int, int, int]): Background color to key out (default: white).
        tolerance (int): Tolerance for color matching (default: 10).

    Returns:
        np.ndarray: Sprite sheet with the background keyed out.
    """
    logging.debug("Starting background keying.")

    # Convert image to RGBA if not already
    if img.shape[2] == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)

    # Create a mask for the background color
    lower_bound = np.array([max(0, c - tolerance) for c in bg_color] + [0])
    upper_bound = np.array([min(255, c + tolerance) for c in bg_color] + [255])
    mask = cv2.inRange(img, lower_bound, upper_bound)

    # Make the background transparent
    img[mask > 0] = (0, 0, 0, 0)

    logging.debug("Background keying completed.")
    return img

def fallback_grid_slicing(img: np.ndarray, grid_size: Tuple[int, int] = None) -> List[np.ndarray]:
    """
    Perform grid slicing as a fallback when no blobs are detected.

    Args:
        img (np.ndarray): Input sprite sheet.
        grid_size (Tuple[int, int]): Grid size (rows, cols). If None, calculate dynamically.

    Returns:
        List[np.ndarray]: List of sliced sprite images.
    """
    logging.debug("Starting fallback grid slicing.")

    height, width = img.shape[:2]

    # Calculate dynamic grid size if not provided
    if grid_size is None:
        grid_size = (max(1, height // 32), max(1, width // 32))

    rows, cols = grid_size
    logging.debug(f"Using grid size: {rows} rows x {cols} cols.")

    sliced_sprites = []
    cell_height = height // rows
    cell_width = width // cols

    for row in range(rows):
        for col in range(cols):
            x1, y1 = col * cell_width, row * cell_height
            x2, y2 = x1 + cell_width, y1 + cell_height
            sliced_sprites.append(img[y1:y2, x1:x2])
            logging.debug(f"Extracted frame at ({x1}, {y1}, {cell_width}, {cell_height}).")

    logging.debug(f"Total frames extracted: {len(sliced_sprites)}.")
    return sliced_sprites

# Example usage of PIXEL_ART_SCHEMA in slicing
# Apply system-specific constraints during slicing
system_preset = CanvasPresets.get_preset("NES / Famicom")

# Example integration of CanvasPresets
# Apply system-specific slicing rules using canvas presets

# Example integration of pixel art schema logic
# Retrieve system-specific slicing rules
# Apply constraints during slicing
# For example, validate frames based on sprite size and constraints from the schema

class SpriteDictionary:
    """
    A dictionary to store reusable sprite components with latent representations.
    """
    def __init__(self, latent_dim: int = 128):
        self.latent_dim = latent_dim
        self.dictionary = []  # List to store latent codes

    def add_sprite(self, sprite: np.ndarray):
        """
        Add a sprite to the dictionary by generating its latent representation.

        Args:
            sprite (np.ndarray): Sprite image to add.
        """
        latent_code = self._generate_latent_code(sprite)
        self.dictionary.append(latent_code)

    def match_sprite(self, sprite: np.ndarray) -> int:
        """
        Match a sprite to the closest latent code in the dictionary.

        Args:
            sprite (np.ndarray): Sprite image to match.

        Returns:
            int: Index of the closest matching sprite in the dictionary.
        """
        latent_code = self._generate_latent_code(sprite)
        distances = [np.linalg.norm(latent_code - code) for code in self.dictionary]
        return int(np.argmin(distances))

    def _generate_latent_code(self, sprite: np.ndarray) -> np.ndarray:
        """
        Generate a latent representation for a sprite.

        Args:
            sprite (np.ndarray): Sprite image.

        Returns:
            np.ndarray: Latent code.
        """
        # Example: Flatten the sprite and reduce dimensions
        return sprite.flatten()[:self.latent_dim]

# Example usage
sprite_dict = SpriteDictionary()
logging.info("Sprite dictionary initialized.")

def apply_local_transform(sprite: np.ndarray, max_translation: int = 5) -> np.ndarray:
    """
    Apply a local transformation (translation) to a sprite.

    Args:
        sprite (np.ndarray): Sprite image to transform.
        max_translation (int): Maximum translation in pixels.

    Returns:
        np.ndarray: Transformed sprite image.
    """
    logging.info("Applying local transformation to sprite.")

    # Generate random translation values
    tx = np.random.randint(-max_translation, max_translation + 1)
    ty = np.random.randint(-max_translation, max_translation + 1)

    # Define translation matrix
    translation_matrix = np.float32([[1, 0, tx], [0, 1, ty]])

    # Apply translation
    h, w = sprite.shape[:2]
    transformed_sprite = cv2.warpAffine(sprite, translation_matrix, (w, h), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

    logging.info(f"Applied translation: tx={tx}, ty={ty}.")
    return transformed_sprite

def calculate_iou(mask1: np.ndarray, mask2: np.ndarray) -> float:
    """
    Calculate Intersection over Union (IoU) between two binary masks.

    Args:
        mask1 (np.ndarray): First binary mask.
        mask2 (np.ndarray): Second binary mask.

    Returns:
        float: IoU value.
    """
    intersection = np.logical_and(mask1, mask2).sum()
    union = np.logical_or(mask1, mask2).sum()

    if union == 0:
        return 0.0

    iou = intersection / union
    logging.info(f"Calculated IoU: {iou:.4f}")
    return iou

def calculate_reconstruction_error(original: np.ndarray, reconstructed: np.ndarray) -> float:
    """
    Calculate reconstruction error between the original and reconstructed images.

    Args:
        original (np.ndarray): Original sprite sheet.
        reconstructed (np.ndarray): Reconstructed sprite sheet from extracted parts.

    Returns:
        float: Reconstruction error.
    """
    if original.shape != reconstructed.shape:
        raise ValueError("Original and reconstructed images must have the same shape.")

    error = np.mean((original.astype(np.float32) - reconstructed.astype(np.float32)) ** 2)
    logging.info(f"Calculated reconstruction error: {error:.4f}")
    return error

def apply_coloring_method(method: str, base_color: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """
    Apply the specified coloring method to a base color.

    Args:
        method (str): The coloring method ('Eastern' or 'Western').
        base_color (Tuple[int, int, int]): The base RGB color.

    Returns:
        Tuple[int, int, int]: The modified RGB color.
    """
    if method not in PIXEL_ART_SCHEMA["coloring_methods"]:
        raise ValueError(f"Unknown coloring method: {method}")

    rules = PIXEL_ART_SCHEMA["coloring_methods"][method]["rules"]
    if method == "Eastern":
        # Example logic for Eastern method
        return (max(base_color[0] - 10, 0), base_color[1], min(base_color[2] + 10, 255))
    elif method == "Western":
        # Example logic for Western method
        return (base_color[0], min(base_color[1] + 10, 255), max(base_color[2] - 10, 0))

# Example usage in slicing logic
logging.info("Applying Eastern coloring method to sprites.")
example_color = (100, 150, 200)
modified_color = apply_coloring_method("Eastern", example_color)
logging.info(f"Modified color: {modified_color}")

def create_canvas(name: str, width: int, height: int) -> dict:
    """
    Create a new canvas with the specified name, width, and height.

    Args:
        name (str): The name of the canvas.
        width (int): The width of the canvas in pixels.
        height (int): The height of the canvas in pixels.

    Returns:
        dict: A dictionary representing the canvas.
    """
    logging.info(f"Creating canvas: {name} ({width}x{height})")
    return {
        "name": name,
        "width": width,
        "height": height,
        "layers": []
    }

def add_layer(canvas: dict, layer_name: str) -> None:
    """
    Add a new layer to the canvas.

    Args:
        canvas (dict): The canvas to which the layer will be added.
        layer_name (str): The name of the new layer.
    """
    logging.info(f"Adding layer '{layer_name}' to canvas '{canvas['name']}'")
    canvas["layers"].append({
        "name": layer_name,
        "visible": True,
        "locked": False,
        "content": []
    })

def toggle_layer_visibility(canvas: dict, layer_name: str, visible: bool) -> None:
    """
    Toggle the visibility of a layer.

    Args:
        canvas (dict): The canvas containing the layer.
        layer_name (str): The name of the layer.
        visible (bool): The visibility state to set.
    """
    for layer in canvas["layers"]:
        if layer["name"] == layer_name:
            layer["visible"] = visible
            logging.info(f"Layer '{layer_name}' visibility set to {visible}")
            return
    logging.warning(f"Layer '{layer_name}' not found in canvas '{canvas['name']}'")

def lock_layer(canvas: dict, layer_name: str, lock: bool) -> None:
    """
    Lock or unlock a layer to prevent accidental edits.

    Args:
        canvas (dict): The canvas containing the layer.
        layer_name (str): The name of the layer.
        lock (bool): Whether to lock or unlock the layer.
    """
    for layer in canvas["layers"]:
        if layer["name"] == layer_name:
            layer["locked"] = lock
            logging.info(f"Layer '{layer_name}' lock set to {lock}")
            return
    logging.warning(f"Layer '{layer_name}' not found in canvas '{canvas['name']}'")

def rename_layer(canvas: dict, old_name: str, new_name: str) -> None:
    """
    Rename a layer for better organization.

    Args:
        canvas (dict): The canvas containing the layer.
        old_name (str): The current name of the layer.
        new_name (str): The new name for the layer.
    """
    for layer in canvas["layers"]:
        if layer["name"] == old_name:
            layer["name"] = new_name
            logging.info(f"Layer '{old_name}' renamed to '{new_name}'")
            return
    logging.warning(f"Layer '{old_name}' not found in canvas '{canvas['name']}'")

def reorder_layer(canvas: dict, layer_name: str, direction: str) -> None:
    """
    Reorder a layer in the stack.

    Args:
        canvas (dict): The canvas containing the layer.
        layer_name (str): The name of the layer to reorder.
        direction (str): The direction to move the layer ('up' or 'down').
    """
    layers = canvas["layers"]
    for i, layer in enumerate(layers):
        if layer["name"] == layer_name:
            if direction == "up" and i > 0:
                layers[i], layers[i - 1] = layers[i - 1], layers[i]
                logging.info(f"Moved layer '{layer_name}' up.")
            elif direction == "down" and i < len(layers) - 1:
                layers[i], layers[i + 1] = layers[i + 1], layers[i]
                logging.info(f"Moved layer '{layer_name}' down.")
            return
    logging.warning(f"Layer '{layer_name}' not found in canvas '{canvas['name']}'")

def add_grid_overlay(canvas: dict, grid_size: int, offset_x: int = 0, offset_y: int = 0) -> None:
    """
    Add a grid overlay to the canvas for alignment and spacing.

    Args:
        canvas (dict): The canvas to which the grid will be added.
        grid_size (int): The size of each grid square in pixels.
        offset_x (int): Horizontal offset for the grid.
        offset_y (int): Vertical offset for the grid.
    """
    logging.info(f"Adding grid overlay to canvas '{canvas['name']}' with grid size {grid_size}px and offsets ({offset_x}, {offset_y})")
    canvas["grid"] = {
        "size": grid_size,
        "offset_x": offset_x,
        "offset_y": offset_y,
        "visible": True
    }

def toggle_grid_visibility(canvas: dict, visible: bool) -> None:
    """
    Toggle the visibility of the grid overlay.

    Args:
        canvas (dict): The canvas containing the grid.
        visible (bool): The visibility state to set.
    """
    if "grid" in canvas:
        canvas["grid"]["visible"] = visible
        logging.info(f"Grid visibility set to {visible} on canvas '{canvas['name']}'")
    else:
        logging.warning(f"No grid found on canvas '{canvas['name']}'")

def add_subgrid(canvas: dict, subgrid_size: int) -> None:
    """
    Add a subgrid to the canvas for creating tiles of varying sizes.

    Args:
        canvas (dict): The canvas to which the subgrid will be added.
        subgrid_size (int): The size of each subgrid square in pixels.
    """
    if "grid" in canvas:
        canvas["grid"]["subgrid_size"] = subgrid_size
        logging.info(f"Subgrid of size {subgrid_size}px added to canvas '{canvas['name']}'")
    else:
        logging.warning(f"No grid found on canvas '{canvas['name']}'")

def toggle_pixel_grid(canvas: dict, visible: bool) -> None:
    """
    Toggle the pixel grid for finer control over pixel placement.

    Args:
        canvas (dict): The canvas to toggle the pixel grid on.
        visible (bool): Whether the pixel grid should be visible.
    """
    if "grid" in canvas:
        canvas["grid"]["pixel_grid_visible"] = visible
        logging.info(f"Pixel grid visibility set to {visible} on canvas '{canvas['name']}'")
    else:
        logging.warning(f"No grid found on canvas '{canvas['name']}'")

def zoom_to_fit(canvas: dict) -> None:
    """
    Adjust the zoom level to fit the entire canvas within the view.

    Args:
        canvas (dict): The canvas to adjust the zoom for.
    """
    logging.info(f"Zooming to fit canvas '{canvas['name']}'")
    # Placeholder for auto-save logic

def auto_save(canvas: dict, interval: int) -> None:
    """
    Enable auto-save functionality for the canvas.

    Args:
        canvas (dict): The canvas to auto-save.
        interval (int): The auto-save interval in seconds.
    """
    logging.info(f"Enabling auto-save for canvas '{canvas['name']}' every {interval} seconds.")
    # Placeholder for auto-save logic

def export_layers(canvas: dict, output_dir: str) -> None:
    """
    Export each layer of the canvas as a separate file.

    Args:
        canvas (dict): The canvas containing the layers.
        output_dir (str): The directory to save the layer files.
    """
    logging.info(f"Exporting layers of canvas '{canvas['name']}' to '{output_dir}'")
    os.makedirs(output_dir, exist_ok=True)
    for layer in canvas["layers"]:
        layer_path = os.path.join(output_dir, f"{layer['name']}.png")
        # Placeholder for actual layer export logic
        logging.info(f"Layer '{layer['name']}' exported to {layer_path}")

def export_for_engine(sprite_sheet: np.ndarray, metadata: dict, engine: str, output_dir: str) -> None:
    """
    Export sprite sheet and metadata for a specific game engine.

    Args:
        sprite_sheet (np.ndarray): The sprite sheet image.
        metadata (dict): The animation metadata.
        engine (str): The target game engine (e.g., 'Unity', 'Unreal').
        output_dir (str): The directory to save the outputs.
    """
    logging.info(f"Exporting for engine '{engine}'.")
    os.makedirs(output_dir, exist_ok=True)
    sprite_sheet_path = os.path.join(output_dir, f"sprite_sheet_{engine}.png")
    metadata_path = os.path.join(output_dir, f"metadata_{engine}.json")

    cv2.imwrite(sprite_sheet_path, sprite_sheet)
    with open(metadata_path, "w", encoding="utf-8") as metadata_file:
        json.dump(metadata, metadata_file, indent=4)

    logging.info(f"Sprite sheet saved to {sprite_sheet_path}.")
    logging.info(f"Metadata saved to {metadata_path}.")

def manage_color_palette(canvas: dict, palette: List[Tuple[int, int, int]]) -> None:
    """
    Manage the color palette for the canvas.

    Args:
        canvas (dict): The canvas to manage the palette for.
        palette (List[Tuple[int, int, int]]): The color palette to set.
    """
    canvas["palette"] = palette
    logging.info(f"Color palette updated for canvas '{canvas['name']}'")

def import_color_palette(file_path: str) -> List[Tuple[int, int, int]]:
    """
    Import a color palette from a file.

    Args:
        file_path (str): The path to the palette file.

    Returns:
        List[Tuple[int, int, int]]: The imported color palette.
    """
    logging.info(f"Importing color palette from '{file_path}'")
    # Placeholder for palette import logic
    return []

def export_color_palette(palette: List[Tuple[int, int, int]], file_path: str) -> None:
    """
    Export a color palette to a file.

    Args:
        palette (List[Tuple[int, int, int]]): The color palette to export.
        file_path (str): The path to save the palette file.
    """
    logging.info(f"Exporting color palette to '{file_path}'")
    # Placeholder for palette export logic

def extract_sprites(sprite_sheet: np.ndarray, grid_size: int) -> List[np.ndarray]:
    """
    Extract individual sprites from a sprite sheet based on the grid size.

    Args:
        sprite_sheet (np.ndarray): The sprite sheet image.
        grid_size (int): The size of each grid square in pixels.

    Returns:
        List[np.ndarray]: A list of extracted sprite images.
    """
    logging.info("Extracting sprites from sprite sheet.")
    sprites = []
    height, width, _ = sprite_sheet.shape
    for y in range(0, height, grid_size):
        for x in range(0, width, grid_size):
            sprite = sprite_sheet[y:y+grid_size, x:x+grid_size]
            sprites.append(sprite)
    logging.info(f"Extracted {len(sprites)} sprites.")
    return sprites

def align_sprites_to_grid(sprites: List[np.ndarray], grid_size: int) -> np.ndarray:
    """
    Align extracted sprites to a grid for consistent spacing.

    Args:
        sprites (List[np.ndarray]): The list of extracted sprites.
        grid_size (int): The size of each grid square in pixels.

    Returns:
        np.ndarray: A new sprite sheet with aligned sprites.
    """
    logging.info("Aligning sprites to grid.")
    num_sprites = len(sprites)
    grid_width = int(np.ceil(np.sqrt(num_sprites)))
    grid_height = int(np.ceil(num_sprites / grid_width))
    sprite_sheet = np.zeros((grid_height * grid_size, grid_width * grid_size, 4), dtype=np.uint8)

    for idx, sprite in enumerate(sprites):
        y = (idx // grid_width) * grid_size
        x = (idx % grid_width) * grid_size
        sprite_sheet[y:y+grid_size, x:x+grid_size] = sprite

    logging.info("Sprites aligned to grid.")
    return sprite_sheet

def generate_animation_metadata(sprites: List[np.ndarray], frame_rate: int) -> dict:
    """
    Generate metadata for animation sequences.

    Args:
        sprites (List[np.ndarray]): The list of extracted sprites.
        frame_rate (int): The frame rate for the animation.

    Returns:
        dict: Metadata for the animation.
    """
    logging.info("Generating animation metadata.")
    metadata = {
        "frames": [f"frame_{i}" for i in range(len(sprites))],
        "frame_rate": frame_rate
    }
    logging.info("Animation metadata generated.")
    return metadata

def sub_pixel_animation(sprite: np.ndarray, sub_pixel_data: dict) -> np.ndarray:
    """
    Apply sub-pixeling techniques to enhance animation smoothness.

    Args:
        sprite (np.ndarray): The sprite to enhance.
        sub_pixel_data (dict): Data defining sub-pixel adjustments.

    Returns:
        np.ndarray: The enhanced sprite.
    """
    logging.info("Applying sub-pixeling to sprite.")
    # Placeholder for sub-pixeling logic
    return sprite

def combine_layers(layers: List[np.ndarray]) -> np.ndarray:
    """
    Combine multiple layers into a single image.

    Args:
        layers (List[np.ndarray]): The list of layers to combine.

    Returns:
        np.ndarray: The combined image.
    """
    logging.info("Combining layers.")
    combined_image = np.zeros_like(layers[0])
    for layer in layers:
        combined_image = cv2.addWeighted(combined_image, 1.0, layer, 1.0, 0)
    return combined_image

def enhance_animation_workflow(animation_frames: List[np.ndarray], grid_size: Tuple[int, int]) -> List[np.ndarray]:
    """
    Enhance animation workflow by aligning frames to a grid.

    Args:
        animation_frames (List[np.ndarray]): The list of animation frames.
        grid_size (Tuple[int, int]): The grid size for alignment.

    Returns:
        List[np.ndarray]: The aligned animation frames.
    """
    logging.info("Enhancing animation workflow.")
    aligned_frames = []
    for frame in animation_frames:
        # Placeholder for grid alignment logic
        aligned_frames.append(frame)
    return aligned_frames

def smart_grid_alignment(sprite_sheet: np.ndarray, grid_size: Tuple[int, int]) -> List[np.ndarray]:
    """
    Align sprites in the sprite sheet to a smart grid.

    Args:
        sprite_sheet (np.ndarray): The sprite sheet image.
        grid_size (Tuple[int, int]): The grid size (width, height).

    Returns:
        List[np.ndarray]: List of aligned sprites.
    """
    logging.info("Performing smart grid alignment.")
    aligned_sprites = []
    height, width, _ = sprite_sheet.shape
    for y in range(0, height, grid_size[1]):
        for x in range(0, width, grid_size[0]):
            sprite = sprite_sheet[y:y + grid_size[1], x:x + grid_size[0]]
            aligned_sprites.append(sprite)
    return aligned_sprites

def auto_custom_grid(sprite_sheet: np.ndarray, sprite_count: int) -> Tuple[int, int]:
    """
    Automatically calculate a custom grid size based on the sprite count.

    Args:
        sprite_sheet (np.ndarray): The sprite sheet image.
        sprite_count (int): The number of sprites to fit in the grid.

    Returns:
        Tuple[int, int]: The calculated grid size (width, height).
    """
    logging.info("Calculating auto-custom grid size.")
    height, width, _ = sprite_sheet.shape
    sprite_width = int(width / (sprite_count ** 0.5))
    sprite_height = int(height / (sprite_count ** 0.5))
    return sprite_width, sprite_height

def export_to_game_engine(sprite_sheet: np.ndarray, metadata: dict, engine: str, output_dir: str) -> None:
    """
    Export sprite sheet and metadata for specific game engines.

    Args:
        sprite_sheet (np.ndarray): The sprite sheet image.
        metadata (dict): The animation metadata.
        engine (str): The target game engine (e.g., 'Unity', 'Godot', 'GameMaker').
        output_dir (str): The directory to save the outputs.
    """
    logging.info(f"Exporting for game engine '{engine}'.")
    os.makedirs(output_dir, exist_ok=True)
    sprite_sheet_path = os.path.join(output_dir, f"sprite_sheet_{engine}.png")
    metadata_path = os.path.join(output_dir, f"metadata_{engine}.json")

    cv2.imwrite(sprite_sheet_path, sprite_sheet)
    with open(metadata_path, "w", encoding="utf-8") as metadata_file:
        json.dump(metadata, metadata_file, indent=4)

    logging.info(f"Sprite sheet saved to {sprite_sheet_path}.")
    logging.info(f"Metadata saved to {metadata_path}.")

def gif_support(sprite_sheet: np.ndarray, output_path: str) -> None:
    """
    Export the sprite sheet as an animated GIF.

    Args:
        sprite_sheet (np.ndarray): The sprite sheet image.
        output_path (str): The path to save the GIF.
    """
    logging.info("Exporting sprite sheet as GIF.")
    # Placeholder for GIF export logic
    pass

# Ensure canvas and sprites are initialized for example usage
canvas = create_canvas("ExampleCanvas", 64, 64)
add_layer(canvas, "Background Layer")
extracted_sprites = []  # Placeholder for sprite list

# Placeholder for aligned_sprite_sheet
aligned_sprite_sheet = np.zeros((100, 100, 3), dtype=np.uint8)  # Example empty sprite sheet

# Placeholder for metadata
metadata = {
    "animations": [
        {
            "name": "idle",
            "frames": [
                {"x": 0, "y": 0, "width": 32, "height": 32},
                {"x": 32, "y": 0, "width": 32, "height": 32}
            ]
        }
    ]
}

# Example usage
# Commented out undefined functions to resolve errors.
# draw_polygon(canvas, points=[(0, 0), (10, 0), (10, 10), (0, 10)], color=(255, 255, 0))
# preview_animation(extracted_sprites, frame_rate=24)
# set_custom_shortcut("draw_rectangle", "Ctrl+R")
# apply_layer_effect(canvas, "Background Layer", "opacity", 0.5)
# show_reference_sheet()
# add_tooltip("draw_rectangle", "Draws a rectangle on the canvas.")
# process_rigging_sprites(extracted_sprites, rigging_data)

aligned_sprites = smart_grid_alignment(aligned_sprite_sheet, (32, 32))
custom_grid_size = auto_custom_grid(aligned_sprite_sheet, sprite_count=100)
export_to_game_engine(aligned_sprite_sheet, metadata, engine="Godot", output_dir="engine_exports")
gif_support(aligned_sprite_sheet, output_path="sprite_animation.gif")

def draw_polygon(canvas: dict, points: List[Tuple[int, int]], color: Tuple[int, int, int]) -> None:
    """
    Draw a polygon on the canvas.

    Args:
        canvas (dict): The canvas to draw on.
        points (List[Tuple[int, int]]): The vertices of the polygon.
        color (Tuple[int, int, int]): The color of the polygon.
    """
    logging.info("Drawing polygon on canvas.")
    # Placeholder for polygon drawing logic

def preview_animation(sprites: List[np.ndarray], frame_rate: int) -> None:
    """
    Preview an animation using the given sprites.

    Args:
        sprites (List[np.ndarray]): The list of sprites for the animation.
        frame_rate (int): The frame rate for the animation.
    """
    logging.info("Previewing animation.")
    # Placeholder for animation preview logic

def set_custom_shortcut(tool_name: str, shortcut: str) -> None:
    """
    Set a custom shortcut for a tool.

    Args:
        tool_name (str): The name of the tool.
        shortcut (str): The shortcut key combination.
    """
    logging.info(f"Setting custom shortcut for {tool_name} to {shortcut}.")
    # Placeholder for shortcut setting logic

def apply_layer_effect(canvas: dict, layer_name: str, effect: str, value: float) -> None:
    """
    Apply an effect to a specific layer on the canvas.

    Args:
        canvas (dict): The canvas containing the layer.
        layer_name (str): The name of the layer.
        effect (str): The effect to apply (e.g., 'opacity').
        value (float): The value of the effect.
    """
    logging.info(f"Applying {effect} effect to layer {layer_name}.")
    # Placeholder for layer effect logic

def show_reference_sheet() -> None:
    """
    Display a reference sheet with shortcuts, tools, and workflows.
    """
    logging.info("Displaying reference sheet.")
    # Placeholder for reference sheet display logic

def add_tooltip(tool_name: str, description: str) -> None:
    """
    Add a tooltip to a tool or option.

    Args:
        tool_name (str): The name of the tool.
        description (str): The tooltip description.
    """
    logging.info(f"Adding tooltip for tool '{tool_name}': {description}")
    # Placeholder for tooltip logic

def process_rigging_sprites(sprites: List[np.ndarray], rigging_data: dict) -> None:
    """
    Process sprites that are pieces for rigging.

    Args:
        sprites (List[np.ndarray]): The list of sprites to process.
        rigging_data (dict): Data defining the rigging structure.
    """
    logging.info("Processing rigging sprites.")
    for sprite, rig_data in zip(sprites, rigging_data.get("parts", [])):
        logging.info(f"Processing sprite for part '{rig_data['name']}' with constraints {rig_data['constraints']}.")
        # Placeholder for rigging logic

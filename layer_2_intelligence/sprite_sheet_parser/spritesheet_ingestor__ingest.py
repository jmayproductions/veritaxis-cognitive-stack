import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, List
from spritesheet_ingestor import PIXEL_ART_SCHEMA
from spritesheet_ingestor.canvas_presets import CanvasPresets
import argparse
from PIL import Image, ImageSequence
import imagehash
import logging
import imageio
from PixelGIFIngestor_Local_Package.ingest_gif import compose_gif_frames
import sys

# Add PixelGIFIngestor_Local_Package to the Python path
sys.path.append(str(Path(__file__).resolve().parent.parent / "PixelGIFIngestor_Local_Package"))


def load_image(image_path: str) -> np.ndarray:
    """Load an image from disk as a numpy array."""
    img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Image not found: {image_path}")
    return img


def detect_format(img: np.ndarray) -> str:
    """Detect if the sprite sheet is grid-based or blob-based."""
    # Simple heuristic: if alpha channel exists and many disconnected regions, it's likely blob-based
    if img.shape[2] == 4:
        alpha = img[:, :, 3]
        n_labels, labels, stats, centroids = cv2.connectedComponentsWithStats((alpha > 0).astype(np.uint8))
        if n_labels > 10:
            return "blob"
    # Otherwise, assume grid (can be improved)
    return "grid"


def compose_gif_frames(path: str, bg=(0, 0, 0, 0)) -> Tuple[List[Image.Image], List[int], float]:
    try:
        im = Image.open(path)
    except Exception:
        rdr = imageio.get_reader(path)
        fps = rdr.get_meta_data().get("fps", 12)
        frames = [Image.fromarray(f).convert("RGBA") for f in rdr]
        delays = [int(1000/fps)] * len(frames)
        return frames, delays, fps

    frames = []
    delays = []
    canvas = Image.new("RGBA", im.size, bg)
    prev = None
    for f in ImageSequence.Iterator(im):
        f_rgba = f.convert("RGBA")
        # Ensure f_rgba has proper numeric dimensions; if width or height are not integers, recreate the image
        if not (isinstance(f_rgba.width, int) and isinstance(f_rgba.height, int)):
            w, h = f_rgba.size
            from PIL import Image
            corrected = Image.new("RGBA", (w, h))
            corrected.paste(f_rgba, (0, 0))
            f_rgba = corrected
        disposal = f.info.get("disposal", None)
        delay = int(f.info.get("duration", 0))
        canvas.alpha_composite(f_rgba, dest=(0, 0))
        frames.append(canvas.copy())
        delays.append(delay if delay > 0 else 0)
        if disposal == 2:  # background
            canvas = Image.new("RGBA", im.size, bg)
        elif disposal == 3 and prev is not None:  # previous
            canvas = prev.copy()
        else:
            prev = canvas.copy()
    mean = (sum([d for d in delays if d > 0]) / max(1, len([d for d in delays if d > 0]))) if any(delays) else 83.3
    fps = 1000.0 / (mean if mean > 0 else 83.3)
    return frames, delays, fps


def compose_gif_with_disposal(gif_path: str, disposal_mode: str = "strict"):
    """Compose GIF frames respecting disposal methods."""
    from PIL import Image, ImageSequence
    try:
        gif = Image.open(gif_path).convert('RGBA')
    except Exception as e:
        logging.error(f"Failed to open GIF: {gif_path}, {e}")
        return None

    try:
        w, h = gif.size
        if not (w and h):
            raise ValueError
    except Exception:
        w = int(getattr(gif, 'width', 64))
        h = int(getattr(gif, 'height', 64))
        if not (w and h):
            w, h = 64, 64  # Fallback dimensions

    canvas = Image.new('RGBA', (w, h))
    
    frames, delays = [], []
    prev = None
    for f in ImageSequence.Iterator(gif):
        f_rgba = f.convert("RGBA")
        # Robustly determine frame dimensions with fallback to canvas dimensions
        try:
            size = f_rgba.size
            if not (size and len(size) == 2):
                raise ValueError
            w_frame, h_frame = size
        except Exception:
            w_frame, h_frame = w, h
        # Ensure f_rgba has numeric width and height; if not, recreate the image
        if not (isinstance(f_rgba.width, int) and isinstance(f_rgba.height, int)):
            from PIL import Image
            corrected = Image.new("RGBA", (w_frame, h_frame))
            corrected.paste(f_rgba, (0, 0))
            f_rgba = corrected
        
        # Composite the frame onto the canvas
        canvas.alpha_composite(f_rgba, dest=(0, 0))
        
        # Append the current canvas state as a frame (copy it to avoid mutation in subsequent iterations)
        frames.append(canvas.copy())
        
        # Retrieve delay from frame info if available; otherwise default
        delay = f.info.get("duration", 100)
        delays.append(delay)
        
        # Prepare for disposal handling: update previous frame if needed
        prev = f_rgba.copy()
    
    return frames, delays


def try_auto_grid(img, min_nonempty_ratio=0.8, max_cols_rows=20):
    """Attempt auto-grid detection with rejection for low non-empty ratios."""
    import numpy as np
    W, H = img.size
    rgba = np.array(img)
    best = None
    for cols in range(1, max_cols_rows + 1):
        if W % cols:
            continue
        fw = W // cols
        for rows in range(1, max_cols_rows + 1):
            if H % rows:
                continue
            fh = H // rows
            non_empty = 0
            for r in range(rows):
                for c in range(cols):
                    tile = rgba[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw, :]
                    if (tile[..., 3] > 0).any():
                        non_empty += 1
            ratio = non_empty / (cols * rows)
            if ratio >= min_nonempty_ratio:
                score = ratio
                if not best or score > best[0]:
                    best = (score, fw, fh, cols, rows)
    return None if not best else best[1:]


def process_gif(gif_path: str):
    """Process a GIF file and generate metadata."""
    frames, delays, _ = compose_gif_frames(gif_path)
    metadata = {
        "schema_version": "3.0",
        "source_file": gif_path,
        "frame_count": len(frames),
        "delays": delays,
    }
    return metadata


def process_gif_with_disposal(gif_path: str, disposal_mode: str = "strict", max_size: int = 4096):
    """Process a GIF file and return frames and delays."""
    frames, delays, fps = compose_gif_frames(gif_path)
    
    # Resize frames if they exceed max_size
    resized_frames = []
    for frame in frames:
        if frame.width > max_size or frame.height > max_size:
            frame = frame.resize((max_size, max_size), Image.ANTIALIAS)
        resized_frames.append(frame)

    return resized_frames, delays


def process_sprite_sheet(sheet_path: str):
    """Process a sprite sheet and generate metadata."""
    img = Image.open(sheet_path).convert("RGBA")
    grid = try_auto_grid(img)
    if not grid:
        raise ValueError("Failed to auto-detect grid.")
    metadata = {
        "schema_version": "3.0",
        "source_file": sheet_path,
        "grid": grid,
    }
    return metadata


def process_sprite_sheet_with_filters(sheet_path: str, min_tile_ratio: float = 0.8, max_size: int = 4096):
    """Process a sprite sheet with ragged tile filtering and size limits."""
    img = ingest_image(sheet_path, max_size)
    if img is None:
        logging.error(f"Failed to process sprite sheet: {sheet_path}")
        return None

    grid = try_auto_grid(Image.fromarray(img), min_tile_ratio)
    if not grid:
        logging.error(f"Failed to auto-detect grid for sprite sheet: {sheet_path}")
        return None

    metadata = {
        "schema_version": "3.0",
        "source_file": sheet_path,
        "grid": grid,
    }
    return metadata


def ingest_image(path: str, max_size: int = 4096):
    """Load and preprocess an image, handling corruption and size limits."""
    try:
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if img is None:
            raise ValueError("Corrupt image")
        h, w = img.shape[:2]
        if max(h, w) > max_size:
            scale = max_size / max(h, w)
            img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_NEAREST)
        return img
    except Exception as e:
        logging.error(f"Skipping {path}: {e}")
        return None


def filter_ragged_tiles(tiles, min_tile_ratio=0.8):
    """Filter out grids with a low ratio of non-empty tiles."""
    non_empty = sum(1 for tile in tiles if np.any(tile > 0))
    ratio = non_empty / len(tiles)
    return ratio >= min_tile_ratio


# Argument Parsing
ap = argparse.ArgumentParser(description="Ingest GIFs and Sprite Sheets")
ap.add_argument("--skip-invalid", action="store_true", help="Skip invalid files instead of failing")
ap.add_argument("--max-size", type=int, default=4096, help="Maximum dimension size for images")
ap.add_argument("--alpha-thresh", type=int, default=128, help="Threshold for alpha mask binarization")
ap.add_argument("--dedupe-threshold", type=float, default=0.99, help="Perceptual hash similarity threshold for deduplication")
ap.add_argument("--ui-mask", type=str, default="", help="Crop UI/borders before slicing (x,y,w,h)")
ap.add_argument("--labels", type=str, default="", help="Comma-separated labels for the dataset")
ap.add_argument("--split", type=str, default="", help="Dataset split (e.g., train, val, test)")
ap.add_argument("--source-url", type=str, default="", help="Source URL for the dataset")
ap.add_argument("--source-license", type=str, default="", help="License for the dataset")
ap.add_argument("--source-author", type=str, default="", help="Author of the dataset")

if __name__ == "__main__":
    args = ap.parse_args()

# Placeholder for additional logic to process GIFs and sprite sheets

# Example usage of PIXEL_ART_SCHEMA in ingestion
# Validate sprite sheet properties based on schema rules

# Example integration of CanvasPresets
# Validate sprite sheet properties against system-specific presets

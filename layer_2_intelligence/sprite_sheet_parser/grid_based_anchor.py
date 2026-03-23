import numpy as np
import cv2
from typing import List, Tuple

def adaptive_grid_detection(img: np.ndarray) -> List[np.ndarray]:
    """
    Dynamically detect sprites by analyzing the sprite sheet content.

    Args:
        img (np.ndarray): Input sprite sheet image.

    Returns:
        List[np.ndarray]: List of detected sprite patches.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Find contours to detect sprite boundaries
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sprites = []

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > 5 and h > 5:  # Filter out small noise
            sprite = img[y:y+h, x:x+w]
            sprites.append(sprite)

    return sprites

def segment_articulated_parts(sprite: np.ndarray) -> List[np.ndarray]:
    """
    Segment articulated parts (e.g., head, torso, limbs) from a sprite.

    Args:
        sprite (np.ndarray): Input sprite image.

    Returns:
        List[np.ndarray]: List of segmented parts.
    """
    gray = cv2.cvtColor(sprite, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    parts = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        part = sprite[y:y+h, x:x+w]
        parts.append(part)

    return parts

def learn_sprite_dictionary(sprites: List[np.ndarray]) -> List[np.ndarray]:
    """
    Learn a dictionary of sprites using clustering.

    Args:
        sprites (List[np.ndarray]): List of sprite images.

    Returns:
        List[np.ndarray]: Learned sprite dictionary.
    """
    # Placeholder for clustering logic (e.g., k-means or deep learning-based clustering)
    # For now, return the input sprites as the dictionary
    return sprites

if __name__ == "__main__":
    # Example usage
    sprite_sheet_path = "path_to_sprite_sheet.png"
    sprite_sheet = cv2.imread(sprite_sheet_path)

    # Step 1: Adaptive grid detection
    sprites = adaptive_grid_detection(sprite_sheet)

    # Step 2: Segment articulated parts
    all_parts = []
    for sprite in sprites:
        parts = segment_articulated_parts(sprite)
        all_parts.extend(parts)

    # Step 3: Learn sprite dictionary
    sprite_dictionary = learn_sprite_dictionary(all_parts)

    print(f"Detected {len(sprites)} sprites and {len(all_parts)} articulated parts.")

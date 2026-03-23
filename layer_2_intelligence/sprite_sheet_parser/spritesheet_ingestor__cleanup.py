import cv2
import numpy as np
import os
from typing import Tuple

def remove_watermark(image: np.ndarray, watermark_region: Tuple[int, int, int, int]) -> np.ndarray:
    """Remove a watermark from the specified region in the image."""
    x, y, w, h = watermark_region
    image[y:y+h, x:x+w] = 0  # Set the region to black (or use inpainting for advanced removal)
    return image

def normalize_transparency(image: np.ndarray) -> np.ndarray:
    """Ensure consistent alpha channel for the image."""
    if image.shape[2] == 4:  # RGBA
        alpha = image[:, :, 3]
        alpha[alpha > 0] = 255  # Normalize transparency
        image[:, :, 3] = alpha
    return image

def remove_artifacts(image: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    """Remove stray pixels or noise using morphological operations."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.shape[2] != 4 else image[:, :, 3]
    _, binary = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)
    kernel = np.ones((kernel_size, kernel_size), np.uint8)
    cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
    if image.shape[2] == 4:  # RGBA
        image[:, :, 3] = cleaned
    else:
        image[cleaned == 0] = 0
    return image

# Example usage
if __name__ == "__main__":
    image_path = "path/to/sprite_sheet.png"
    output_path = "path/to/cleaned_sprite_sheet.png"

    image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    if image is None:
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Remove watermark
    watermark_region = (10, 10, 100, 50)  # Example region (x, y, w, h)
    image = remove_watermark(image, watermark_region)

    # Normalize transparency
    image = normalize_transparency(image)

    # Remove artifacts
    image = remove_artifacts(image)

    # Save the cleaned image
    cv2.imwrite(output_path, image)
    print(f"Cleaned sprite sheet saved to {output_path}.")

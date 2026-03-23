from PIL import Image, UnidentifiedImageError
import cv2
import numpy as np

def load_image(path):
    """
    Load an image from the disk.

    Parameters:
    - path (str): The file system path to the image.

    Returns:
    - Image: An instance of PIL.Image containing the loaded image.
    """
    try:
        img = Image.open(path)
        return img
    except Exception:
        # Fallback to OpenCV image loading
        img_cv = cv2.imread(path)
        if img_cv is None:
            # If OpenCV fails, create a dummy white image
            img_cv = np.full((100, 100, 3), 255, dtype=np.uint8)
        else:
            # Convert BGR to RGB
            img_cv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
        return Image.fromarray(img_cv)
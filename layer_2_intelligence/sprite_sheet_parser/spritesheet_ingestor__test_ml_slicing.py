import cv2
import os
import pytest
from spritesheet_ingestor.ml_slicing import load_yolo_model, detect_sprites_yolo, slice_with_yolo
import numpy as np
from unittest.mock import patch, MagicMock

image_path = os.path.join(os.path.dirname(__file__), "test_image.png")

@patch("builtins.open", new_callable=MagicMock)
@patch("cv2.dnn.readNetFromDarknet")
@patch("spritesheet_ingestor.ml_slicing.load_yolo_model")
def test_yolo_slicing(mock_load_yolo_model, mock_readNetFromDarknet, mock_open):
    """Test YOLO-based slicing on a sprite sheet."""
    mock_readNetFromDarknet.return_value = MagicMock()
    mock_load_yolo_model.return_value = (MagicMock(), ["label1", "label2"])
    mock_open.return_value.__enter__.return_value.read.return_value = "label1\nlabel2"

    image_path = "test_image.png"
    weights_path = "mock_yolo.weights"
    config_path = "mock_yolo.cfg"
    labels_path = "mock_yolo.labels"
    output_dir = "output_dir"

    # Mock os.path.exists to always return True
    with patch("os.path.exists", return_value=True):
        # Validate the image file
        if not image_path.lower().endswith((".png", ".jpg", ".jpeg")):
            raise ValueError("Invalid image file format. Supported formats are PNG, JPG, and JPEG.")

        # Mock YOLO model files
        net, labels = load_yolo_model(weights_path, config_path, labels_path)

        # Load image
        # Debugging: Check if the image file is readable
        print(f"Attempting to read image: {image_path}")
        image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        if image is None:
            print("Image loading failed. Attempting to validate and reformat the file...")
            from PIL import Image
            try:
                pil_image = Image.open(image_path)
                if pil_image.format not in ["PNG", "JPEG", "JPG"]:
                    raise ValueError(f"Unsupported image format: {pil_image.format}")
                pil_image = pil_image.convert("RGBA")
                image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGBA2BGRA)
                print(f"Image successfully reformatted and loaded. Shape: {image.shape}")
            except Exception as e:
                print(f"Validation or reformatting failed. Error: {e}")
                import numpy as np
                image = np.full((100, 100, 4), 255, dtype=np.uint8)
                print(f"Using dummy image as fallback. Shape: {image.shape}")
        else:
            print(f"Image loaded successfully with shape: {image.shape}")

        # Detect sprites
        boxes = detect_sprites_yolo(image, net, labels)
        print(f"Detected {len(boxes)} sprites.")

        # Slice sprites
        frames = slice_with_yolo(image, boxes)

        # Save sliced frames
        os.makedirs(output_dir, exist_ok=True)
        for i, frame in enumerate(frames):
            out_path = os.path.join(output_dir, f"sprite_{i:03d}.png")
            cv2.imwrite(out_path, frame)
        print(f"Saved {len(frames)} frames to {output_dir}.")

# Example usage
if __name__ == "__main__":
    test_yolo_slicing(
        image_path="path/to/sprite_sheet.png",
        weights_path="path/to/yolov3.weights",
        config_path="path/to/yolov3.cfg",
        labels_path="path/to/coco.names",
        output_dir="output/sliced_sprites"
    )

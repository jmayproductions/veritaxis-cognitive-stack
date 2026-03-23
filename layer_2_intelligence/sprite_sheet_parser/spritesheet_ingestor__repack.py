from .utils import call_java_processor
from PIL import Image
import os
import math

def repack_frames(input_dir: str, output_dir: str, jar_path: str):
    """Repack frames using SpriteSheetProcessor.jar."""
    if not os.path.exists(jar_path):
        raise FileNotFoundError(f"JAR not found: {jar_path}")
    return call_java_processor(jar_path, input_dir, output_dir)

class Repack:
    def __init__(self, columns=1, rows=1, spacing=(0, 0), offset=(0, 0)):
        self.columns = columns
        self.rows = rows
        self.spacing = spacing
        self.offset = offset

    def repack_frames(self, frames, output_size=None):
        if not frames:
            print("No frames to repack.")
            return None

        # Determine frame size
        frame_width = max(frame['width'] for frame in frames)
        frame_height = max(frame['height'] for frame in frames)

        # Calculate output image size
        if not output_size:
            output_width = self.columns * frame_width + (self.columns - 1) * self.spacing[0]
            output_height = self.rows * frame_height + (self.rows - 1) * self.spacing[1]
        else:
            output_width, output_height = output_size

        # Create a blank output image
        output_image = Image.new("RGBA", (output_width, output_height), (0, 0, 0, 0))

        # Place frames into the output image
        for index, frame in enumerate(frames):
            col = index % self.columns
            row = index // self.columns

            x = col * (frame_width + self.spacing[0]) + self.offset[0]
            y = row * (frame_height + self.spacing[1]) + self.offset[1]

            output_image.paste(frame['image'], (x, y))

        return output_image

    def save_repacked_image(self, output_image, path):
        try:
            output_image.save(path)
            print(f"Repacked image saved to {path}")
        except Exception as e:
            print(f"Failed to save repacked image: {e}")

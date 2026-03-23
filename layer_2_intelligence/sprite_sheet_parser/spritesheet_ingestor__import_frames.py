from pathlib import Path
from PIL import Image

class ImportFrames:
    SUPPORTED_FORMATS = ["bmp", "dds", "exr", "hdr", "jpg", "jpeg", "png", "tga", "svg", "webp"]

    def __init__(self):
        self.frames = []

    def import_from_files(self, file_paths):
        for file_path in file_paths:
            path = Path(file_path)
            if path.suffix[1:].lower() in self.SUPPORTED_FORMATS:
                self.create_frame_from_path(path)

    def create_frame_from_path(self, path):
        try:
            image = Image.open(path)
            frame = {
                'file_path': str(path),
                'image': image,
                'width': image.width,
                'height': image.height
            }
            self.frames.append(frame)
        except Exception as e:
            print(f"Failed to load image {path}: {e}")

    def import_from_directory(self, directory):
        directory_path = Path(directory)
        if not directory_path.is_dir():
            print(f"{directory} is not a valid directory.")
            return

        for file_path in directory_path.rglob("*"):
            if file_path.suffix[1:].lower() in self.SUPPORTED_FORMATS:
                self.create_frame_from_path(file_path)

    def get_frames(self):
        return self.frames

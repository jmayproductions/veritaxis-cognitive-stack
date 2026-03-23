from PIL import Image
import json

class SpriteSheetMaker:
    def __init__(self):
        self.image_list = []  # List of file paths
        self.default_columns = 4  # Default columns
        self.zoom_factor = 1.0  # Zoom factor
        self.transparent_bg = True  # Transparent background
        self.bg_color = (255, 255, 255, 0)  # Default background color (RGBA)
        self.export_json_metadata = False  # Export JSON metadata

    def add_image(self, file_path):
        self.image_list.append(file_path)

    def remove_image(self, file_path):
        if file_path in self.image_list:
            self.image_list.remove(file_path)

    def clear_images(self):
        self.image_list = []

    def export_spritesheet(self, output_path):
        if not self.image_list:
            print("No images to export.")
            return

        # Load images
        images = [Image.open(img_path) for img_path in self.image_list]
        max_width = max(img.width for img in images)
        max_height = max(img.height for img in images)

        # Calculate spritesheet dimensions
        rows = (len(images) + self.default_columns - 1) // self.default_columns
        sheet_width = self.default_columns * max_width
        sheet_height = rows * max_height

        # Create spritesheet
        spritesheet = Image.new("RGBA", (sheet_width, sheet_height), self.bg_color if not self.transparent_bg else (0, 0, 0, 0))

        # Paste images into spritesheet
        for idx, img in enumerate(images):
            col = idx % self.default_columns
            row = idx // self.default_columns
            x = col * max_width
            y = row * max_height
            spritesheet.paste(img, (x, y))

        # Save spritesheet
        spritesheet.save(output_path)
        print(f"Spritesheet saved to {output_path}")

        # Export JSON metadata
        if self.export_json_metadata:
            metadata = {
                "images": [
                    {
                        "file_path": img_path,
                        "x": idx % self.default_columns * max_width,
                        "y": idx // self.default_columns * max_height,
                        "width": img.width,
                        "height": img.height
                    }
                    for idx, (img_path, img) in enumerate(zip(self.image_list, images))
                ]
            }
            json_path = output_path.rsplit(".", 1)[0] + ".json"
            with open(json_path, "w") as json_file:
                json.dump(metadata, json_file, indent=4)
            print(f"Metadata saved to {json_path}")

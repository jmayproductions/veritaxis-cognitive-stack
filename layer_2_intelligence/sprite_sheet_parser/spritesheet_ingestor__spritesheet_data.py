import json
from PIL import Image

class SpriteFrame:
    UNTITLED_LABEL = "untitled"

    def __init__(self, name, x, y, width, height):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height

class SpriteAnimation:
    def __init__(self, name, frames):
        self.name = name
        self.frames = frames

class SpritesheetData:
    def __init__(self, image_path=None, data_path=None):
        self.frames = []
        self.animations = []
        self.frame_map = {}

        if image_path:
            self.load_from_image(image_path)
        elif data_path:
            self.load_from_data(data_path)

    def load_from_image(self, image_path):
        image = Image.open(image_path)
        pixel_mappings = {}

        for y in range(image.height):
            for x in range(image.width):
                curr_pixel = (x, y)
                if image.getpixel(curr_pixel)[3] < 80:  # Check alpha transparency
                    continue

                if curr_pixel not in pixel_mappings:
                    frame = SpriteFrame(SpriteFrame.UNTITLED_LABEL, x, y, 1, 1)
                    self.frames.append(frame)

                    for fy in range(frame.y, frame.y + frame.height):
                        for fx in range(frame.x, frame.x + frame.width):
                            pixel_mappings[(fx, fy)] = frame

    def load_from_data(self, data_path):
        with open(data_path, "r") as file:
            data = json.load(file)

        self.frames = [SpriteFrame(frame["name"], frame["x"], frame["y"], frame["width"], frame["height"]) for frame in data["frames"]]
        for frame in self.frames:
            if frame.name != SpriteFrame.UNTITLED_LABEL:
                self.frame_map[frame.name] = frame

        if "animations" in data:
            self.animations = [
                SpriteAnimation(animation["name"], [self.frame_map[frame_name] for frame_name in animation["frames"]])
                for animation in data["animations"]
            ]

    def save_to_data(self, output_path):
        data = {
            "frames": [
                {
                    "name": frame.name,
                    "x": frame.x,
                    "y": frame.y,
                    "width": frame.width,
                    "height": frame.height
                }
                for frame in self.frames
            ],
            "animations": [
                {
                    "name": animation.name,
                    "frames": [frame.name for frame in animation.frames]
                }
                for animation in self.animations
            ]
        }

        with open(output_path, "w") as file:
            json.dump(data, file, indent=4)

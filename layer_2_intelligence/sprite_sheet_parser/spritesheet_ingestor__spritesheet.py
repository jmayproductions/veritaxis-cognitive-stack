from PIL import Image

class SpriteSheet:
    def __init__(self):
        self.frames = []
        self.frame_size = (0, 0)
        self.margins = (1, 1)

    def add_frame(self, file_path):
        try:
            image = Image.open(file_path)
            frame = {
                'file_path': file_path,
                'image': image,
                'width': image.width,
                'height': image.height,
                'offset': (0, 0),
                'modifiers': []
            }
            self.frames.append(frame)
            self.update_frame_size(frame)
        except Exception as e:
            print(f"Failed to add frame from {file_path}: {e}")

    def update_frame_size(self, frame):
        self.frame_size = (
            max(self.frame_size[0], frame['width']),
            max(self.frame_size[1], frame['height'])
        )

    def apply_modifier(self, frame_index, modifier):
        if 0 <= frame_index < len(self.frames):
            frame = self.frames[frame_index]
            frame['modifiers'].append(modifier)
            # Apply the modifier logic here
            print(f"Applied modifier to frame {frame_index}")

    def get_frames(self):
        return self.frames

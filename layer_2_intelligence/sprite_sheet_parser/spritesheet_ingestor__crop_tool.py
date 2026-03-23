from PIL import Image, ImageOps
import numpy as np

class CropTool:
    def __init__(self, threshold=0):
        self.threshold = threshold

    def crop_images(self, spritesheet, frames):
        max_size = [0, 0]
        for frame in frames:
            cropped_image, crop_rect = self.get_crop_data(frame['image'], self.threshold)
            frame['image'] = cropped_image
            frame['crop_rect'] = crop_rect

            max_size[0] = max(max_size[0], cropped_image.width)
            max_size[1] = max(max_size[1], cropped_image.height)

        # Adjust offsets to center cropped images
        for frame in frames:
            image_size = (frame['image'].width, frame['image'].height)
            frame['offset'] = (
                (max_size[0] - image_size[0]) // 2,
                (max_size[1] - image_size[1]) // 2
            )

        spritesheet['frame_size'] = tuple(max_size)
        return frames

    def get_crop_data(self, image, threshold):
        # Convert image to grayscale and apply threshold
        gray_image = ImageOps.grayscale(image)
        np_image = np.array(gray_image)
        mask = np_image > threshold

        # Find bounding box of non-background pixels
        coords = np.argwhere(mask)
        if coords.size == 0:
            return image, (0, 0, image.width, image.height)

        y_min, x_min = coords.min(axis=0)
        y_max, x_max = coords.max(axis=0)

        # Crop the image
        cropped_image = image.crop((x_min, y_min, x_max + 1, y_max + 1))
        return cropped_image, (x_min, y_min, x_max - x_min + 1, y_max - y_min + 1)

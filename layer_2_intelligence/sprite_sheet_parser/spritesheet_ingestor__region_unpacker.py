from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np

class RegionUnpacker:
    def __init__(self, image, region, background_color):
        self.image = image
        self.region = region
        self.background_color = background_color
        self.boxes = []

    def unpack_region(self):
        """Unpack regions using threading and CUDA for hybrid acceleration."""
        with ThreadPoolExecutor() as executor:
            futures = []
            for y in range(self.region[1], self.region[1] + self.region[3]):
                for x in range(self.region[0], self.region[0] + self.region[2]):
                    if self.image.getpixel((x, y)) != self.background_color:
                        futures.append(executor.submit(self.flood_fill_cuda, x, y))

            self.boxes = [future.result() for future in futures if future.result()]
        self.combine_boxes()

    def create_boxes(self, image, region, background_color):
        boxes = []
        for y in range(region[1], region[1] + region[3]):
            for x in range(region[0], region[0] + region[2]):
                if image.getpixel((x, y)) != background_color:
                    box = self.flood_fill(image, x, y, background_color)
                    if box:
                        boxes.append(box)
        return boxes

    def flood_fill(self, image, x, y, background_color):
        visited = set()
        stack = [(x, y)]
        min_x, min_y, max_x, max_y = x, y, x, y

        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in visited or image.getpixel((cx, cy)) == background_color:
                continue

            visited.add((cx, cy))
            min_x, min_y = min(min_x, cx), min(min_y, cy)
            max_x, max_y = max(max_x, cx), max(max_y, cy)

            for nx, ny in [(cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)]:
                if 0 <= nx < image.width and 0 <= ny < image.height:
                    stack.append((nx, ny))

        if visited:
            draw = ImageDraw.Draw(image)
            for px, py in visited:
                draw.point((px, py), fill=background_color)
            return (min_x, min_y, max_x - min_x + 1, max_y - min_y + 1)
        return None

    def flood_fill_cuda(self, x, y):
        """Perform flood fill using CUDA for acceleration."""
        # Convert PIL image to OpenCV format
        cv_image = cv2.cvtColor(np.array(self.image), cv2.COLOR_RGBA2BGRA)
        mask = np.zeros((cv_image.shape[0] + 2, cv_image.shape[1] + 2), np.uint8)

        # Perform flood fill using OpenCV's CUDA module
        flood_filled = cv2.cuda.createContinuous(cv_image.shape[0], cv_image.shape[1], cv_image.dtype)
        flood_filled.upload(cv_image)
        cv2.floodFill(flood_filled.download(), mask, (x, y), self.background_color)

        # Extract bounding box from the mask
        coords = np.column_stack(np.where(mask[1:-1, 1:-1] > 0))
        if coords.size > 0:
            min_x, min_y = coords.min(axis=0)
            max_x, max_y = coords.max(axis=0)
            return (min_x, min_y, max_x - min_x + 1, max_y - min_y + 1)
        return None

    def combine_boxes(self):
        # Placeholder for combining overlapping or adjacent boxes
        pass

    def get_image(self):
        return self.image

import unittest
import numpy as np
import cv2
from spritesheet_ingestor.slice import key_background, slice_blob, slice_blob_adaptive

class TestSliceFunctions(unittest.TestCase):

    def setUp(self):
        # Create a mock sprite sheet with a white background
        self.mock_sprite_sheet = np.full((100, 100, 3), 255, dtype=np.uint8)
        cv2.rectangle(self.mock_sprite_sheet, (30, 30), (70, 70), (0, 0, 255), -1)  # Add a red square

    def test_key_background(self):
        # Test background keying
        result = key_background(self.mock_sprite_sheet, bg_color=(255, 255, 255), tolerance=10)
        self.assertEqual(result.shape[2], 4)  # Ensure the result is RGBA
        self.assertTrue(np.all(result[0, 0] == [0, 0, 0, 0]))  # Background should be transparent
        self.assertTrue(np.all(result[50, 50] == [0, 0, 255, 255]))  # Red square should remain

    def test_slice_blob(self):
        # Test blob slicing
        slices = slice_blob(self.mock_sprite_sheet, bg_color=(255, 255, 255), tolerance=10)
        self.assertGreater(len(slices), 0)  # Ensure at least one blob is detected

    def test_slice_blob_adaptive(self):
        # Test adaptive blob slicing
        slices = slice_blob_adaptive(self.mock_sprite_sheet, bg_color=(255, 255, 255), tolerance=10)
        self.assertGreater(len(slices), 0)  # Ensure at least one blob is detected

if __name__ == "__main__":
    unittest.main()

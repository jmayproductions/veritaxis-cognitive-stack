import unittest
from unittest.mock import patch, MagicMock
from PIL import Image
from spritesheet_ingestor.animation_editor import AnimationEditor
import json

class TestAnimationEditor(unittest.TestCase):

    @patch("spritesheet_ingestor.animation_editor.QFileDialog.getOpenFileName")
    @patch("spritesheet_ingestor.animation_editor.Image.open")
    @patch("spritesheet_ingestor.animation_editor.QMessageBox")
    def test_import_gif_and_metadata_generation(self, mock_message_box, mock_image_open, mock_file_dialog):
        # Mock the file dialog to return a test GIF path
        mock_file_dialog.return_value = ("test.gif", None)

        # Mock the Image.open to simulate a GIF with multiple frames
        mock_gif = MagicMock()
        mock_gif.info = {"duration": 100}
        mock_gif.copy.side_effect = [
            Image.new("RGBA", (64, 64), (255, 0, 0)),
            Image.new("RGBA", (64, 64), (0, 255, 0)),
            Image.new("RGBA", (64, 64), (0, 0, 255))
        ]
        mock_gif.tell.side_effect = [0, 1, 2]
        mock_gif.seek.side_effect = [None, None, EOFError]
        mock_gif.size = (64, 64)  # Set a valid size for the mocked GIF
        mock_gif.width = 64
        mock_gif.height = 64
        mock_image_open.return_value = mock_gif

        # Create an instance of AnimationEditor
        editor = AnimationEditor()

        # Call the import_gif method
        editor.import_gif("test.gif")

        # Assertions
        self.assertEqual(len(editor.frames), 3, "Should extract 3 frames from the GIF.")
        self.assertEqual(editor.frames[0].size(), (64, 64), "Frame dimensions should match the GIF.")
        self.assertEqual(editor.frames[1].size(), (64, 64), "Frame dimensions should match the GIF.")
        self.assertEqual(editor.frames[2].size(), (64, 64), "Frame dimensions should match the GIF.")

        # Check metadata generation
        metadata_path = "test_metadata.json"
        with open(metadata_path, "r") as f:
            metadata = json.load(f)
        self.assertEqual(metadata["frame_count"], 3, "Metadata should reflect 3 frames.")
        self.assertEqual(metadata["animation_type"], "idle", "Animation type should be detected as 'idle'.")

if __name__ == "__main__":
    unittest.main()

import unittest
from PyQt5.QtWidgets import QApplication
from spritesheet_ingestor.animation_editor import AnimationEditor

class TestAnimationEditor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not QApplication.instance():
            cls.app = QApplication([])  # Initialize the QApplication
        else:
            cls.app = QApplication.instance()

    def setUp(self):
        self.editor = AnimationEditor()

    def test_toggle_overlays(self):
        """Test toggling the overlays on and off."""
        self.editor.overlay_checkbox.setChecked(True)
        self.assertTrue(self.editor.overlay_checkbox.isChecked())

        self.editor.overlay_checkbox.setChecked(False)
        self.assertFalse(self.editor.overlay_checkbox.isChecked())

    def test_playback_speed(self):
        """Test setting playback speed dynamically."""
        self.editor.set_playback_speed(5)
        self.assertEqual(self.editor.timer.interval(), 20)  # 100 // 5 = 20 ms

        self.editor.set_playback_speed(10)
        self.assertEqual(self.editor.timer.interval(), 10)  # 100 // 10 = 10 ms

    def test_looping(self):
        """Test enabling and disabling looping."""
        self.editor.toggle_looping(True)
        self.assertTrue(self.editor.timer.isActive())

        self.editor.toggle_looping(False)
        self.assertFalse(self.editor.timer.isActive())

if __name__ == "__main__":
    unittest.main()

import sys
import os
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Ensure the parent directory is in the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QPushButton, QFileDialog, QMessageBox
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from spritesheet_ingestor import load_image, detect_format, slice_blob, slice_blob_adaptive, slice_grid, export_frames, extract_articulated_parts_backend, generate_metadata_backend
import os

class SpriteSheetGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sprite Sheet Ingestor")
        self.setGeometry(100, 100, 800, 600)

        # Main layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)

        # Image display
        self.image_label = QLabel("Load a sprite sheet to begin.")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.image_label)

        # Buttons
        self.load_button = QPushButton("Load Sprite Sheet")
        self.load_button.clicked.connect(self.load_sprite_sheet)
        self.layout.addWidget(self.load_button)

        self.process_button = QPushButton("Process Sprite Sheet")
        self.process_button.clicked.connect(self.process_sprite_sheet)
        self.process_button.setEnabled(False)
        self.layout.addWidget(self.process_button)

        self.extract_parts_button = QPushButton("Extract Articulated Parts")
        self.extract_parts_button.clicked.connect(self.extract_articulated_parts)
        self.layout.addWidget(self.extract_parts_button)

        self.generate_metadata_button = QPushButton("Generate Metadata")
        self.generate_metadata_button.clicked.connect(self.generate_metadata)
        self.layout.addWidget(self.generate_metadata_button)

    def load_sprite_sheet(self):
        """Load a sprite sheet and display it."""
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Sprite Sheet", "", "Images (*.png *.jpg *.bmp)", options=options)
        if file_path:
            self.sprite_sheet_path = file_path
            pixmap = QPixmap(file_path)
            self.image_label.setPixmap(pixmap.scaled(self.image_label.size(), Qt.KeepAspectRatio))
            self.process_button.setEnabled(True)

    def process_sprite_sheet(self):
        """Process the loaded sprite sheet."""
        if hasattr(self, 'sprite_sheet_path'):
            logging.debug(f"Starting processing for: {self.sprite_sheet_path}")
            output_dir = os.path.join(os.path.dirname(self.sprite_sheet_path), "processed_frames")
            os.makedirs(output_dir, exist_ok=True)

            try:
                # Load and detect format
                image = load_image(self.sprite_sheet_path)
                fmt = detect_format(image)
                logging.debug(f"Detected format: {fmt}")

                # Slice based on detected format
                if fmt == "blob":
                    frames = slice_blob_adaptive(image)  # Use adaptive blob slicing
                    logging.debug(f"Sliced {len(frames)} frames using adaptive blob method.")
                elif fmt == "grid":
                    frame_height, frame_width = 64, 64  # Example grid size
                    frames = slice_grid(image, (frame_height, frame_width))
                    logging.debug(f"Sliced {len(frames)} frames using grid method.")
                else:
                    self.image_label.setText("Unknown sprite sheet format.")
                    logging.error("Unknown sprite sheet format.")
                    return

                # Export frames
                export_frames(frames, output_dir)
                logging.debug(f"Exported frames to {output_dir}.")

                self.image_label.setText(f"Processed frames saved to {output_dir}.")
            except Exception as e:
                logging.error(f"Error during processing: {e}")
                self.image_label.setText("An error occurred during processing. Check logs for details.")

    def extract_articulated_parts(self):
        """Extract articulated parts from the sprite sheet."""
        if hasattr(self, 'sprite_sheet_path'):
            logging.debug(f"Extracting articulated parts from: {self.sprite_sheet_path}")
            output_dir = os.path.join(os.path.dirname(self.sprite_sheet_path), "articulated_parts")
            os.makedirs(output_dir, exist_ok=True)

            try:
                # Logic to extract articulated parts
                sprite_sheet_path = self.sprite_sheet_path
                parts = extract_articulated_parts_backend(sprite_sheet_path)  # Call back-end logic
                QMessageBox.information(self, "Success", f"Extracted {len(parts)} articulated parts.")
                logging.debug(f"Extracted articulated parts: {parts}")

                self.image_label.setText(f"Articulated parts saved to {output_dir}.")
            except Exception as e:
                logging.error(f"Error during articulated part extraction: {e}")
                self.image_label.setText("An error occurred during articulated part extraction. Check logs for details.")

    def generate_metadata(self):
        """Generate metadata for ML training."""
        if hasattr(self, 'sprite_sheet_path'):
            logging.debug(f"Generating metadata for: {self.sprite_sheet_path}")
            output_dir = os.path.join(os.path.dirname(self.sprite_sheet_path), "metadata")
            os.makedirs(output_dir, exist_ok=True)

            try:
                # Logic to generate metadata
                sprite_sheet_path = self.sprite_sheet_path
                metadata = generate_metadata_backend(sprite_sheet_path)  # Call back-end logic
                QMessageBox.information(self, "Success", "Metadata generated successfully.")
                logging.debug(f"Generated metadata for {sprite_sheet_path}.")

                self.image_label.setText(f"Metadata saved to {output_dir}.")
            except Exception as e:
                logging.error(f"Error during metadata generation: {e}")
                self.image_label.setText("An error occurred during metadata generation. Check logs for details.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = SpriteSheetGUI()
    gui.show()
    sys.exit(app.exec_())

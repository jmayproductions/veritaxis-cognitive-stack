from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QSlider, QListWidget, QWidget, QMenu, QComboBox, QFileDialog, QTreeWidget, QProgressBar, QMessageBox)
from PyQt5.QtCore import Qt, QTimer, QPoint, QRect
from PyQt5.QtGui import QPixmap, QImage, QPainter, QPen, QColor
from PIL import Image
try:
    from .slice import slice_blob_adaptive
except ImportError:
    from slice import slice_blob_adaptive
from .region_unpacker import RegionUnpacker
from .image_annotation import ImageAnnotation
from .sprite_box import SpriteBox
from .sprite_sheet_box import SpriteSheetBox
from .spritesheet_maker import SpriteSheetMaker
from .spritesheet_data import SpritesheetData
import sys
import numpy as np
import json
import logging
from typing import List
from .schema_utils import PIXEL_ART_SCHEMA
from .ingest import process_gif_with_disposal, process_sprite_sheet_with_filters
from .crop_tool import CropTool
from .import_frames import ImportFrames
from .repack import Repack
from .spritesheet import SpriteSheet
from .backend_api import BackendAPI
from .grid_utils import generate_grid_overlay, align_grid_smartly, generate_custom_grid, generate_scaled_preview
from .schema_utils import load_schema, apply_schema_to_editor
from .export_utils import export_spritesheet_to_engine, export_animation_to_gif

# Log a warning if coloring_methods is missing
if "coloring_methods" not in PIXEL_ART_SCHEMA:
    logging.warning("'coloring_methods' key is missing in the schema. Using default value.")

class AnimationEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.frames = []  # Initialize frames attribute
        self.setWindowTitle("Animation Preview and Timeline Editor")
        self.setGeometry(100, 100, 800, 600)

        # Main layout
        main_layout = QVBoxLayout()

        # Animation preview area
        self.preview_label = QLabel("Animation Preview")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setFixedHeight(300)
        main_layout.addWidget(self.preview_label)

        # Playback controls
        playback_layout = QHBoxLayout()
        self.play_button = QPushButton("Play")
        self.pause_button = QPushButton("Pause")
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(1, 10)
        self.speed_slider.setValue(5)
        playback_layout.addWidget(self.play_button)
        playback_layout.addWidget(self.pause_button)
        playback_layout.addWidget(QLabel("Speed"))
        playback_layout.addWidget(self.speed_slider)

        # Looping toggle button
        self.loop_button = QPushButton("Toggle Looping")
        self.loop_button.setCheckable(True)
        self.loop_button.toggled.connect(self.toggle_looping)
        playback_layout.addWidget(self.loop_button)

        main_layout.addLayout(playback_layout)

        # Timeline area
        self.timeline = QListWidget()
        # Enable multi-selection in the timeline
        self.timeline.setSelectionMode(QListWidget.ExtendedSelection)
        main_layout.addWidget(self.timeline)

        # Playback rate controls
        rate_controls_layout = QHBoxLayout()
        self.playback_rate_button = QPushButton("Set Playback Rate")
        rate_controls_layout.addWidget(self.playback_rate_button)
        main_layout.addLayout(rate_controls_layout)

        # Frame controls
        frame_controls_layout = QHBoxLayout()
        self.add_frame_button = QPushButton("Add Frame")
        self.remove_frame_button = QPushButton("Remove Frame")
        self.export_button = QPushButton("Export Selected Frames")
        frame_controls_layout.addWidget(self.add_frame_button)
        frame_controls_layout.addWidget(self.remove_frame_button)
        frame_controls_layout.addWidget(self.export_button)
        main_layout.addLayout(frame_controls_layout)

        # Grid adjustment slider
        grid_layout = QHBoxLayout()
        self.grid_slider = QSlider(Qt.Horizontal)
        self.grid_slider.setRange(1, 100)  # Example range, adjust as needed
        self.grid_slider.setValue(10)  # Default value
        self.grid_slider.valueChanged.connect(self.adjust_grid)
        grid_layout.addWidget(QLabel("Grid Size"))
        grid_layout.addWidget(self.grid_slider)
        main_layout.addLayout(grid_layout)

        # System type dropdown menu
        system_layout = QHBoxLayout()
        self.system_dropdown = QComboBox()
        self.system_dropdown.addItems(PIXEL_ART_SCHEMA.keys())  # Populate with schema presets
        self.system_dropdown.currentTextChanged.connect(self.set_system_type)
        system_layout.addWidget(QLabel("System Type"))
        system_layout.addWidget(self.system_dropdown)
        main_layout.addLayout(system_layout)

        # Import sprite sheet button
        import_layout = QHBoxLayout()
        self.import_button = QPushButton("Import Sprite Sheet")
        self.import_button.clicked.connect(self.open_and_unpack_spritesheet)
        import_layout.addWidget(self.import_button)
        main_layout.addLayout(import_layout)

        # Smart Grid Alignment Button
        self.smart_grid_button = QPushButton("Smart Grid Alignment")
        self.smart_grid_button.clicked.connect(self.smart_grid_alignment)
        main_layout.addWidget(self.smart_grid_button)

        # Auto-Custom Grid Button
        self.auto_custom_grid_button = QPushButton("Auto-Custom Grid")
        self.auto_custom_grid_button.clicked.connect(self.auto_custom_grid)
        main_layout.addWidget(self.auto_custom_grid_button)

        # Resolution Management Slider
        resolution_layout = QHBoxLayout()
        self.resolution_slider = QSlider(Qt.Horizontal)
        self.resolution_slider.setRange(1, 10)  # Example range for resolution scaling
        self.resolution_slider.setValue(5)  # Default value
        self.resolution_slider.valueChanged.connect(self.adjust_resolution)
        resolution_layout.addWidget(QLabel("Resolution"))
        resolution_layout.addWidget(self.resolution_slider)
        main_layout.addLayout(resolution_layout)

        # Export to Game Engine Dropdown
        engine_layout = QHBoxLayout()
        self.engine_dropdown = QComboBox()
        self.engine_dropdown.addItems(["Unity", "Godot", "GameMaker"])
        self.export_engine_button = QPushButton("Export to Engine")
        self.export_engine_button.clicked.connect(self.export_to_engine)
        engine_layout.addWidget(QLabel("Game Engine"))
        engine_layout.addWidget(self.engine_dropdown)
        engine_layout.addWidget(self.export_engine_button)
        main_layout.addLayout(engine_layout)

        # Export to GIF Button
        self.export_gif_button = QPushButton("Export to GIF")
        self.export_gif_button.clicked.connect(self.export_to_gif)
        main_layout.addWidget(self.export_gif_button)

        # Initialize tools
        self.crop_tool = CropTool()
        self.import_frames = ImportFrames()
        self.repack_tool = Repack()
        self.spritesheet = SpriteSheet()

        # Add buttons for new functionalities
        self.import_button = QPushButton("Import Frames")
        self.import_button.clicked.connect(self.import_frames_action)
        main_layout.addWidget(self.import_button)

        self.crop_button = QPushButton("Crop Frames")
        self.crop_button.clicked.connect(self.crop_frames_action)
        main_layout.addWidget(self.crop_button)

        self.repack_button = QPushButton("Repack Frames")
        self.repack_button.clicked.connect(self.repack_frames_action)
        main_layout.addWidget(self.repack_button)

        # Initialize image annotation tool
        self.image_annotation = ImageAnnotation(self)
        main_layout.addWidget(self.image_annotation)

        # Add buttons for image annotation functionality
        self.load_image_button = QPushButton("Load Image")
        self.load_image_button.clicked.connect(self.load_image_action)
        main_layout.addWidget(self.load_image_button)

        self.save_mask_button = QPushButton("Save Mask")
        self.save_mask_button.clicked.connect(self.save_mask_action)
        main_layout.addWidget(self.save_mask_button)

        self.run_watershed_button = QPushButton("Run Watershed")
        self.run_watershed_button.clicked.connect(self.run_watershed_action)
        main_layout.addWidget(self.run_watershed_button)

        # Initialize sprite sheet visualization
        self.sprite_sheet_box = None

        # Add buttons for sprite sheet functionality
        self.load_sprite_sheet_button = QPushButton("Load Sprite Sheet")
        self.load_sprite_sheet_button.clicked.connect(self.load_sprite_sheet_action)
        main_layout.addWidget(self.load_sprite_sheet_button)

        self.add_sprite_box_button = QPushButton("Add Sprite Box")
        self.add_sprite_box_button.clicked.connect(self.add_sprite_box_action)
        main_layout.addWidget(self.add_sprite_box_button)

        # Initialize spritesheet maker
        self.spritesheet_maker = SpriteSheetMaker()

        # Add buttons for spritesheet maker functionality
        self.add_image_button = QPushButton("Add Image")
        self.add_image_button.clicked.connect(self.add_image_action)
        main_layout.addWidget(self.add_image_button)

        self.export_spritesheet_button = QPushButton("Export Spritesheet")
        self.export_spritesheet_button.clicked.connect(self.export_spritesheet_action)
        main_layout.addWidget(self.export_spritesheet_button)

        # Initialize spritesheet data manager
        self.spritesheet_data = None

        # Add buttons for spritesheet data functionality
        self.load_metadata_button = QPushButton("Load Metadata")
        self.load_metadata_button.clicked.connect(self.load_metadata_action)
        main_layout.addWidget(self.load_metadata_button)

        self.save_metadata_button = QPushButton("Save Metadata")
        self.save_metadata_button.clicked.connect(self.save_metadata_action)
        main_layout.addWidget(self.save_metadata_button)

        # Backend API instance
        self.backend_api = BackendAPI()

        # Error handling button
        self.error_button = QPushButton("Show Error Message")
        self.error_button.clicked.connect(self.show_error_message)
        main_layout.addWidget(self.error_button)

        # About dialog button
        self.about_button = QPushButton("Open About Dialog")
        self.about_button.clicked.connect(self.open_about_dialog)
        main_layout.addWidget(self.about_button)

        # Central widget
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        # Timer for animation playback
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_frame)

        # Animation data
        self.frames = []
        self.current_frame_index = 0

        # Zoom factor
        self.zoom_factor = 1.0  # Default zoom factor

        # Connect buttons
        self.play_button.clicked.connect(self.play_animation)
        self.pause_button.clicked.connect(self.pause_animation)
        self.add_frame_button.clicked.connect(self.add_frame)
        self.remove_frame_button.clicked.connect(self.remove_frame)
        self.export_button.clicked.connect(self.export_selected_frames)

        # Add context menu for exporting to GIF
        self.timeline.setContextMenuPolicy(Qt.CustomContextMenu)
        self.timeline.customContextMenuRequested.connect(self.show_context_menu)

        # Initialize UI
        self.populate_system_dropdown()
        self.set_system_type(self.system_dropdown.currentText())

        # Correcting method reference for playback speed adjustment
        self.speed_slider.valueChanged.connect(lambda: self.set_playback_speed(self.speed_slider.value()))

        # Toggle overlays checkbox
        self.overlay_checkbox = QPushButton("Toggle Overlays")
        self.overlay_checkbox.setCheckable(True)
        self.overlay_checkbox.toggled.connect(self.toggle_overlays)
        main_layout.addWidget(self.overlay_checkbox)

        # Annotation management
        self.annotations = []  # List of dicts: {"bbox": QRect, "label": str, "frame_index": int}
        self.current_label = "character"
        self.show_annotations = True

        # Annotation preview label
        self.annotation_preview_label = AnnotationPreviewLabel(self)
        main_layout.addWidget(self.annotation_preview_label)

        # Annotation controls
        annotation_controls_layout = QHBoxLayout()
        self.label_dropdown = QComboBox()
        self.label_dropdown.addItems(["character", "weapon", "effect", "other"])
        self.label_dropdown.currentTextChanged.connect(self.set_annotation_label)
        self.toggle_annotations_button = QPushButton("Toggle Annotations")
        self.toggle_annotations_button.setCheckable(True)
        self.toggle_annotations_button.setChecked(True)
        self.delete_annotation_button = QPushButton("Delete Selected")
        self.ml_export_button = QPushButton("Export ML Metadata")
        self.detect_sequences_button = QPushButton("Detect Sequences")
        annotation_controls_layout.addWidget(QLabel("Label:"))
        annotation_controls_layout.addWidget(self.label_dropdown)
        annotation_controls_layout.addWidget(self.toggle_annotations_button)
        annotation_controls_layout.addWidget(self.delete_annotation_button)
        annotation_controls_layout.addWidget(self.ml_export_button)
        annotation_controls_layout.addWidget(self.detect_sequences_button)
        main_layout.addLayout(annotation_controls_layout)

        # Annotation list
        self.annotation_list = QTreeWidget()
        self.annotation_list.setHeaderLabels(["Frame", "Label", "BBox"])
        self.annotation_list.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.annotation_list.setContextMenuPolicy(Qt.CustomContextMenu)
        main_layout.addWidget(self.annotation_list)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # Set central widget layout
        central_widget.setLayout(main_layout)

        # Connect signals and slots
        self.timer.timeout.connect(self.next_frame)
        self.play_button.clicked.connect(self.play_animation)
        self.pause_button.clicked.connect(self.pause_animation)
        self.add_frame_button.clicked.connect(self.add_frame)
        self.remove_frame_button.clicked.connect(self.remove_frame)
        self.export_button.clicked.connect(self.export_selected_frames)
        self.speed_slider.valueChanged.connect(self.set_playback_speed)
        self.grid_slider.valueChanged.connect(self.adjust_grid)
        self.resolution_slider.valueChanged.connect(self.adjust_resolution)
        self.system_dropdown.currentTextChanged.connect(self.set_system_type)
        self.engine_dropdown.currentTextChanged.connect(self.set_export_engine)
        self.toggle_annotations_button.toggled.connect(self.toggle_annotations)
        self.delete_annotation_button.clicked.connect(self.delete_selected_annotations)
        self.ml_export_button.clicked.connect(self.export_ml_metadata)
        self.detect_sequences_button.clicked.connect(self.detect_animation_sequences)

        # Add a button to trigger the unpack_spritesheet method
        self.unpack_button = QPushButton("Unpack Spritesheet")
        self.unpack_button.clicked.connect(self.open_and_unpack_spritesheet)
        main_layout.addWidget(self.unpack_button)

    def play_animation(self):
        if self.frames:
            self.timer.start(100 // self.speed_slider.value())

    def pause_animation(self):
        self.timer.stop()

    def next_frame(self):
        if self.frames:
            self.current_frame_index = (self.current_frame_index + 1) % len(self.frames)
            self.update_preview()

    def update_preview(self):
        if self.frames:
            frame = self.frames[self.current_frame_index]
            # Convert the frame to QImage for display
            image = QImage(frame, frame.width(), frame.height(), QImage.Format_ARGB32)
            pixmap = QPixmap.fromImage(image)

            # Apply zoom
            scaled_pixmap = pixmap.scaled(pixmap.size() * self.zoom_factor, Qt.KeepAspectRatio, Qt.SmoothTransformation)

            self.preview_label.setPixmap(scaled_pixmap)

    def set_playback_speed(self, speed):
        interval = 100 // speed  # Calculate interval based on speed
        self.timer.setInterval(interval)

    def adjust_grid(self, value):
        # Adjust grid settings based on the slider value
        self.grid_size = value
        try:
            self.update_grid_overlay(self.grid_size)  # Call back-end logic
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to adjust grid: {str(e)}")

    def adjust_resolution(self, value):
        # Adjust resolution settings based on the slider value
        self.resolution_scale = value / 5  # Example scaling factor
        try:
            update_resolution_backend(self.resolution_scale)  # Call back-end logic
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to adjust resolution: {str(e)}")

    def set_system_type(self, system_type):
        # Update the UI and internal state based on the selected system type
        self.current_system = system_type
        self.load_system_schema(system_type)

    def update_grid_overlay(self, grid_size):
        """Update the grid overlay on the sprite sheet."""
        try:
            overlay = generate_grid_overlay(grid_size)
            self.preview_label.setPixmap(overlay)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update grid overlay: {str(e)}")

    def update_preview(self):
        """Update the preview based on resolution scaling."""
        try:
            scaled_preview = generate_scaled_preview(self.frames, self.resolution_scale)
            self.preview_label.setPixmap(scaled_preview)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update preview: {str(e)}")

    def load_system_schema(self, system_type):
        """Load and apply the schema for the selected system type."""
        try:
            schema = load_schema(system_type)
            apply_schema_to_editor(schema)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load system schema: {str(e)}")

    def smart_grid_alignment(self):
        """Automatically align the grid based on sprite positions."""
        try:
            align_grid_smartly(self.frames)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to align grid: {str(e)}")

    def auto_custom_grid(self):
        """Automatically generate a custom grid based on sprite dimensions."""
        try:
            custom_grid = generate_custom_grid(self.frames)
            self.grid_size = custom_grid
            self.update_grid_overlay()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate custom grid: {str(e)}")

    def export_to_engine(self):
        """Export the current sprite sheet to a game engine format."""
        try:
            export_spritesheet_to_engine(self.frames, self.current_system)
            QMessageBox.information(self, "Success", "Exported to game engine successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export to engine: {str(e)}")

    def export_to_gif(self):
        """Export the current animation to a GIF file."""
        try:
            gif_path = QFileDialog.getSaveFileName(self, "Export to GIF", "", "GIF Files (*.gif)")[0]
            if gif_path:
                export_animation_to_gif(self.frames, gif_path)
                QMessageBox.information(self, "Success", "Exported to GIF successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export to GIF: {str(e)}")

    def toggle_looping(self, enable):
        if enable:
            self.timer.start(100)  # Example interval
        else:
            self.timer.stop()

    def toggle_overlays(self, checked):
        # Toggle the visibility of overlays (e.g., grid, annotations)
        pass  # Implement overlay toggling logic

    def set_annotation_label(self, label):
        self.current_label = label

    def toggle_annotations(self, checked):
        self.show_annotations = checked
        # Update the annotation preview label visibility
        self.annotation_preview_label.setVisible(checked)

    def delete_selected_annotations(self):
        # Get selected items in the annotation list
        selected_items = self.annotation_list.selectedItems()
        for item in selected_items:
            # Remove the corresponding annotation from the list
            frame_index = int(item.text(0))
            self.annotations = [ann for ann in self.annotations if ann["frame_index"] != frame_index]
            # Remove the item from the tree widget
            self.annotation_list.takeTopLevelItem(self.annotation_list.indexOfTopLevelItem(item))

    def export_ml_metadata(self):
        # Implement ML metadata export logic
        pass

    def detect_animation_sequences(self):
        # Implement animation sequence detection logic
        pass

    def show_context_menu(self, pos):
        # Implement context menu for timeline (e.g., export to GIF)
        pass

    def generate_metadata_from_gif(self, file_path, frames):
        """
        Generate metadata for the imported GIF, including animation type detection and frame timing.
        """
        try:
            gif = Image.open(file_path)
            frame_durations = []
            while True:
                frame_durations.append(gif.info.get("duration", 100))  # Default to 100ms if duration is missing
                try:
                    gif.seek(gif.tell() + 1)
                except EOFError:
                    break

            # Detect animation type (placeholder logic)
            animation_type = "idle" if len(frames) < 10 else "walk"  # Example heuristic

            metadata = {
                "file_name": file_path,
                "frame_count": len(frames),
                "frame_dimensions": [
                    {"width": frame.width, "height": frame.height} for frame in frames
                ],
                "frame_durations": frame_durations,
                "animation_type": animation_type,
                "labels": []  # Placeholder for user-defined labels
            }

            # Validate metadata against schema
            if not self.validate_metadata(metadata):
                QMessageBox.warning(self, "Warning", "Metadata validation failed.")
                return

            # Save metadata to a JSON file
            metadata_path = file_path.replace(".gif", "_metadata.json")
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=4)
            logging.info(f"Metadata saved to {metadata_path}")
            QMessageBox.information(self, "Success", f"Metadata generated and saved to {metadata_path}.")
        except Exception as e:
            logging.error(f"Failed to generate metadata: {e}")
            QMessageBox.critical(self, "Error", f"Failed to generate metadata: {e}")

    def validate_metadata(self, metadata):
        """
        Validate metadata against the schema.
        """
        try:
            # Example validation logic
            if metadata["frame_count"] <= 0:
                logging.warning("Frame count must be greater than 0.")
                return False

            for frame in metadata["frame_dimensions"]:
                if frame["width"] <= 0 or frame["height"] <= 0:
                    logging.warning("Frame dimensions must be positive.")
                    return False

            if metadata["animation_type"] not in ["idle", "walk", "run", "attack"]:
                logging.warning("Invalid animation type detected.")
                return False

            return True
        except Exception as e:
            logging.error(f"Metadata validation failed: {e}")
            return False

    def add_frame(self):
        """Add a new frame to the animation."""
        logging.info("Adding a new frame to the animation.")
        # Placeholder logic for adding a frame
        self.frames.append(QPixmap(100, 100))  # Example: Add a blank frame
        self.timeline.addItem(f"Frame {len(self.frames)}")
        self.update_preview()

    def remove_frame(self):
        """Remove the selected frame from the animation."""
        logging.info("Removing the selected frame from the animation.")
        selected_items = self.timeline.selectedItems()
        if not selected_items:
            logging.warning("No frame selected for removal.")
            return

        for item in selected_items:
            row = self.timeline.row(item)
            self.timeline.takeItem(row)
            del self.frames[row]

        self.update_preview()

    def export_selected_frames(self):
        """Export the selected frames to a file."""
        logging.info("Exporting selected frames.")
        selected_items = self.timeline.selectedItems()
        if not selected_items:
            logging.warning("No frames selected for export.")
            return

        # Export selected frames to the chosen game engine format
        engine = self.engine_dropdown.currentText()
        try:
            export_frames_backend(self.selected_frames, engine)  # Call back-end logic
            QMessageBox.information(self, "Success", f"Frames exported to {engine} successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export frames: {str(e)}")

        for item in selected_items:
            row = self.timeline.row(item)
            frame = self.frames[row]
            # Placeholder logic for exporting a frame
            frame.save(f"exported_frame_{row}.png")

        logging.info("Selected frames exported successfully.")

    def populate_system_dropdown(self):
        """Populate the system dropdown with available options."""
        logging.info("Populating system dropdown with schema keys.")
        self.system_dropdown.clear()
        self.system_dropdown.addItems(PIXEL_ART_SCHEMA.keys())

    def set_export_engine(self, engine_name):
        logging.info(f"Export engine set to: {engine_name}")

    def unpack_spritesheet(self, image_path, background_color=(255, 255, 255)):
        """Unpack sprites from a spritesheet and display the regions."""
        image = Image.open(image_path).convert("RGBA")
        region = (0, 0, image.width, image.height)
        unpacker = RegionUnpacker(image, region, background_color)

        # Use the updated `unpack_region` method with threading and CUDA
        unpacker.unpack_region()

        # Display the unpacked regions
        for box in unpacker.boxes:
            print(f"Detected region: {box}")

        # Update the preview label with the unpacked image
        qt_image = QImage(image.tobytes(), image.width, image.height, QImage.Format_RGBA8888)
        pixmap = QPixmap.fromImage(qt_image)
        self.preview_label.setPixmap(pixmap)

        QMessageBox.information(self, "Unpack Complete", f"Detected {len(unpacker.boxes)} regions.")

    def open_and_unpack_spritesheet(self):
        """Open a file dialog to select a spritesheet and unpack it."""
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Spritesheet", "", "Images (*.png *.jpg *.bmp *.gif)", options=options)
        if file_path:
            self.unpack_spritesheet(file_path)

    def import_frames_action(self):
        # Open file dialog to select images
        file_paths, _ = QFileDialog.getOpenFileNames(self, "Import Frames", "", "Images (*.png *.jpg *.bmp)")
        if not file_paths:
            return

        self.import_frames.import_from_files(file_paths)
        self.spritesheet.frames.extend(self.import_frames.get_frames())
        QMessageBox.information(self, "Import Complete", f"Imported {len(file_paths)} frames.")

    def crop_frames_action(self):
        self.spritesheet.frames = self.crop_tool.crop_images(self.spritesheet, self.spritesheet.frames)
        QMessageBox.information(self, "Crop Complete", "Frames cropped successfully.")

    def repack_frames_action(self):
        output_image = self.repack_tool.repack_frames(self.spritesheet.frames)
        if output_image:
            save_path, _ = QFileDialog.getSaveFileName(self, "Save Repacked Spritesheet", "", "Images (*.png)")
            if save_path:
                self.repack_tool.save_repacked_image(output_image, save_path)
                QMessageBox.information(self, "Repack Complete", "Spritesheet repacked and saved successfully.")

    def load_image_action(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Load Image", "", "Images (*.png *.jpg *.bmp)")
        if file_path:
            self.image_annotation.load_image(file_path)

    def save_mask_action(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Mask", "", "Images (*.png)")
        if file_path:
            self.image_annotation.save_mask(file_path)

    def run_watershed_action(self):
        self.image_annotation.run_watershed()

    def load_sprite_sheet_action(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Load Sprite Sheet", "", "Images (*.png *.jpg *.bmp)")
        if file_path:
            self.sprite_sheet_box = SpriteSheetBox(file_path)
            self.update()

    def add_sprite_box_action(self):
        if self.sprite_sheet_box:
            # Example: Add a sprite box at the center of the sprite sheet
            self.sprite_sheet_box.add_sprite_box(0, 0, 50, 50)
            self.update()

    def add_image_action(self):
        file_paths, _ = QFileDialog.getOpenFileNames(self, "Add Images", "", "Images (*.png *.jpg *.bmp)")
        if file_paths:
            for file_path in file_paths:
                self.spritesheet_maker.add_image(file_path)
            QMessageBox.information(self, "Images Added", f"Added {len(file_paths)} images.")

    def export_spritesheet_action(self):
        output_path, _ = QFileDialog.getSaveFileName(self, "Export Spritesheet", "", "Images (*.png)")
        if output_path:
            self.spritesheet_maker.export_spritesheet(output_path)
            QMessageBox.information(self, "Export Complete", "Spritesheet exported successfully.")

    def load_metadata_action(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Load Metadata", "", "JSON Files (*.json)")
        if file_path:
            self.spritesheet_data = SpritesheetData(data_path=file_path)
            QMessageBox.information(self, "Metadata Loaded", "Metadata loaded successfully.")

    def save_metadata_action(self):
        if not self.spritesheet_data:
            QMessageBox.warning(self, "Error", "No metadata to save.")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "Save Metadata", "", "JSON Files (*.json)")
        if file_path:
            self.spritesheet_data.save_to_data(file_path)
            QMessageBox.information(self, "Metadata Saved", "Metadata saved successfully.")

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.sprite_sheet_box:
            painter = QPainter(self)
            self.sprite_sheet_box.draw(painter)

    def show_error_message(self):
        self.backend_api.show_error_message("Error Title", "Error Summary", "Error Details")
        QMessageBox.critical(self, "Error", "An error occurred. Check details.")

    def open_about_dialog(self):
        self.backend_api.open_about_dialog()
        QMessageBox.information(self, "About", "About dialog opened.")

    def import_gif(self, gif_path):
        """Import a GIF and generate metadata."""
        try:
            gif = Image.open(gif_path)
            if not gif.is_animated:
                QMessageBox.warning(self, "Invalid GIF", "The selected file is not an animated GIF.")
                return

            # Extract frames and metadata
            self.frames = []  # Reset frames
            durations = []
            for frame in range(gif.n_frames):
                print(f"Processing frame {frame + 1}/{gif.n_frames}")  # Debug statement
                gif.seek(frame)
                self.frames.append(gif.copy())
                durations.append(gif.info.get("duration", 100))
            print(f"Total frames extracted: {len(self.frames)}")  # Debug statement

            # Display the first frame as a preview
            first_frame = self.frames[0].convert("RGBA")
            qt_image = QImage(first_frame.tobytes(), first_frame.width, first_frame.height, QImage.Format_RGBA8888)
            pixmap = QPixmap.fromImage(qt_image)
            self.preview_label.setPixmap(pixmap)

            QMessageBox.information(self, "GIF Imported", f"Imported {len(self.frames)} frames with metadata.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to import GIF: {str(e)}")

def update_grid_overlay_backend(grid_size):
    # Logic to update the grid overlay on the sprite sheet
    print(f"Updating grid overlay with grid size: {grid_size}")
    # Implement the actual logic here

def update_resolution_backend(resolution_scale):
    # Logic to update the resolution scaling
    print(f"Updating resolution with scale: {resolution_scale}")
    # Implement the actual logic here

def export_frames_backend(selected_frames, engine):
    # Logic to export frames to the specified game engine
    print(f"Exporting {len(selected_frames)} frames to {engine}")
    # Implement the actual logic here

class AnnotationPreviewLabel(QLabel):
    """Custom QLabel for drawing and displaying annotations."""
    def __init__(self, parent=None):
        super().__init__("Animation Preview", parent)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedHeight(400)
        self.setStyleSheet("border: 1px solid gray;")
        self.setMouseTracking(True)
        self.drawing = False
        self.start_point = QPoint()
        self.end_point = QPoint()
        self.annotations = []  # List of dicts: {"bbox": QRect, "label": str, "frame_index": int}
        self.current_label = "character"
        self.show_annotations = True

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.pixmap():
            self.drawing = True
            self.start_point = event.pos()
            self.end_point = event.pos()

    def mouseMoveEvent(self, event):
        if self.drawing:
            self.end_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.drawing:
            self.drawing = False
            bbox = QRect(self.start_point, self.end_point).normalized()
            if bbox.width() > 5 and bbox.height() > 5:  # Minimum size to avoid accidental boxes
                self.annotations.append({
                    "bbox": bbox,
                    "label": self.current_label,
                    "frame_index": self.parent().current_frame_index
                })
                self.parent().update_annotation_list()
            self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.pixmap():
            return

        painter = QPainter(self)
        pen = QPen(QColor(255, 0, 0), 2)
        painter.setPen(pen)

        if self.drawing:
            painter.drawRect(QRect(self.start_point, self.end_point))

        if self.show_annotations:
            for annotation in self.annotations:
                if annotation["frame_index"] == self.parent().current_frame_index:
                    painter.drawRect(annotation["bbox"])
                    painter.drawText(annotation["bbox"].topLeft() + QPoint(5, -5), annotation["label"])

if __name__ == "__main__":
    app = QApplication(sys.argv)
    editor = AnimationEditor()
    editor.show()
    sys.exit(app.exec_())

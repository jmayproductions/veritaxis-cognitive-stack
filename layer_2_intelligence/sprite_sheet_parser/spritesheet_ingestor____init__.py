# Universal Sprite Sheet Ingestor package

# Import the pixel art schema for foundational laws and presets
import json

# Load the pixel art schema
with open("s:\\dev\\spritesheetparser\\spritesheet_ingestor\\pixel_art_schema.json", "r") as schema_file:
    PIXEL_ART_SCHEMA = json.load(schema_file)

# The PIXEL_ART_SCHEMA can now be used throughout the package for presets and rules

from .workflow import load_image, detect_format, remove_watermark, normalize_transparency, remove_artifacts, export_frames, export_metadata
from .slice import slice_blob, slice_grid, slice_blob_adaptive
from .ml_slicing import load_yolo_model, detect_sprites_yolo, slice_with_yolo
from .classify import classify_by_filename, classify_by_motion

__all__ = [
    "load_image", "detect_format", "remove_watermark", "normalize_transparency", "remove_artifacts",
    "export_frames", "export_metadata", "slice_blob", "slice_grid", "slice_blob_adaptive",
    "load_yolo_model", "detect_sprites_yolo", "slice_with_yolo", "classify_by_filename", "classify_by_motion"
]

from .ingest import load_image, detect_format
from .slice import slice_blob, slice_grid
from .export import export_frames
from .classify import classify_by_filename, classify_by_motion
from .metadata import export_metadata
from .repack import repack_frames
from .tag import tag_with_aseprite
from .utils import call_spritesheet_parser, call_spritesheet_processor
from .animation_preview import preview_animation
from .gif_extraction import extract_frames_from_gif
from .rom_extraction import extract_assets_from_rom
from .cleanup import remove_watermark, normalize_transparency, remove_artifacts
from .ml_export import export_to_coco
from .dataset_utils import split_dataset, augment_frame
import os
import numpy as np
from typing import List, Tuple
import cv2
import threading

def process_sprite_sheet(image_path, out_dir, grid_size=None, jar_path=None, use_aseprite=False, aseprite_exe="aseprite", aseprite_script=None):
    # Step 1: Load and detect format
    img = load_image(image_path)
    fmt = detect_format(img)
    print(f"Detected format: {fmt}")

    # Step 2: Slice
    if fmt == "blob":
        frames = slice_blob(img)
    elif fmt == "grid":
        if not grid_size:
            raise ValueError("Grid frame size required for grid-based sheets.")
        frames = slice_grid(img, grid_size)
    else:
        raise ValueError("Unknown format.")

    # Step 3: Export frames
    export_frames(frames, out_dir)
    frame_files = [os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.endswith('.png')]

    # Step 4: Classify
    labels = classify_by_filename(frame_files)
    motion_labels = classify_by_motion(frames)

    # Step 5: Export metadata
    export_metadata(frame_files, out_dir, labels=labels, timings=None, loop_type=None)

    # Step 6: Repack (optional)
    if jar_path:
        repack_frames(out_dir, out_dir + "_repacked", jar_path)

    # Step 7: Tag with Aseprite (optional)
    if use_aseprite and aseprite_script:
        for frame_file in frame_files:
            tag_with_aseprite(frame_file, aseprite_script, frame_file.replace('.png', '_tagged.png'), aseprite_exe)

    print(f"Processing complete. Frames and metadata in {out_dir}")

def process_sprite_sheet_with_java(image_path, out_dir, parser_jar, processor_jar):
    """Process sprite sheet using Java tools for parsing and repacking."""
    def parse():
        parsed_output_dir = f"{out_dir}_parsed"
        call_spritesheet_parser(image_path, parsed_output_dir, parser_jar)
        return parsed_output_dir

    def repack(parsed_output_dir):
        repacked_output_dir = f"{out_dir}_repacked"
        call_spritesheet_processor(parsed_output_dir, repacked_output_dir, processor_jar)
        print(f"Repacked frames in {repacked_output_dir}.")

    # Step 1: Parse sprite sheet in a separate thread
    parse_thread = threading.Thread(target=parse)
    parse_thread.start()
    parse_thread.join()  # Wait for parsing to complete

    # Step 2: Repack parsed frames in another thread
    parsed_output_dir = f"{out_dir}_parsed"
    repack_thread = threading.Thread(target=repack, args=(parsed_output_dir,))
    repack_thread.start()
    repack_thread.join()

    print(f"Processing complete. Parsed frames in {parsed_output_dir}.")

def process_and_preview_animation(frames: List[np.ndarray], frame_rate: int = 30):
    """Process frames and preview the animation."""
    if not frames:
        print("No frames to preview.")
        return

    print("Previewing animation...")
    preview_animation(frames, frame_rate=frame_rate)

def process_gif(gif_path: str, output_dir: str):
    """Process a GIF to extract frames."""
    print(f"Processing GIF: {gif_path}")
    frame_paths = extract_frames_from_gif(gif_path, output_dir)
    print(f"Extracted {len(frame_paths)} frames to {output_dir}.")

def process_rom(rom_path: str, output_dir: str, tool_path: str):
    """Process a ROM to extract assets."""
    print(f"Processing ROM: {rom_path}")
    extract_assets_from_rom(rom_path, output_dir, tool_path)
    print(f"Assets extracted to {output_dir}.")

def clean_sprite_sheet(image_path: str, output_path: str, watermark_region: Tuple[int, int, int, int] = None):
    """Clean a sprite sheet by removing watermarks, normalizing transparency, and removing artifacts."""
    print(f"Cleaning sprite sheet: {image_path}")

    # Load the image
    image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    if image is None:
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Remove watermark if region is provided
    if watermark_region:
        image = remove_watermark(image, watermark_region)

    # Normalize transparency
    image = normalize_transparency(image)

    # Remove artifacts
    image = remove_artifacts(image)

    # Save the cleaned image
    cv2.imwrite(output_path, image)
    print(f"Cleaned sprite sheet saved to {output_path}.")

def export_dataset_to_coco(frames: List[str], labels: List[str], output_path: str):
    """Export dataset to COCO format."""
    print("Exporting dataset to COCO format...")
    export_to_coco(frames, labels, output_path)
    print(f"Dataset exported to {output_path}.")

def split_and_augment_dataset(frames: List[str], labels: List[str], output_dir: str):
    """Split dataset into train/val/test and apply data augmentation."""
    print("Splitting dataset...")
    (train_frames, train_labels), (val_frames, val_labels), (test_frames, test_labels) = split_dataset(frames, labels)

    print("Applying data augmentation...")
    augmented_dir = os.path.join(output_dir, "augmented")
    for frame in train_frames:
        augment_frame(frame, augmented_dir)

    print("Dataset splitting and augmentation complete.")
    return {
        "train": (train_frames, train_labels),
        "val": (val_frames, val_labels),
        "test": (test_frames, test_labels)
    }

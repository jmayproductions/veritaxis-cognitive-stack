import subprocess
import os
import numpy as np
from typing import List, Tuple

def call_java_processor(jar_path: str, input_dir: str, output_dir: str, extra_args: str = ""):
    """Call the Java SpriteSheetProcessor.jar to repack frames."""
    cmd = f'java -jar "{jar_path}" "{input_dir}" "{output_dir}" {extra_args}'
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True)
    return result.returncode


def call_aseprite_tag(image_path: str, script_path: str, output_path: str, aseprite_exe: str = "aseprite"):
    """Call Aseprite for manual tagging via CLI script."""
    cmd = f'"{aseprite_exe}" -b "{image_path}" --script "{script_path}" --save-as "{output_path}"'
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True)
    return result.returncode


def validate_frames(frames: List[np.ndarray], min_size: Tuple[int, int] = (10, 10), max_size: Tuple[int, int] = (500, 500), aspect_ratio_range: Tuple[float, float] = (0.5, 2.0)) -> List[np.ndarray]:
    """Validate sliced frames based on size, aspect ratio, and pixel density."""
    valid_frames = []
    for frame in frames:
        h, w = frame.shape[:2]
        aspect_ratio = w / h if h > 0 else 0

        # Check size constraints
        if h < min_size[1] or w < min_size[0] or h > max_size[1] or w > max_size[0]:
            continue

        # Check aspect ratio constraints
        if aspect_ratio < aspect_ratio_range[0] or aspect_ratio > aspect_ratio_range[1]:
            continue

        # Check pixel density (non-transparent pixels for RGBA images)
        if frame.shape[2] == 4:  # RGBA
            alpha = frame[:, :, 3]
            if np.sum(alpha > 0) < 10:  # Minimum 10 non-transparent pixels
                continue

        valid_frames.append(frame)

    return valid_frames

def call_spritesheet_parser(input_path: str, output_path: str, jar_path: str):
    """Call the Java tool from spritesheet-parser-master."""
    if not os.path.exists(jar_path):
        raise FileNotFoundError(f"JAR not found: {jar_path}")
    cmd = f'java -jar "{jar_path}" "{input_path}" "{output_path}"'
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True)
    return result.returncode

def call_spritesheet_processor(input_dir: str, output_dir: str, jar_path: str):
    """Call the Java tool from SpriteSheetProcessor-master."""
    if not os.path.exists(jar_path):
        raise FileNotFoundError(f"JAR not found: {jar_path}")
    cmd = f'java -jar "{jar_path}" "{input_dir}" "{output_dir}"'
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True)
    return result.returncode

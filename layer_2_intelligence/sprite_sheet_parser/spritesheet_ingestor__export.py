import os
import cv2
import numpy as np
from typing import List

def export_frames(frames: List[np.ndarray], out_dir: str, prefix: str = "frame"):
    """Export frames as PNGs to the output directory."""
    os.makedirs(out_dir, exist_ok=True)
    for i, frame in enumerate(frames):
        out_path = os.path.join(out_dir, f"{prefix}_{i:03d}.png")
        cv2.imwrite(out_path, frame)

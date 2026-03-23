import os
import numpy as np
from typing import List
from spritesheet_ingestor import PIXEL_ART_SCHEMA
from spritesheet_ingestor.canvas_presets import CanvasPresets

def classify_by_filename(filenames: List[str]) -> List[str]:
    """Classify frames by filename heuristics (e.g., walk, idle, attack)."""
    labels = []
    for fname in filenames:
        if "walk" in fname.lower():
            labels.append("walk")
        elif "idle" in fname.lower():
            labels.append("idle")
        elif "attack" in fname.lower():
            labels.append("attack")
        else:
            labels.append("unknown")
    return labels


def classify_by_motion(frames: List[np.ndarray]) -> List[str]:
    """Classify frames by pixel difference (simple motion analysis)."""
    labels = ["start"]
    for i in range(1, len(frames)):
        diff = np.sum(np.abs(frames[i].astype(np.int32) - frames[i-1].astype(np.int32)))
        if diff > 10000:  # Threshold, tune as needed
            labels.append("motion")
        else:
            labels.append("static")
    return labels

# Example usage of PIXEL_ART_SCHEMA in classification
# Use schema tags to classify frames

# Example integration of CanvasPresets
# Use canvas presets to classify frames based on system-specific rules

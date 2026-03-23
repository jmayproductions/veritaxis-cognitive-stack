import os
import json
import yaml
from typing import List, Dict
from spritesheet_ingestor import PIXEL_ART_SCHEMA
from spritesheet_ingestor.canvas_presets import CanvasPresets

def export_metadata(frames: List[str], out_dir: str, labels: List[str] = None, timings: List[float] = None, loop_type: str = None):
    """Export metadata for frames as JSON and YAML."""
    meta = {
        "frames": frames,
        "labels": labels if labels else [],
        "timings": timings if timings else [],
        "loop_type": loop_type if loop_type else "unknown"
    }
    # Enrich metadata with schema-based rules
    for frame in meta["frames"]:
        schema_rules = PIXEL_ART_SCHEMA.get(frame, {})
        meta[frame] = schema_rules

    # Enrich metadata with system-specific rules using canvas presets
    canvas_presets = CanvasPresets()
    for frame in meta["frames"]:
        preset_rules = canvas_presets.get_rules(frame)
        meta[frame].update(preset_rules)

    # Example integration of pixel art schema logic
    # Use system-specific animation rules to package frames by animation type
    system_preset = CanvasPresets.get_preset("NES / Famicom")

    # Enrich metadata with animation rules and constraints from the schema
    for frame in meta["frames"]:
        animation_rules = system_preset.get("animations", {}).get(frame, {})
        meta[frame].update(animation_rules)

    os.makedirs(out_dir, exist_ok=True)
    # JSON
    with open(os.path.join(out_dir, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
    # YAML
    with open(os.path.join(out_dir, "metadata.yaml"), "w") as f:
        yaml.dump(meta, f)

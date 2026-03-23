from .utils import call_aseprite_tag
import os

def tag_with_aseprite(image_path: str, script_path: str, output_path: str, aseprite_exe: str = "aseprite"):
    """Tag frames/animations using Aseprite CLI."""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
    if not os.path.exists(script_path):
        raise FileNotFoundError(f"Script not found: {script_path}")
    return call_aseprite_tag(image_path, script_path, output_path, aseprite_exe)

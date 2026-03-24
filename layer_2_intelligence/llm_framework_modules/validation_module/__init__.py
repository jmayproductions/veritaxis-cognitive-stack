"""
Validation Module
=================

Image drift checking and style validation utilities.
"""

from pathlib import Path
import importlib.util

_module_dir = Path(__file__).parent

def _load_module(name):
    """Dynamically load a module from this package."""
    module_path = _module_dir / f"{name}.py"
    if module_path.exists():
        spec = importlib.util.spec_from_file_location(name, module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    return None

def get_image_drift_checker():
    """Get image drift validation system."""
    module = _load_module("image_drift_checker")
    return module

def get_style_validator():
    """Get style validation system."""
    module = _load_module("style_validator")
    return module

__all__ = [
    'get_image_drift_checker',
    'get_style_validator',
]

__version__ = "1.0.0"

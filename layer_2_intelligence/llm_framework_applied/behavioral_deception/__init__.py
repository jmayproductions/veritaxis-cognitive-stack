"""
Behavioral Deception Module
===========================

Front company detection and information warfare pattern analysis.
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

def get_front_company_detector():
    """Get front company detection system."""
    module = _load_module("front_company_detection")
    return module

__all__ = [
    'get_front_company_detector',
]

__version__ = "1.0.0"

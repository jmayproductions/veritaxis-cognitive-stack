"""
Logical Reasoning Module
========================

Provides argument structure analysis, fallacy detection, and reasoning validation.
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

# Lazy loading for submodules
def get_argument_analyzer():
    """Get argument structure analyzer."""
    module = _load_module("argument_analyzer")
    return module

def get_fallacy_detector():
    """Get fallacy detection engine."""
    module = _load_module("fallacy_detector")
    return module

def get_reasoning_validator():
    """Get reasoning validation system."""
    module = _load_module("reasoning_validator")
    return module

__all__ = [
    'get_argument_analyzer',
    'get_fallacy_detector', 
    'get_reasoning_validator',
]

__version__ = "1.0.0"

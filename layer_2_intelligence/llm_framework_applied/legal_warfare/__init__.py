"""
Legal Warfare Module
====================

Humanitarian law weaponization analysis and lawfare detection.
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

def get_humanitarian_law_analyzer():
    """Get humanitarian law weaponization analyzer."""
    module = _load_module("humanitarian_law_weaponization")
    return module

__all__ = [
    'get_humanitarian_law_analyzer',
]

__version__ = "1.0.0"

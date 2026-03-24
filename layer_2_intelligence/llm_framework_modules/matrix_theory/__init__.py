"""
Matrix Theory Module
====================

Pure Python matrix decompositions (LU, QR, Cholesky), SVD, eigenvalue problems.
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
def get_decompositions():
    """Get matrix decomposition utilities (LU, QR, Cholesky)."""
    module = _load_module("decompositions")
    return module

def get_svd():
    """Get SVD (Singular Value Decomposition) utilities."""
    module = _load_module("svd")
    return module

def get_eigenvalue_solver():
    """Get eigenvalue problem solver."""
    module = _load_module("eigenvalue")
    return module

__all__ = [
    'get_decompositions',
    'get_svd', 
    'get_eigenvalue_solver',
]

__version__ = "1.0.0"

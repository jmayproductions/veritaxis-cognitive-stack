"""
Blender Agent - Automation orchestration system.

This is the package entry point when installed via pip.
"""

__version__ = "1.0.0"
__author__ = "Blender Agent Team"

from .cli import main

__all__ = ["main", "__version__"]

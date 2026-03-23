"""
Blender Agent CLI - Package wrapper.

Provides the 'blender-agent' command when installed via pip.
"""

import sys
from pathlib import Path

# Add the parent directory to path for imports
_package_root = Path(__file__).parent.parent
sys.path.insert(0, str(_package_root))

# Import main from the actual cli module
from cli import main

__all__ = ["main"]

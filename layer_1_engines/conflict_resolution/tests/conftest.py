"""
Test configuration for conflict_resolution.

Adds the conflict_resolution package directory to sys.path so that
bare imports like `from conflict_models import ...` resolve correctly
when tests run from the tests/ directory.
"""

import sys
import os

# Add the conflict_resolution package directory to path
# so test files can use: from conflict_models import ...
_pkg_dir = os.path.join(os.path.dirname(__file__), "..", "conflict_resolution")
if _pkg_dir not in sys.path:
    sys.path.insert(0, os.path.abspath(_pkg_dir))

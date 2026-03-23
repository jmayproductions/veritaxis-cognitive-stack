"""
Test configuration for conflict_resolution.

Bootstraps the `conflict_resolution` package and creates bare-name aliases
so tests can use either:
  - bare imports: `from conflict_models import ...`
  - package imports: `from conflict_resolution.conflict_models import ...`
"""

import sys
import os
import importlib
import importlib.util

_here = os.path.dirname(os.path.abspath(__file__))
_pkg_dir = os.path.abspath(os.path.join(_here, "..", "conflict_resolution"))
_parent_dir = os.path.abspath(os.path.join(_here, ".."))

# Add parent so `conflict_resolution` is importable as a package
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)


def _bootstrap_conflict_resolution():
    """Register conflict_resolution and bare-name aliases before any test imports."""
    if "conflict_resolution" not in sys.modules:
        spec = importlib.util.spec_from_file_location(
            "conflict_resolution",
            os.path.join(_pkg_dir, "__init__.py"),
            submodule_search_locations=[_pkg_dir],
        )
        mod = importlib.util.module_from_spec(spec)
        mod.__path__ = [_pkg_dir]
        mod.__package__ = "conflict_resolution"
        sys.modules["conflict_resolution"] = mod
        spec.loader.exec_module(mod)

    # Create bare-name aliases for every submodule so that
    # `from conflict_models import X` works in tests
    pkg = sys.modules["conflict_resolution"]
    for fname in os.listdir(_pkg_dir):
        if not fname.endswith(".py") or fname.startswith("_"):
            continue
        bare_name = fname[:-3]  # strip .py
        full_name = f"conflict_resolution.{bare_name}"
        if bare_name not in sys.modules:
            try:
                submod = importlib.import_module(full_name)
                sys.modules[bare_name] = submod
            except Exception:
                pass  # skip unimportable submodules silently


_bootstrap_conflict_resolution()

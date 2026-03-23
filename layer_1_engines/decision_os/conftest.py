"""
conftest.py — bootstraps 'decisionos' module alias pointing at the
decision_os directory, before any test imports run.

The package was authored expecting its install name ('decisionos') to match
its directory name, but the directory is 'decision_os'.  We fix this by
manually registering a module spec for 'decisionos' that loads from this
directory, and registering it in sys.modules BEFORE exec_module runs —
which breaks the circular import (decision_os internals do
`from decisionos.core.x import …`).
"""
import sys
import importlib.util
from pathlib import Path

_here = Path(__file__).parent          # …/layer_1_engines/decision_os

def _bootstrap_decisionos():
    if "decisionos" in sys.modules:
        return

    spec = importlib.util.spec_from_file_location(
        "decisionos",
        _here / "__init__.py",
        submodule_search_locations=[str(_here)],
    )
    mod = importlib.util.module_from_spec(spec)
    mod.__path__ = [str(_here)]
    mod.__package__ = "decisionos"

    # Register BEFORE exec_module to break the self-referencing circular import
    sys.modules["decisionos"] = mod
    spec.loader.exec_module(mod)          # type: ignore[union-attr]

_bootstrap_decisionos()

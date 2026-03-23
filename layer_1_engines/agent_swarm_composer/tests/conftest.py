"""
Conftest for agent_swarm_composer tests.
"""
import sys
from pathlib import Path

_engine_root = Path(__file__).resolve().parent.parent.parent
if str(_engine_root) not in sys.path:
    sys.path.insert(0, str(_engine_root))

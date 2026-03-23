"""
Conftest for agent_mining_engine tests.
Adds the engine root to sys.path so imports resolve correctly.
"""
import sys
from pathlib import Path

# s:\Stack Template\module_bench\thinking_module\thinking_types\layer_1_engines\
_engine_root = Path(__file__).resolve().parent.parent.parent
if str(_engine_root) not in sys.path:
    sys.path.insert(0, str(_engine_root))

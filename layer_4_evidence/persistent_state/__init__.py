# PSE v1.0 — Persistent State Engine (M-186)
# Source: state_manager.py (base dir)
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.dirname(__file__)))))

from state_manager import (
    StateManager,
    NarrativeLifecycle,
    NarrativeRecord,
    UserProfile,
    MemoryBlock,
    StateUpdateAck,
    SessionCache,
)

# Registry alias
PersistentStateEngine = StateManager

__all__ = [
    "PersistentStateEngine",
    "StateManager",
    "NarrativeLifecycle",
    "NarrativeRecord",
    "UserProfile",
    "MemoryBlock",
    "StateUpdateAck",
    "SessionCache",
]

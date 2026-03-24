# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Node State
# ═══════════════════════════════════════════════════════════════════════════════

"""
Node state management.

Manages state for distributed nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class NodeState(Enum):
    """Node lifecycle states."""
    INITIALIZING = "initializing"
    STARTING = "starting"
    RUNNING = "running"
    DEGRADED = "degraded"
    STOPPING = "stopping"
    STOPPED = "stopped"
    FAILED = "failed"
    MAINTENANCE = "maintenance"


class StateTransition(Enum):
    """Valid state transitions."""
    START = "start"
    READY = "ready"
    DEGRADE = "degrade"
    RECOVER = "recover"
    STOP = "stop"
    FAIL = "fail"
    MAINTAIN = "maintain"
    RESUME = "resume"


# State machine definition
STATE_TRANSITIONS = {
    NodeState.INITIALIZING: {
        StateTransition.READY: NodeState.RUNNING,
        StateTransition.FAIL: NodeState.FAILED,
    },
    NodeState.STARTING: {
        StateTransition.READY: NodeState.RUNNING,
        StateTransition.FAIL: NodeState.FAILED,
    },
    NodeState.RUNNING: {
        StateTransition.DEGRADE: NodeState.DEGRADED,
        StateTransition.STOP: NodeState.STOPPING,
        StateTransition.FAIL: NodeState.FAILED,
        StateTransition.MAINTAIN: NodeState.MAINTENANCE,
    },
    NodeState.DEGRADED: {
        StateTransition.RECOVER: NodeState.RUNNING,
        StateTransition.STOP: NodeState.STOPPING,
        StateTransition.FAIL: NodeState.FAILED,
    },
    NodeState.STOPPING: {
        StateTransition.READY: NodeState.STOPPED,
        StateTransition.FAIL: NodeState.FAILED,
    },
    NodeState.STOPPED: {
        StateTransition.START: NodeState.STARTING,
    },
    NodeState.FAILED: {
        StateTransition.START: NodeState.STARTING,
    },
    NodeState.MAINTENANCE: {
        StateTransition.RESUME: NodeState.RUNNING,
        StateTransition.FAIL: NodeState.FAILED,
    },
}


@dataclass
class StateChange:
    """State change record."""
    from_state: NodeState
    to_state: NodeState
    transition: StateTransition
    timestamp: datetime = field(default_factory=datetime.now)
    reason: Optional[str] = None


class NodeStateManager:
    """
    Node state manager.
    
    Manages state machine for a node.
    """
    
    def __init__(
        self,
        node_id: str,
        initial_state: NodeState = NodeState.INITIALIZING,
    ):
        self._node_id = node_id
        self._state = initial_state
        self._history: List[StateChange] = []
        
        # State data
        self._state_data: Dict[str, Any] = {}
        self._version = 0
        
        # Statistics
        self._stats = {
            "transitions": 0,
            "failed_transitions": 0,
        }
    
    @property
    def state(self) -> NodeState:
        """Get current state."""
        return self._state
    
    @property
    def version(self) -> int:
        """Get state version."""
        return self._version
    
    def transition(
        self,
        transition: StateTransition,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute state transition."""
        valid_transitions = STATE_TRANSITIONS.get(self._state, {})
        
        if transition not in valid_transitions:
            self._stats["failed_transitions"] += 1
            return {
                "transitioned": False,
                "reason": f"invalid_transition_{transition.value}_from_{self._state.value}",
            }
        
        new_state = valid_transitions[transition]
        old_state = self._state
        
        # Record change
        change = StateChange(
            from_state=old_state,
            to_state=new_state,
            transition=transition,
            reason=reason,
        )
        self._history.append(change)
        
        # Update state
        self._state = new_state
        self._version += 1
        self._stats["transitions"] += 1
        
        return {
            "transitioned": True,
            "from": old_state.value,
            "to": new_state.value,
            "version": self._version,
        }
    
    def set_data(
        self,
        key: str,
        value: Any,
    ) -> Dict[str, Any]:
        """Set state data."""
        self._state_data[key] = value
        self._version += 1
        
        return {
            "key": key,
            "version": self._version,
        }
    
    def get_data(
        self,
        key: Optional[str] = None,
    ) -> Any:
        """Get state data."""
        if key:
            return self._state_data.get(key)
        return self._state_data.copy()
    
    def merge(
        self,
        other_data: Dict[str, Any],
        other_version: int,
    ) -> Dict[str, Any]:
        """Merge state from another node."""
        if other_version <= self._version:
            return {
                "merged": False,
                "reason": "stale_version",
            }
        
        self._state_data.update(other_data)
        self._version = other_version
        
        return {
            "merged": True,
            "version": self._version,
        }
    
    def get_history(
        self,
        limit: int = 10,
    ) -> List[StateChange]:
        """Get state history."""
        return self._history[-limit:]
    
    def is_running(self) -> bool:
        """Check if node is running."""
        return self._state == NodeState.RUNNING
    
    def is_healthy(self) -> bool:
        """Check if node is healthy."""
        return self._state in (NodeState.RUNNING, NodeState.DEGRADED)
    
    def is_available(self) -> bool:
        """Check if node is available for work."""
        return self._state == NodeState.RUNNING
    
    def snapshot(self) -> Dict[str, Any]:
        """Create state snapshot."""
        return {
            "node_id": self._node_id,
            "state": self._state.value,
            "version": self._version,
            "data": self._state_data.copy(),
            "timestamp": datetime.now().isoformat(),
        }
    
    def restore(
        self,
        snapshot: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Restore from snapshot."""
        self._state = NodeState(snapshot["state"])
        self._version = snapshot["version"]
        self._state_data = snapshot.get("data", {})
        
        return {
            "restored": True,
            "version": self._version,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get state manager statistics."""
        return {
            "node_id": self._node_id,
            "current_state": self._state.value,
            "version": self._version,
            "history_length": len(self._history),
            **self._stats,
        }

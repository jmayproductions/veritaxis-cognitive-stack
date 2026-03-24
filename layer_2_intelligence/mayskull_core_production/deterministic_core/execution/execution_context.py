# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Context
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid
import copy


class ContextScope(str, Enum):
    """Context scope levels."""
    GLOBAL = "global"
    SESSION = "session"
    EXECUTION = "execution"
    STEP = "step"


@dataclass
class ContextSnapshot:
    """Snapshot of context state."""
    snapshot_id: str
    scope: ContextScope
    state: Dict[str, Any]
    timestamp: datetime


class ExecutionContext:
    """
    Execution context for deterministic operations.
    
    Provides:
    - Scoped state management
    - Context propagation
    - Snapshot/restore
    - Isolation
    """
    
    def __init__(
        self,
        execution_id: Optional[str] = None,
        parent: Optional[ExecutionContext] = None,
    ):
        self._execution_id = execution_id or str(uuid.uuid4())
        self._parent = parent
        self._scope = ContextScope.EXECUTION
        self._state: Dict[str, Any] = {}
        self._metadata: Dict[str, Any] = {}
        self._created_at = datetime.now()
        self._snapshots: List[ContextSnapshot] = []
        self._children: List[ExecutionContext] = []
        self._frozen = False
    
    @property
    def execution_id(self) -> str:
        return self._execution_id
    
    @property
    def scope(self) -> ContextScope:
        return self._scope
    
    @property
    def created_at(self) -> datetime:
        return self._created_at
    
    def set(self, key: str, value: Any) -> None:
        """Set a context value."""
        if self._frozen:
            raise RuntimeError("Context is frozen")
        self._state[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a context value, checking parent if not found."""
        if key in self._state:
            return self._state[key]
        if self._parent:
            return self._parent.get(key, default)
        return default
    
    def has(self, key: str) -> bool:
        """Check if key exists in context or parent."""
        if key in self._state:
            return True
        if self._parent:
            return self._parent.has(key)
        return False
    
    def delete(self, key: str) -> bool:
        """Delete a key from context."""
        if self._frozen:
            raise RuntimeError("Context is frozen")
        if key in self._state:
            del self._state[key]
            return True
        return False
    
    def set_metadata(self, key: str, value: Any) -> None:
        """Set metadata."""
        self._metadata[key] = value
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata."""
        return self._metadata.get(key, default)
    
    def create_child(self, scope: ContextScope = ContextScope.STEP) -> ExecutionContext:
        """Create a child context."""
        child = ExecutionContext(
            execution_id=f"{self._execution_id}:{uuid.uuid4().hex[:8]}",
            parent=self,
        )
        child._scope = scope
        self._children.append(child)
        return child
    
    def snapshot(self) -> ContextSnapshot:
        """Create a snapshot of current state."""
        snap = ContextSnapshot(
            snapshot_id=str(uuid.uuid4()),
            scope=self._scope,
            state=copy.deepcopy(self._state),
            timestamp=datetime.now(),
        )
        self._snapshots.append(snap)
        return snap
    
    def restore(self, snapshot: ContextSnapshot) -> None:
        """Restore from a snapshot."""
        if self._frozen:
            raise RuntimeError("Context is frozen")
        self._state = copy.deepcopy(snapshot.state)
    
    def freeze(self) -> None:
        """Freeze context (make immutable)."""
        self._frozen = True
    
    def unfreeze(self) -> None:
        """Unfreeze context."""
        self._frozen = False
    
    @property
    def is_frozen(self) -> bool:
        return self._frozen
    
    def merge(self, other: ExecutionContext) -> None:
        """Merge another context into this one."""
        if self._frozen:
            raise RuntimeError("Context is frozen")
        self._state.update(other._state)
    
    def get_all(self, include_parent: bool = False) -> Dict[str, Any]:
        """Get all context values."""
        if include_parent and self._parent:
            result = self._parent.get_all(include_parent=True)
            result.update(self._state)
            return result
        return copy.deepcopy(self._state)
    
    def clear(self) -> None:
        """Clear all context values."""
        if self._frozen:
            raise RuntimeError("Context is frozen")
        self._state.clear()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "execution_id": self._execution_id,
            "scope": self._scope.value,
            "state": copy.deepcopy(self._state),
            "metadata": copy.deepcopy(self._metadata),
            "created_at": self._created_at.isoformat(),
            "frozen": self._frozen,
            "snapshots_count": len(self._snapshots),
            "children_count": len(self._children),
        }
    
    def __enter__(self) -> ExecutionContext:
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        pass

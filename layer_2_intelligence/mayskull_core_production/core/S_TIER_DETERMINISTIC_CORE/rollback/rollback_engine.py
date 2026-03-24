# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Rollback Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid
import copy


class RollbackType(str, Enum):
    """Types of rollback operations."""
    FULL = "full"           # Complete state rollback
    PARTIAL = "partial"     # Selective rollback
    INCREMENTAL = "incremental"  # Step-by-step rollback


@dataclass
class RollbackPoint:
    """A point that can be rolled back to."""
    point_id: str
    name: str
    created_at: datetime
    state: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RollbackResult:
    """Result of a rollback operation."""
    result_id: str
    success: bool
    rollback_type: RollbackType
    from_point: str
    to_point: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    changes_reverted: int = 0
    errors: List[str] = field(default_factory=list)


class RollbackEngine:
    """
    Manages rollback operations for deterministic execution.
    
    Provides:
    - State checkpoints
    - Rollback operations
    - Change tracking
    """
    
    def __init__(self, max_points: int = 100):
        self._max_points = max_points
        self._points: Dict[str, RollbackPoint] = {}
        self._point_order: List[str] = []
        self._results: List[RollbackResult] = []
        self._current_state: Dict[str, Any] = {}
    
    def create_point(
        self,
        name: str,
        state: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RollbackPoint:
        """Create a rollback point."""
        state = state or copy.deepcopy(self._current_state)
        
        point = RollbackPoint(
            point_id=str(uuid.uuid4()),
            name=name,
            created_at=datetime.now(),
            state=copy.deepcopy(state),
            metadata=metadata or {},
        )
        
        self._points[point.point_id] = point
        self._point_order.append(point.point_id)
        
        # Enforce max points limit
        while len(self._point_order) > self._max_points:
            old_id = self._point_order.pop(0)
            del self._points[old_id]
        
        return point
    
    def get_point(self, point_id: str) -> Optional[RollbackPoint]:
        """Get a rollback point by ID."""
        return self._points.get(point_id)
    
    def get_point_by_name(self, name: str) -> Optional[RollbackPoint]:
        """Get the most recent point with a given name."""
        for point_id in reversed(self._point_order):
            point = self._points.get(point_id)
            if point and point.name == name:
                return point
        return None
    
    def rollback(
        self,
        to_point_id: str,
        rollback_type: RollbackType = RollbackType.FULL,
        keys: Optional[List[str]] = None,
    ) -> RollbackResult:
        """
        Rollback to a specific point.
        
        Args:
            to_point_id: Point ID to rollback to
            rollback_type: Type of rollback
            keys: Keys to rollback (for partial)
            
        Returns:
            RollbackResult
        """
        result = RollbackResult(
            result_id=str(uuid.uuid4()),
            success=False,
            rollback_type=rollback_type,
            from_point="current",
            to_point=to_point_id,
            started_at=datetime.now(),
        )
        
        target = self._points.get(to_point_id)
        if not target:
            result.errors.append(f"Point not found: {to_point_id}")
            result.completed_at = datetime.now()
            self._results.append(result)
            return result
        
        try:
            if rollback_type == RollbackType.FULL:
                changes = self._full_rollback(target)
            elif rollback_type == RollbackType.PARTIAL:
                changes = self._partial_rollback(target, keys or [])
            else:
                changes = self._incremental_rollback(target)
            
            result.success = True
            result.changes_reverted = changes
            
        except Exception as e:
            result.errors.append(str(e))
        
        result.completed_at = datetime.now()
        self._results.append(result)
        return result
    
    def _full_rollback(self, target: RollbackPoint) -> int:
        """Perform a full state rollback."""
        old_state = self._current_state
        self._current_state = copy.deepcopy(target.state)
        
        # Count changes
        changes = 0
        all_keys = set(old_state.keys()) | set(target.state.keys())
        for key in all_keys:
            if old_state.get(key) != target.state.get(key):
                changes += 1
        
        return changes
    
    def _partial_rollback(
        self,
        target: RollbackPoint,
        keys: List[str],
    ) -> int:
        """Perform a partial state rollback."""
        changes = 0
        
        for key in keys:
            if key in target.state:
                if self._current_state.get(key) != target.state[key]:
                    self._current_state[key] = copy.deepcopy(target.state[key])
                    changes += 1
            elif key in self._current_state:
                del self._current_state[key]
                changes += 1
        
        return changes
    
    def _incremental_rollback(self, target: RollbackPoint) -> int:
        """Perform incremental rollback through points."""
        target_idx = self._point_order.index(target.point_id)
        changes = 0
        
        # Rollback through each point
        for point_id in reversed(self._point_order[target_idx + 1:]):
            point = self._points[point_id]
            changes += self._full_rollback(point)
        
        # Final rollback to target
        changes += self._full_rollback(target)
        return changes
    
    def set_state(self, key: str, value: Any) -> None:
        """Set a state value."""
        self._current_state[key] = copy.deepcopy(value)
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """Get a state value."""
        return copy.deepcopy(self._current_state.get(key, default))
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get current state."""
        return copy.deepcopy(self._current_state)
    
    def list_points(self, limit: int = 50) -> List[RollbackPoint]:
        """List rollback points."""
        points = [self._points[pid] for pid in self._point_order if pid in self._points]
        return points[-limit:]
    
    def delete_point(self, point_id: str) -> bool:
        """Delete a rollback point."""
        if point_id in self._points:
            del self._points[point_id]
            self._point_order.remove(point_id)
            return True
        return False
    
    def clear_history(self, keep_latest: int = 5) -> int:
        """Clear old rollback points."""
        removed = 0
        while len(self._point_order) > keep_latest:
            old_id = self._point_order.pop(0)
            if old_id in self._points:
                del self._points[old_id]
                removed += 1
        return removed
    
    def get_results(self, limit: int = 100) -> List[RollbackResult]:
        """Get rollback results."""
        return self._results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rollback statistics."""
        successful = sum(1 for r in self._results if r.success)
        return {
            "total_points": len(self._points),
            "max_points": self._max_points,
            "total_rollbacks": len(self._results),
            "successful_rollbacks": successful,
            "current_state_keys": len(self._current_state),
        }

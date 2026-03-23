# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Restore Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import copy


class RestoreMode(str, Enum):
    """Restore operation modes."""
    FULL = "full"           # Full state restore
    PARTIAL = "partial"     # Selective restore
    MERGE = "merge"         # Merge with current
    OVERLAY = "overlay"     # Overlay on current


@dataclass
class RestorePoint:
    """A point that can be restored to."""
    restore_id: str
    snapshot_id: str
    timestamp: datetime
    name: str
    state_hash: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RestoreResult:
    """Result of a restore operation."""
    success: bool
    restore_id: str
    snapshot_id: str
    mode: RestoreMode
    restored_components: List[str] = field(default_factory=list)
    skipped_components: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    duration_ms: float = 0.0


class RestoreEngine:
    """
    Restores execution state from snapshots.
    
    Enables:
    - Full state restoration
    - Partial/selective restore
    - State merging
    - Recovery from failures
    """
    
    def __init__(self):
        self._restore_points: Dict[str, RestorePoint] = {}
        self._restore_history: List[RestoreResult] = []
        self._restore_handlers: Dict[str, Callable] = {}
    
    def create_restore_point(
        self,
        snapshot_id: str,
        state_hash: str,
        name: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RestorePoint:
        """Create a named restore point."""
        import uuid
        
        restore_id = str(uuid.uuid4())
        
        point = RestorePoint(
            restore_id=restore_id,
            snapshot_id=snapshot_id,
            timestamp=datetime.now(),
            name=name,
            state_hash=state_hash,
            metadata=metadata or {},
        )
        
        self._restore_points[restore_id] = point
        
        return point
    
    def register_handler(
        self,
        component: str,
        handler: Callable,
    ) -> None:
        """Register a restore handler for a component."""
        self._restore_handlers[component] = handler
    
    async def restore(
        self,
        snapshot: Any,
        context: Any,
        mode: RestoreMode = RestoreMode.FULL,
        components: Optional[List[str]] = None,
    ) -> RestoreResult:
        """
        Restore state from a snapshot.
        
        Args:
            snapshot: Snapshot to restore from
            context: Execution context to restore into
            mode: Restore mode
            components: Optional list of components to restore
            
        Returns:
            RestoreResult with details
        """
        import time
        import uuid
        
        start_time = time.time()
        restore_id = str(uuid.uuid4())
        
        restored = []
        skipped = []
        errors = []
        
        # Determine components to restore
        all_components = [
            'input_state', 'agents_state', 'memory_state',
            'tools_state', 'model_state', 'pipeline_state',
        ]
        
        if components:
            target_components = [c for c in components if c in all_components]
        else:
            target_components = all_components
        
        try:
            for comp in target_components:
                try:
                    await self._restore_component(
                        snapshot, context, comp, mode
                    )
                    restored.append(comp)
                except Exception as e:
                    errors.append(f"{comp}: {str(e)}")
                    skipped.append(comp)
            
            # Track skipped components
            for comp in all_components:
                if comp not in target_components:
                    skipped.append(comp)
            
            duration_ms = (time.time() - start_time) * 1000
            
            result = RestoreResult(
                success=len(errors) == 0,
                restore_id=restore_id,
                snapshot_id=getattr(snapshot, 'snapshot_id', ''),
                mode=mode,
                restored_components=restored,
                skipped_components=skipped,
                errors=errors,
                duration_ms=duration_ms,
            )
            
            self._restore_history.append(result)
            return result
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            errors.append(str(e))
            
            result = RestoreResult(
                success=False,
                restore_id=restore_id,
                snapshot_id=getattr(snapshot, 'snapshot_id', ''),
                mode=mode,
                restored_components=restored,
                skipped_components=skipped,
                errors=errors,
                duration_ms=duration_ms,
            )
            
            self._restore_history.append(result)
            return result
    
    async def _restore_component(
        self,
        snapshot: Any,
        context: Any,
        component: str,
        mode: RestoreMode,
    ) -> None:
        """Restore a single component."""
        # Get snapshot data
        snapshot_data = getattr(snapshot, component, {})
        
        # Use registered handler if available
        if component in self._restore_handlers:
            handler = self._restore_handlers[component]
            result = handler(context, snapshot_data, mode)
            if hasattr(result, '__await__'):
                await result
            return
        
        # Default restoration logic
        if mode == RestoreMode.FULL:
            await self._full_restore(context, component, snapshot_data)
        elif mode == RestoreMode.PARTIAL:
            await self._partial_restore(context, component, snapshot_data)
        elif mode == RestoreMode.MERGE:
            await self._merge_restore(context, component, snapshot_data)
        elif mode == RestoreMode.OVERLAY:
            await self._overlay_restore(context, component, snapshot_data)
    
    async def _full_restore(
        self,
        context: Any,
        component: str,
        data: Dict[str, Any],
    ) -> None:
        """Full replacement restore."""
        setter_name = f"set_{component}"
        if hasattr(context, setter_name):
            setter = getattr(context, setter_name)
            result = setter(copy.deepcopy(data))
            if hasattr(result, '__await__'):
                await result
    
    async def _partial_restore(
        self,
        context: Any,
        component: str,
        data: Dict[str, Any],
    ) -> None:
        """Partial restore - only restore specified keys."""
        # Same as full for now, but could be enhanced
        await self._full_restore(context, component, data)
    
    async def _merge_restore(
        self,
        context: Any,
        component: str,
        data: Dict[str, Any],
    ) -> None:
        """Merge restore - combine with existing state."""
        getter_name = f"get_{component}"
        setter_name = f"set_{component}"
        
        if hasattr(context, getter_name) and hasattr(context, setter_name):
            getter = getattr(context, getter_name)
            current = getter()
            if hasattr(current, '__await__'):
                current = await current
            
            # Merge
            merged = {**current, **data}
            
            setter = getattr(context, setter_name)
            result = setter(merged)
            if hasattr(result, '__await__'):
                await result
    
    async def _overlay_restore(
        self,
        context: Any,
        component: str,
        data: Dict[str, Any],
    ) -> None:
        """Overlay restore - only fill missing values."""
        getter_name = f"get_{component}"
        setter_name = f"set_{component}"
        
        if hasattr(context, getter_name) and hasattr(context, setter_name):
            getter = getattr(context, getter_name)
            current = getter()
            if hasattr(current, '__await__'):
                current = await current
            
            # Overlay - only add missing keys
            overlaid = copy.deepcopy(data)
            for key, value in current.items():
                overlaid[key] = value
            
            setter = getattr(context, setter_name)
            result = setter(overlaid)
            if hasattr(result, '__await__'):
                await result
    
    def get_restore_point(self, restore_id: str) -> Optional[RestorePoint]:
        """Get a restore point by ID."""
        return self._restore_points.get(restore_id)
    
    def get_restore_points_by_name(self, name: str) -> List[RestorePoint]:
        """Get restore points by name."""
        return [
            rp for rp in self._restore_points.values()
            if rp.name == name
        ]
    
    def get_latest_restore_point(self) -> Optional[RestorePoint]:
        """Get the most recent restore point."""
        if not self._restore_points:
            return None
        return max(
            self._restore_points.values(),
            key=lambda rp: rp.timestamp,
        )
    
    def get_restore_history(self, limit: int = 100) -> List[RestoreResult]:
        """Get restore history."""
        return self._restore_history[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get restore statistics."""
        if not self._restore_history:
            return {"total_restores": 0}
        
        successful = sum(1 for r in self._restore_history if r.success)
        total = len(self._restore_history)
        
        return {
            "total_restores": total,
            "successful": successful,
            "failed": total - successful,
            "success_rate": successful / total if total > 0 else 0,
            "restore_points": len(self._restore_points),
        }

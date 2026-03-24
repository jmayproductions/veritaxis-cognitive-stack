# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Replay Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum

from .snapshot_engine import Snapshot


class ReplayMode(str, Enum):
    """Replay execution modes."""
    EXACT = "exact"           # Exact replay with same seeds
    VALIDATED = "validated"   # Replay with validation
    SIMULATED = "simulated"   # Simulated replay
    STEPPED = "stepped"       # Step-by-step replay


@dataclass
class ReplayResult:
    """Result of a replay operation."""
    replay_id: str
    original_snapshot_id: str
    success: bool
    matches_original: bool
    divergence_point: Optional[str] = None
    original_hash: str = ""
    replay_hash: str = ""
    duration_ms: float = 0.0
    steps_replayed: int = 0
    errors: List[str] = field(default_factory=list)


class ReplayEngine:
    """
    Replays executions from snapshots.
    
    Enables:
    - Forensic debugging
    - Audit replay
    - Legal traceability
    - Regression testing
    - Simulation
    """
    
    def __init__(self):
        self._replay_history: List[ReplayResult] = []
        self._mode = ReplayMode.EXACT
        self._step_callback: Optional[Callable] = None
    
    def set_mode(self, mode: ReplayMode) -> None:
        """Set replay mode."""
        self._mode = mode
    
    def set_step_callback(self, callback: Callable) -> None:
        """Set callback for stepped replay."""
        self._step_callback = callback
    
    async def replay(
        self,
        snapshot: Snapshot,
        executor: Optional[Callable] = None,
        context: Optional[Any] = None,
    ) -> ReplayResult:
        """
        Replay execution from a snapshot.
        
        Args:
            snapshot: Snapshot to replay from
            executor: Optional executor function
            context: Optional context to restore into
            
        Returns:
            ReplayResult with comparison data
        """
        import time
        import uuid
        import hashlib
        import json
        
        replay_id = str(uuid.uuid4())
        start_time = time.time()
        steps_replayed = 0
        errors = []
        
        try:
            # Restore state from snapshot
            if context:
                await self._restore_state(context, snapshot)
            
            replay_state = {}
            
            if self._mode == ReplayMode.STEPPED:
                # Step-by-step replay
                steps_replayed = await self._stepped_replay(
                    snapshot, executor, context
                )
            elif self._mode == ReplayMode.SIMULATED:
                # Simulated replay (no actual execution)
                replay_state = self._simulate_replay(snapshot)
                steps_replayed = 1
            else:
                # Exact or validated replay
                if executor:
                    replay_state = await executor(snapshot, context)
                else:
                    replay_state = snapshot.execution_state
                steps_replayed = 1
            
            # Compute replay hash
            hash_data = {
                "input": snapshot.input_state,
                "agents": snapshot.agents_state,
                "memory": snapshot.memory_state,
                "tools": snapshot.tools_state,
                "models": snapshot.model_state,
                "pipelines": snapshot.pipeline_state,
                "execution": replay_state or snapshot.execution_state,
            }
            raw = json.dumps(hash_data, sort_keys=True, default=str).encode()
            replay_hash = hashlib.sha256(raw).hexdigest()
            
            # Compare hashes
            matches = replay_hash == snapshot.hash
            divergence = None
            
            if not matches and self._mode == ReplayMode.VALIDATED:
                divergence = self._find_divergence(snapshot, replay_state)
            
            duration_ms = (time.time() - start_time) * 1000
            
            result = ReplayResult(
                replay_id=replay_id,
                original_snapshot_id=snapshot.snapshot_id,
                success=True,
                matches_original=matches,
                divergence_point=divergence,
                original_hash=snapshot.hash,
                replay_hash=replay_hash,
                duration_ms=duration_ms,
                steps_replayed=steps_replayed,
                errors=errors,
            )
            
            self._replay_history.append(result)
            return result
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            errors.append(str(e))
            
            result = ReplayResult(
                replay_id=replay_id,
                original_snapshot_id=snapshot.snapshot_id,
                success=False,
                matches_original=False,
                original_hash=snapshot.hash,
                replay_hash="",
                duration_ms=duration_ms,
                steps_replayed=steps_replayed,
                errors=errors,
            )
            
            self._replay_history.append(result)
            return result
    
    async def _restore_state(
        self,
        context: Any,
        snapshot: Snapshot,
    ) -> None:
        """Restore context state from snapshot."""
        if hasattr(context, 'restore_from_snapshot'):
            await context.restore_from_snapshot(snapshot)
        else:
            # Manual restoration
            if hasattr(context, 'set_input') and snapshot.input_state:
                context.set_input(snapshot.input_state.get('input'))
            
            if hasattr(context, 'restore_memory') and snapshot.memory_state:
                await context.restore_memory(snapshot.memory_state)
            
            if hasattr(context, 'restore_agents') and snapshot.agents_state:
                await context.restore_agents(snapshot.agents_state)
    
    async def _stepped_replay(
        self,
        snapshot: Snapshot,
        executor: Optional[Callable],
        context: Optional[Any],
    ) -> int:
        """Perform stepped replay with callbacks."""
        steps = 0
        
        # Define replay steps
        step_sequence = [
            ("input", snapshot.input_state),
            ("agents", snapshot.agents_state),
            ("memory", snapshot.memory_state),
            ("tools", snapshot.tools_state),
            ("models", snapshot.model_state),
            ("pipelines", snapshot.pipeline_state),
            ("execution", snapshot.execution_state),
        ]
        
        for step_name, step_data in step_sequence:
            if self._step_callback:
                # Wait for callback (allows stepping control)
                await self._step_callback(step_name, step_data)
            
            steps += 1
        
        return steps
    
    def _simulate_replay(self, snapshot: Snapshot) -> Dict[str, Any]:
        """Simulate replay without actual execution."""
        return {
            "simulated": True,
            "snapshot_id": snapshot.snapshot_id,
            "timestamp": datetime.now().isoformat(),
        }
    
    def _find_divergence(
        self,
        snapshot: Snapshot,
        replay_state: Dict[str, Any],
    ) -> Optional[str]:
        """Find where replay diverged from original."""
        components = [
            ('input_state', snapshot.input_state),
            ('agents_state', snapshot.agents_state),
            ('memory_state', snapshot.memory_state),
            ('tools_state', snapshot.tools_state),
            ('model_state', snapshot.model_state),
            ('pipeline_state', snapshot.pipeline_state),
        ]
        
        for name, original_data in components:
            replay_data = replay_state.get(name, {})
            if original_data != replay_data:
                return f"Divergence at {name}"
        
        return None
    
    def validate_replay(
        self,
        original: Snapshot,
        replayed: Snapshot,
    ) -> Dict[str, Any]:
        """Validate that a replay matches the original."""
        validation = {
            "valid": True,
            "hash_match": original.hash == replayed.hash,
            "component_matches": {},
        }
        
        components = [
            'input_state', 'agents_state', 'memory_state',
            'tools_state', 'model_state', 'pipeline_state',
        ]
        
        for comp in components:
            orig_data = getattr(original, comp, {})
            replay_data = getattr(replayed, comp, {})
            match = orig_data == replay_data
            validation["component_matches"][comp] = match
            if not match:
                validation["valid"] = False
        
        return validation
    
    def get_replay_history(self, limit: int = 100) -> List[ReplayResult]:
        """Get replay history."""
        return self._replay_history[-limit:]
    
    def get_replay_stats(self) -> Dict[str, Any]:
        """Get replay statistics."""
        if not self._replay_history:
            return {"total": 0}
        
        total = len(self._replay_history)
        successful = sum(1 for r in self._replay_history if r.success)
        matching = sum(1 for r in self._replay_history if r.matches_original)
        avg_duration = sum(r.duration_ms for r in self._replay_history) / total
        
        return {
            "total": total,
            "successful": successful,
            "matching": matching,
            "success_rate": successful / total,
            "match_rate": matching / total if successful > 0 else 0,
            "avg_duration_ms": avg_duration,
        }
    
    @property
    def mode(self) -> ReplayMode:
        """Current replay mode."""
        return self._mode

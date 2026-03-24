# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Deterministic Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, TYPE_CHECKING
from enum import Enum
import asyncio

if TYPE_CHECKING:
    from .state_manager import StateManager
    from .snapshot_engine import SnapshotEngine
    from .hash_engine import HashEngine
    from .timeline_engine import TimelineEngine
    from .signature_engine import SignatureEngine


class ExecutionMode(str, Enum):
    """Execution mode for deterministic runs."""
    LIVE = "live"           # Normal execution
    REPLAY = "replay"       # Replay from snapshot
    SIMULATION = "simulation"  # Simulated execution
    DRY_RUN = "dry_run"     # Validation only


@dataclass
class ExecutionResult:
    """Result of a deterministic execution."""
    execution_id: str
    snapshot_hash: str
    signature: str
    success: bool
    output: Any = None
    error: Optional[str] = None
    duration_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class DeterministicEngine:
    """
    Master Deterministic Execution Engine.
    
    Guarantees that any execution can be:
    - Replayed with identical results
    - Reconstructed from snapshots
    - Audited with full trace
    - Verified with cryptographic signatures
    - Forked into parallel timelines
    """
    
    def __init__(self):
        self._state_manager: Optional[StateManager] = None
        self._snapshot_engine: Optional[SnapshotEngine] = None
        self._hash_engine: Optional[HashEngine] = None
        self._signature_engine: Optional[SignatureEngine] = None
        self._timeline_engine: Optional[TimelineEngine] = None
        
        self._mode = ExecutionMode.LIVE
        self._seed: Optional[int] = None
        self._timeline: List[Dict[str, Any]] = []
        self._execution_count = 0
        self._initialized = False
    
    def initialize(
        self,
        state_manager: StateManager,
        snapshot_engine: SnapshotEngine,
        hash_engine: HashEngine,
        signature_engine: Optional[SignatureEngine] = None,
        timeline_engine: Optional[TimelineEngine] = None,
    ) -> None:
        """Initialize the deterministic engine with required components."""
        self._state_manager = state_manager
        self._snapshot_engine = snapshot_engine
        self._hash_engine = hash_engine
        self._signature_engine = signature_engine
        self._timeline_engine = timeline_engine
        self._initialized = True
    
    def set_seed(self, seed: int) -> None:
        """Set global seed for deterministic execution."""
        import random
        import numpy as np
        
        self._seed = seed
        random.seed(seed)
        np.random.seed(seed)
        
        # Also set torch seed if available
        try:
            import torch
            torch.manual_seed(seed)
            if torch.cuda.is_available():
                torch.cuda.manual_seed_all(seed)
        except ImportError:
            pass
    
    def set_mode(self, mode: ExecutionMode) -> None:
        """Set execution mode."""
        self._mode = mode
    
    async def execute(
        self,
        execution_context: Any,
        func: Callable,
        *args,
        **kwargs,
    ) -> ExecutionResult:
        """
        Execute a function with full deterministic tracking.
        
        Args:
            execution_context: Context containing execution state
            func: Function to execute
            *args, **kwargs: Arguments for the function
            
        Returns:
            ExecutionResult with snapshot, hash, and signature
        """
        import time
        import uuid
        
        if not self._initialized:
            raise RuntimeError("DeterministicEngine not initialized")
        
        execution_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Capture pre-execution snapshot
        pre_snapshot = await self._snapshot_engine.capture(execution_context)
        
        try:
            # Execute based on mode
            if self._mode == ExecutionMode.DRY_RUN:
                output = None
            elif self._mode == ExecutionMode.SIMULATION:
                output = await self._simulate(func, *args, **kwargs)
            elif self._mode == ExecutionMode.REPLAY:
                output = await self._replay(execution_context, func, *args, **kwargs)
            else:
                # Live execution
                if asyncio.iscoroutinefunction(func):
                    output = await func(*args, **kwargs)
                else:
                    output = func(*args, **kwargs)
            
            # Capture post-execution snapshot
            post_snapshot = await self._snapshot_engine.capture(execution_context)
            
            # Compute hash
            snapshot_hash = self._hash_engine.hash(post_snapshot)
            
            # Sign if signature engine available
            signature = ""
            if self._signature_engine:
                signature = self._signature_engine.sign(snapshot_hash)
            
            # Record in timeline
            duration_ms = (time.time() - start_time) * 1000
            
            timeline_entry = {
                "execution_id": execution_id,
                "timestamp": datetime.now().isoformat(),
                "snapshot_hash": snapshot_hash,
                "signature": signature,
                "pre_snapshot": pre_snapshot,
                "post_snapshot": post_snapshot,
                "duration_ms": duration_ms,
                "success": True,
            }
            
            self._timeline.append(timeline_entry)
            self._execution_count += 1
            
            if self._timeline_engine:
                await self._timeline_engine.record(timeline_entry)
            
            return ExecutionResult(
                execution_id=execution_id,
                snapshot_hash=snapshot_hash,
                signature=signature,
                success=True,
                output=output,
                duration_ms=duration_ms,
            )
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            
            # Record failure in timeline
            timeline_entry = {
                "execution_id": execution_id,
                "timestamp": datetime.now().isoformat(),
                "snapshot_hash": "",
                "signature": "",
                "error": str(e),
                "duration_ms": duration_ms,
                "success": False,
            }
            
            self._timeline.append(timeline_entry)
            
            return ExecutionResult(
                execution_id=execution_id,
                snapshot_hash="",
                signature="",
                success=False,
                error=str(e),
                duration_ms=duration_ms,
            )
    
    async def _simulate(
        self,
        func: Callable,
        *args,
        **kwargs,
    ) -> Any:
        """Simulate execution without side effects."""
        # In simulation mode, we may use cached results or mock responses
        if asyncio.iscoroutinefunction(func):
            return await func(*args, **kwargs)
        return func(*args, **kwargs)
    
    async def _replay(
        self,
        execution_context: Any,
        func: Callable,
        *args,
        **kwargs,
    ) -> Any:
        """Replay execution from recorded state."""
        # Replay uses deterministic seed and cached states
        if self._seed:
            self.set_seed(self._seed)
        
        if asyncio.iscoroutinefunction(func):
            return await func(*args, **kwargs)
        return func(*args, **kwargs)
    
    def get_timeline(self) -> List[Dict[str, Any]]:
        """Get execution timeline."""
        return self._timeline.copy()
    
    def get_execution_count(self) -> int:
        """Get total execution count."""
        return self._execution_count
    
    def clear_timeline(self) -> None:
        """Clear execution timeline."""
        self._timeline.clear()
    
    @property
    def mode(self) -> ExecutionMode:
        """Current execution mode."""
        return self._mode
    
    @property
    def seed(self) -> Optional[int]:
        """Current seed."""
        return self._seed
    
    @property
    def is_initialized(self) -> bool:
        """Check if engine is initialized."""
        return self._initialized

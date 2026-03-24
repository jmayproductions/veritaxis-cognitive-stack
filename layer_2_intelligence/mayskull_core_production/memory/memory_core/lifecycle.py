"""
Memory Lifecycle Manager

Orchestrates the complete memory lifecycle from creation to deletion.
Coordinates consolidation, decay, reinforcement, and privacy controls.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import logging

from .schemas import (
    MemoryEntry,
    MemoryType,
    MemoryStatus,
)


class LifecycleStage(str, Enum):
    """Memory lifecycle stages."""
    CREATED = "created"
    ACTIVE = "active"
    ACCESSED = "accessed"
    REINFORCED = "reinforced"
    CONSOLIDATED = "consolidated"
    DECAYING = "decaying"
    ARCHIVED = "archived"
    DELETED = "deleted"


class MemoryLifecycleManager:
    """
    Complete memory lifecycle orchestration.
    
    Lifecycle Flow:
    1. CREATED: Memory instantiated
    2. ACTIVE: Available for access
    3. ACCESSED: Retrieved/used
    4. REINFORCED: Strengthened through use
    5. CONSOLIDATED: Promoted to higher memory type
    6. DECAYING: Losing strength over time
    7. ARCHIVED: Moved to cold storage
    8. DELETED: Soft/hard deleted
    
    Coordinates:
    - ConsolidationEngine: Memory promotion
    - DecayEngine: Memory weakening
    - ReinforcementEngine: Memory strengthening
    - PrivacyEngine: Data protection
    - LineageTracker: Provenance tracking
    - MemoryBus: Event propagation
    
    Integration:
    - All memory operations flow through lifecycle
    - Enforces lifecycle policies
    - Tracks memory health
    - Automatic lifecycle management
    """
    
    def __init__(
        self,
        enable_auto_lifecycle: bool = True,
        lifecycle_check_interval: int = 600,  # 10 minutes
    ):
        """
        Initialize lifecycle manager.
        
        Args:
            enable_auto_lifecycle: Enable automatic lifecycle management
            lifecycle_check_interval: Interval for lifecycle checks
        """
        self._enable_auto = enable_auto_lifecycle
        self._check_interval = lifecycle_check_interval
        
        # Component references (injected by router)
        self._consolidation_engine: Optional[Any] = None
        self._decay_engine: Optional[Any] = None
        self._reinforcement_engine: Optional[Any] = None
        self._privacy_engine: Optional[Any] = None
        self._lineage_tracker: Optional[Any] = None
        self._memory_bus: Optional[Any] = None
        
        # Lifecycle tracking
        self._lifecycle_state: Dict[str, LifecycleStage] = {}
        self._lifecycle_history: Dict[str, List[Dict[str, Any]]] = {}
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Background tasks
        self._lifecycle_task: Optional[asyncio.Task] = None
        
        # Statistics
        self._stats = {
            "total_memories": 0,
            "by_stage": {stage.value: 0 for stage in LifecycleStage},
            "stage_transitions": 0,
        }
        
        self._logger = logging.getLogger(__name__)
    
    def register_components(
        self,
        consolidation_engine: Any,
        decay_engine: Any,
        reinforcement_engine: Any,
        privacy_engine: Any,
        lineage_tracker: Any,
        memory_bus: Any,
    ) -> None:
        """Register lifecycle components."""
        self._consolidation_engine = consolidation_engine
        self._decay_engine = decay_engine
        self._reinforcement_engine = reinforcement_engine
        self._privacy_engine = privacy_engine
        self._lineage_tracker = lineage_tracker
        self._memory_bus = memory_bus
        
        self._logger.info("Lifecycle components registered")
    
    async def start(self) -> None:
        """Start lifecycle manager."""
        if self._enable_auto:
            self._lifecycle_task = asyncio.create_task(self._lifecycle_loop())
        
        self._logger.info("LifecycleManager started")
    
    async def stop(self) -> None:
        """Stop lifecycle manager."""
        if self._lifecycle_task:
            self._lifecycle_task.cancel()
            try:
                await self._lifecycle_task
            except asyncio.CancelledError:
                pass
        
        self._logger.info("LifecycleManager stopped")
    
    async def on_create(
        self,
        memory: MemoryEntry,
    ) -> None:
        """
        Handle memory creation.
        
        Args:
            memory: Created memory
        """
        await self._transition_stage(memory.memory_id, LifecycleStage.CREATED)
        await self._transition_stage(memory.memory_id, LifecycleStage.ACTIVE)
        
        # Track lineage
        if self._lineage_tracker:
            await self._lineage_tracker.track_event(
                memory_id=memory.memory_id,
                operation="created",
                metadata={"memory_type": memory.memory_type.value},
            )
        
        # Check privacy
        if self._privacy_engine:
            pii = await self._privacy_engine.detect_pii(memory.content)
            if pii:
                self._logger.warning(f"PII detected in memory {memory.memory_id}: {list(pii.keys())}")
    
    async def on_access(
        self,
        memory: MemoryEntry,
        accessor: str,
    ) -> None:
        """
        Handle memory access.
        
        Args:
            memory: Accessed memory
            accessor: Who accessed it
        """
        await self._transition_stage(memory.memory_id, LifecycleStage.ACCESSED)
        
        # Reinforce memory
        if self._reinforcement_engine:
            from .schemas import ReinforcementType
            await self._reinforcement_engine.reinforce(
                memory_id=memory.memory_id,
                reinforcement_type=ReinforcementType.ACCESS,
            )
        
        # Track lineage
        if self._lineage_tracker:
            await self._lineage_tracker.track_event(
                memory_id=memory.memory_id,
                operation="accessed",
                actor=accessor,
            )
    
    async def on_consolidate(
        self,
        source_memory: MemoryEntry,
        target_memory: MemoryEntry,
    ) -> None:
        """
        Handle memory consolidation.
        
        Args:
            source_memory: Source memory
            target_memory: Target consolidated memory
        """
        await self._transition_stage(source_memory.memory_id, LifecycleStage.CONSOLIDATED)
        await self._transition_stage(target_memory.memory_id, LifecycleStage.CREATED)
        await self._transition_stage(target_memory.memory_id, LifecycleStage.ACTIVE)
        
        # Track lineage
        if self._lineage_tracker:
            await self._lineage_tracker.track_event(
                memory_id=target_memory.memory_id,
                operation="consolidated",
                source_ids=[source_memory.memory_id],
                metadata={
                    "source_type": source_memory.memory_type.value,
                    "target_type": target_memory.memory_type.value,
                },
            )
    
    async def on_decay(
        self,
        memory: MemoryEntry,
        new_strength: float,
    ) -> None:
        """
        Handle memory decay.
        
        Args:
            memory: Decaying memory
            new_strength: New strength value
        """
        await self._transition_stage(memory.memory_id, LifecycleStage.DECAYING)
        
        # Archive if strength too low
        if new_strength < 0.1:
            await self.on_archive(memory)
    
    async def on_archive(
        self,
        memory: MemoryEntry,
    ) -> None:
        """
        Handle memory archival.
        
        Args:
            memory: Memory to archive
        """
        await self._transition_stage(memory.memory_id, LifecycleStage.ARCHIVED)
        
        # Track lineage
        if self._lineage_tracker:
            await self._lineage_tracker.track_event(
                memory_id=memory.memory_id,
                operation="archived",
            )
    
    async def on_delete(
        self,
        memory: MemoryEntry,
        hard_delete: bool = False,
    ) -> None:
        """
        Handle memory deletion.
        
        Args:
            memory: Memory to delete
            hard_delete: Hard delete (purge) vs soft delete
        """
        await self._transition_stage(memory.memory_id, LifecycleStage.DELETED)
        
        # Track lineage
        if self._lineage_tracker:
            await self._lineage_tracker.track_event(
                memory_id=memory.memory_id,
                operation="deleted" if not hard_delete else "purged",
            )
    
    async def _transition_stage(
        self,
        memory_id: str,
        new_stage: LifecycleStage,
    ) -> None:
        """Transition memory to new lifecycle stage."""
        async with self._lock:
            old_stage = self._lifecycle_state.get(memory_id)
            
            if old_stage:
                self._stats["by_stage"][old_stage.value] -= 1
            else:
                self._stats["total_memories"] += 1
            
            self._lifecycle_state[memory_id] = new_stage
            self._stats["by_stage"][new_stage.value] += 1
            self._stats["stage_transitions"] += 1
            
            # Track history
            if memory_id not in self._lifecycle_history:
                self._lifecycle_history[memory_id] = []
            
            self._lifecycle_history[memory_id].append({
                "timestamp": datetime.utcnow().isoformat(),
                "from_stage": old_stage.value if old_stage else None,
                "to_stage": new_stage.value,
            })
            
            # Keep only last 100 transitions
            if len(self._lifecycle_history[memory_id]) > 100:
                self._lifecycle_history[memory_id] = self._lifecycle_history[memory_id][-100:]
    
    async def get_lifecycle_stage(
        self,
        memory_id: str,
    ) -> Optional[LifecycleStage]:
        """Get current lifecycle stage for memory."""
        async with self._lock:
            return self._lifecycle_state.get(memory_id)
    
    async def get_lifecycle_history(
        self,
        memory_id: str,
    ) -> List[Dict[str, Any]]:
        """Get lifecycle history for memory."""
        async with self._lock:
            return self._lifecycle_history.get(memory_id, [])
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get lifecycle statistics."""
        async with self._lock:
            return dict(self._stats)
    
    async def _lifecycle_loop(self) -> None:
        """Background task for automatic lifecycle management."""
        while True:
            try:
                await asyncio.sleep(self._check_interval)
                await self._check_lifecycles()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Lifecycle loop error: {e}")
    
    async def _check_lifecycles(self) -> None:
        """Check and manage memory lifecycles."""
        # Trigger consolidation
        if self._consolidation_engine:
            try:
                results = await self._consolidation_engine.consolidate()
                if results["consolidated"] > 0:
                    self._logger.info(f"Auto-consolidated {results['consolidated']} memories")
            except Exception as e:
                self._logger.error(f"Auto-consolidation error: {e}")
        
        # Trigger decay
        if self._decay_engine:
            try:
                # Would call decay engine
                pass
            except Exception as e:
                self._logger.error(f"Auto-decay error: {e}")

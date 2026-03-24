"""
Memory Consolidation Engine

Consolidates memories across types: short-term → working → episodic → semantic → long-term.
Implements intelligent memory promotion and summarization strategies.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from collections import defaultdict
import logging

from .schemas import (
    MemoryEntry,
    MemoryType,
    MemoryStatus,
    ConsolidationType,
    ConsolidationRule,
)


class ConsolidationEngine:
    """
    Memory consolidation engine for cross-type memory promotion.
    
    Features:
    - Rule-based consolidation
    - Automatic promotion (short→working→episodic→semantic→long-term)
    - Pattern recognition and summarization
    - Duplicate detection and merging
    - Importance-based selection
    - Access-frequency tracking
    
    Consolidation Paths:
    1. short_term → working: Accessed 3+ times
    2. working → episodic: Important session memories
    3. episodic → semantic: Recurring patterns, extractable knowledge
    4. semantic → long_term: High-value, frequently accessed knowledge
    5. direct → long_term: Critical information
    
    Integration:
    - MemoryBus: Event-driven consolidation triggers
    - DecayEngine: Coordinates with decay for lifecycle
    - ReinforcementEngine: Uses reinforcement signals
    - LineageTracker: Tracks consolidation provenance
    """
    
    def __init__(
        self,
        enable_auto_consolidation: bool = True,
        consolidation_interval_seconds: int = 300,  # 5 minutes
        merge_duplicates: bool = True,
        similarity_threshold: float = 0.85,
    ):
        """
        Initialize consolidation engine.
        
        Args:
            enable_auto_consolidation: Enable automatic consolidation
            consolidation_interval_seconds: Consolidation check interval
            merge_duplicates: Merge similar memories
            similarity_threshold: Threshold for duplicate detection
        """
        self._enable_auto = enable_auto_consolidation
        self._interval = consolidation_interval_seconds
        self._merge_duplicates = merge_duplicates
        self._similarity_threshold = similarity_threshold
        
        # Consolidation rules
        self._rules: Dict[str, ConsolidationRule] = {}
        
        # Memory references (injected by router)
        self._memory_stores: Dict[MemoryType, Any] = {}
        
        # Consolidation tracking
        self._consolidation_history: List[Dict[str, Any]] = []
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Background tasks
        self._consolidation_task: Optional[asyncio.Task] = None
        
        # Statistics
        self._stats = {
            "total_consolidations": 0,
            "by_type": defaultdict(int),
            "duplicates_merged": 0,
            "failed_consolidations": 0,
        }
        
        self._logger = logging.getLogger(__name__)
        
        # Initialize default rules
        self._init_default_rules()
    
    def _init_default_rules(self) -> None:
        """Initialize default consolidation rules."""
        # Short-term → Working
        self._rules["short_to_working"] = ConsolidationRule(
            name="Short-term to Working",
            source_type=MemoryType.SHORT_TERM,
            target_type=MemoryType.WORKING,
            consolidation_type=ConsolidationType.SHORT_TO_WORKING,
            min_age_seconds=60,  # At least 1 minute old
            min_access_count=3,  # Accessed 3+ times
            min_importance=0.5,
            preserve_source=False,  # Delete after consolidation
        )
        
        # Working → Episodic
        self._rules["working_to_episodic"] = ConsolidationRule(
            name="Working to Episodic",
            source_type=MemoryType.WORKING,
            target_type=MemoryType.EPISODIC,
            consolidation_type=ConsolidationType.WORKING_TO_EPISODIC,
            min_age_seconds=3600,  # At least 1 hour old
            min_importance=0.6,
            min_access_count=2,
            preserve_source=True,  # Keep in working memory
        )
        
        # Episodic → Semantic
        self._rules["episodic_to_semantic"] = ConsolidationRule(
            name="Episodic to Semantic",
            source_type=MemoryType.EPISODIC,
            target_type=MemoryType.SEMANTIC,
            consolidation_type=ConsolidationType.EPISODIC_TO_SEMANTIC,
            min_age_seconds=86400,  # At least 1 day old
            min_importance=0.7,
            min_access_count=5,  # Must be referenced multiple times
            preserve_source=True,
        )
        
        # Semantic → Long-term
        self._rules["semantic_to_long_term"] = ConsolidationRule(
            name="Semantic to Long-term",
            source_type=MemoryType.SEMANTIC,
            target_type=MemoryType.LONG_TERM,
            consolidation_type=ConsolidationType.SEMANTIC_TO_LONG_TERM,
            min_age_seconds=604800,  # At least 7 days old
            min_importance=0.8,
            min_access_count=10,
            preserve_source=True,
        )
        
        # Direct → Long-term (critical memories)
        self._rules["direct_to_long_term"] = ConsolidationRule(
            name="Direct to Long-term",
            source_type=MemoryType.SHORT_TERM,  # Can be any source
            target_type=MemoryType.LONG_TERM,
            consolidation_type=ConsolidationType.DIRECT_TO_LONG_TERM,
            min_importance=0.9,  # Very high importance
            preserve_source=True,
        )
    
    async def start(self) -> None:
        """Start consolidation engine."""
        if self._enable_auto:
            self._consolidation_task = asyncio.create_task(self._consolidation_loop())
        
        self._logger.info("ConsolidationEngine started")
    
    async def stop(self) -> None:
        """Stop consolidation engine."""
        if self._consolidation_task:
            self._consolidation_task.cancel()
            try:
                await self._consolidation_task
            except asyncio.CancelledError:
                pass
        
        self._logger.info("ConsolidationEngine stopped")
    
    def register_memory_store(
        self,
        memory_type: MemoryType,
        store: Any,
    ) -> None:
        """
        Register a memory store.
        
        Args:
            memory_type: Memory type
            store: Memory store instance
        """
        self._memory_stores[memory_type] = store
        self._logger.debug(f"Registered memory store: {memory_type}")
    
    async def consolidate(
        self,
        rule_id: Optional[str] = None,
        memory_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Execute consolidation.
        
        Args:
            rule_id: Specific rule to apply (or all if None)
            memory_ids: Specific memories to consolidate
            
        Returns:
            Consolidation results
        """
        results = {
            "consolidated": 0,
            "failed": 0,
            "skipped": 0,
            "by_rule": {},
        }
        
        # Get rules to apply
        if rule_id:
            rules = [self._rules[rule_id]] if rule_id in self._rules else []
        else:
            rules = [r for r in self._rules.values() if r.enabled]
        
        for rule in rules:
            try:
                rule_results = await self._apply_rule(rule, memory_ids)
                results["by_rule"][rule.rule_id] = rule_results
                results["consolidated"] += rule_results["consolidated"]
                results["failed"] += rule_results["failed"]
                results["skipped"] += rule_results["skipped"]
            except Exception as e:
                self._logger.error(f"Error applying rule {rule.name}: {e}")
                results["failed"] += 1
        
        return results
    
    async def _apply_rule(
        self,
        rule: ConsolidationRule,
        memory_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Apply a consolidation rule.
        
        Args:
            rule: Consolidation rule
            memory_ids: Optional specific memories
            
        Returns:
            Rule application results
        """
        results = {
            "consolidated": 0,
            "failed": 0,
            "skipped": 0,
            "memory_ids": [],
        }
        
        # Get source and target stores
        source_store = self._memory_stores.get(rule.source_type)
        target_store = self._memory_stores.get(rule.target_type)
        
        if not source_store or not target_store:
            self._logger.warning(f"Missing memory stores for rule {rule.name}")
            return results
        
        # Get candidate memories
        if memory_ids:
            # Consolidate specific memories
            candidates = []
            for mid in memory_ids:
                # Try to get from source store
                memory = await self._get_memory(source_store, mid)
                if memory:
                    candidates.append(memory)
        else:
            # Get all memories from source
            candidates = await self._get_consolidation_candidates(source_store, rule)
        
        # Process candidates
        for memory in candidates:
            try:
                # Check if memory meets criteria
                if not await self._meets_criteria(memory, rule):
                    results["skipped"] += 1
                    continue
                
                # Consolidate memory
                success = await self._consolidate_memory(
                    memory=memory,
                    source_store=source_store,
                    target_store=target_store,
                    rule=rule,
                )
                
                if success:
                    results["consolidated"] += 1
                    results["memory_ids"].append(memory.memory_id)
                    
                    self._stats["total_consolidations"] += 1
                    self._stats["by_type"][rule.consolidation_type] += 1
                else:
                    results["failed"] += 1
                    self._stats["failed_consolidations"] += 1
            
            except Exception as e:
                self._logger.error(f"Error consolidating memory {memory.memory_id}: {e}")
                results["failed"] += 1
        
        return results
    
    async def _get_memory(
        self,
        store: Any,
        memory_id: str,
    ) -> Optional[MemoryEntry]:
        """Get memory from store."""
        # Generic retrieval - adapt based on actual store interface
        if hasattr(store, 'get'):
            return await store.get(memory_id)
        elif hasattr(store, 'retrieve'):
            results = await store.retrieve(memory_id=memory_id)
            return results[0] if results else None
        return None
    
    async def _get_consolidation_candidates(
        self,
        store: Any,
        rule: ConsolidationRule,
    ) -> List[MemoryEntry]:
        """Get memories eligible for consolidation."""
        # Generic candidate retrieval - adapt based on actual store interface
        candidates = []
        
        if hasattr(store, 'get_all'):
            all_memories = await store.get_all()
            candidates = [
                m for m in all_memories
                if m.status == MemoryStatus.ACTIVE
            ]
        elif hasattr(store, 'list_memories'):
            candidates = await store.list_memories(status=MemoryStatus.ACTIVE)
        
        return candidates
    
    async def _meets_criteria(
        self,
        memory: MemoryEntry,
        rule: ConsolidationRule,
    ) -> bool:
        """Check if memory meets consolidation criteria."""
        now = datetime.utcnow()
        age = (now - memory.metadata.created_at).total_seconds()
        
        # Check age constraints
        if rule.min_age_seconds and age < rule.min_age_seconds:
            return False
        
        if rule.max_age_seconds and age > rule.max_age_seconds:
            return False
        
        # Check importance
        if memory.metadata.importance < rule.min_importance:
            return False
        
        # Check access count
        if memory.metadata.access_count < rule.min_access_count:
            return False
        
        return True
    
    async def _consolidate_memory(
        self,
        memory: MemoryEntry,
        source_store: Any,
        target_store: Any,
        rule: ConsolidationRule,
    ) -> bool:
        """
        Consolidate a single memory.
        
        Args:
            memory: Memory to consolidate
            source_store: Source memory store
            target_store: Target memory store
            rule: Consolidation rule
            
        Returns:
            True if successful
        """
        try:
            # Check for duplicates in target
            if rule.merge_duplicates and self._merge_duplicates:
                duplicate = await self._find_duplicate(target_store, memory)
                if duplicate:
                    # Merge with existing memory
                    await self._merge_memories(target_store, duplicate, memory)
                    self._stats["duplicates_merged"] += 1
                    
                    if not rule.preserve_source:
                        await self._delete_memory(source_store, memory.memory_id)
                    
                    return True
            
            # Create consolidated entry
            consolidated = MemoryEntry(
                memory_type=rule.target_type,
                content=memory.content.copy(),
                metadata=memory.metadata,
                status=MemoryStatus.CONSOLIDATED,
                access_level=memory.access_level,
                privacy_level=memory.privacy_level,
                parent_id=memory.memory_id,  # Link to source
            )
            
            # Store in target
            await self._store_memory(target_store, consolidated)
            
            # Update source status
            if rule.preserve_source:
                memory.status = MemoryStatus.CONSOLIDATED
                await self._update_memory(source_store, memory)
            else:
                # Delete from source
                await self._delete_memory(source_store, memory.memory_id)
            
            # Track consolidation
            self._consolidation_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "rule": rule.name,
                "source_memory_id": memory.memory_id,
                "target_memory_id": consolidated.memory_id,
                "source_type": rule.source_type,
                "target_type": rule.target_type,
            })
            
            # Keep only last 1000 records
            if len(self._consolidation_history) > 1000:
                self._consolidation_history = self._consolidation_history[-1000:]
            
            self._logger.debug(f"Consolidated memory {memory.memory_id} → {consolidated.memory_id}")
            
            return True
        
        except Exception as e:
            self._logger.error(f"Failed to consolidate memory {memory.memory_id}: {e}")
            return False
    
    async def _find_duplicate(
        self,
        store: Any,
        memory: MemoryEntry,
    ) -> Optional[MemoryEntry]:
        """Find duplicate memory in store."""
        # Simple implementation - can be enhanced with embedding similarity
        if hasattr(store, 'find_similar'):
            return await store.find_similar(memory, threshold=self._similarity_threshold)
        
        return None
    
    async def _merge_memories(
        self,
        store: Any,
        target: MemoryEntry,
        source: MemoryEntry,
    ) -> None:
        """Merge two memories."""
        # Increase strength/importance
        target.metadata.importance = max(
            target.metadata.importance,
            source.metadata.importance,
        )
        
        target.metadata.strength = min(
            1.0,
            target.metadata.strength + source.metadata.strength * 0.5,
        )
        
        # Merge tags
        target.metadata.tags = list(set(target.metadata.tags + source.metadata.tags))
        
        # Update access count
        target.metadata.access_count += source.metadata.access_count
        
        # Track related IDs
        if source.memory_id not in target.related_ids:
            target.related_ids.append(source.memory_id)
        
        # Update in store
        await self._update_memory(store, target)
    
    async def _store_memory(self, store: Any, memory: MemoryEntry) -> None:
        """Store memory in store."""
        if hasattr(store, 'store'):
            await store.store(memory.content, **{
                "memory_id": memory.memory_id,
                "importance": memory.metadata.importance,
                "tags": memory.metadata.tags,
            })
    
    async def _update_memory(self, store: Any, memory: MemoryEntry) -> None:
        """Update memory in store."""
        if hasattr(store, 'update'):
            await store.update(memory.memory_id, memory.content)
    
    async def _delete_memory(self, store: Any, memory_id: str) -> None:
        """Delete memory from store."""
        if hasattr(store, 'delete'):
            await store.delete(memory_id)
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get consolidation statistics."""
        async with self._lock:
            return {
                **self._stats,
                "rules_count": len(self._rules),
                "enabled_rules": sum(1 for r in self._rules.values() if r.enabled),
                "recent_consolidations": self._consolidation_history[-10:],
            }
    
    async def _consolidation_loop(self) -> None:
        """Background task for automatic consolidation."""
        while True:
            try:
                await asyncio.sleep(self._interval)
                results = await self.consolidate()
                
                if results["consolidated"] > 0:
                    self._logger.info(
                        f"Consolidated {results['consolidated']} memories "
                        f"({results['failed']} failed, {results['skipped']} skipped)"
                    )
            
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Consolidation loop error: {e}")

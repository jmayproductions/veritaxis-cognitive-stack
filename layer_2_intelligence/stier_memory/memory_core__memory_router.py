#!/usr/bin/env python3
"""
MemoryCore - Memory Router
==========================

Intelligent routing of memory operations to appropriate memory types.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime

from .schemas import (
    MemoryEntry,
    MemoryType,
    MemoryScope,
    MemoryPriority,
    MemoryQuery,
    MemoryQueryResult,
)
from .short_term import ShortTermMemory
from .long_term import LongTermMemory
from .episodic import EpisodicMemory
from .semantic import SemanticMemory
from .vector import VectorMemory
from .task_memory import TaskMemory
from .agent_memory import AgentMemory
from .system_memory import SystemMemory


class MemoryRouter:
    """
    Intelligent memory routing system.
    
    Routes memory operations to the appropriate memory type based on:
    - Memory scope
    - Memory type
    - Content characteristics
    - Access patterns
    - Lifecycle requirements
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize memory router.
        
        Args:
            config: Optional configuration
        """
        self.config = config or {}
        
        # Initialize memory systems
        self.short_term = ShortTermMemory(
            max_entries=self.config.get("short_term_max_entries", 10000),
            default_ttl_seconds=self.config.get("short_term_ttl", 3600),
        )
        
        self.long_term = LongTermMemory(
            db_path=self.config.get("long_term_db_path", "memory.db"),
            encryption_key=self.config.get("encryption_key"),
            enable_compression=self.config.get("enable_compression", True),
        )
        
        self.episodic = EpisodicMemory(
            max_events=self.config.get("episodic_max_events", 50000),
        )
        
        self.semantic = SemanticMemory()
        
        self.vector = VectorMemory(
            dimension=self.config.get("vector_dimension", 1536),
            max_entries=self.config.get("vector_max_entries", 100000),
        )
        
        self.task = TaskMemory(
            default_ttl_hours=self.config.get("task_ttl_hours", 24),
        )
        
        self.agent = AgentMemory()
        
        self.system = SystemMemory(
            storage_path=self.config.get("system_storage_path", "system_memory.json"),
        )
        
        # Statistics
        self._routing_stats = {
            "total_routes": 0,
            "routes_by_type": {},
        }
    
    async def start(self):
        """Start memory systems."""
        await self.short_term.start()
    
    async def stop(self):
        """Stop memory systems."""
        await self.short_term.stop()
    
    async def store(
        self,
        content: Any,
        memory_type: Optional[MemoryType] = None,
        scope: Optional[MemoryScope] = None,
        **kwargs
    ) -> MemoryEntry:
        """
        Store content with intelligent routing.
        
        Args:
            content: Content to store
            memory_type: Explicit memory type (or auto-detect)
            scope: Memory scope
            **kwargs: Additional parameters
            
        Returns:
            Created memory entry
        """
        # Auto-detect memory type if not specified
        if memory_type is None:
            memory_type = self._classify_memory_type(content, scope, **kwargs)
        
        # Route to appropriate memory system
        entry = await self._route_store(memory_type, content, scope, **kwargs)
        
        # Update statistics
        self._routing_stats["total_routes"] += 1
        mem_type_str = memory_type.value
        self._routing_stats["routes_by_type"][mem_type_str] = (
            self._routing_stats["routes_by_type"].get(mem_type_str, 0) + 1
        )
        
        return entry
    
    async def retrieve(
        self,
        memory_id: str,
        memory_type: Optional[MemoryType] = None,
    ) -> Optional[MemoryEntry]:
        """
        Retrieve memory entry.
        
        Args:
            memory_id: Memory identifier
            memory_type: Memory type hint
            
        Returns:
            Memory entry if found
        """
        # Try all memory systems if type not specified
        if memory_type:
            return await self._route_retrieve(memory_type, memory_id)
        
        # Search across all systems
        for mem_type in MemoryType:
            entry = await self._route_retrieve(mem_type, memory_id)
            if entry:
                return entry
        
        return None
    
    async def query(
        self,
        query: MemoryQuery,
    ) -> MemoryQueryResult:
        """
        Query across memory systems.
        
        Args:
            query: Query specification
            
        Returns:
            Combined query results
        """
        # Determine which memory systems to query
        memory_types = query.memory_types or list(MemoryType)
        
        all_entries = []
        total_execution_time = 0.0
        
        for mem_type in memory_types:
            result = await self._route_query(mem_type, query)
            if result:
                all_entries.extend(result.entries)
                total_execution_time += result.execution_time_ms
        
        # Sort and paginate combined results
        all_entries = self._sort_entries(all_entries, query.sort_by, query.sort_order)
        
        total_count = len(all_entries)
        start_idx = query.offset
        end_idx = start_idx + query.limit
        paginated = all_entries[start_idx:end_idx]
        
        return MemoryQueryResult(
            entries=paginated,
            total_count=total_count,
            query=query,
            execution_time_ms=total_execution_time,
            has_more=end_idx < total_count,
            next_offset=end_idx if end_idx < total_count else None,
        )
    
    async def delete(
        self,
        memory_id: str,
        memory_type: Optional[MemoryType] = None,
    ) -> bool:
        """
        Delete memory entry.
        
        Args:
            memory_id: Memory identifier
            memory_type: Memory type hint
            
        Returns:
            True if deleted
        """
        if memory_type:
            return await self._route_delete(memory_type, memory_id)
        
        # Try all systems
        for mem_type in MemoryType:
            if await self._route_delete(mem_type, memory_id):
                return True
        
        return False
    
    def get_statistics(self) -> Dict:
        """Get comprehensive memory statistics."""
        return {
            "routing": self._routing_stats,
            "short_term": self.short_term.get_statistics(),
            "long_term": self.long_term.get_statistics(),
            "episodic": self.episodic.get_statistics(),
            "semantic": self.semantic.get_statistics(),
            "vector": self.vector.get_statistics(),
            "task": self.task.get_statistics(),
            "agent": self.agent.get_statistics(),
            "system": self.system.get_statistics(),
        }
    
    # Internal routing methods
    
    def _classify_memory_type(
        self,
        content: Any,
        scope: Optional[MemoryScope],
        **kwargs
    ) -> MemoryType:
        """Auto-classify memory type based on characteristics."""
        # Explicit type hints
        if kwargs.get("task_id"):
            return MemoryType.TASK
        
        if kwargs.get("agent_id"):
            return MemoryType.AGENT
        
        if kwargs.get("embedding"):
            return MemoryType.VECTOR
        
        if kwargs.get("event_type"):
            return MemoryType.EPISODIC
        
        if kwargs.get("concept_name"):
            return MemoryType.SEMANTIC
        
        # Scope-based
        if scope == MemoryScope.SYSTEM:
            return MemoryType.SYSTEM
        
        if scope in (MemoryScope.REQUEST, MemoryScope.SESSION):
            return MemoryType.SHORT_TERM
        
        # Priority-based
        priority = kwargs.get("priority", MemoryPriority.MEDIUM)
        if priority in (MemoryPriority.CRITICAL, MemoryPriority.HIGH):
            return MemoryType.LONG_TERM
        
        # Default to short-term
        return MemoryType.SHORT_TERM
    
    async def _route_store(
        self,
        memory_type: MemoryType,
        content: Any,
        scope: Optional[MemoryScope],
        **kwargs
    ) -> MemoryEntry:
        """Route store operation."""
        if memory_type == MemoryType.SHORT_TERM:
            return await self.short_term.store(content, scope=scope or MemoryScope.SESSION, **kwargs)
        
        elif memory_type == MemoryType.LONG_TERM:
            return await self.long_term.store(content, scope=scope or MemoryScope.SYSTEM, **kwargs)
        
        elif memory_type == MemoryType.EPISODIC:
            event = await self.episodic.store_event(**kwargs)
            # Wrap event in MemoryEntry
            metadata = kwargs.get("metadata") or {}
            from .schemas import MemoryMetadata
            meta = MemoryMetadata(
                memory_type=MemoryType.EPISODIC,
                scope=scope or MemoryScope.SYSTEM,
            )
            return MemoryEntry(metadata=meta, content=event)
        
        elif memory_type == MemoryType.SEMANTIC:
            concept = await self.semantic.store_concept(**kwargs)
            from .schemas import MemoryMetadata
            meta = MemoryMetadata(
                memory_type=MemoryType.SEMANTIC,
                scope=MemoryScope.SYSTEM,
            )
            return MemoryEntry(metadata=meta, content=concept)
        
        elif memory_type == MemoryType.VECTOR:
            return await self.vector.store(content, **kwargs)
        
        elif memory_type == MemoryType.TASK:
            return await self.task.store(**kwargs)
        
        elif memory_type == MemoryType.AGENT:
            return await self.agent.store(**kwargs)
        
        elif memory_type == MemoryType.SYSTEM:
            return await self.system.store(**kwargs)
        
        else:
            raise ValueError(f"Unknown memory type: {memory_type}")
    
    async def _route_retrieve(
        self,
        memory_type: MemoryType,
        memory_id: str,
    ) -> Optional[MemoryEntry]:
        """Route retrieve operation."""
        if memory_type == MemoryType.SHORT_TERM:
            return await self.short_term.retrieve(memory_id)
        
        elif memory_type == MemoryType.LONG_TERM:
            return await self.long_term.retrieve(memory_id)
        
        elif memory_type == MemoryType.VECTOR:
            return await self.vector.retrieve(memory_id)
        
        elif memory_type == MemoryType.SYSTEM:
            return await self.system.retrieve(memory_id)
        
        # Others don't have simple ID-based retrieval
        return None
    
    async def _route_query(
        self,
        memory_type: MemoryType,
        query: MemoryQuery,
    ) -> Optional[MemoryQueryResult]:
        """Route query operation."""
        if memory_type == MemoryType.SHORT_TERM:
            return await self.short_term.query(query)
        
        elif memory_type == MemoryType.LONG_TERM:
            return await self.long_term.query(query)
        
        # Others require specialized queries
        return None
    
    async def _route_delete(
        self,
        memory_type: MemoryType,
        memory_id: str,
    ) -> bool:
        """Route delete operation."""
        if memory_type == MemoryType.SHORT_TERM:
            return await self.short_term.delete(memory_id)
        
        elif memory_type == MemoryType.LONG_TERM:
            return await self.long_term.delete(memory_id)
        
        elif memory_type == MemoryType.VECTOR:
            return await self.vector.retrieve(memory_id) is not None
        
        elif memory_type == MemoryType.SYSTEM:
            return await self.system.delete(memory_id)
        
        return False
    
    def _sort_entries(
        self,
        entries: List[MemoryEntry],
        sort_by: str,
        sort_order: str
    ) -> List[MemoryEntry]:
        """Sort entries."""
        reverse = (sort_order == "desc")
        
        if sort_by == "created_at":
            entries.sort(key=lambda e: e.metadata.created_at, reverse=reverse)
        elif sort_by == "accessed_at":
            entries.sort(key=lambda e: e.metadata.accessed_at, reverse=reverse)
        
        return entries

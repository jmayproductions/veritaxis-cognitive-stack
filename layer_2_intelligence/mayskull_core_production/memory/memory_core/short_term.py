#!/usr/bin/env python3
"""
MemoryCore - Short-Term Memory
==============================

Volatile, session-scoped memory with TTL-based expiration.
"""

import asyncio
from collections import OrderedDict
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time

from .schemas import (
    MemoryEntry,
    MemoryMetadata,
    MemoryType,
    MemoryScope,
    MemoryPriority,
    DecayStrategy,
    StorageBackend,
    MemoryQuery,
    MemoryQueryResult,
)


class ShortTermMemory:
    """
    Short-term memory implementation.
    
    Features:
    - Fast in-memory storage
    - TTL-based expiration
    - LRU eviction when capacity reached
    - Request/session scoped
    - Volatile (no persistence)
    """
    
    def __init__(
        self,
        max_entries: int = 10000,
        default_ttl_seconds: int = 3600,
        cleanup_interval_seconds: int = 60,
    ):
        """
        Initialize short-term memory.
        
        Args:
            max_entries: Maximum number of entries
            default_ttl_seconds: Default TTL for entries
            cleanup_interval_seconds: Cleanup task interval
        """
        self.max_entries = max_entries
        self.default_ttl_seconds = default_ttl_seconds
        self.cleanup_interval_seconds = cleanup_interval_seconds
        
        # Storage (OrderedDict for LRU)
        self._storage: OrderedDict[str, MemoryEntry] = OrderedDict()
        
        # Index by scope
        self._scope_index: Dict[MemoryScope, List[str]] = {}
        self._session_index: Dict[str, List[str]] = {}
        
        # Statistics
        self._read_count = 0
        self._write_count = 0
        self._eviction_count = 0
        self._expiration_count = 0
        
        # Cleanup task
        self._cleanup_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start background cleanup task."""
        if not self._cleanup_task:
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())
    
    async def stop(self):
        """Stop background cleanup task."""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
            self._cleanup_task = None
    
    async def store(
        self,
        content: any,
        scope: MemoryScope = MemoryScope.SESSION,
        session_id: Optional[str] = None,
        ttl_seconds: Optional[int] = None,
        priority: MemoryPriority = MemoryPriority.MEDIUM,
        tags: Optional[List[str]] = None,
        **kwargs
    ) -> MemoryEntry:
        """
        Store entry in short-term memory.
        
        Args:
            content: Content to store
            scope: Memory scope
            session_id: Session identifier
            ttl_seconds: Time-to-live
            priority: Memory priority
            tags: Optional tags
            
        Returns:
            Created memory entry
        """
        self._write_count += 1
        
        # Calculate expiration
        ttl = ttl_seconds if ttl_seconds is not None else self.default_ttl_seconds
        expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        # Create metadata
        metadata = MemoryMetadata(
            memory_type=MemoryType.SHORT_TERM,
            scope=scope,
            priority=priority,
            session_id=session_id,
            expires_at=expires_at,
            storage_backend=StorageBackend.MEMORY,
            decay_strategy=DecayStrategy.TTL,
            ttl_seconds=ttl,
            tags=tags or [],
        )
        
        # Create entry
        entry = MemoryEntry(
            metadata=metadata,
            content=content,
            **kwargs
        )
        
        # Evict if necessary
        if len(self._storage) >= self.max_entries:
            await self._evict_lru()
        
        # Store
        self._storage[metadata.memory_id] = entry
        self._storage.move_to_end(metadata.memory_id)
        
        # Update indexes
        if scope not in self._scope_index:
            self._scope_index[scope] = []
        self._scope_index[scope].append(metadata.memory_id)
        
        if session_id:
            if session_id not in self._session_index:
                self._session_index[session_id] = []
            self._session_index[session_id].append(metadata.memory_id)
        
        return entry
    
    async def retrieve(self, memory_id: str) -> Optional[MemoryEntry]:
        """
        Retrieve entry by ID.
        
        Args:
            memory_id: Memory identifier
            
        Returns:
            Memory entry if found and not expired
        """
        self._read_count += 1
        
        entry = self._storage.get(memory_id)
        
        if not entry:
            return None
        
        # Check expiration
        if self._is_expired(entry):
            await self.delete(memory_id)
            return None
        
        # Update access tracking
        entry.metadata.accessed_at = datetime.utcnow()
        entry.metadata.access_count += 1
        
        # Move to end (LRU)
        self._storage.move_to_end(memory_id)
        
        return entry
    
    async def query(self, query: MemoryQuery) -> MemoryQueryResult:
        """
        Query short-term memory.
        
        Args:
            query: Query specification
            
        Returns:
            Query results
        """
        start_time = time.perf_counter()
        
        results: List[MemoryEntry] = []
        
        # Filter entries
        for entry in self._storage.values():
            # Skip expired
            if query.exclude_expired and self._is_expired(entry):
                continue
            
            # Check filters
            if not self._matches_query(entry, query):
                continue
            
            results.append(entry)
        
        # Sort
        results = self._sort_results(results, query.sort_by, query.sort_order)
        
        # Paginate
        total_count = len(results)
        start_idx = query.offset
        end_idx = start_idx + query.limit
        paginated = results[start_idx:end_idx]
        
        execution_time = (time.perf_counter() - start_time) * 1000
        
        return MemoryQueryResult(
            entries=paginated,
            total_count=total_count,
            query=query,
            execution_time_ms=execution_time,
            has_more=end_idx < total_count,
            next_offset=end_idx if end_idx < total_count else None,
        )
    
    async def delete(self, memory_id: str) -> bool:
        """
        Delete entry from memory.
        
        Args:
            memory_id: Memory identifier
            
        Returns:
            True if deleted
        """
        if memory_id not in self._storage:
            return False
        
        entry = self._storage[memory_id]
        
        # Remove from indexes
        scope = entry.metadata.scope
        if scope in self._scope_index:
            if memory_id in self._scope_index[scope]:
                self._scope_index[scope].remove(memory_id)
        
        session_id = entry.metadata.session_id
        if session_id and session_id in self._session_index:
            if memory_id in self._session_index[session_id]:
                self._session_index[session_id].remove(memory_id)
        
        # Remove from storage
        del self._storage[memory_id]
        
        return True
    
    async def clear_session(self, session_id: str) -> int:
        """
        Clear all memories for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Number of entries cleared
        """
        if session_id not in self._session_index:
            return 0
        
        memory_ids = list(self._session_index[session_id])
        
        for memory_id in memory_ids:
            await self.delete(memory_id)
        
        del self._session_index[session_id]
        
        return len(memory_ids)
    
    async def clear_scope(self, scope: MemoryScope) -> int:
        """
        Clear all memories for a scope.
        
        Args:
            scope: Memory scope
            
        Returns:
            Number of entries cleared
        """
        if scope not in self._scope_index:
            return 0
        
        memory_ids = list(self._scope_index[scope])
        
        for memory_id in memory_ids:
            await self.delete(memory_id)
        
        del self._scope_index[scope]
        
        return len(memory_ids)
    
    def get_statistics(self) -> Dict:
        """Get memory statistics."""
        total_size = sum(e.size_bytes for e in self._storage.values())
        
        return {
            "total_entries": len(self._storage),
            "total_size_bytes": total_size,
            "max_entries": self.max_entries,
            "capacity_used": len(self._storage) / self.max_entries,
            "read_count": self._read_count,
            "write_count": self._write_count,
            "eviction_count": self._eviction_count,
            "expiration_count": self._expiration_count,
        }
    
    # Internal methods
    
    def _is_expired(self, entry: MemoryEntry) -> bool:
        """Check if entry is expired."""
        if not entry.metadata.expires_at:
            return False
        return datetime.utcnow() > entry.metadata.expires_at
    
    def _matches_query(self, entry: MemoryEntry, query: MemoryQuery) -> bool:
        """Check if entry matches query."""
        # Scope filter
        if query.scopes and entry.metadata.scope not in query.scopes:
            return False
        
        # Session filter
        if query.session_id and entry.metadata.session_id != query.session_id:
            return False
        
        # Tags filter
        if query.tags:
            if not any(tag in entry.metadata.tags for tag in query.tags):
                return False
        
        # Time filters
        if query.created_after and entry.metadata.created_at < query.created_after:
            return False
        
        if query.created_before and entry.metadata.created_at > query.created_before:
            return False
        
        # Text search
        if query.text_search:
            content_str = str(entry.content).lower()
            if query.text_search.lower() not in content_str:
                return False
        
        return True
    
    def _sort_results(
        self,
        results: List[MemoryEntry],
        sort_by: str,
        sort_order: str
    ) -> List[MemoryEntry]:
        """Sort query results."""
        reverse = (sort_order == "desc")
        
        if sort_by == "created_at":
            results.sort(key=lambda e: e.metadata.created_at, reverse=reverse)
        elif sort_by == "accessed_at":
            results.sort(key=lambda e: e.metadata.accessed_at, reverse=reverse)
        elif sort_by == "priority":
            priority_order = {
                MemoryPriority.CRITICAL: 5,
                MemoryPriority.HIGH: 4,
                MemoryPriority.MEDIUM: 3,
                MemoryPriority.LOW: 2,
                MemoryPriority.TRANSIENT: 1,
            }
            results.sort(
                key=lambda e: priority_order.get(e.metadata.priority, 0),
                reverse=reverse
            )
        
        return results
    
    async def _evict_lru(self):
        """Evict least recently used entry."""
        if not self._storage:
            return
        
        # Get oldest entry (first in OrderedDict)
        oldest_id = next(iter(self._storage))
        await self.delete(oldest_id)
        self._eviction_count += 1
    
    async def _cleanup_loop(self):
        """Background cleanup of expired entries."""
        while True:
            try:
                await asyncio.sleep(self.cleanup_interval_seconds)
                await self._cleanup_expired()
            except asyncio.CancelledError:
                break
            except Exception as e:
                # Log error but continue
                pass
    
    async def _cleanup_expired(self):
        """Remove expired entries."""
        expired_ids = [
            memory_id
            for memory_id, entry in self._storage.items()
            if self._is_expired(entry)
        ]
        
        for memory_id in expired_ids:
            await self.delete(memory_id)
            self._expiration_count += 1

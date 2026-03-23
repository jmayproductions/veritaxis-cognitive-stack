# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Working Memory
# ═══════════════════════════════════════════════════════════════════════════════
# In-memory short-term storage with LRU eviction and TTL support.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from collections import OrderedDict
from datetime import datetime
from typing import Any, ClassVar, Dict, List, Optional, Set

from .base_memory import (
    BaseMemory,
    MemoryEntry,
    MemoryConfig,
    MemoryType,
    RetrievalResult,
)


class WorkingMemory(BaseMemory):
    """
    In-memory working memory implementation.
    
    Features:
    - LRU eviction when capacity is reached
    - TTL-based expiration
    - Fast keyword search
    - Thread-safe operations
    
    Example:
        memory = WorkingMemory(
            memory_config=MemoryConfig(max_entries=100)
        )
        async with memory.lifecycle() as m:
            await m.store("User prefers dark mode", importance=0.8)
            results = await m.retrieve("dark mode")
    """
    
    MODULE_NAME: ClassVar[str] = "WorkingMemory"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"memory", "working_memory"}
    
    def __init__(
        self,
        memory_config: Optional[MemoryConfig] = None,
        **kwargs,
    ):
        """Initialize working memory."""
        config = memory_config or MemoryConfig(
            memory_type=MemoryType.WORKING,
            max_entries=1000,
            default_ttl_seconds=3600,  # 1 hour default
            auto_cleanup=True,
        )
        
        super().__init__(memory_config=config, **kwargs)
        
        self._storage: OrderedDict[str, MemoryEntry] = OrderedDict()
        self._lock = asyncio.Lock()
        self._cleanup_task: Optional[asyncio.Task] = None
    
    async def _on_initialize(self) -> None:
        """Start background cleanup task."""
        if self._memory_config.auto_cleanup:
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())
    
    async def _on_shutdown(self) -> None:
        """Stop background cleanup task."""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
    
    async def _cleanup_loop(self) -> None:
        """Background task to clean up expired entries."""
        while True:
            try:
                await asyncio.sleep(self._memory_config.cleanup_interval_seconds)
                count = await self._cleanup_expired()
                if count > 0:
                    self._logger.debug(f"Cleaned up {count} expired entries")
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Cleanup error: {e}")
    
    async def _cleanup_expired(self) -> int:
        """Remove expired entries."""
        async with self._lock:
            now = datetime.utcnow()
            expired_ids = [
                entry_id for entry_id, entry in self._storage.items()
                if entry.is_expired
            ]
            
            for entry_id in expired_ids:
                del self._storage[entry_id]
            
            self._memory_metrics.entry_count = len(self._storage)
            self._memory_metrics.last_cleanup = now
            
            return len(expired_ids)
    
    async def _store(self, entry: MemoryEntry) -> None:
        """Store an entry with LRU tracking."""
        async with self._lock:
            # If at capacity, remove least recently used
            while len(self._storage) >= self._memory_config.max_entries:
                self._storage.popitem(last=False)
                self._memory_metrics.entry_count -= 1
            
            self._storage[entry.id] = entry
            # Move to end (most recently used)
            self._storage.move_to_end(entry.id)
    
    async def _retrieve(
        self,
        query: str,
        limit: int,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[RetrievalResult]:
        """Retrieve entries using keyword matching."""
        async with self._lock:
            results: List[RetrievalResult] = []
            query_lower = query.lower()
            query_words = set(query_lower.split())
            
            for entry in self._storage.values():
                if entry.is_expired:
                    continue
                
                # Apply metadata filters
                if filters:
                    skip = False
                    for key, value in filters.items():
                        if entry.metadata.get(key) != value:
                            skip = True
                            break
                    if skip:
                        continue
                
                # Calculate relevance score
                content_lower = entry.content.lower()
                content_words = set(content_lower.split())
                
                # Score based on word overlap
                overlap = len(query_words & content_words)
                if overlap > 0:
                    score = overlap / max(len(query_words), 1)
                    score = min(score, 1.0)
                    
                    # Boost by importance
                    score = score * 0.7 + entry.importance * 0.3
                    
                    results.append(RetrievalResult(
                        entry=entry,
                        score=score,
                        match_type="keyword",
                    ))
                elif query_lower in content_lower:
                    # Substring match
                    results.append(RetrievalResult(
                        entry=entry,
                        score=0.5 + entry.importance * 0.2,
                        match_type="substring",
                    ))
            
            # Sort by score and limit
            results.sort(key=lambda r: r.score, reverse=True)
            return results[:limit]
    
    async def _get(self, entry_id: str) -> Optional[MemoryEntry]:
        """Get a specific entry by ID."""
        async with self._lock:
            entry = self._storage.get(entry_id)
            if entry and not entry.is_expired:
                # Move to end (most recently used)
                self._storage.move_to_end(entry_id)
                return entry
            return None
    
    async def _update(self, entry: MemoryEntry) -> None:
        """Update an entry."""
        async with self._lock:
            if entry.id in self._storage:
                self._storage[entry.id] = entry
                self._storage.move_to_end(entry.id)
    
    async def _delete(self, entry_id: str) -> bool:
        """Delete an entry."""
        async with self._lock:
            if entry_id in self._storage:
                del self._storage[entry_id]
                return True
            return False
    
    async def _clear(self) -> int:
        """Clear all entries."""
        async with self._lock:
            count = len(self._storage)
            self._storage.clear()
            return count
    
    async def get_recent(self, limit: int = 10) -> List[MemoryEntry]:
        """Get the most recently accessed entries."""
        async with self._lock:
            entries = list(self._storage.values())[-limit:]
            return [e for e in reversed(entries) if not e.is_expired]

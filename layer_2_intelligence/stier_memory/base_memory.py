# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Base Memory
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation class for memory system implementations.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import uuid
from abc import abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, ClassVar, Dict, Generic, List, Optional, Set, TypeVar

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreMemoryError,
    MemoryStorageError,
    MemoryRetrievalError,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

T = TypeVar('T')


class MemoryType(Enum):
    """Types of memory."""
    WORKING = auto()     # Short-term, session-scoped
    EPISODIC = auto()    # Event and interaction history
    SEMANTIC = auto()    # Knowledge and facts
    PROCEDURAL = auto()  # Skills and behaviors
    VECTOR = auto()      # Embedding-based


@dataclass
class MemoryEntry:
    """A single entry in memory."""
    id: str
    content: str
    memory_type: MemoryType = MemoryType.WORKING
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    importance: float = 0.5
    access_count: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    
    @classmethod
    def create(
        cls,
        content: str,
        memory_type: MemoryType = MemoryType.WORKING,
        **kwargs,
    ) -> MemoryEntry:
        """Factory method to create a new entry."""
        return cls(
            id=str(uuid.uuid4()),
            content=content,
            memory_type=memory_type,
            **kwargs,
        )
    
    @property
    def is_expired(self) -> bool:
        """Check if the entry has expired."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at
    
    def touch(self) -> None:
        """Update access tracking."""
        self.access_count += 1
        self.updated_at = datetime.utcnow()


@dataclass
class RetrievalResult:
    """Result from memory retrieval."""
    entry: MemoryEntry
    score: float = 1.0
    match_type: str = "exact"


@dataclass
class MemoryConfig:
    """Configuration for memory system."""
    memory_type: MemoryType = MemoryType.WORKING
    max_entries: int = 1000
    default_ttl_seconds: Optional[int] = None
    auto_cleanup: bool = True
    cleanup_interval_seconds: int = 300
    importance_threshold: float = 0.0


@dataclass
class MemoryMetrics:
    """Metrics for memory system."""
    entry_count: int = 0
    total_size_bytes: int = 0
    retrieval_count: int = 0
    storage_count: int = 0
    hit_rate: float = 0.0
    last_cleanup: Optional[datetime] = None


# ═══════════════════════════════════════════════════════════════════════════════
# BASE MEMORY IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

class BaseMemory(BaseModule[str, List[RetrievalResult]], Generic[T]):
    """
    Foundation base class for all memory implementations.
    
    Provides:
    - CRUD operations for memory entries
    - Query interface
    - TTL and cleanup
    - Importance scoring
    - Full observability
    
    Subclasses must implement:
    - _store: Store an entry
    - _retrieve: Retrieve entries by query
    - _delete: Delete an entry
    
    Example:
        class MyMemory(BaseMemory):
            async def _store(self, entry: MemoryEntry) -> None:
                self._storage[entry.id] = entry
                
            async def _retrieve(self, query: str, limit: int) -> List[RetrievalResult]:
                # Search logic here
                return results
    """
    
    MODULE_NAME: ClassVar[str] = "BaseMemory"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"memory", "storage"}
    
    def __init__(
        self,
        memory_config: Optional[MemoryConfig] = None,
        **kwargs,
    ):
        """
        Initialize the memory system.
        
        Args:
            memory_config: Memory configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._memory_config = memory_config or MemoryConfig()
        self._memory_metrics = MemoryMetrics()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROPERTIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def memory_config(self) -> MemoryConfig:
        """Get the memory configuration."""
        return self._memory_config
    
    @property
    def memory_metrics(self) -> MemoryMetrics:
        """Get memory metrics."""
        return self._memory_metrics
    
    @property
    def entry_count(self) -> int:
        """Get the current entry count."""
        return self._memory_metrics.entry_count
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PUBLIC API
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def store(
        self,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        importance: float = 0.5,
        ttl_seconds: Optional[int] = None,
    ) -> Result[MemoryEntry, Exception]:
        """
        Store content in memory.
        
        Args:
            content: Content to store
            metadata: Optional metadata
            importance: Importance score (0-1)
            ttl_seconds: Time-to-live in seconds
            
        Returns:
            Result containing the stored entry or an error
        """
        # Check capacity
        if self._memory_metrics.entry_count >= self._memory_config.max_entries:
            if self._memory_config.auto_cleanup:
                await self._cleanup_expired()
            
            if self._memory_metrics.entry_count >= self._memory_config.max_entries:
                return Err(MemoryStorageError("Memory capacity exceeded"))
        
        # Create entry
        ttl = ttl_seconds or self._memory_config.default_ttl_seconds
        expires_at = None
        if ttl:
            from datetime import timedelta
            expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        entry = MemoryEntry.create(
            content=content,
            memory_type=self._memory_config.memory_type,
            metadata=metadata or {},
            importance=importance,
            expires_at=expires_at,
        )
        
        try:
            await self._store(entry)
            
            self._memory_metrics.entry_count += 1
            self._memory_metrics.storage_count += 1
            self._memory_metrics.total_size_bytes += len(content.encode())
            
            await self._emit_event("memory_stored", {
                "entry_id": entry.id,
                "content_length": len(content),
            })
            
            return Ok(entry)
            
        except Exception as e:
            return Err(MemoryStorageError(f"Failed to store entry: {e}", cause=e))
    
    async def retrieve(
        self,
        query: str,
        limit: int = 10,
        min_score: float = 0.0,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Result[List[RetrievalResult], Exception]:
        """
        Retrieve entries matching a query.
        
        Args:
            query: Search query
            limit: Maximum number of results
            min_score: Minimum relevance score
            filters: Optional metadata filters
            
        Returns:
            Result containing matching entries or an error
        """
        try:
            results = await self._retrieve(query, limit, filters)
            
            # Filter by score
            results = [r for r in results if r.score >= min_score]
            
            # Update access tracking
            for result in results:
                result.entry.touch()
            
            self._memory_metrics.retrieval_count += 1
            
            await self._emit_event("memory_retrieved", {
                "query_length": len(query),
                "result_count": len(results),
            })
            
            return Ok(results)
            
        except Exception as e:
            return Err(MemoryRetrievalError(f"Failed to retrieve entries: {e}", cause=e))
    
    async def get(self, entry_id: str) -> Result[Optional[MemoryEntry], Exception]:
        """
        Get a specific entry by ID.
        
        Args:
            entry_id: The entry ID
            
        Returns:
            Result containing the entry or None if not found
        """
        try:
            entry = await self._get(entry_id)
            if entry and not entry.is_expired:
                entry.touch()
                return Ok(entry)
            return Ok(None)
        except Exception as e:
            return Err(MemoryRetrievalError(f"Failed to get entry: {e}", cause=e))
    
    async def update(
        self,
        entry_id: str,
        content: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        importance: Optional[float] = None,
    ) -> Result[MemoryEntry, Exception]:
        """
        Update an existing entry.
        
        Args:
            entry_id: The entry ID
            content: New content (optional)
            metadata: New metadata (optional)
            importance: New importance (optional)
            
        Returns:
            Result containing the updated entry or an error
        """
        try:
            entry = await self._get(entry_id)
            if entry is None:
                return Err(MemoryRetrievalError(f"Entry {entry_id} not found"))
            
            if content is not None:
                entry.content = content
            if metadata is not None:
                entry.metadata.update(metadata)
            if importance is not None:
                entry.importance = importance
            
            entry.updated_at = datetime.utcnow()
            
            await self._update(entry)
            return Ok(entry)
            
        except Exception as e:
            return Err(MemoryStorageError(f"Failed to update entry: {e}", cause=e))
    
    async def delete(self, entry_id: str) -> Result[bool, Exception]:
        """
        Delete an entry.
        
        Args:
            entry_id: The entry ID
            
        Returns:
            Result indicating success or failure
        """
        try:
            deleted = await self._delete(entry_id)
            if deleted:
                self._memory_metrics.entry_count -= 1
            return Ok(deleted)
        except Exception as e:
            return Err(MemoryStorageError(f"Failed to delete entry: {e}", cause=e))
    
    async def clear(self) -> Result[int, Exception]:
        """
        Clear all entries.
        
        Returns:
            Result containing the number of entries cleared
        """
        try:
            count = await self._clear()
            self._memory_metrics.entry_count = 0
            self._memory_metrics.total_size_bytes = 0
            return Ok(count)
        except Exception as e:
            return Err(MemoryStorageError(f"Failed to clear memory: {e}", cause=e))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MAIN EXECUTION (for BaseModule interface)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute(
        self,
        input: str,
        context: ExecutionContext,
    ) -> Result[List[RetrievalResult], Exception]:
        """Execute a retrieval query."""
        return await self.retrieve(input)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CLEANUP
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _cleanup_expired(self) -> int:
        """Remove expired entries. Returns count removed."""
        # Default implementation - subclasses can override
        return 0
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ABSTRACT METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    @abstractmethod
    async def _store(self, entry: MemoryEntry) -> None:
        """Store an entry."""
        ...
    
    @abstractmethod
    async def _retrieve(
        self,
        query: str,
        limit: int,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[RetrievalResult]:
        """Retrieve entries matching a query."""
        ...
    
    @abstractmethod
    async def _get(self, entry_id: str) -> Optional[MemoryEntry]:
        """Get a specific entry by ID."""
        ...
    
    async def _update(self, entry: MemoryEntry) -> None:
        """Update an entry. Default: store again."""
        await self._store(entry)
    
    @abstractmethod
    async def _delete(self, entry_id: str) -> bool:
        """Delete an entry."""
        ...
    
    @abstractmethod
    async def _clear(self) -> int:
        """Clear all entries."""
        ...

"""
Working Memory - Session-Scoped Task Continuity

Session-scoped memory for active context and task continuity.
Bridges short-term and episodic memory with intelligent consolidation.
"""

import asyncio
from collections import OrderedDict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
import logging

from .schemas import (
    MemoryEntry,
    MemoryType,
    MemoryMetadata,
    MemoryStatus,
    AccessLevel,
    PrivacyLevel,
)


class WorkingMemory:
    """
    Session-scoped working memory for active tasks and continuity.
    
    Features:
    - Session-based memory isolation
    - Active context tracking
    - Task continuity across requests
    - Automatic consolidation to episodic
    - Priority-based retention
    - Fast lookup and retrieval
    
    Memory Lifecycle:
    1. Active: Currently in use
    2. Warm: Recently accessed
    3. Cold: Inactive but retained
    4. Consolidating: Moving to episodic
    5. Archived: Stored in episodic
    
    Integration:
    - CognitiveRouter: Provides session context
    - ShortTermMemory: Promotes important items
    - EpisodicMemory: Consolidates session history
    - MemoryBus: Event-driven updates
    """
    
    def __init__(
        self,
        session_ttl_seconds: int = 86400,  # 24 hours
        max_entries_per_session: int = 1000,
        auto_consolidate: bool = True,
        consolidation_threshold: float = 0.7,
    ):
        """
        Initialize working memory.
        
        Args:
            session_ttl_seconds: Session lifetime
            max_entries_per_session: Max memories per session
            auto_consolidate: Enable automatic consolidation
            consolidation_threshold: Importance threshold for consolidation
        """
        self._session_ttl = timedelta(seconds=session_ttl_seconds)
        self._max_entries_per_session = max_entries_per_session
        self._auto_consolidate = auto_consolidate
        self._consolidation_threshold = consolidation_threshold
        
        # Storage: session_id -> OrderedDict[memory_id, MemoryEntry]
        self._sessions: Dict[str, OrderedDict] = {}
        
        # Session metadata
        self._session_metadata: Dict[str, Dict[str, Any]] = {}
        
        # Active context tracking
        self._active_context: Dict[str, Set[str]] = {}  # session_id -> memory_ids
        
        # Locks
        self._lock = asyncio.Lock()
        self._session_locks: Dict[str, asyncio.Lock] = {}
        
        # Background tasks
        self._cleanup_task: Optional[asyncio.Task] = None
        self._consolidation_task: Optional[asyncio.Task] = None
        
        # Statistics
        self._stats = {
            "total_sessions": 0,
            "active_sessions": 0,
            "total_memories": 0,
            "consolidations": 0,
            "evictions": 0,
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def start(self) -> None:
        """Start background tasks."""
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        if self._auto_consolidate:
            self._consolidation_task = asyncio.create_task(self._consolidation_loop())
        
        self._logger.info("WorkingMemory started")
    
    async def stop(self) -> None:
        """Stop background tasks."""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        if self._consolidation_task:
            self._consolidation_task.cancel()
            try:
                await self._consolidation_task
            except asyncio.CancelledError:
                pass
        
        self._logger.info("WorkingMemory stopped")
    
    async def store(
        self,
        session_id: str,
        content: Dict[str, Any],
        importance: float = 0.5,
        tags: Optional[List[str]] = None,
        context_active: bool = True,
    ) -> MemoryEntry:
        """
        Store memory in working memory.
        
        Args:
            session_id: Session identifier
            content: Memory content
            importance: Importance score (0.0-1.0)
            tags: Optional tags
            context_active: Mark as active context
            
        Returns:
            Stored memory entry
        """
        lock = await self._get_session_lock(session_id)
        
        async with lock:
            # Create session if needed
            if session_id not in self._sessions:
                await self._create_session(session_id)
            
            # Create memory entry
            metadata = MemoryMetadata(
                importance=importance,
                tags=tags or [],
            )
            
            entry = MemoryEntry(
                memory_type=MemoryType.WORKING,
                content=content,
                metadata=metadata,
                status=MemoryStatus.ACTIVE,
                access_level=AccessLevel.PRIVATE,
            )
            
            # Store in session
            self._sessions[session_id][entry.memory_id] = entry
            
            # Track active context
            if context_active:
                self._active_context[session_id].add(entry.memory_id)
            
            # Check capacity and evict if needed
            await self._check_capacity(session_id)
            
            # Update stats
            self._stats["total_memories"] += 1
            
            # Update session activity
            self._session_metadata[session_id]["last_activity"] = datetime.utcnow()
        
        self._logger.debug(f"Stored memory {entry.memory_id} in session {session_id}")
        
        return entry
    
    async def retrieve(
        self,
        session_id: str,
        memory_id: Optional[str] = None,
        tags: Optional[List[str]] = None,
        active_only: bool = False,
        limit: int = 10,
    ) -> List[MemoryEntry]:
        """
        Retrieve memories from working memory.
        
        Args:
            session_id: Session identifier
            memory_id: Specific memory ID
            tags: Filter by tags
            active_only: Only active context
            limit: Maximum results
            
        Returns:
            List of matching memories
        """
        lock = await self._get_session_lock(session_id)
        
        async with lock:
            if session_id not in self._sessions:
                return []
            
            memories = self._sessions[session_id].values()
            
            # Filter by memory_id
            if memory_id:
                memory = self._sessions[session_id].get(memory_id)
                return [memory] if memory else []
            
            # Filter by active context
            if active_only:
                active_ids = self._active_context.get(session_id, set())
                memories = [m for m in memories if m.memory_id in active_ids]
            
            # Filter by tags
            if tags:
                tag_set = set(tags)
                memories = [
                    m for m in memories
                    if set(m.metadata.tags) & tag_set
                ]
            
            # Sort by recency and importance
            memories = sorted(
                memories,
                key=lambda m: (m.metadata.importance, m.metadata.accessed_at),
                reverse=True,
            )
            
            # Update access tracking
            for memory in memories[:limit]:
                memory.metadata.accessed_at = datetime.utcnow()
                memory.metadata.access_count += 1
        
        return list(memories[:limit])
    
    async def update(
        self,
        session_id: str,
        memory_id: str,
        content: Optional[Dict[str, Any]] = None,
        importance: Optional[float] = None,
        active: Optional[bool] = None,
    ) -> bool:
        """
        Update memory entry.
        
        Args:
            session_id: Session identifier
            memory_id: Memory to update
            content: New content
            importance: New importance
            active: Set active context status
            
        Returns:
            True if updated successfully
        """
        lock = await self._get_session_lock(session_id)
        
        async with lock:
            if session_id not in self._sessions:
                return False
            
            memory = self._sessions[session_id].get(memory_id)
            if not memory:
                return False
            
            # Update fields
            if content is not None:
                memory.content = content
                memory.metadata.updated_at = datetime.utcnow()
                memory.metadata.version += 1
            
            if importance is not None:
                memory.metadata.importance = importance
            
            if active is not None:
                if active:
                    self._active_context[session_id].add(memory_id)
                else:
                    self._active_context[session_id].discard(memory_id)
        
        return True
    
    async def consolidate_session(
        self,
        session_id: str,
        force: bool = False,
    ) -> List[MemoryEntry]:
        """
        Consolidate session memories to episodic.
        
        Args:
            session_id: Session to consolidate
            force: Force consolidation regardless of threshold
            
        Returns:
            List of consolidated memories
        """
        lock = await self._get_session_lock(session_id)
        
        consolidated = []
        
        async with lock:
            if session_id not in self._sessions:
                return consolidated
            
            # Find memories to consolidate
            for memory_id, memory in list(self._sessions[session_id].items()):
                should_consolidate = (
                    force or
                    memory.metadata.importance >= self._consolidation_threshold or
                    memory.metadata.access_count >= 3
                )
                
                if should_consolidate:
                    # Mark for consolidation
                    memory.status = MemoryStatus.CONSOLIDATING
                    consolidated.append(memory)
                    
                    # Remove from active context
                    self._active_context[session_id].discard(memory_id)
            
            self._stats["consolidations"] += len(consolidated)
        
        self._logger.info(f"Consolidated {len(consolidated)} memories from session {session_id}")
        
        return consolidated
    
    async def get_session_context(
        self,
        session_id: str,
    ) -> Dict[str, Any]:
        """
        Get active context for session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session context summary
        """
        lock = await self._get_session_lock(session_id)
        
        async with lock:
            if session_id not in self._sessions:
                return {}
            
            active_ids = self._active_context.get(session_id, set())
            active_memories = [
                self._sessions[session_id][mid]
                for mid in active_ids
                if mid in self._sessions[session_id]
            ]
            
            metadata = self._session_metadata.get(session_id, {})
            
            return {
                "session_id": session_id,
                "active_count": len(active_memories),
                "total_count": len(self._sessions[session_id]),
                "created_at": metadata.get("created_at"),
                "last_activity": metadata.get("last_activity"),
                "memories": [
                    {
                        "memory_id": m.memory_id,
                        "importance": m.metadata.importance,
                        "tags": m.metadata.tags,
                        "access_count": m.metadata.access_count,
                    }
                    for m in active_memories
                ],
            }
    
    async def clear_session(
        self,
        session_id: str,
        consolidate_first: bool = True,
    ) -> int:
        """
        Clear session memories.
        
        Args:
            session_id: Session to clear
            consolidate_first: Consolidate before clearing
            
        Returns:
            Number of memories cleared
        """
        if consolidate_first:
            await self.consolidate_session(session_id, force=True)
        
        lock = await self._get_session_lock(session_id)
        
        async with lock:
            if session_id not in self._sessions:
                return 0
            
            count = len(self._sessions[session_id])
            
            del self._sessions[session_id]
            del self._session_metadata[session_id]
            del self._active_context[session_id]
            del self._session_locks[session_id]
            
            self._stats["active_sessions"] -= 1
            self._stats["total_memories"] -= count
        
        return count
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get working memory statistics."""
        async with self._lock:
            return {
                **self._stats,
                "session_count": len(self._sessions),
            }
    
    # ===== Private Methods =====
    
    async def _create_session(self, session_id: str) -> None:
        """Create new session."""
        self._sessions[session_id] = OrderedDict()
        self._session_metadata[session_id] = {
            "created_at": datetime.utcnow(),
            "last_activity": datetime.utcnow(),
        }
        self._active_context[session_id] = set()
        
        self._stats["total_sessions"] += 1
        self._stats["active_sessions"] += 1
    
    async def _get_session_lock(self, session_id: str) -> asyncio.Lock:
        """Get or create lock for session."""
        if session_id not in self._session_locks:
            self._session_locks[session_id] = asyncio.Lock()
        return self._session_locks[session_id]
    
    async def _check_capacity(self, session_id: str) -> None:
        """Check session capacity and evict if needed."""
        if len(self._sessions[session_id]) > self._max_entries_per_session:
            # Evict least important, least recently accessed
            memories = list(self._sessions[session_id].values())
            memories.sort(
                key=lambda m: (m.metadata.importance, m.metadata.accessed_at)
            )
            
            # Remove bottom 10%
            to_remove = int(self._max_entries_per_session * 0.1)
            for memory in memories[:to_remove]:
                del self._sessions[session_id][memory.memory_id]
                self._active_context[session_id].discard(memory.memory_id)
                self._stats["evictions"] += 1
    
    async def _cleanup_loop(self) -> None:
        """Background task to clean up expired sessions."""
        while True:
            try:
                await asyncio.sleep(300)  # Every 5 minutes
                await self._cleanup_expired_sessions()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Cleanup error: {e}")
    
    async def _cleanup_expired_sessions(self) -> None:
        """Remove expired sessions."""
        now = datetime.utcnow()
        expired = []
        
        async with self._lock:
            for session_id, metadata in self._session_metadata.items():
                last_activity = metadata.get("last_activity", now)
                age = now - last_activity
                
                if age > self._session_ttl:
                    expired.append(session_id)
        
        for session_id in expired:
            await self.clear_session(session_id, consolidate_first=True)
        
        if expired:
            self._logger.info(f"Cleaned up {len(expired)} expired sessions")
    
    async def _consolidation_loop(self) -> None:
        """Background task for automatic consolidation."""
        while True:
            try:
                await asyncio.sleep(600)  # Every 10 minutes
                await self._auto_consolidate_sessions()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Consolidation error: {e}")
    
    async def _auto_consolidate_sessions(self) -> None:
        """Auto-consolidate eligible memories."""
        session_ids = list(self._sessions.keys())
        
        for session_id in session_ids:
            try:
                await self.consolidate_session(session_id, force=False)
            except Exception as e:
                self._logger.error(f"Failed to consolidate session {session_id}: {e}")

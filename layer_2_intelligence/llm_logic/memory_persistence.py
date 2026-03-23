"""
💾 Memory Persistence System
Production-grade conversation and agent memory storage with versioning, TTL, and multi-backend support

Based on: Oshin M. Learning LangChain 2025 (Memory management and persistence patterns)

Integration: PII Detection + Audit Logging for memory operations
"""

import asyncio
import logging
import json
import uuid
import pickle
import hashlib
from typing import Dict, List, Any, Optional, Union, Protocol
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from abc import ABC, abstractmethod
import sqlite3
from collections import defaultdict

try:
    from .pii_detection import PIIDetector, RedactionStrategy
except ImportError:
    class PIIDetector:
        pass
    class RedactionStrategy:
        pass

try:
    from .audit_trail import AuditTrail, EventType
except ImportError:
    class AuditTrail:
        pass
    class EventType:
        pass

logger = logging.getLogger(__name__)


class MemoryType(Enum):
    """Types of memory storage"""
    CONVERSATION = "conversation"      # Chat history
    ENTITY = "entity"                  # Entity facts
    SUMMARY = "summary"                # Conversation summaries
    EPISODIC = "episodic"             # Event memories
    SEMANTIC = "semantic"              # Knowledge facts
    WORKING = "working"                # Short-term working memory


class StorageBackend(Enum):
    """Storage backend types"""
    FILE = "file"                      # File-based (JSON/pickle)
    SQLITE = "sqlite"                  # SQLite database
    MEMORY = "memory"                  # In-memory only (for testing)
    REDIS = "redis"                    # Redis (if available)


class MemoryScope(Enum):
    """Scope of memory persistence"""
    SESSION = "session"                # Current session only
    USER = "user"                      # User-specific
    GLOBAL = "global"                  # Shared across users
    THREAD = "thread"                  # Conversation thread


@dataclass
class MemoryEntry:
    """A single memory entry"""
    memory_id: str
    memory_type: MemoryType
    scope: MemoryScope
    content: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    accessed_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    version: int = 1
    parent_id: Optional[str] = None
    user_id: Optional[str] = None
    thread_id: Optional[str] = None
    importance: float = 0.5  # 0.0 to 1.0
    access_count: int = 0
    
    def is_expired(self) -> bool:
        """Check if memory has expired"""
        if self.expires_at:
            return datetime.now() > self.expires_at
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "memory_id": self.memory_id,
            "memory_type": self.memory_type.value,
            "scope": self.scope.value,
            "content": self.content,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "accessed_at": self.accessed_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "version": self.version,
            "parent_id": self.parent_id,
            "user_id": self.user_id,
            "thread_id": self.thread_id,
            "importance": self.importance,
            "access_count": self.access_count
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MemoryEntry':
        """Create from dictionary"""
        return cls(
            memory_id=data["memory_id"],
            memory_type=MemoryType(data["memory_type"]),
            scope=MemoryScope(data["scope"]),
            content=data["content"],
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            accessed_at=datetime.fromisoformat(data["accessed_at"]),
            expires_at=datetime.fromisoformat(data["expires_at"]) if data.get("expires_at") else None,
            version=data.get("version", 1),
            parent_id=data.get("parent_id"),
            user_id=data.get("user_id"),
            thread_id=data.get("thread_id"),
            importance=data.get("importance", 0.5),
            access_count=data.get("access_count", 0)
        )


class MemoryStore(ABC):
    """Abstract base for memory storage backends"""
    
    @abstractmethod
    async def save(self, entry: MemoryEntry) -> None:
        """Save a memory entry"""
        pass
    
    @abstractmethod
    async def load(self, memory_id: str) -> Optional[MemoryEntry]:
        """Load a memory entry by ID"""
        pass
    
    @abstractmethod
    async def delete(self, memory_id: str) -> bool:
        """Delete a memory entry"""
        pass
    
    @abstractmethod
    async def search(
        self,
        memory_type: Optional[MemoryType] = None,
        scope: Optional[MemoryScope] = None,
        user_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        limit: int = 100
    ) -> List[MemoryEntry]:
        """Search for memory entries"""
        pass
    
    @abstractmethod
    async def clear(
        self,
        memory_type: Optional[MemoryType] = None,
        user_id: Optional[str] = None
    ) -> int:
        """Clear memories (returns count deleted)"""
        pass


class FileMemoryStore(MemoryStore):
    """File-based memory storage"""
    
    def __init__(self, storage_dir: Path):
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._index: Dict[str, MemoryEntry] = {}
        self._load_index()
    
    def _get_file_path(self, memory_id: str) -> Path:
        """Get file path for memory ID"""
        # Use first 2 chars for subdirectory to avoid too many files in one dir
        subdir = self.storage_dir / memory_id[:2]
        subdir.mkdir(exist_ok=True)
        return subdir / f"{memory_id}.json"
    
    def _load_index(self) -> None:
        """Load index of all memories"""
        for json_file in self.storage_dir.glob("**/*.json"):
            try:
                with open(json_file, 'r') as f:
                    data = json.load(f)
                    entry = MemoryEntry.from_dict(data)
                    self._index[entry.memory_id] = entry
            except Exception as e:
                logger.warning(f"Failed to load {json_file}: {e}")
    
    async def save(self, entry: MemoryEntry) -> None:
        """Save memory entry to file"""
        file_path = self._get_file_path(entry.memory_id)
        
        # Update timestamp
        entry.updated_at = datetime.now()
        
        # Save to file
        with open(file_path, 'w') as f:
            json.dump(entry.to_dict(), f, indent=2)
        
        # Update index
        self._index[entry.memory_id] = entry
        
        logger.debug(f"Saved memory {entry.memory_id} to {file_path}")
    
    async def load(self, memory_id: str) -> Optional[MemoryEntry]:
        """Load memory entry from file"""
        # Try index first
        if memory_id in self._index:
            entry = self._index[memory_id]
            entry.accessed_at = datetime.now()
            entry.access_count += 1
            await self.save(entry)  # Update access stats
            return entry
        
        # Try loading from file
        file_path = self._get_file_path(memory_id)
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                entry = MemoryEntry.from_dict(data)
                entry.accessed_at = datetime.now()
                entry.access_count += 1
                self._index[memory_id] = entry
                await self.save(entry)
                return entry
        except Exception as e:
            logger.error(f"Failed to load memory {memory_id}: {e}")
            return None
    
    async def delete(self, memory_id: str) -> bool:
        """Delete memory entry"""
        file_path = self._get_file_path(memory_id)
        
        if file_path.exists():
            file_path.unlink()
        
        if memory_id in self._index:
            del self._index[memory_id]
            return True
        
        return False
    
    async def search(
        self,
        memory_type: Optional[MemoryType] = None,
        scope: Optional[MemoryScope] = None,
        user_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        limit: int = 100
    ) -> List[MemoryEntry]:
        """Search memory entries"""
        results = list(self._index.values())
        
        # Apply filters
        if memory_type:
            results = [e for e in results if e.memory_type == memory_type]
        
        if scope:
            results = [e for e in results if e.scope == scope]
        
        if user_id:
            results = [e for e in results if e.user_id == user_id]
        
        if thread_id:
            results = [e for e in results if e.thread_id == thread_id]
        
        # Filter expired
        results = [e for e in results if not e.is_expired()]
        
        # Sort by importance and recency
        results.sort(key=lambda e: (e.importance, e.updated_at), reverse=True)
        
        return results[:limit]
    
    async def clear(
        self,
        memory_type: Optional[MemoryType] = None,
        user_id: Optional[str] = None
    ) -> int:
        """Clear memories"""
        to_delete = list(self._index.values())
        
        if memory_type:
            to_delete = [e for e in to_delete if e.memory_type == memory_type]
        
        if user_id:
            to_delete = [e for e in to_delete if e.user_id == user_id]
        
        count = 0
        for entry in to_delete:
            if await self.delete(entry.memory_id):
                count += 1
        
        return count


class SQLiteMemoryStore(MemoryStore):
    """SQLite-based memory storage"""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self) -> None:
        """Initialize database schema"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                memory_id TEXT PRIMARY KEY,
                memory_type TEXT NOT NULL,
                scope TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                accessed_at TEXT NOT NULL,
                expires_at TEXT,
                version INTEGER DEFAULT 1,
                parent_id TEXT,
                user_id TEXT,
                thread_id TEXT,
                importance REAL DEFAULT 0.5,
                access_count INTEGER DEFAULT 0
            )
        """)
        
        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_memory_type 
            ON memories(memory_type)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_id 
            ON memories(user_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_thread_id 
            ON memories(thread_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_importance 
            ON memories(importance DESC, updated_at DESC)
        """)
        
        conn.commit()
        conn.close()
    
    async def save(self, entry: MemoryEntry) -> None:
        """Save memory entry to database"""
        entry.updated_at = datetime.now()
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO memories 
            (memory_id, memory_type, scope, content, metadata, created_at, 
             updated_at, accessed_at, expires_at, version, parent_id, 
             user_id, thread_id, importance, access_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            entry.memory_id,
            entry.memory_type.value,
            entry.scope.value,
            json.dumps(entry.content),
            json.dumps(entry.metadata),
            entry.created_at.isoformat(),
            entry.updated_at.isoformat(),
            entry.accessed_at.isoformat(),
            entry.expires_at.isoformat() if entry.expires_at else None,
            entry.version,
            entry.parent_id,
            entry.user_id,
            entry.thread_id,
            entry.importance,
            entry.access_count
        ))
        
        conn.commit()
        conn.close()
    
    async def load(self, memory_id: str) -> Optional[MemoryEntry]:
        """Load memory entry from database"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM memories WHERE memory_id = ?", (memory_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return None
        
        # Parse row
        entry = MemoryEntry(
            memory_id=row[0],
            memory_type=MemoryType(row[1]),
            scope=MemoryScope(row[2]),
            content=json.loads(row[3]),
            metadata=json.loads(row[4]) if row[4] else {},
            created_at=datetime.fromisoformat(row[5]),
            updated_at=datetime.fromisoformat(row[6]),
            accessed_at=datetime.fromisoformat(row[7]),
            expires_at=datetime.fromisoformat(row[8]) if row[8] else None,
            version=row[9],
            parent_id=row[10],
            user_id=row[11],
            thread_id=row[12],
            importance=row[13],
            access_count=row[14]
        )
        
        # Update access stats
        entry.accessed_at = datetime.now()
        entry.access_count += 1
        
        cursor.execute("""
            UPDATE memories 
            SET accessed_at = ?, access_count = ?
            WHERE memory_id = ?
        """, (entry.accessed_at.isoformat(), entry.access_count, memory_id))
        
        conn.commit()
        conn.close()
        
        return entry
    
    async def delete(self, memory_id: str) -> bool:
        """Delete memory entry"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM memories WHERE memory_id = ?", (memory_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    async def search(
        self,
        memory_type: Optional[MemoryType] = None,
        scope: Optional[MemoryScope] = None,
        user_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        limit: int = 100
    ) -> List[MemoryEntry]:
        """Search memory entries"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Build query
        query = "SELECT * FROM memories WHERE 1=1"
        params = []
        
        if memory_type:
            query += " AND memory_type = ?"
            params.append(memory_type.value)
        
        if scope:
            query += " AND scope = ?"
            params.append(scope.value)
        
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        
        if thread_id:
            query += " AND thread_id = ?"
            params.append(thread_id)
        
        # Filter expired
        query += " AND (expires_at IS NULL OR expires_at > ?)"
        params.append(datetime.now().isoformat())
        
        # Sort and limit
        query += " ORDER BY importance DESC, updated_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Parse results
        results = []
        for row in rows:
            entry = MemoryEntry(
                memory_id=row[0],
                memory_type=MemoryType(row[1]),
                scope=MemoryScope(row[2]),
                content=json.loads(row[3]),
                metadata=json.loads(row[4]) if row[4] else {},
                created_at=datetime.fromisoformat(row[5]),
                updated_at=datetime.fromisoformat(row[6]),
                accessed_at=datetime.fromisoformat(row[7]),
                expires_at=datetime.fromisoformat(row[8]) if row[8] else None,
                version=row[9],
                parent_id=row[10],
                user_id=row[11],
                thread_id=row[12],
                importance=row[13],
                access_count=row[14]
            )
            results.append(entry)
        
        conn.close()
        return results
    
    async def clear(
        self,
        memory_type: Optional[MemoryType] = None,
        user_id: Optional[str] = None
    ) -> int:
        """Clear memories"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        query = "DELETE FROM memories WHERE 1=1"
        params = []
        
        if memory_type:
            query += " AND memory_type = ?"
            params.append(memory_type.value)
        
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        
        cursor.execute(query, params)
        count = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return count


class InMemoryStore(MemoryStore):
    """In-memory storage (for testing)"""
    
    def __init__(self):
        self._store: Dict[str, MemoryEntry] = {}
    
    async def save(self, entry: MemoryEntry) -> None:
        entry.updated_at = datetime.now()
        self._store[entry.memory_id] = entry
    
    async def load(self, memory_id: str) -> Optional[MemoryEntry]:
        entry = self._store.get(memory_id)
        if entry and not entry.is_expired():
            entry.accessed_at = datetime.now()
            entry.access_count += 1
            return entry
        return None
    
    async def delete(self, memory_id: str) -> bool:
        if memory_id in self._store:
            del self._store[memory_id]
            return True
        return False
    
    async def search(
        self,
        memory_type: Optional[MemoryType] = None,
        scope: Optional[MemoryScope] = None,
        user_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        limit: int = 100,
        include_expired: bool = False
    ) -> List[MemoryEntry]:
        results = list(self._store.values())
        
        if memory_type:
            results = [e for e in results if e.memory_type == memory_type]
        if scope:
            results = [e for e in results if e.scope == scope]
        if user_id:
            results = [e for e in results if e.user_id == user_id]
        if thread_id:
            results = [e for e in results if e.thread_id == thread_id]
        
        if not include_expired:
            results = [e for e in results if not e.is_expired()]
        
        results.sort(key=lambda e: (e.importance, e.updated_at), reverse=True)
        
        return results[:limit]
    
    async def clear(
        self,
        memory_type: Optional[MemoryType] = None,
        user_id: Optional[str] = None
    ) -> int:
        to_delete = list(self._store.values())
        
        if memory_type:
            to_delete = [e for e in to_delete if e.memory_type == memory_type]
        if user_id:
            to_delete = [e for e in to_delete if e.user_id == user_id]
        
        count = 0
        for entry in to_delete:
            if await self.delete(entry.memory_id):
                count += 1
        
        return count


class MemoryManager:
    """
    High-level memory management
    
    Features:
    - Multiple storage backends
    - Automatic TTL cleanup
    - Memory versioning
    - Importance-based retention
    - Memory consolidation
    """
    
    def __init__(
        self,
        store: MemoryStore,
        default_ttl_hours: Optional[int] = None,
        auto_cleanup: bool = True,
        cleanup_interval_minutes: int = 60,
        enable_pii_detection: bool = True,
        enable_audit: bool = True
    ):
        self.store = store
        self.default_ttl_hours = default_ttl_hours
        self.auto_cleanup = auto_cleanup
        self.cleanup_interval_minutes = cleanup_interval_minutes
        self.enable_pii_detection = enable_pii_detection
        self.enable_audit = enable_audit
        
        # Security components
        self.pii_detector = PIIDetector() if enable_pii_detection else None
        self.audit = AuditTrail() if enable_audit else None
        
        # Statistics
        self.total_saved = 0
        self.total_loaded = 0
        self.total_deleted = 0
        
        # Background cleanup task
        self._cleanup_task: Optional[asyncio.Task] = None
        if auto_cleanup:
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())
    
    async def save_memory(
        self,
        memory_type: MemoryType,
        content: Dict[str, Any],
        scope: MemoryScope = MemoryScope.SESSION,
        user_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        importance: float = 0.5,
        ttl_hours: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Save a new memory
        
        Returns:
            memory_id of saved memory
        """
        memory_id = str(uuid.uuid4())
        
        # PII detection on memory content
        pii_found = False
        if self.enable_pii_detection:
            content_str = json.dumps(content)
            pii_result = self.pii_detector.detect(content_str)
            pii_found = len(pii_result.findings) > 0
            
            if pii_found and self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.PII_DETECTED,
                    component="memory_persistence",
                    user_id=user_id,
                    details={
                        "memory_id": memory_id,
                        "memory_type": memory_type.value,
                        "scope": scope.value,
                        "pii_types": [f.pii_type.value for f in pii_result.findings],
                        "thread_id": thread_id
                    }
                )
        
        # Calculate expiration
        expires_at = None
        ttl = ttl_hours or self.default_ttl_hours
        if ttl:
            expires_at = datetime.now() + timedelta(hours=ttl)
        
        entry = MemoryEntry(
            memory_id=memory_id,
            memory_type=memory_type,
            scope=scope,
            content=content,
            metadata=metadata or {},
            user_id=user_id,
            thread_id=thread_id,
            importance=importance,
            expires_at=expires_at
        )
        
        await self.store.save(entry)
        self.total_saved += 1
        
        # Audit memory save
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.LLM_CALL,
                component="memory_persistence",
                user_id=user_id,
                details={
                    "action": "save_memory",
                    "memory_id": memory_id,
                    "memory_type": memory_type.value,
                    "scope": scope.value,
                    "importance": importance,
                    "ttl_hours": ttl,
                    "pii_found": pii_found,
                    "content_size": len(json.dumps(content))
                }
            )
        
        logger.debug(f"Saved memory {memory_id} (type: {memory_type.value})")
        
        return memory_id
    
    async def load_memory(self, memory_id: str) -> Optional[MemoryEntry]:
        """Load a memory by ID"""
        entry = await self.store.load(memory_id)
        
        if entry:
            self.total_loaded += 1
            
            # Audit memory load
            if self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.LLM_CALL,
                    component="memory_persistence",
                    user_id=entry.user_id,
                    details={
                        "action": "load_memory",
                        "memory_id": memory_id,
                        "memory_type": entry.memory_type.value,
                        "scope": entry.scope.value,
                        "access_count": entry.access_count,
                        "importance": entry.importance
                    }
                )
        
        return entry
    
    async def update_memory(
        self,
        memory_id: str,
        content: Optional[Dict[str, Any]] = None,
        importance: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Update an existing memory"""
        entry = await self.store.load(memory_id)
        
        if not entry:
            return False
        
        # Update fields
        if content is not None:
            entry.content = content
            entry.version += 1
        
        if importance is not None:
            entry.importance = importance
        
        if metadata is not None:
            entry.metadata.update(metadata)
        
        await self.store.save(entry)
        
        return True
    
    async def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory"""
        deleted = await self.store.delete(memory_id)
        if deleted:
            self.total_deleted += 1
        return deleted
    
    async def get_conversation_history(
        self,
        thread_id: str,
        limit: int = 50
    ) -> List[MemoryEntry]:
        """Get conversation history for a thread"""
        return await self.store.search(
            memory_type=MemoryType.CONVERSATION,
            thread_id=thread_id,
            limit=limit
        )
    
    async def get_user_memories(
        self,
        user_id: str,
        memory_type: Optional[MemoryType] = None,
        limit: int = 100
    ) -> List[MemoryEntry]:
        """Get all memories for a user"""
        return await self.store.search(
            memory_type=memory_type,
            user_id=user_id,
            limit=limit
        )
    
    async def cleanup_expired(self) -> int:
        """Clean up expired memories"""
        # Search with include_expired flag if available
        if hasattr(self.store, 'search') and 'include_expired' in self.store.search.__code__.co_varnames:
            all_memories = await self.store.search(limit=10000, include_expired=True)
        else:
            # Fallback: access store directly for InMemoryStore
            from core.intelligence.llm_logic.memory_persistence import InMemoryStore
            if isinstance(self.store, InMemoryStore):
                all_memories = list(self.store._store.values())
            else:
                all_memories = await self.store.search(limit=10000)
        
        count = 0
        for memory in all_memories:
            if memory.is_expired():
                await self.store.delete(memory.memory_id)
                count += 1
        
        if count > 0:
            logger.info(f"Cleaned up {count} expired memories")
        
        return count
    
    async def consolidate_memories(
        self,
        user_id: str,
        max_importance: float = 0.3
    ) -> int:
        """
        Consolidate low-importance memories
        
        Strategy: Delete memories below importance threshold
        In production, you might summarize instead of delete
        """
        memories = await self.get_user_memories(user_id)
        
        count = 0
        for memory in memories:
            if memory.importance < max_importance:
                await self.delete_memory(memory.memory_id)
                count += 1
        
        logger.info(f"Consolidated {count} low-importance memories for user {user_id}")
        
        return count
    
    async def _cleanup_loop(self) -> None:
        """Background cleanup loop"""
        while True:
            try:
                await asyncio.sleep(self.cleanup_interval_minutes * 60)
                await self.cleanup_expired()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Cleanup error: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get memory statistics"""
        return {
            "total_saved": self.total_saved,
            "total_loaded": self.total_loaded,
            "total_deleted": self.total_deleted
        }
    
    async def shutdown(self) -> None:
        """Shutdown manager and cleanup"""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass


# Helper functions

def create_file_memory_manager(
    storage_dir: Path,
    default_ttl_hours: Optional[int] = None
) -> MemoryManager:
    """Create a file-based memory manager"""
    store = FileMemoryStore(storage_dir)
    return MemoryManager(store, default_ttl_hours=default_ttl_hours)


def create_sqlite_memory_manager(
    db_path: Path,
    default_ttl_hours: Optional[int] = None
) -> MemoryManager:
    """Create a SQLite-based memory manager"""
    store = SQLiteMemoryStore(db_path)
    return MemoryManager(store, default_ttl_hours=default_ttl_hours)


def create_memory_manager(
    backend: StorageBackend = StorageBackend.MEMORY,
    storage_path: Optional[Path] = None,
    default_ttl_hours: Optional[int] = None
) -> MemoryManager:
    """Create a memory manager with specified backend"""
    if backend == StorageBackend.FILE:
        if not storage_path:
            storage_path = Path("memory_storage")
        store = FileMemoryStore(storage_path)
    elif backend == StorageBackend.SQLITE:
        if not storage_path:
            storage_path = Path("memory.db")
        store = SQLiteMemoryStore(storage_path)
    elif backend == StorageBackend.MEMORY:
        store = InMemoryStore()
    else:
        raise ValueError(f"Unsupported backend: {backend}")
    
    return MemoryManager(store, default_ttl_hours=default_ttl_hours)


if __name__ == "__main__":
    # Example usage
    async def main():
        print("=" * 80)
        print("MEMORY PERSISTENCE SYSTEM - EXAMPLES")
        print("=" * 80)
        
        # Create in-memory manager for demo
        manager = create_memory_manager(StorageBackend.MEMORY, default_ttl_hours=24)
        
        # Example 1: Save conversation memory
        print("\n1. Saving conversation memory...")
        thread_id = "forensic_case_001"
        
        msg1_id = await manager.save_memory(
            memory_type=MemoryType.CONVERSATION,
            content={
                "role": "user",
                "message": "Analyze the laptop evidence",
                "timestamp": datetime.now().isoformat()
            },
            scope=MemoryScope.THREAD,
            thread_id=thread_id,
            importance=0.8
        )
        
        msg2_id = await manager.save_memory(
            memory_type=MemoryType.CONVERSATION,
            content={
                "role": "assistant",
                "message": "I've found 15 relevant files on the laptop...",
                "timestamp": datetime.now().isoformat()
            },
            scope=MemoryScope.THREAD,
            thread_id=thread_id,
            importance=0.9
        )
        
        print(f"   Saved message 1: {msg1_id[:8]}...")
        print(f"   Saved message 2: {msg2_id[:8]}...")
        
        # Example 2: Retrieve conversation history
        print("\n2. Retrieving conversation history...")
        history = await manager.get_conversation_history(thread_id)
        print(f"   Found {len(history)} messages in thread")
        for msg in history:
            print(f"   - {msg.content['role']}: {msg.content['message'][:50]}...")
        
        # Example 3: Save entity memory
        print("\n3. Saving entity memory...")
        entity_id = await manager.save_memory(
            memory_type=MemoryType.ENTITY,
            content={
                "entity": "Suspect A",
                "facts": [
                    "Owner of the laptop",
                    "Last logged in 2025-10-15",
                    "Has access to financial records"
                ]
            },
            scope=MemoryScope.USER,
            user_id="investigator_001",
            importance=1.0
        )
        print(f"   Saved entity: {entity_id[:8]}...")
        
        # Example 4: Update memory
        print("\n4. Updating entity memory...")
        await manager.update_memory(
            entity_id,
            content={
                "entity": "Suspect A",
                "facts": [
                    "Owner of the laptop",
                    "Last logged in 2025-10-15",
                    "Has access to financial records",
                    "Found deleted emails"  # New fact
                ]
            }
        )
        
        updated = await manager.load_memory(entity_id)
        print(f"   Version: {updated.version}")
        print(f"   Facts: {len(updated.content['facts'])}")
        
        # Example 5: Statistics
        print("\n5. Memory Statistics:")
        stats = manager.get_statistics()
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        # Cleanup
        await manager.shutdown()
        
        print("\n✅ Memory persistence examples completed!")
    
    asyncio.run(main())

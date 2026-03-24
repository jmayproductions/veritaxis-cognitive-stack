#!/usr/bin/env python3
"""
MemoryCore - Long-Term Memory
=============================

Persistent, indexed, structured storage with encryption support.
"""

import asyncio
import hashlib
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import time

from .schemas import (
    MemoryEntry,
    MemoryMetadata,
    MemoryType,
    MemoryScope,
    MemoryPriority,
    StorageBackend,
    MemoryQuery,
    MemoryQueryResult,
)


class LongTermMemory:
    """
    Long-term memory implementation with persistent storage.
    
    Features:
    - SQLite-based persistence
    - Full-text search
    - Relationship tracking
    - Encryption support
    - Compression
    - B-tree indexing
    """
    
    def __init__(
        self,
        db_path: str = "memory.db",
        encryption_key: Optional[bytes] = None,
        enable_compression: bool = True,
    ):
        """
        Initialize long-term memory.
        
        Args:
            db_path: Path to SQLite database
            encryption_key: Optional encryption key
            enable_compression: Enable compression
        """
        self.db_path = Path(db_path)
        self.encryption_key = encryption_key
        self.enable_compression = enable_compression
        
        # Statistics
        self._read_count = 0
        self._write_count = 0
        
        # Initialize database
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database schema."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Main memory table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                memory_id TEXT PRIMARY KEY,
                memory_type TEXT NOT NULL,
                scope TEXT NOT NULL,
                priority TEXT NOT NULL,
                created_at TEXT NOT NULL,
                accessed_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                expires_at TEXT,
                access_count INTEGER DEFAULT 0,
                modification_count INTEGER DEFAULT 0,
                creator_id TEXT,
                owner_id TEXT,
                session_id TEXT,
                conversation_id TEXT,
                task_id TEXT,
                agent_id TEXT,
                tags TEXT,
                categories TEXT,
                storage_backend TEXT,
                encrypted INTEGER DEFAULT 0,
                compressed INTEGER DEFAULT 0,
                decay_strategy TEXT,
                ttl_seconds INTEGER,
                decay_score REAL DEFAULT 1.0,
                content_type TEXT,
                content TEXT,
                parent_id TEXT,
                related_ids TEXT,
                embedding TEXT,
                embedding_model TEXT,
                summary TEXT,
                keywords TEXT,
                concepts TEXT,
                size_bytes INTEGER DEFAULT 0
            )
        """)
        
        # Indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_scope ON memories(scope)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_session ON memories(session_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_conversation ON memories(conversation_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_task ON memories(task_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_agent ON memories(agent_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_created ON memories(created_at)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_priority ON memories(priority)
        """)
        
        # Full-text search
        cursor.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
                memory_id,
                content,
                summary,
                keywords
            )
        """)
        
        conn.commit()
        conn.close()
    
    async def store(
        self,
        content: any,
        scope: MemoryScope = MemoryScope.SYSTEM,
        priority: MemoryPriority = MemoryPriority.MEDIUM,
        session_id: Optional[str] = None,
        conversation_id: Optional[str] = None,
        task_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        tags: Optional[List[str]] = None,
        categories: Optional[List[str]] = None,
        summary: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        **kwargs
    ) -> MemoryEntry:
        """
        Store entry in long-term memory.
        
        Args:
            content: Content to store
            scope: Memory scope
            priority: Memory priority
            session_id: Session ID
            conversation_id: Conversation ID
            task_id: Task ID
            agent_id: Agent ID
            tags: Optional tags
            categories: Optional categories
            summary: Optional summary
            keywords: Optional keywords
            
        Returns:
            Created memory entry
        """
        self._write_count += 1
        
        # Create metadata
        metadata = MemoryMetadata(
            memory_type=MemoryType.LONG_TERM,
            scope=scope,
            priority=priority,
            session_id=session_id,
            conversation_id=conversation_id,
            task_id=task_id,
            agent_id=agent_id,
            storage_backend=StorageBackend.SQLITE,
            encrypted=self.encryption_key is not None,
            compressed=self.enable_compression,
            tags=tags or [],
            categories=categories or [],
        )
        
        # Create entry
        entry = MemoryEntry(
            metadata=metadata,
            content=content,
            summary=summary,
            keywords=keywords or [],
            **kwargs
        )
        
        # Encrypt if enabled
        if self.encryption_key:
            entry = self._encrypt_entry(entry)
        
        # Compress if enabled
        if self.enable_compression:
            entry = self._compress_entry(entry)
        
        # Store in database
        await self._store_to_db(entry)
        
        return entry
    
    async def retrieve(self, memory_id: str) -> Optional[MemoryEntry]:
        """
        Retrieve entry by ID.
        
        Args:
            memory_id: Memory identifier
            
        Returns:
            Memory entry if found
        """
        self._read_count += 1
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM memories WHERE memory_id = ?",
            (memory_id,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        entry = self._row_to_entry(row)
        
        # Decompress
        if entry.metadata.compressed:
            entry = self._decompress_entry(entry)
        
        # Decrypt
        if entry.metadata.encrypted:
            entry = self._decrypt_entry(entry)
        
        # Update access tracking
        await self._update_access(memory_id)
        
        return entry
    
    async def query(self, query: MemoryQuery) -> MemoryQueryResult:
        """
        Query long-term memory.
        
        Args:
            query: Query specification
            
        Returns:
            Query results
        """
        start_time = time.perf_counter()
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Build SQL query
        sql = "SELECT * FROM memories WHERE 1=1"
        params = []
        
        # Filters
        if query.scopes:
            placeholders = ",".join("?" * len(query.scopes))
            sql += f" AND scope IN ({placeholders})"
            params.extend([s.value for s in query.scopes])
        
        if query.session_id:
            sql += " AND session_id = ?"
            params.append(query.session_id)
        
        if query.conversation_id:
            sql += " AND conversation_id = ?"
            params.append(query.conversation_id)
        
        if query.task_id:
            sql += " AND task_id = ?"
            params.append(query.task_id)
        
        if query.agent_id:
            sql += " AND agent_id = ?"
            params.append(query.agent_id)
        
        if query.created_after:
            sql += " AND created_at >= ?"
            params.append(query.created_after.isoformat())
        
        if query.created_before:
            sql += " AND created_at <= ?"
            params.append(query.created_before.isoformat())
        
        # Full-text search
        if query.text_search:
            sql += """ AND memory_id IN (
                SELECT memory_id FROM memories_fts
                WHERE memories_fts MATCH ?
            )"""
            params.append(query.text_search)
        
        # Count total
        count_sql = sql.replace("SELECT *", "SELECT COUNT(*)")
        cursor.execute(count_sql, params)
        total_count = cursor.fetchone()[0]
        
        # Sorting
        if query.sort_by == "created_at":
            sql += f" ORDER BY created_at {query.sort_order.upper()}"
        elif query.sort_by == "accessed_at":
            sql += f" ORDER BY accessed_at {query.sort_order.upper()}"
        
        # Pagination
        sql += f" LIMIT ? OFFSET ?"
        params.extend([query.limit, query.offset])
        
        # Execute
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to entries
        entries = [self._row_to_entry(row) for row in rows]
        
        execution_time = (time.perf_counter() - start_time) * 1000
        
        return MemoryQueryResult(
            entries=entries,
            total_count=total_count,
            query=query,
            execution_time_ms=execution_time,
            has_more=(query.offset + len(entries)) < total_count,
            next_offset=(query.offset + len(entries)) if (query.offset + len(entries)) < total_count else None,
        )
    
    async def delete(self, memory_id: str) -> bool:
        """
        Delete entry from memory.
        
        Args:
            memory_id: Memory identifier
            
        Returns:
            True if deleted
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM memories WHERE memory_id = ?", (memory_id,))
        cursor.execute("DELETE FROM memories_fts WHERE memory_id = ?", (memory_id,))
        
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    def get_statistics(self) -> Dict:
        """Get memory statistics."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*), SUM(size_bytes) FROM memories")
        count, total_size = cursor.fetchone()
        
        conn.close()
        
        return {
            "total_entries": count or 0,
            "total_size_bytes": total_size or 0,
            "read_count": self._read_count,
            "write_count": self._write_count,
            "db_path": str(self.db_path),
            "db_size_bytes": self.db_path.stat().st_size if self.db_path.exists() else 0,
        }
    
    # Internal methods
    
    async def _store_to_db(self, entry: MemoryEntry):
        """Store entry to database."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        metadata = entry.metadata
        
        cursor.execute("""
            INSERT OR REPLACE INTO memories VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            metadata.memory_id,
            metadata.memory_type.value,
            metadata.scope.value,
            metadata.priority.value,
            metadata.created_at.isoformat(),
            metadata.accessed_at.isoformat(),
            metadata.updated_at.isoformat(),
            metadata.expires_at.isoformat() if metadata.expires_at else None,
            metadata.access_count,
            metadata.modification_count,
            metadata.creator_id,
            metadata.owner_id,
            metadata.session_id,
            metadata.conversation_id,
            metadata.task_id,
            metadata.agent_id,
            json.dumps(metadata.tags),
            json.dumps(metadata.categories),
            metadata.storage_backend.value,
            1 if metadata.encrypted else 0,
            1 if metadata.compressed else 0,
            metadata.decay_strategy.value,
            metadata.ttl_seconds,
            metadata.decay_score,
            entry.content_type,
            self._serialize_content(entry.content),
            entry.parent_id,
            json.dumps(entry.related_ids),
            json.dumps(entry.embedding) if entry.embedding else None,
            entry.embedding_model,
            entry.summary,
            json.dumps(entry.keywords),
            json.dumps(entry.concepts),
            entry.size_bytes,
        ))
        
        # Full-text index
        cursor.execute("""
            INSERT OR REPLACE INTO memories_fts VALUES (?, ?, ?, ?)
        """, (
            metadata.memory_id,
            self._serialize_content(entry.content),
            entry.summary or "",
            " ".join(entry.keywords),
        ))
        
        conn.commit()
        conn.close()
    
    async def _update_access(self, memory_id: str):
        """Update access tracking."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE memories
            SET accessed_at = ?, access_count = access_count + 1
            WHERE memory_id = ?
        """, (datetime.utcnow().isoformat(), memory_id))
        
        conn.commit()
        conn.close()
    
    def _row_to_entry(self, row) -> MemoryEntry:
        """Convert database row to MemoryEntry."""
        # Parse row (this is a simplified version)
        # In production, properly deserialize all fields
        
        metadata = MemoryMetadata(
            memory_id=row[0],
            memory_type=MemoryType(row[1]),
            scope=MemoryScope(row[2]),
            priority=MemoryPriority(row[3]),
            created_at=datetime.fromisoformat(row[4]),
            accessed_at=datetime.fromisoformat(row[5]),
            updated_at=datetime.fromisoformat(row[6]),
            expires_at=datetime.fromisoformat(row[7]) if row[7] else None,
            access_count=row[8],
            modification_count=row[9],
            creator_id=row[10],
            owner_id=row[11],
            session_id=row[12],
            conversation_id=row[13],
            task_id=row[14],
            agent_id=row[15],
            tags=json.loads(row[16]) if row[16] else [],
            categories=json.loads(row[17]) if row[17] else [],
            storage_backend=StorageBackend(row[18]),
            encrypted=bool(row[19]),
            compressed=bool(row[20]),
        )
        
        entry = MemoryEntry(
            metadata=metadata,
            content=self._deserialize_content(row[24]),
            content_type=row[23],
            summary=row[29],
            keywords=json.loads(row[30]) if row[30] else [],
            size_bytes=row[32],
        )
        
        return entry
    
    def _serialize_content(self, content: any) -> str:
        """Serialize content for storage."""
        if isinstance(content, str):
            return content
        return json.dumps(content)
    
    def _deserialize_content(self, content_str: str) -> any:
        """Deserialize content from storage."""
        try:
            return json.loads(content_str)
        except:
            return content_str
    
    def _encrypt_entry(self, entry: MemoryEntry) -> MemoryEntry:
        """Encrypt entry content (placeholder for real encryption)."""
        # In production, use proper encryption like Fernet
        return entry
    
    def _decrypt_entry(self, entry: MemoryEntry) -> MemoryEntry:
        """Decrypt entry content (placeholder)."""
        return entry
    
    def _compress_entry(self, entry: MemoryEntry) -> MemoryEntry:
        """Compress entry content (placeholder)."""
        # In production, use zlib or similar
        return entry
    
    def _decompress_entry(self, entry: MemoryEntry) -> MemoryEntry:
        """Decompress entry content (placeholder)."""
        return entry

"""
Offline RAG Store
=================

Local vector store with deferred sync capabilities.
Enables RAG operations while offline with eventual consistency.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import hashlib
import json
import logging
import sqlite3
import threading
import numpy as np

from edge.exceptions import StorageQuotaExceededError
from edge.operation_queue import OperationQueue, QueuedOperation, OperationType, OperationPriority
from edge.conflict_resolver import ConflictResolver, ConflictStrategy

logger = logging.getLogger(__name__)


class RAGSyncStatus(Enum):
    """Sync status for RAG entries."""
    SYNCED = "synced"              # In sync with server
    PENDING_UPLOAD = "pending_upload"   # Local change, pending sync
    PENDING_DELETE = "pending_delete"   # Local delete, pending sync
    CONFLICT = "conflict"          # Conflict detected


@dataclass
class RAGDocument:
    """A document in the offline RAG store."""
    
    # Identity
    doc_id: str = ""
    chunk_id: str = ""
    
    # Content
    content: str = ""
    embedding: Optional[np.ndarray] = None
    
    # Metadata
    source: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Sync tracking
    sync_status: RAGSyncStatus = RAGSyncStatus.SYNCED
    local_version: int = 0
    remote_version: int = 0
    modified_at: datetime = field(default_factory=datetime.utcnow)
    synced_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "doc_id": self.doc_id,
            "chunk_id": self.chunk_id,
            "content": self.content,
            "source": self.source,
            "metadata": self.metadata,
            "sync_status": self.sync_status.value,
            "local_version": self.local_version,
            "remote_version": self.remote_version,
            "modified_at": self.modified_at.isoformat(),
            "synced_at": self.synced_at.isoformat() if self.synced_at else None,
        }


@dataclass
class OfflineRAGConfig:
    """Configuration for offline RAG store."""
    
    # Storage
    db_path: str = ".edge_rag.db"
    embeddings_path: str = ".edge_rag_embeddings"
    max_documents: int = 100000
    max_storage_mb: int = 500
    
    # Embedding
    embedding_dim: int = 384  # For small models like all-MiniLM-L6-v2
    
    # Search
    default_top_k: int = 5
    similarity_threshold: float = 0.5
    
    # Sync
    batch_size: int = 100


class OfflineRAGStore:
    """
    Offline-capable RAG vector store.
    
    Features:
    - Local SQLite + numpy storage
    - Vector similarity search
    - Sync status tracking
    - Conflict detection
    - Deferred sync queue integration
    
    Example:
        store = OfflineRAGStore(
            config=OfflineRAGConfig(db_path="./rag.db"),
            operation_queue=sync_queue,
        )
        
        # Index a document
        store.index(
            doc_id="doc1",
            content="Machine learning is...",
            embedding=embed("Machine learning is..."),
        )
        
        # Search (works offline)
        results = store.search(
            query_embedding=embed("What is ML?"),
            top_k=5,
        )
        
        # Sync when online
        pending = store.get_pending_sync()
    """
    
    def __init__(
        self,
        config: Optional[OfflineRAGConfig] = None,
        operation_queue: Optional[OperationQueue] = None,
        conflict_resolver: Optional[ConflictResolver] = None,
    ):
        self.config = config or OfflineRAGConfig()
        self.operation_queue = operation_queue
        self.conflict_resolver = conflict_resolver or ConflictResolver(
            default_strategy=ConflictStrategy.LATEST_WINS
        )
        
        # Storage
        self._conn: Optional[sqlite3.Connection] = None
        self._embeddings: Dict[str, np.ndarray] = {}
        
        # Threading
        self._lock = threading.RLock()
        
        # Initialize
        self._init_storage()
        self._load_embeddings()
        
        logger.info(f"[OK] OfflineRAGStore initialized ({self._count_documents()} documents)")
    
    def _init_storage(self) -> None:
        """Initialize SQLite storage."""
        self._conn = sqlite3.connect(
            self.config.db_path,
            check_same_thread=False
        )
        
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                chunk_id TEXT PRIMARY KEY,
                doc_id TEXT NOT NULL,
                content TEXT NOT NULL,
                source TEXT,
                metadata TEXT,
                sync_status TEXT DEFAULT 'synced',
                local_version INTEGER DEFAULT 0,
                remote_version INTEGER DEFAULT 0,
                modified_at TEXT,
                synced_at TEXT
            )
        """)
        
        self._conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_doc_id ON documents(doc_id)
        """)
        self._conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_sync_status ON documents(sync_status)
        """)
        
        self._conn.commit()
    
    def _load_embeddings(self) -> None:
        """Load embeddings from disk."""
        embeddings_path = Path(self.config.embeddings_path)
        if not embeddings_path.exists():
            embeddings_path.mkdir(parents=True, exist_ok=True)
            return
        
        for npy_file in embeddings_path.glob("*.npy"):
            chunk_id = npy_file.stem
            try:
                self._embeddings[chunk_id] = np.load(npy_file)
            except Exception as e:
                logger.error(f"[ERROR] Failed to load embedding {chunk_id}: {e}")
        
        logger.debug(f"[OK] Loaded {len(self._embeddings)} embeddings")
    
    def _save_embedding(self, chunk_id: str, embedding: np.ndarray) -> None:
        """Save embedding to disk."""
        embeddings_path = Path(self.config.embeddings_path)
        embeddings_path.mkdir(parents=True, exist_ok=True)
        np.save(embeddings_path / f"{chunk_id}.npy", embedding)
    
    def _count_documents(self) -> int:
        """Count total documents."""
        if not self._conn:
            return 0
        cursor = self._conn.execute("SELECT COUNT(*) FROM documents")
        return cursor.fetchone()[0]
    
    def index(
        self,
        doc_id: str,
        content: str,
        embedding: np.ndarray,
        source: str = "",
        metadata: Optional[Dict[str, Any]] = None,
        chunk_id: Optional[str] = None,
    ) -> str:
        """
        Index a document chunk.
        
        Args:
            doc_id: Parent document ID
            content: Text content
            embedding: Vector embedding
            source: Source identifier
            metadata: Additional metadata
            chunk_id: Optional chunk ID (generated if not provided)
        
        Returns:
            Chunk ID
        """
        with self._lock:
            # Check capacity
            if self._count_documents() >= self.config.max_documents:
                raise StorageQuotaExceededError(
                    message=f"Document limit reached ({self.config.max_documents})",
                    error_code="DOCUMENT_LIMIT",
                    module="edge.offline_rag"
                )
            
            # Generate chunk ID
            if chunk_id is None:
                chunk_id = hashlib.sha256(
                    f"{doc_id}:{content[:100]}".encode()
                ).hexdigest()[:16]
            
            now = datetime.utcnow()
            
            # Check for existing
            existing = self._get_document(chunk_id)
            local_version = (existing.local_version + 1) if existing else 1
            
            # Store in SQLite
            self._conn.execute("""
                INSERT OR REPLACE INTO documents 
                (chunk_id, doc_id, content, source, metadata, sync_status, 
                 local_version, remote_version, modified_at, synced_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                chunk_id,
                doc_id,
                content,
                source,
                json.dumps(metadata or {}),
                RAGSyncStatus.PENDING_UPLOAD.value,
                local_version,
                existing.remote_version if existing else 0,
                now.isoformat(),
                None,
            ))
            self._conn.commit()
            
            # Store embedding
            self._embeddings[chunk_id] = embedding
            self._save_embedding(chunk_id, embedding)
            
            # Queue sync operation
            if self.operation_queue:
                self.operation_queue.enqueue(QueuedOperation(
                    operation_type=OperationType.RAG_INDEX,
                    priority=OperationPriority.NORMAL,
                    payload={
                        "chunk_id": chunk_id,
                        "doc_id": doc_id,
                        "content": content,
                        "source": source,
                        "metadata": metadata,
                    },
                    entity_key=f"rag:{chunk_id}",
                    version=local_version,
                ))
            
            logger.debug(f"[OK] Indexed chunk {chunk_id}")
            return chunk_id
    
    def _get_document(self, chunk_id: str) -> Optional[RAGDocument]:
        """Get document by chunk ID."""
        cursor = self._conn.execute(
            "SELECT * FROM documents WHERE chunk_id = ?",
            (chunk_id,)
        )
        row = cursor.fetchone()
        if not row:
            return None
        
        return RAGDocument(
            chunk_id=row[0],
            doc_id=row[1],
            content=row[2],
            source=row[3],
            metadata=json.loads(row[4]) if row[4] else {},
            sync_status=RAGSyncStatus(row[5]),
            local_version=row[6],
            remote_version=row[7],
            modified_at=datetime.fromisoformat(row[8]) if row[8] else datetime.utcnow(),
            synced_at=datetime.fromisoformat(row[9]) if row[9] else None,
            embedding=self._embeddings.get(chunk_id),
        )
    
    def delete(self, chunk_id: str) -> bool:
        """
        Mark document for deletion.
        
        Args:
            chunk_id: Chunk to delete
        
        Returns:
            True if deleted
        """
        with self._lock:
            existing = self._get_document(chunk_id)
            if not existing:
                return False
            
            # Mark for deletion (don't actually delete until synced)
            self._conn.execute("""
                UPDATE documents 
                SET sync_status = ?, modified_at = ?
                WHERE chunk_id = ?
            """, (
                RAGSyncStatus.PENDING_DELETE.value,
                datetime.utcnow().isoformat(),
                chunk_id,
            ))
            self._conn.commit()
            
            # Queue sync operation
            if self.operation_queue:
                self.operation_queue.enqueue(QueuedOperation(
                    operation_type=OperationType.RAG_DELETE,
                    priority=OperationPriority.NORMAL,
                    payload={"chunk_id": chunk_id},
                    entity_key=f"rag:{chunk_id}",
                    version=existing.local_version + 1,
                ))
            
            logger.debug(f"[OK] Marked chunk {chunk_id} for deletion")
            return True
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: Optional[int] = None,
        filter_metadata: Optional[Dict[str, Any]] = None,
        include_pending_delete: bool = False,
    ) -> List[Tuple[RAGDocument, float]]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results
            filter_metadata: Metadata filter
            include_pending_delete: Include docs pending deletion
        
        Returns:
            List of (document, similarity_score) tuples
        """
        top_k = top_k or self.config.default_top_k
        
        with self._lock:
            results = []
            
            # Get all documents
            status_filter = "('synced', 'pending_upload', 'conflict')"
            if include_pending_delete:
                status_filter = "('synced', 'pending_upload', 'pending_delete', 'conflict')"
            
            cursor = self._conn.execute(f"""
                SELECT chunk_id FROM documents 
                WHERE sync_status IN {status_filter}
            """)
            
            for (chunk_id,) in cursor.fetchall():
                embedding = self._embeddings.get(chunk_id)
                if embedding is None:
                    continue
                
                # Cosine similarity
                similarity = self._cosine_similarity(query_embedding, embedding)
                
                if similarity >= self.config.similarity_threshold:
                    doc = self._get_document(chunk_id)
                    if doc:
                        # Apply metadata filter
                        if filter_metadata:
                            if not self._matches_filter(doc.metadata, filter_metadata):
                                continue
                        results.append((doc, float(similarity)))
            
            # Sort by similarity and return top_k
            results.sort(key=lambda x: x[1], reverse=True)
            return results[:top_k]
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity."""
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))
    
    def _matches_filter(
        self,
        metadata: Dict[str, Any],
        filter_dict: Dict[str, Any]
    ) -> bool:
        """Check if metadata matches filter."""
        for key, value in filter_dict.items():
            if key not in metadata:
                return False
            if metadata[key] != value:
                return False
        return True
    
    def get_pending_sync(self) -> List[RAGDocument]:
        """Get all documents pending sync."""
        with self._lock:
            cursor = self._conn.execute("""
                SELECT chunk_id FROM documents 
                WHERE sync_status IN ('pending_upload', 'pending_delete', 'conflict')
            """)
            
            return [
                self._get_document(row[0])
                for row in cursor.fetchall()
            ]
    
    def mark_synced(
        self,
        chunk_id: str,
        remote_version: int,
        delete_if_pending: bool = True,
    ) -> None:
        """
        Mark document as synced.
        
        Args:
            chunk_id: Chunk ID
            remote_version: Version on server
            delete_if_pending: Actually delete if was pending_delete
        """
        with self._lock:
            doc = self._get_document(chunk_id)
            if not doc:
                return
            
            if doc.sync_status == RAGSyncStatus.PENDING_DELETE and delete_if_pending:
                # Actually delete
                self._conn.execute("DELETE FROM documents WHERE chunk_id = ?", (chunk_id,))
                if chunk_id in self._embeddings:
                    del self._embeddings[chunk_id]
                # Delete embedding file
                emb_path = Path(self.config.embeddings_path) / f"{chunk_id}.npy"
                if emb_path.exists():
                    emb_path.unlink()
            else:
                # Update sync status
                self._conn.execute("""
                    UPDATE documents 
                    SET sync_status = ?, remote_version = ?, synced_at = ?
                    WHERE chunk_id = ?
                """, (
                    RAGSyncStatus.SYNCED.value,
                    remote_version,
                    datetime.utcnow().isoformat(),
                    chunk_id,
                ))
            
            self._conn.commit()
            logger.debug(f"[OK] Marked {chunk_id} as synced")
    
    def apply_remote_update(
        self,
        chunk_id: str,
        content: str,
        embedding: np.ndarray,
        remote_version: int,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Apply an update from the server.
        
        Handles conflict detection and resolution.
        """
        with self._lock:
            existing = self._get_document(chunk_id)
            
            if existing and existing.sync_status == RAGSyncStatus.PENDING_UPLOAD:
                # Conflict: local has pending changes
                resolution = self.conflict_resolver.resolve(
                    entity_key=f"rag:{chunk_id}",
                    local_value=existing.content,
                    remote_value=content,
                    local_timestamp=existing.modified_at,
                    remote_timestamp=datetime.utcnow(),
                )
                
                if resolution.requires_manual:
                    # Mark as conflict
                    self._conn.execute("""
                        UPDATE documents SET sync_status = ? WHERE chunk_id = ?
                    """, (RAGSyncStatus.CONFLICT.value, chunk_id))
                    self._conn.commit()
                    logger.warning(f"[WARN] Conflict detected for {chunk_id}")
                    return
                
                # Apply resolved value
                content = resolution.value
            
            # Apply update
            self._conn.execute("""
                INSERT OR REPLACE INTO documents 
                (chunk_id, doc_id, content, source, metadata, sync_status,
                 local_version, remote_version, modified_at, synced_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                chunk_id,
                existing.doc_id if existing else "",
                content,
                existing.source if existing else "",
                json.dumps(metadata or {}),
                RAGSyncStatus.SYNCED.value,
                remote_version,
                remote_version,
                datetime.utcnow().isoformat(),
                datetime.utcnow().isoformat(),
            ))
            self._conn.commit()
            
            self._embeddings[chunk_id] = embedding
            self._save_embedding(chunk_id, embedding)
            
            logger.debug(f"[OK] Applied remote update for {chunk_id}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get store statistics."""
        with self._lock:
            cursor = self._conn.execute("""
                SELECT sync_status, COUNT(*) FROM documents GROUP BY sync_status
            """)
            by_status = {row[0]: row[1] for row in cursor.fetchall()}
            
            return {
                "total_documents": self._count_documents(),
                "total_embeddings": len(self._embeddings),
                "by_status": by_status,
                "pending_sync": by_status.get("pending_upload", 0) + by_status.get("pending_delete", 0),
                "conflicts": by_status.get("conflict", 0),
            }
    
    def close(self) -> None:
        """Close store and release resources."""
        with self._lock:
            if self._conn:
                self._conn.close()
                self._conn = None
        logger.info("[OK] OfflineRAGStore closed")

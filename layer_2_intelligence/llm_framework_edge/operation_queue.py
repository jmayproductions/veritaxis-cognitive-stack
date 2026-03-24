"""
Operation Queue
===============

Persistent queue for deferred operations during offline mode.
Supports priority ordering, TTL, and disk persistence.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import hashlib
import heapq
import json
import logging
import os
import sqlite3
import threading
import uuid

from edge.exceptions import SyncQueueFullError, StorageQuotaExceededError

logger = logging.getLogger(__name__)


class OperationPriority(Enum):
    """Priority levels for queued operations."""
    CRITICAL = 0    # Must sync first (auth, security)
    HIGH = 1        # Important updates
    NORMAL = 2      # Standard operations
    LOW = 3         # Background sync
    DEFERRED = 4    # Sync when idle


class OperationType(Enum):
    """Types of operations that can be queued."""
    RAG_INDEX = "rag_index"
    RAG_DELETE = "rag_delete"
    DECISION_RECORD = "decision_record"
    FEEDBACK = "feedback"
    METRICS = "metrics"
    MODEL_UPDATE = "model_update"
    MEMORY_SYNC = "memory_sync"
    CUSTOM = "custom"


@dataclass
class QueuedOperation:
    """
    An operation waiting to be synced.
    
    Includes all data needed to replay the operation
    when connectivity is restored.
    """
    
    # Identity
    operation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Classification
    operation_type: OperationType = OperationType.CUSTOM
    priority: OperationPriority = OperationPriority.NORMAL
    
    # Payload
    payload: Dict[str, Any] = field(default_factory=dict)
    
    # Timing
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    
    # Retry tracking
    attempts: int = 0
    max_attempts: int = 5
    last_attempt: Optional[datetime] = None
    last_error: Optional[str] = None
    
    # Dependencies
    depends_on: List[str] = field(default_factory=list)
    
    # Conflict info
    entity_key: str = ""  # Key for conflict detection
    version: int = 0      # Version for CRDT/OT
    
    def __lt__(self, other: "QueuedOperation") -> bool:
        """Compare for priority queue ordering."""
        if self.priority.value != other.priority.value:
            return self.priority.value < other.priority.value
        return self.created_at < other.created_at
    
    @property
    def is_expired(self) -> bool:
        """Check if operation has expired."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at
    
    @property
    def can_retry(self) -> bool:
        """Check if operation can be retried."""
        return self.attempts < self.max_attempts
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "operation_id": self.operation_id,
            "operation_type": self.operation_type.value,
            "priority": self.priority.value,
            "payload": self.payload,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "attempts": self.attempts,
            "max_attempts": self.max_attempts,
            "last_attempt": self.last_attempt.isoformat() if self.last_attempt else None,
            "last_error": self.last_error,
            "depends_on": self.depends_on,
            "entity_key": self.entity_key,
            "version": self.version,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "QueuedOperation":
        """Deserialize from dictionary."""
        return cls(
            operation_id=data["operation_id"],
            operation_type=OperationType(data["operation_type"]),
            priority=OperationPriority(data["priority"]),
            payload=data["payload"],
            created_at=datetime.fromisoformat(data["created_at"]),
            expires_at=datetime.fromisoformat(data["expires_at"]) if data.get("expires_at") else None,
            attempts=data.get("attempts", 0),
            max_attempts=data.get("max_attempts", 5),
            last_attempt=datetime.fromisoformat(data["last_attempt"]) if data.get("last_attempt") else None,
            last_error=data.get("last_error"),
            depends_on=data.get("depends_on", []),
            entity_key=data.get("entity_key", ""),
            version=data.get("version", 0),
        )


@dataclass
class QueueConfig:
    """Configuration for operation queue."""
    
    # Capacity
    max_queue_size: int = 10000
    max_payload_bytes: int = 1_000_000  # 1MB per operation
    
    # Storage
    persist_to_disk: bool = True
    storage_path: str = ".edge_queue.db"
    
    # TTL defaults
    default_ttl_hours: int = 72  # 3 days
    critical_ttl_hours: int = 168  # 7 days
    
    # Cleanup
    cleanup_interval_minutes: int = 30


class OperationQueue:
    """
    Persistent operation queue for offline sync.
    
    Features:
    - Priority-based ordering
    - Disk persistence via SQLite
    - TTL-based expiration
    - Dependency tracking
    - Thread-safe access
    
    Example:
        queue = OperationQueue(QueueConfig(storage_path="./sync.db"))
        
        # Queue an operation
        op = QueuedOperation(
            operation_type=OperationType.DECISION_RECORD,
            payload={"decision_id": "abc123", "outcome": "correct"},
            priority=OperationPriority.HIGH,
        )
        queue.enqueue(op)
        
        # Process when online
        while not queue.is_empty:
            op = queue.peek()
            if sync_operation(op):
                queue.dequeue()
            else:
                queue.mark_failed(op.operation_id, "Sync failed")
    """
    
    def __init__(self, config: Optional[QueueConfig] = None):
        self.config = config or QueueConfig()
        
        # In-memory heap for fast access
        self._heap: List[QueuedOperation] = []
        self._by_id: Dict[str, QueuedOperation] = {}
        
        # Threading
        self._lock = threading.RLock()
        
        # Persistence
        self._conn: Optional[sqlite3.Connection] = None
        if self.config.persist_to_disk:
            self._init_storage()
            self._load_from_disk()
        
        logger.info(f"[OK] OperationQueue initialized (size: {len(self._heap)})")
    
    def _init_storage(self) -> None:
        """Initialize SQLite storage."""
        self._conn = sqlite3.connect(
            self.config.storage_path,
            check_same_thread=False
        )
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS operations (
                operation_id TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        self._conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_created_at 
            ON operations(created_at)
        """)
        self._conn.commit()
    
    def _load_from_disk(self) -> None:
        """Load operations from disk."""
        if not self._conn:
            return
        
        cursor = self._conn.execute("SELECT data FROM operations")
        for (data_json,) in cursor.fetchall():
            try:
                op = QueuedOperation.from_dict(json.loads(data_json))
                if not op.is_expired:
                    heapq.heappush(self._heap, op)
                    self._by_id[op.operation_id] = op
            except Exception as e:
                logger.error(f"[ERROR] Failed to load operation: {e}")
        
        logger.info(f"[OK] Loaded {len(self._heap)} operations from disk")
    
    def _persist(self, op: QueuedOperation) -> None:
        """Persist operation to disk."""
        if not self._conn:
            return
        
        self._conn.execute(
            "INSERT OR REPLACE INTO operations (operation_id, data, created_at) VALUES (?, ?, ?)",
            (op.operation_id, json.dumps(op.to_dict()), op.created_at.isoformat())
        )
        self._conn.commit()
    
    def _remove_from_disk(self, operation_id: str) -> None:
        """Remove operation from disk."""
        if not self._conn:
            return
        
        self._conn.execute("DELETE FROM operations WHERE operation_id = ?", (operation_id,))
        self._conn.commit()
    
    @property
    def size(self) -> int:
        """Get current queue size."""
        with self._lock:
            return len(self._heap)
    
    @property
    def is_empty(self) -> bool:
        """Check if queue is empty."""
        return self.size == 0
    
    def enqueue(
        self,
        operation: QueuedOperation,
        ttl_hours: Optional[int] = None
    ) -> str:
        """
        Add operation to queue.
        
        Args:
            operation: Operation to queue
            ttl_hours: Time to live in hours (uses config default if None)
        
        Returns:
            Operation ID
        
        Raises:
            SyncQueueFullError: If queue at capacity
        """
        with self._lock:
            if len(self._heap) >= self.config.max_queue_size:
                raise SyncQueueFullError(
                    message=f"Queue full ({self.config.max_queue_size} operations)",
                    error_code="QUEUE_FULL",
                    module="edge.operation_queue"
                )
            
            # Set TTL if not specified
            if operation.expires_at is None:
                ttl = ttl_hours or (
                    self.config.critical_ttl_hours
                    if operation.priority == OperationPriority.CRITICAL
                    else self.config.default_ttl_hours
                )
                operation.expires_at = datetime.utcnow() + timedelta(hours=ttl)
            
            heapq.heappush(self._heap, operation)
            self._by_id[operation.operation_id] = operation
            self._persist(operation)
            
            logger.debug(f"[OK] Enqueued operation {operation.operation_id}")
            return operation.operation_id
    
    def peek(self) -> Optional[QueuedOperation]:
        """Get next operation without removing."""
        with self._lock:
            self._cleanup_expired()
            return self._heap[0] if self._heap else None
    
    def dequeue(self) -> Optional[QueuedOperation]:
        """Remove and return next operation."""
        with self._lock:
            self._cleanup_expired()
            if not self._heap:
                return None
            
            op = heapq.heappop(self._heap)
            del self._by_id[op.operation_id]
            self._remove_from_disk(op.operation_id)
            return op
    
    def get(self, operation_id: str) -> Optional[QueuedOperation]:
        """Get operation by ID."""
        with self._lock:
            return self._by_id.get(operation_id)
    
    def mark_failed(
        self,
        operation_id: str,
        error: str,
        requeue: bool = True
    ) -> None:
        """
        Mark operation as failed.
        
        Args:
            operation_id: Operation ID
            error: Error message
            requeue: Whether to requeue for retry
        """
        with self._lock:
            op = self._by_id.get(operation_id)
            if not op:
                return
            
            op.attempts += 1
            op.last_attempt = datetime.utcnow()
            op.last_error = error
            
            if not op.can_retry:
                # Move to dead letter queue (just log for now)
                logger.error(
                    f"[ERROR] Operation {operation_id} exceeded max retries: {error}"
                )
                self._remove_operation(operation_id)
            else:
                self._persist(op)
                logger.warning(
                    f"[WARN] Operation {operation_id} failed (attempt {op.attempts}): {error}"
                )
    
    def _remove_operation(self, operation_id: str) -> None:
        """Remove operation from queue."""
        if operation_id in self._by_id:
            del self._by_id[operation_id]
        self._heap = [op for op in self._heap if op.operation_id != operation_id]
        heapq.heapify(self._heap)
        self._remove_from_disk(operation_id)
    
    def _cleanup_expired(self) -> None:
        """Remove expired operations."""
        expired = [op for op in self._heap if op.is_expired]
        for op in expired:
            logger.info(f"[INFO] Removing expired operation {op.operation_id}")
            self._remove_operation(op.operation_id)
    
    def get_pending_by_type(
        self,
        operation_type: OperationType
    ) -> List[QueuedOperation]:
        """Get all pending operations of a type."""
        with self._lock:
            return [
                op for op in self._heap
                if op.operation_type == operation_type and not op.is_expired
            ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get queue statistics."""
        with self._lock:
            by_priority = {}
            by_type = {}
            
            for op in self._heap:
                p = op.priority.name
                t = op.operation_type.value
                by_priority[p] = by_priority.get(p, 0) + 1
                by_type[t] = by_type.get(t, 0) + 1
            
            failed = sum(1 for op in self._heap if op.attempts > 0)
            
            return {
                "total": len(self._heap),
                "by_priority": by_priority,
                "by_type": by_type,
                "failed_retrying": failed,
                "oldest": min(op.created_at for op in self._heap).isoformat() if self._heap else None,
            }
    
    def close(self) -> None:
        """Close queue and release resources."""
        with self._lock:
            if self._conn:
                self._conn.close()
                self._conn = None
        logger.info("[OK] OperationQueue closed")

"""
Sync Manager
============

Orchestrates deferred synchronization between edge and cloud.
Handles batching, retry, and conflict resolution.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import asyncio
import logging
import threading

from edge.exceptions import (
    PartialSyncError,
    SyncConflictError,
    ConnectivityError,
)
from edge.operation_queue import (
    OperationQueue,
    QueuedOperation,
    OperationType,
    OperationPriority,
)
from edge.conflict_resolver import ConflictResolver, ConflictResolution, ConflictStrategy
from edge.connectivity import ConnectivityMonitor, ConnectivityState

logger = logging.getLogger(__name__)


class SyncState(Enum):
    """Current sync state."""
    IDLE = "idle"
    SYNCING = "syncing"
    PAUSED = "paused"
    ERROR = "error"
    OFFLINE = "offline"


class SyncDirection(Enum):
    """Direction of sync."""
    UPLOAD = "upload"      # Local -> Cloud
    DOWNLOAD = "download"  # Cloud -> Local
    BIDIRECTIONAL = "bidirectional"


@dataclass
class SyncOperation:
    """A sync operation result."""
    
    operation_id: str
    operation_type: OperationType
    direction: SyncDirection
    success: bool
    
    # Timing
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    duration_ms: float = 0.0
    
    # Result
    error: Optional[str] = None
    conflict: Optional[ConflictResolution] = None
    
    # Stats
    bytes_transferred: int = 0


@dataclass
class SyncConfig:
    """Configuration for SyncManager."""
    
    # Batching
    batch_size: int = 50
    max_concurrent: int = 5
    
    # Timing
    sync_interval_seconds: int = 300  # 5 minutes
    retry_delay_seconds: int = 30
    max_retry_delay_seconds: int = 3600  # 1 hour
    
    # Behavior
    auto_sync_on_online: bool = True
    sync_on_idle: bool = True
    pause_on_metered: bool = True
    
    # Limits
    max_operations_per_sync: int = 500
    timeout_seconds: int = 120


@dataclass
class SyncMetrics:
    """Metrics for sync operations."""
    
    total_syncs: int = 0
    successful_syncs: int = 0
    failed_syncs: int = 0
    partial_syncs: int = 0
    
    total_operations: int = 0
    successful_operations: int = 0
    failed_operations: int = 0
    
    conflicts_detected: int = 0
    conflicts_resolved: int = 0
    conflicts_pending: int = 0
    
    bytes_uploaded: int = 0
    bytes_downloaded: int = 0
    
    last_sync: Optional[datetime] = None
    last_success: Optional[datetime] = None
    last_error: Optional[str] = None


class SyncManager:
    """
    Manages synchronization between edge and cloud.
    
    Features:
    - Operation queue integration
    - Batch processing
    - Conflict resolution
    - Retry with exponential backoff
    - Connectivity-aware sync
    - Progress callbacks
    
    Example:
        sync_manager = SyncManager(
            operation_queue=queue,
            connectivity=monitor,
            config=SyncConfig(batch_size=100),
        )
        
        # Register sync handlers
        sync_manager.register_handler(
            OperationType.RAG_INDEX,
            lambda ops: cloud_api.batch_index(ops),
        )
        
        # Start automatic sync
        sync_manager.start()
        
        # Or manual sync
        result = await sync_manager.sync()
    """
    
    def __init__(
        self,
        operation_queue: OperationQueue,
        connectivity: Optional[ConnectivityMonitor] = None,
        conflict_resolver: Optional[ConflictResolver] = None,
        config: Optional[SyncConfig] = None,
    ):
        self.queue = operation_queue
        self.connectivity = connectivity
        self.conflict_resolver = conflict_resolver or ConflictResolver()
        self.config = config or SyncConfig()
        
        # State
        self.state = SyncState.IDLE
        self.metrics = SyncMetrics()
        
        # Handlers: operation_type -> async handler function
        self._handlers: Dict[OperationType, Callable] = {}
        
        # Callbacks
        self._progress_callbacks: List[Callable[[int, int], None]] = []
        self._complete_callbacks: List[Callable[[SyncMetrics], None]] = []
        
        # Threading
        self._lock = threading.RLock()
        self._sync_task: Optional[asyncio.Task] = None
        self._stop_event = threading.Event()
        
        # Connect to connectivity monitor
        if self.connectivity:
            self.connectivity.on_online(self._on_connectivity_restored)
            if not self.connectivity.is_online:
                self.state = SyncState.OFFLINE
        
        logger.info("[OK] SyncManager initialized")
    
    def register_handler(
        self,
        operation_type: OperationType,
        handler: Callable[[List[QueuedOperation]], List[SyncOperation]],
    ) -> None:
        """
        Register a sync handler for an operation type.
        
        Handler signature: (operations: List[QueuedOperation]) -> List[SyncOperation]
        """
        self._handlers[operation_type] = handler
        logger.debug(f"[OK] Registered handler for {operation_type.value}")
    
    def on_progress(self, callback: Callable[[int, int], None]) -> None:
        """Register progress callback (completed, total)."""
        self._progress_callbacks.append(callback)
    
    def on_complete(self, callback: Callable[[SyncMetrics], None]) -> None:
        """Register completion callback."""
        self._complete_callbacks.append(callback)
    
    def _on_connectivity_restored(self) -> None:
        """Handle connectivity restoration."""
        if self.config.auto_sync_on_online:
            logger.info("[INFO] Connectivity restored, triggering sync")
            self.state = SyncState.IDLE
            # Schedule sync (don't block callback)
            threading.Thread(target=self._trigger_sync, daemon=True).start()
    
    def _trigger_sync(self) -> None:
        """Trigger async sync from sync context."""
        import asyncio
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.sync())
            loop.close()
        except Exception as e:
            logger.error(f"[ERROR] Auto-sync failed: {e}")
    
    async def sync(
        self,
        direction: SyncDirection = SyncDirection.UPLOAD,
        max_operations: Optional[int] = None,
    ) -> List[SyncOperation]:
        """
        Perform synchronization.
        
        Args:
            direction: Sync direction
            max_operations: Max operations to process
        
        Returns:
            List of SyncOperation results
        """
        # Check connectivity
        if self.connectivity and not self.connectivity.can_sync:
            self.state = SyncState.OFFLINE
            logger.warning("[WARN] Cannot sync: offline")
            return []
        
        # Check metered
        if (self.config.pause_on_metered and 
            self.connectivity and 
            self.connectivity.state == ConnectivityState.METERED):
            logger.info("[INFO] Sync paused: metered connection")
            return []
        
        with self._lock:
            if self.state == SyncState.SYNCING:
                logger.warning("[WARN] Sync already in progress")
                return []
            
            self.state = SyncState.SYNCING
        
        max_ops = max_operations or self.config.max_operations_per_sync
        results: List[SyncOperation] = []
        
        try:
            self.metrics.total_syncs += 1
            
            if direction in (SyncDirection.UPLOAD, SyncDirection.BIDIRECTIONAL):
                upload_results = await self._sync_upload(max_ops)
                results.extend(upload_results)
            
            if direction in (SyncDirection.DOWNLOAD, SyncDirection.BIDIRECTIONAL):
                download_results = await self._sync_download(max_ops)
                results.extend(download_results)
            
            # Update metrics
            successful = sum(1 for r in results if r.success)
            failed = len(results) - successful
            
            self.metrics.successful_operations += successful
            self.metrics.failed_operations += failed
            self.metrics.total_operations += len(results)
            
            if failed == 0:
                self.metrics.successful_syncs += 1
                self.metrics.last_success = datetime.utcnow()
            elif successful > 0:
                self.metrics.partial_syncs += 1
            else:
                self.metrics.failed_syncs += 1
            
            self.metrics.last_sync = datetime.utcnow()
            
            # Fire callbacks
            for callback in self._complete_callbacks:
                try:
                    callback(self.metrics)
                except Exception as e:
                    logger.error(f"[ERROR] Complete callback failed: {e}")
            
            logger.info(f"[OK] Sync complete: {successful}/{len(results)} succeeded")
            
        except Exception as e:
            self.state = SyncState.ERROR
            self.metrics.last_error = str(e)
            logger.error(f"[ERROR] Sync failed: {e}")
            raise
        
        finally:
            with self._lock:
                if self.state == SyncState.SYNCING:
                    self.state = SyncState.IDLE
        
        return results
    
    async def _sync_upload(self, max_operations: int) -> List[SyncOperation]:
        """Sync local changes to cloud."""
        results: List[SyncOperation] = []
        processed = 0
        
        # Group by operation type
        by_type: Dict[OperationType, List[QueuedOperation]] = {}
        
        while processed < max_operations and not self.queue.is_empty:
            op = self.queue.peek()
            if op is None:
                break
            
            op_type = op.operation_type
            if op_type not in by_type:
                by_type[op_type] = []
            by_type[op_type].append(op)
            
            self.queue.dequeue()
            processed += 1
            
            # Process in batches
            if len(by_type[op_type]) >= self.config.batch_size:
                batch_results = await self._process_batch(op_type, by_type[op_type])
                results.extend(batch_results)
                by_type[op_type] = []
            
            # Progress callback
            for callback in self._progress_callbacks:
                try:
                    callback(processed, max_operations)
                except Exception:
                    pass
        
        # Process remaining
        for op_type, operations in by_type.items():
            if operations:
                batch_results = await self._process_batch(op_type, operations)
                results.extend(batch_results)
        
        return results
    
    async def _sync_download(self, max_operations: int) -> List[SyncOperation]:
        """Sync cloud changes to local."""
        # Placeholder - real implementation would fetch from cloud API
        return []
    
    async def _process_batch(
        self,
        operation_type: OperationType,
        operations: List[QueuedOperation],
    ) -> List[SyncOperation]:
        """Process a batch of operations."""
        handler = self._handlers.get(operation_type)
        
        if not handler:
            logger.warning(f"[WARN] No handler for {operation_type.value}")
            # Requeue operations
            for op in operations:
                self.queue.enqueue(op)
            return []
        
        try:
            # Call handler
            if asyncio.iscoroutinefunction(handler):
                results = await handler(operations)
            else:
                results = handler(operations)
            
            # Handle failures - requeue with backoff
            for i, result in enumerate(results):
                if not result.success and i < len(operations):
                    op = operations[i]
                    self.queue.mark_failed(op.operation_id, result.error or "Unknown error")
                    # Requeue if can retry
                    if op.can_retry:
                        self.queue.enqueue(op)
            
            return results
            
        except Exception as e:
            logger.error(f"[ERROR] Batch processing failed: {e}")
            # Requeue all operations
            for op in operations:
                self.queue.mark_failed(op.operation_id, str(e))
                if op.can_retry:
                    self.queue.enqueue(op)
            
            return [
                SyncOperation(
                    operation_id=op.operation_id,
                    operation_type=operation_type,
                    direction=SyncDirection.UPLOAD,
                    success=False,
                    error=str(e),
                )
                for op in operations
            ]
    
    def start(self) -> None:
        """Start automatic sync loop."""
        if self._sync_task:
            logger.warning("[WARN] Sync already running")
            return
        
        self._stop_event.clear()
        
        async def sync_loop():
            while not self._stop_event.is_set():
                try:
                    if self.state != SyncState.OFFLINE:
                        await self.sync()
                except Exception as e:
                    logger.error(f"[ERROR] Sync loop error: {e}")
                
                # Wait for next sync
                await asyncio.sleep(self.config.sync_interval_seconds)
        
        # Run in background
        def run_loop():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(sync_loop())
            except Exception as e:
                logger.error(f"[ERROR] Sync loop crashed: {e}")
            finally:
                loop.close()
        
        threading.Thread(target=run_loop, name="SyncManager", daemon=True).start()
        logger.info("[OK] Automatic sync started")
    
    def stop(self) -> None:
        """Stop automatic sync."""
        self._stop_event.set()
        if self._sync_task:
            self._sync_task.cancel()
            self._sync_task = None
        logger.info("[OK] Automatic sync stopped")
    
    def pause(self) -> None:
        """Pause sync operations."""
        self.state = SyncState.PAUSED
        logger.info("[OK] Sync paused")
    
    def resume(self) -> None:
        """Resume sync operations."""
        if self.state == SyncState.PAUSED:
            self.state = SyncState.IDLE
            logger.info("[OK] Sync resumed")
    
    def get_status(self) -> Dict[str, Any]:
        """Get sync status."""
        return {
            "state": self.state.value,
            "queue_size": self.queue.size,
            "metrics": {
                "total_syncs": self.metrics.total_syncs,
                "successful_syncs": self.metrics.successful_syncs,
                "failed_syncs": self.metrics.failed_syncs,
                "operations_pending": self.queue.size,
                "conflicts_pending": self.metrics.conflicts_pending,
                "last_sync": self.metrics.last_sync.isoformat() if self.metrics.last_sync else None,
                "last_error": self.metrics.last_error,
            },
            "connectivity": self.connectivity.get_status() if self.connectivity else None,
        }

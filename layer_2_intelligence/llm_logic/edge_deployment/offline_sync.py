"""
Offline Synchronization Manager
================================

Store-and-forward sync logic with exponential backoff for field devices.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Any, Dict
from datetime import datetime, timedelta
import time
import math


class SyncStrategy(Enum):
    """Synchronization strategies."""
    IMMEDIATE = "immediate"  # Sync as soon as network available
    SCHEDULED = "scheduled"  # Sync at specific intervals
    BATCH = "batch"  # Accumulate and sync in batches
    PRIORITY = "priority"  # Sync high-priority items first
    DIFFERENTIAL = "differential"  # Only sync changes


class ConflictResolution(Enum):
    """Conflict resolution strategies."""
    SERVER_WINS = "server_wins"
    CLIENT_WINS = "client_wins"
    MERGE = "merge"
    MANUAL = "manual"
    TIMESTAMP = "timestamp"  # Most recent wins


@dataclass
class SyncEvent:
    """Represents a single synchronization event."""
    event_id: str
    timestamp: datetime
    data_type: str
    data_payload: Dict[str, Any]
    priority: int = 5  # 1=highest, 10=lowest
    
    # Sync tracking
    sync_attempts: int = 0
    last_sync_attempt: Optional[datetime] = None
    synced: bool = False
    sync_error: Optional[str] = None
    
    # Conflict handling
    has_conflict: bool = False
    conflict_resolution: Optional[ConflictResolution] = None
    
    size_bytes: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExponentialBackoff:
    """
    Exponential backoff calculator for retry logic.
    
    Implements: wait_time = min(max_delay, base_delay * 2^attempt)
    """
    
    def __init__(
        self,
        base_delay_seconds: float = 15.0,
        max_delay_seconds: float = 300.0,
        max_attempts: int = 5,
        jitter: bool = True
    ):
        self.base_delay = base_delay_seconds
        self.max_delay = max_delay_seconds
        self.max_attempts = max_attempts
        self.jitter = jitter
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay for given attempt number."""
        if attempt >= self.max_attempts:
            return self.max_delay
        
        # Exponential backoff: base * 2^attempt
        delay = min(self.max_delay, self.base_delay * (2 ** attempt))
        
        # Add jitter to prevent thundering herd
        if self.jitter:
            import random
            delay *= (0.5 + random.random() * 0.5)  # 50-100% of calculated delay
        
        return delay
    
    def should_retry(self, attempt: int) -> bool:
        """Check if should retry based on attempt count."""
        return attempt < self.max_attempts


@dataclass
class SyncQueue:
    """Queue of events pending synchronization."""
    events: List[SyncEvent] = field(default_factory=list)
    max_size: int = 10000
    total_size_bytes: int = 0
    
    def add(self, event: SyncEvent) -> bool:
        """Add event to sync queue."""
        if len(self.events) >= self.max_size:
            return False
        
        self.events.append(event)
        self.total_size_bytes += event.size_bytes
        return True
    
    def get_next_batch(
        self,
        max_events: int = 100,
        max_bytes: int = 5 * 1024 * 1024  # 5MB
    ) -> List[SyncEvent]:
        """Get next batch of events to sync."""
        # Sort by priority (lowest number = highest priority)
        sorted_events = sorted(
            [e for e in self.events if not e.synced],
            key=lambda x: (x.priority, x.timestamp)
        )
        
        batch = []
        batch_size = 0
        
        for event in sorted_events:
            if len(batch) >= max_events or batch_size + event.size_bytes > max_bytes:
                break
            batch.append(event)
            batch_size += event.size_bytes
        
        return batch
    
    def mark_synced(self, event_id: str) -> bool:
        """Mark event as successfully synced."""
        for event in self.events:
            if event.event_id == event_id:
                event.synced = True
                return True
        return False
    
    def remove_synced(self) -> int:
        """Remove synced events from queue."""
        initial_count = len(self.events)
        self.events = [e for e in self.events if not e.synced]
        removed = initial_count - len(self.events)
        
        # Recalculate total size
        self.total_size_bytes = sum(e.size_bytes for e in self.events)
        
        return removed
    
    def get_pending_count(self) -> int:
        """Get count of pending (unsynced) events."""
        return sum(1 for e in self.events if not e.synced)


class OfflineSyncManager:
    """
    Manages offline-first synchronization for edge devices.
    
    Features:
    - Store-and-forward queue
    - Exponential backoff retry
    - Priority-based sync
    - Conflict detection and resolution
    """
    
    def __init__(
        self,
        device_id: str,
        sync_strategy: SyncStrategy = SyncStrategy.PRIORITY,
        sync_interval_seconds: int = 300,
        max_queue_size: int = 10000
    ):
        self.device_id = device_id
        self.sync_strategy = sync_strategy
        self.sync_interval = sync_interval_seconds
        
        self.queue = SyncQueue(max_size=max_queue_size)
        self.backoff = ExponentialBackoff()
        
        self.last_sync_time: Optional[datetime] = None
        self.network_available = False
        self.sync_in_progress = False
        
        # Statistics
        self.total_synced = 0
        self.total_failed = 0
        self.total_conflicts = 0
    
    def add_to_queue(
        self,
        event_id: str,
        data_type: str,
        data_payload: Dict[str, Any],
        priority: int = 5
    ) -> bool:
        """Add new event to sync queue."""
        event = SyncEvent(
            event_id=event_id,
            timestamp=datetime.now(),
            data_type=data_type,
            data_payload=data_payload,
            priority=priority,
            size_bytes=len(str(data_payload))  # Simplified
        )
        
        return self.queue.add(event)
    
    def should_sync_now(self) -> bool:
        """Check if should attempt sync now."""
        if not self.network_available:
            return False
        
        if self.sync_in_progress:
            return False
        
        if self.queue.get_pending_count() == 0:
            return False
        
        # Check sync interval
        if self.last_sync_time:
            time_since_sync = (datetime.now() - self.last_sync_time).total_seconds()
            if time_since_sync < self.sync_interval:
                return False
        
        return True
    
    def attempt_sync(self) -> Dict[str, Any]:
        """Attempt to synchronize pending events."""
        if not self.should_sync_now():
            return {
                "success": False,
                "reason": "Sync conditions not met"
            }
        
        self.sync_in_progress = True
        batch = self.queue.get_next_batch()
        
        synced_count = 0
        failed_count = 0
        
        for event in batch:
            # Check if should retry based on backoff
            if event.sync_attempts > 0:
                if not self.backoff.should_retry(event.sync_attempts):
                    failed_count += 1
                    continue
                
                # Calculate required delay
                delay = self.backoff.calculate_delay(event.sync_attempts)
                if event.last_sync_attempt:
                    time_since = (datetime.now() - event.last_sync_attempt).total_seconds()
                    if time_since < delay:
                        continue  # Not ready to retry yet
            
            # Attempt sync (placeholder - actual implementation would call server)
            success = self._sync_event(event)
            
            event.sync_attempts += 1
            event.last_sync_attempt = datetime.now()
            
            if success:
                self.queue.mark_synced(event.event_id)
                synced_count += 1
                self.total_synced += 1
            else:
                failed_count += 1
                self.total_failed += 1
        
        # Clean up synced events
        removed = self.queue.remove_synced()
        
        self.last_sync_time = datetime.now()
        self.sync_in_progress = False
        
        return {
            "success": True,
            "synced": synced_count,
            "failed": failed_count,
            "removed": removed,
            "pending": self.queue.get_pending_count()
        }
    
    def _sync_event(self, event: SyncEvent) -> bool:
        """
        Sync individual event to server.
        
        This is a placeholder - actual implementation would:
        1. Make HTTP request to sync endpoint
        2. Handle conflicts
        3. Update event status
        """
        # Placeholder: simulate 90% success rate
        import random
        return random.random() > 0.1
    
    def detect_conflict(
        self,
        local_event: SyncEvent,
        server_version: Optional[Dict[str, Any]]
    ) -> bool:
        """Detect if event has conflict with server version."""
        if not server_version:
            return False
        
        # Simplified conflict detection
        # Real implementation would compare timestamps, checksums, etc.
        local_ts = local_event.timestamp
        server_ts = server_version.get("timestamp")
        
        if server_ts and isinstance(server_ts, datetime):
            if server_ts > local_ts:
                return True
        
        return False
    
    def resolve_conflict(
        self,
        event: SyncEvent,
        strategy: ConflictResolution = ConflictResolution.TIMESTAMP
    ) -> Dict[str, Any]:
        """Resolve sync conflict based on strategy."""
        event.has_conflict = True
        event.conflict_resolution = strategy
        self.total_conflicts += 1
        
        if strategy == ConflictResolution.CLIENT_WINS:
            return {"action": "force_push", "data": event.data_payload}
        elif strategy == ConflictResolution.SERVER_WINS:
            return {"action": "discard_local", "data": None}
        elif strategy == ConflictResolution.TIMESTAMP:
            # Use most recent
            return {"action": "use_latest", "data": event.data_payload}
        else:
            return {"action": "manual_review", "data": event.data_payload}
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Get current sync status."""
        return {
            "device_id": self.device_id,
            "network_available": self.network_available,
            "sync_in_progress": self.sync_in_progress,
            "pending_events": self.queue.get_pending_count(),
            "total_events": len(self.queue.events),
            "queue_size_bytes": self.queue.total_size_bytes,
            "last_sync": self.last_sync_time,
            "total_synced": self.total_synced,
            "total_failed": self.total_failed,
            "total_conflicts": self.total_conflicts,
        }
    
    def set_network_status(self, available: bool):
        """Update network availability status."""
        self.network_available = available
        
        # If network just became available, attempt sync
        if available and self.queue.get_pending_count() > 0:
            self.attempt_sync()

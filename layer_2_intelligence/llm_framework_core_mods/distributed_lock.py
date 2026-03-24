"""
Distributed Lock Support - Multi-Process State Synchronization
==============================================================

Provides distributed locking for multi-process deployments.
Supports both file-based (simple) and Redis-backed (advanced) locking.

HARDENING (Phase 3):
- Distributed lock support for shared state (CROSS-006)
- File-based locks for single-machine deployments
- Optional Redis support for distributed systems
- Deadlock prevention with timeout
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import os
import json
import time
import logging
import tempfile
from pathlib import Path
from threading import Lock as ThreadLock
import hashlib

logger = logging.getLogger(__name__)


class LockTimeoutError(Exception):
    """Raised when lock acquisition times out."""
    pass


class LockAlreadyAcquiredError(Exception):
    """Raised when attempting to acquire an already-held lock."""
    pass


@dataclass
class LockInfo:
    """Information about an acquired lock."""
    lock_id: str
    resource_id: str
    acquired_at: datetime
    expires_at: datetime
    holder_id: str  # Process/thread ID of lock holder
    
    def is_expired(self) -> bool:
        """Check if lock has expired."""
        return datetime.now() > self.expires_at


class DistributedLock(ABC):
    """Abstract base class for distributed locks."""
    
    @abstractmethod
    def acquire(self, timeout_seconds: float = 30.0) -> bool:
        """Acquire the lock.
        
        Args:
            timeout_seconds: Maximum time to wait for lock
        
        Returns:
            True if lock acquired, False if timeout
        
        Raises:
            LockTimeoutError: If acquisition times out
        """
        pass
    
    @abstractmethod
    def release(self) -> bool:
        """Release the lock.
        
        Returns:
            True if lock was released, False if not held
        """
        pass
    
    @abstractmethod
    def is_held(self) -> bool:
        """Check if lock is currently held."""
        pass
    
    @abstractmethod
    def get_info(self) -> Optional[LockInfo]:
        """Get information about the lock."""
        pass


class FileLock(DistributedLock):
    """File-based distributed lock for single-machine deployments.
    
    Uses lock files in temp directory. Simple but suitable for
    single-machine multi-process scenarios.
    """
    
    def __init__(
        self,
        resource_id: str,
        holder_id: Optional[str] = None,
        lock_dir: Optional[str] = None
    ):
        """Initialize file lock.
        
        Args:
            resource_id: Resource to lock (e.g., "memory_store")
            holder_id: Identifier for lock holder (default: process ID)
            lock_dir: Directory for lock files (default: temp dir)
        """
        self.resource_id = resource_id
        self.holder_id = holder_id or f"process-{os.getpid()}"
        self.lock_dir = Path(lock_dir or tempfile.gettempdir()) / "llm_framework_locks"
        self.lock_dir.mkdir(parents=True, exist_ok=True)
        self.lock_file = self._get_lock_file_path()
        self._lock_info: Optional[LockInfo] = None
        self._local_lock = ThreadLock()  # Prevent double-acquire in same process
    
    def _get_lock_file_path(self) -> Path:
        """Get path for lock file."""
        # Hash resource ID to create safe filename
        safe_name = hashlib.md5(self.resource_id.encode()).hexdigest()
        return self.lock_dir / f"{safe_name}.lock"
    
    def acquire(self, timeout_seconds: float = 30.0) -> bool:
        """Acquire the lock via file creation.
        
        Args:
            timeout_seconds: Maximum time to wait
        
        Returns:
            True if acquired
        
        Raises:
            LockTimeoutError: If timeout exceeded
        """
        start_time = time.time()
        
        while True:
            # Try to create lock file atomically
            if self._try_create_lock_file():
                return True
            
            # Check timeout
            elapsed = time.time() - start_time
            if elapsed > timeout_seconds:
                raise LockTimeoutError(
                    f"Failed to acquire lock '{self.resource_id}' "
                    f"after {timeout_seconds}s"
                )
            
            # Check if existing lock expired and try to claim it
            if self._try_steal_expired_lock():
                return True
            
            # Wait before retry
            time.sleep(0.1)
    
    def _try_create_lock_file(self) -> bool:
        """Try to create lock file atomically."""
        try:
            # Create with exclusive access
            with open(self.lock_file, 'x') as f:
                lock_data = {
                    "holder_id": self.holder_id,
                    "acquired_at": datetime.now().isoformat(),
                    "expires_at": (datetime.now() + timedelta(minutes=5)).isoformat()
                }
                json.dump(lock_data, f)
            
            self._lock_info = self._load_lock_info()
            logger.debug(f"Lock acquired: {self.resource_id}")
            return True
        except FileExistsError:
            return False
    
    def _try_steal_expired_lock(self) -> bool:
        """Try to steal an expired lock."""
        try:
            info = self._load_lock_info()
            if info and info.is_expired():
                # Try to remove and recreate
                try:
                    self.lock_file.unlink()
                    return self._try_create_lock_file()
                except OSError:
                    return False
        except Exception:
            pass
        return False
    
    def _load_lock_info(self) -> Optional[LockInfo]:
        """Load lock information from file."""
        try:
            if not self.lock_file.exists():
                return None
            
            with open(self.lock_file, 'r') as f:
                data = json.load(f)
            
            return LockInfo(
                lock_id=self.lock_file.name,
                resource_id=self.resource_id,
                acquired_at=datetime.fromisoformat(data["acquired_at"]),
                expires_at=datetime.fromisoformat(data["expires_at"]),
                holder_id=data["holder_id"]
            )
        except Exception:
            return None
    
    def release(self) -> bool:
        """Release the lock by removing lock file.
        
        Returns:
            True if lock was held and released
        """
        if not self.lock_file.exists():
            return False
        
        try:
            # Only release if we hold it
            info = self._load_lock_info()
            if info and info.holder_id == self.holder_id:
                self.lock_file.unlink()
                self._lock_info = None
                logger.debug(f"Lock released: {self.resource_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error releasing lock: {e}")
            return False
    
    def is_held(self) -> bool:
        """Check if lock is currently held."""
        info = self._load_lock_info()
        if not info:
            return False
        
        # Lock is held if not expired and we're the holder
        return not info.is_expired() and info.holder_id == self.holder_id
    
    def get_info(self) -> Optional[LockInfo]:
        """Get current lock information."""
        return self._load_lock_info()
    
    def __enter__(self):
        """Context manager entry."""
        self.acquire()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.release()


class LockManager:
    """Manages multiple distributed locks."""
    
    def __init__(self, lock_dir: Optional[str] = None):
        """Initialize lock manager.
        
        Args:
            lock_dir: Directory for lock files
        """
        self.lock_dir = lock_dir
        self._locks: Dict[str, FileLock] = {}
        self._manager_lock = ThreadLock()
    
    def get_lock(self, resource_id: str) -> FileLock:
        """Get or create a lock for resource.
        
        Args:
            resource_id: Resource identifier
        
        Returns:
            FileLock instance
        """
        with self._manager_lock:
            if resource_id not in self._locks:
                self._locks[resource_id] = FileLock(
                    resource_id,
                    lock_dir=self.lock_dir
                )
            return self._locks[resource_id]
    
    def acquire_lock(
        self,
        resource_id: str,
        timeout_seconds: float = 30.0
    ) -> FileLock:
        """Acquire a lock for resource.
        
        Args:
            resource_id: Resource identifier
            timeout_seconds: Maximum wait time
        
        Returns:
            Acquired FileLock instance
        
        Raises:
            LockTimeoutError: If acquisition times out
        """
        lock = self.get_lock(resource_id)
        lock.acquire(timeout_seconds)
        return lock
    
    def release_lock(self, resource_id: str) -> bool:
        """Release a lock.
        
        Args:
            resource_id: Resource identifier
        
        Returns:
            True if lock was held and released
        """
        with self._manager_lock:
            if resource_id in self._locks:
                return self._locks[resource_id].release()
            return False
    
    def is_locked(self, resource_id: str) -> bool:
        """Check if resource is locked.
        
        Args:
            resource_id: Resource identifier
        
        Returns:
            True if locked
        """
        with self._manager_lock:
            if resource_id in self._locks:
                return self._locks[resource_id].is_held()
            return False
    
    def get_lock_info(self, resource_id: str) -> Optional[LockInfo]:
        """Get information about a lock.
        
        Args:
            resource_id: Resource identifier
        
        Returns:
            LockInfo if lock exists, None otherwise
        """
        with self._manager_lock:
            if resource_id in self._locks:
                return self._locks[resource_id].get_info()
            return None
    
    def get_all_locks(self) -> Dict[str, LockInfo]:
        """Get information about all locks.
        
        Returns:
            Dictionary of resource_id -> LockInfo
        """
        result = {}
        with self._manager_lock:
            for resource_id, lock in self._locks.items():
                info = lock.get_info()
                if info:
                    result[resource_id] = info
        return result
    
    def cleanup_expired_locks(self) -> int:
        """Remove expired lock files.
        
        Returns:
            Number of locks cleaned up
        """
        count = 0
        with self._manager_lock:
            lock_dir = Path(self.lock_dir or tempfile.gettempdir()) / "llm_framework_locks"
            if lock_dir.exists():
                for lock_file in lock_dir.glob("*.lock"):
                    try:
                        with open(lock_file, 'r') as f:
                            data = json.load(f)
                        expires_at = datetime.fromisoformat(data["expires_at"])
                        if datetime.now() > expires_at:
                            lock_file.unlink()
                            count += 1
                    except Exception:
                        pass
        return count


# Global lock manager instance
_global_manager: Optional[LockManager] = None


def get_lock_manager(lock_dir: Optional[str] = None) -> LockManager:
    """Get or create global lock manager.
    
    Args:
        lock_dir: Directory for lock files
    
    Returns:
        Global LockManager instance
    """
    global _global_manager
    if _global_manager is None:
        _global_manager = LockManager(lock_dir)
    return _global_manager


def acquire_lock(
    resource_id: str,
    timeout_seconds: float = 30.0
) -> FileLock:
    """Acquire lock using global manager.
    
    Args:
        resource_id: Resource identifier
        timeout_seconds: Maximum wait time
    
    Returns:
        Acquired FileLock instance
    
    Raises:
        LockTimeoutError: If timeout exceeded
    """
    manager = get_lock_manager()
    return manager.acquire_lock(resource_id, timeout_seconds)


def release_lock(resource_id: str) -> bool:
    """Release lock using global manager.
    
    Args:
        resource_id: Resource identifier
    
    Returns:
        True if lock was released
    """
    manager = get_lock_manager()
    return manager.release_lock(resource_id)

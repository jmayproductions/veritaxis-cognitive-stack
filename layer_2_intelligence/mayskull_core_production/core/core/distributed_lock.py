"""
Distributed Lock Support
=========================

Thread-safe and process-safe distributed locking for mayskull.core.

Supports:
- File-based locks (single-machine multi-process)
- Thread-safe operations
- Timeout-based acquisition
- Deadlock prevention

Integration: Ported from llm_framework, adapted to S_TIER protocols.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timedelta
import os
import time
import logging
import tempfile
from pathlib import Path
from threading import Lock as ThreadLock
import hashlib

from .exceptions import (
    CoreException,
    ErrorCode,
   ErrorContext,
)

def create_error_context(**kwargs):
    """Temporary helper to create error context."""
    return ErrorContext(**kwargs) if hasattr(ErrorContext, '__call__') else kwargs

logger = logging.getLogger(__name__)


class LockTimeoutError(CoreException):
    """Raised when lock acquisition times out."""
    def __init__(self, message: str, resource_id: str, timeout: float):
        super().__init__(
            message=message,
            error_code=ErrorCode.TIMEOUT,
            context=create_error_context(
                component="distributed_lock",
                operation="acquire",
                metadata={"resource_id": resource_id, "timeout_seconds": timeout}
            )
        )


class LockAlreadyAcquiredError(CoreException):
    """Raised when attempting to acquire an already-held lock."""
    def __init__(self, message: str, resource_id: str):
        super().__init__(
            message=message,
            error_code=ErrorCode.INTERNAL_ERROR,
            context=create_error_context(
                component="distributed_lock",
                operation="acquire",
                metadata={"resource_id": resource_id}
            )
        )


@dataclass
class LockInfo:
    """Information about an acquired lock."""
    lock_id: str
    resource_id: str
    acquired_at: datetime
    expires_at: datetime
    holder_id: str
    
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
            True if lock acquired
        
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
    
    def __enter__(self):
        """Context manager support."""
        self.acquire()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager support."""
        self.release()


class FileLock(DistributedLock):
    """File-based distributed lock for single-machine deployments.
    
    Uses lock files in temp directory. Suitable for single-machine
    multi-process scenarios.
    
    Example:
        ```python
        lock = FileLock("my_resource")
        
        # Using context manager
        with lock:
            # Critical section
            pass
        
        # Manual control
        if lock.acquire(timeout_seconds=10.0):
            try:
                # Critical section
                pass
            finally:
                lock.release()
        ```
    """
    
    def __init__(
        self,
        resource_id: str,
        holder_id: Optional[str] = None,
        lock_dir: Optional[str] = None,
        ttl_seconds: float = 300.0
    ):
        """Initialize file lock.
        
        Args:
            resource_id: Resource to lock (e.g., "memory_store")
            holder_id: Identifier for lock holder (default: process ID)
            lock_dir: Directory for lock files (default: temp dir)
            ttl_seconds: Lock time-to-live (default: 5 minutes)
        """
        self.resource_id = resource_id
        self.holder_id = holder_id or f"process-{os.getpid()}"
        self.ttl_seconds = ttl_seconds
        self.lock_dir = Path(lock_dir or tempfile.gettempdir()) / "s_tier_locks"
        self.lock_dir.mkdir(parents=True, exist_ok=True)
        self.lock_file = self._get_lock_file_path()
        self._lock_info: Optional[LockInfo] = None
        self._local_lock = ThreadLock()
    
    def _get_lock_file_path(self) -> Path:
        """Get path for lock file."""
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
            if self._try_create_lock_file():
                return True
            
            elapsed = time.time() - start_time
            if elapsed > timeout_seconds:
                raise LockTimeoutError(
                    f"Failed to acquire lock '{self.resource_id}' after {timeout_seconds}s",
                    resource_id=self.resource_id,
                    timeout=timeout_seconds
                )
            
            time.sleep(0.1)
    
    def _try_create_lock_file(self) -> bool:
        """Try to create lock file atomically."""
        with self._local_lock:
            if self._lock_info is not None:
                raise LockAlreadyAcquiredError(
                    f"Lock already held by this process",
                    resource_id=self.resource_id
                )
            
            try:
                # Check if existing lock is expired
                if self.lock_file.exists():
                    if self._is_existing_lock_expired():
                        self.lock_file.unlink()
                    else:
                        return False
                
                # Create lock file atomically
                fd = os.open(str(self.lock_file), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                
                now = datetime.now()
                expires_at = now + timedelta(seconds=self.ttl_seconds)
                
                lock_data = {
                    "holder_id": self.holder_id,
                    "acquired_at": now.isoformat(),
                    "expires_at": expires_at.isoformat()
                }
                
                os.write(fd, str(lock_data).encode())
                os.close(fd)
                
                self._lock_info = LockInfo(
                    lock_id=self.resource_id,
                    resource_id=self.resource_id,
                    acquired_at=now,
                    expires_at=expires_at,
                    holder_id=self.holder_id
                )
                
                logger.debug(f"Acquired lock: {self.resource_id} by {self.holder_id}")
                return True
                
            except FileExistsError:
                return False
            except Exception as e:
                logger.error(f"Error creating lock file: {e}")
                return False
    
    def _is_existing_lock_expired(self) -> bool:
        """Check if existing lock file has expired."""
        try:
            mtime = self.lock_file.stat().st_mtime
            age_seconds = time.time() - mtime
            return age_seconds > self.ttl_seconds
        except Exception:
            return True
    
    def release(self) -> bool:
        """Release the lock.
        
        Returns:
            True if lock was released, False if not held
        """
        with self._local_lock:
            if self._lock_info is None:
                return False
            
            try:
                if self.lock_file.exists():
                    self.lock_file.unlink()
                logger.debug(f"Released lock: {self.resource_id} by {self.holder_id}")
            except Exception as e:
                logger.error(f"Error releasing lock: {e}")
            finally:
                self._lock_info = None
            
            return True
    
    def is_held(self) -> bool:
        """Check if lock is currently held by this process."""
        with self._local_lock:
            return self._lock_info is not None
    
    def get_info(self) -> Optional[LockInfo]:
        """Get information about the lock."""
        with self._local_lock:
            return self._lock_info

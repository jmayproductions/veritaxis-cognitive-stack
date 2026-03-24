"""
LLM Framework Synchronization Utilities
========================================

Thread-safe utilities for concurrent access protection.
"""

import threading
from typing import Callable, TypeVar, Any
from functools import wraps
import sys
from pathlib import Path

# Import exceptions directly without going through package
_core_path = Path(__file__).parent
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))
from exceptions import LockAcquisitionError

F = TypeVar('F', bound=Callable[..., Any])


class SynchronizedDict(dict):
    """Thread-safe dictionary wrapper."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lock = threading.RLock()
    
    def __setitem__(self, key: Any, value: Any) -> None:
        with self._lock:
            super().__setitem__(key, value)
    
    def __getitem__(self, key: Any) -> Any:
        with self._lock:
            return super().__getitem__(key)
    
    def __delitem__(self, key: Any) -> None:
        with self._lock:
            super().__delitem__(key)
    
    def get(self, key: Any, default: Any = None) -> Any:
        with self._lock:
            return super().get(key, default)
    
    def pop(self, key: Any, *args) -> Any:
        with self._lock:
            return super().pop(key, *args)
    
    def update(self, *args, **kwargs) -> None:
        with self._lock:
            super().update(*args, **kwargs)
    
    def clear(self) -> None:
        with self._lock:
            super().clear()
    
    def items(self):
        with self._lock:
            return list(super().items())
    
    def keys(self):
        with self._lock:
            return list(super().keys())
    
    def values(self):
        with self._lock:
            return list(super().values())


class SynchronizedList(list):
    """Thread-safe list wrapper."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lock = threading.RLock()
    
    def append(self, item: Any) -> None:
        with self._lock:
            super().append(item)
    
    def extend(self, iterable) -> None:
        with self._lock:
            super().extend(iterable)
    
    def insert(self, index: int, item: Any) -> None:
        with self._lock:
            super().insert(index, item)
    
    def remove(self, item: Any) -> None:
        with self._lock:
            super().remove(item)
    
    def pop(self, index: int = -1) -> Any:
        with self._lock:
            return super().pop(index)
    
    def clear(self) -> None:
        with self._lock:
            super().clear()
    
    def __getitem__(self, index):
        with self._lock:
            return super().__getitem__(index)
    
    def __setitem__(self, index, value):
        with self._lock:
            super().__setitem__(index, value)
    
    def __len__(self) -> int:
        with self._lock:
            return super().__len__()
    
    def __iter__(self):
        with self._lock:
            return iter(list(super().__iter__()))
    
    def __contains__(self, item) -> bool:
        with self._lock:
            return super().__contains__(item)


def synchronized(func: F) -> F:
    """
    Decorator to make a method thread-safe.
    
    Usage:
        class MyClass:
            def __init__(self):
                self._lock = threading.RLock()
            
            @synchronized
            def my_method(self):
                # This method is now thread-safe
                pass
    
    The method must have access to self._lock.
    """
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        if not hasattr(self, '_lock'):
            raise AttributeError(
                f"Object must have _lock attribute to use @synchronized decorator. "
                f"Add: self._lock = threading.RLock()"
            )
        
        with self._lock:
            return func(self, *args, **kwargs)
    
    return wrapper


class RWLock:
    """
    Reader-Writer Lock for allowing multiple concurrent readers
    but exclusive write access.
    """
    
    def __init__(self):
        self._read_ready = threading.Condition(threading.RLock())
        self._readers = 0
        self._writers = 0
        self._write_waiters = 0
    
    def acquire_read(self):
        """Acquire read lock."""
        self._read_ready.acquire()
        try:
            while self._writers > 0 or self._write_waiters > 0:
                self._read_ready.wait()
            self._readers += 1
        finally:
            self._read_ready.release()
    
    def release_read(self):
        """Release read lock."""
        self._read_ready.acquire()
        try:
            self._readers -= 1
            if self._readers == 0:
                self._read_ready.notifyAll()
        finally:
            self._read_ready.release()
    
    def acquire_write(self):
        """Acquire write lock."""
        self._read_ready.acquire()
        try:
            self._write_waiters += 1
            try:
                while self._readers > 0 or self._writers > 0:
                    self._read_ready.wait()
            finally:
                self._write_waiters -= 1
            self._writers += 1
        finally:
            self._read_ready.release()
    
    def release_write(self):
        """Release write lock."""
        self._read_ready.acquire()
        try:
            self._writers -= 1
            self._read_ready.notifyAll()
        finally:
            self._read_ready.release()
    
    def read_lock(self):
        """Context manager for read lock."""
        return ReadLockContext(self)
    
    def write_lock(self):
        """Context manager for write lock."""
        return WriteLockContext(self)
    
    # Shortcuts for convenience
    def read(self):
        """Shortcut for read_lock()."""
        return self.read_lock()
    
    def write(self):
        """Shortcut for write_lock()."""
        return self.write_lock()


class ReadLockContext:
    """Context manager for read lock."""
    
    def __init__(self, lock: RWLock):
        self.lock = lock
    
    def __enter__(self):
        self.lock.acquire_read()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.lock.release_read()


class WriteLockContext:
    """Context manager for write lock."""
    
    def __init__(self, lock: RWLock):
        self.lock = lock
    
    def __enter__(self):
        self.lock.acquire_write()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.lock.release_write()

"""
Thread Synchronization Utilities
=================================

Thread-safe data structures and decorators for mayskull.core.

Provides:
- SynchronizedDict: Thread-safe dictionary
- SynchronizedList: Thread-safe list
- @synchronized: Method decorator for thread safety
- Read-Write locks for optimized concurrent access

Integration: Ported from llm_framework, enhanced with type safety.
"""

import threading
from typing import Callable, TypeVar, Any, Generic, Iterator, Dict, List
from functools import wraps

F = TypeVar('F', bound=Callable[..., Any])
K = TypeVar('K')
V = TypeVar('V')
T = TypeVar('T')


class SynchronizedDict(Dict[K, V], Generic[K, V]):
    """Thread-safe dictionary wrapper with RLock protection.
    
    Example:
        ```python
        cache = SynchronizedDict[str, Any]()
        cache["key"] = "value"  # Thread-safe
        value = cache.get("key")  # Thread-safe
        ```
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lock = threading.RLock()
    
    def __setitem__(self, key: K, value: V) -> None:
        with self._lock:
            super().__setitem__(key, value)
    
    def __getitem__(self, key: K) -> V:
        with self._lock:
            return super().__getitem__(key)
    
    def __delitem__(self, key: K) -> None:
        with self._lock:
            super().__delitem__(key)
    
    def get(self, key: K, default: Any = None) -> Any:
        with self._lock:
            return super().get(key, default)
    
    def pop(self, key: K, *args) -> Any:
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
    
    def __iter__(self) -> Iterator[K]:
        with self._lock:
            return iter(list(super().keys()))
    
    def __len__(self) -> int:
        with self._lock:
            return super().__len__()


class SynchronizedList(List[T], Generic[T]):
    """Thread-safe list wrapper with RLock protection.
    
    Example:
        ```python
        queue = SynchronizedList[str]()
        queue.append("item")  # Thread-safe
        item = queue.pop()  # Thread-safe
        ```
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lock = threading.RLock()
    
    def append(self, item: T) -> None:
        with self._lock:
            super().append(item)
    
    def extend(self, iterable) -> None:
        with self._lock:
            super().extend(iterable)
    
    def insert(self, index: int, item: T) -> None:
        with self._lock:
            super().insert(index, item)
    
    def remove(self, item: T) -> None:
        with self._lock:
            super().remove(item)
    
    def pop(self, index: int = -1) -> T:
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


class ReadWriteLock:
    """Read-Write lock for optimized concurrent access.
    
    Allows multiple readers or a single writer.
    
    Example:
        ```python
        rw_lock = ReadWriteLock()
        
        # Multiple readers can acquire simultaneously
        with rw_lock.read_lock():
            value = shared_data
        
        # Only one writer at a time
        with rw_lock.write_lock():
            shared_data = new_value
        ```
    """
    
    def __init__(self):
        self._readers = 0
        self._writers = 0
        self._read_ready = threading.Condition(threading.RLock())
        self._write_ready = threading.Condition(threading.RLock())
    
    def acquire_read(self):
        """Acquire read lock."""
        with self._read_ready:
            while self._writers > 0:
                self._read_ready.wait()
            self._readers += 1
    
    def release_read(self):
        """Release read lock."""
        with self._read_ready:
            self._readers -= 1
            if self._readers == 0:
                self._write_ready.notify_all()
    
    def acquire_write(self):
        """Acquire write lock."""
        with self._write_ready:
            while self._writers > 0 or self._readers > 0:
                self._write_ready.wait()
            self._writers += 1
    
    def release_write(self):
        """Release write lock."""
        with self._write_ready:
            self._writers -= 1
            self._write_ready.notify_all()
            self._read_ready.notify_all()
    
    def read_lock(self):
        """Context manager for read lock."""
        return _ReadLock(self)
    
    def write_lock(self):
        """Context manager for write lock."""
        return _WriteLock(self)


class _ReadLock:
    """Read lock context manager."""
    def __init__(self, rw_lock: ReadWriteLock):
        self.rw_lock = rw_lock
    
    def __enter__(self):
        self.rw_lock.acquire_read()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.rw_lock.release_read()


class _WriteLock:
    """Write lock context manager."""
    def __init__(self, rw_lock: ReadWriteLock):
        self.rw_lock = rw_lock
    
    def __enter__(self):
        self.rw_lock.acquire_write()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.rw_lock.release_write()


def synchronized(func: F) -> F:
    """Decorator to make a method thread-safe.
    
    Requires the class to have a `_lock` attribute (RLock or Lock).
    
    Example:
        ```python
        class MyClass:
            def __init__(self):
                self._lock = threading.RLock()
            
            @synchronized
            def my_method(self):
                # This method is now thread-safe
                pass
        ```
    
    Args:
        func: Method to wrap
    
    Returns:
        Thread-safe wrapped method
    
    Raises:
        AttributeError: If object doesn't have _lock attribute
    """
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        if not hasattr(self, '_lock'):
            raise AttributeError(
                f"Class {self.__class__.__name__} must have _lock attribute "
                f"to use @synchronized decorator. "
                f"Add: self._lock = threading.RLock() in __init__"
            )
        
        with self._lock:
            return func(self, *args, **kwargs)
    
    return wrapper


__all__ = [
    'SynchronizedDict',
    'SynchronizedList',
    'ReadWriteLock',
    'synchronized',
]

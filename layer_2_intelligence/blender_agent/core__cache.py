"""
CacheManager - Intelligent Caching System
==========================================

Asset caching, script result memoization, and performance optimization.
"""

import hashlib
import json
import pickle
import time
from pathlib import Path
from typing import Any, Dict, Optional, Callable
from functools import wraps
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class CacheEntry:
    """Cache entry with metadata"""
    key: str
    value: Any
    timestamp: float
    hits: int = 0
    size_bytes: int = 0
    ttl: Optional[float] = None  # Time to live in seconds
    
    def is_expired(self) -> bool:
        """Check if entry is expired"""
        if self.ttl is None:
            return False
        return (time.time() - self.timestamp) > self.ttl
    
    def is_valid(self) -> bool:
        """Check if entry is still valid"""
        return not self.is_expired()


class CacheManager:
    """
    Multi-tier caching system for Blender operations.
    
    Features:
    - Memory cache for fast access
    - Disk cache for large assets
    - TTL-based expiration
    - LRU eviction
    - Cache statistics
    - Automatic cleanup
    """
    
    def __init__(
        self,
        cache_dir: Optional[Path] = None,
        max_memory_size: int = 100 * 1024 * 1024,  # 100MB
        max_disk_size: int = 1024 * 1024 * 1024,    # 1GB
        default_ttl: Optional[float] = None
    ):
        self.cache_dir = Path(cache_dir) if cache_dir else Path.cwd() / ".cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.max_memory_size = max_memory_size
        self.max_disk_size = max_disk_size
        self.default_ttl = default_ttl
        
        # Memory cache
        self.memory_cache: Dict[str, CacheEntry] = {}
        self.current_memory_size = 0
        
        # Statistics
        self.hits = 0
        self.misses = 0
        self.evictions = 0
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        # Check memory cache
        if key in self.memory_cache:
            entry = self.memory_cache[key]
            if entry.is_valid():
                entry.hits += 1
                self.hits += 1
                return entry.value
            else:
                # Expired - remove
                self._evict_memory(key)
        
        # Check disk cache
        disk_value = self._get_from_disk(key)
        if disk_value is not None:
            self.hits += 1
            # Promote to memory cache
            self.set(key, disk_value, ttl=self.default_ttl)
            return disk_value
        
        self.misses += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[float] = None):
        """Set value in cache"""
        # Estimate size
        try:
            size = len(pickle.dumps(value))
        except:
            size = 1024  # Default 1KB if can't estimate
        
        # Create entry
        entry = CacheEntry(
            key=key,
            value=value,
            timestamp=time.time(),
            size_bytes=size,
            ttl=ttl or self.default_ttl
        )
        
        # Store in memory if small enough
        if size < self.max_memory_size // 10:  # Don't let single item use >10% of cache
            self._set_in_memory(key, entry)
        
        # Always persist to disk for larger items
        if size > 1024:  # >1KB
            self._set_on_disk(key, value, ttl)
    
    def delete(self, key: str):
        """Delete from cache"""
        if key in self.memory_cache:
            self._evict_memory(key)
        
        disk_path = self._get_disk_path(key)
        if disk_path.exists():
            disk_path.unlink()
    
    def clear(self):
        """Clear all caches"""
        self.memory_cache.clear()
        self.current_memory_size = 0
        
        # Clear disk cache
        for file in self.cache_dir.glob("*.cache"):
            file.unlink()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': hit_rate,
            'evictions': self.evictions,
            'memory_entries': len(self.memory_cache),
            'memory_size_mb': self.current_memory_size / (1024 * 1024),
            'memory_utilization': (self.current_memory_size / self.max_memory_size * 100)
        }
    
    def _set_in_memory(self, key: str, entry: CacheEntry):
        """Set value in memory cache"""
        # Evict if needed
        while (self.current_memory_size + entry.size_bytes > self.max_memory_size and 
               len(self.memory_cache) > 0):
            self._evict_lru()
        
        # Store
        if key in self.memory_cache:
            old_entry = self.memory_cache[key]
            self.current_memory_size -= old_entry.size_bytes
        
        self.memory_cache[key] = entry
        self.current_memory_size += entry.size_bytes
    
    def _evict_memory(self, key: str):
        """Evict entry from memory"""
        if key in self.memory_cache:
            entry = self.memory_cache[key]
            self.current_memory_size -= entry.size_bytes
            del self.memory_cache[key]
            self.evictions += 1
    
    def _evict_lru(self):
        """Evict least recently used entry"""
        if not self.memory_cache:
            return
        
        # Find LRU (lowest timestamp and hits)
        lru_key = min(
            self.memory_cache.keys(),
            key=lambda k: (self.memory_cache[k].hits, self.memory_cache[k].timestamp)
        )
        self._evict_memory(lru_key)
    
    def _get_disk_path(self, key: str) -> Path:
        """Get disk cache path for key"""
        key_hash = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.cache"
    
    def _set_on_disk(self, key: str, value: Any, ttl: Optional[float]):
        """Set value on disk"""
        path = self._get_disk_path(key)
        
        cache_data = {
            'value': value,
            'timestamp': time.time(),
            'ttl': ttl
        }
        
        try:
            with open(path, 'wb') as f:
                pickle.dump(cache_data, f)
        except Exception:
            pass  # Silent fail
    
    def _get_from_disk(self, key: str) -> Optional[Any]:
        """Get value from disk"""
        path = self._get_disk_path(key)
        
        if not path.exists():
            return None
        
        try:
            with open(path, 'rb') as f:
                cache_data = pickle.load(f)
            
            # Check expiration
            ttl = cache_data.get('ttl')
            if ttl is not None:
                age = time.time() - cache_data['timestamp']
                if age > ttl:
                    path.unlink()
                    return None
            
            return cache_data['value']
        except Exception:
            return None
    
    def cleanup(self):
        """Cleanup expired cache entries"""
        # Memory cache
        expired_keys = [k for k, v in self.memory_cache.items() if not v.is_valid()]
        for key in expired_keys:
            self._evict_memory(key)
        
        # Disk cache
        for cache_file in self.cache_dir.glob("*.cache"):
            try:
                with open(cache_file, 'rb') as f:
                    cache_data = pickle.load(f)
                
                ttl = cache_data.get('ttl')
                if ttl is not None:
                    age = time.time() - cache_data['timestamp']
                    if age > ttl:
                        cache_file.unlink()
            except:
                pass


def cached(ttl: Optional[float] = None, key_func: Optional[Callable] = None):
    """
    Decorator for caching function results.
    
    Args:
        ttl: Time to live in seconds
        key_func: Function to generate cache key from args
    """
    def decorator(func):
        cache = CacheManager()
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            if key_func:
                cache_key = key_func(*args, **kwargs)
            else:
                cache_key = f"{func.__name__}:{hash((args, tuple(sorted(kwargs.items()))))}"
            
            # Check cache
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # Compute and cache
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl=ttl)
            return result
        
        wrapper.cache = cache
        wrapper.clear_cache = lambda: cache.clear()
        return wrapper
    
    return decorator


__all__ = ['CacheManager', 'CacheEntry', 'cached']

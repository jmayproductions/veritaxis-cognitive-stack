"""
Cache Backend Implementations

Provides different storage backends for semantic cache:
- MemoryCacheBackend: In-memory storage (fast, not persistent)
- RedisCacheBackend: Redis storage (fast, distributed, persistent)
- DiskCacheBackend: Disk storage (slow, persistent, unlimited size)
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import pickle
import json
from pathlib import Path
from dataclasses import asdict
from datetime import datetime


class CacheBackend(ABC):
    """Abstract base class for cache backends"""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Get entry by key"""
        pass
    
    @abstractmethod
    def put(self, key: str, value: Dict[str, Any]):
        """Store entry"""
        pass
    
    @abstractmethod
    def delete(self, key: str):
        """Delete entry"""
        pass
    
    @abstractmethod
    def clear(self):
        """Clear all entries"""
        pass
    
    @abstractmethod
    def size(self) -> int:
        """Get number of entries"""
        pass
    
    @abstractmethod
    def keys(self) -> List[str]:
        """Get all keys"""
        pass


class MemoryCacheBackend(CacheBackend):
    """
    In-memory cache backend using Python dict.
    
    Pros:
    - Fastest access (sub-microsecond)
    - No dependencies
    - Simple
    
    Cons:
    - Not persistent (lost on restart)
    - Limited by RAM
    - Not shared across processes
    """
    
    def __init__(self):
        self.storage: Dict[str, Dict[str, Any]] = {}
    
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Get entry from memory"""
        return self.storage.get(key)
    
    def put(self, key: str, value: Dict[str, Any]):
        """Store entry in memory"""
        self.storage[key] = value
    
    def delete(self, key: str):
        """Delete entry from memory"""
        if key in self.storage:
            del self.storage[key]
    
    def clear(self):
        """Clear all entries"""
        self.storage.clear()
    
    def size(self) -> int:
        """Get number of entries"""
        return len(self.storage)
    
    def keys(self) -> List[str]:
        """Get all keys"""
        return list(self.storage.keys())


class RedisCacheBackend(CacheBackend):
    """
    Redis cache backend.
    
    Pros:
    - Fast (sub-millisecond)
    - Persistent
    - Distributed (shared across processes/servers)
    - Built-in TTL support
    - Atomic operations
    
    Cons:
    - Requires Redis server
    - Network latency
    - Memory limited by Redis configuration
    
    Note: Requires redis-py package
    """
    
    def __init__(
        self,
        host: str = 'localhost',
        port: int = 6379,
        db: int = 0,
        password: Optional[str] = None,
        prefix: str = 'semantic_cache:'
    ):
        """
        Initialize Redis backend.
        
        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            password: Redis password
            prefix: Key prefix for namespacing
        """
        self.prefix = prefix
        
        try:
            import redis
            self.redis = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password,
                decode_responses=False  # We'll handle encoding
            )
            # Test connection
            self.redis.ping()
        except ImportError:
            raise ImportError("redis package required for RedisCacheBackend. Install with: pip install redis")
        except Exception as e:
            raise ConnectionError(f"Failed to connect to Redis: {e}")
    
    def _make_key(self, key: str) -> str:
        """Add prefix to key"""
        return f"{self.prefix}{key}"
    
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Get entry from Redis"""
        data = self.redis.get(self._make_key(key))
        if data is None:
            return None
        return pickle.loads(data)
    
    def put(self, key: str, value: Dict[str, Any], ttl: Optional[int] = None):
        """
        Store entry in Redis.
        
        Args:
            key: Cache key
            value: Entry data
            ttl: Time-to-live in seconds
        """
        data = pickle.dumps(value)
        if ttl:
            self.redis.setex(self._make_key(key), ttl, data)
        else:
            self.redis.set(self._make_key(key), data)
    
    def delete(self, key: str):
        """Delete entry from Redis"""
        self.redis.delete(self._make_key(key))
    
    def clear(self):
        """Clear all entries with our prefix"""
        pattern = f"{self.prefix}*"
        keys = self.redis.keys(pattern)
        if keys:
            self.redis.delete(*keys)
    
    def size(self) -> int:
        """Get number of entries"""
        pattern = f"{self.prefix}*"
        return len(self.redis.keys(pattern))
    
    def keys(self) -> List[str]:
        """Get all keys (without prefix)"""
        pattern = f"{self.prefix}*"
        redis_keys = self.redis.keys(pattern)
        prefix_len = len(self.prefix)
        return [key.decode()[prefix_len:] for key in redis_keys]


class DiskCacheBackend(CacheBackend):
    """
    Disk-based cache backend using JSON files.
    
    Pros:
    - Persistent across restarts
    - Unlimited size (limited by disk)
    - No dependencies
    - Good for cold storage
    
    Cons:
    - Slow (milliseconds to seconds)
    - File I/O overhead
    - Not suitable for high-frequency access
    """
    
    def __init__(self, cache_dir: str = './cache'):
        """
        Initialize disk backend.
        
        Args:
            cache_dir: Directory to store cache files
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_path(self, key: str) -> Path:
        """Get file path for key"""
        return self.cache_dir / f"{key}.json"
    
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Get entry from disk"""
        path = self._get_path(key)
        if not path.exists():
            return None
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    
    def put(self, key: str, value: Dict[str, Any]):
        """Store entry on disk"""
        path = self._get_path(key)
        
        # Convert non-JSON-serializable types
        serializable_value = self._make_serializable(value)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(serializable_value, f, indent=2)
    
    def _make_serializable(self, obj: Any) -> Any:
        """Convert object to JSON-serializable format"""
        if isinstance(obj, dict):
            return {k: self._make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._make_serializable(v) for v in obj]
        elif isinstance(obj, datetime):
            return obj.isoformat()
        elif hasattr(obj, '__dict__'):
            return self._make_serializable(obj.__dict__)
        else:
            return obj
    
    def delete(self, key: str):
        """Delete entry from disk"""
        path = self._get_path(key)
        if path.exists():
            path.unlink()
    
    def clear(self):
        """Clear all cache files"""
        for file in self.cache_dir.glob("*.json"):
            file.unlink()
    
    def size(self) -> int:
        """Get number of cache files"""
        return len(list(self.cache_dir.glob("*.json")))
    
    def keys(self) -> List[str]:
        """Get all cache keys"""
        return [f.stem for f in self.cache_dir.glob("*.json")]


class HybridCacheBackend(CacheBackend):
    """
    Hybrid backend combining memory (L1) and persistent storage (L2).
    
    Strategy:
    - L1 (Memory): Hot cache for frequently accessed entries
    - L2 (Redis/Disk): Cold storage for all entries
    
    Benefits:
    - Fast access for hot data
    - Persistent storage for all data
    - Automatic promotion of hot entries to L1
    """
    
    def __init__(
        self,
        l1_backend: Optional[CacheBackend] = None,
        l2_backend: Optional[CacheBackend] = None,
        l1_max_size: int = 1000
    ):
        """
        Initialize hybrid backend.
        
        Args:
            l1_backend: Fast cache (default: memory)
            l2_backend: Persistent cache (default: disk)
            l1_max_size: Maximum L1 cache size
        """
        self.l1 = l1_backend or MemoryCacheBackend()
        self.l2 = l2_backend or DiskCacheBackend()
        self.l1_max_size = l1_max_size
        self.l1_access_count: Dict[str, int] = {}
    
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Get from L1, fallback to L2"""
        # Try L1 first
        value = self.l1.get(key)
        if value is not None:
            self.l1_access_count[key] = self.l1_access_count.get(key, 0) + 1
            return value
        
        # Try L2
        value = self.l2.get(key)
        if value is not None:
            # Promote to L1 if space available
            if self.l1.size() < self.l1_max_size:
                self.l1.put(key, value)
                self.l1_access_count[key] = 1
        
        return value
    
    def put(self, key: str, value: Dict[str, Any]):
        """Store in both L1 and L2"""
        # Always store in L2 (persistent)
        self.l2.put(key, value)
        
        # Store in L1 if space available
        if self.l1.size() < self.l1_max_size:
            self.l1.put(key, value)
            self.l1_access_count[key] = 0
        else:
            # Evict least accessed from L1
            if self.l1_access_count:
                least_accessed = min(self.l1_access_count.items(), key=lambda x: x[1])
                self.l1.delete(least_accessed[0])
                del self.l1_access_count[least_accessed[0]]
                
                # Add new entry
                self.l1.put(key, value)
                self.l1_access_count[key] = 0
    
    def delete(self, key: str):
        """Delete from both L1 and L2"""
        self.l1.delete(key)
        self.l2.delete(key)
        if key in self.l1_access_count:
            del self.l1_access_count[key]
    
    def clear(self):
        """Clear both L1 and L2"""
        self.l1.clear()
        self.l2.clear()
        self.l1_access_count.clear()
    
    def size(self) -> int:
        """Get total size (L2)"""
        return self.l2.size()
    
    def keys(self) -> List[str]:
        """Get all keys from L2"""
        return self.l2.keys()

"""
Cache Plugin Base Class

Base class for caching plugins (e.g., Redis, Memcached, in-memory).
"""

from typing import Any, Dict, List, Optional
from abc import abstractmethod
import logging

from .base import Plugin
from .types import PluginType, CachePluginProtocol

logger = logging.getLogger(__name__)


class CachePlugin(Plugin, CachePluginProtocol):
    """Base class for cache plugins.
    
    Cache plugins provide key-value storage for:
    - LLM response caching
    - Semantic cache (embedding-based)
    - Session state
    - Intermediate results
    
    Subclasses must implement:
    - get(): Retrieve cached value
    - set(): Store value in cache
    - delete(): Remove value from cache
    - clear(): Clear all cached values
    """
    
    def __init__(self, manifest: Optional[Any] = None, config: Optional[Dict[str, Any]] = None):
        """Initialize cache plugin.
        
        Args:
            manifest: Plugin manifest (can be None for testing)
            config: Plugin configuration dict
        """
        if manifest is None:
            from .base import PluginManifest, PluginType as PT
            manifest = PluginManifest(
                name="test-cache",
                version="1.0.0",
                author="test",
                description="Test cache plugin",
                type=PT.CACHE,
                entry_point="test:TestCache"
            )
        config = config or {}
        super().__init__(manifest, config)
        self._plugin_type = PluginType.CACHE
        
        # Cache-specific config
        self.default_ttl: Optional[int] = None
        self.max_size: Optional[int] = None
        self.eviction_policy: str = "lru"
        self.namespace: str = "default"
        
    def validate_config(self) -> None:
        """Validate cache configuration.
        
        Raises:
            PluginConfigError: If configuration is invalid
        """
        super().validate_config()
        
        # Extract cache config
        cache_config = self.config.get('cache', {})
        
        # Default TTL (time-to-live)
        ttl = cache_config.get('default_ttl')
        if ttl is not None:
            if not isinstance(ttl, int) or ttl <= 0:
                raise ValueError(f"default_ttl must be positive integer, got: {ttl}")
        self.default_ttl = ttl
        
        # Max size
        max_size = cache_config.get('max_size')
        if max_size is not None:
            if not isinstance(max_size, int) or max_size <= 0:
                raise ValueError(f"max_size must be positive integer, got: {max_size}")
        self.max_size = max_size
        
        # Eviction policy
        eviction_policy = cache_config.get('eviction_policy', 'lru')
        valid_policies = ['lru', 'lfu', 'fifo', 'random']
        if eviction_policy not in valid_policies:
            raise ValueError(
                f"eviction_policy must be one of {valid_policies}, got: {eviction_policy}"
            )
        self.eviction_policy = eviction_policy
        
        # Namespace
        self.namespace = cache_config.get('namespace', 'default')
        
        logger.debug(
            f"Cache config validated: ttl={self.default_ttl}s, "
            f"max_size={self.max_size}, policy={self.eviction_policy}, "
            f"namespace={self.namespace}"
        )
    
    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """Get value from cache.
        
        Args:
            key: Cache key
            default: Default value if key not found
            
        Returns:
            Cached value or default
            
        Raises:
            PluginError: If cache access fails
        """
        pass
    
    @abstractmethod
    def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> None:
        """Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (uses default_ttl if None)
            
        Raises:
            PluginError: If cache access fails
        """
        pass
    
    @abstractmethod
    def delete(self, key: str) -> bool:
        """Delete value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if key was deleted, False if key didn't exist
            
        Raises:
            PluginError: If cache access fails
        """
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Clear all cached values in this namespace.
        
        Raises:
            PluginError: If cache access fails
        """
        pass
    
    def exists(self, key: str) -> bool:
        """Check if key exists in cache.
        
        Optional method for key existence checks.
        
        Args:
            key: Cache key
            
        Returns:
            True if key exists
        """
        return self.get(key) is not None
    
    def get_many(self, keys: List[str]) -> Dict[str, Any]:
        """Get multiple values from cache.
        
        Optional method for batch retrieval.
        
        Args:
            keys: List of cache keys
            
        Returns:
            Dict mapping keys to values (missing keys omitted)
        """
        result = {}
        for key in keys:
            value = self.get(key)
            if value is not None:
                result[key] = value
        return result
    
    def set_many(
        self,
        items: Dict[str, Any],
        ttl: Optional[int] = None
    ) -> None:
        """Set multiple values in cache.
        
        Optional method for batch storage.
        
        Args:
            items: Dict mapping keys to values
            ttl: Time-to-live in seconds
        """
        for key, value in items.items():
            self.set(key, value, ttl)
    
    def delete_many(self, keys: List[str]) -> int:
        """Delete multiple values from cache.
        
        Optional method for batch deletion.
        
        Args:
            keys: List of cache keys
            
        Returns:
            Number of keys deleted
        """
        count = 0
        for key in keys:
            if self.delete(key):
                count += 1
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics.
        
        Optional method for monitoring.
        
        Returns:
            Dict with cache stats (hits, misses, size, etc.)
        """
        return {
            "namespace": self.namespace,
            "policy": self.eviction_policy,
            "max_size": self.max_size,
        }
    
    def _make_key(self, key: str) -> str:
        """Create namespaced cache key.
        
        Args:
            key: Original key
            
        Returns:
            Namespaced key
        """
        return f"{self.namespace}:{key}"

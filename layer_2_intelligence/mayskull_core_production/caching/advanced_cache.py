"""
MaySkull Caching - Advanced Cache Layers
Multi-tier caching with Redis, semantic caching, and TTL management.
"""

import time
import hashlib
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class CacheLayer(str, Enum):
    """Cache layer types"""
    MEMORY = "memory"
    REDIS = "redis"
    SEMANTIC = "semantic"


@dataclass
class CacheEntry:
    """Cache entry with metadata"""
    key: str
    value: Any
    created_at: float
    ttl_seconds: int
    access_count: int = 0
    last_accessed: Optional[float] = None
    layer: CacheLayer = CacheLayer.MEMORY
    
    @property
    def is_expired(self) -> bool:
        """Check if entry has expired"""
        if self.ttl_seconds <= 0:
            return False  # No expiration
        return (time.time() - self.created_at) > self.ttl_seconds
    
    @property
    def age_seconds(self) -> float:
        """Get age of entry in seconds"""
        return time.time() - self.created_at


class AdvancedCacheManager:
    """
    Multi-tier cache manager.
    
    Features:
    - L1: In-memory cache (fastest)
    - L2: Redis cache (distributed)
    - L3: Semantic cache (fuzzy matching)
    - TTL management
    - LRU eviction
    - Cache warming
    - Hit/miss tracking
    """
    
    def __init__(
        self,
        memory_max_size: int = 1000,
        default_ttl: int = 300,  # 5 minutes
        enable_redis: bool = False,
        enable_semantic: bool = False
    ):
        self.memory_max_size = memory_max_size
        self.default_ttl = default_ttl
        self.enable_redis = enable_redis
        self.enable_semantic = enable_semantic
        
        # L1: Memory cache
        self.memory_cache: Dict[str, CacheEntry] = {}
        
        # L2: Redis cache (placeholder)
        self.redis_client = None
        if enable_redis:
            # In production: redis.Redis(host='localhost', port=6379)
            pass
        
        # L3: Semantic cache
        self.semantic_cache: Dict[str, List[CacheEntry]] = {}
        
        # Statistics
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'writes': 0
        }
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache (L1 -> L2 -> L3).
        
        Args:
            key: Cache key
        
        Returns:
            Cached value or None
        """
        # Try L1: Memory cache
        if key in self.memory_cache:
            entry = self.memory_cache[key]
            
            if entry.is_expired:
                del self.memory_cache[key]
                logger.debug(f"Cache expired: {key}")
            else:
                entry.access_count += 1
                entry.last_accessed = time.time()
                self.stats['hits'] += 1
                logger.debug(f"Cache hit (L1): {key}")
                return entry.value
        
        # Try L2: Redis cache
        if self.enable_redis and self.redis_client:
            try:
                # value = self.redis_client.get(key)
                # if value:
                #     # Promote to L1
                #     self.set(key, value, ttl=self.default_ttl, layer=CacheLayer.MEMORY)
                #     self.stats['hits'] += 1
                #     logger.debug(f"Cache hit (L2): {key}")
                #     return value
                pass
            except Exception as e:
                logger.warning(f"Redis get failed: {e}")
        
        # Try L3: Semantic cache (fuzzy match)
        if self.enable_semantic:
            semantic_result = self._semantic_lookup(key)
            if semantic_result:
                self.stats['hits'] += 1
                logger.debug(f"Cache hit (L3): {key}")
                return semantic_result
        
        self.stats['misses'] += 1
        logger.debug(f"Cache miss: {key}")
        return None
    
    def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
        layer: CacheLayer = CacheLayer.MEMORY
    ):
        """
        Store value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds
            layer: Cache layer to write to
        """
        ttl = ttl or self.default_ttl
        
        if layer == CacheLayer.MEMORY:
            # Check size limit
            if len(self.memory_cache) >= self.memory_max_size:
                self._evict_lru()
            
            self.memory_cache[key] = CacheEntry(
                key=key,
                value=value,
                created_at=time.time(),
                ttl_seconds=ttl,
                layer=CacheLayer.MEMORY
            )
            
            logger.debug(f"Cache write (L1): {key} (TTL={ttl}s)")
        
        elif layer == CacheLayer.REDIS and self.enable_redis and self.redis_client:
            try:
                # self.redis_client.setex(key, ttl, value)
                logger.debug(f"Cache write (L2): {key} (TTL={ttl}s)")
            except Exception as e:
                logger.warning(f"Redis set failed: {e}")
        
        elif layer == CacheLayer.SEMANTIC and self.enable_semantic:
            self._semantic_store(key, value, ttl)
            logger.debug(f"Cache write (L3): {key}")
        
        self.stats['writes'] += 1
    
    def delete(self, key: str):
        """Delete key from all cache layers"""
        # L1
        if key in self.memory_cache:
            del self.memory_cache[key]
        
        # L2
        if self.enable_redis and self.redis_client:
            try:
                # self.redis_client.delete(key)
                pass
            except Exception as e:
                logger.warning(f"Redis delete failed: {e}")
        
        # L3
        if key in self.semantic_cache:
            del self.semantic_cache[key]
        
        logger.debug(f"Cache delete: {key}")
    
    def clear(self):
        """Clear all cache layers"""
        self.memory_cache.clear()
        
        if self.enable_redis and self.redis_client:
            try:
                # self.redis_client.flushdb()
                pass
            except Exception as e:
                logger.warning(f"Redis clear failed: {e}")
        
        self.semantic_cache.clear()
        
        logger.info("Cache cleared")
    
    def _evict_lru(self):
        """Evict least recently used entry"""
        if not self.memory_cache:
            return
        
        # Find LRU entry
        lru_key = min(
            self.memory_cache.keys(),
            key=lambda k: self.memory_cache[k].last_accessed or self.memory_cache[k].created_at
        )
        
        del self.memory_cache[lru_key]
        self.stats['evictions'] += 1
        logger.debug(f"Evicted LRU entry: {lru_key}")
    
    def _semantic_lookup(self, query: str) -> Optional[Any]:
        """
        Semantic cache lookup (fuzzy matching).
        
        Uses embedding similarity to find semantically similar cached queries.
        """
        # Hash query for semantic grouping
        query_hash = hashlib.md5(query.encode()).hexdigest()[:8]
        
        if query_hash in self.semantic_cache:
            entries = self.semantic_cache[query_hash]
            
            # Find best match (in production: use embeddings + cosine similarity)
            for entry in entries:
                if not entry.is_expired:
                    # Simplified: exact match after hashing
                    # In production: similarity threshold > 0.95
                    return entry.value
        
        return None
    
    def _semantic_store(self, query: str, value: Any, ttl: int):
        """Store in semantic cache"""
        query_hash = hashlib.md5(query.encode()).hexdigest()[:8]
        
        entry = CacheEntry(
            key=query,
            value=value,
            created_at=time.time(),
            ttl_seconds=ttl,
            layer=CacheLayer.SEMANTIC
        )
        
        if query_hash not in self.semantic_cache:
            self.semantic_cache[query_hash] = []
        
        self.semantic_cache[query_hash].append(entry)
        
        # Limit semantic cache entries per hash
        if len(self.semantic_cache[query_hash]) > 10:
            self.semantic_cache[query_hash].pop(0)
    
    def warm_cache(self, entries: Dict[str, Any]):
        """Warm cache with predefined entries"""
        logger.info(f"Warming cache with {len(entries)} entries")
        for key, value in entries.items():
            self.set(key, value)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'hit_rate': round(hit_rate, 2),
            'evictions': self.stats['evictions'],
            'writes': self.stats['writes'],
            'memory_entries': len(self.memory_cache),
            'memory_usage': f"{len(self.memory_cache)}/{self.memory_max_size}",
            'semantic_entries': sum(len(v) for v in self.semantic_cache.values())
        }
    
    def cleanup_expired(self):
        """Remove expired entries from memory cache"""
        expired_keys = [
            key for key, entry in self.memory_cache.items()
            if entry.is_expired
        ]
        
        for key in expired_keys:
            del self.memory_cache[key]
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired entries")


# Global cache instance
_global_cache: Optional[AdvancedCacheManager] = None


def get_cache(
    memory_max_size: int = 1000,
    default_ttl: int = 300,
    enable_redis: bool = False,
    enable_semantic: bool = False
) -> AdvancedCacheManager:
    """Get or create global cache manager"""
    global _global_cache
    if _global_cache is None:
        _global_cache = AdvancedCacheManager(
            memory_max_size=memory_max_size,
            default_ttl=default_ttl,
            enable_redis=enable_redis,
            enable_semantic=enable_semantic
        )
    return _global_cache

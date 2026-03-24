"""
Caching Adapter Plugin
======================

Intelligent caching for LLM responses to reduce costs and improve latency.

Features:
- Semantic caching (similar queries)
- Exact match caching
- Redis/Memcached backends
- TTL and eviction policies
- Cache hit/miss analytics
- Cost savings tracking
- Cache warming
- Distributed caching

Requirements:
- redis>=5.0.0
- pymemcache>=4.0.0
- sentence-transformers>=2.2.0 (for semantic caching)
- numpy>=1.24.0

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass, asdict
from enum import Enum
import json
import hashlib
import time
from datetime import datetime, timedelta

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class CacheBackend(Enum):
    """Cache storage backends."""
    MEMORY = "memory"
    REDIS = "redis"
    MEMCACHED = "memcached"


class CacheStrategy(Enum):
    """Caching strategies."""
    EXACT = "exact"  # Exact string match
    SEMANTIC = "semantic"  # Semantic similarity
    HYBRID = "hybrid"  # Both strategies


@dataclass
class CacheEntry:
    """Cache entry with metadata."""
    key: str
    value: Any
    created_at: float
    ttl: int
    hit_count: int = 0
    last_accessed: float = 0.0
    cost_saved: float = 0.0
    embedding: Optional[List[float]] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class CacheStats:
    """Cache statistics."""
    total_requests: int
    cache_hits: int
    cache_misses: int
    hit_rate: float
    total_cost_saved: float
    avg_latency_ms: float
    entries_count: int


class CachingAdapter(Plugin):
    """
    Intelligent caching adapter for LLM responses.
    
    Supports:
    - Exact match caching
    - Semantic similarity caching
    - Multiple backends (Memory, Redis, Memcached)
    - Cost tracking and analytics
    - TTL and eviction policies
    """
    
    metadata = PluginMetadata(
        id="llm_cache",
        name="LLM Cache",
        version="1.0.0",
        description="Intelligent caching for LLM responses with semantic matching",
        category=PluginCategory.CORE,
        tier=PluginTier.PRO,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["cache", "performance", "cost-optimization", "redis", "semantic"],
        documentation_url="https://docs.llm-framework.io/adapters/cache",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize caching adapter."""
        super().__init__()
        self._loaded = False
        self._backend: Optional[CacheBackend] = None
        self._strategy: CacheStrategy = CacheStrategy.EXACT
        
        # Storage
        self._memory_cache: Dict[str, CacheEntry] = {}
        self._redis_client: Optional[Any] = None
        self._memcached_client: Optional[Any] = None
        
        # Semantic caching
        self._embedder: Optional[Any] = None
        self._similarity_threshold: float = 0.95
        
        # Statistics
        self._stats = {
            "total_requests": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "total_cost_saved": 0.0,
            "total_latency_ms": 0.0
        }
        
        # Configuration
        self._default_ttl = 3600  # 1 hour
        self._max_cache_size = 10000
    
    def load(self) -> None:
        """Load caching libraries."""
        if self._loaded:
            logger.info("Caching Adapter already loaded")
            return
        
        logger.info("Loading Caching Adapter...")
        
        # Memory backend is always available
        self._backend = CacheBackend.MEMORY
        logger.info("Memory cache backend available")
        
        # Try to load Redis
        try:
            import redis
            logger.info("Redis backend available")
        except ImportError:
            logger.info("Redis not available (install redis)")
        
        # Try to load Memcached
        try:
            from pymemcache.client.base import Client
            logger.info("Memcached backend available")
        except ImportError:
            logger.info("Memcached not available (install pymemcache)")
        
        # Try to load semantic caching
        try:
            from sentence_transformers import SentenceTransformer
            logger.info("Semantic caching available")
        except ImportError:
            logger.info("Semantic caching not available (install sentence-transformers)")
        
        self._loaded = True
        logger.info("✓ Caching Adapter loaded")
    
    def unload(self) -> None:
        """Unload caching adapter."""
        if not self._loaded:
            return
        
        logger.info("Unloading Caching Adapter...")
        
        # Close connections
        if self._redis_client:
            self._redis_client.close()
        if self._memcached_client:
            self._memcached_client.close()
        
        self._memory_cache.clear()
        self._loaded = False
        logger.info("✓ Caching Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if adapter is healthy."""
        return self._loaded
    
    # ========================================================================
    # BACKEND CONFIGURATION
    # ========================================================================
    
    def configure_redis(
        self,
        host: str = "localhost",
        port: int = 6379,
        db: int = 0,
        password: Optional[str] = None,
        ssl: bool = False
    ) -> None:
        """
        Configure Redis backend.
        
        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            password: Redis password
            ssl: Use SSL connection
        
        Example:
            >>> cache = CachingAdapter()
            >>> cache.configure_redis(host="redis.example.com", password="secret")
        """
        if not self._loaded:
            raise RuntimeError("Caching Adapter not loaded")
        
        try:
            import redis
            
            self._redis_client = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password,
                ssl=ssl,
                decode_responses=False
            )
            
            # Test connection
            self._redis_client.ping()
            
            self._backend = CacheBackend.REDIS
            logger.info(f"✓ Connected to Redis: {host}:{port}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise RuntimeError(f"Redis connection failed: {e}")
    
    def configure_memcached(
        self,
        host: str = "localhost",
        port: int = 11211
    ) -> None:
        """Configure Memcached backend."""
        try:
            from pymemcache.client.base import Client
            
            self._memcached_client = Client((host, port))
            self._memcached_client.stats()  # Test connection
            
            self._backend = CacheBackend.MEMCACHED
            logger.info(f"✓ Connected to Memcached: {host}:{port}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Memcached: {e}")
            raise RuntimeError(f"Memcached connection failed: {e}")
    
    def enable_semantic_caching(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        similarity_threshold: float = 0.95
    ) -> None:
        """
        Enable semantic caching with sentence embeddings.
        
        Args:
            model_name: SentenceTransformer model name
            similarity_threshold: Minimum similarity for cache hit (0-1)
        
        Example:
            >>> cache.enable_semantic_caching(similarity_threshold=0.9)
        """
        try:
            from sentence_transformers import SentenceTransformer
            
            logger.info(f"Loading embedding model: {model_name}")
            self._embedder = SentenceTransformer(model_name)
            self._similarity_threshold = similarity_threshold
            self._strategy = CacheStrategy.SEMANTIC
            
            logger.info(f"✓ Semantic caching enabled (threshold: {similarity_threshold})")
            
        except Exception as e:
            logger.error(f"Failed to enable semantic caching: {e}")
            raise RuntimeError(f"Semantic caching setup failed: {e}")
    
    # ========================================================================
    # CACHE OPERATIONS
    # ========================================================================
    
    def get(
        self,
        query: str,
        use_semantic: bool = True
    ) -> Optional[Any]:
        """
        Get cached response for query.
        
        Args:
            query: Query string
            use_semantic: Use semantic matching if enabled
        
        Returns:
            Cached value or None if miss
        
        Example:
            >>> result = cache.get("What is Python?")
            >>> if result:
            ...     print("Cache hit!")
        """
        if not self._loaded:
            raise RuntimeError("Caching Adapter not loaded")
        
        self._stats["total_requests"] += 1
        start_time = time.time()
        
        # Try exact match first
        exact_key = self._generate_key(query)
        result = self._get_from_backend(exact_key)
        
        if result:
            self._record_hit(result, time.time() - start_time)
            logger.debug(f"Cache hit (exact): {query[:50]}...")
            return result.value
        
        # Try semantic match if enabled
        if use_semantic and self._embedder and self._strategy == CacheStrategy.SEMANTIC:
            result = self._semantic_search(query)
            if result:
                self._record_hit(result, time.time() - start_time)
                logger.debug(f"Cache hit (semantic): {query[:50]}...")
                return result.value
        
        # Cache miss
        self._stats["cache_misses"] += 1
        elapsed_ms = (time.time() - start_time) * 1000
        self._stats["total_latency_ms"] += elapsed_ms
        
        logger.debug(f"Cache miss: {query[:50]}...")
        return None
    
    def set(
        self,
        query: str,
        value: Any,
        ttl: Optional[int] = None,
        cost: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Cache a response.
        
        Args:
            query: Query string
            value: Response to cache
            ttl: Time-to-live in seconds
            cost: Cost of generating this response
            metadata: Additional metadata
        
        Example:
            >>> cache.set("What is Python?", "Python is...", cost=0.002)
        """
        if not self._loaded:
            raise RuntimeError("Caching Adapter not loaded")
        
        key = self._generate_key(query)
        ttl = ttl or self._default_ttl
        
        # Create embedding if semantic caching enabled
        embedding = None
        if self._embedder:
            import numpy as np
            embedding = self._embedder.encode(query).tolist()
        
        entry = CacheEntry(
            key=key,
            value=value,
            created_at=time.time(),
            ttl=ttl,
            embedding=embedding,
            cost_saved=cost,
            metadata=metadata or {}
        )
        
        self._set_to_backend(key, entry)
        logger.debug(f"Cached: {query[:50]}... (TTL: {ttl}s)")
    
    def invalidate(self, query: str) -> bool:
        """Invalidate specific cache entry."""
        key = self._generate_key(query)
        return self._delete_from_backend(key)
    
    def clear(self) -> None:
        """Clear all cache entries."""
        if self._backend == CacheBackend.MEMORY:
            self._memory_cache.clear()
        elif self._backend == CacheBackend.REDIS and self._redis_client:
            self._redis_client.flushdb()
        elif self._backend == CacheBackend.MEMCACHED and self._memcached_client:
            self._memcached_client.flush_all()
        
        logger.info("✓ Cache cleared")
    
    # ========================================================================
    # BACKEND OPERATIONS
    # ========================================================================
    
    def _get_from_backend(self, key: str) -> Optional[CacheEntry]:
        """Get entry from configured backend."""
        if self._backend == CacheBackend.MEMORY:
            entry = self._memory_cache.get(key)
            if entry and not self._is_expired(entry):
                return entry
            elif entry:
                del self._memory_cache[key]
            return None
        
        elif self._backend == CacheBackend.REDIS and self._redis_client:
            data = self._redis_client.get(key)
            if data:
                return self._deserialize_entry(data)
            return None
        
        elif self._backend == CacheBackend.MEMCACHED and self._memcached_client:
            data = self._memcached_client.get(key)
            if data:
                return self._deserialize_entry(data)
            return None
        
        return None
    
    def _set_to_backend(self, key: str, entry: CacheEntry) -> None:
        """Set entry to configured backend."""
        if self._backend == CacheBackend.MEMORY:
            # Evict if at capacity
            if len(self._memory_cache) >= self._max_cache_size:
                self._evict_lru()
            self._memory_cache[key] = entry
        
        elif self._backend == CacheBackend.REDIS and self._redis_client:
            data = self._serialize_entry(entry)
            self._redis_client.setex(key, entry.ttl, data)
        
        elif self._backend == CacheBackend.MEMCACHED and self._memcached_client:
            data = self._serialize_entry(entry)
            self._memcached_client.set(key, data, expire=entry.ttl)
    
    def _delete_from_backend(self, key: str) -> bool:
        """Delete entry from backend."""
        if self._backend == CacheBackend.MEMORY:
            return self._memory_cache.pop(key, None) is not None
        elif self._backend == CacheBackend.REDIS and self._redis_client:
            return self._redis_client.delete(key) > 0
        elif self._backend == CacheBackend.MEMCACHED and self._memcached_client:
            return self._memcached_client.delete(key)
        return False
    
    # ========================================================================
    # SEMANTIC CACHING
    # ========================================================================
    
    def _semantic_search(self, query: str) -> Optional[CacheEntry]:
        """Find semantically similar cached query."""
        if not self._embedder:
            return None
        
        import numpy as np
        
        # Generate query embedding
        query_embedding = self._embedder.encode(query)
        
        # Search through cached entries
        best_match = None
        best_similarity = 0.0
        
        if self._backend == CacheBackend.MEMORY:
            for entry in self._memory_cache.values():
                if entry.embedding and not self._is_expired(entry):
                    similarity = self._cosine_similarity(
                        query_embedding,
                        np.array(entry.embedding)
                    )
                    if similarity > best_similarity and similarity >= self._similarity_threshold:
                        best_similarity = similarity
                        best_match = entry
        
        # TODO: Implement for Redis/Memcached with vector store
        
        return best_match
    
    def _cosine_similarity(self, a, b) -> float:
        """Calculate cosine similarity between vectors."""
        import numpy as np
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def _generate_key(self, query: str) -> str:
        """Generate cache key from query."""
        return hashlib.sha256(query.encode()).hexdigest()
    
    def _is_expired(self, entry: CacheEntry) -> bool:
        """Check if entry is expired."""
        return (time.time() - entry.created_at) > entry.ttl
    
    def _evict_lru(self) -> None:
        """Evict least recently used entry."""
        if not self._memory_cache:
            return
        
        lru_key = min(
            self._memory_cache.keys(),
            key=lambda k: self._memory_cache[k].last_accessed
        )
        del self._memory_cache[lru_key]
    
    def _record_hit(self, entry: CacheEntry, latency_ms: float) -> None:
        """Record cache hit statistics."""
        self._stats["cache_hits"] += 1
        self._stats["total_cost_saved"] += entry.cost_saved
        self._stats["total_latency_ms"] += latency_ms * 1000
        
        entry.hit_count += 1
        entry.last_accessed = time.time()
    
    def _serialize_entry(self, entry: CacheEntry) -> bytes:
        """Serialize cache entry."""
        data = asdict(entry)
        return json.dumps(data).encode()
    
    def _deserialize_entry(self, data: bytes) -> CacheEntry:
        """Deserialize cache entry."""
        obj = json.loads(data.decode())
        return CacheEntry(**obj)
    
    # ========================================================================
    # ANALYTICS
    # ========================================================================
    
    def get_stats(self) -> CacheStats:
        """
        Get cache statistics.
        
        Returns:
            CacheStats object
        
        Example:
            >>> stats = cache.get_stats()
            >>> print(f"Hit rate: {stats.hit_rate:.1%}")
            >>> print(f"Cost saved: ${stats.total_cost_saved:.4f}")
        """
        total_requests = self._stats["total_requests"]
        hit_rate = (
            self._stats["cache_hits"] / total_requests
            if total_requests > 0 else 0.0
        )
        
        avg_latency = (
            self._stats["total_latency_ms"] / total_requests
            if total_requests > 0 else 0.0
        )
        
        entries_count = len(self._memory_cache) if self._backend == CacheBackend.MEMORY else 0
        
        return CacheStats(
            total_requests=total_requests,
            cache_hits=self._stats["cache_hits"],
            cache_misses=self._stats["cache_misses"],
            hit_rate=hit_rate,
            total_cost_saved=self._stats["total_cost_saved"],
            avg_latency_ms=avg_latency,
            entries_count=entries_count
        )
    
    def reset_stats(self) -> None:
        """Reset statistics."""
        self._stats = {
            "total_requests": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "total_cost_saved": 0.0,
            "total_latency_ms": 0.0
        }
        logger.info("✓ Statistics reset")
    
    # ========================================================================
    # CACHE WARMING
    # ========================================================================
    
    def warm_cache(
        self,
        queries: List[str],
        generator_fn: callable,
        ttl: Optional[int] = None
    ) -> int:
        """
        Pre-populate cache with common queries.
        
        Args:
            queries: List of queries to cache
            generator_fn: Function to generate responses
            ttl: Time-to-live for entries
        
        Returns:
            Number of entries cached
        
        Example:
            >>> def generate(q):
            ...     return llm.complete(q)
            >>> cache.warm_cache(["What is AI?", "Explain ML"], generate)
        """
        cached_count = 0
        
        for query in queries:
            try:
                response = generator_fn(query)
                self.set(query, response, ttl=ttl)
                cached_count += 1
            except Exception as e:
                logger.error(f"Failed to warm cache for '{query}': {e}")
        
        logger.info(f"✓ Warmed cache with {cached_count}/{len(queries)} entries")
        return cached_count
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        backend = self._backend.value if self._backend else "none"
        strategy = self._strategy.value
        return f"<CachingAdapter {status}, backend: {backend}, strategy: {strategy}>"

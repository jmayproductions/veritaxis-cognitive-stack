"""
Performance Optimization Module
================================

Performance optimization features for enterprise systems.

Features:
- Multi-level caching with TTL and eviction policies
- Query optimization and result caching
- Connection pooling for databases and APIs
- Performance monitoring and metrics
- Resource throttling and rate limiting
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Any, Callable, Tuple
from collections import OrderedDict
import time
import hashlib
import threading


class CacheStrategy(Enum):
    """Cache eviction strategies."""
    LRU = "lru"  # Least Recently Used
    LFU = "lfu"  # Least Frequently Used
    FIFO = "fifo"  # First In First Out
    TTL = "ttl"  # Time To Live only


class CacheLevel(Enum):
    """Cache hierarchy levels."""
    L1_MEMORY = "l1_memory"  # In-memory, fastest
    L2_LOCAL = "l2_local"  # Local disk cache
    L3_DISTRIBUTED = "l3_distributed"  # Distributed cache (Redis, etc.)


class PoolStatus(Enum):
    """Connection pool status."""
    ACTIVE = "active"
    DEGRADED = "degraded"  # Some connections failed
    FULL = "full"  # All connections in use
    CLOSED = "closed"


class QueryOptimizationLevel(Enum):
    """Query optimization levels."""
    NONE = "none"
    BASIC = "basic"  # Simple optimizations
    MODERATE = "moderate"  # Standard optimizations
    AGGRESSIVE = "aggressive"  # All optimizations


@dataclass
class CacheEntry:
    """
    A cache entry with metadata.
    
    Tracks value, expiry, and access patterns.
    """
    key: str
    value: Any
    created_at: datetime
    expires_at: Optional[datetime] = None
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    size_bytes: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_expired(self) -> bool:
        """Check if entry has expired."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at
    
    def touch(self) -> None:
        """Update access metadata."""
        self.access_count += 1
        self.last_accessed = datetime.utcnow()
    
    def age_seconds(self) -> float:
        """Get age of entry in seconds."""
        return (datetime.utcnow() - self.created_at).total_seconds()


@dataclass
class CacheStats:
    """
    Cache performance statistics.
    
    Tracks hits, misses, and efficiency.
    """
    hits: int = 0
    misses: int = 0
    evictions: int = 0
    expired: int = 0
    total_size_bytes: int = 0
    entry_count: int = 0
    
    def hit_rate(self) -> Decimal:
        """Calculate cache hit rate."""
        total = self.hits + self.misses
        if total == 0:
            return Decimal("0")
        return Decimal(self.hits) / Decimal(total) * Decimal("100")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "hits": self.hits,
            "misses": self.misses,
            "evictions": self.evictions,
            "expired": self.expired,
            "total_size_bytes": self.total_size_bytes,
            "entry_count": self.entry_count,
            "hit_rate": str(self.hit_rate()),
        }


class Cache:
    """
    Multi-level cache with configurable eviction.
    
    Supports LRU, LFU, FIFO, and TTL-based eviction.
    """
    
    def __init__(
        self,
        max_size: int = 1000,
        strategy: CacheStrategy = CacheStrategy.LRU,
        default_ttl_seconds: Optional[int] = None,
    ):
        """
        Initialize cache.
        
        Args:
            max_size: Maximum number of entries
            strategy: Eviction strategy
            default_ttl_seconds: Default TTL for entries
        """
        self.max_size = max_size
        self.strategy = strategy
        self.default_ttl_seconds = default_ttl_seconds
        self._entries: Dict[str, CacheEntry] = {}
        self._access_order: OrderedDict = OrderedDict()  # For LRU
        self._stats = CacheStats()
        self._lock = threading.Lock()
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        with self._lock:
            entry = self._entries.get(key)
            
            if entry is None:
                self._stats.misses += 1
                return None
            
            if entry.is_expired():
                self._remove_entry(key)
                self._stats.expired += 1
                self._stats.misses += 1
                return None
            
            # Update access metadata
            entry.touch()
            
            # Update LRU order
            if self.strategy == CacheStrategy.LRU:
                self._access_order.move_to_end(key)
            
            self._stats.hits += 1
            return entry.value
    
    def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = None,
        size_bytes: int = 0,
    ) -> None:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl_seconds: Optional TTL override
            size_bytes: Size of value in bytes
        """
        with self._lock:
            # Check if we need to evict
            if key not in self._entries and len(self._entries) >= self.max_size:
                self._evict()
            
            # Calculate expiry
            expires_at = None
            ttl = ttl_seconds if ttl_seconds is not None else self.default_ttl_seconds
            if ttl is not None:
                expires_at = datetime.utcnow() + timedelta(seconds=ttl)
            
            # Create entry
            entry = CacheEntry(
                key=key,
                value=value,
                created_at=datetime.utcnow(),
                expires_at=expires_at,
                size_bytes=size_bytes,
            )
            
            # Update existing or add new
            if key in self._entries:
                old_entry = self._entries[key]
                self._stats.total_size_bytes -= old_entry.size_bytes
            
            self._entries[key] = entry
            self._access_order[key] = True  # Track access order
            
            self._stats.entry_count = len(self._entries)
            self._stats.total_size_bytes += size_bytes
    
    def delete(self, key: str) -> bool:
        """
        Delete entry from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            if key in self._entries:
                self._remove_entry(key)
                return True
            return False
    
    def clear(self) -> None:
        """Clear all cache entries."""
        with self._lock:
            self._entries.clear()
            self._access_order.clear()
            self._stats.entry_count = 0
            self._stats.total_size_bytes = 0
    
    def _evict(self) -> None:
        """Evict entry based on strategy."""
        if not self._entries:
            return
        
        key_to_evict = None
        
        if self.strategy == CacheStrategy.LRU:
            # Evict least recently used
            key_to_evict = next(iter(self._access_order))
        
        elif self.strategy == CacheStrategy.LFU:
            # Evict least frequently used
            key_to_evict = min(
                self._entries.keys(),
                key=lambda k: self._entries[k].access_count
            )
        
        elif self.strategy == CacheStrategy.FIFO:
            # Evict oldest entry
            key_to_evict = min(
                self._entries.keys(),
                key=lambda k: self._entries[k].created_at
            )
        
        elif self.strategy == CacheStrategy.TTL:
            # Evict expired entries first, then oldest
            expired = [k for k, e in self._entries.items() if e.is_expired()]
            if expired:
                key_to_evict = expired[0]
            else:
                key_to_evict = min(
                    self._entries.keys(),
                    key=lambda k: self._entries[k].created_at
                )
        
        if key_to_evict:
            self._remove_entry(key_to_evict)
            self._stats.evictions += 1
    
    def _remove_entry(self, key: str) -> None:
        """Remove entry and update stats."""
        entry = self._entries.pop(key, None)
        self._access_order.pop(key, None)
        
        if entry:
            self._stats.total_size_bytes -= entry.size_bytes
            self._stats.entry_count = len(self._entries)
    
    def get_stats(self) -> CacheStats:
        """Get cache statistics."""
        return self._stats
    
    def cleanup_expired(self) -> int:
        """
        Remove all expired entries.
        
        Returns:
            Number of entries removed
        """
        with self._lock:
            expired_keys = [
                k for k, e in self._entries.items() if e.is_expired()
            ]
            
            for key in expired_keys:
                self._remove_entry(key)
                self._stats.expired += 1
            
            return len(expired_keys)


@dataclass
class QueryCacheKey:
    """
    Cache key for query results.
    
    Generates consistent keys for queries.
    """
    query: str
    parameters: Tuple[Any, ...]
    database: str = "default"
    
    def to_key(self) -> str:
        """Generate cache key."""
        # Create deterministic hash from query + parameters
        content = f"{self.database}:{self.query}:{self.parameters}"
        return hashlib.md5(content.encode()).hexdigest()


@dataclass
class QueryStats:
    """
    Query execution statistics.
    
    Tracks performance metrics for queries.
    """
    query_hash: str
    execution_count: int = 0
    total_time_ms: float = 0
    min_time_ms: float = float('inf')
    max_time_ms: float = 0
    cache_hits: int = 0
    
    def avg_time_ms(self) -> float:
        """Calculate average execution time."""
        if self.execution_count == 0:
            return 0
        return self.total_time_ms / self.execution_count
    
    def record_execution(self, time_ms: float, from_cache: bool = False) -> None:
        """Record query execution."""
        self.execution_count += 1
        self.total_time_ms += time_ms
        self.min_time_ms = min(self.min_time_ms, time_ms)
        self.max_time_ms = max(self.max_time_ms, time_ms)
        
        if from_cache:
            self.cache_hits += 1
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "query_hash": self.query_hash,
            "execution_count": self.execution_count,
            "total_time_ms": self.total_time_ms,
            "avg_time_ms": self.avg_time_ms(),
            "min_time_ms": self.min_time_ms if self.min_time_ms != float('inf') else 0,
            "max_time_ms": self.max_time_ms,
            "cache_hits": self.cache_hits,
        }


class QueryOptimizer:
    """
    Query optimization and result caching.
    
    Caches query results and tracks performance.
    """
    
    def __init__(
        self,
        cache_size: int = 1000,
        default_ttl_seconds: int = 300,
        optimization_level: QueryOptimizationLevel = QueryOptimizationLevel.MODERATE,
    ):
        """
        Initialize query optimizer.
        
        Args:
            cache_size: Maximum cached queries
            default_ttl_seconds: Default cache TTL
            optimization_level: Level of query optimization
        """
        self.cache = Cache(
            max_size=cache_size,
            strategy=CacheStrategy.LRU,
            default_ttl_seconds=default_ttl_seconds,
        )
        self.optimization_level = optimization_level
        self._query_stats: Dict[str, QueryStats] = {}
        self._lock = threading.Lock()
    
    def execute_query(
        self,
        query: str,
        parameters: Tuple[Any, ...] = (),
        database: str = "default",
        executor: Optional[Callable] = None,
        ttl_seconds: Optional[int] = None,
    ) -> Any:
        """
        Execute query with caching.
        
        Args:
            query: Query string
            parameters: Query parameters
            database: Database identifier
            executor: Function to execute query if not cached
            ttl_seconds: Optional cache TTL override
            
        Returns:
            Query result
        """
        # Generate cache key
        cache_key_obj = QueryCacheKey(query, parameters, database)
        cache_key = cache_key_obj.to_key()
        
        # Try cache first
        start_time = time.time()
        cached_result = self.cache.get(cache_key)
        
        if cached_result is not None:
            elapsed_ms = (time.time() - start_time) * 1000
            self._record_query_stats(cache_key, elapsed_ms, from_cache=True)
            return cached_result
        
        # Execute query
        if executor is None:
            raise ValueError("executor function required for cache miss")
        
        result = executor(query, parameters)
        elapsed_ms = (time.time() - start_time) * 1000
        
        # Cache result
        self.cache.set(cache_key, result, ttl_seconds=ttl_seconds)
        
        # Record stats
        self._record_query_stats(cache_key, elapsed_ms, from_cache=False)
        
        return result
    
    def _record_query_stats(
        self,
        query_hash: str,
        time_ms: float,
        from_cache: bool,
    ) -> None:
        """Record query statistics."""
        with self._lock:
            if query_hash not in self._query_stats:
                self._query_stats[query_hash] = QueryStats(query_hash=query_hash)
            
            self._query_stats[query_hash].record_execution(time_ms, from_cache)
    
    def get_query_stats(self, query_hash: Optional[str] = None) -> List[QueryStats]:
        """
        Get query statistics.
        
        Args:
            query_hash: Optional specific query hash
            
        Returns:
            List of query stats
        """
        if query_hash:
            stats = self._query_stats.get(query_hash)
            return [stats] if stats else []
        
        return list(self._query_stats.values())
    
    def get_cache_stats(self) -> CacheStats:
        """Get cache statistics."""
        return self.cache.get_stats()
    
    def clear_cache(self) -> None:
        """Clear query cache."""
        self.cache.clear()


@dataclass
class Connection:
    """
    A pooled connection.
    
    Wraps actual connection with metadata.
    """
    connection_id: str
    endpoint: str
    created_at: datetime
    last_used: datetime
    use_count: int = 0
    is_healthy: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def use(self) -> None:
        """Mark connection as used."""
        self.use_count += 1
        self.last_used = datetime.utcnow()


@dataclass
class PoolConfig:
    """
    Connection pool configuration.
    
    Defines pool size and behavior.
    """
    min_size: int = 5
    max_size: int = 20
    max_idle_seconds: int = 300
    health_check_interval_seconds: int = 60
    max_connection_age_seconds: int = 3600
    wait_timeout_seconds: int = 30
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "min_size": self.min_size,
            "max_size": self.max_size,
            "max_idle_seconds": self.max_idle_seconds,
            "health_check_interval_seconds": self.health_check_interval_seconds,
            "max_connection_age_seconds": self.max_connection_age_seconds,
            "wait_timeout_seconds": self.wait_timeout_seconds,
        }


class ConnectionPool:
    """
    Connection pooling for databases and APIs.
    
    Manages connection lifecycle and health.
    """
    
    def __init__(
        self,
        endpoint: str,
        config: PoolConfig,
        connection_factory: Callable[[], Any],
        health_checker: Optional[Callable[[Any], bool]] = None,
    ):
        """
        Initialize connection pool.
        
        Args:
            endpoint: Connection endpoint
            config: Pool configuration
            connection_factory: Function to create new connections
            health_checker: Optional health check function
        """
        self.endpoint = endpoint
        self.config = config
        self.connection_factory = connection_factory
        self.health_checker = health_checker
        
        self._available: List[Connection] = []
        self._in_use: Dict[str, Connection] = {}
        self._status = PoolStatus.ACTIVE
        self._lock = threading.Lock()
        self._total_created = 0
        self._total_destroyed = 0
        
        # Initialize minimum connections
        self._initialize_pool()
    
    def _initialize_pool(self) -> None:
        """Create initial connections."""
        for _ in range(self.config.min_size):
            conn = self._create_connection()
            if conn:
                self._available.append(conn)
    
    def _create_connection(self) -> Optional[Connection]:
        """Create a new connection."""
        try:
            # Call factory to create actual connection
            actual_conn = self.connection_factory()
            
            conn = Connection(
                connection_id=f"conn_{self._total_created}",
                endpoint=self.endpoint,
                created_at=datetime.utcnow(),
                last_used=datetime.utcnow(),
                metadata={"actual": actual_conn},
            )
            
            self._total_created += 1
            return conn
        
        except Exception:
            return None
    
    def acquire(self, timeout_seconds: Optional[int] = None) -> Optional[Connection]:
        """
        Acquire connection from pool.
        
        Args:
            timeout_seconds: Optional timeout override
            
        Returns:
            Connection or None if unavailable
        """
        timeout = timeout_seconds or self.config.wait_timeout_seconds
        start_time = time.time()
        
        while True:
            with self._lock:
                # Try to get available connection
                if self._available:
                    conn = self._available.pop(0)
                    
                    # Check if connection is still healthy
                    if not self._is_connection_healthy(conn):
                        self._destroy_connection(conn)
                        continue
                    
                    conn.use()
                    self._in_use[conn.connection_id] = conn
                    return conn
                
                # Try to create new connection if under max
                total_connections = len(self._available) + len(self._in_use)
                if total_connections < self.config.max_size:
                    conn = self._create_connection()
                    if conn:
                        conn.use()
                        self._in_use[conn.connection_id] = conn
                        return conn
                
                # Pool is full
                self._status = PoolStatus.FULL
            
            # Check timeout
            if time.time() - start_time > timeout:
                return None
            
            # Wait briefly before retry
            time.sleep(0.1)
    
    def release(self, connection: Connection) -> None:
        """
        Release connection back to pool.
        
        Args:
            connection: Connection to release
        """
        with self._lock:
            if connection.connection_id not in self._in_use:
                return
            
            del self._in_use[connection.connection_id]
            
            # Check if connection should be kept
            if self._should_keep_connection(connection):
                self._available.append(connection)
            else:
                self._destroy_connection(connection)
            
            # Update status
            if self._status == PoolStatus.FULL:
                self._status = PoolStatus.ACTIVE
    
    def _is_connection_healthy(self, connection: Connection) -> bool:
        """Check if connection is healthy."""
        # Check age
        age = (datetime.utcnow() - connection.created_at).total_seconds()
        if age > self.config.max_connection_age_seconds:
            return False
        
        # Check idle time
        idle = (datetime.utcnow() - connection.last_used).total_seconds()
        if idle > self.config.max_idle_seconds:
            return False
        
        # Run health checker if provided
        if self.health_checker:
            try:
                actual_conn = connection.metadata.get("actual")
                if not self.health_checker(actual_conn):
                    return False
            except Exception:
                return False
        
        return connection.is_healthy
    
    def _should_keep_connection(self, connection: Connection) -> bool:
        """Determine if connection should be kept in pool."""
        total = len(self._available) + 1  # +1 for this connection
        
        # Always keep if under minimum
        if total <= self.config.min_size:
            return True
        
        # Check if connection is healthy
        return self._is_connection_healthy(connection)
    
    def _destroy_connection(self, connection: Connection) -> None:
        """Destroy a connection."""
        connection.is_healthy = False
        self._total_destroyed += 1
        
        # Close actual connection if it has a close method
        actual_conn = connection.metadata.get("actual")
        if actual_conn and hasattr(actual_conn, "close"):
            try:
                actual_conn.close()
            except Exception:
                pass
    
    def cleanup(self) -> int:
        """
        Remove unhealthy/expired connections.
        
        Returns:
            Number of connections removed
        """
        with self._lock:
            removed = 0
            healthy = []
            
            for conn in self._available:
                if self._is_connection_healthy(conn):
                    healthy.append(conn)
                else:
                    self._destroy_connection(conn)
                    removed += 1
            
            self._available = healthy
            return removed
    
    def close(self) -> None:
        """Close all connections and shut down pool."""
        with self._lock:
            # Close all available connections
            for conn in self._available:
                self._destroy_connection(conn)
            
            self._available.clear()
            self._status = PoolStatus.CLOSED
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pool statistics."""
        with self._lock:
            return {
                "status": self._status.value,
                "total_connections": len(self._available) + len(self._in_use),
                "available": len(self._available),
                "in_use": len(self._in_use),
                "total_created": self._total_created,
                "total_destroyed": self._total_destroyed,
                "min_size": self.config.min_size,
                "max_size": self.config.max_size,
            }


class PerformanceManager:
    """
    Centralized performance optimization manager.
    
    Coordinates caching, query optimization, and connection pooling.
    """
    
    def __init__(self):
        """Initialize performance manager."""
        self._caches: Dict[str, Cache] = {}
        self._query_optimizers: Dict[str, QueryOptimizer] = {}
        self._connection_pools: Dict[str, ConnectionPool] = {}
    
    def create_cache(
        self,
        name: str,
        max_size: int = 1000,
        strategy: CacheStrategy = CacheStrategy.LRU,
        ttl_seconds: Optional[int] = None,
    ) -> Cache:
        """
        Create named cache.
        
        Args:
            name: Cache name
            max_size: Maximum entries
            strategy: Eviction strategy
            ttl_seconds: Default TTL
            
        Returns:
            Created cache
        """
        cache = Cache(max_size, strategy, ttl_seconds)
        self._caches[name] = cache
        return cache
    
    def get_cache(self, name: str) -> Optional[Cache]:
        """Get cache by name."""
        return self._caches.get(name)
    
    def create_query_optimizer(
        self,
        name: str,
        cache_size: int = 1000,
        ttl_seconds: int = 300,
        optimization_level: QueryOptimizationLevel = QueryOptimizationLevel.MODERATE,
    ) -> QueryOptimizer:
        """
        Create named query optimizer.
        
        Args:
            name: Optimizer name
            cache_size: Cache size
            ttl_seconds: Default TTL
            optimization_level: Optimization level
            
        Returns:
            Created optimizer
        """
        optimizer = QueryOptimizer(cache_size, ttl_seconds, optimization_level)
        self._query_optimizers[name] = optimizer
        return optimizer
    
    def get_query_optimizer(self, name: str) -> Optional[QueryOptimizer]:
        """Get query optimizer by name."""
        return self._query_optimizers.get(name)
    
    def create_connection_pool(
        self,
        name: str,
        endpoint: str,
        config: PoolConfig,
        connection_factory: Callable[[], Any],
        health_checker: Optional[Callable[[Any], bool]] = None,
    ) -> ConnectionPool:
        """
        Create named connection pool.
        
        Args:
            name: Pool name
            endpoint: Connection endpoint
            config: Pool configuration
            connection_factory: Connection factory function
            health_checker: Optional health check function
            
        Returns:
            Created pool
        """
        pool = ConnectionPool(endpoint, config, connection_factory, health_checker)
        self._connection_pools[name] = pool
        return pool
    
    def get_connection_pool(self, name: str) -> Optional[ConnectionPool]:
        """Get connection pool by name."""
        return self._connection_pools.get(name)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive performance statistics.
        
        Returns:
            Statistics dictionary
        """
        # Cache statistics
        cache_stats = {}
        for name, cache in self._caches.items():
            stats = cache.get_stats()
            cache_stats[name] = stats.to_dict()
        
        # Query optimizer statistics
        optimizer_stats = {}
        for name, optimizer in self._query_optimizers.items():
            cache_stats_obj = optimizer.get_cache_stats()
            query_stats = optimizer.get_query_stats()
            
            optimizer_stats[name] = {
                "cache": cache_stats_obj.to_dict(),
                "total_queries": sum(q.execution_count for q in query_stats),
                "unique_queries": len(query_stats),
            }
        
        # Connection pool statistics
        pool_stats = {}
        for name, pool in self._connection_pools.items():
            pool_stats[name] = pool.get_stats()
        
        return {
            "caches": cache_stats,
            "query_optimizers": optimizer_stats,
            "connection_pools": pool_stats,
        }
    
    def cleanup_all(self) -> Dict[str, int]:
        """
        Cleanup all performance components.
        
        Returns:
            Cleanup statistics
        """
        results = {}
        
        # Cleanup caches
        for name, cache in self._caches.items():
            removed = cache.cleanup_expired()
            results[f"cache_{name}"] = removed
        
        # Cleanup connection pools
        for name, pool in self._connection_pools.items():
            removed = pool.cleanup()
            results[f"pool_{name}"] = removed
        
        return results

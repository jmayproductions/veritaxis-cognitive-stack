"""
Tests for performance optimization system.
"""

import pytest
import time
from datetime import datetime, timedelta

from mayskull.core.enterprise.performance import (
    Cache,
    CacheStrategy,
    CacheEntry,
    QueryOptimizer,
    QueryOptimizationLevel,
    ConnectionPool,
    PoolConfig,
    PoolStatus,
    PerformanceManager,
)


class TestCache:
    """Test cache functionality."""
    
    def test_cache_basic_operations(self):
        """Test basic cache get/set."""
        cache = Cache(max_size=100)
        
        # Set and get
        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"
        
        # Non-existent key
        assert cache.get("nonexistent") is None
    
    def test_cache_with_ttl(self):
        """Test cache with TTL expiration."""
        cache = Cache(max_size=100, default_ttl_seconds=1)
        
        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"
        
        # Wait for expiration
        time.sleep(1.1)
        assert cache.get("key1") is None
    
    def test_cache_lru_eviction(self):
        """Test LRU eviction strategy."""
        cache = Cache(max_size=3, strategy=CacheStrategy.LRU)
        
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")
        
        # Access key1 to make it recently used
        cache.get("key1")
        
        # Add key4, should evict key2 (least recently used)
        cache.set("key4", "value4")
        
        assert cache.get("key1") == "value1"
        assert cache.get("key2") is None  # Evicted
        assert cache.get("key3") == "value3"
        assert cache.get("key4") == "value4"
    
    def test_cache_lfu_eviction(self):
        """Test LFU eviction strategy."""
        cache = Cache(max_size=3, strategy=CacheStrategy.LFU)
        
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")
        
        # Access key1 multiple times
        for _ in range(5):
            cache.get("key1")
        
        # Access key2 twice
        cache.get("key2")
        cache.get("key2")
        
        # key3 accessed once (least frequent)
        cache.get("key3")
        
        # Add key4, should evict key3 (least frequently used)
        cache.set("key4", "value4")
        
        assert cache.get("key1") == "value1"
        assert cache.get("key2") == "value2"
        assert cache.get("key3") is None  # Evicted
        assert cache.get("key4") == "value4"
    
    def test_cache_fifo_eviction(self):
        """Test FIFO eviction strategy."""
        cache = Cache(max_size=3, strategy=CacheStrategy.FIFO)
        
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")
        
        # Add key4, should evict key1 (first in)
        cache.set("key4", "value4")
        
        assert cache.get("key1") is None  # Evicted
        assert cache.get("key2") == "value2"
        assert cache.get("key3") == "value3"
        assert cache.get("key4") == "value4"
    
    def test_cache_delete(self):
        """Test cache deletion."""
        cache = Cache(max_size=100)
        
        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"
        
        result = cache.delete("key1")
        assert result is True
        assert cache.get("key1") is None
    
    def test_cache_clear(self):
        """Test cache clearing."""
        cache = Cache(max_size=100)
        
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        
        cache.clear()
        
        assert cache.get("key1") is None
        assert cache.get("key2") is None
        
        stats = cache.get_stats()
        assert stats.entry_count == 0
    
    def test_cache_stats(self):
        """Test cache statistics."""
        cache = Cache(max_size=100)
        
        cache.set("key1", "value1")
        
        # Hits
        cache.get("key1")
        cache.get("key1")
        
        # Misses
        cache.get("nonexistent")
        
        stats = cache.get_stats()
        assert stats.hits == 2
        assert stats.misses == 1
        assert stats.entry_count == 1
    
    def test_cache_hit_rate(self):
        """Test cache hit rate calculation."""
        cache = Cache(max_size=100)
        
        cache.set("key1", "value1")
        
        # 3 hits, 1 miss = 75% hit rate
        cache.get("key1")
        cache.get("key1")
        cache.get("key1")
        cache.get("nonexistent")
        
        stats = cache.get_stats()
        hit_rate = stats.hit_rate()
        assert hit_rate == 75.0
    
    def test_cleanup_expired(self):
        """Test cleaning up expired entries."""
        cache = Cache(max_size=100, default_ttl_seconds=1)
        
        cache.set("key1", "value1")
        cache.set("key2", "value2", ttl_seconds=10)
        
        # Wait for key1 to expire
        time.sleep(1.1)
        
        removed = cache.cleanup_expired()
        assert removed == 1
        
        assert cache.get("key1") is None
        assert cache.get("key2") == "value2"


class TestQueryOptimizer:
    """Test query optimization."""
    
    def test_query_caching(self):
        """Test basic query result caching."""
        optimizer = QueryOptimizer(cache_size=100, default_ttl_seconds=60)
        
        execution_count = [0]
        
        def executor(query, params):
            execution_count[0] += 1
            return f"result_{execution_count[0]}"
        
        # First execution - cache miss
        result1 = optimizer.execute_query(
            "SELECT * FROM users",
            parameters=(),
            executor=executor,
        )
        assert result1 == "result_1"
        assert execution_count[0] == 1
        
        # Second execution - cache hit
        result2 = optimizer.execute_query(
            "SELECT * FROM users",
            parameters=(),
            executor=executor,
        )
        assert result2 == "result_1"  # Same cached result
        assert execution_count[0] == 1  # Executor not called again
    
    def test_query_parameters_affect_cache(self):
        """Test that different parameters create different cache entries."""
        optimizer = QueryOptimizer(cache_size=100)
        
        def executor(query, params):
            return f"result_{params[0]}" if params else "result_default"
        
        result1 = optimizer.execute_query(
            "SELECT * FROM users WHERE id = ?",
            parameters=(1,),
            executor=executor,
        )
        
        result2 = optimizer.execute_query(
            "SELECT * FROM users WHERE id = ?",
            parameters=(2,),
            executor=executor,
        )
        
        assert result1 == "result_1"
        assert result2 == "result_2"
    
    def test_query_stats_tracking(self):
        """Test query statistics tracking."""
        optimizer = QueryOptimizer(cache_size=100)
        
        def executor(query, params):
            time.sleep(0.01)  # Simulate query time
            return "result"
        
        # Execute query multiple times
        for _ in range(3):
            optimizer.execute_query(
                "SELECT * FROM users",
                parameters=(),
                executor=executor,
            )
        
        stats = optimizer.get_query_stats()
        assert len(stats) == 1
        
        query_stat = stats[0]
        assert query_stat.execution_count == 3
        assert query_stat.cache_hits == 2  # First miss, then 2 hits
    
    def test_cache_stats(self):
        """Test query optimizer cache statistics."""
        optimizer = QueryOptimizer(cache_size=100)
        
        def executor(query, params):
            return "result"
        
        optimizer.execute_query("SELECT 1", executor=executor)
        optimizer.execute_query("SELECT 1", executor=executor)
        optimizer.execute_query("SELECT 2", executor=executor)
        
        cache_stats = optimizer.get_cache_stats()
        assert cache_stats.hits == 1  # Second SELECT 1 was a hit
        assert cache_stats.misses == 2  # First SELECT 1 and SELECT 2
    
    def test_clear_cache(self):
        """Test clearing query cache."""
        optimizer = QueryOptimizer(cache_size=100)
        
        execution_count = [0]
        
        def executor(query, params):
            execution_count[0] += 1
            return f"result_{execution_count[0]}"
        
        # Execute and cache
        optimizer.execute_query("SELECT 1", executor=executor)
        assert execution_count[0] == 1
        
        # Clear cache
        optimizer.clear_cache()
        
        # Execute again - should not use cache
        optimizer.execute_query("SELECT 1", executor=executor)
        assert execution_count[0] == 2


class TestConnectionPool:
    """Test connection pooling."""
    
    @pytest.fixture
    def pool_config(self):
        """Create pool configuration."""
        return PoolConfig(
            min_size=2,
            max_size=5,
            max_idle_seconds=300,
            wait_timeout_seconds=1,
        )
    
    @pytest.fixture
    def simple_pool(self, pool_config):
        """Create simple connection pool."""
        connection_counter = [0]
        
        def factory():
            connection_counter[0] += 1
            return {"id": connection_counter[0], "active": True}
        
        pool = ConnectionPool(
            endpoint="test://localhost",
            config=pool_config,
            connection_factory=factory,
        )
        
        return pool
    
    def test_pool_initialization(self, simple_pool):
        """Test pool creates minimum connections."""
        stats = simple_pool.get_stats()
        assert stats["total_connections"] >= 2  # min_size
        assert stats["available"] >= 2
    
    def test_acquire_release(self, simple_pool):
        """Test acquiring and releasing connections."""
        conn = simple_pool.acquire()
        assert conn is not None
        
        stats = simple_pool.get_stats()
        assert stats["in_use"] == 1
        
        simple_pool.release(conn)
        
        stats = simple_pool.get_stats()
        assert stats["in_use"] == 0
        assert stats["available"] >= 1
    
    def test_pool_max_size(self, simple_pool):
        """Test pool respects max size."""
        connections = []
        
        # Acquire up to max_size
        for _ in range(5):  # max_size = 5
            conn = simple_pool.acquire()
            if conn:
                connections.append(conn)
        
        # Try to acquire one more - should timeout
        conn = simple_pool.acquire(timeout_seconds=0.5)
        assert conn is None
        
        # Release connections
        for conn in connections:
            simple_pool.release(conn)
    
    def test_connection_reuse(self, simple_pool):
        """Test connections are reused."""
        # Acquire all initial connections
        conns = []
        for _ in range(simple_pool.config.min_size):
            conn = simple_pool.acquire()
            if conn:
                conns.append(conn)
        
        # Release one
        first_conn = conns[0]
        first_id = first_conn.connection_id
        simple_pool.release(first_conn)
        
        # Acquire again - should reuse the released connection
        reacquired = simple_pool.acquire()
        assert reacquired.connection_id == first_id
        
        # Clean up
        simple_pool.release(reacquired)
        for conn in conns[1:]:
            simple_pool.release(conn)
    
    def test_connection_use_count(self, simple_pool):
        """Test connection use count tracking."""
        # Acquire all initial connections first
        conns = []
        for _ in range(simple_pool.config.min_size):
            conn = simple_pool.acquire()
            if conn:
                conns.append(conn)
        
        # Test use count on one connection
        test_conn = conns[0]
        initial_use_count = test_conn.use_count
        simple_pool.release(test_conn)
        
        # Release others
        for conn in conns[1:]:
            simple_pool.release(conn)
        
        # Reacquire the same connection
        reacquired = simple_pool.acquire()
        assert reacquired.connection_id == test_conn.connection_id
        assert reacquired.use_count == initial_use_count + 1
        
        simple_pool.release(reacquired)
    
    def test_pool_cleanup(self, pool_config):
        """Test cleaning up expired connections."""
        factory_calls = [0]
        
        def factory():
            factory_calls[0] += 1
            return {"id": factory_calls[0]}
        
        config = PoolConfig(
            min_size=2,
            max_size=5,
            max_idle_seconds=1,  # Short idle time
        )
        
        pool = ConnectionPool(
            endpoint="test://localhost",
            config=config,
            connection_factory=factory,
        )
        
        # Get initial connections
        conn1 = pool.acquire()
        conn2 = pool.acquire()
        pool.release(conn1)
        pool.release(conn2)
        
        # Wait for idle timeout
        time.sleep(1.1)
        
        # Cleanup should remove idle connections
        removed = pool.cleanup()
        assert removed > 0
    
    def test_pool_close(self, simple_pool):
        """Test closing pool."""
        simple_pool.close()
        
        stats = simple_pool.get_stats()
        assert stats["status"] == PoolStatus.CLOSED.value
        assert stats["available"] == 0


class TestPerformanceManager:
    """Test performance manager."""
    
    def test_create_cache(self):
        """Test creating named cache."""
        manager = PerformanceManager()
        
        cache = manager.create_cache("test_cache", max_size=100)
        assert cache is not None
        
        retrieved = manager.get_cache("test_cache")
        assert retrieved is cache
    
    def test_create_query_optimizer(self):
        """Test creating named query optimizer."""
        manager = PerformanceManager()
        
        optimizer = manager.create_query_optimizer("test_optimizer")
        assert optimizer is not None
        
        retrieved = manager.get_query_optimizer("test_optimizer")
        assert retrieved is optimizer
    
    def test_create_connection_pool(self):
        """Test creating named connection pool."""
        manager = PerformanceManager()
        
        def factory():
            return {"connection": True}
        
        config = PoolConfig(min_size=2, max_size=5)
        
        pool = manager.create_connection_pool(
            "test_pool",
            "test://localhost",
            config,
            factory,
        )
        assert pool is not None
        
        retrieved = manager.get_connection_pool("test_pool")
        assert retrieved is pool
    
    def test_get_statistics(self):
        """Test getting comprehensive statistics."""
        manager = PerformanceManager()
        
        # Create cache
        cache = manager.create_cache("test_cache")
        cache.set("key1", "value1")
        cache.get("key1")
        
        # Create query optimizer
        optimizer = manager.create_query_optimizer("test_optimizer")
        
        def executor(q, p):
            return "result"
        
        optimizer.execute_query("SELECT 1", executor=executor)
        
        # Create connection pool
        def factory():
            return {"connection": True}
        
        config = PoolConfig(min_size=2, max_size=5)
        manager.create_connection_pool("test_pool", "test://localhost", config, factory)
        
        # Get statistics
        stats = manager.get_statistics()
        
        assert "caches" in stats
        assert "test_cache" in stats["caches"]
        
        assert "query_optimizers" in stats
        assert "test_optimizer" in stats["query_optimizers"]
        
        assert "connection_pools" in stats
        assert "test_pool" in stats["connection_pools"]
    
    def test_cleanup_all(self):
        """Test cleaning up all components."""
        manager = PerformanceManager()
        
        # Create cache with TTL
        cache = manager.create_cache("test_cache", ttl_seconds=1)
        cache.set("key1", "value1")
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Cleanup
        results = manager.cleanup_all()
        
        assert "cache_test_cache" in results
        assert results["cache_test_cache"] == 1  # One expired entry

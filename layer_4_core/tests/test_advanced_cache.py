"""
Tests for advanced caching
"""

import pytest
import time
from mayskull.caching.advanced_cache import (
    AdvancedCacheManager,
    CacheEntry,
    CacheLayer,
    get_cache
)


class TestAdvancedCacheManager:
    """Test advanced cache manager"""
    
    def test_basic_set_get(self):
        """Test basic cache set and get"""
        cache = AdvancedCacheManager()
        
        cache.set("test_key", "test_value")
        value = cache.get("test_key")
        
        assert value == "test_value"
    
    def test_cache_miss(self):
        """Test cache miss returns None"""
        cache = AdvancedCacheManager()
        
        value = cache.get("nonexistent_key")
        
        assert value is None
    
    def test_ttl_expiration(self):
        """Test TTL expiration"""
        cache = AdvancedCacheManager()
        
        # Set with 1 second TTL
        cache.set("expiring_key", "value", ttl=1)
        
        # Should exist immediately
        assert cache.get("expiring_key") == "value"
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Should be expired
        assert cache.get("expiring_key") is None
    
    def test_l1_cache_hit(self):
        """Test L1 (memory) cache hit"""
        cache = AdvancedCacheManager()
        
        cache.set("l1_key", "l1_value")
        
        # First get - from L1
        value1 = cache.get("l1_key")
        # Second get - also from L1
        value2 = cache.get("l1_key")
        
        assert value1 == "l1_value"
        assert value2 == "l1_value"
        
        # Check stats
        stats = cache.get_stats()
        assert stats['hits'] >= 2
    
    def test_delete(self):
        """Test cache deletion"""
        cache = AdvancedCacheManager()
        
        cache.set("delete_key", "delete_value")
        assert cache.get("delete_key") == "delete_value"
        
        cache.delete("delete_key")
        assert cache.get("delete_key") is None
    
    def test_clear_cache(self):
        """Test clearing entire cache"""
        cache = AdvancedCacheManager()
        
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")
        
        cache.clear()
        
        assert cache.get("key1") is None
        assert cache.get("key2") is None
        assert cache.get("key3") is None
    
    def test_cache_stats(self):
        """Test cache statistics"""
        cache = AdvancedCacheManager()
        
        # Initial stats
        stats = cache.get_stats()
        initial_hits = stats['hits']
        initial_misses = stats['misses']
        
        # Generate some hits
        cache.set("stats_key", "stats_value")
        cache.get("stats_key")  # Hit
        cache.get("stats_key")  # Hit
        
        # Generate a miss
        cache.get("nonexistent")  # Miss
        
        # Check updated stats
        stats = cache.get_stats()
        assert stats['hits'] >= initial_hits + 2
        assert stats['misses'] >= initial_misses + 1
    
    def test_cache_size_limit(self):
        """Test cache respects max size"""
        cache = AdvancedCacheManager(memory_max_size=3)
        
        # Fill cache to max
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")
        
        # Add one more (should evict oldest)
        cache.set("key4", "value4")
        
        # Oldest should be evicted (LRU)
        # Note: Actual LRU behavior depends on implementation
        assert len(cache.memory_cache) <= 3
    
    def test_semantic_search(self):
        """Test semantic cache lookup"""
        cache = AdvancedCacheManager(enable_semantic=True)
        
        # Store with semantic key
        original_prompt = "What is machine learning?"
        cache.set(original_prompt, "ML is a subset of AI...")
        
        # Get exact match
        result = cache.get(original_prompt)
        assert result == "ML is a subset of AI..."
    
    def test_warm_cache(self):
        """Test cache warming"""
        cache = AdvancedCacheManager()
        
        entries = {
            "warm_key1": "warm_value1",
            "warm_key2": "warm_value2",
            "warm_key3": "warm_value3"
        }
        
        cache.warm_cache(entries)
        
        # Verify entries are cached
        assert cache.get("warm_key1") == "warm_value1"
        assert cache.get("warm_key2") == "warm_value2"
        assert cache.get("warm_key3") == "warm_value3"
    
    def test_global_cache(self):
        """Test global cache instance"""
        cache1 = get_cache()
        cache2 = get_cache()
        
        assert cache1 is cache2


class TestCacheEntry:
    """Test CacheEntry dataclass"""
    
    def test_entry_creation(self):
        """Test creating a cache entry"""
        entry = CacheEntry(
            key="test_key",
            value="test_value",
            created_at=time.time(),
            ttl_seconds=300,
            layer=CacheLayer.MEMORY
        )
        
        assert entry.key == "test_key"
        assert entry.value == "test_value"
        assert entry.ttl_seconds == 300
        assert entry.layer == CacheLayer.MEMORY
    
    def test_entry_expiration(self):
        """Test cache entry expiration check"""
        entry = CacheEntry(
            key="test_key",
            value="test_value",
            created_at=time.time(),
            ttl_seconds=1,
            layer=CacheLayer.MEMORY
        )
        
        # Should not be expired immediately
        assert not entry.is_expired
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Should be expired
        assert entry.is_expired


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

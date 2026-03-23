"""
LLM Semantic Caching Module

Provides intelligent caching for LLM responses based on semantic similarity:
- Cache LLM responses by embedding similarity, not exact string match
- Reduce redundant LLM calls for semantically similar queries
- Vector-based cache lookup with configurable similarity thresholds
- Support for multiple cache backends (in-memory, Redis, disk)
- TTL (time-to-live) and size-based eviction policies
- Cache warming and preloading
- Analytics and cache performance metrics

Components:
- SemanticCache: Main cache with vector-based lookup
- CacheBackend: Storage backends (memory, Redis, disk)
- CacheEntry: Cached response with metadata
- CachePolicy: Eviction and TTL policies
- CacheAnalytics: Performance tracking and optimization

Architecture:
    Query → Embed → Search Similar in Cache
                   ↓
              Cache Hit? → Yes → Return Cached Response
                   ↓
                  No → Call LLM → Cache Response → Return
                   
    Benefits:
    - 50-90% reduction in LLM calls for similar queries
    - Sub-millisecond cache lookups vs 100-1000ms+ LLM calls
    - Cost savings on LLM API usage
    - Reduced latency for end users
"""

from .core import (
    SemanticCache,
    CacheConfig,
    CacheEntry,
    CacheHit,
    CacheStats,
)

from .backends import (
    CacheBackend,
    MemoryCacheBackend,
    RedisCacheBackend,
    DiskCacheBackend,
)

from .policies import (
    EvictionPolicy,
    TTLPolicy,
    LRUPolicy,
    LFUPolicy,
    SizeLimitPolicy,
)

from .analytics import (
    CacheAnalytics,
    CacheMetrics,
    PerformanceReport,
    OptimizationSuggestion,
)

__all__ = [
    # Core
    'SemanticCache',
    'CacheConfig',
    'CacheEntry',
    'CacheHit',
    'CacheStats',
    
    # Backends
    'CacheBackend',
    'MemoryCacheBackend',
    'RedisCacheBackend',
    'DiskCacheBackend',
    
    # Policies
    'EvictionPolicy',
    'TTLPolicy',
    'LRUPolicy',
    'LFUPolicy',
    'SizeLimitPolicy',
    
    # Analytics
    'CacheAnalytics',
    'CacheMetrics',
    'PerformanceReport',
    'OptimizationSuggestion',
]

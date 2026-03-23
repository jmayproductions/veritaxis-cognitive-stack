"""
Semantic Cache Adapter
======================

Adapter for semantic caching capabilities from integrations and S_TIER_LLM_CORE.rag.advanced.

This adapter provides lazy loading of semantic cache implementations with graceful
degradation when dependencies are not available.

Example:
    ```python
    from S_TIER_LLM_CORE.adapters import SemanticCacheAdapter
    
    adapter = SemanticCacheAdapter()
    
    if adapter.is_available():
        # Cache a response
        await adapter.cache_set("What is Python?", "Python is...", embedding=[...])
        
        # Retrieve from cache
        result = await adapter.cache_get("What's Python?", embedding=[...])
        if result.hit:
            print(f"Cache hit! Similarity: {result.similarity:.3f}")
            print(f"Response: {result.response}")
    ```
"""

from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

from .base import BaseAdapter, DependencyNotFoundError, InitializationError


logger = logging.getLogger(__name__)


# Data structures for semantic cache
@dataclass
class CacheResult:
    """Result from cache lookup."""
    hit: bool
    response: Optional[str] = None
    similarity: float = 0.0
    metadata: Optional[Dict[str, Any]] = None
    lookup_time_ms: float = 0.0
    savings_ms: float = 0.0


@dataclass
class CacheStatistics:
    """Cache performance statistics."""
    total_queries: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    total_entries: int = 0
    hit_rate: float = 0.0
    avg_similarity: float = 0.0
    total_time_saved_ms: float = 0.0
    total_tokens_saved: int = 0


class SemanticCacheAdapter(BaseAdapter):
    """
    Adapter for semantic caching.
    
    Wraps semantic cache implementations from:
    - integrations.semantic_cache_adapter.SemanticCache (primary)
    - S_TIER_LLM_CORE.rag.advanced.caching.SemanticCache (fallback)
    
    Features:
    - Lazy loading of cache implementation
    - Multiple backend support (in-memory, Redis, disk)
    - Semantic similarity-based retrieval
    - Performance statistics tracking
    - Graceful degradation when dependencies unavailable
    """
    
    def _get_module_name(self) -> str:
        """Get the module name for error messages."""
        return "semantic_cache"
    
    def _load_implementation(self) -> Any:
        """
        Lazy load semantic cache implementation.
        
        Tries:
        1. integrations.semantic_cache_adapter.SemanticCache (full-featured)
        2. S_TIER_LLM_CORE.rag.advanced.caching.SemanticCache (fallback)
        
        Returns:
            SemanticCache implementation
            
        Raises:
            DependencyNotFoundError: If no implementation available
        """
        # Try integrations first (full-featured version)
        try:
            from integrations.semantic_cache_adapter import SemanticCache
            logger.info("Loaded SemanticCache from integrations")
            return SemanticCache(**self._config)
        except ImportError as e:
            logger.debug(f"integrations.semantic_cache_adapter not available: {e}")
        
        # Try S_TIER_LLM_CORE fallback
        try:
            from S_TIER_LLM_CORE.rag.advanced.caching import SemanticCache
            logger.info("Loaded SemanticCache from S_TIER_LLM_CORE.rag.advanced")
            
            # Convert config to S_TIER format
            s_tier_config = self._convert_config_to_s_tier()
            return SemanticCache(**s_tier_config)
        except ImportError as e:
            logger.debug(f"S_TIER_LLM_CORE.rag.advanced.caching not available: {e}")
        
        raise DependencyNotFoundError(
            "No semantic cache implementation found. "
            "Install integrations or ensure S_TIER_LLM_CORE.rag.advanced is available.",
            module_name="semantic_cache",
            install_cmd="pip install semantic-cache"
        )
    
    def _convert_config_to_s_tier(self) -> Dict[str, Any]:
        """Convert integrations config to S_TIER config format."""
        config = {}
        
        # Map common config keys
        if 'similarity_threshold' in self._config:
            config['similarity_threshold'] = self._config['similarity_threshold']
        if 'max_cache_size' in self._config:
            config['max_size'] = self._config['max_cache_size']
        if 'ttl_seconds' in self._config:
            config['ttl'] = timedelta(seconds=self._config['ttl_seconds'])
        
        return config
    
    async def cache_get(
        self,
        query: str,
        embedding: Optional[List[float]] = None
    ) -> CacheResult:
        """
        Retrieve cached response for query.
        
        Args:
            query: Query string to lookup
            embedding: Optional pre-computed query embedding
            
        Returns:
            CacheResult with hit status and response
            
        Raises:
            InitializationError: If cache implementation fails
        """
        impl = self._get_implementation()
        
        try:
            # Try integrations API first
            if hasattr(impl, 'get'):
                result = await impl.get(query)
                
                if result and hasattr(result, 'hit'):
                    # integrations.SemanticCache returns CacheHit
                    return CacheResult(
                        hit=result.hit,
                        response=result.response,
                        similarity=getattr(result, 'similarity', 0.0),
                        metadata=getattr(result.entry, 'metadata', None) if result.entry else None,
                        lookup_time_ms=getattr(result, 'lookup_time_ms', 0.0),
                        savings_ms=getattr(result, 'savings_ms', 0.0)
                    )
                else:
                    # S_TIER_LLM_CORE.rag.advanced returns CacheEntry or None
                    if result:
                        return CacheResult(
                            hit=True,
                            response=None,  # S_TIER cache stores results, not responses
                            similarity=1.0,  # Exact match
                            metadata={'results': result.results},
                            lookup_time_ms=0.0,
                            savings_ms=0.0
                        )
                    else:
                        return CacheResult(hit=False)
            
            return CacheResult(hit=False)
            
        except Exception as e:
            logger.error(f"Cache lookup failed: {e}")
            raise InitializationError(f"Cache lookup failed: {e}")
    
    async def cache_set(
        self,
        query: str,
        response: str,
        embedding: Optional[List[float]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        response_tokens: int = 0,
        response_time_ms: float = 0.0,
        model: str = ""
    ) -> None:
        """
        Store response in cache.
        
        Args:
            query: Original query string
            response: LLM response to cache
            embedding: Optional pre-computed query embedding
            metadata: Optional metadata to store
            response_tokens: Number of tokens in response
            response_time_ms: Time taken to generate response
            model: Model used for response
            
        Raises:
            InitializationError: If cache implementation fails
        """
        impl = self._get_implementation()
        
        try:
            # Try integrations API
            if hasattr(impl, 'set'):
                await impl.set(
                    query=query,
                    response=response,
                    query_embedding=embedding or [],
                    metadata=metadata or {},
                    response_tokens=response_tokens,
                    response_time_ms=response_time_ms,
                    model=model
                )
            # Try S_TIER_LLM_CORE API
            elif hasattr(impl, 'put'):
                # S_TIER API expects results list
                results = [{'response': response, 'metadata': metadata or {}}]
                impl.put(
                    query=query,
                    results=results,
                    query_embedding=embedding
                )
            else:
                logger.warning("Cache implementation has no set/put method")
                
        except Exception as e:
            logger.error(f"Cache set failed: {e}")
            raise InitializationError(f"Cache set failed: {e}")
    
    def get_statistics(self) -> CacheStatistics:
        """
        Get cache performance statistics.
        
        Returns:
            CacheStatistics with performance metrics
        """
        impl = self._get_implementation()
        
        # Try integrations API
        if hasattr(impl, 'stats'):
            stats = impl.stats
            return CacheStatistics(
                total_queries=getattr(stats, 'total_queries', 0),
                cache_hits=getattr(stats, 'cache_hits', 0),
                cache_misses=getattr(stats, 'cache_misses', 0),
                total_entries=getattr(stats, 'total_entries', 0),
                hit_rate=getattr(stats, 'hit_rate', 0.0),
                avg_similarity=getattr(stats, 'avg_similarity', 0.0),
                total_time_saved_ms=getattr(stats, 'total_time_saved_ms', 0.0),
                total_tokens_saved=getattr(stats, 'total_tokens_saved', 0)
            )
        
        # Try S_TIER_LLM_CORE API
        if hasattr(impl, 'hits') and hasattr(impl, 'misses'):
            total = impl.hits + impl.misses
            hit_rate = impl.hits / total if total > 0 else 0.0
            
            return CacheStatistics(
                total_queries=total,
                cache_hits=impl.hits,
                cache_misses=impl.misses,
                total_entries=len(getattr(impl, 'cache', {})),
                hit_rate=hit_rate,
                avg_similarity=0.0,
                total_time_saved_ms=0.0,
                total_tokens_saved=0
            )
        
        return CacheStatistics()
    
    def clear_cache(self) -> None:
        """Clear all cached entries."""
        impl = self._get_implementation()
        
        if hasattr(impl, 'clear'):
            impl.clear()
        elif hasattr(impl, 'cache'):
            impl.cache.clear()
            if hasattr(impl, 'stats'):
                # Reset stats
                impl.stats.total_entries = 0
        else:
            logger.warning("Cache implementation has no clear method")
    
    def evict_expired(self) -> int:
        """
        Evict expired entries from cache.
        
        Returns:
            Number of entries evicted
        """
        impl = self._get_implementation()
        
        # Try integrations API
        if hasattr(impl, 'evict_expired'):
            return impl.evict_expired()
        
        # Manual eviction for S_TIER_LLM_CORE
        if hasattr(impl, 'cache'):
            expired_keys = [
                key for key, entry in impl.cache.items()
                if hasattr(entry, 'is_expired') and entry.is_expired()
            ]
            
            for key in expired_keys:
                del impl.cache[key]
            
            return len(expired_keys)
        
        return 0
    
    def get_cache_size(self) -> int:
        """
        Get current number of cached entries.
        
        Returns:
            Number of entries in cache
        """
        impl = self._get_implementation()
        
        if hasattr(impl, 'cache'):
            return len(impl.cache)
        
        return 0


__all__ = ['SemanticCacheAdapter', 'CacheResult', 'CacheStatistics']

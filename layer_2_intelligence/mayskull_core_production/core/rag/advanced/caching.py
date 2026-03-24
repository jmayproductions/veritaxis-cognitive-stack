"""
Semantic Caching
================

Caches embeddings and retrieval results for faster subsequent queries.
Uses semantic similarity to match queries to cached results.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import hashlib


class CacheStrategy(Enum):
    """Cache strategies."""
    EXACT_MATCH = "exact_match"  # Exact query match
    SEMANTIC_MATCH = "semantic_match"  # Semantic similarity
    HYBRID = "hybrid"  # Both exact and semantic


@dataclass
class CacheEntry:
    """A cache entry."""
    query: str
    query_hash: str
    results: List[Dict[str, Any]]
    embedding: Optional[List[float]] = None
    timestamp: datetime = field(default_factory=datetime.now)
    hit_count: int = 0
    ttl: Optional[timedelta] = None
    
    def is_expired(self) -> bool:
        """Check if entry is expired."""
        if self.ttl is None:
            return False
        return datetime.now() - self.timestamp > self.ttl
    
    def increment_hits(self):
        """Increment hit counter."""
        self.hit_count += 1


class SemanticCache:
    """
    Semantic cache for retrieval results.
    
    Example:
        ```python
        cache = SemanticCache(
            strategy=CacheStrategy.EXACT_MATCH,
            ttl=timedelta(hours=24)
        )
        
        # Cache results
        cache.put("machine learning basics", results, embedding)
        
        # Retrieve from cache
        cached = cache.get("machine learning basics")
        
        if cached:
            print(f"Cache hit! {len(cached.results)} results")
        else:
            # Perform actual retrieval
            results = retriever.search(query)
            cache.put(query, results)
        ```
    """
    
    def __init__(
        self,
        strategy: CacheStrategy = CacheStrategy.EXACT_MATCH,
        max_size: int = 1000,
        ttl: Optional[timedelta] = None,
        similarity_threshold: float = 0.95
    ):
        self.strategy = strategy
        self.max_size = max_size
        self.ttl = ttl  # Time to live for entries
        self.similarity_threshold = similarity_threshold
        
        self.cache: Dict[str, CacheEntry] = {}
        self.hits = 0
        self.misses = 0
    
    def get(
        self,
        query: str,
        query_embedding: Optional[List[float]] = None
    ) -> Optional[CacheEntry]:
        """
        Get cached results for query.
        
        Args:
            query: Query string
            query_embedding: Optional embedding for semantic matching
            
        Returns:
            CacheEntry if found, None otherwise
        """
        # Try exact match
        query_hash = self._hash_query(query)
        
        if query_hash in self.cache:
            entry = self.cache[query_hash]
            
            if not entry.is_expired():
                entry.increment_hits()
                self.hits += 1
                return entry
            else:
                # Remove expired entry
                del self.cache[query_hash]
        
        # Try semantic match if enabled and embedding provided
        if (self.strategy in (CacheStrategy.SEMANTIC_MATCH, CacheStrategy.HYBRID)
            and query_embedding is not None):
            
            best_match = self._find_semantic_match(query_embedding)
            
            if best_match:
                best_match.increment_hits()
                self.hits += 1
                return best_match
        
        self.misses += 1
        return None
    
    def put(
        self,
        query: str,
        results: List[Dict[str, Any]],
        query_embedding: Optional[List[float]] = None
    ):
        """
        Cache results for query.
        
        Args:
            query: Query string
            results: Retrieved results
            query_embedding: Optional embedding for semantic matching
        """
        query_hash = self._hash_query(query)
        
        # Evict if at capacity
        if len(self.cache) >= self.max_size and query_hash not in self.cache:
            self._evict_lru()
        
        entry = CacheEntry(
            query=query,
            query_hash=query_hash,
            results=results,
            embedding=query_embedding,
            ttl=self.ttl
        )
        
        self.cache[query_hash] = entry
    
    def clear(self):
        """Clear all cache entries."""
        self.cache.clear()
        self.hits = 0
        self.misses = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self.hits + self.misses
        hit_rate = self.hits / total_requests if total_requests > 0 else 0.0
        
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": hit_rate,
            "total_requests": total_requests
        }
    
    def _hash_query(self, query: str) -> str:
        """Create hash of query for exact matching."""
        return hashlib.sha256(query.lower().strip().encode()).hexdigest()
    
    def _find_semantic_match(
        self,
        query_embedding: List[float]
    ) -> Optional[CacheEntry]:
        """Find semantically similar cached entry."""
        best_similarity = 0.0
        best_entry = None
        
        for entry in self.cache.values():
            if entry.embedding is None:
                continue
            
            if entry.is_expired():
                continue
            
            similarity = self._cosine_similarity(query_embedding, entry.embedding)
            
            if similarity > best_similarity and similarity >= self.similarity_threshold:
                best_similarity = similarity
                best_entry = entry
        
        return best_entry
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = sum(a * a for a in vec1) ** 0.5
        norm2 = sum(b * b for b in vec2) ** 0.5
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _evict_lru(self):
        """Evict least recently used entry."""
        if not self.cache:
            return
        
        # Find entry with oldest timestamp and lowest hit count
        lru_key = min(
            self.cache.keys(),
            key=lambda k: (self.cache[k].hit_count, self.cache[k].timestamp)
        )
        
        del self.cache[lru_key]


__all__ = ['SemanticCache', 'CacheEntry', 'CacheStrategy']

"""
Semantic Cache Core Implementation

Provides vector-based caching for LLM responses with semantic similarity matching.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Callable
from enum import Enum
import time
import hashlib
from datetime import datetime, timedelta


class SimilarityMetric(Enum):
    """Metrics for measuring query similarity"""
    COSINE = "cosine"
    DOT_PRODUCT = "dot_product"
    EUCLIDEAN = "euclidean"
    MANHATTAN = "manhattan"


@dataclass
class CacheConfig:
    """Configuration for semantic cache"""
    similarity_threshold: float = 0.85  # Min similarity to consider a cache hit
    max_cache_size: int = 10000  # Maximum number of cached entries
    ttl_seconds: int = 3600  # Time-to-live (1 hour default)
    enable_ttl: bool = True
    similarity_metric: SimilarityMetric = SimilarityMetric.COSINE
    embedding_model: Optional[str] = None  # Name of embedding model
    backend: str = "memory"  # memory, redis, disk
    enable_analytics: bool = True
    cache_warming: bool = False  # Preload common queries
    compression: bool = False  # Compress cached responses
    


@dataclass
class CacheEntry:
    """Single cached LLM response"""
    query: str
    query_embedding: List[float]
    response: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    last_accessed: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    ttl_expires_at: Optional[datetime] = None
    cache_key: str = field(default="", init=False)
    response_tokens: int = 0
    response_time_ms: float = 0.0
    model: Optional[str] = None
    temperature: float = 0.7
    
    def __post_init__(self):
        """Generate cache key from query"""
        self.cache_key = hashlib.sha256(self.query.encode()).hexdigest()[:16]
    
    def is_expired(self) -> bool:
        """Check if entry has expired"""
        if self.ttl_expires_at is None:
            return False
        return datetime.now() > self.ttl_expires_at
    
    def access(self):
        """Mark entry as accessed"""
        self.last_accessed = datetime.now()
        self.access_count += 1
    
    def age_seconds(self) -> float:
        """Get age in seconds"""
        return (datetime.now() - self.created_at).total_seconds()


@dataclass
class CacheHit:
    """Result of cache lookup"""
    hit: bool
    response: Optional[str] = None
    similarity: float = 0.0
    entry: Optional[CacheEntry] = None
    lookup_time_ms: float = 0.0
    savings_ms: float = 0.0  # Time saved by not calling LLM
    


@dataclass
class CacheStats:
    """Cache performance statistics"""
    total_queries: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    total_entries: int = 0
    avg_similarity: float = 0.0
    avg_lookup_time_ms: float = 0.0
    total_time_saved_ms: float = 0.0
    total_tokens_saved: int = 0
    evictions: int = 0
    expired: int = 0
    
    @property
    def hit_rate(self) -> float:
        """Calculate cache hit rate"""
        if self.total_queries == 0:
            return 0.0
        return self.cache_hits / self.total_queries
    
    @property
    def miss_rate(self) -> float:
        """Calculate cache miss rate"""
        return 1.0 - self.hit_rate


class SemanticCache:
    """
    Semantic cache for LLM responses using vector similarity.
    
    Instead of exact string matching, uses embedding similarity to detect
    semantically similar queries and return cached responses.
    
    Example:
        cache = SemanticCache()
        
        # First query - cache miss, calls LLM
        response1 = cache.get_or_compute(
            query="What is machine learning?",
            compute_fn=lambda q: llm.generate(q)
        )
        
        # Similar query - cache hit!
        response2 = cache.get_or_compute(
            query="Can you explain machine learning?",  # Different words, same meaning
            compute_fn=lambda q: llm.generate(q)
        )
        # Returns cached response without calling LLM
    """
    
    def __init__(
        self,
        config: Optional[CacheConfig] = None,
        embedding_fn: Optional[Callable[[str], List[float]]] = None,
        backend: Optional[Any] = None
    ):
        """
        Initialize semantic cache.
        
        Args:
            config: Cache configuration
            embedding_fn: Function to generate embeddings for queries
            backend: Cache backend (memory, Redis, disk)
        """
        self.config = config or CacheConfig()
        self.embedding_fn = embedding_fn or self._default_embedding
        self.backend = backend
        
        # In-memory cache as fallback
        self.cache: Dict[str, CacheEntry] = {}
        
        # Statistics
        self.stats = CacheStats()
        
        # Performance tracking
        self.query_times: List[float] = []
        self.hit_similarities: List[float] = []
    
    def _default_embedding(self, text: str) -> List[float]:
        """
        Default embedding using simple TF-IDF-like approach.
        
        Note: In production, use a real embedding model like:
        - sentence-transformers
        - OpenAI embeddings
        - Cohere embeddings
        """
        # Simple word-based embedding (placeholder)
        # In production, replace with actual embedding model
        words = text.lower().split()
        vocab = sorted(set(words))
        
        # Create simple bag-of-words vector
        embedding = []
        for word in vocab[:100]:  # Limit to 100 dimensions
            embedding.append(words.count(word) / len(words))
        
        # Pad to fixed size
        while len(embedding) < 100:
            embedding.append(0.0)
        
        return embedding[:100]
    
    def _compute_similarity(
        self,
        embedding1: List[float],
        embedding2: List[float]
    ) -> float:
        """
        Compute similarity between two embeddings.
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        if self.config.similarity_metric == SimilarityMetric.COSINE:
            return self._cosine_similarity(embedding1, embedding2)
        elif self.config.similarity_metric == SimilarityMetric.DOT_PRODUCT:
            return self._dot_product(embedding1, embedding2)
        elif self.config.similarity_metric == SimilarityMetric.EUCLIDEAN:
            return self._euclidean_similarity(embedding1, embedding2)
        else:  # MANHATTAN
            return self._manhattan_similarity(embedding1, embedding2)
    
    def _cosine_similarity(
        self,
        vec1: List[float],
        vec2: List[float]
    ) -> float:
        """Cosine similarity between two vectors"""
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def _dot_product(self, vec1: List[float], vec2: List[float]) -> float:
        """Dot product (normalized to 0-1)"""
        dot = sum(a * b for a, b in zip(vec1, vec2))
        # Normalize to [0, 1] range
        return max(0.0, min(1.0, (dot + 1) / 2))
    
    def _euclidean_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Euclidean distance converted to similarity"""
        distance = sum((a - b) ** 2 for a, b in zip(vec1, vec2)) ** 0.5
        # Convert distance to similarity (smaller distance = higher similarity)
        return 1.0 / (1.0 + distance)
    
    def _manhattan_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Manhattan distance converted to similarity"""
        distance = sum(abs(a - b) for a, b in zip(vec1, vec2))
        return 1.0 / (1.0 + distance)
    
    def _find_similar(self, query_embedding: List[float]) -> Optional[CacheEntry]:
        """
        Find most similar cached entry.
        
        Args:
            query_embedding: Embedding of the query
            
        Returns:
            Most similar cache entry if above threshold, else None
        """
        best_entry = None
        best_similarity = 0.0
        
        for entry in self.cache.values():
            # Skip expired entries
            if self.config.enable_ttl and entry.is_expired():
                continue
            
            similarity = self._compute_similarity(
                query_embedding,
                entry.query_embedding
            )
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_entry = entry
        
        # Only return if above threshold
        if best_similarity >= self.config.similarity_threshold:
            return best_entry
        
        return None
    
    def get(self, query: str) -> CacheHit:
        """
        Get cached response for query.
        
        Args:
            query: Query string
            
        Returns:
            CacheHit with result
        """
        start_time = time.time()
        
        # Generate embedding
        query_embedding = self.embedding_fn(query)
        
        # Find similar entry
        entry = self._find_similar(query_embedding)
        
        lookup_time = (time.time() - start_time) * 1000
        
        # Update stats
        self.stats.total_queries += 1
        self.query_times.append(lookup_time)
        
        if entry is not None:
            # Cache hit!
            entry.access()
            self.stats.cache_hits += 1
            
            similarity = self._compute_similarity(query_embedding, entry.query_embedding)
            self.hit_similarities.append(similarity)
            
            # Calculate time saved
            savings = entry.response_time_ms if entry.response_time_ms > 0 else 500
            self.stats.total_time_saved_ms += savings
            self.stats.total_tokens_saved += entry.response_tokens
            
            return CacheHit(
                hit=True,
                response=entry.response,
                similarity=similarity,
                entry=entry,
                lookup_time_ms=lookup_time,
                savings_ms=savings
            )
        else:
            # Cache miss
            self.stats.cache_misses += 1
            return CacheHit(
                hit=False,
                lookup_time_ms=lookup_time
            )
    
    def put(
        self,
        query: str,
        response: str,
        metadata: Optional[Dict[str, Any]] = None,
        response_time_ms: float = 0.0,
        response_tokens: int = 0,
        model: Optional[str] = None
    ) -> CacheEntry:
        """
        Cache a response.
        
        Args:
            query: Query string
            response: LLM response
            metadata: Additional metadata
            response_time_ms: Time taken to generate response
            response_tokens: Number of tokens in response
            model: Model name used
            
        Returns:
            Created cache entry
        """
        # Generate embedding
        query_embedding = self.embedding_fn(query)
        
        # Create entry
        entry = CacheEntry(
            query=query,
            query_embedding=query_embedding,
            response=response,
            metadata=metadata or {},
            response_time_ms=response_time_ms,
            response_tokens=response_tokens,
            model=model
        )
        
        # Set TTL
        if self.config.enable_ttl:
            entry.ttl_expires_at = datetime.now() + timedelta(seconds=self.config.ttl_seconds)
        
        # Check cache size limit
        if len(self.cache) >= self.config.max_cache_size:
            self._evict_entry()
        
        # Store
        self.cache[entry.cache_key] = entry
        self.stats.total_entries = len(self.cache)
        
        return entry
    
    def _evict_entry(self):
        """Evict an entry to make room (LRU policy)"""
        if not self.cache:
            return
        
        # Find least recently used
        oldest_entry = min(
            self.cache.values(),
            key=lambda e: e.last_accessed
        )
        
        del self.cache[oldest_entry.cache_key]
        self.stats.evictions += 1
    
    def get_or_compute(
        self,
        query: str,
        compute_fn: Callable[[str], str],
        metadata: Optional[Dict[str, Any]] = None,
        model: Optional[str] = None
    ) -> str:
        """
        Get from cache or compute if not found.
        
        This is the main method to use for caching LLM responses.
        
        Args:
            query: Query string
            compute_fn: Function to call if cache miss (e.g., LLM generation)
            metadata: Additional metadata to store
            model: Model name
            
        Returns:
            Response (from cache or newly computed)
        """
        # Try cache first
        hit = self.get(query)
        
        if hit.hit:
            return hit.response
        
        # Cache miss - compute response
        start_time = time.time()
        response = compute_fn(query)
        compute_time = (time.time() - start_time) * 1000
        
        # Estimate tokens (rough approximation)
        response_tokens = len(response.split())
        
        # Cache the response
        self.put(
            query=query,
            response=response,
            metadata=metadata,
            response_time_ms=compute_time,
            response_tokens=response_tokens,
            model=model
        )
        
        return response
    
    def invalidate(self, query: str):
        """Invalidate cached entry for query"""
        query_embedding = self.embedding_fn(query)
        entry = self._find_similar(query_embedding)
        if entry:
            del self.cache[entry.cache_key]
            self.stats.total_entries = len(self.cache)
    
    def clear(self):
        """Clear entire cache"""
        self.cache.clear()
        self.stats.total_entries = 0
    
    def cleanup_expired(self):
        """Remove expired entries"""
        if not self.config.enable_ttl:
            return
        
        expired_keys = [
            key for key, entry in self.cache.items()
            if entry.is_expired()
        ]
        
        for key in expired_keys:
            del self.cache[key]
            self.stats.expired += 1
        
        self.stats.total_entries = len(self.cache)
    
    def get_stats(self) -> CacheStats:
        """Get cache statistics"""
        # Update averages
        if self.query_times:
            self.stats.avg_lookup_time_ms = sum(self.query_times) / len(self.query_times)
        
        if self.hit_similarities:
            self.stats.avg_similarity = sum(self.hit_similarities) / len(self.hit_similarities)
        
        return self.stats
    
    def warm_cache(self, common_queries: List[tuple[str, str]]):
        """
        Preload cache with common queries.
        
        Args:
            common_queries: List of (query, response) tuples
        """
        for query, response in common_queries:
            self.put(query, response)
    
    def export_cache(self) -> List[Dict[str, Any]]:
        """Export cache entries for persistence"""
        return [
            {
                'query': entry.query,
                'response': entry.response,
                'metadata': entry.metadata,
                'created_at': entry.created_at.isoformat(),
                'access_count': entry.access_count,
            }
            for entry in self.cache.values()
        ]
    
    def import_cache(self, entries: List[Dict[str, Any]]):
        """Import previously exported cache entries"""
        for entry_dict in entries:
            self.put(
                query=entry_dict['query'],
                response=entry_dict['response'],
                metadata=entry_dict.get('metadata', {})
            )

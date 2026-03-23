# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Vector Memory
# ═══════════════════════════════════════════════════════════════════════════════
# Embedding-based semantic memory with similarity search.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, Tuple

from .base_memory import (
    BaseMemory,
    MemoryEntry,
    MemoryConfig,
    MemoryType,
    RetrievalResult,
)

from ..core import Err, MemoryStorageError


# ═══════════════════════════════════════════════════════════════════════════════
# VECTOR OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════

def cosine_similarity(a: List[float], b: List[float]) -> float:
    """Calculate cosine similarity between two vectors."""
    if len(a) != len(b) or len(a) == 0:
        return 0.0
    
    dot_product = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
    
    return dot_product / (norm_a * norm_b)


def normalize_vector(v: List[float]) -> List[float]:
    """Normalize a vector to unit length."""
    norm = math.sqrt(sum(x * x for x in v))
    if norm == 0:
        return v
    return [x / norm for x in v]


# ═══════════════════════════════════════════════════════════════════════════════
# EMBEDDING PROVIDER INTERFACE
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class EmbeddingResult:
    """Result from embedding generation."""
    embedding: List[float]
    model: str
    token_count: int = 0


# Default embedder type
EmbedderFunc = Callable[[str], List[float]]
AsyncEmbedderFunc = Callable[[str], Any]  # Returns awaitable


# ═══════════════════════════════════════════════════════════════════════════════
# VECTOR MEMORY IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

class VectorMemory(BaseMemory):
    """
    Vector-based semantic memory with similarity search.
    
    Features:
    - Embedding-based semantic search
    - Cosine similarity ranking
    - Optional external vector store backends
    - Hybrid search (vector + keyword)
    
    Example:
        async def embed(text: str) -> List[float]:
            # Call embedding API
            return embedding_vector
            
        memory = VectorMemory(embedder=embed)
        async with memory.lifecycle() as m:
            await m.store("Python is a programming language")
            results = await m.retrieve("What languages are available?")
    """
    
    MODULE_NAME: ClassVar[str] = "VectorMemory"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"memory", "vector_memory", "semantic_search"}
    
    def __init__(
        self,
        embedder: Optional[AsyncEmbedderFunc] = None,
        embedding_dimensions: int = 1536,
        memory_config: Optional[MemoryConfig] = None,
        **kwargs,
    ):
        """
        Initialize vector memory.
        
        Args:
            embedder: Async function to generate embeddings
            embedding_dimensions: Expected embedding dimensions
            memory_config: Memory configuration
            **kwargs: Additional BaseModule arguments
        """
        config = memory_config or MemoryConfig(
            memory_type=MemoryType.VECTOR,
            max_entries=100000,
            auto_cleanup=True,
        )
        
        super().__init__(memory_config=config, **kwargs)
        
        self._embedder = embedder
        self._embedding_dimensions = embedding_dimensions
        self._storage: Dict[str, MemoryEntry] = {}
        self._vectors: Dict[str, List[float]] = {}
        self._lock = asyncio.Lock()
    
    def set_embedder(self, embedder: AsyncEmbedderFunc) -> None:
        """Set or update the embedding function."""
        self._embedder = embedder
    
    async def _get_embedding(self, text: str) -> List[float]:
        """Get embedding for text."""
        if self._embedder is None:
            raise MemoryStorageError("No embedder configured")
        
        result = self._embedder(text)
        if asyncio.iscoroutine(result):
            embedding = await result
        else:
            embedding = result
        
        # Handle different return types
        if isinstance(embedding, list):
            return embedding
        elif hasattr(embedding, 'embedding'):
            return embedding.embedding
        else:
            return list(embedding)
    
    async def _store(self, entry: MemoryEntry) -> None:
        """Store an entry with its embedding."""
        async with self._lock:
            # Generate embedding if not provided
            if entry.embedding is None:
                entry.embedding = await self._get_embedding(entry.content)
            
            # Normalize for cosine similarity
            entry.embedding = normalize_vector(entry.embedding)
            
            self._storage[entry.id] = entry
            self._vectors[entry.id] = entry.embedding
    
    async def _retrieve(
        self,
        query: str,
        limit: int,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[RetrievalResult]:
        """Retrieve entries using semantic similarity."""
        # Get query embedding
        query_embedding = await self._get_embedding(query)
        query_embedding = normalize_vector(query_embedding)
        
        async with self._lock:
            results: List[Tuple[str, float]] = []
            
            for entry_id, vector in self._vectors.items():
                entry = self._storage.get(entry_id)
                if entry is None or entry.is_expired:
                    continue
                
                # Apply metadata filters
                if filters:
                    skip = False
                    for key, value in filters.items():
                        if entry.metadata.get(key) != value:
                            skip = True
                            break
                    if skip:
                        continue
                
                # Calculate similarity
                score = cosine_similarity(query_embedding, vector)
                
                # Boost by importance
                boosted_score = score * 0.8 + entry.importance * 0.2
                
                results.append((entry_id, boosted_score))
            
            # Sort by score
            results.sort(key=lambda x: x[1], reverse=True)
            
            # Build result list
            output: List[RetrievalResult] = []
            for entry_id, score in results[:limit]:
                entry = self._storage[entry_id]
                output.append(RetrievalResult(
                    entry=entry,
                    score=score,
                    match_type="semantic",
                ))
            
            return output
    
    async def _get(self, entry_id: str) -> Optional[MemoryEntry]:
        """Get a specific entry by ID."""
        async with self._lock:
            entry = self._storage.get(entry_id)
            if entry and not entry.is_expired:
                return entry
            return None
    
    async def _update(self, entry: MemoryEntry) -> None:
        """Update an entry, re-embedding if content changed."""
        async with self._lock:
            old_entry = self._storage.get(entry.id)
            
            # Re-embed if content changed
            if old_entry and old_entry.content != entry.content:
                entry.embedding = await self._get_embedding(entry.content)
                entry.embedding = normalize_vector(entry.embedding)
                self._vectors[entry.id] = entry.embedding
            
            self._storage[entry.id] = entry
    
    async def _delete(self, entry_id: str) -> bool:
        """Delete an entry."""
        async with self._lock:
            if entry_id in self._storage:
                del self._storage[entry_id]
                del self._vectors[entry_id]
                return True
            return False
    
    async def _clear(self) -> int:
        """Clear all entries."""
        async with self._lock:
            count = len(self._storage)
            self._storage.clear()
            self._vectors.clear()
            return count
    
    async def _cleanup_expired(self) -> int:
        """Remove expired entries."""
        async with self._lock:
            expired_ids = [
                entry_id for entry_id, entry in self._storage.items()
                if entry.is_expired
            ]
            
            for entry_id in expired_ids:
                del self._storage[entry_id]
                if entry_id in self._vectors:
                    del self._vectors[entry_id]
            
            self._memory_metrics.entry_count = len(self._storage)
            
            return len(expired_ids)
    
    async def find_similar(
        self,
        entry_id: str,
        limit: int = 10,
    ) -> List[RetrievalResult]:
        """Find entries similar to a given entry."""
        async with self._lock:
            if entry_id not in self._vectors:
                return []
            
            query_vector = self._vectors[entry_id]
            results: List[Tuple[str, float]] = []
            
            for other_id, vector in self._vectors.items():
                if other_id == entry_id:
                    continue
                
                entry = self._storage.get(other_id)
                if entry is None or entry.is_expired:
                    continue
                
                score = cosine_similarity(query_vector, vector)
                results.append((other_id, score))
            
            results.sort(key=lambda x: x[1], reverse=True)
            
            output: List[RetrievalResult] = []
            for eid, score in results[:limit]:
                output.append(RetrievalResult(
                    entry=self._storage[eid],
                    score=score,
                    match_type="similar",
                ))
            
            return output
    
    async def cluster(
        self,
        n_clusters: int = 5,
    ) -> Dict[int, List[MemoryEntry]]:
        """
        Simple k-means clustering of entries.
        
        Note: This is a basic implementation. For production,
        consider using sklearn or other optimized libraries.
        """
        async with self._lock:
            if len(self._storage) < n_clusters:
                return {0: list(self._storage.values())}
            
            # Get all vectors
            entry_ids = list(self._vectors.keys())
            vectors = [self._vectors[eid] for eid in entry_ids]
            
            # Simple k-means (10 iterations)
            import random
            
            # Initialize centroids randomly
            centroid_indices = random.sample(range(len(vectors)), n_clusters)
            centroids = [vectors[i].copy() for i in centroid_indices]
            
            assignments: List[int] = [0] * len(vectors)
            
            for _ in range(10):
                # Assign points to nearest centroid
                for i, vector in enumerate(vectors):
                    best_cluster = 0
                    best_sim = -1
                    for c, centroid in enumerate(centroids):
                        sim = cosine_similarity(vector, centroid)
                        if sim > best_sim:
                            best_sim = sim
                            best_cluster = c
                    assignments[i] = best_cluster
                
                # Update centroids
                for c in range(n_clusters):
                    cluster_vectors = [
                        vectors[i] for i in range(len(vectors))
                        if assignments[i] == c
                    ]
                    if cluster_vectors:
                        dim = len(centroids[c])
                        centroids[c] = [
                            sum(v[d] for v in cluster_vectors) / len(cluster_vectors)
                            for d in range(dim)
                        ]
            
            # Build result
            clusters: Dict[int, List[MemoryEntry]] = {c: [] for c in range(n_clusters)}
            for i, cluster_id in enumerate(assignments):
                entry = self._storage.get(entry_ids[i])
                if entry:
                    clusters[cluster_id].append(entry)
            
            return clusters

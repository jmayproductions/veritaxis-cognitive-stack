#!/usr/bin/env python3
"""
MemoryCore - Vector Memory
==========================

Embedding-based memory with similarity search and retrieval.
"""

from typing import Dict, List, Optional, Tuple
import numpy as np
from datetime import datetime

from .schemas import (
    MemoryEntry,
    MemoryMetadata,
    MemoryType,
    MemoryScope,
    MemoryPriority,
)


class VectorMemory:
    """
    Vector memory implementation with similarity search.
    
    Features:
    - Embedding storage
    - Cosine similarity search
    - Approximate nearest neighbors
    - Batch retrieval
    - Multi-modal support
    """
    
    def __init__(
        self,
        dimension: int = 1536,  # OpenAI ada-002 dimension
        max_entries: int = 100000,
    ):
        """
        Initialize vector memory.
        
        Args:
            dimension: Embedding dimension
            max_entries: Maximum entries
        """
        self.dimension = dimension
        self.max_entries = max_entries
        
        # Storage
        self._entries: Dict[str, MemoryEntry] = {}
        self._embeddings: Dict[str, np.ndarray] = {}
        
        # Index for fast similarity search
        self._embedding_matrix: Optional[np.ndarray] = None
        self._entry_ids: List[str] = []
        self._index_dirty = True
    
    async def store(
        self,
        content: any,
        embedding: List[float],
        embedding_model: str = "text-embedding-ada-002",
        scope: MemoryScope = MemoryScope.SYSTEM,
        priority: MemoryPriority = MemoryPriority.MEDIUM,
        metadata_kwargs: Optional[Dict] = None,
        **kwargs
    ) -> MemoryEntry:
        """
        Store entry with embedding.
        
        Args:
            content: Content to store
            embedding: Content embedding vector
            embedding_model: Model used for embedding
            scope: Memory scope
            priority: Memory priority
            metadata_kwargs: Additional metadata
            
        Returns:
            Created memory entry
        """
        if len(embedding) != self.dimension:
            raise ValueError(
                f"Embedding dimension {len(embedding)} != {self.dimension}"
            )
        
        # Create metadata
        metadata = MemoryMetadata(
            memory_type=MemoryType.VECTOR,
            scope=scope,
            priority=priority,
            **(metadata_kwargs or {})
        )
        
        # Create entry
        entry = MemoryEntry(
            metadata=metadata,
            content=content,
            embedding=embedding,
            embedding_model=embedding_model,
            **kwargs
        )
        
        # Store
        self._entries[metadata.memory_id] = entry
        self._embeddings[metadata.memory_id] = np.array(embedding, dtype=np.float32)
        
        # Mark index as dirty
        self._index_dirty = True
        
        # Prune if needed
        if len(self._entries) > self.max_entries:
            await self._prune_oldest()
        
        return entry
    
    async def retrieve(self, memory_id: str) -> Optional[MemoryEntry]:
        """Retrieve entry by ID."""
        entry = self._entries.get(memory_id)
        
        if entry:
            entry.metadata.accessed_at = datetime.utcnow()
            entry.metadata.access_count += 1
        
        return entry
    
    async def similarity_search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        threshold: float = 0.7,
        scope: Optional[MemoryScope] = None,
    ) -> List[Tuple[MemoryEntry, float]]:
        """
        Find similar entries using cosine similarity.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results
            threshold: Minimum similarity threshold
            scope: Optional scope filter
            
        Returns:
            List of (entry, similarity_score) tuples
        """
        if len(query_embedding) != self.dimension:
            raise ValueError(
                f"Query embedding dimension {len(query_embedding)} != {self.dimension}"
            )
        
        # Rebuild index if dirty
        if self._index_dirty:
            self._rebuild_index()
        
        if self._embedding_matrix is None or len(self._entry_ids) == 0:
            return []
        
        # Compute similarities
        query_vec = np.array(query_embedding, dtype=np.float32)
        query_vec = query_vec / np.linalg.norm(query_vec)  # Normalize
        
        similarities = np.dot(self._embedding_matrix, query_vec)
        
        # Get top-k
        top_indices = np.argsort(similarities)[::-1][:top_k * 2]  # Get extra for filtering
        
        results = []
        for idx in top_indices:
            similarity = float(similarities[idx])
            
            if similarity < threshold:
                break
            
            memory_id = self._entry_ids[idx]
            entry = self._entries.get(memory_id)
            
            if not entry:
                continue
            
            # Scope filter
            if scope and entry.metadata.scope != scope:
                continue
            
            results.append((entry, similarity))
            
            if len(results) >= top_k:
                break
        
        return results
    
    async def hybrid_search(
        self,
        query_embedding: List[float],
        keywords: Optional[List[str]] = None,
        top_k: int = 10,
        embedding_weight: float = 0.7,
        keyword_weight: float = 0.3,
    ) -> List[Tuple[MemoryEntry, float]]:
        """
        Hybrid search combining vector similarity and keyword matching.
        
        Args:
            query_embedding: Query embedding
            keywords: Optional keywords
            top_k: Number of results
            embedding_weight: Weight for embedding similarity
            keyword_weight: Weight for keyword matching
            
        Returns:
            List of (entry, combined_score) tuples
        """
        # Vector search
        vector_results = await self.similarity_search(
            query_embedding,
            top_k=top_k * 2,
            threshold=0.0,  # No threshold for hybrid
        )
        
        # Combine with keyword matching
        if keywords:
            scored_results = []
            
            for entry, vector_score in vector_results:
                # Keyword matching score
                keyword_score = 0.0
                entry_keywords = set(entry.keywords or [])
                query_keywords = set(keywords)
                
                if entry_keywords and query_keywords:
                    overlap = len(entry_keywords & query_keywords)
                    keyword_score = overlap / len(query_keywords)
                
                # Combined score
                combined = (
                    embedding_weight * vector_score +
                    keyword_weight * keyword_score
                )
                
                scored_results.append((entry, combined))
            
            # Re-sort by combined score
            scored_results.sort(key=lambda x: x[1], reverse=True)
            return scored_results[:top_k]
        
        else:
            # Just return vector results
            return vector_results[:top_k]
    
    async def batch_similarity_search(
        self,
        query_embeddings: List[List[float]],
        top_k: int = 10,
    ) -> List[List[Tuple[MemoryEntry, float]]]:
        """
        Batch similarity search for multiple queries.
        
        Args:
            query_embeddings: List of query embeddings
            top_k: Number of results per query
            
        Returns:
            List of result lists
        """
        results = []
        
        for query_emb in query_embeddings:
            result = await self.similarity_search(query_emb, top_k=top_k)
            results.append(result)
        
        return results
    
    def get_statistics(self) -> Dict:
        """Get vector memory statistics."""
        return {
            "total_entries": len(self._entries),
            "dimension": self.dimension,
            "max_entries": self.max_entries,
            "index_size": (
                self._embedding_matrix.nbytes
                if self._embedding_matrix is not None
                else 0
            ),
        }
    
    # Internal methods
    
    def _rebuild_index(self):
        """Rebuild embedding index for fast search."""
        if not self._entries:
            self._embedding_matrix = None
            self._entry_ids = []
            return
        
        # Build matrix
        self._entry_ids = list(self._entries.keys())
        embeddings = [self._embeddings[eid] for eid in self._entry_ids]
        
        self._embedding_matrix = np.array(embeddings, dtype=np.float32)
        
        # Normalize rows for cosine similarity
        norms = np.linalg.norm(self._embedding_matrix, axis=1, keepdims=True)
        self._embedding_matrix = self._embedding_matrix / norms
        
        self._index_dirty = False
    
    async def _prune_oldest(self):
        """Prune oldest entry."""
        if not self._entries:
            return
        
        # Find oldest by created_at
        oldest_id = min(
            self._entries.keys(),
            key=lambda k: self._entries[k].metadata.created_at
        )
        
        del self._entries[oldest_id]
        del self._embeddings[oldest_id]
        
        self._index_dirty = True

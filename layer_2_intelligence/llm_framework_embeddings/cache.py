"""
Embedding Cache - Semantic Caching for Embeddings and LLM Responses.

Provides:
- In-memory embedding cache
- Persistent SQLite cache
- Semantic similarity caching for LLM responses
- TTL-based expiration

Extracted from: llm_logic/semantic_cache.py, llm_logic/embedding_manager.py
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """Single cache entry."""
    
    key: str
    value: Any
    embedding: Optional[np.ndarray] = None
    created_at: float = field(default_factory=time.time)
    expires_at: Optional[float] = None
    hit_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_expired(self) -> bool:
        """Check if entry has expired."""
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at


class EmbeddingCache:
    """
    In-memory cache for embeddings.
    
    Features:
    - Fast in-memory storage
    - TTL-based expiration
    - LRU eviction
    - Hit rate tracking
    
    Example:
        cache = EmbeddingCache(max_size=10000, ttl=3600)
        
        cache.set("hello", embedding_vector)
        result = cache.get("hello")
    """
    
    def __init__(
        self,
        max_size: int = 10000,
        ttl: Optional[int] = None,
    ):
        self.max_size = max_size
        self.ttl = ttl
        self._cache: Dict[str, CacheEntry] = {}
        self._access_order: List[str] = []
        self._hits = 0
        self._misses = 0
    
    def _make_key(self, text: str, model: str = "") -> str:
        """Generate cache key."""
        content = f"{model}:{text}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get(
        self,
        text: str,
        model: str = "",
    ) -> Optional[np.ndarray]:
        """
        Get embedding from cache.
        
        Args:
            text: Original text
            model: Model identifier
        
        Returns:
            Cached embedding or None
        """
        key = self._make_key(text, model)
        
        entry = self._cache.get(key)
        if entry is None:
            self._misses += 1
            return None
        
        if entry.is_expired():
            self._remove(key)
            self._misses += 1
            return None
        
        # Update access order
        entry.hit_count += 1
        self._update_access(key)
        self._hits += 1
        
        return entry.embedding
    
    def set(
        self,
        text: str,
        embedding: np.ndarray,
        model: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Store embedding in cache.
        
        Args:
            text: Original text
            embedding: Embedding vector
            model: Model identifier
            metadata: Optional metadata
        """
        key = self._make_key(text, model)
        
        # Evict if at capacity
        while len(self._cache) >= self.max_size:
            self._evict_lru()
        
        expires_at = time.time() + self.ttl if self.ttl else None
        
        self._cache[key] = CacheEntry(
            key=key,
            value=text,
            embedding=embedding,
            expires_at=expires_at,
            metadata=metadata or {},
        )
        
        self._access_order.append(key)
    
    def _update_access(self, key: str) -> None:
        """Update access order for LRU."""
        if key in self._access_order:
            self._access_order.remove(key)
        self._access_order.append(key)
    
    def _evict_lru(self) -> None:
        """Evict least recently used entry."""
        if self._access_order:
            key = self._access_order.pop(0)
            self._remove(key)
    
    def _remove(self, key: str) -> None:
        """Remove entry from cache."""
        if key in self._cache:
            del self._cache[key]
        if key in self._access_order:
            self._access_order.remove(key)
    
    def clear(self) -> None:
        """Clear all entries."""
        self._cache.clear()
        self._access_order.clear()
        logger.info("Embedding cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total = self._hits + self._misses
        hit_rate = self._hits / total if total > 0 else 0
        
        return {
            "size": len(self._cache),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": hit_rate,
        }


class SemanticCache:
    """
    Semantic cache for LLM responses.
    
    Caches responses based on semantic similarity of prompts,
    not just exact matches. Uses embeddings to find similar queries.
    
    Features:
    - Similarity-based matching
    - Configurable similarity threshold
    - SQLite persistence
    - Hit rate tracking
    
    Example:
        cache = SemanticCache(
            embedding_manager=manager,
            similarity_threshold=0.95,
        )
        
        # Check for similar cached response
        result = await cache.get("What is machine learning?")
        if result:
            print(f"Cache hit: {result.value}")
        else:
            # Generate and cache response
            response = await llm.complete(query)
            await cache.set(query, response, query_embedding)
    """
    
    def __init__(
        self,
        embedding_manager: Any = None,  # EmbeddingManager
        similarity_threshold: float = 0.95,
        max_size: int = 10000,
        ttl: Optional[int] = 3600,
        db_path: Optional[Path] = None,
    ):
        self.embedding_manager = embedding_manager
        self.similarity_threshold = similarity_threshold
        self.max_size = max_size
        self.ttl = ttl
        self.db_path = db_path
        
        # In-memory storage
        self._entries: List[CacheEntry] = []
        self._embeddings: Optional[np.ndarray] = None
        
        # Stats
        self._hits = 0
        self._misses = 0
        
        # Initialize persistent storage if path provided
        if db_path:
            self._init_db()
    
    def _init_db(self) -> None:
        """Initialize SQLite database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS semantic_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                embedding BLOB NOT NULL,
                created_at REAL NOT NULL,
                expires_at REAL,
                hit_count INTEGER DEFAULT 0,
                metadata TEXT
            )
        """)
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_key ON semantic_cache(key)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_expires ON semantic_cache(expires_at)")
        
        conn.commit()
        conn.close()
    
    async def get(
        self,
        query: str,
        query_embedding: Optional[np.ndarray] = None,
    ) -> Optional[CacheEntry]:
        """
        Get cached response for semantically similar query.
        
        Args:
            query: Query text
            query_embedding: Pre-computed query embedding (optional)
        
        Returns:
            CacheEntry if similar query found, None otherwise
        """
        # Generate embedding if not provided
        if query_embedding is None:
            if self.embedding_manager is None:
                # Fall back to exact match
                return self._exact_match(query)
            
            result = await self.embedding_manager.embed(query)
            query_embedding = result.embeddings[0]
        
        # Search for similar entries
        if self._embeddings is None or len(self._embeddings) == 0:
            self._misses += 1
            return None
        
        # Calculate similarities
        similarities = self._cosine_similarities(query_embedding, self._embeddings)
        
        # Find best match above threshold
        best_idx = np.argmax(similarities)
        best_similarity = similarities[best_idx]
        
        if best_similarity >= self.similarity_threshold:
            entry = self._entries[best_idx]
            
            # Check expiration
            if entry.is_expired():
                self._remove_entry(best_idx)
                self._misses += 1
                return None
            
            entry.hit_count += 1
            self._hits += 1
            
            logger.debug(f"Semantic cache hit (similarity: {best_similarity:.4f})")
            return entry
        
        self._misses += 1
        return None
    
    def _exact_match(self, query: str) -> Optional[CacheEntry]:
        """Fall back to exact match."""
        key = hashlib.md5(query.encode()).hexdigest()
        for entry in self._entries:
            if entry.key == key and not entry.is_expired():
                entry.hit_count += 1
                self._hits += 1
                return entry
        self._misses += 1
        return None
    
    async def set(
        self,
        query: str,
        value: Any,
        query_embedding: Optional[np.ndarray] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Cache a response.
        
        Args:
            query: Query text
            value: Response to cache
            query_embedding: Pre-computed query embedding
            metadata: Optional metadata
        """
        # Generate embedding if not provided
        if query_embedding is None:
            if self.embedding_manager:
                result = await self.embedding_manager.embed(query)
                query_embedding = result.embeddings[0]
            else:
                query_embedding = np.zeros(384)  # Placeholder
        
        # Evict if at capacity
        while len(self._entries) >= self.max_size:
            self._evict_lru()
        
        key = hashlib.md5(query.encode()).hexdigest()
        expires_at = time.time() + self.ttl if self.ttl else None
        
        entry = CacheEntry(
            key=key,
            value=value,
            embedding=query_embedding,
            expires_at=expires_at,
            metadata=metadata or {"query": query},
        )
        
        self._entries.append(entry)
        
        # Update embeddings matrix
        if self._embeddings is None:
            self._embeddings = query_embedding.reshape(1, -1)
        else:
            self._embeddings = np.vstack([self._embeddings, query_embedding])
        
        # Persist if using database
        if self.db_path:
            self._persist_entry(entry)
    
    def _persist_entry(self, entry: CacheEntry) -> None:
        """Persist entry to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO semantic_cache (key, value, embedding, created_at, expires_at, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            entry.key,
            json.dumps(entry.value) if not isinstance(entry.value, str) else entry.value,
            entry.embedding.tobytes() if entry.embedding is not None else None,
            entry.created_at,
            entry.expires_at,
            json.dumps(entry.metadata),
        ))
        
        conn.commit()
        conn.close()
    
    def _cosine_similarities(
        self,
        query: np.ndarray,
        embeddings: np.ndarray,
    ) -> np.ndarray:
        """Calculate cosine similarities."""
        query_norm = query / (np.linalg.norm(query) + 1e-8)
        emb_norms = embeddings / (np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-8)
        return np.dot(emb_norms, query_norm)
    
    def _remove_entry(self, idx: int) -> None:
        """Remove entry at index."""
        self._entries.pop(idx)
        if self._embeddings is not None and len(self._embeddings) > idx:
            self._embeddings = np.delete(self._embeddings, idx, axis=0)
    
    def _evict_lru(self) -> None:
        """Evict least recently used (lowest hit count) entry."""
        if not self._entries:
            return
        
        # Find entry with lowest hit count
        min_idx = min(range(len(self._entries)), key=lambda i: self._entries[i].hit_count)
        self._remove_entry(min_idx)
    
    def clear(self) -> None:
        """Clear all entries."""
        self._entries.clear()
        self._embeddings = None
        
        if self.db_path:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM semantic_cache")
            conn.commit()
            conn.close()
        
        logger.info("Semantic cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total = self._hits + self._misses
        hit_rate = self._hits / total if total > 0 else 0
        
        return {
            "size": len(self._entries),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": hit_rate,
            "similarity_threshold": self.similarity_threshold,
        }


__all__ = [
    "EmbeddingCache",
    "SemanticCache",
    "CacheEntry",
]

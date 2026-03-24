"""
Embedding Manager - Multi-Model Embedding Generation.

Provides unified interface for generating embeddings with:
- Sentence-transformers (local models)
- OpenAI embeddings API
- Cohere embeddings API
- Batch processing and caching

Extracted from: llm_logic/embedding_manager.py
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Union

import numpy as np

logger = logging.getLogger(__name__)


class EmbeddingModel(Enum):
    """Available embedding models."""
    
    # Sentence-transformers (local)
    MINILM = "all-MiniLM-L6-v2"
    MPNET = "all-mpnet-base-v2"
    BGE_SMALL = "BAAI/bge-small-en-v1.5"
    BGE_BASE = "BAAI/bge-base-en-v1.5"
    BGE_LARGE = "BAAI/bge-large-en-v1.5"
    
    # OpenAI
    ADA_002 = "text-embedding-ada-002"
    TEXT_3_SMALL = "text-embedding-3-small"
    TEXT_3_LARGE = "text-embedding-3-large"
    
    # Cohere
    EMBED_ENGLISH_V3 = "embed-english-v3.0"
    EMBED_MULTILINGUAL_V3 = "embed-multilingual-v3.0"


@dataclass
class EmbeddingConfig:
    """Configuration for embedding generation."""
    
    model: EmbeddingModel = EmbeddingModel.MINILM
    batch_size: int = 32
    normalize: bool = True
    dimension: Optional[int] = None  # For dimension reduction
    cache_enabled: bool = True
    device: str = "cpu"  # or "cuda"
    
    # API keys (if using API-based models)
    openai_api_key: Optional[str] = None
    cohere_api_key: Optional[str] = None


@dataclass
class EmbeddingResult:
    """Result of embedding generation."""
    
    embeddings: np.ndarray
    model: str
    dimensions: int
    texts: List[str]
    cached: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __len__(self) -> int:
        return len(self.embeddings)
    
    def __getitem__(self, idx: int) -> np.ndarray:
        return self.embeddings[idx]


class BaseEmbeddingProvider(ABC):
    """Base class for embedding providers."""
    
    @abstractmethod
    async def embed(
        self,
        texts: List[str],
        **kwargs,
    ) -> np.ndarray:
        """Generate embeddings for texts."""
        pass
    
    @abstractmethod
    def get_dimension(self) -> int:
        """Get embedding dimension."""
        pass
    
    @property
    @abstractmethod
    def model_name(self) -> str:
        """Get model name."""
        pass


class SentenceTransformersProvider(BaseEmbeddingProvider):
    """
    Local embedding provider using sentence-transformers.
    
    Supports all models from the sentence-transformers library.
    """
    
    # Model dimensions
    DIMENSIONS = {
        "all-MiniLM-L6-v2": 384,
        "all-mpnet-base-v2": 768,
        "BAAI/bge-small-en-v1.5": 384,
        "BAAI/bge-base-en-v1.5": 768,
        "BAAI/bge-large-en-v1.5": 1024,
    }
    
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        device: str = "cpu",
    ):
        self._model_name = model_name
        self.device = device
        self._model = None
    
    def _load_model(self):
        """Lazy load the model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self._model_name, device=self.device)
                logger.info(f"Loaded sentence-transformers model: {self._model_name}")
            except ImportError:
                raise ImportError(
                    "sentence-transformers not installed. "
                    "Install with: pip install sentence-transformers"
                )
    
    async def embed(
        self,
        texts: List[str],
        normalize: bool = True,
        **kwargs,
    ) -> np.ndarray:
        """Generate embeddings using sentence-transformers."""
        self._load_model()
        
        # Run in thread pool to not block async loop
        loop = asyncio.get_event_loop()
        embeddings = await loop.run_in_executor(
            None,
            lambda: self._model.encode(
                texts,
                normalize_embeddings=normalize,
                show_progress_bar=False,
            )
        )
        
        return np.array(embeddings)
    
    def get_dimension(self) -> int:
        return self.DIMENSIONS.get(self._model_name, 768)
    
    @property
    def model_name(self) -> str:
        return self._model_name


class OpenAIEmbeddingProvider(BaseEmbeddingProvider):
    """
    Embedding provider using OpenAI's embedding API.
    """
    
    DIMENSIONS = {
        "text-embedding-ada-002": 1536,
        "text-embedding-3-small": 1536,
        "text-embedding-3-large": 3072,
    }
    
    def __init__(
        self,
        model_name: str = "text-embedding-3-small",
        api_key: Optional[str] = None,
        dimension: Optional[int] = None,
    ):
        self._model_name = model_name
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.dimension = dimension
        self._client = None
    
    def _get_client(self):
        """Lazy load the OpenAI client."""
        if self._client is None:
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "openai not installed. Install with: pip install openai"
                )
        return self._client
    
    async def embed(
        self,
        texts: List[str],
        **kwargs,
    ) -> np.ndarray:
        """Generate embeddings using OpenAI API."""
        client = self._get_client()
        
        params = {
            "input": texts,
            "model": self._model_name,
        }
        
        if self.dimension and self._model_name.startswith("text-embedding-3"):
            params["dimensions"] = self.dimension
        
        response = await client.embeddings.create(**params)
        
        embeddings = [item.embedding for item in response.data]
        return np.array(embeddings)
    
    def get_dimension(self) -> int:
        if self.dimension:
            return self.dimension
        return self.DIMENSIONS.get(self._model_name, 1536)
    
    @property
    def model_name(self) -> str:
        return self._model_name


class CohereEmbeddingProvider(BaseEmbeddingProvider):
    """
    Embedding provider using Cohere's embedding API.
    """
    
    DIMENSIONS = {
        "embed-english-v3.0": 1024,
        "embed-multilingual-v3.0": 1024,
    }
    
    def __init__(
        self,
        model_name: str = "embed-english-v3.0",
        api_key: Optional[str] = None,
        input_type: str = "search_document",
    ):
        self._model_name = model_name
        self.api_key = api_key or os.getenv("COHERE_API_KEY")
        self.input_type = input_type
        self._client = None
    
    def _get_client(self):
        """Lazy load the Cohere client."""
        if self._client is None:
            try:
                import cohere
                self._client = cohere.AsyncClient(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "cohere not installed. Install with: pip install cohere"
                )
        return self._client
    
    async def embed(
        self,
        texts: List[str],
        input_type: Optional[str] = None,
        **kwargs,
    ) -> np.ndarray:
        """Generate embeddings using Cohere API."""
        client = self._get_client()
        
        response = await client.embed(
            texts=texts,
            model=self._model_name,
            input_type=input_type or self.input_type,
        )
        
        return np.array(response.embeddings)
    
    def get_dimension(self) -> int:
        return self.DIMENSIONS.get(self._model_name, 1024)
    
    @property
    def model_name(self) -> str:
        return self._model_name


class EmbeddingManager:
    """
    Unified embedding manager supporting multiple providers.
    
    Features:
    - Multiple embedding model support
    - Automatic batching
    - Embedding caching
    - Dimension reduction
    - Similarity search utilities
    
    Example:
        manager = EmbeddingManager(
            config=EmbeddingConfig(model=EmbeddingModel.MINILM)
        )
        
        result = await manager.embed(["Hello world", "How are you?"])
        print(f"Embeddings shape: {result.embeddings.shape}")
        
        similarity = manager.cosine_similarity(result[0], result[1])
        print(f"Similarity: {similarity:.4f}")
    """
    
    def __init__(
        self,
        config: Optional[EmbeddingConfig] = None,
        provider: Optional[BaseEmbeddingProvider] = None,
    ):
        self.config = config or EmbeddingConfig()
        self._provider = provider or self._create_provider()
        self._cache: Dict[str, np.ndarray] = {}
        
        logger.info(f"Embedding manager initialized with model: {self._provider.model_name}")
    
    def _create_provider(self) -> BaseEmbeddingProvider:
        """Create provider based on config."""
        model = self.config.model
        model_name = model.value
        
        # Determine provider type
        if model in (EmbeddingModel.ADA_002, EmbeddingModel.TEXT_3_SMALL, EmbeddingModel.TEXT_3_LARGE):
            return OpenAIEmbeddingProvider(
                model_name=model_name,
                api_key=self.config.openai_api_key,
                dimension=self.config.dimension,
            )
        elif model in (EmbeddingModel.EMBED_ENGLISH_V3, EmbeddingModel.EMBED_MULTILINGUAL_V3):
            return CohereEmbeddingProvider(
                model_name=model_name,
                api_key=self.config.cohere_api_key,
            )
        else:
            return SentenceTransformersProvider(
                model_name=model_name,
                device=self.config.device,
            )
    
    def _cache_key(self, text: str) -> str:
        """Generate cache key for text."""
        content = f"{self._provider.model_name}:{text}"
        return hashlib.md5(content.encode()).hexdigest()
    
    async def embed(
        self,
        texts: Union[str, List[str]],
        use_cache: bool = True,
    ) -> EmbeddingResult:
        """
        Generate embeddings for texts.
        
        Args:
            texts: Single text or list of texts to embed
            use_cache: Whether to use cached embeddings
        
        Returns:
            EmbeddingResult with embeddings array
        """
        # Normalize input
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = []
        texts_to_embed = []
        text_indices = []
        cached_count = 0
        
        # Check cache
        for i, text in enumerate(texts):
            if use_cache and self.config.cache_enabled:
                cache_key = self._cache_key(text)
                if cache_key in self._cache:
                    embeddings.append((i, self._cache[cache_key]))
                    cached_count += 1
                    continue
            
            texts_to_embed.append(text)
            text_indices.append(i)
        
        # Generate new embeddings
        if texts_to_embed:
            # Process in batches
            new_embeddings = []
            for i in range(0, len(texts_to_embed), self.config.batch_size):
                batch = texts_to_embed[i:i + self.config.batch_size]
                batch_embeddings = await self._provider.embed(
                    batch,
                    normalize=self.config.normalize,
                )
                new_embeddings.extend(batch_embeddings)
            
            # Cache and collect
            for idx, (text_idx, text) in enumerate(zip(text_indices, texts_to_embed)):
                emb = new_embeddings[idx]
                
                if self.config.cache_enabled:
                    cache_key = self._cache_key(text)
                    self._cache[cache_key] = emb
                
                embeddings.append((text_idx, emb))
        
        # Sort by original order
        embeddings.sort(key=lambda x: x[0])
        final_embeddings = np.array([e[1] for e in embeddings])
        
        # Apply dimension reduction if specified
        if self.config.dimension and self.config.dimension < final_embeddings.shape[1]:
            final_embeddings = self._reduce_dimensions(
                final_embeddings,
                self.config.dimension,
            )
        
        return EmbeddingResult(
            embeddings=final_embeddings,
            model=self._provider.model_name,
            dimensions=final_embeddings.shape[1],
            texts=texts,
            cached=cached_count == len(texts),
            metadata={
                "cached_count": cached_count,
                "generated_count": len(texts_to_embed),
            },
        )
    
    def _reduce_dimensions(
        self,
        embeddings: np.ndarray,
        target_dim: int,
    ) -> np.ndarray:
        """Reduce embedding dimensions using PCA."""
        try:
            from sklearn.decomposition import PCA
            
            pca = PCA(n_components=target_dim)
            reduced = pca.fit_transform(embeddings)
            
            # Normalize after reduction
            if self.config.normalize:
                norms = np.linalg.norm(reduced, axis=1, keepdims=True)
                reduced = reduced / norms
            
            return reduced
        except ImportError:
            logger.warning("sklearn not installed, skipping dimension reduction")
            return embeddings
    
    @staticmethod
    def cosine_similarity(
        a: np.ndarray,
        b: np.ndarray,
    ) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            a: First embedding vector
            b: Second embedding vector
        
        Returns:
            Cosine similarity score (-1 to 1)
        """
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    
    @staticmethod
    def batch_cosine_similarity(
        query: np.ndarray,
        embeddings: np.ndarray,
    ) -> np.ndarray:
        """
        Calculate cosine similarity between query and multiple embeddings.
        
        Args:
            query: Query embedding vector
            embeddings: Matrix of embedding vectors
        
        Returns:
            Array of similarity scores
        """
        query_norm = query / np.linalg.norm(query)
        emb_norms = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        return np.dot(emb_norms, query_norm)
    
    async def find_similar(
        self,
        query: str,
        candidates: List[str],
        top_k: int = 5,
    ) -> List[tuple[str, float]]:
        """
        Find most similar texts to query.
        
        Args:
            query: Query text
            candidates: List of candidate texts
            top_k: Number of results to return
        
        Returns:
            List of (text, similarity_score) tuples
        """
        # Embed query and candidates
        all_texts = [query] + candidates
        result = await self.embed(all_texts)
        
        query_emb = result.embeddings[0]
        candidate_embs = result.embeddings[1:]
        
        # Calculate similarities
        similarities = self.batch_cosine_similarity(query_emb, candidate_embs)
        
        # Get top-k
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        return [
            (candidates[i], float(similarities[i]))
            for i in top_indices
        ]
    
    def clear_cache(self) -> None:
        """Clear the embedding cache."""
        self._cache.clear()
        logger.info("Embedding cache cleared")
    
    @property
    def dimension(self) -> int:
        """Get current embedding dimension."""
        if self.config.dimension:
            return self.config.dimension
        return self._provider.get_dimension()


__all__ = [
    "EmbeddingManager",
    "EmbeddingModel",
    "EmbeddingConfig",
    "EmbeddingResult",
    "BaseEmbeddingProvider",
    "SentenceTransformersProvider",
    "OpenAIEmbeddingProvider",
    "CohereEmbeddingProvider",
]

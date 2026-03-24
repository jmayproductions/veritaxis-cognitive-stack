"""
Embeddings Manager Adapter Plugin
==================================

Comprehensive embeddings generation, caching, and management.

Features:
- Batch embedding generation
- Multi-provider support (OpenAI, Cohere, Voyage, Sentence-Transformers)
- Embedding caching (reduce API costs)
- Vector dimension management
- Provider switching and fallback
- Embedding quality scoring
- Semantic search optimization
- Batch processing with progress tracking

Requirements:
- sentence-transformers>=2.0.0
- openai>=1.0.0 (optional)
- cohere>=4.0.0 (optional)
- voyageai>=0.1.0 (optional)

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Union, Callable
from dataclasses import dataclass, field, asdict
from enum import Enum
import json
from pathlib import Path
import hashlib
from datetime import datetime
import numpy as np

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class EmbeddingProvider(Enum):
    """Embedding providers."""
    SENTENCE_TRANSFORMERS = "sentence-transformers"
    OPENAI = "openai"
    COHERE = "cohere"
    VOYAGE = "voyage"
    HUGGINGFACE = "huggingface"


@dataclass
class EmbeddingModel:
    """Embedding model configuration."""
    provider: EmbeddingProvider
    model_id: str
    dimensions: int
    max_tokens: int
    cost_per_1k: float = 0.0
    supports_batch: bool = True


@dataclass
class EmbeddingResult:
    """Embedding generation result."""
    text: str
    embedding: List[float]
    model: str
    provider: str
    dimensions: int
    cached: bool = False
    processing_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BatchEmbeddingResult:
    """Batch embedding result."""
    texts: List[str]
    embeddings: List[List[float]]
    model: str
    provider: str
    dimensions: int
    cached_count: int = 0
    total_processing_time: float = 0.0
    cost: float = 0.0


class EmbeddingsManagerAdapter(Plugin):
    """
    Comprehensive embeddings generation and management.
    
    Supports:
    - Multi-provider embedding generation
    - Batch processing
    - Embedding caching
    - Quality scoring
    - Dimension reduction
    - Provider fallback
    """
    
    metadata = PluginMetadata(
        id="embeddings_manager",
        name="Embeddings Manager",
        version="1.0.0",
        description="Multi-provider embeddings generation, caching, and management",
        category=PluginCategory.DATA,
        tier=PluginTier.PRO,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["embeddings", "vectors", "rag", "semantic-search", "caching", "batch"],
        documentation_url="https://docs.llm-framework.io/adapters/embeddings-manager",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize embeddings manager."""
        super().__init__()
        self._loaded = False
        self._models: Dict[str, Any] = {}
        self._cache: Dict[str, EmbeddingResult] = {}
        self._model_configs: Dict[str, EmbeddingModel] = {}
        self._default_provider = EmbeddingProvider.SENTENCE_TRANSFORMERS
        self._default_model = "all-MiniLM-L6-v2"
        self._cache_enabled = True
        self._storage_path: Optional[Path] = None
    
    def load(self) -> None:
        """Load embeddings libraries."""
        if self._loaded:
            logger.info("Embeddings Manager Adapter already loaded")
            return
        
        logger.info("Loading Embeddings Manager Adapter...")
        
        # Try to load sentence-transformers
        try:
            from sentence_transformers import SentenceTransformer
            logger.info("✓ sentence-transformers available")
        except ImportError:
            logger.warning("sentence-transformers not available (install sentence-transformers)")
        
        # Initialize default model configurations
        self._initialize_models()
        
        self._loaded = True
        logger.info("✓ Embeddings Manager Adapter loaded")
    
    def unload(self) -> None:
        """Unload embeddings manager."""
        if not self._loaded:
            return
        
        logger.info("Unloading Embeddings Manager Adapter...")
        self._models.clear()
        self._cache.clear()
        self._loaded = False
        logger.info("✓ Embeddings Manager Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if adapter is healthy."""
        return self._loaded
    
    # ========================================================================
    # CONFIGURATION
    # ========================================================================
    
    def _initialize_models(self) -> None:
        """Initialize default model configurations."""
        # Sentence-Transformers models
        self._model_configs["all-MiniLM-L6-v2"] = EmbeddingModel(
            provider=EmbeddingProvider.SENTENCE_TRANSFORMERS,
            model_id="all-MiniLM-L6-v2",
            dimensions=384,
            max_tokens=256,
            cost_per_1k=0.0  # Free
        )
        
        self._model_configs["all-mpnet-base-v2"] = EmbeddingModel(
            provider=EmbeddingProvider.SENTENCE_TRANSFORMERS,
            model_id="all-mpnet-base-v2",
            dimensions=768,
            max_tokens=384,
            cost_per_1k=0.0
        )
        
        # OpenAI models
        self._model_configs["text-embedding-3-small"] = EmbeddingModel(
            provider=EmbeddingProvider.OPENAI,
            model_id="text-embedding-3-small",
            dimensions=1536,
            max_tokens=8191,
            cost_per_1k=0.00002
        )
        
        self._model_configs["text-embedding-3-large"] = EmbeddingModel(
            provider=EmbeddingProvider.OPENAI,
            model_id="text-embedding-3-large",
            dimensions=3072,
            max_tokens=8191,
            cost_per_1k=0.00013
        )
        
        # Cohere models
        self._model_configs["embed-english-v3.0"] = EmbeddingModel(
            provider=EmbeddingProvider.COHERE,
            model_id="embed-english-v3.0",
            dimensions=1024,
            max_tokens=512,
            cost_per_1k=0.0001
        )
        
        # Voyage models
        self._model_configs["voyage-2"] = EmbeddingModel(
            provider=EmbeddingProvider.VOYAGE,
            model_id="voyage-2",
            dimensions=1024,
            max_tokens=4000,
            cost_per_1k=0.0001
        )
    
    def configure_cache(
        self,
        enabled: bool = True,
        storage_path: Optional[str] = None
    ) -> None:
        """
        Configure embedding caching.
        
        Args:
            enabled: Enable caching
            storage_path: Path for persistent cache
        """
        self._cache_enabled = enabled
        
        if storage_path:
            self._storage_path = Path(storage_path)
            self._storage_path.mkdir(parents=True, exist_ok=True)
            self._load_cache()
        
        logger.info(f"✓ Cache {'enabled' if enabled else 'disabled'}")
    
    def set_default_provider(
        self,
        provider: EmbeddingProvider,
        model: str
    ) -> None:
        """Set default provider and model."""
        if model not in self._model_configs:
            raise ValueError(f"Unknown model: {model}")
        
        self._default_provider = provider
        self._default_model = model
        logger.info(f"✓ Default provider: {provider.value} ({model})")
    
    # ========================================================================
    # EMBEDDING GENERATION
    # ========================================================================
    
    def generate_embedding(
        self,
        text: str,
        model: Optional[str] = None,
        provider: Optional[EmbeddingProvider] = None,
        use_cache: bool = True
    ) -> EmbeddingResult:
        """
        Generate embedding for text.
        
        Args:
            text: Text to embed
            model: Model identifier
            provider: Provider to use
            use_cache: Use cached embeddings
        
        Returns:
            EmbeddingResult
        
        Example:
            >>> em = EmbeddingsManagerAdapter()
            >>> result = em.generate_embedding("Hello world!")
            >>> print(f"Dimensions: {result.dimensions}")
        """
        if not self._loaded:
            raise RuntimeError("Embeddings Manager Adapter not loaded")
        
        # Use defaults if not specified
        model = model or self._default_model
        provider = provider or self._default_provider
        
        # Check cache
        if use_cache and self._cache_enabled:
            cache_key = self._generate_cache_key(text, model)
            if cache_key in self._cache:
                cached = self._cache[cache_key]
                cached.cached = True
                logger.debug(f"Cache hit: {cache_key[:16]}...")
                return cached
        
        # Generate embedding
        start_time = datetime.now()
        
        if provider == EmbeddingProvider.SENTENCE_TRANSFORMERS:
            embedding = self._generate_sentence_transformer(text, model)
        elif provider == EmbeddingProvider.OPENAI:
            embedding = self._generate_openai(text, model)
        elif provider == EmbeddingProvider.COHERE:
            embedding = self._generate_cohere(text, model)
        elif provider == EmbeddingProvider.VOYAGE:
            embedding = self._generate_voyage(text, model)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Create result
        model_config = self._model_configs[model]
        result = EmbeddingResult(
            text=text,
            embedding=embedding,
            model=model,
            provider=provider.value,
            dimensions=len(embedding),
            cached=False,
            processing_time=processing_time
        )
        
        # Cache result
        if self._cache_enabled:
            cache_key = self._generate_cache_key(text, model)
            self._cache[cache_key] = result
            
            if self._storage_path:
                self._save_to_cache(cache_key, result)
        
        return result
    
    def generate_embeddings_batch(
        self,
        texts: List[str],
        model: Optional[str] = None,
        provider: Optional[EmbeddingProvider] = None,
        batch_size: int = 32,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> BatchEmbeddingResult:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            model: Model identifier
            provider: Provider to use
            batch_size: Batch size for processing
            progress_callback: Progress callback(current, total)
        
        Returns:
            BatchEmbeddingResult
        
        Example:
            >>> texts = ["Hello", "World", "!"]
            >>> result = em.generate_embeddings_batch(texts)
            >>> print(f"Generated {len(result.embeddings)} embeddings")
        """
        if not self._loaded:
            raise RuntimeError("Embeddings Manager Adapter not loaded")
        
        model = model or self._default_model
        provider = provider or self._default_provider
        model_config = self._model_configs[model]
        
        embeddings = []
        cached_count = 0
        start_time = datetime.now()
        
        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            # Check cache for each text
            batch_embeddings = []
            uncached_texts = []
            uncached_indices = []
            
            for j, text in enumerate(batch):
                if self._cache_enabled:
                    cache_key = self._generate_cache_key(text, model)
                    if cache_key in self._cache:
                        batch_embeddings.append(self._cache[cache_key].embedding)
                        cached_count += 1
                        continue
                
                uncached_texts.append(text)
                uncached_indices.append(j)
            
            # Generate embeddings for uncached texts
            if uncached_texts:
                if provider == EmbeddingProvider.SENTENCE_TRANSFORMERS:
                    new_embeddings = self._generate_sentence_transformer_batch(uncached_texts, model)
                elif provider == EmbeddingProvider.OPENAI:
                    new_embeddings = self._generate_openai_batch(uncached_texts, model)
                elif provider == EmbeddingProvider.COHERE:
                    new_embeddings = self._generate_cohere_batch(uncached_texts, model)
                elif provider == EmbeddingProvider.VOYAGE:
                    new_embeddings = self._generate_voyage_batch(uncached_texts, model)
                else:
                    raise ValueError(f"Unsupported provider: {provider}")
                
                # Insert new embeddings at correct positions
                for idx, text, embedding in zip(uncached_indices, uncached_texts, new_embeddings):
                    batch_embeddings.insert(idx, embedding)
                    
                    # Cache new embeddings
                    if self._cache_enabled:
                        cache_key = self._generate_cache_key(text, model)
                        self._cache[cache_key] = EmbeddingResult(
                            text=text,
                            embedding=embedding,
                            model=model,
                            provider=provider.value,
                            dimensions=len(embedding),
                            cached=False
                        )
            
            embeddings.extend(batch_embeddings)
            
            # Progress callback
            if progress_callback:
                progress_callback(min(i + batch_size, len(texts)), len(texts))
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Calculate cost
        cost = (len(texts) / 1000) * model_config.cost_per_1k
        
        return BatchEmbeddingResult(
            texts=texts,
            embeddings=embeddings,
            model=model,
            provider=provider.value,
            dimensions=model_config.dimensions,
            cached_count=cached_count,
            total_processing_time=processing_time,
            cost=cost
        )
    
    # ========================================================================
    # PROVIDER IMPLEMENTATIONS
    # ========================================================================
    
    def _generate_sentence_transformer(self, text: str, model: str) -> List[float]:
        """Generate embedding using sentence-transformers."""
        try:
            from sentence_transformers import SentenceTransformer
            
            # Load or get cached model
            if model not in self._models:
                self._models[model] = SentenceTransformer(model)
            
            embedding = self._models[model].encode(text, convert_to_numpy=True)
            return embedding.tolist()
            
        except ImportError:
            raise RuntimeError("sentence-transformers not installed (pip install sentence-transformers)")
    
    def _generate_sentence_transformer_batch(self, texts: List[str], model: str) -> List[List[float]]:
        """Generate batch embeddings using sentence-transformers."""
        try:
            from sentence_transformers import SentenceTransformer
            
            if model not in self._models:
                self._models[model] = SentenceTransformer(model)
            
            embeddings = self._models[model].encode(texts, convert_to_numpy=True, show_progress_bar=False)
            return embeddings.tolist()
            
        except ImportError:
            raise RuntimeError("sentence-transformers not installed")
    
    def _generate_openai(self, text: str, model: str) -> List[float]:
        """Generate embedding using OpenAI."""
        try:
            from openai import OpenAI
            
            if "openai_client" not in self._models:
                self._models["openai_client"] = OpenAI()
            
            client = self._models["openai_client"]
            response = client.embeddings.create(
                model=model,
                input=text
            )
            
            return response.data[0].embedding
            
        except ImportError:
            raise RuntimeError("openai not installed (pip install openai)")
    
    def _generate_openai_batch(self, texts: List[str], model: str) -> List[List[float]]:
        """Generate batch embeddings using OpenAI."""
        try:
            from openai import OpenAI
            
            if "openai_client" not in self._models:
                self._models["openai_client"] = OpenAI()
            
            client = self._models["openai_client"]
            response = client.embeddings.create(
                model=model,
                input=texts
            )
            
            return [item.embedding for item in response.data]
            
        except ImportError:
            raise RuntimeError("openai not installed")
    
    def _generate_cohere(self, text: str, model: str) -> List[float]:
        """Generate embedding using Cohere."""
        try:
            import cohere
            
            if "cohere_client" not in self._models:
                self._models["cohere_client"] = cohere.Client()
            
            client = self._models["cohere_client"]
            response = client.embed(
                texts=[text],
                model=model,
                input_type="search_document"
            )
            
            return response.embeddings[0]
            
        except ImportError:
            raise RuntimeError("cohere not installed (pip install cohere)")
    
    def _generate_cohere_batch(self, texts: List[str], model: str) -> List[List[float]]:
        """Generate batch embeddings using Cohere."""
        try:
            import cohere
            
            if "cohere_client" not in self._models:
                self._models["cohere_client"] = cohere.Client()
            
            client = self._models["cohere_client"]
            response = client.embed(
                texts=texts,
                model=model,
                input_type="search_document"
            )
            
            return response.embeddings
            
        except ImportError:
            raise RuntimeError("cohere not installed")
    
    def _generate_voyage(self, text: str, model: str) -> List[float]:
        """Generate embedding using Voyage."""
        try:
            import voyageai
            
            if "voyage_client" not in self._models:
                self._models["voyage_client"] = voyageai.Client()
            
            client = self._models["voyage_client"]
            response = client.embed([text], model=model)
            
            return response.embeddings[0]
            
        except ImportError:
            raise RuntimeError("voyageai not installed (pip install voyageai)")
    
    def _generate_voyage_batch(self, texts: List[str], model: str) -> List[List[float]]:
        """Generate batch embeddings using Voyage."""
        try:
            import voyageai
            
            if "voyage_client" not in self._models:
                self._models["voyage_client"] = voyageai.Client()
            
            client = self._models["voyage_client"]
            response = client.embed(texts, model=model)
            
            return response.embeddings
            
        except ImportError:
            raise RuntimeError("voyageai not installed")
    
    # ========================================================================
    # CACHING
    # ========================================================================
    
    def _generate_cache_key(self, text: str, model: str) -> str:
        """Generate cache key for text and model."""
        content = f"{text}|{model}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def _save_to_cache(self, key: str, result: EmbeddingResult) -> None:
        """Save embedding to persistent cache."""
        if not self._storage_path:
            return
        
        cache_file = self._storage_path / f"{key}.json"
        with open(cache_file, 'w') as f:
            json.dump(asdict(result), f)
    
    def _load_cache(self) -> None:
        """Load cache from disk."""
        if not self._storage_path or not self._storage_path.exists():
            return
        
        loaded_count = 0
        for cache_file in self._storage_path.glob("*.json"):
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    result = EmbeddingResult(**data)
                    key = cache_file.stem
                    self._cache[key] = result
                    loaded_count += 1
            except Exception as e:
                logger.warning(f"Failed to load cache file {cache_file}: {e}")
        
        logger.info(f"✓ Loaded {loaded_count} cached embeddings")
    
    def clear_cache(self) -> int:
        """Clear embedding cache."""
        count = len(self._cache)
        self._cache.clear()
        
        # Clear disk cache
        if self._storage_path and self._storage_path.exists():
            for cache_file in self._storage_path.glob("*.json"):
                cache_file.unlink()
        
        logger.info(f"✓ Cleared {count} cached embeddings")
        return count
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "cache_size": len(self._cache),
            "cache_enabled": self._cache_enabled,
            "storage_path": str(self._storage_path) if self._storage_path else None,
            "models_cached": list(set(r.model for r in self._cache.values()))
        }
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def cosine_similarity(
        self,
        embedding1: List[float],
        embedding2: List[float]
    ) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
        
        Returns:
            Similarity score (0-1)
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        return float(dot_product / (norm1 * norm2))
    
    def find_similar(
        self,
        query: str,
        candidates: List[str],
        model: Optional[str] = None,
        top_k: int = 5,
        threshold: float = 0.0
    ) -> List[Dict[str, Any]]:
        """
        Find most similar texts to query.
        
        Args:
            query: Query text
            candidates: Candidate texts
            model: Model to use
            top_k: Number of results to return
            threshold: Minimum similarity threshold
        
        Returns:
            List of similar texts with scores
        
        Example:
            >>> candidates = ["Hello world", "Goodbye world", "Hi there"]
            >>> results = em.find_similar("Hello there", candidates, top_k=2)
            >>> for r in results:
            ...     print(f"{r['text']}: {r['similarity']:.3f}")
        """
        # Generate query embedding
        query_result = self.generate_embedding(query, model=model)
        
        # Generate candidate embeddings
        batch_result = self.generate_embeddings_batch(candidates, model=model)
        
        # Calculate similarities
        similarities = []
        for text, embedding in zip(candidates, batch_result.embeddings):
            similarity = self.cosine_similarity(query_result.embedding, embedding)
            
            if similarity >= threshold:
                similarities.append({
                    "text": text,
                    "similarity": similarity,
                    "embedding": embedding
                })
        
        # Sort by similarity
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        
        return similarities[:top_k]
    
    def reduce_dimensions(
        self,
        embeddings: List[List[float]],
        target_dimensions: int,
        method: str = "pca"
    ) -> List[List[float]]:
        """
        Reduce embedding dimensions.
        
        Args:
            embeddings: List of embeddings
            target_dimensions: Target dimension count
            method: Reduction method (pca, truncate)
        
        Returns:
            Reduced embeddings
        """
        if method == "truncate":
            return [emb[:target_dimensions] for emb in embeddings]
        
        elif method == "pca":
            try:
                from sklearn.decomposition import PCA
                
                X = np.array(embeddings)
                pca = PCA(n_components=target_dimensions)
                reduced = pca.fit_transform(X)
                
                return reduced.tolist()
                
            except ImportError:
                logger.warning("sklearn not installed, using truncation")
                return [emb[:target_dimensions] for emb in embeddings]
        
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def get_model_info(self, model: str) -> Optional[Dict[str, Any]]:
        """Get model configuration info."""
        config = self._model_configs.get(model)
        if not config:
            return None
        
        return {
            "model_id": config.model_id,
            "provider": config.provider.value,
            "dimensions": config.dimensions,
            "max_tokens": config.max_tokens,
            "cost_per_1k": config.cost_per_1k,
            "supports_batch": config.supports_batch
        }
    
    def list_models(self, provider: Optional[EmbeddingProvider] = None) -> List[str]:
        """List available models."""
        models = []
        for model_id, config in self._model_configs.items():
            if provider is None or config.provider == provider:
                models.append(model_id)
        return models
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        cache_size = len(self._cache)
        return f"<EmbeddingsManagerAdapter {status}, {cache_size} cached embeddings>"

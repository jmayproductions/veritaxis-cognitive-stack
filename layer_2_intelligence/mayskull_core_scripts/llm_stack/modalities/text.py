"""
Text Processor
===============

First-class text modality handling.
"""

from typing import Any, Dict, List, Optional
import time

from .base import BaseModalityProcessor, Modality, ModalityInput, ModalityOutput


class TextProcessor(BaseModalityProcessor):
    """
    Process text inputs.
    
    Features:
    - Text embedding via runtime
    - Text preprocessing (normalization, chunking)
    - Language detection
    - Text classification
    
    Usage:
        processor = TextProcessor()
        
        # Process text
        output = processor.process(ModalityInput.from_text("Hello world"))
        print(output.embedding)
        
        # Or use convenience method
        embedding = processor.embed(ModalityInput.from_text("Hello"))
    """
    
    def __init__(
        self,
        embedding_model: str = "nomic-embed-text",
        embedding_runtime: str = "ollama",
        normalize_embeddings: bool = True,
    ):
        self.embedding_model = embedding_model
        self.embedding_runtime_name = embedding_runtime
        self.normalize_embeddings = normalize_embeddings
        
        self._runtime = None
    
    @property
    def modality(self) -> Modality:
        return Modality.TEXT
    
    def _get_runtime(self):
        """Lazy load runtime."""
        if self._runtime is None:
            from ..runtime import get_runtime
            self._runtime = get_runtime(
                self.embedding_runtime_name,
                model_id=self.embedding_model
            )
        return self._runtime
    
    def process(
        self,
        input: ModalityInput,
        include_embedding: bool = True,
        detect_language: bool = False,
        **kwargs
    ) -> ModalityOutput:
        """
        Process text input.
        
        Args:
            input: Text input
            include_embedding: Whether to compute embedding
            detect_language: Whether to detect language
        """
        start = time.perf_counter()
        
        text = input.text or ""
        
        # Normalize text
        text = self._normalize(text)
        
        # Compute embedding
        embedding = None
        if include_embedding:
            embedding = self.embed(input)
        
        # Detect language
        language = None
        if detect_language:
            language = self._detect_language(text)
        
        processing_time = (time.perf_counter() - start) * 1000
        
        return ModalityOutput(
            modality=Modality.TEXT,
            text=text,
            embedding=embedding,
            model_used=self.embedding_model,
            processing_time_ms=processing_time,
            metadata={
                "language": language,
                "char_count": len(text),
                "word_count": len(text.split()),
            }
        )
    
    def embed(self, input: ModalityInput) -> List[float]:
        """Generate text embedding."""
        text = input.text or ""
        
        runtime = self._get_runtime()
        embedding = runtime.embed(text)
        
        if self.normalize_embeddings:
            embedding = self._normalize_vector(embedding)
        
        return embedding
    
    def to_text(self, input: ModalityInput) -> str:
        """Return text as-is."""
        return input.text or ""
    
    def _normalize(self, text: str) -> str:
        """Normalize text."""
        # Basic normalization
        text = text.strip()
        # Collapse multiple whitespace
        text = " ".join(text.split())
        return text
    
    def _normalize_vector(self, vec: List[float]) -> List[float]:
        """L2 normalize vector."""
        import math
        magnitude = math.sqrt(sum(x**2 for x in vec))
        if magnitude > 0:
            return [x / magnitude for x in vec]
        return vec
    
    def _detect_language(self, text: str) -> Optional[str]:
        """
        Simple language detection.
        For production, use langdetect or similar.
        """
        # Very simple heuristic
        if not text:
            return None
        
        # Check for common words
        text_lower = text.lower()
        
        # English markers
        english_words = {"the", "is", "are", "was", "were", "have", "has", "been"}
        if any(w in text_lower.split() for w in english_words):
            return "en"
        
        # Could add more language markers...
        
        return "unknown"
    
    def chunk(
        self,
        text: str,
        chunk_size: int = 512,
        overlap: int = 50,
    ) -> List[str]:
        """Split text into overlapping chunks."""
        words = text.split()
        chunks = []
        
        i = 0
        while i < len(words):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
            i += chunk_size - overlap
        
        return chunks
    
    def embed_chunks(
        self,
        text: str,
        chunk_size: int = 512,
        overlap: int = 50,
    ) -> List[Dict[str, Any]]:
        """Embed text in chunks."""
        chunks = self.chunk(text, chunk_size, overlap)
        
        results = []
        for i, chunk in enumerate(chunks):
            embedding = self.embed(ModalityInput.from_text(chunk))
            results.append({
                "index": i,
                "text": chunk,
                "embedding": embedding,
            })
        
        return results

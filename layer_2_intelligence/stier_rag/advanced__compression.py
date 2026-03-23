"""
Contextual Compression
======================

Removes irrelevant information from retrieved chunks to reduce noise and token usage.
"""

from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class CompressionStrategy(Enum):
    """Compression strategies."""
    RELEVANT_SENTENCES = "relevant_sentences"  # Keep only relevant sentences
    EXTRACTIVE = "extractive"  # Extract key phrases
    ABSTRACTIVE = "abstractive"  # Summarize (requires LLM)
    KEYWORD_FOCUSED = "keyword_focused"  # Keep sentences with query keywords


@dataclass
class CompressedChunk:
    """A compressed chunk of text."""
    original: str
    compressed: str
    compression_ratio: float  # compressed_len / original_len
    relevance_score: float
    strategy_used: CompressionStrategy


class ContextualCompressor:
    """
    Compresses retrieved chunks to remove irrelevant content.
    
    Example:
        ```python
        compressor = ContextualCompressor(
            strategy=CompressionStrategy.RELEVANT_SENTENCES
        )
        
        chunk = "Long document with many sentences..."
        query = "machine learning"
        
        compressed = compressor.compress(chunk, query)
        
        print(f"Original: {len(compressed.original)} chars")
        print(f"Compressed: {len(compressed.compressed)} chars")
        print(f"Ratio: {compressed.compression_ratio:.2f}")
        ```
    """
    
    def __init__(
        self,
        strategy: CompressionStrategy = CompressionStrategy.RELEVANT_SENTENCES,
        target_ratio: float = 0.5
    ):
        self.strategy = strategy
        self.target_ratio = target_ratio  # Target compression ratio
    
    def compress(
        self,
        chunk: str,
        query: str,
        min_relevance: float = 0.3
    ) -> CompressedChunk:
        """
        Compress chunk based on relevance to query.
        
        Args:
            chunk: Text to compress
            query: Query for relevance scoring
            min_relevance: Minimum relevance score to keep sentence
            
        Returns:
            CompressedChunk with compressed content
        """
        if self.strategy == CompressionStrategy.RELEVANT_SENTENCES:
            compressed, relevance = self._compress_relevant_sentences(
                chunk, query, min_relevance
            )
        elif self.strategy == CompressionStrategy.KEYWORD_FOCUSED:
            compressed, relevance = self._compress_keyword_focused(chunk, query)
        else:
            # Default: no compression
            compressed = chunk
            relevance = 1.0
        
        ratio = len(compressed) / len(chunk) if len(chunk) > 0 else 1.0
        
        return CompressedChunk(
            original=chunk,
            compressed=compressed,
            compression_ratio=ratio,
            relevance_score=relevance,
            strategy_used=self.strategy
        )
    
    def _compress_relevant_sentences(
        self,
        chunk: str,
        query: str,
        min_relevance: float
    ) -> tuple[str, float]:
        """Keep only sentences relevant to query."""
        # Simple sentence splitting
        sentences = self._split_sentences(chunk)
        
        if not sentences:
            return chunk, 1.0
        
        # Score each sentence
        query_terms = set(query.lower().split())
        
        relevant_sentences = []
        relevance_scores = []
        
        for sent in sentences:
            sent_terms = set(sent.lower().split())
            
            # Simple overlap-based relevance
            overlap = len(query_terms & sent_terms)
            relevance = overlap / len(query_terms) if query_terms else 0.0
            
            if relevance >= min_relevance:
                relevant_sentences.append(sent)
                relevance_scores.append(relevance)
        
        if not relevant_sentences:
            # Keep most relevant sentence if none pass threshold
            scores = []
            for sent in sentences:
                sent_terms = set(sent.lower().split())
                overlap = len(query_terms & sent_terms)
                scores.append(overlap / len(query_terms) if query_terms else 0.0)
            
            best_idx = max(range(len(scores)), key=lambda i: scores[i])
            relevant_sentences = [sentences[best_idx]]
            relevance_scores = [scores[best_idx]]
        
        compressed = " ".join(relevant_sentences)
        avg_relevance = sum(relevance_scores) / len(relevance_scores)
        
        return compressed, avg_relevance
    
    def _compress_keyword_focused(
        self,
        chunk: str,
        query: str
    ) -> tuple[str, float]:
        """Keep sentences containing query keywords."""
        sentences = self._split_sentences(chunk)
        query_keywords = query.lower().split()
        
        relevant_sentences = []
        for sent in sentences:
            sent_lower = sent.lower()
            if any(keyword in sent_lower for keyword in query_keywords):
                relevant_sentences.append(sent)
        
        if not relevant_sentences:
            relevant_sentences = sentences[:1]  # Keep first sentence
        
        compressed = " ".join(relevant_sentences)
        relevance = len(relevant_sentences) / len(sentences) if sentences else 1.0
        
        return compressed, relevance
    
    def _split_sentences(self, text: str) -> List[str]:
        """Simple sentence splitting."""
        import re
        
        # Split on period, exclamation, question mark followed by space/newline
        sentences = re.split(r'[.!?]+\s+', text)
        
        # Clean and filter
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences


__all__ = ['ContextualCompressor', 'CompressedChunk', 'CompressionStrategy']

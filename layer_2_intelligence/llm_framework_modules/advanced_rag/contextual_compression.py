"""
Contextual compression to remove irrelevant parts of retrieved chunks.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum


class CompressionStrategy(Enum):
    """Compression strategies."""
    EXTRACTIVE = "extractive"  # Extract relevant sentences
    ABSTRACTIVE = "abstractive"  # Summarize relevant parts
    FILTERING = "filtering"  # Filter by relevance threshold
    RANKING = "ranking"  # Rank and keep top sentences


@dataclass
class CompressedChunk:
    """Compressed version of a chunk."""
    original: str
    compressed: str
    relevance: float
    compression_ratio: float
    metadata: Dict[str, Any]
    sentences_kept: int
    sentences_removed: int


class ContextualCompressor:
    """
    Removes irrelevant content from retrieved chunks.
    
    After retrieval, chunks often contain irrelevant information.
    This compressor identifies and removes irrelevant parts while
    keeping the query-relevant content.
    """
    
    def __init__(self, strategy: CompressionStrategy = CompressionStrategy.EXTRACTIVE):
        self.strategy = strategy
    
    def compress(
        self,
        query: str,
        chunks: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        threshold: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        Compress chunks to remove irrelevant content.
        
        Args:
            query: User query
            chunks: Retrieved chunks
            metadata: Chunk metadata
            threshold: Relevance threshold (sentences below are removed)
            
        Returns:
            Compressed chunks with relevance scores
        """
        metadata = metadata or [{} for _ in chunks]
        
        compressed_chunks = []
        
        for chunk, meta in zip(chunks, metadata):
            compressed = self._compress_single(query, chunk, threshold)
            
            compressed_chunks.append({
                "chunk": compressed.compressed,
                "original": compressed.original,
                "relevance": compressed.relevance,
                "compression_ratio": compressed.compression_ratio,
                "metadata": {**meta, **{
                    "sentences_kept": compressed.sentences_kept,
                    "sentences_removed": compressed.sentences_removed
                }}
            })
        
        return compressed_chunks
    
    def _compress_single(
        self,
        query: str,
        chunk: str,
        threshold: float
    ) -> CompressedChunk:
        """Compress a single chunk."""
        if self.strategy == CompressionStrategy.EXTRACTIVE:
            return self._extractive_compress(query, chunk, threshold)
        elif self.strategy == CompressionStrategy.FILTERING:
            return self._filtering_compress(query, chunk, threshold)
        elif self.strategy == CompressionStrategy.RANKING:
            return self._ranking_compress(query, chunk, threshold)
        else:
            # Default to extractive
            return self._extractive_compress(query, chunk, threshold)
    
    def _extractive_compress(
        self,
        query: str,
        chunk: str,
        threshold: float
    ) -> CompressedChunk:
        """
        Extractive compression: keep relevant sentences.
        
        1. Split chunk into sentences
        2. Score each sentence for relevance to query
        3. Keep sentences above threshold
        """
        # Split into sentences
        sentences = self._split_sentences(chunk)
        
        if not sentences:
            return CompressedChunk(
                original=chunk,
                compressed=chunk,
                relevance=0.0,
                compression_ratio=1.0,
                metadata={},
                sentences_kept=0,
                sentences_removed=0
            )
        
        # Score each sentence
        query_terms = set(query.lower().split())
        sentence_scores = []
        
        for sentence in sentences:
            score = self._score_sentence(query_terms, sentence)
            sentence_scores.append((sentence, score))
        
        # Filter by threshold
        kept_sentences = [
            sent for sent, score in sentence_scores
            if score >= threshold
        ]
        
        # If nothing passes threshold, keep top sentence
        if not kept_sentences and sentence_scores:
            kept_sentences = [max(sentence_scores, key=lambda x: x[1])[0]]
        
        # Combine kept sentences
        compressed_text = " ".join(kept_sentences)
        
        # Calculate overall relevance (average of kept sentences)
        avg_relevance = (
            sum(score for _, score in sentence_scores if score >= threshold) / len(kept_sentences)
            if kept_sentences else 0.0
        )
        
        return CompressedChunk(
            original=chunk,
            compressed=compressed_text,
            relevance=avg_relevance,
            compression_ratio=len(compressed_text) / len(chunk) if chunk else 1.0,
            metadata={},
            sentences_kept=len(kept_sentences),
            sentences_removed=len(sentences) - len(kept_sentences)
        )
    
    def _filtering_compress(
        self,
        query: str,
        chunk: str,
        threshold: float
    ) -> CompressedChunk:
        """
        Filtering compression: remove low-relevance sentences.
        Similar to extractive but with different scoring.
        """
        return self._extractive_compress(query, chunk, threshold)
    
    def _ranking_compress(
        self,
        query: str,
        chunk: str,
        threshold: float
    ) -> CompressedChunk:
        """
        Ranking compression: keep top-ranked sentences.
        
        Instead of threshold, keep top K sentences.
        """
        sentences = self._split_sentences(chunk)
        
        if not sentences:
            return CompressedChunk(
                original=chunk,
                compressed=chunk,
                relevance=0.0,
                compression_ratio=1.0,
                metadata={},
                sentences_kept=0,
                sentences_removed=0
            )
        
        # Score sentences
        query_terms = set(query.lower().split())
        sentence_scores = [
            (sent, self._score_sentence(query_terms, sent))
            for sent in sentences
        ]
        
        # Sort by score
        sentence_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Keep top 50% or at least 1 sentence
        num_keep = max(1, len(sentences) // 2)
        kept_sentences = [sent for sent, _ in sentence_scores[:num_keep]]
        
        # Reconstruct in original order
        kept_set = set(kept_sentences)
        kept_in_order = [s for s in sentences if s in kept_set]
        
        compressed_text = " ".join(kept_in_order)
        avg_relevance = sum(score for _, score in sentence_scores[:num_keep]) / num_keep
        
        return CompressedChunk(
            original=chunk,
            compressed=compressed_text,
            relevance=avg_relevance,
            compression_ratio=len(compressed_text) / len(chunk) if chunk else 1.0,
            metadata={},
            sentences_kept=num_keep,
            sentences_removed=len(sentences) - num_keep
        )
    
    def _split_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences.
        
        Simple splitting - could be enhanced with NLTK, spaCy, etc.
        """
        import re
        
        # Split on sentence boundaries
        sentences = re.split(r'[.!?]+\s+', text)
        
        # Clean and filter empty
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def _score_sentence(self, query_terms: set, sentence: str) -> float:
        """
        Score sentence relevance to query.
        
        Uses simple heuristics:
        - Term overlap
        - Term density
        - Position (earlier = higher score)
        """
        sentence_lower = sentence.lower()
        sentence_terms = set(sentence_lower.split())
        
        # Term overlap
        overlap = len(query_terms & sentence_terms)
        overlap_score = overlap / len(query_terms) if query_terms else 0.0
        
        # Term density (what % of sentence is query terms)
        density = overlap / len(sentence_terms) if sentence_terms else 0.0
        
        # Combine scores
        score = overlap_score * 0.7 + density * 0.3
        
        return score
    
    def compress_with_llm(
        self,
        query: str,
        chunks: List[str],
        llm: Any,
        max_length: int = 200
    ) -> List[Dict[str, Any]]:
        """
        Use LLM to compress chunks (abstractive compression).
        
        Args:
            query: User query
            chunks: Chunks to compress
            llm: LLM for compression
            max_length: Max length of compressed output
            
        Returns:
            Compressed chunks
        """
        compressed = []
        
        for chunk in chunks:
            # Prompt LLM to extract relevant info
            prompt = f"""Extract only the information relevant to this question: {query}

Text: {chunk[:1000]}

Relevant information:"""
            
            # Get compression from LLM (placeholder)
            # compressed_text = llm.generate(prompt, max_length=max_length)
            compressed_text = chunk[:max_length]  # Placeholder
            
            compressed.append({
                "chunk": compressed_text,
                "original": chunk,
                "relevance": 0.7,  # Placeholder
                "compression_ratio": len(compressed_text) / len(chunk) if chunk else 1.0,
                "metadata": {"method": "llm_abstractive"}
            })
        
        return compressed

"""
Chunk Optimizer

Optimize chunk quality through various strategies.
"""

from dataclasses import dataclass
from typing import List
from enum import Enum
import re


class OptimizationStrategy(Enum):
    """Chunk optimization strategies"""
    MERGE_SMALL = "merge_small"  # Merge chunks below threshold
    SPLIT_LARGE = "split_large"  # Split chunks above threshold
    BALANCE = "balance"  # Balance chunk sizes
    QUALITY_FILTER = "quality_filter"  # Filter low-quality chunks


class QualityMetric(Enum):
    """Metrics for chunk quality"""
    COMPLETENESS = "completeness"  # Sentence completeness
    COHERENCE = "coherence"  # Semantic coherence
    SIZE = "size"  # Appropriate size
    STRUCTURE = "structure"  # Structure preservation


@dataclass
class ChunkQuality:
    """Quality assessment for a chunk"""
    completeness_score: float = 0.0
    coherence_score: float = 0.0
    size_score: float = 0.0
    structure_score: float = 0.0
    overall_score: float = 0.0


class ChunkOptimizer:
    """Optimize chunks for better retrieval quality"""
    
    def optimize(
        self,
        chunks: List['Chunk'],
        min_quality: float = 0.5
    ) -> List['Chunk']:
        """
        Optimize chunks.
        
        Args:
            chunks: Chunks to optimize
            min_quality: Minimum quality threshold
            
        Returns:
            Optimized chunks
        """
        # Score all chunks
        for chunk in chunks:
            quality = self._score_chunk(chunk)
            chunk.metadata.quality_score = quality.overall_score
        
        # Filter low-quality chunks
        chunks = [c for c in chunks if c.metadata.quality_score >= min_quality]
        
        return chunks
    
    def _score_chunk(self, chunk: 'Chunk') -> ChunkQuality:
        """Score chunk quality"""
        quality = ChunkQuality()
        
        # Completeness: Check if sentences are complete
        quality.completeness_score = self._score_completeness(chunk.content)
        
        # Size: Check if size is appropriate
        quality.size_score = self._score_size(chunk.token_count)
        
        # Structure: Check if structure is preserved
        quality.structure_score = self._score_structure(chunk)
        
        # Overall score (weighted average)
        quality.overall_score = (
            0.4 * quality.completeness_score +
            0.3 * quality.size_score +
            0.3 * quality.structure_score
        )
        
        return quality
    
    def _score_completeness(self, text: str) -> float:
        """Score sentence completeness"""
        # Check if text ends with sentence ending
        if re.search(r'[.!?]$', text.strip()):
            end_score = 1.0
        else:
            end_score = 0.5
        
        # Check if text starts with capital
        if text.strip() and text.strip()[0].isupper():
            start_score = 1.0
        else:
            start_score = 0.5
        
        return (end_score + start_score) / 2
    
    def _score_size(self, token_count: int, optimal_size: int = 512) -> float:
        """Score chunk size"""
        # Penalize chunks that are too small or too large
        if token_count < 50:
            return 0.3
        elif token_count < 100:
            return 0.6
        elif 200 <= token_count <= 800:
            return 1.0
        elif token_count > 1500:
            return 0.4
        else:
            return 0.8
    
    def _score_structure(self, chunk: 'Chunk') -> float:
        """Score structure preservation"""
        # Higher score if chunk has heading or structure info
        if chunk.metadata.heading:
            return 1.0
        elif chunk.metadata.element_type in ['code', 'table']:
            return 0.9
        else:
            return 0.7

"""
Reciprocal Rank Fusion (RRF)
=============================

Combines rankings from multiple retrieval sources using reciprocal ranks.
Formula: score = sum(1 / (k + rank)) for each result list.

RRF advantages:
- Doesn't require score normalization
- Handles different scoring scales
- Emphasizes top-ranked results
- Simple and effective
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum


class FusionMethod(Enum):
    """Result fusion methods."""
    RRF = "reciprocal_rank_fusion"  # Reciprocal Rank Fusion
    WEIGHTED = "weighted"  # Weighted score combination
    BORDA = "borda"  # Borda count voting
    MAX_SCORE = "max_score"  # Take maximum score


@dataclass
class FusionConfig:
    """Configuration for result fusion."""
    method: FusionMethod = FusionMethod.RRF
    rrf_k: int = 60  # Constant for RRF (typical value: 60)
    weights: Optional[List[float]] = None  # For weighted fusion
    normalize_scores: bool = True
    deduplication: bool = True  # Remove duplicates


class ReciprocalRankFusion:
    """
    Reciprocal Rank Fusion (RRF) for combining multiple retrieval results.
    
    Example:
        ```python
        rrf = ReciprocalRankFusion(k=60)
        
        # Multiple retrieval result lists
        dense_results = [{"chunk": "doc1", "score": 0.9}, ...]
        sparse_results = [{"chunk": "doc2", "score": 45.0}, ...]
        
        # Fuse results
        fused = rrf.fuse([dense_results, sparse_results], top_k=10)
        
        # Results are ranked by RRF score
        for result in fused:
            print(f"{result['chunk']}: {result['score']}")
        ```
    """
    
    def __init__(self, k: int = 60, config: Optional[FusionConfig] = None):
        """
        Initialize RRF.
        
        Args:
            k: RRF constant (default: 60). Higher values give more weight to lower ranks.
            config: Optional fusion configuration
        """
        self.k = k
        self.config = config or FusionConfig()
    
    def fuse(
        self,
        result_lists: List[List[Dict[str, Any]]],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Fuse results using RRF.
        
        Args:
            result_lists: List of result lists from different retrievers
            top_k: Number of results to return
            
        Returns:
            Fused and ranked results
        """
        if not result_lists:
            return []
        
        # Collect all unique documents with their RRF scores
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for result_list in result_lists:
            for rank, result in enumerate(result_list):
                # Use chunk as key (or ID if available)
                key = result.get("chunk") or result.get("id") or str(result)
                
                # Calculate RRF score
                rrf_score = 1.0 / (self.k + rank + 1)
                
                if key in doc_scores:
                    # Accumulate score
                    doc_scores[key]["score"] += rrf_score
                    doc_scores[key]["seen_in"].append(len(doc_scores[key]["seen_in"]))
                else:
                    # New document
                    doc_scores[key] = {
                        "chunk": result.get("chunk", ""),
                        "score": rrf_score,
                        "metadata": result.get("metadata", {}),
                        "original_scores": [result.get("score", 0.0)],
                        "seen_in": [0],  # Which result lists it appeared in
                        "min_rank": rank,
                        "max_rank": rank
                    }
                
                # Track min/max ranks
                doc_scores[key]["min_rank"] = min(doc_scores[key]["min_rank"], rank)
                doc_scores[key]["max_rank"] = max(doc_scores[key]["max_rank"], rank)
        
        # Convert to list and sort by score
        fused_results = list(doc_scores.values())
        fused_results.sort(key=lambda x: x["score"], reverse=True)
        
        # Add final ranks and metadata
        for rank, result in enumerate(fused_results):
            result["rank"] = rank
            result["fusion_method"] = "rrf"
            result["num_sources"] = len(result["seen_in"])
        
        # Limit to top_k
        if top_k:
            fused_results = fused_results[:top_k]
        
        return fused_results
    
    def fuse_with_weights(
        self,
        result_lists: List[List[Dict[str, Any]]],
        weights: List[float],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        RRF with different weights for each result list.
        
        Args:
            result_lists: Result lists
            weights: Weight for each list (e.g., [2.0, 1.0] weights first list 2x)
            top_k: Number of results
            
        Returns:
            Weighted RRF fusion
        """
        if len(weights) != len(result_lists):
            raise ValueError("Number of weights must match number of result lists")
        
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for weight, result_list in zip(weights, result_lists):
            for rank, result in enumerate(result_list):
                key = result.get("chunk") or result.get("id") or str(result)
                rrf_score = weight * (1.0 / (self.k + rank + 1))
                
                if key in doc_scores:
                    doc_scores[key]["score"] += rrf_score
                else:
                    doc_scores[key] = {
                        "chunk": result.get("chunk", ""),
                        "score": rrf_score,
                        "metadata": result.get("metadata", {}),
                        "rank": rank
                    }
        
        fused_results = list(doc_scores.values())
        fused_results.sort(key=lambda x: x["score"], reverse=True)
        
        if top_k:
            fused_results = fused_results[:top_k]
        
        return fused_results


__all__ = ['ReciprocalRankFusion', 'FusionConfig', 'FusionMethod']

"""
Result fusion methods for combining multiple retrieval results.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum
import math


class FusionMethod(Enum):
    """Result fusion methods."""
    RRF = "reciprocal_rank_fusion"  # Reciprocal Rank Fusion
    WEIGHTED = "weighted"  # Weighted score combination
    BORDA = "borda"  # Borda count voting
    CONDORCET = "condorcet"  # Condorcet method
    MAX_SCORE = "max_score"  # Take maximum score


@dataclass
class FusionConfig:
    """Configuration for result fusion."""
    method: FusionMethod = FusionMethod.RRF
    rrf_k: int = 60  # Constant for RRF
    weights: Optional[List[float]] = None  # For weighted fusion
    normalize_scores: bool = True
    deduplication: bool = True  # Remove duplicates


class ResultFuser:
    """
    Base class for result fusion.
    
    Combines multiple retrieval result lists using various fusion methods.
    """
    
    def __init__(self, config: Optional[FusionConfig] = None):
        """
        Initialize result fuser.
        
        Args:
            config: Fusion configuration
        """
        self.config = config or FusionConfig()
    
    def fuse(
        self,
        result_lists: List[List[Dict[str, Any]]],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Fuse multiple result lists.
        
        Args:
            result_lists: Multiple lists of results (each with 'id', 'score', etc.)
            top_k: Number of final results
            
        Returns:
            Fused results sorted by combined score
        """
        if not result_lists:
            return []
        
        # Apply fusion method
        if self.config.method == FusionMethod.RRF:
            fused = self._reciprocal_rank_fusion(result_lists)
        elif self.config.method == FusionMethod.WEIGHTED:
            fused = self._weighted_fusion(result_lists)
        elif self.config.method == FusionMethod.BORDA:
            fused = self._borda_fusion(result_lists)
        elif self.config.method == FusionMethod.MAX_SCORE:
            fused = self._max_score_fusion(result_lists)
        else:
            raise ValueError(f"Unknown fusion method: {self.config.method}")
        
        # Sort by final score
        fused = sorted(fused, key=lambda x: x['fused_score'], reverse=True)
        
        # Return top_k results
        if top_k:
            fused = fused[:top_k]
        
        return fused
    
    def _reciprocal_rank_fusion(
        self,
        result_lists: List[List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """
        Reciprocal Rank Fusion (RRF).
        
        Score = sum(1 / (k + rank_i)) for each list where doc appears
        """
        k = self.config.rrf_k
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for result_list in result_lists:
            for rank, result in enumerate(result_list, start=1):
                doc_id = result.get('id', result.get('chunk', str(result)))
                
                if doc_id not in doc_scores:
                    doc_scores[doc_id] = {
                        'id': doc_id,
                        'content': result.get('chunk', result.get('content', '')),
                        'metadata': result.get('metadata', {}),
                        'fused_score': 0.0,
                        'sources': []
                    }
                
                # RRF formula: 1 / (k + rank)
                rrf_score = 1.0 / (k + rank)
                doc_scores[doc_id]['fused_score'] += rrf_score
                doc_scores[doc_id]['sources'].append({
                    'rank': rank,
                    'score': result.get('score', 0.0),
                    'rrf_score': rrf_score
                })
        
        return list(doc_scores.values())
    
    def _weighted_fusion(
        self,
        result_lists: List[List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """
        Weighted score fusion.
        
        Combines scores using weights for each result list.
        """
        weights = self.config.weights
        if not weights:
            # Default to equal weights
            weights = [1.0 / len(result_lists)] * len(result_lists)
        
        if len(weights) != len(result_lists):
            raise ValueError("Number of weights must match number of result lists")
        
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for weight, result_list in zip(weights, result_lists):
            # Normalize scores if requested
            if self.config.normalize_scores and result_list:
                max_score = max(r.get('score', 1.0) for r in result_list)
                min_score = min(r.get('score', 0.0) for r in result_list)
                score_range = max_score - min_score if max_score != min_score else 1.0
            else:
                min_score = 0.0
                score_range = 1.0
            
            for result in result_list:
                doc_id = result.get('id', result.get('chunk', str(result)))
                score = result.get('score', 0.0)
                
                # Normalize score
                if self.config.normalize_scores:
                    normalized_score = (score - min_score) / score_range
                else:
                    normalized_score = score
                
                if doc_id not in doc_scores:
                    doc_scores[doc_id] = {
                        'id': doc_id,
                        'content': result.get('chunk', result.get('content', '')),
                        'metadata': result.get('metadata', {}),
                        'fused_score': 0.0,
                        'sources': []
                    }
                
                weighted_score = weight * normalized_score
                doc_scores[doc_id]['fused_score'] += weighted_score
                doc_scores[doc_id]['sources'].append({
                    'weight': weight,
                    'score': score,
                    'normalized_score': normalized_score,
                    'weighted_score': weighted_score
                })
        
        return list(doc_scores.values())
    
    def _borda_fusion(
        self,
        result_lists: List[List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """
        Borda count voting.
        
        Each result list votes for documents based on their rank.
        """
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for result_list in result_lists:
            n = len(result_list)
            
            for rank, result in enumerate(result_list):
                doc_id = result.get('id', result.get('chunk', str(result)))
                
                if doc_id not in doc_scores:
                    doc_scores[doc_id] = {
                        'id': doc_id,
                        'content': result.get('chunk', result.get('content', '')),
                        'metadata': result.get('metadata', {}),
                        'fused_score': 0.0,
                        'sources': []
                    }
                
                # Borda count: (n - rank) points
                borda_score = n - rank
                doc_scores[doc_id]['fused_score'] += borda_score
                doc_scores[doc_id]['sources'].append({
                    'rank': rank,
                    'borda_score': borda_score
                })
        
        return list(doc_scores.values())
    
    def _max_score_fusion(
        self,
        result_lists: List[List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """
        Maximum score fusion.
        
        Takes the maximum score across all result lists for each document.
        """
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for result_list in result_lists:
            for result in result_list:
                doc_id = result.get('id', result.get('chunk', str(result)))
                score = result.get('score', 0.0)
                
                if doc_id not in doc_scores:
                    doc_scores[doc_id] = {
                        'id': doc_id,
                        'content': result.get('chunk', result.get('content', '')),
                        'metadata': result.get('metadata', {}),
                        'fused_score': score,
                        'sources': [{'score': score}]
                    }
                else:
                    # Take maximum score
                    if score > doc_scores[doc_id]['fused_score']:
                        doc_scores[doc_id]['fused_score'] = score
                    doc_scores[doc_id]['sources'].append({'score': score})
        
        return list(doc_scores.values())


class ReciprocalRankFusion(ResultFuser):
    """
    Reciprocal Rank Fusion (RRF).
    
    Combines rankings from multiple sources using reciprocal ranks.
    Formula: score = sum(1 / (k + rank)) for each result list.
    
    RRF is particularly good because:
    - Doesn't require score normalization
    - Handles different scoring scales
    - Emphasizes top-ranked results
    - Simple and effective
    """
    
    def __init__(self, k: int = 60, config: Optional[FusionConfig] = None):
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
                # Use chunk as key (could use ID if available)
                key = result.get("chunk", str(result))
                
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
        
        # Add final ranks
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
            weights: Weight for each list
            top_k: Number of results
            
        Returns:
            Weighted RRF fusion
        """
        if len(weights) != len(result_lists):
            raise ValueError("Number of weights must match number of result lists")
        
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for weight, result_list in zip(weights, result_lists):
            for rank, result in enumerate(result_list):
                key = result.get("chunk", str(result))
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


class WeightedFusion(ResultFuser):
    """
    Weighted score fusion.
    
    Combines scores from different sources using weights.
    Requires score normalization if sources have different scales.
    """
    
    def __init__(
        self,
        weights: Optional[List[float]] = None,
        normalize: bool = True
    ):
        self.weights = weights
        self.normalize = normalize
    
    def fuse(
        self,
        result_lists: List[List[Dict[str, Any]]],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Weighted fusion of scores."""
        if not result_lists:
            return []
        
        # Default equal weights
        weights = self.weights or [1.0 / len(result_lists)] * len(result_lists)
        
        # Normalize scores if requested
        if self.normalize:
            result_lists = self._normalize_all(result_lists)
        
        # Combine scores
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for weight, result_list in zip(weights, result_lists):
            for result in result_list:
                key = result.get("chunk", str(result))
                score = result.get("score", 0.0) * weight
                
                if key in doc_scores:
                    doc_scores[key]["score"] += score
                else:
                    doc_scores[key] = {
                        "chunk": result.get("chunk", ""),
                        "score": score,
                        "metadata": result.get("metadata", {})
                    }
        
        # Sort and return
        fused_results = list(doc_scores.values())
        fused_results.sort(key=lambda x: x["score"], reverse=True)
        
        if top_k:
            fused_results = fused_results[:top_k]
        
        return fused_results
    
    def _normalize_all(
        self,
        result_lists: List[List[Dict[str, Any]]]
    ) -> List[List[Dict[str, Any]]]:
        """Normalize scores in all result lists."""
        normalized = []
        
        for result_list in result_lists:
            if not result_list:
                normalized.append([])
                continue
            
            scores = [r.get("score", 0.0) for r in result_list]
            max_score = max(scores) if scores else 1.0
            min_score = min(scores) if scores else 0.0
            score_range = max_score - min_score
            
            if score_range == 0:
                normalized.append(result_list)
                continue
            
            # Normalize to [0, 1]
            normalized_list = []
            for result in result_list:
                normalized_result = result.copy()
                original_score = result.get("score", 0.0)
                normalized_result["score"] = (original_score - min_score) / score_range
                normalized_result["original_score"] = original_score
                normalized_list.append(normalized_result)
            
            normalized.append(normalized_list)
        
        return normalized


class BordaFusion(ResultFuser):
    """
    Borda count voting.
    
    Each position in a ranking gives points:
    - 1st place: N points
    - 2nd place: N-1 points
    - etc.
    
    Documents get points from each result list they appear in.
    """
    
    def fuse(
        self,
        result_lists: List[List[Dict[str, Any]]],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Fuse using Borda count."""
        if not result_lists:
            return []
        
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for result_list in result_lists:
            n = len(result_list)
            
            for rank, result in enumerate(result_list):
                key = result.get("chunk", str(result))
                
                # Borda points: higher rank = more points
                points = n - rank
                
                if key in doc_scores:
                    doc_scores[key]["score"] += points
                else:
                    doc_scores[key] = {
                        "chunk": result.get("chunk", ""),
                        "score": points,
                        "metadata": result.get("metadata", {})
                    }
        
        # Sort and return
        fused_results = list(doc_scores.values())
        fused_results.sort(key=lambda x: x["score"], reverse=True)
        
        if top_k:
            fused_results = fused_results[:top_k]
        
        return fused_results


class DistributionBasedFusion(ResultFuser):
    """
    Fusion based on score distributions.
    
    Normalizes scores using z-scores or percentiles
    before combining.
    """
    
    def __init__(self, method: str = "zscore"):
        self.method = method  # "zscore" or "percentile"
    
    def fuse(
        self,
        result_lists: List[List[Dict[str, Any]]],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Fuse using distribution normalization."""
        if not result_lists:
            return []
        
        # Normalize each list
        normalized_lists = []
        
        for result_list in result_lists:
            if self.method == "zscore":
                normalized = self._zscore_normalize(result_list)
            else:
                normalized = self._percentile_normalize(result_list)
            
            normalized_lists.append(normalized)
        
        # Combine normalized scores
        doc_scores: Dict[str, Dict[str, Any]] = {}
        
        for result_list in normalized_lists:
            for result in result_list:
                key = result.get("chunk", str(result))
                score = result.get("normalized_score", 0.0)
                
                if key in doc_scores:
                    doc_scores[key]["score"] += score
                else:
                    doc_scores[key] = {
                        "chunk": result.get("chunk", ""),
                        "score": score,
                        "metadata": result.get("metadata", {})
                    }
        
        fused_results = list(doc_scores.values())
        fused_results.sort(key=lambda x: x["score"], reverse=True)
        
        if top_k:
            fused_results = fused_results[:top_k]
        
        return fused_results
    
    def _zscore_normalize(
        self,
        result_list: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Normalize using z-scores."""
        if not result_list:
            return []
        
        scores = [r.get("score", 0.0) for r in result_list]
        mean = sum(scores) / len(scores)
        variance = sum((s - mean) ** 2 for s in scores) / len(scores)
        std_dev = math.sqrt(variance) if variance > 0 else 1.0
        
        normalized = []
        for result in result_list:
            r = result.copy()
            score = result.get("score", 0.0)
            r["normalized_score"] = (score - mean) / std_dev if std_dev > 0 else 0.0
            normalized.append(r)
        
        return normalized
    
    def _percentile_normalize(
        self,
        result_list: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Normalize using percentile ranks."""
        if not result_list:
            return []
        
        # Sort by score
        sorted_results = sorted(result_list, key=lambda x: x.get("score", 0.0))
        
        # Assign percentile ranks
        normalized = []
        n = len(sorted_results)
        
        for i, result in enumerate(sorted_results):
            r = result.copy()
            r["normalized_score"] = i / (n - 1) if n > 1 else 1.0
            normalized.append(r)
        
        return normalized

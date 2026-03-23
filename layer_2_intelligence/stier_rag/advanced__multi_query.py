"""
Multi-Query Retrieval
=====================

Generates multiple query variations and combines results using RRF.
Improves recall by covering different ways to ask the same question.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from .fusion import ReciprocalRankFusion


@dataclass
class QueryVariation:
    """A variation of the original query."""
    query: str
    variation_type: str  # rephrased, focused, broadened, etc.
    confidence: float = 1.0


class MultiQueryRetriever:
    """
    Generates query variations and retrieves from each.
    
    Example:
        ```python
        multi_query = MultiQueryRetriever(num_variations=3)
        
        # Generate variations
        variations = multi_query.generate_variations(
            "How to train a neural network?"
        )
        
        # Results would include:
        # - "What is the process for training neural networks?"
        # - "Neural network training methods"
        # - "Steps to optimize a neural network model"
        ```
    """
    
    def __init__(self, num_variations: int = 3):
        self.num_variations = num_variations
        self.rrf = ReciprocalRankFusion(k=60)
    
    def generate_variations(
        self,
        query: str,
        num: Optional[int] = None
    ) -> List[QueryVariation]:
        """
        Generate query variations.
        
        Args:
            query: Original query
            num: Number of variations (overrides default)
            
        Returns:
            List of query variations
        """
        n = num or self.num_variations
        
        variations = [
            QueryVariation(query=query, variation_type="original", confidence=1.0)
        ]
        
        # Generate variations using templates
        variations.extend(self._template_variations(query, n))
        
        return variations[:n+1]  # Original + n variations
    
    def _template_variations(
        self,
        query: str,
        num: int
    ) -> List[QueryVariation]:
        """Generate variations using templates."""
        templates = [
            ("What is {query}?", "question"),
            ("Explain {query}", "explanation"),
            ("{query} methods", "focused_methods"),
            ("How to {query}?", "how_to"),
            ("{query} examples", "focused_examples"),
            ("Best practices for {query}", "best_practices"),
            ("{query} tutorial", "tutorial"),
            ("{query} guide", "guide"),
        ]
        
        variations = []
        for i in range(min(num, len(templates))):
            template, var_type = templates[i]
            
            # Simple template filling
            if "{query}" in template:
                variation = template.replace("{query}", query)
            else:
                variation = f"{template} {query}"
            
            variations.append(QueryVariation(
                query=variation,
                variation_type=var_type,
                confidence=0.9 - (i * 0.1)
            ))
        
        return variations
    
    def combine_results(
        self,
        result_lists: List[List[Dict[str, Any]]],
        weights: Optional[List[float]] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Combine results from multiple query variations.
        
        Args:
            result_lists: Results from each variation
            weights: Optional weights for each variation (higher = more important)
            top_k: Number of final results
            
        Returns:
            Fused results ranked by RRF
        """
        if weights:
            return self.rrf.fuse_with_weights(result_lists, weights, top_k)
        else:
            # Weight original query higher
            default_weights = [2.0] + [1.0] * (len(result_lists) - 1)
            return self.rrf.fuse_with_weights(result_lists, default_weights, top_k)


__all__ = ['MultiQueryRetriever', 'QueryVariation']

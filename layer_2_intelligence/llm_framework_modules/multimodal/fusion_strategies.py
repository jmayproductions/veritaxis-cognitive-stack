"""
Advanced Cross-Modal Fusion

Implements fusion strategies for combining information across modalities:
- Early fusion: Combine raw features before processing
- Late fusion: Combine decisions after separate processing
- Cross-attention: Let modalities attend to each other
- Adaptive fusion: Learn optimal fusion weights
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass


class FusionStrategy(Enum):
    """Fusion strategies for multimodal integration"""
    EARLY = "early"          # Concatenate embeddings
    LATE = "late"            # Average logits/scores
    CROSS_ATTENTION = "cross_attention"  # Cross-modal attention
    ADAPTIVE = "adaptive"    # Learned fusion weights
    HIERARCHICAL = "hierarchical"  # Multi-level fusion


@dataclass
class MultimodalInput:
    """Container for multimodal inputs"""
    text_embedding: Optional[np.ndarray] = None
    image_embedding: Optional[np.ndarray] = None
    audio_embedding: Optional[np.ndarray] = None
    video_embedding: Optional[np.ndarray] = None
    metadata: Optional[Dict[str, Any]] = None


class EarlyFusion:
    """
    Early fusion: Concatenate embeddings from different modalities
    
    Simple but effective - works well when modalities are complementary
    """
    
    def __init__(self, normalize: bool = True):
        """
        Initialize early fusion
        
        Args:
            normalize: Whether to L2-normalize embeddings before fusion
        """
        self.normalize = normalize
    
    def fuse(self, inputs: MultimodalInput) -> np.ndarray:
        """
        Fuse multimodal inputs
        
        Args:
            inputs: MultimodalInput container
            
        Returns:
            Fused embedding vector
        """
        embeddings = []
        
        # Collect available embeddings
        if inputs.text_embedding is not None:
            emb = inputs.text_embedding
            if self.normalize:
                emb = emb / (np.linalg.norm(emb) + 1e-8)
            embeddings.append(emb)
        
        if inputs.image_embedding is not None:
            emb = inputs.image_embedding
            if self.normalize:
                emb = emb / (np.linalg.norm(emb) + 1e-8)
            embeddings.append(emb)
        
        if inputs.audio_embedding is not None:
            emb = inputs.audio_embedding
            if self.normalize:
                emb = emb / (np.linalg.norm(emb) + 1e-8)
            embeddings.append(emb)
        
        if inputs.video_embedding is not None:
            emb = inputs.video_embedding
            if self.normalize:
                emb = emb / (np.linalg.norm(emb) + 1e-8)
            embeddings.append(emb)
        
        if not embeddings:
            raise ValueError("No embeddings provided")
        
        # Concatenate all embeddings
        fused = np.concatenate(embeddings)
        
        return fused


class LateFusion:
    """
    Late fusion: Combine predictions/scores from separate models
    
    Allows each modality to make independent decisions first
    """
    
    def __init__(self, strategy: str = "average"):
        """
        Initialize late fusion
        
        Args:
            strategy: Fusion strategy (average, weighted_average, max, voting)
        """
        self.strategy = strategy
        self.weights = None
    
    def fuse_scores(
        self,
        scores: Dict[str, float],
        weights: Optional[Dict[str, float]] = None
    ) -> float:
        """
        Fuse scores from different modalities
        
        Args:
            scores: Dictionary mapping modality to score
            weights: Optional weights for weighted averaging
            
        Returns:
            Fused score
        """
        if not scores:
            return 0.0
        
        if self.strategy == "average":
            return sum(scores.values()) / len(scores)
        
        elif self.strategy == "weighted_average":
            if weights is None:
                # Equal weights
                weights = {k: 1.0 / len(scores) for k in scores}
            
            total = sum(scores[k] * weights.get(k, 1.0) for k in scores)
            weight_sum = sum(weights.get(k, 1.0) for k in scores)
            return total / weight_sum
        
        elif self.strategy == "max":
            return max(scores.values())
        
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")
    
    def fuse_rankings(
        self,
        rankings: Dict[str, List[Any]],
        method: str = "borda"
    ) -> List[Any]:
        """
        Fuse rankings from different modalities
        
        Args:
            rankings: Dictionary mapping modality to ranked results
            method: Fusion method (borda, reciprocal_rank, rrf)
            
        Returns:
            Fused ranking
        """
        if not rankings:
            return []
        
        # Collect all unique items
        all_items = set()
        for ranking in rankings.values():
            all_items.update(ranking)
        
        if method == "borda":
            # Borda count: assign points based on position
            scores = {item: 0.0 for item in all_items}
            
            for ranking in rankings.values():
                n = len(ranking)
                for i, item in enumerate(ranking):
                    # Higher rank = more points
                    scores[item] += (n - i)
            
            # Sort by score
            return sorted(all_items, key=lambda x: scores[x], reverse=True)
        
        elif method == "reciprocal_rank" or method == "rrf":
            # Reciprocal Rank Fusion
            scores = {item: 0.0 for item in all_items}
            k = 60  # RRF constant
            
            for ranking in rankings.values():
                for i, item in enumerate(ranking):
                    scores[item] += 1.0 / (k + i + 1)
            
            return sorted(all_items, key=lambda x: scores[x], reverse=True)
        
        else:
            raise ValueError(f"Unknown method: {method}")


class CrossModalAttention(nn.Module):
    """
    Cross-modal attention: Let modalities attend to each other
    
    Useful for finding relationships between modalities
    """
    
    def __init__(
        self,
        embed_dim: int,
        num_heads: int = 8,
        dropout: float = 0.1
    ):
        """
        Initialize cross-attention
        
        Args:
            embed_dim: Embedding dimension
            num_heads: Number of attention heads
            dropout: Dropout rate
        """
        super().__init__()
        
        self.embed_dim = embed_dim
        self.num_heads = num_heads
        
        self.q_proj = nn.Linear(embed_dim, embed_dim)
        self.k_proj = nn.Linear(embed_dim, embed_dim)
        self.v_proj = nn.Linear(embed_dim, embed_dim)
        self.out_proj = nn.Linear(embed_dim, embed_dim)
        
        self.dropout = nn.Dropout(dropout)
        self.scale = (embed_dim // num_heads) ** -0.5
    
    def forward(
        self,
        query: torch.Tensor,
        key: torch.Tensor,
        value: torch.Tensor
    ) -> torch.Tensor:
        """
        Cross-attention forward pass
        
        Args:
            query: Query embeddings (batch, seq_len, embed_dim)
            key: Key embeddings (batch, seq_len, embed_dim)
            value: Value embeddings (batch, seq_len, embed_dim)
            
        Returns:
            Attended output (batch, seq_len, embed_dim)
        """
        batch_size = query.size(0)
        
        # Project inputs
        q = self.q_proj(query)
        k = self.k_proj(key)
        v = self.v_proj(value)
        
        # Reshape for multi-head attention
        q = q.view(batch_size, -1, self.num_heads, self.embed_dim // self.num_heads)
        k = k.view(batch_size, -1, self.num_heads, self.embed_dim // self.num_heads)
        v = v.view(batch_size, -1, self.num_heads, self.embed_dim // self.num_heads)
        
        q = q.transpose(1, 2)  # (batch, heads, seq, dim_per_head)
        k = k.transpose(1, 2)
        v = v.transpose(1, 2)
        
        # Attention scores
        scores = torch.matmul(q, k.transpose(-2, -1)) * self.scale
        attn_weights = torch.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)
        
        # Apply attention to values
        attn_output = torch.matmul(attn_weights, v)
        
        # Reshape back
        attn_output = attn_output.transpose(1, 2).contiguous()
        attn_output = attn_output.view(batch_size, -1, self.embed_dim)
        
        # Output projection
        output = self.out_proj(attn_output)
        
        return output


class AdaptiveFusion(nn.Module):
    """
    Adaptive fusion: Learn optimal fusion weights
    
    Learns to weight modalities differently based on context
    """
    
    def __init__(self, num_modalities: int, hidden_dim: int = 128):
        """
        Initialize adaptive fusion
        
        Args:
            num_modalities: Number of modalities to fuse
            hidden_dim: Hidden layer dimension
        """
        super().__init__()
        
        self.num_modalities = num_modalities
        
        # Fusion weight predictor
        self.weight_net = nn.Sequential(
            nn.Linear(num_modalities, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, num_modalities),
            nn.Softmax(dim=-1)
        )
    
    def forward(
        self,
        embeddings: List[torch.Tensor],
        confidence_scores: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Adaptive fusion forward pass
        
        Args:
            embeddings: List of embedding tensors from each modality
            confidence_scores: Optional confidence scores for each modality
            
        Returns:
            Fused embedding
        """
        if len(embeddings) != self.num_modalities:
            raise ValueError(f"Expected {self.num_modalities} embeddings, got {len(embeddings)}")
        
        # Stack embeddings
        stacked = torch.stack(embeddings, dim=1)  # (batch, num_modalities, embed_dim)
        
        # Compute fusion weights
        if confidence_scores is None:
            # Use mean of embeddings as context
            context = stacked.mean(dim=-1)  # (batch, num_modalities)
        else:
            context = confidence_scores
        
        weights = self.weight_net(context)  # (batch, num_modalities)
        weights = weights.unsqueeze(-1)  # (batch, num_modalities, 1)
        
        # Weighted sum
        fused = (stacked * weights).sum(dim=1)  # (batch, embed_dim)
        
        return fused


class MultimodalFusionEngine:
    """
    High-level fusion engine that combines multiple strategies
    
    Provides simple API for multimodal fusion
    """
    
    def __init__(self, default_strategy: FusionStrategy = FusionStrategy.EARLY):
        """
        Initialize fusion engine
        
        Args:
            default_strategy: Default fusion strategy
        """
        self.default_strategy = default_strategy
        
        # Initialize fusion modules
        self.early_fusion = EarlyFusion()
        self.late_fusion = LateFusion()
    
    def fuse_embeddings(
        self,
        inputs: MultimodalInput,
        strategy: Optional[FusionStrategy] = None
    ) -> np.ndarray:
        """
        Fuse multimodal embeddings
        
        Args:
            inputs: MultimodalInput container
            strategy: Fusion strategy (uses default if None)
            
        Returns:
            Fused embedding
        """
        strategy = strategy or self.default_strategy
        
        if strategy == FusionStrategy.EARLY:
            return self.early_fusion.fuse(inputs)
        else:
            raise NotImplementedError(f"Strategy {strategy} not yet implemented")
    
    def fuse_search_results(
        self,
        results_by_modality: Dict[str, List[Dict[str, Any]]],
        method: str = "rrf"
    ) -> List[Dict[str, Any]]:
        """
        Fuse search results from multiple modalities
        
        Args:
            results_by_modality: Dictionary mapping modality to results
            method: Fusion method
            
        Returns:
            Fused and re-ranked results
        """
        # Extract rankings (document IDs)
        rankings = {}
        all_docs = {}
        
        for modality, results in results_by_modality.items():
            ranking = []
            for result in results:
                doc_id = result.get("id", id(result))
                ranking.append(doc_id)
                all_docs[doc_id] = result
            rankings[modality] = ranking
        
        # Fuse rankings
        fused_ranking = self.late_fusion.fuse_rankings(rankings, method=method)
        
        # Return documents in fused order
        return [all_docs[doc_id] for doc_id in fused_ranking if doc_id in all_docs]


# Convenience functions
def fuse_multimodal_embeddings(
    text_emb: Optional[np.ndarray] = None,
    image_emb: Optional[np.ndarray] = None,
    audio_emb: Optional[np.ndarray] = None,
    video_emb: Optional[np.ndarray] = None,
    strategy: str = "early"
) -> np.ndarray:
    """
    Convenience function to fuse embeddings
    
    Args:
        text_emb: Text embedding
        image_emb: Image embedding
        audio_emb: Audio embedding
        video_emb: Video embedding
        strategy: Fusion strategy
        
    Returns:
        Fused embedding
    """
    inputs = MultimodalInput(
        text_embedding=text_emb,
        image_embedding=image_emb,
        audio_embedding=audio_emb,
        video_embedding=video_emb
    )
    
    engine = MultimodalFusionEngine(
        default_strategy=FusionStrategy(strategy)
    )
    
    return engine.fuse_embeddings(inputs)

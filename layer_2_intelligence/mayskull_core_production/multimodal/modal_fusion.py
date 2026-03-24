"""
MaySkull Modal Fusion Engine

Cross-modal fusion using attention mechanisms and weighted averaging.
"""

from typing import Dict, List, Optional, Tuple
from enum import Enum
from uuid import UUID
import logging
import time

import numpy as np

from .modality import ModalityType
from .schemas import (
    MultimodalInput,
    ProcessedModal,
    ModalEmbedding,
    ModalFusionResult,
    CrossModalAssociation,
    ModalityConfig
)

logger = logging.getLogger(__name__)


class FusionStrategy(Enum):
    """Strategies for fusing multimodal embeddings"""
    
    CONCATENATION = "concatenation"  # Simple concatenation
    WEIGHTED_AVERAGE = "weighted_average"  # Weighted average
    ATTENTION = "attention"  # Cross-modal attention
    MAX_POOLING = "max_pooling"  # Element-wise max
    LEARNED_FUSION = "learned_fusion"  # Neural fusion (requires training)


class ModalFusionEngine:
    """
    Cross-modal fusion engine for combining embeddings from multiple modalities.
    
    Supports:
    - Multiple fusion strategies
    - Cross-modal attention
    - Adaptive weighting based on modality importance
    - Association discovery between modalities
    """
    
    def __init__(self, config: Optional[ModalityConfig] = None):
        self.config = config or ModalityConfig()
        self._initialized = False
        
        # Fusion weights (learned or configured)
        self._modality_weights: Dict[ModalityType, float] = {
            ModalityType.TEXT: 0.4,
            ModalityType.IMAGE: 0.3,
            ModalityType.AUDIO: 0.2,
            ModalityType.VIDEO: 0.3,
        }
    
    def initialize(self) -> bool:
        """Initialize fusion engine"""
        if self._initialized:
            return True
        
        try:
            logger.info("Initializing modal fusion engine")
            self._initialized = True
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize fusion engine: {e}")
            return False
    
    def fuse(
        self,
        processed_modals: Dict[ModalityType, ProcessedModal],
        input_id: UUID,
        strategy: Optional[FusionStrategy] = None
    ) -> ModalFusionResult:
        """
        Fuse multiple modality embeddings.
        
        Args:
            processed_modals: Dict of processed modalities
            input_id: UUID of the multimodal input
            strategy: Fusion strategy to use
            
        Returns:
            ModalFusionResult: Fused embedding and metadata
        """
        start_time = time.time()
        
        if not self._initialized:
            self.initialize()
        
        strategy = strategy or FusionStrategy(self.config.fusion_strategy)
        
        result = ModalFusionResult(
            input_id=input_id,
            fusion_strategy=strategy.value,
            fusion_model="MaySkullFusionEngine",
        )
        
        try:
            # Extract embeddings
            embeddings: Dict[ModalityType, ModalEmbedding] = {}
            for modality, processed in processed_modals.items():
                if processed.embedding:
                    embeddings[modality] = processed.embedding
            
            if not embeddings:
                logger.warning("No embeddings to fuse")
                return result
            
            result.source_modalities = list(embeddings.keys())
            result.source_embeddings = embeddings
            
            # Perform fusion based on strategy
            if strategy == FusionStrategy.CONCATENATION:
                fused = self._fuse_concatenation(embeddings)
            elif strategy == FusionStrategy.WEIGHTED_AVERAGE:
                fused = self._fuse_weighted_average(embeddings)
            elif strategy == FusionStrategy.ATTENTION:
                fused = self._fuse_attention(embeddings)
            elif strategy == FusionStrategy.MAX_POOLING:
                fused = self._fuse_max_pooling(embeddings)
            else:
                logger.warning(f"Unknown fusion strategy: {strategy}, using weighted average")
                fused = self._fuse_weighted_average(embeddings)
            
            result.fused_embedding = fused
            
            # Discover cross-modal associations
            if self.config.enable_cross_modal_associations:
                associations = self._discover_associations(embeddings, input_id)
                result.associations = associations
                result.alignment_quality = self._compute_alignment_quality(associations)
            
            # Compute fusion weights
            result.fusion_weights = self._compute_fusion_weights(embeddings)
            
        except Exception as e:
            logger.error(f"Error during fusion: {e}")
        
        result.processing_time_ms = (time.time() - start_time) * 1000
        return result
    
    def _fuse_concatenation(
        self,
        embeddings: Dict[ModalityType, ModalEmbedding]
    ) -> ModalEmbedding:
        """Concatenate all embeddings"""
        vectors = []
        for modality in sorted(embeddings.keys(), key=lambda x: x.value):
            emb = embeddings[modality]
            # Normalize before concatenation
            if not emb.normalized:
                emb.normalize()
            vectors.append(emb.vector)
        
        fused_vector = np.concatenate(vectors)
        
        return ModalEmbedding(
            modality_type=ModalityType.MULTIMODAL,
            vector=fused_vector,
            dimension=len(fused_vector),
            model_name="concatenation",
            model_version="1.0",
            normalized=False,
            metadata={'num_modalities': len(embeddings)}
        )
    
    def _fuse_weighted_average(
        self,
        embeddings: Dict[ModalityType, ModalEmbedding]
    ) -> ModalEmbedding:
        """Weighted average of embeddings"""
        # Get common dimension (use first embedding's dimension)
        target_dim = next(iter(embeddings.values())).dimension
        
        # Ensure all embeddings have same dimension
        normalized_embeddings = {}
        for modality, emb in embeddings.items():
            if not emb.normalized:
                emb.normalize()
            
            # Pad or truncate to target dimension
            if emb.dimension < target_dim:
                padded = np.pad(emb.vector, (0, target_dim - emb.dimension))
                normalized_embeddings[modality] = padded
            elif emb.dimension > target_dim:
                normalized_embeddings[modality] = emb.vector[:target_dim]
            else:
                normalized_embeddings[modality] = emb.vector
        
        # Compute weighted average
        weights = self._compute_fusion_weights(embeddings)
        total_weight = sum(weights.values())
        
        fused_vector = np.zeros(target_dim)
        for modality, vector in normalized_embeddings.items():
            weight = weights.get(modality, 0.0) / total_weight
            fused_vector += weight * vector
        
        return ModalEmbedding(
            modality_type=ModalityType.MULTIMODAL,
            vector=fused_vector,
            dimension=target_dim,
            model_name="weighted_average",
            model_version="1.0",
            normalized=False,
            metadata={'weights': weights}
        ).normalize()
    
    def _fuse_attention(
        self,
        embeddings: Dict[ModalityType, ModalEmbedding]
    ) -> ModalEmbedding:
        """Cross-modal attention fusion"""
        # Get common dimension
        target_dim = next(iter(embeddings.values())).dimension
        
        # Normalize and pad embeddings
        vectors = []
        modalities = []
        
        for modality, emb in embeddings.items():
            if not emb.normalized:
                emb.normalize()
            
            if emb.dimension < target_dim:
                padded = np.pad(emb.vector, (0, target_dim - emb.dimension))
                vectors.append(padded)
            elif emb.dimension > target_dim:
                vectors.append(emb.vector[:target_dim])
            else:
                vectors.append(emb.vector)
            
            modalities.append(modality)
        
        vectors_array = np.array(vectors)  # Shape: (num_modalities, target_dim)
        
        # Compute attention scores (similarity between modalities)
        # scores[i,j] = similarity between modality i and j
        attention_scores = np.dot(vectors_array, vectors_array.T)
        
        # Softmax over each row
        attention_scores = self._softmax(attention_scores, axis=1)
        
        # Apply attention weights
        fused_vector = np.dot(attention_scores.mean(axis=0), vectors_array)
        
        return ModalEmbedding(
            modality_type=ModalityType.MULTIMODAL,
            vector=fused_vector,
            dimension=target_dim,
            model_name="attention",
            model_version="1.0",
            normalized=False,
            metadata={
                'attention_scores': attention_scores.tolist(),
                'modalities': [m.value for m in modalities]
            }
        ).normalize()
    
    def _fuse_max_pooling(
        self,
        embeddings: Dict[ModalityType, ModalEmbedding]
    ) -> ModalEmbedding:
        """Element-wise max pooling"""
        target_dim = next(iter(embeddings.values())).dimension
        
        # Normalize and pad embeddings
        vectors = []
        for emb in embeddings.values():
            if not emb.normalized:
                emb.normalize()
            
            if emb.dimension < target_dim:
                padded = np.pad(emb.vector, (0, target_dim - emb.dimension))
                vectors.append(padded)
            elif emb.dimension > target_dim:
                vectors.append(emb.vector[:target_dim])
            else:
                vectors.append(emb.vector)
        
        # Element-wise max
        fused_vector = np.max(vectors, axis=0)
        
        return ModalEmbedding(
            modality_type=ModalityType.MULTIMODAL,
            vector=fused_vector,
            dimension=target_dim,
            model_name="max_pooling",
            model_version="1.0",
            normalized=False
        ).normalize()
    
    def _discover_associations(
        self,
        embeddings: Dict[ModalityType, ModalEmbedding],
        input_id: UUID
    ) -> List[CrossModalAssociation]:
        """Discover associations between modalities"""
        associations = []
        
        modality_list = list(embeddings.items())
        
        # Compare all pairs
        for i, (mod1, emb1) in enumerate(modality_list):
            for mod2, emb2 in modality_list[i+1:]:
                try:
                    similarity = emb1.similarity(emb2)
                    
                    if similarity >= self.config.association_threshold:
                        association = CrossModalAssociation(
                            source_modality=mod1,
                            target_modality=mod2,
                            source_id=input_id,
                            target_id=input_id,
                            similarity_score=similarity,
                            association_type="semantic",
                            confidence=similarity,
                        )
                        associations.append(association)
                        
                except Exception as e:
                    logger.error(f"Failed to compute association between {mod1} and {mod2}: {e}")
        
        return associations
    
    def _compute_alignment_quality(
        self,
        associations: List[CrossModalAssociation]
    ) -> float:
        """Compute overall alignment quality from associations"""
        if not associations:
            return 0.0
        
        return np.mean([assoc.similarity_score for assoc in associations])
    
    def _compute_fusion_weights(
        self,
        embeddings: Dict[ModalityType, ModalEmbedding]
    ) -> Dict[ModalityType, float]:
        """Compute fusion weights for each modality"""
        weights = {}
        
        for modality in embeddings.keys():
            # Use configured weights or default
            weights[modality] = self._modality_weights.get(modality, 0.25)
        
        # Normalize weights
        total = sum(weights.values())
        if total > 0:
            weights = {k: v/total for k, v in weights.items()}
        
        return weights
    
    def set_modality_weights(self, weights: Dict[ModalityType, float]):
        """Set custom fusion weights for modalities"""
        self._modality_weights.update(weights)
    
    @staticmethod
    def _softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
        """Compute softmax"""
        exp_x = np.exp(x - np.max(x, axis=axis, keepdims=True))
        return exp_x / np.sum(exp_x, axis=axis, keepdims=True)
    
    def cleanup(self):
        """Cleanup resources"""
        self._initialized = False

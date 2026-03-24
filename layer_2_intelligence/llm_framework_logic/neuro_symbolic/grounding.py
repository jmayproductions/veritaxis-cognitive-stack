"""
Symbol Grounding
=================

Ground abstract symbols in perceptual and contextual experiences.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import numpy as np


class GroundingStrategy(Enum):
    """Symbol grounding strategies"""
    PERCEPTUAL = "perceptual"  # Via sensory data
    CONTEXTUAL = "contextual"  # Via context
    LINGUISTIC = "linguistic"  # Via language
    EMBODIED = "embodied"  # Via interaction
    SOCIAL = "social"  # Via social consensus
    HYBRID = "hybrid"  # Multiple strategies


@dataclass
class GroundingResult:
    """Result of symbol grounding"""
    symbol: str
    strategy: GroundingStrategy
    
    # Grounding evidence
    grounding_data: Dict[str, Any] = field(default_factory=dict)
    
    # Confidence
    confidence: float = 0.5
    
    # Verification
    verified: bool = False
    verification_method: str = ""
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)


class PerceptualGrounding:
    """Ground symbols in perceptual experience"""
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        
        # Symbol to perception mapping
        self.symbol_perceptions: Dict[str, List[np.ndarray]] = {}
        
        # Perception prototypes
        self.prototypes: Dict[str, np.ndarray] = {}
    
    def associate_perception(
        self,
        symbol: str,
        perception: np.ndarray
    ):
        """Associate symbol with perceptual data"""
        if symbol not in self.symbol_perceptions:
            self.symbol_perceptions[symbol] = []
        
        self.symbol_perceptions[symbol].append(perception)
        
        # Update prototype (running average)
        self._update_prototype(symbol)
    
    def _update_prototype(self, symbol: str):
        """Update perceptual prototype for symbol"""
        perceptions = self.symbol_perceptions[symbol]
        
        if perceptions:
            # Average of all perceptions
            prototype = np.mean(perceptions, axis=0)
            self.prototypes[symbol] = prototype
    
    def ground_symbol(
        self,
        symbol: str,
        perception: np.ndarray
    ) -> GroundingResult:
        """
        Ground symbol via perceptual similarity
        
        Args:
            symbol: Symbol to ground
            perception: Perceptual data
        
        Returns:
            GroundingResult
        """
        if symbol not in self.prototypes:
            # No grounding available
            return GroundingResult(
                symbol=symbol,
                strategy=GroundingStrategy.PERCEPTUAL,
                confidence=0.0
            )
        
        # Compare with prototype
        prototype = self.prototypes[symbol]
        
        # Cosine similarity
        dot_product = np.dot(perception, prototype)
        norm_product = np.linalg.norm(perception) * np.linalg.norm(prototype)
        
        if norm_product == 0:
            similarity = 0.0
        else:
            similarity = dot_product / norm_product
        
        result = GroundingResult(
            symbol=symbol,
            strategy=GroundingStrategy.PERCEPTUAL,
            grounding_data={
                'similarity': float(similarity),
                'prototype_size': len(self.symbol_perceptions[symbol])
            },
            confidence=float(similarity),
            verified=similarity > 0.7
        )
        
        return result
    
    def recognize_symbol(
        self,
        perception: np.ndarray,
        threshold: float = 0.7
    ) -> List[Tuple[str, float]]:
        """
        Recognize symbols from perception
        
        Returns list of (symbol, confidence)
        """
        recognitions = []
        
        for symbol, prototype in self.prototypes.items():
            dot_product = np.dot(perception, prototype)
            norm_product = np.linalg.norm(perception) * np.linalg.norm(prototype)
            
            if norm_product == 0:
                continue
            
            similarity = dot_product / norm_product
            
            if similarity >= threshold:
                recognitions.append((symbol, float(similarity)))
        
        # Sort by confidence
        recognitions.sort(key=lambda x: x[1], reverse=True)
        
        return recognitions


class ContextualGrounding:
    """Ground symbols in context"""
    
    def __init__(self):
        # Symbol contexts
        self.symbol_contexts: Dict[str, List[Dict[str, Any]]] = {}
    
    def add_context(
        self,
        symbol: str,
        context: Dict[str, Any]
    ):
        """Add contextual occurrence of symbol"""
        if symbol not in self.symbol_contexts:
            self.symbol_contexts[symbol] = []
        
        context_with_time = context.copy()
        context_with_time['timestamp'] = datetime.now()
        
        self.symbol_contexts[symbol].append(context_with_time)
    
    def ground_symbol(
        self,
        symbol: str,
        context: Dict[str, Any]
    ) -> GroundingResult:
        """
        Ground symbol via contextual similarity
        
        Args:
            symbol: Symbol to ground
            context: Current context
        
        Returns:
            GroundingResult
        """
        if symbol not in self.symbol_contexts:
            return GroundingResult(
                symbol=symbol,
                strategy=GroundingStrategy.CONTEXTUAL,
                confidence=0.0
            )
        
        # Find similar contexts
        past_contexts = self.symbol_contexts[symbol]
        
        # Simple similarity: count matching keys
        similarities = []
        
        for past_ctx in past_contexts:
            # Count common keys with same values
            common = sum(
                1 for k, v in context.items()
                if k in past_ctx and past_ctx[k] == v
            )
            
            total_keys = len(set(context.keys()) | set(past_ctx.keys()))
            
            if total_keys > 0:
                similarity = common / total_keys
                similarities.append(similarity)
        
        # Average similarity
        avg_similarity = np.mean(similarities) if similarities else 0.0
        
        result = GroundingResult(
            symbol=symbol,
            strategy=GroundingStrategy.CONTEXTUAL,
            grounding_data={
                'avg_similarity': float(avg_similarity),
                'num_contexts': len(past_contexts),
                'matching_contexts': sum(1 for s in similarities if s > 0.7)
            },
            confidence=float(avg_similarity),
            verified=avg_similarity > 0.6
        )
        
        return result
    
    def get_typical_context(
        self,
        symbol: str
    ) -> Dict[str, Any]:
        """Get typical context for symbol"""
        if symbol not in self.symbol_contexts:
            return {}
        
        contexts = self.symbol_contexts[symbol]
        
        # Find most common key-value pairs
        key_values: Dict[str, Dict[Any, int]] = {}
        
        for ctx in contexts:
            for key, value in ctx.items():
                if key == 'timestamp':
                    continue
                
                if key not in key_values:
                    key_values[key] = {}
                
                key_values[key][value] = key_values[key].get(value, 0) + 1
        
        # Build typical context with most common values
        typical = {}
        
        for key, value_counts in key_values.items():
            # Most common value
            most_common = max(value_counts.items(), key=lambda x: x[1])
            typical[key] = most_common[0]
        
        return typical


class EmbeddingGrounder:
    """Ground symbols via embeddings"""
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        
        # Symbol embeddings
        self.symbol_embeddings: Dict[str, np.ndarray] = {}
        
        # Embedding space structure
        self.neighbors: Dict[str, List[Tuple[str, float]]] = {}
    
    def set_embedding(
        self,
        symbol: str,
        embedding: np.ndarray
    ):
        """Set embedding for symbol"""
        if len(embedding) != self.embedding_dim:
            # Resize
            resized = np.zeros(self.embedding_dim)
            resized[:min(len(embedding), self.embedding_dim)] = \
                embedding[:self.embedding_dim]
            embedding = resized
        
        self.symbol_embeddings[symbol] = embedding
        
        # Update neighbors
        self._update_neighbors(symbol)
    
    def _update_neighbors(self, symbol: str, top_k: int = 5):
        """Update nearest neighbors"""
        if symbol not in self.symbol_embeddings:
            return
        
        embedding = self.symbol_embeddings[symbol]
        
        # Find nearest neighbors
        neighbors = []
        
        for other_symbol, other_embedding in self.symbol_embeddings.items():
            if other_symbol == symbol:
                continue
            
            # Cosine similarity
            dot = np.dot(embedding, other_embedding)
            norm = np.linalg.norm(embedding) * np.linalg.norm(other_embedding)
            
            if norm > 0:
                similarity = dot / norm
                neighbors.append((other_symbol, float(similarity)))
        
        # Sort and keep top k
        neighbors.sort(key=lambda x: x[1], reverse=True)
        self.neighbors[symbol] = neighbors[:top_k]
    
    def ground_symbol(
        self,
        symbol: str,
        reference_symbols: List[str]
    ) -> GroundingResult:
        """
        Ground symbol via embedding space relationships
        
        Args:
            symbol: Symbol to ground
            reference_symbols: Known symbols for grounding
        
        Returns:
            GroundingResult
        """
        if symbol not in self.symbol_embeddings:
            return GroundingResult(
                symbol=symbol,
                strategy=GroundingStrategy.HYBRID,
                confidence=0.0
            )
        
        embedding = self.symbol_embeddings[symbol]
        
        # Compute similarities to reference symbols
        similarities = {}
        
        for ref_symbol in reference_symbols:
            if ref_symbol in self.symbol_embeddings:
                ref_embedding = self.symbol_embeddings[ref_symbol]
                
                dot = np.dot(embedding, ref_embedding)
                norm = np.linalg.norm(embedding) * np.linalg.norm(ref_embedding)
                
                if norm > 0:
                    similarities[ref_symbol] = float(dot / norm)
        
        # Get neighbors
        neighbors = self.neighbors.get(symbol, [])
        
        # Confidence based on number of grounded neighbors
        grounded_neighbors = [
            n for n in neighbors
            if n[0] in reference_symbols
        ]
        
        confidence = len(grounded_neighbors) / max(len(neighbors), 1)
        
        result = GroundingResult(
            symbol=symbol,
            strategy=GroundingStrategy.HYBRID,
            grounding_data={
                'similarities': similarities,
                'neighbors': [n[0] for n in neighbors],
                'grounded_neighbors': [n[0] for n in grounded_neighbors]
            },
            confidence=confidence,
            verified=confidence > 0.5
        )
        
        return result
    
    def get_symbol_vector(self, symbol: str) -> Optional[np.ndarray]:
        """Get embedding vector for symbol"""
        return self.symbol_embeddings.get(symbol)


class SymbolGrounder:
    """
    Symbol Grounding System
    
    Combines multiple grounding strategies:
    - Perceptual (sensory data)
    - Contextual (situational)
    - Embedding-based (semantic space)
    """
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        
        # Grounding modules
        self.perceptual = PerceptualGrounding(embedding_dim)
        self.contextual = ContextualGrounding()
        self.embedding = EmbeddingGrounder(embedding_dim)
        
        # Grounding history
        self.grounding_history: List[GroundingResult] = []
        
        # Statistics
        self.stats = {
            'total_groundings': 0,
            'by_strategy': {},
            'avg_confidence': 0.0,
            'verification_rate': 0.0
        }
    
    def ground_symbol(
        self,
        symbol: str,
        strategy: GroundingStrategy = GroundingStrategy.HYBRID,
        perception: Optional[np.ndarray] = None,
        context: Optional[Dict[str, Any]] = None,
        reference_symbols: Optional[List[str]] = None
    ) -> GroundingResult:
        """
        Ground symbol using specified strategy
        
        Args:
            symbol: Symbol to ground
            strategy: Grounding strategy
            perception: Perceptual data (for perceptual grounding)
            context: Context data (for contextual grounding)
            reference_symbols: Reference symbols (for embedding grounding)
        
        Returns:
            GroundingResult
        """
        results = []
        
        if strategy == GroundingStrategy.PERCEPTUAL and perception is not None:
            result = self.perceptual.ground_symbol(symbol, perception)
            results.append(result)
        
        elif strategy == GroundingStrategy.CONTEXTUAL and context is not None:
            result = self.contextual.ground_symbol(symbol, context)
            results.append(result)
        
        elif strategy == GroundingStrategy.HYBRID:
            # Combine multiple strategies
            if perception is not None:
                results.append(self.perceptual.ground_symbol(symbol, perception))
            
            if context is not None:
                results.append(self.contextual.ground_symbol(symbol, context))
            
            if reference_symbols:
                results.append(self.embedding.ground_symbol(symbol, reference_symbols))
        
        # Combine results
        if not results:
            result = GroundingResult(
                symbol=symbol,
                strategy=strategy,
                confidence=0.0
            )
        elif len(results) == 1:
            result = results[0]
        else:
            # Average confidence
            avg_confidence = np.mean([r.confidence for r in results])
            
            # Combine grounding data
            combined_data = {}
            for r in results:
                combined_data[r.strategy.value] = r.grounding_data
            
            result = GroundingResult(
                symbol=symbol,
                strategy=GroundingStrategy.HYBRID,
                grounding_data=combined_data,
                confidence=float(avg_confidence),
                verified=avg_confidence > 0.6
            )
        
        # Record
        self.grounding_history.append(result)
        self._update_stats()
        
        return result
    
    def associate_perception(
        self,
        symbol: str,
        perception: np.ndarray
    ):
        """Associate symbol with perception"""
        self.perceptual.associate_perception(symbol, perception)
    
    def add_context(
        self,
        symbol: str,
        context: Dict[str, Any]
    ):
        """Add contextual occurrence"""
        self.contextual.add_context(symbol, context)
    
    def set_embedding(
        self,
        symbol: str,
        embedding: np.ndarray
    ):
        """Set symbol embedding"""
        self.embedding.set_embedding(symbol, embedding)
    
    def recognize_from_perception(
        self,
        perception: np.ndarray,
        threshold: float = 0.7
    ) -> List[Tuple[str, float]]:
        """Recognize symbols from perception"""
        return self.perceptual.recognize_symbol(perception, threshold)
    
    def get_typical_context(
        self,
        symbol: str
    ) -> Dict[str, Any]:
        """Get typical context for symbol"""
        return self.contextual.get_typical_context(symbol)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get grounding statistics"""
        return self.stats.copy()
    
    def _update_stats(self):
        """Update internal statistics"""
        self.stats['total_groundings'] = len(self.grounding_history)
        
        # By strategy
        by_strategy = {}
        for result in self.grounding_history:
            strategy = result.strategy.value
            by_strategy[strategy] = by_strategy.get(strategy, 0) + 1
        self.stats['by_strategy'] = by_strategy
        
        # Average confidence
        if self.grounding_history:
            self.stats['avg_confidence'] = sum(
                r.confidence for r in self.grounding_history
            ) / len(self.grounding_history)
        
        # Verification rate
        if self.grounding_history:
            verified = sum(1 for r in self.grounding_history if r.verified)
            self.stats['verification_rate'] = verified / len(self.grounding_history)

"""
Neural Interface
================

Neural learning and pattern recognition for neuro-symbolic integration.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import numpy as np


@dataclass
class NeuralEmbedding:
    """Neural vector embedding"""
    vector: np.ndarray
    dimension: int
    source: str = "neural_encoder"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def similarity(self, other: 'NeuralEmbedding') -> float:
        """Compute cosine similarity"""
        if self.dimension != other.dimension:
            return 0.0
        
        dot_product = np.dot(self.vector, other.vector)
        norm_product = np.linalg.norm(self.vector) * np.linalg.norm(other.vector)
        
        if norm_product == 0:
            return 0.0
        
        return float(dot_product / norm_product)


class FeatureExtractor:
    """Extract neural features from data"""
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        self.feature_cache: Dict[str, NeuralEmbedding] = {}
    
    def extract_text_features(self, text: str) -> NeuralEmbedding:
        """
        Extract features from text
        
        Simplified: In production, use actual neural encoder
        """
        # Simple hash-based embedding (placeholder)
        vector = np.zeros(self.embedding_dim)
        
        # Character-based features
        for i, char in enumerate(text[:self.embedding_dim]):
            vector[i] = ord(char) / 255.0
        
        # Word count feature
        word_count = len(text.split())
        vector[0] = min(word_count / 100.0, 1.0)
        
        # Normalize
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        
        embedding = NeuralEmbedding(
            vector=vector,
            dimension=self.embedding_dim,
            source="text_extractor",
            metadata={'text_length': len(text), 'word_count': word_count}
        )
        
        # Cache
        self.feature_cache[text[:50]] = embedding
        
        return embedding
    
    def extract_numeric_features(self, data: List[float]) -> NeuralEmbedding:
        """Extract features from numeric data"""
        # Pad or truncate to embedding dimension
        vector = np.zeros(self.embedding_dim)
        vector[:min(len(data), self.embedding_dim)] = data[:self.embedding_dim]
        
        # Normalize
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        
        return NeuralEmbedding(
            vector=vector,
            dimension=self.embedding_dim,
            source="numeric_extractor",
            metadata={'original_dimension': len(data)}
        )
    
    def combine_embeddings(
        self,
        embeddings: List[NeuralEmbedding],
        weights: Optional[List[float]] = None
    ) -> NeuralEmbedding:
        """Combine multiple embeddings"""
        if not embeddings:
            return NeuralEmbedding(
                vector=np.zeros(self.embedding_dim),
                dimension=self.embedding_dim
            )
        
        if weights is None:
            weights = [1.0] * len(embeddings)
        
        # Weighted average
        combined = np.zeros(self.embedding_dim)
        total_weight = 0.0
        
        for emb, weight in zip(embeddings, weights):
            if emb.dimension == self.embedding_dim:
                combined += emb.vector * weight
                total_weight += weight
        
        if total_weight > 0:
            combined /= total_weight
        
        return NeuralEmbedding(
            vector=combined,
            dimension=self.embedding_dim,
            source="combined",
            metadata={'num_embeddings': len(embeddings)}
        )


class PatternLearner:
    """Learn patterns from examples"""
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        self.patterns: List[Dict[str, Any]] = []
        self.extractor = FeatureExtractor(embedding_dim)
    
    def learn_pattern(
        self,
        examples: List[str],
        pattern_name: str,
        min_similarity: float = 0.7
    ) -> Dict[str, Any]:
        """
        Learn pattern from positive examples
        
        Args:
            examples: List of example strings
            pattern_name: Name for the pattern
            min_similarity: Minimum similarity threshold
        
        Returns:
            Pattern dictionary
        """
        # Extract features from examples
        embeddings = [
            self.extractor.extract_text_features(ex)
            for ex in examples
        ]
        
        # Compute centroid (average embedding)
        centroid = self.extractor.combine_embeddings(embeddings)
        
        # Compute variance
        variances = []
        for emb in embeddings:
            diff = emb.vector - centroid.vector
            variance = np.mean(diff ** 2)
            variances.append(variance)
        
        avg_variance = np.mean(variances)
        
        pattern = {
            'name': pattern_name,
            'centroid': centroid,
            'num_examples': len(examples),
            'avg_variance': avg_variance,
            'min_similarity': min_similarity,
            'learned_at': datetime.now()
        }
        
        self.patterns.append(pattern)
        
        return pattern
    
    def match_pattern(
        self,
        text: str,
        pattern_name: Optional[str] = None
    ) -> List[Tuple[str, float]]:
        """
        Match text against learned patterns
        
        Returns list of (pattern_name, similarity_score)
        """
        text_embedding = self.extractor.extract_text_features(text)
        
        matches = []
        
        for pattern in self.patterns:
            if pattern_name and pattern['name'] != pattern_name:
                continue
            
            similarity = text_embedding.similarity(pattern['centroid'])
            
            if similarity >= pattern['min_similarity']:
                matches.append((pattern['name'], similarity))
        
        # Sort by similarity descending
        matches.sort(key=lambda x: x[1], reverse=True)
        
        return matches


class SimilarityMatcher:
    """Find similar items using embeddings"""
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        self.extractor = FeatureExtractor(embedding_dim)
        self.index: List[Tuple[str, NeuralEmbedding]] = []
    
    def add_item(self, item_id: str, text: str):
        """Add item to similarity index"""
        embedding = self.extractor.extract_text_features(text)
        self.index.append((item_id, embedding))
    
    def find_similar(
        self,
        query: str,
        top_k: int = 5,
        min_similarity: float = 0.5
    ) -> List[Tuple[str, float]]:
        """
        Find similar items
        
        Returns list of (item_id, similarity_score)
        """
        query_embedding = self.extractor.extract_text_features(query)
        
        similarities = []
        
        for item_id, embedding in self.index:
            similarity = query_embedding.similarity(embedding)
            
            if similarity >= min_similarity:
                similarities.append((item_id, similarity))
        
        # Sort and return top k
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def cluster_items(
        self,
        num_clusters: int = 5
    ) -> Dict[int, List[str]]:
        """
        Simple clustering of items
        
        Uses k-means-like approach
        """
        if len(self.index) < num_clusters:
            # Not enough items
            return {0: [item_id for item_id, _ in self.index]}
        
        # Initialize centroids randomly
        import random
        indices = random.sample(range(len(self.index)), num_clusters)
        centroids = [self.index[i][1].vector for i in indices]
        
        # Assign items to clusters
        clusters: Dict[int, List[str]] = {i: [] for i in range(num_clusters)}
        
        for item_id, embedding in self.index:
            # Find nearest centroid
            min_dist = float('inf')
            best_cluster = 0
            
            for i, centroid in enumerate(centroids):
                dist = np.linalg.norm(embedding.vector - centroid)
                if dist < min_dist:
                    min_dist = dist
                    best_cluster = i
            
            clusters[best_cluster].append(item_id)
        
        return clusters


class NeuralPredictor:
    """Neural pattern-based prediction"""
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        self.extractor = FeatureExtractor(embedding_dim)
        self.training_data: List[Tuple[NeuralEmbedding, Any]] = []
    
    def train(self, examples: List[Tuple[str, Any]]):
        """
        Train on examples
        
        Args:
            examples: List of (input_text, output_value) pairs
        """
        self.training_data = []
        
        for text, output in examples:
            embedding = self.extractor.extract_text_features(text)
            self.training_data.append((embedding, output))
    
    def predict(
        self,
        input_text: str,
        k_nearest: int = 5
    ) -> Tuple[Any, float]:
        """
        Predict output for input
        
        Uses k-nearest neighbors
        
        Returns (prediction, confidence)
        """
        if not self.training_data:
            return None, 0.0
        
        input_embedding = self.extractor.extract_text_features(input_text)
        
        # Find k nearest neighbors
        neighbors = []
        
        for embedding, output in self.training_data:
            similarity = input_embedding.similarity(embedding)
            neighbors.append((similarity, output))
        
        # Sort by similarity
        neighbors.sort(key=lambda x: x[0], reverse=True)
        neighbors = neighbors[:k_nearest]
        
        # Majority vote (for classification) or average (for regression)
        if neighbors:
            # Check if outputs are numeric
            if isinstance(neighbors[0][1], (int, float)):
                # Regression: weighted average
                total_weight = sum(sim for sim, _ in neighbors)
                if total_weight > 0:
                    prediction = sum(sim * val for sim, val in neighbors) / total_weight
                else:
                    prediction = neighbors[0][1]
                confidence = total_weight / len(neighbors)
            else:
                # Classification: majority vote
                votes: Dict[Any, float] = {}
                for sim, val in neighbors:
                    votes[val] = votes.get(val, 0.0) + sim
                
                prediction = max(votes.items(), key=lambda x: x[1])[0]
                confidence = votes[prediction] / sum(votes.values())
            
            return prediction, confidence
        
        return None, 0.0


class NeuralInterface:
    """
    Neural Interface for Neuro-Symbolic Reasoning
    
    Provides:
    - Feature extraction
    - Pattern learning
    - Similarity matching
    - Neural prediction
    """
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        
        self.extractor = FeatureExtractor(embedding_dim)
        self.pattern_learner = PatternLearner(embedding_dim)
        self.similarity_matcher = SimilarityMatcher(embedding_dim)
        self.predictor = NeuralPredictor(embedding_dim)
        
        # Statistics
        self.stats = {
            'patterns_learned': 0,
            'items_indexed': 0,
            'predictions_made': 0,
            'avg_confidence': 0.0
        }
    
    def extract_features(self, text: str) -> NeuralEmbedding:
        """Extract neural features from text"""
        return self.extractor.extract_text_features(text)
    
    def learn_pattern(
        self,
        examples: List[str],
        pattern_name: str
    ) -> Dict[str, Any]:
        """Learn pattern from examples"""
        pattern = self.pattern_learner.learn_pattern(examples, pattern_name)
        self.stats['patterns_learned'] += 1
        return pattern
    
    def match_patterns(self, text: str) -> List[Tuple[str, float]]:
        """Match text against learned patterns"""
        return self.pattern_learner.match_pattern(text)
    
    def index_item(self, item_id: str, text: str):
        """Add item to similarity index"""
        self.similarity_matcher.add_item(item_id, text)
        self.stats['items_indexed'] += 1
    
    def find_similar(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """Find similar indexed items"""
        return self.similarity_matcher.find_similar(query, top_k)
    
    def train_predictor(self, examples: List[Tuple[str, Any]]):
        """Train neural predictor"""
        self.predictor.train(examples)
    
    def predict(self, input_text: str) -> Tuple[Any, float]:
        """Make neural prediction"""
        prediction, confidence = self.predictor.predict(input_text)
        self.stats['predictions_made'] += 1
        
        # Update average confidence
        total = self.stats['predictions_made']
        old_avg = self.stats['avg_confidence']
        self.stats['avg_confidence'] = (old_avg * (total - 1) + confidence) / total
        
        return prediction, confidence
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get neural interface statistics"""
        return self.stats.copy()

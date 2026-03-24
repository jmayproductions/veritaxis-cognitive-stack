"""
Few-Shot Learning
=================

Learn from few examples.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid


@dataclass
class SupportSet:
    """Support set for few-shot learning"""
    set_id: str
    
    # Examples (labeled)
    examples: List[Tuple[Any, Any]] = field(default_factory=list)  # (input, label)
    
    # Classes
    classes: List[Any] = field(default_factory=list)
    n_classes: int = 0
    n_examples_per_class: int = 0  # K in K-shot
    
    def add_example(self, input_data: Any, label: Any):
        """Add example to support set"""
        self.examples.append((input_data, label))
        
        if label not in self.classes:
            self.classes.append(label)
            self.n_classes = len(self.classes)
    
    def get_examples_for_class(self, label: Any) -> List[Any]:
        """Get all examples for class"""
        return [inp for inp, lbl in self.examples if lbl == label]


@dataclass
class QuerySet:
    """Query set for evaluation"""
    set_id: str
    
    # Queries (may or may not be labeled)
    queries: List[Tuple[Any, Optional[Any]]] = field(default_factory=list)
    
    def add_query(self, input_data: Any, label: Optional[Any] = None):
        """Add query"""
        self.queries.append((input_data, label))


@dataclass
class Episode:
    """
    Training episode for few-shot learning
    
    N-way K-shot episode
    """
    episode_id: str
    
    # Support and query sets
    support_set: SupportSet
    query_set: QuerySet
    
    # Episode configuration
    n_way: int = 5  # Number of classes
    k_shot: int = 1  # Examples per class
    
    # Performance
    accuracy: float = 0.0


class PrototypicalNetwork:
    """
    Prototypical networks for few-shot learning
    
    Learns embedding space where examples cluster around prototypes
    """
    
    def __init__(self, embedding_dim: int = 64):
        self.embedding_dim = embedding_dim
        
        # Learned embeddings
        self.embeddings: Dict[str, Any] = {}
        
        # Prototypes (class centers)
        self.prototypes: Dict[Any, List[float]] = {}
        
        # Statistics
        self.stats = {
            'total_episodes': 0,
            'avg_accuracy': 0.0
        }
    
    def embed(self, input_data: Any) -> List[float]:
        """
        Embed input into learned space
        
        Placeholder - would use neural network
        """
        # Simple placeholder embedding
        embedding = [hash(str(input_data) + str(i)) % 100 / 100.0 
                     for i in range(self.embedding_dim)]
        
        return embedding
    
    def compute_prototype(self, examples: List[Any]) -> List[float]:
        """Compute prototype for class examples"""
        if not examples:
            return [0.0] * self.embedding_dim
        
        # Embed all examples
        embeddings = [self.embed(ex) for ex in examples]
        
        # Average embeddings
        prototype = [
            sum(emb[i] for emb in embeddings) / len(embeddings)
            for i in range(self.embedding_dim)
        ]
        
        return prototype
    
    def learn_from_episode(self, episode: Episode) -> float:
        """Learn from episode and return accuracy"""
        # Compute prototypes from support set
        self.prototypes = {}
        
        for label in episode.support_set.classes:
            examples = episode.support_set.get_examples_for_class(label)
            self.prototypes[label] = self.compute_prototype(examples)
        
        # Classify queries
        correct = 0
        total = 0
        
        for query, true_label in episode.query_set.queries:
            predicted_label = self.predict(query)
            
            if true_label is not None:
                if predicted_label == true_label:
                    correct += 1
                total += 1
        
        accuracy = correct / total if total > 0 else 0.0
        episode.accuracy = accuracy
        
        # Update statistics
        self.stats['total_episodes'] += 1
        n = self.stats['total_episodes']
        prev_avg = self.stats['avg_accuracy']
        self.stats['avg_accuracy'] = (prev_avg * (n - 1) + accuracy) / n
        
        return accuracy
    
    def predict(self, query: Any) -> Any:
        """Predict class for query"""
        if not self.prototypes:
            return None
        
        # Embed query
        query_embedding = self.embed(query)
        
        # Find nearest prototype
        min_distance = float('inf')
        predicted_label = None
        
        for label, prototype in self.prototypes.items():
            distance = self._euclidean_distance(query_embedding, prototype)
            
            if distance < min_distance:
                min_distance = distance
                predicted_label = label
        
        return predicted_label
    
    def _euclidean_distance(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate Euclidean distance"""
        return sum((a - b) ** 2 for a, b in zip(vec1, vec2)) ** 0.5
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class MatchingNetwork:
    """
    Matching networks for few-shot learning
    
    Learns attention-based matching
    """
    
    def __init__(self):
        # Attention weights
        self.attention_weights: Dict[str, float] = {}
        
        # Statistics
        self.stats = {
            'total_episodes': 0,
            'avg_accuracy': 0.0
        }
    
    def compute_attention(
        self,
        query: Any,
        support_examples: List[Tuple[Any, Any]]
    ) -> Dict[int, float]:
        """Compute attention weights for query over support examples"""
        attention = {}
        
        # Simple similarity-based attention
        for i, (example, label) in enumerate(support_examples):
            # Placeholder similarity
            similarity = self._compute_similarity(query, example)
            attention[i] = similarity
        
        # Normalize
        total = sum(attention.values())
        if total > 0:
            attention = {k: v / total for k, v in attention.items()}
        
        return attention
    
    def _compute_similarity(self, query: Any, example: Any) -> float:
        """Compute similarity between query and example"""
        # Placeholder - would use learned similarity
        return 1.0 / (1.0 + abs(hash(str(query)) - hash(str(example))) / 1000000.0)
    
    def predict(
        self,
        query: Any,
        support_set: SupportSet
    ) -> Any:
        """Predict using attention over support set"""
        # Compute attention
        attention = self.compute_attention(query, support_set.examples)
        
        # Weighted vote
        class_scores: Dict[Any, float] = {}
        
        for i, (example, label) in enumerate(support_set.examples):
            weight = attention.get(i, 0.0)
            class_scores[label] = class_scores.get(label, 0.0) + weight
        
        # Return class with highest score
        if class_scores:
            return max(class_scores.items(), key=lambda x: x[1])[0]
        
        return None
    
    def learn_from_episode(self, episode: Episode) -> float:
        """Learn from episode"""
        # Evaluate on queries
        correct = 0
        total = 0
        
        for query, true_label in episode.query_set.queries:
            predicted_label = self.predict(query, episode.support_set)
            
            if true_label is not None:
                if predicted_label == true_label:
                    correct += 1
                total += 1
        
        accuracy = correct / total if total > 0 else 0.0
        
        # Update statistics
        self.stats['total_episodes'] += 1
        n = self.stats['total_episodes']
        prev_avg = self.stats['avg_accuracy']
        self.stats['avg_accuracy'] = (prev_avg * (n - 1) + accuracy) / n
        
        return accuracy
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class MAML:
    """
    Model-Agnostic Meta-Learning
    
    Learns initialization that can quickly adapt to new tasks
    """
    
    def __init__(self, n_inner_steps: int = 5, inner_lr: float = 0.01):
        self.n_inner_steps = n_inner_steps
        self.inner_lr = inner_lr
        
        # Meta-parameters (initialization)
        self.meta_params: Dict[str, Any] = {}
        
        # Statistics
        self.stats = {
            'total_meta_updates': 0,
            'avg_adaptation_loss': 0.0
        }
    
    def inner_loop(
        self,
        task_data: List[Tuple[Any, Any]],
        initial_params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Inner loop: adapt to specific task
        
        Returns adapted parameters
        """
        params = initial_params.copy()
        
        # Gradient descent steps (simplified)
        for step in range(self.n_inner_steps):
            # Compute loss and update (placeholder)
            # In real implementation, would compute gradients
            pass
        
        return params
    
    def meta_update(
        self,
        task_batch: List[List[Tuple[Any, Any]]]
    ):
        """
        Meta-update: update initialization based on task batch
        
        Args:
            task_batch: Batch of tasks (each task is list of examples)
        """
        # For each task, do inner loop adaptation
        adapted_params_list = []
        
        for task_data in task_batch:
            adapted_params = self.inner_loop(task_data, self.meta_params)
            adapted_params_list.append(adapted_params)
        
        # Meta-update based on adapted parameters (placeholder)
        # In real implementation, would compute meta-gradients
        
        self.stats['total_meta_updates'] += 1
    
    def adapt(
        self,
        task_data: List[Tuple[Any, Any]]
    ) -> Dict[str, Any]:
        """
        Quickly adapt to new task using learned initialization
        
        Returns adapted model parameters
        """
        adapted_params = self.inner_loop(task_data, self.meta_params)
        
        return adapted_params
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class FewShotLearner:
    """
    Few-shot learning system
    
    Learns from few examples
    """
    
    def __init__(self, method: str = "prototypical"):
        self.method = method
        
        # Methods
        if method == "prototypical":
            self.learner = PrototypicalNetwork()
        elif method == "matching":
            self.learner = MatchingNetwork()
        elif method == "maml":
            self.learner = MAML()
        else:
            self.learner = PrototypicalNetwork()
        
        # Episodes
        self.episodes: Dict[str, Episode] = {}
        
        # Statistics
        self.stats = {
            'total_episodes': 0,
            'avg_accuracy': 0.0,
            'by_n_way': {},
            'by_k_shot': {}
        }
    
    def create_episode(
        self,
        n_way: int = 5,
        k_shot: int = 1,
        n_query: int = 15
    ) -> Episode:
        """Create new episode"""
        support_set = SupportSet(
            set_id=f"support_{uuid.uuid4().hex[:8]}"
        )
        
        query_set = QuerySet(
            set_id=f"query_{uuid.uuid4().hex[:8]}"
        )
        
        episode = Episode(
            episode_id=f"episode_{uuid.uuid4().hex[:8]}",
            support_set=support_set,
            query_set=query_set,
            n_way=n_way,
            k_shot=k_shot
        )
        
        self.episodes[episode.episode_id] = episode
        
        return episode
    
    def train_episode(self, episode: Episode) -> float:
        """Train on episode"""
        if self.method in ["prototypical", "matching"]:
            accuracy = self.learner.learn_from_episode(episode)
        else:
            # MAML uses different interface
            accuracy = 0.0
        
        # Update statistics
        self.stats['total_episodes'] += 1
        n = self.stats['total_episodes']
        prev_avg = self.stats['avg_accuracy']
        self.stats['avg_accuracy'] = (prev_avg * (n - 1) + accuracy) / n
        
        # Track by configuration
        n_way_key = f"{episode.n_way}-way"
        self.stats['by_n_way'][n_way_key] = (
            self.stats['by_n_way'].get(n_way_key, 0) + 1
        )
        
        k_shot_key = f"{episode.k_shot}-shot"
        self.stats['by_k_shot'][k_shot_key] = (
            self.stats['by_k_shot'].get(k_shot_key, 0) + 1
        )
        
        return accuracy
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            **self.stats,
            'learner': self.learner.get_statistics()
        }

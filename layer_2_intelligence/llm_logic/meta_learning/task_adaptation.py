"""
Task Adaptation
===============

Adapt models to new tasks efficiently.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class AdaptationMethod(Enum):
    """Methods for task adaptation"""
    PARAMETER_TUNING = "parameter_tuning"  # Tune subset of parameters
    ADAPTER_MODULES = "adapter_modules"  # Insert adapter modules
    PROMPT_TUNING = "prompt_tuning"  # Tune soft prompts
    PREFIX_TUNING = "prefix_tuning"  # Tune prefix vectors
    LORA = "lora"  # Low-Rank Adaptation


@dataclass
class TaskEmbedding:
    """Embedding representation of task"""
    embedding_id: str
    task_id: str
    
    # Embedding vector
    embedding: List[float] = field(default_factory=list)
    
    # Task metadata encoded
    task_characteristics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskSimilarity:
    """Similarity between tasks"""
    similarity_id: str
    
    task1_id: str
    task2_id: str
    
    # Similarity metrics
    embedding_similarity: float = 0.0  # Cosine similarity
    data_similarity: float = 0.0  # Data distribution similarity
    performance_correlation: float = 0.0  # Performance correlation
    
    # Overall similarity
    total_similarity: float = 0.0
    
    def compute_similarity(self):
        """Compute overall similarity"""
        self.total_similarity = (
            0.4 * self.embedding_similarity +
            0.3 * self.data_similarity +
            0.3 * self.performance_correlation
        )


@dataclass
class AdaptationStrategy:
    """Strategy for adapting to task"""
    strategy_id: str
    
    # Method
    method: AdaptationMethod
    
    # Configuration
    n_steps: int = 10
    learning_rate: float = 0.001
    parameters_to_tune: List[str] = field(default_factory=list)
    
    # Expected performance
    expected_performance: float = 0.0


class QuickAdaptation:
    """
    Quick adaptation to new tasks
    
    Minimal updates for task-specific performance
    """
    
    def __init__(self, method: AdaptationMethod = AdaptationMethod.ADAPTER_MODULES):
        self.method = method
        
        # Adapter parameters
        self.adapters: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self.stats = {
            'total_adaptations': 0,
            'avg_adaptation_steps': 0.0,
            'avg_performance': 0.0
        }
    
    def create_adapter(
        self,
        task_id: str,
        adapter_config: Optional[Dict[str, Any]] = None
    ) -> str:
        """Create adapter for task"""
        if adapter_config is None:
            adapter_config = {}
        
        adapter = {
            'task_id': task_id,
            'method': self.method.value,
            'parameters': {},
            **adapter_config
        }
        
        adapter_id = f"adapter_{uuid.uuid4().hex[:8]}"
        self.adapters[adapter_id] = adapter
        
        return adapter_id
    
    def adapt(
        self,
        task_id: str,
        base_model_params: Dict[str, Any],
        n_steps: int = 10
    ) -> Dict[str, Any]:
        """
        Adapt model to task
        
        Returns adapted parameters
        """
        # Create adapter if needed
        adapter_id = self.create_adapter(task_id)
        
        adapted_params = base_model_params.copy()
        
        # Apply adaptation method
        if self.method == AdaptationMethod.ADAPTER_MODULES:
            # Insert adapter modules
            adapted_params['adapters'] = {adapter_id: self.adapters[adapter_id]}
        
        elif self.method == AdaptationMethod.PARAMETER_TUNING:
            # Tune subset of parameters
            adapted_params['tuned_parameters'] = ['task_specific_layer']
        
        elif self.method == AdaptationMethod.PROMPT_TUNING:
            # Add soft prompts
            adapted_params['soft_prompts'] = {task_id: [0.1] * 10}  # Placeholder
        
        elif self.method == AdaptationMethod.LORA:
            # Low-rank adaptation
            adapted_params['lora_matrices'] = {task_id: {}}
        
        # Update statistics
        self.stats['total_adaptations'] += 1
        n_adapt = self.stats['total_adaptations']
        prev_avg_steps = self.stats['avg_adaptation_steps']
        self.stats['avg_adaptation_steps'] = (
            (prev_avg_steps * (n_adapt - 1) + n_steps) / n_adapt
        )
        
        return adapted_params
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class TaskAdapter:
    """
    Task adaptation system
    
    Efficiently adapts to new tasks
    """
    
    def __init__(self):
        # Task embeddings
        self.task_embeddings: Dict[str, TaskEmbedding] = {}
        
        # Adaptation components
        self.quick_adapter = QuickAdaptation()
        
        # Similarities
        self.task_similarities: Dict[str, TaskSimilarity] = {}
        
        # Strategies
        self.adaptation_strategies: Dict[str, AdaptationStrategy] = {}
        
        # Statistics
        self.stats = {
            'total_tasks': 0,
            'total_adaptations': 0,
            'avg_adaptation_performance': 0.0
        }
    
    def create_task_embedding(
        self,
        task_id: str,
        task_characteristics: Dict[str, Any]
    ) -> TaskEmbedding:
        """Create embedding for task"""
        # Generate embedding from characteristics
        embedding = [
            hash(str(task_id) + str(key) + str(value)) % 100 / 100.0
            for key, value in task_characteristics.items()
        ]
        
        # Pad to fixed size
        while len(embedding) < 64:
            embedding.append(0.0)
        
        task_embedding = TaskEmbedding(
            embedding_id=f"emb_{uuid.uuid4().hex[:8]}",
            task_id=task_id,
            embedding=embedding[:64],
            task_characteristics=task_characteristics
        )
        
        self.task_embeddings[task_id] = task_embedding
        self.stats['total_tasks'] = len(self.task_embeddings)
        
        return task_embedding
    
    def compute_task_similarity(
        self,
        task1_id: str,
        task2_id: str
    ) -> TaskSimilarity:
        """Compute similarity between tasks"""
        emb1 = self.task_embeddings.get(task1_id)
        emb2 = self.task_embeddings.get(task2_id)
        
        similarity = TaskSimilarity(
            similarity_id=f"sim_{uuid.uuid4().hex[:8]}",
            task1_id=task1_id,
            task2_id=task2_id
        )
        
        if emb1 and emb2:
            # Compute cosine similarity
            dot_product = sum(a * b for a, b in zip(emb1.embedding, emb2.embedding))
            mag1 = sum(a * a for a in emb1.embedding) ** 0.5
            mag2 = sum(b * b for b in emb2.embedding) ** 0.5
            
            if mag1 > 0 and mag2 > 0:
                similarity.embedding_similarity = dot_product / (mag1 * mag2)
        
        similarity.compute_similarity()
        
        key = f"{task1_id}_{task2_id}"
        self.task_similarities[key] = similarity
        
        return similarity
    
    def find_similar_tasks(
        self,
        task_id: str,
        n: int = 5
    ) -> List[str]:
        """Find N most similar tasks"""
        if task_id not in self.task_embeddings:
            return []
        
        similarities = []
        
        for other_id in self.task_embeddings.keys():
            if other_id != task_id:
                sim = self.compute_task_similarity(task_id, other_id)
                similarities.append((other_id, sim.total_similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        return [task_id for task_id, _ in similarities[:n]]
    
    def select_adaptation_strategy(
        self,
        task_id: str,
        available_data: int,
        time_budget: int
    ) -> AdaptationStrategy:
        """Select best adaptation strategy for task"""
        # Choose based on constraints
        if available_data < 100:
            # Few-shot scenario
            method = AdaptationMethod.PROMPT_TUNING
            n_steps = 5
        elif time_budget < 60:
            # Quick adaptation
            method = AdaptationMethod.ADAPTER_MODULES
            n_steps = 10
        else:
            # Full fine-tuning
            method = AdaptationMethod.PARAMETER_TUNING
            n_steps = 50
        
        strategy = AdaptationStrategy(
            strategy_id=f"strat_{uuid.uuid4().hex[:8]}",
            method=method,
            n_steps=n_steps
        )
        
        self.adaptation_strategies[strategy.strategy_id] = strategy
        
        return strategy
    
    def adapt(
        self,
        task_id: str,
        base_model_params: Dict[str, Any],
        strategy: Optional[AdaptationStrategy] = None
    ) -> Dict[str, Any]:
        """Adapt model to task"""
        if strategy is None:
            strategy = self.select_adaptation_strategy(task_id, 1000, 100)
        
        # Use quick adapter
        adapted_params = self.quick_adapter.adapt(
            task_id,
            base_model_params,
            strategy.n_steps
        )
        
        # Update statistics
        self.stats['total_adaptations'] += 1
        
        return adapted_params
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return {
            **self.stats,
            'quick_adapter': self.quick_adapter.get_statistics()
        }

"""
Core Meta-Learning
==================

Base structures for meta-learning and learning to learn.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class TaskType(Enum):
    """Types of learning tasks"""
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    GENERATION = "generation"
    REASONING = "reasoning"
    PLANNING = "planning"
    PREDICTION = "prediction"
    OPTIMIZATION = "optimization"


class LearningStrategy(Enum):
    """Meta-learning strategies"""
    METRIC_BASED = "metric_based"  # Learn similarity metrics
    MODEL_BASED = "model_based"  # Learn model initialization
    OPTIMIZATION_BASED = "optimization_based"  # Learn optimization
    MEMORY_BASED = "memory_based"  # Learn from memory
    GRADIENT_BASED = "gradient_based"  # Gradient-based meta-learning


@dataclass
class LearningTask:
    """Learning task definition"""
    task_id: str
    name: str
    task_type: TaskType
    
    # Task specification
    input_spec: Dict[str, Any] = field(default_factory=dict)
    output_spec: Dict[str, Any] = field(default_factory=dict)
    
    # Data
    training_data: List[Any] = field(default_factory=list)
    validation_data: List[Any] = field(default_factory=list)
    
    # Task characteristics
    n_classes: int = 0  # For classification
    n_samples: int = 0  # Total samples
    
    # Difficulty
    difficulty: float = 0.5  # 0-1
    
    # Metadata
    domain: str = "general"
    tags: Set[str] = field(default_factory=set)
    
    def add_training_sample(self, sample: Any):
        """Add training sample"""
        self.training_data.append(sample)
        self.n_samples = len(self.training_data)
    
    def add_validation_sample(self, sample: Any):
        """Add validation sample"""
        self.validation_data.append(sample)


@dataclass
class MetaKnowledge:
    """Meta-knowledge learned across tasks"""
    knowledge_id: str
    
    # Knowledge content
    knowledge_type: str  # initialization, hyperparameters, features, etc.
    content: Dict[str, Any] = field(default_factory=dict)
    
    # Applicability
    applicable_tasks: Set[str] = field(default_factory=set)  # Task types
    applicable_domains: Set[str] = field(default_factory=set)
    
    # Performance
    average_performance: float = 0.0
    n_applications: int = 0
    
    # Source
    source_tasks: List[str] = field(default_factory=list)
    learned_at: datetime = field(default_factory=datetime.now)
    
    def record_application(self, performance: float):
        """Record application of meta-knowledge"""
        n = self.n_applications
        prev_avg = self.average_performance
        
        self.average_performance = (prev_avg * n + performance) / (n + 1)
        self.n_applications += 1


@dataclass
class TaskDistribution:
    """Distribution of tasks for meta-learning"""
    distribution_id: str
    name: str
    
    # Tasks
    tasks: List[LearningTask] = field(default_factory=list)
    
    # Distribution properties
    task_types: Set[TaskType] = field(default_factory=set)
    domains: Set[str] = field(default_factory=set)
    
    # Statistics
    avg_difficulty: float = 0.5
    n_tasks: int = 0
    
    def add_task(self, task: LearningTask):
        """Add task to distribution"""
        self.tasks.append(task)
        self.task_types.add(task.task_type)
        self.domains.add(task.domain)
        
        # Update statistics
        n = len(self.tasks)
        prev_avg = self.avg_difficulty
        self.avg_difficulty = (prev_avg * (n - 1) + task.difficulty) / n
        self.n_tasks = n
    
    def sample_task(self) -> Optional[LearningTask]:
        """Sample random task from distribution"""
        if not self.tasks:
            return None
        
        import random
        return random.choice(self.tasks)


class MetaLearningModule:
    """
    Main meta-learning module
    
    Learns to learn across tasks
    """
    
    def __init__(self, strategy: LearningStrategy = LearningStrategy.MODEL_BASED):
        self.strategy = strategy
        
        # Task distributions
        self.task_distributions: Dict[str, TaskDistribution] = {}
        
        # Meta-knowledge
        self.meta_knowledge: Dict[str, MetaKnowledge] = {}
        
        # Task history
        self.task_history: List[str] = []
        
        # Statistics
        self.stats = {
            'total_tasks_learned': 0,
            'total_meta_knowledge': 0,
            'avg_adaptation_steps': 0.0,
            'by_task_type': {}
        }
    
    def add_task_distribution(
        self,
        distribution: TaskDistribution
    ) -> str:
        """Add task distribution for meta-learning"""
        self.task_distributions[distribution.distribution_id] = distribution
        
        return distribution.distribution_id
    
    def learn_from_task(
        self,
        task: LearningTask,
        n_steps: int = 10
    ) -> Dict[str, Any]:
        """
        Learn from single task
        
        Returns learned parameters/knowledge
        """
        # Simulate learning
        learned = {
            'task_id': task.task_id,
            'n_steps': n_steps,
            'performance': 0.8  # Placeholder
        }
        
        # Record task
        self.task_history.append(task.task_id)
        
        # Update statistics
        self.stats['total_tasks_learned'] += 1
        
        task_type_key = task.task_type.value
        self.stats['by_task_type'][task_type_key] = (
            self.stats['by_task_type'].get(task_type_key, 0) + 1
        )
        
        return learned
    
    def meta_learn(
        self,
        distribution: TaskDistribution,
        n_tasks: int = 10,
        n_epochs: int = 5
    ) -> MetaKnowledge:
        """
        Meta-learn across task distribution
        
        Learns knowledge applicable to all tasks
        """
        meta_knowledge = MetaKnowledge(
            knowledge_id=f"meta_{uuid.uuid4().hex[:8]}",
            knowledge_type="initialization"
        )
        
        # Sample and learn from tasks
        source_tasks = []
        total_performance = 0.0
        
        for epoch in range(n_epochs):
            for _ in range(n_tasks):
                task = distribution.sample_task()
                
                if task:
                    # Learn from task
                    result = self.learn_from_task(task)
                    
                    source_tasks.append(task.task_id)
                    total_performance += result.get('performance', 0.0)
        
        # Store meta-knowledge
        meta_knowledge.source_tasks = source_tasks
        meta_knowledge.applicable_tasks = distribution.task_types
        meta_knowledge.applicable_domains = distribution.domains
        meta_knowledge.average_performance = (
            total_performance / (n_tasks * n_epochs) if n_tasks * n_epochs > 0 else 0.0
        )
        
        self.meta_knowledge[meta_knowledge.knowledge_id] = meta_knowledge
        
        self.stats['total_meta_knowledge'] = len(self.meta_knowledge)
        
        return meta_knowledge
    
    def adapt_to_task(
        self,
        task: LearningTask,
        meta_knowledge_id: Optional[str] = None,
        n_steps: int = 5
    ) -> Dict[str, Any]:
        """
        Quickly adapt to new task using meta-knowledge
        
        Args:
            task: New task to adapt to
            meta_knowledge_id: Meta-knowledge to use (or auto-select)
            n_steps: Number of adaptation steps
        """
        # Select meta-knowledge
        if meta_knowledge_id is None:
            meta_knowledge = self._select_meta_knowledge(task)
        else:
            meta_knowledge = self.meta_knowledge.get(meta_knowledge_id)
        
        # Adapt using meta-knowledge
        result = {
            'task_id': task.task_id,
            'meta_knowledge_id': meta_knowledge.knowledge_id if meta_knowledge else None,
            'n_adaptation_steps': n_steps,
            'performance': 0.85  # Placeholder (higher than from scratch)
        }
        
        # Update statistics
        n = self.stats['total_tasks_learned']
        prev_avg = self.stats['avg_adaptation_steps']
        self.stats['avg_adaptation_steps'] = (
            (prev_avg * n + n_steps) / (n + 1)
        )
        
        # Record meta-knowledge application
        if meta_knowledge:
            meta_knowledge.record_application(result['performance'])
        
        return result
    
    def _select_meta_knowledge(
        self,
        task: LearningTask
    ) -> Optional[MetaKnowledge]:
        """Select best meta-knowledge for task"""
        best_knowledge = None
        best_score = 0.0
        
        for knowledge in self.meta_knowledge.values():
            # Calculate applicability score
            score = 0.0
            
            # Task type match
            if task.task_type in knowledge.applicable_tasks:
                score += 0.5
            
            # Domain match
            if task.domain in knowledge.applicable_domains:
                score += 0.3
            
            # Performance
            score += knowledge.average_performance * 0.2
            
            if score > best_score:
                best_score = score
                best_knowledge = knowledge
        
        return best_knowledge
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get meta-learning statistics"""
        return self.stats.copy()

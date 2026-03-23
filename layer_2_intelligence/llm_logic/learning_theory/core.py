"""
Core Learning Theory
====================

Fundamental concepts in computational learning theory.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class LearningParadigm(Enum):
    """Types of learning paradigms"""
    SUPERVISED = "supervised"
    UNSUPERVISED = "unsupervised"
    REINFORCEMENT = "reinforcement"
    SEMI_SUPERVISED = "semi_supervised"
    ACTIVE = "active"


@dataclass
class TrainingData:
    """
    Training dataset
    
    D = {(x₁, y₁), ..., (xₘ, yₘ)}
    """
    
    data_id: str
    
    # Examples
    examples: List[Tuple[Any, Any]] = field(default_factory=list)
    
    # Sample size
    m: int = 0
    
    def __post_init__(self):
        if not self.data_id:
            self.data_id = f"data_{uuid.uuid4().hex[:8]}"
        if not self.m:
            self.m = len(self.examples)
    
    def add_example(self, x: Any, y: Any):
        """Add labeled example"""
        self.examples.append((x, y))
        self.m = len(self.examples)
    
    def sample(self, size: int) -> 'TrainingData':
        """
        Draw random sample
        """
        import random
        sampled = random.sample(self.examples, min(size, self.m))
        return TrainingData(
            data_id=f"sample_{uuid.uuid4().hex[:8]}",
            examples=sampled
        )


@dataclass
class Hypothesis:
    """
    Hypothesis h: X → Y
    
    A function mapping inputs to outputs
    """
    
    hypothesis_id: str
    
    # Hypothesis function
    function: Optional[Callable] = None
    
    # Description
    description: str = ""
    
    def __post_init__(self):
        if not self.hypothesis_id:
            self.hypothesis_id = f"h_{uuid.uuid4().hex[:8]}"
    
    def predict(self, x: Any) -> Any:
        """Make prediction on input"""
        if self.function:
            return self.function(x)
        return None
    
    def error_on_example(self, x: Any, y: Any) -> float:
        """
        Error on single example
        
        ℓ(h(x), y)
        """
        prediction = self.predict(x)
        if prediction is None:
            return 1.0
        return 0.0 if prediction == y else 1.0
    
    def empirical_error(self, data: TrainingData) -> float:
        """
        Empirical error (training error)
        
        ε̂(h) = (1/m) Σ ℓ(h(xᵢ), yᵢ)
        """
        if not data.examples:
            return 0.0
        
        errors = sum(
            self.error_on_example(x, y)
            for x, y in data.examples
        )
        return errors / len(data.examples)


@dataclass
class HypothesisClass:
    """
    Hypothesis class H
    
    Set of hypotheses the learner considers
    """
    
    class_id: str
    name: str
    
    # Hypotheses in class
    hypotheses: Set[Hypothesis] = field(default_factory=set)
    
    # Complexity measure
    complexity: Optional[int] = None
    
    def __post_init__(self):
        if not self.class_id:
            self.class_id = f"H_{uuid.uuid4().hex[:8]}"
    
    def add_hypothesis(self, h: Hypothesis):
        """Add hypothesis to class"""
        self.hypotheses.add(h)
    
    def size(self) -> int:
        """Cardinality |H|"""
        return len(self.hypotheses)
    
    def is_finite(self) -> bool:
        """Check if hypothesis class is finite"""
        return self.complexity is not None or len(self.hypotheses) > 0


@dataclass
class LearningAlgorithm:
    """
    Learning algorithm A
    
    Maps training data to hypothesis
    A: D → H
    """
    
    algorithm_id: str
    name: str
    
    # Hypothesis class
    hypothesis_class: Optional[HypothesisClass] = None
    
    # Learning function
    learn: Optional[Callable[[TrainingData], Hypothesis]] = None
    
    def __post_init__(self):
        if not self.algorithm_id:
            self.algorithm_id = f"alg_{uuid.uuid4().hex[:8]}"
    
    def train(self, data: TrainingData) -> Hypothesis:
        """
        Train on data, return hypothesis
        
        h = A(D)
        """
        if self.learn:
            return self.learn(data)
        
        # Default: return hypothesis with minimum empirical error
        if self.hypothesis_class and self.hypothesis_class.hypotheses:
            return min(
                self.hypothesis_class.hypotheses,
                key=lambda h: h.empirical_error(data)
            )
        
        return Hypothesis(hypothesis_id="default")
    
    def sample_complexity(self, epsilon: float, delta: float) -> int:
        """
        Sample complexity m(ε, δ)
        
        Number of examples needed to achieve
        error ≤ ε with probability ≥ 1-δ
        """
        # Default bound (would be refined per algorithm)
        import math
        if self.hypothesis_class and self.hypothesis_class.complexity:
            return int(math.ceil(
                (1 / epsilon) * (math.log(self.hypothesis_class.size()) + math.log(1 / delta))
            ))
        return 0


@dataclass
class LearningTask:
    """
    Learning task
    
    Combination of domain, concept, and distribution
    """
    
    task_id: str
    name: str
    
    # Input domain X
    input_domain: Set = field(default_factory=set)
    
    # Output domain Y
    output_domain: Set = field(default_factory=set)
    
    # Target concept c: X → Y
    target_concept: Optional[Hypothesis] = None
    
    # Data distribution D
    distribution: Optional[Dict[Any, float]] = None
    
    # Learning paradigm
    paradigm: LearningParadigm = LearningParadigm.SUPERVISED
    
    def __post_init__(self):
        if not self.task_id:
            self.task_id = f"task_{uuid.uuid4().hex[:8]}"
    
    def generate_example(self) -> Tuple[Any, Any]:
        """
        Generate example from distribution
        
        (x, c(x)) where x ~ D
        """
        # Simplified random generation
        if self.input_domain and self.target_concept:
            import random
            x = random.choice(list(self.input_domain))
            y = self.target_concept.predict(x)
            return (x, y)
        return (None, None)


@dataclass
class Generalization:
    """
    Generalization
    
    Performance on unseen data
    """
    
    gen_id: str
    
    def __post_init__(self):
        if not self.gen_id:
            self.gen_id = f"gen_{uuid.uuid4().hex[:8]}"
    
    def true_error(self, hypothesis: Hypothesis, task: LearningTask) -> float:
        """
        True error (generalization error)
        
        ε(h) = P_{x~D}[h(x) ≠ c(x)]
        """
        # Would compute over distribution
        return 0.0  # Placeholder
    
    def generalization_gap(
        self,
        hypothesis: Hypothesis,
        training_data: TrainingData,
        task: LearningTask
    ) -> float:
        """
        Generalization gap
        
        ε(h) - ε̂(h)
        """
        empirical = hypothesis.empirical_error(training_data)
        true = self.true_error(hypothesis, task)
        return true - empirical


@dataclass
class LearningTheoryModule:
    """
    Learning Theory Module
    
    Manages learning algorithms and analyses
    """
    
    module_id: str = "learning_theory"
    
    # Learning algorithms
    algorithms: Dict[str, LearningAlgorithm] = field(default_factory=dict)
    
    # Hypothesis classes
    hypothesis_classes: Dict[str, HypothesisClass] = field(default_factory=dict)
    
    # Learning tasks
    tasks: Dict[str, LearningTask] = field(default_factory=dict)
    
    # Training datasets
    datasets: Dict[str, TrainingData] = field(default_factory=dict)
    
    def create_algorithm(
        self,
        name: str,
        hypothesis_class: Optional[HypothesisClass] = None
    ) -> LearningAlgorithm:
        """Create learning algorithm"""
        alg = LearningAlgorithm(
            algorithm_id=f"alg_{len(self.algorithms)}",
            name=name,
            hypothesis_class=hypothesis_class
        )
        self.algorithms[alg.algorithm_id] = alg
        return alg
    
    def create_hypothesis_class(self, name: str) -> HypothesisClass:
        """Create hypothesis class"""
        hclass = HypothesisClass(
            class_id=f"H_{len(self.hypothesis_classes)}",
            name=name
        )
        self.hypothesis_classes[hclass.class_id] = hclass
        return hclass
    
    def create_task(
        self,
        name: str,
        paradigm: LearningParadigm = LearningParadigm.SUPERVISED
    ) -> LearningTask:
        """Create learning task"""
        task = LearningTask(
            task_id=f"task_{len(self.tasks)}",
            name=name,
            paradigm=paradigm
        )
        self.tasks[task.task_id] = task
        return task
    
    def statistics(self) -> Dict[str, Any]:
        """Module statistics"""
        return {
            "total_algorithms": len(self.algorithms),
            "total_hypothesis_classes": len(self.hypothesis_classes),
            "total_tasks": len(self.tasks),
            "total_datasets": len(self.datasets),
            "paradigms": {
                p.value: sum(1 for t in self.tasks.values() if t.paradigm == p)
                for p in LearningParadigm
            }
        }


__all__ = [
    'LearningTheoryModule',
    'LearningAlgorithm',
    'Hypothesis',
    'HypothesisClass',
    'TrainingData',
    'LearningTask',
    'Generalization',
    'LearningParadigm',
]

"""
Curriculum Learning
===================

Learn tasks in meaningful order from easy to hard.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


class CurriculumStrategy(Enum):
    """Curriculum learning strategies"""
    FIXED = "fixed"  # Fixed predefined order
    SELF_PACED = "self_paced"  # Self-paced learning
    TRANSFER_TEACHER = "transfer_teacher"  # Teacher guides order
    ONLINE = "online"  # Online curriculum
    DIFFICULTY_BASED = "difficulty_based"  # Order by difficulty


@dataclass
class DifficultyMetric:
    """Metric for task difficulty"""
    metric_id: str
    name: str
    
    # Scoring function
    score_function: Optional[Callable] = None
    
    # Range
    min_score: float = 0.0
    max_score: float = 1.0
    
    def compute_difficulty(self, task: Any) -> float:
        """Compute difficulty score for task"""
        if self.score_function:
            return self.score_function(task)
        
        # Default placeholder
        return 0.5


@dataclass
class TaskOrdering:
    """Ordering of tasks in curriculum"""
    ordering_id: str
    
    # Ordered task IDs
    task_sequence: List[str] = field(default_factory=list)
    
    # Difficulty progression
    difficulty_scores: List[float] = field(default_factory=list)
    
    # Metadata
    ordering_strategy: str = "difficulty"
    
    def add_task(self, task_id: str, difficulty: float):
        """Add task to ordering"""
        self.task_sequence.append(task_id)
        self.difficulty_scores.append(difficulty)


@dataclass
class ProgressTracker:
    """Track learning progress through curriculum"""
    tracker_id: str
    
    # Current position
    current_task_index: int = 0
    
    # Completed tasks
    completed_tasks: List[str] = field(default_factory=list)
    
    # Performance on tasks
    task_performance: Dict[str, float] = field(default_factory=dict)
    
    # Overall progress
    completion_ratio: float = 0.0
    
    def complete_task(self, task_id: str, performance: float):
        """Mark task as completed"""
        if task_id not in self.completed_tasks:
            self.completed_tasks.append(task_id)
        
        self.task_performance[task_id] = performance
    
    def update_progress(self, total_tasks: int):
        """Update completion ratio"""
        self.completion_ratio = (
            len(self.completed_tasks) / total_tasks
            if total_tasks > 0 else 0.0
        )


@dataclass
class Curriculum:
    """Learning curriculum"""
    curriculum_id: str
    name: str
    
    # Task ordering
    task_ordering: Optional[TaskOrdering] = None
    
    # Difficulty metric
    difficulty_metric: Optional[DifficultyMetric] = None
    
    # Strategy
    strategy: CurriculumStrategy = CurriculumStrategy.DIFFICULTY_BASED
    
    # Progress
    progress_tracker: Optional[ProgressTracker] = None
    
    # Metadata
    domain: str = "general"
    n_tasks: int = 0


class CurriculumLearner:
    """
    Curriculum learning system
    
    Learns tasks in optimal order
    """
    
    def __init__(
        self,
        strategy: CurriculumStrategy = CurriculumStrategy.DIFFICULTY_BASED
    ):
        self.strategy = strategy
        
        # Curricula
        self.curricula: Dict[str, Curriculum] = {}
        
        # Difficulty metrics
        self.difficulty_metrics: Dict[str, DifficultyMetric] = {}
        
        # Statistics
        self.stats = {
            'total_curricula': 0,
            'total_tasks_completed': 0,
            'avg_learning_efficiency': 0.0
        }
    
    def create_curriculum(
        self,
        name: str,
        tasks: List[Any],
        strategy: Optional[CurriculumStrategy] = None
    ) -> Curriculum:
        """Create curriculum for tasks"""
        if strategy is None:
            strategy = self.strategy
        
        curriculum = Curriculum(
            curriculum_id=f"curr_{uuid.uuid4().hex[:8]}",
            name=name,
            strategy=strategy,
            n_tasks=len(tasks)
        )
        
        # Create task ordering
        ordering = self._create_task_ordering(tasks, strategy)
        curriculum.task_ordering = ordering
        
        # Create progress tracker
        curriculum.progress_tracker = ProgressTracker(
            tracker_id=f"track_{uuid.uuid4().hex[:8]}"
        )
        
        self.curricula[curriculum.curriculum_id] = curriculum
        self.stats['total_curricula'] = len(self.curricula)
        
        return curriculum
    
    def _create_task_ordering(
        self,
        tasks: List[Any],
        strategy: CurriculumStrategy
    ) -> TaskOrdering:
        """Create ordering of tasks"""
        ordering = TaskOrdering(
            ordering_id=f"order_{uuid.uuid4().hex[:8]}",
            ordering_strategy=strategy.value
        )
        
        if strategy == CurriculumStrategy.DIFFICULTY_BASED:
            # Sort by difficulty
            task_difficulties = []
            
            for task in tasks:
                # Get task difficulty
                task_id = getattr(task, 'task_id', str(task))
                difficulty = self._estimate_difficulty(task)
                task_difficulties.append((task_id, difficulty))
            
            # Sort by difficulty (easy to hard)
            task_difficulties.sort(key=lambda x: x[1])
            
            for task_id, difficulty in task_difficulties:
                ordering.add_task(task_id, difficulty)
        
        elif strategy == CurriculumStrategy.FIXED:
            # Use given order
            for i, task in enumerate(tasks):
                task_id = getattr(task, 'task_id', str(task))
                ordering.add_task(task_id, i / len(tasks))
        
        else:
            # Default: random order
            for task in tasks:
                task_id = getattr(task, 'task_id', str(task))
                ordering.add_task(task_id, 0.5)
        
        return ordering
    
    def _estimate_difficulty(self, task: Any) -> float:
        """Estimate task difficulty"""
        # Check if task has difficulty attribute
        if hasattr(task, 'difficulty'):
            return task.difficulty
        
        # Use default metric
        for metric in self.difficulty_metrics.values():
            return metric.compute_difficulty(task)
        
        # Default
        return 0.5
    
    def add_difficulty_metric(self, metric: DifficultyMetric) -> str:
        """Add difficulty metric"""
        self.difficulty_metrics[metric.metric_id] = metric
        
        return metric.metric_id
    
    def get_next_task(self, curriculum_id: str) -> Optional[str]:
        """Get next task in curriculum"""
        curriculum = self.curricula.get(curriculum_id)
        
        if not curriculum or not curriculum.task_ordering:
            return None
        
        tracker = curriculum.progress_tracker
        
        if not tracker:
            return None
        
        # Get current task
        if tracker.current_task_index < len(curriculum.task_ordering.task_sequence):
            task_id = curriculum.task_ordering.task_sequence[tracker.current_task_index]
            return task_id
        
        # Curriculum completed
        return None
    
    def complete_task(
        self,
        curriculum_id: str,
        task_id: str,
        performance: float
    ):
        """Mark task as completed"""
        curriculum = self.curricula.get(curriculum_id)
        
        if not curriculum or not curriculum.progress_tracker:
            return
        
        tracker = curriculum.progress_tracker
        
        # Record completion
        tracker.complete_task(task_id, performance)
        
        # Move to next task
        tracker.current_task_index += 1
        
        # Update progress
        tracker.update_progress(curriculum.n_tasks)
        
        # Update statistics
        self.stats['total_tasks_completed'] += 1
    
    def adjust_curriculum(
        self,
        curriculum_id: str,
        performance_threshold: float = 0.8
    ):
        """
        Adjust curriculum based on performance
        
        Self-paced learning
        """
        curriculum = self.curricula.get(curriculum_id)
        
        if not curriculum or not curriculum.progress_tracker:
            return
        
        tracker = curriculum.progress_tracker
        
        # Check recent performance
        recent_tasks = list(tracker.task_performance.items())[-3:]
        
        if recent_tasks:
            avg_performance = sum(perf for _, perf in recent_tasks) / len(recent_tasks)
            
            if avg_performance < performance_threshold:
                # Struggling - go back or slow down
                tracker.current_task_index = max(0, tracker.current_task_index - 1)
            elif avg_performance > 0.95:
                # Excelling - skip easier tasks
                tracker.current_task_index = min(
                    curriculum.n_tasks - 1,
                    tracker.current_task_index + 1
                )
    
    def learn_curriculum(
        self,
        curriculum_id: str,
        learner_function: Callable
    ) -> Dict[str, Any]:
        """
        Learn through curriculum
        
        Args:
            curriculum_id: Curriculum to learn
            learner_function: Function to learn from task
        """
        curriculum = self.curricula.get(curriculum_id)
        
        if not curriculum:
            return {'error': 'Curriculum not found'}
        
        results = []
        
        while True:
            # Get next task
            task_id = self.get_next_task(curriculum_id)
            
            if task_id is None:
                break
            
            # Learn task
            performance = learner_function(task_id)
            
            # Record completion
            self.complete_task(curriculum_id, task_id, performance)
            
            # Adjust if self-paced
            if curriculum.strategy == CurriculumStrategy.SELF_PACED:
                self.adjust_curriculum(curriculum_id)
            
            results.append({
                'task_id': task_id,
                'performance': performance
            })
        
        # Compute learning efficiency
        if curriculum.progress_tracker:
            avg_performance = sum(
                perf for _, perf in curriculum.progress_tracker.task_performance.items()
            ) / len(curriculum.progress_tracker.task_performance) if curriculum.progress_tracker.task_performance else 0.0
            
            # Update statistics
            n = self.stats['total_curricula']
            prev_avg = self.stats['avg_learning_efficiency']
            self.stats['avg_learning_efficiency'] = (
                (prev_avg * (n - 1) + avg_performance) / n if n > 0 else avg_performance
            )
        
        return {
            'curriculum_id': curriculum_id,
            'tasks_completed': len(results),
            'results': results
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()

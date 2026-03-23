"""
Core Self-Improvement Module

Main orchestrator for LLM self-improvement and enhancement.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import json
import logging


class ImprovementStrategy(Enum):
    """Strategies for self-improvement"""
    SELF_SUPERVISED = "self_supervised"  # Learn from interactions
    META_LEARNING = "meta_learning"  # Few-shot adaptation
    CURRICULUM = "curriculum"  # Progressive difficulty
    SELF_CRITIQUE = "self_critique"  # Iterative refinement
    DISTILLATION = "distillation"  # Knowledge compression
    ENSEMBLE = "ensemble"  # Model combination
    ACTIVE_LEARNING = "active_learning"  # Query informative examples


class ImprovementMetric(Enum):
    """Metrics for measuring improvement"""
    ACCURACY = "accuracy"
    COHERENCE = "coherence"
    RELEVANCE = "relevance"
    FACTUALITY = "factuality"
    HELPFULNESS = "helpfulness"
    SAFETY = "safety"
    EFFICIENCY = "efficiency"  # Tokens per quality unit
    DIVERSITY = "diversity"  # Output variety
    CONSISTENCY = "consistency"  # Cross-prompt consistency


class WeaknessType(Enum):
    """Types of identified weaknesses"""
    KNOWLEDGE_GAP = "knowledge_gap"  # Missing domain knowledge
    REASONING_ERROR = "reasoning_error"  # Logical mistakes
    HALLUCINATION = "hallucination"  # False information
    INCONSISTENCY = "inconsistency"  # Contradictions
    VERBOSITY = "verbosity"  # Too wordy
    VAGUENESS = "vagueness"  # Lacks specificity
    BIAS = "bias"  # Systematic bias
    PROMPT_SENSITIVITY = "prompt_sensitivity"  # Overly sensitive to phrasing


@dataclass
class ImprovementCycle:
    """A complete improvement cycle"""
    cycle_id: str
    started_at: datetime
    strategy: ImprovementStrategy  # Moved before defaults
    ended_at: Optional[datetime] = None
    
    # Performance
    baseline_metrics: Dict[str, float] = field(default_factory=dict)
    improved_metrics: Dict[str, float] = field(default_factory=dict)
    
    # Changes made
    weaknesses_addressed: List[str] = field(default_factory=list)
    improvements_made: List[str] = field(default_factory=list)
    
    # Results
    success: bool = False
    improvement_percentage: float = 0.0
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'cycle_id': self.cycle_id,
            'started_at': self.started_at.isoformat(),
            'ended_at': self.ended_at.isoformat() if self.ended_at else None,
            'strategy': self.strategy.value,
            'baseline_metrics': self.baseline_metrics,
            'improved_metrics': self.improved_metrics,
            'weaknesses_addressed': self.weaknesses_addressed,
            'improvements_made': self.improvements_made,
            'success': self.success,
            'improvement_percentage': self.improvement_percentage,
            'metadata': self.metadata,
        }


class SelfImprovementModule:
    """
    Main orchestrator for LLM self-improvement.
    
    Coordinates multiple improvement strategies:
    - Performance analysis to identify weaknesses
    - Self-supervised learning from interactions
    - Meta-learning for few-shot adaptation
    - Curriculum learning with progressive difficulty
    - Self-critique for iterative refinement
    - Knowledge distillation for compression
    """
    
    def __init__(
        self,
        storage_path: str = "./self_improvement",
        enable_auto_improvement: bool = True,
        improvement_threshold: float = 0.05,  # 5% minimum improvement
        max_cycles: int = 10,  # Maximum improvement cycles
        target_metrics: Optional[List[ImprovementMetric]] = None,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Configuration
        self.enable_auto_improvement = enable_auto_improvement
        self.improvement_threshold = improvement_threshold
        self.max_cycles = max_cycles
        self.target_metrics = target_metrics or [
            ImprovementMetric.ACCURACY,
            ImprovementMetric.COHERENCE,
            ImprovementMetric.HELPFULNESS,
        ]
        
        # Submodules (lazy loading)
        self._performance_analyzer = None
        self._self_supervised_learner = None
        self._meta_learner = None
        self._curriculum_builder = None
        self._self_critic = None
        self._knowledge_distiller = None
        
        # Improvement history
        self._cycles: List[ImprovementCycle] = []
        
        # Current performance baseline
        self._baseline_metrics: Dict[str, float] = {}
        
        # Statistics
        self.total_cycles = 0
        self.successful_cycles = 0
        self.total_improvement = 0.0
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Self-improvement module initialized")
    
    @property
    def performance_analyzer(self):
        """Lazy-load performance analyzer"""
        if self._performance_analyzer is None:
            from .performance_analyzer import PerformanceAnalyzer
            self._performance_analyzer = PerformanceAnalyzer(
                storage_path=str(self.storage_path / "analysis")
            )
        return self._performance_analyzer
    
    @property
    def self_supervised_learner(self):
        """Lazy-load self-supervised learner"""
        if self._self_supervised_learner is None:
            from .self_supervised import SelfSupervisedLearner
            self._self_supervised_learner = SelfSupervisedLearner(
                storage_path=str(self.storage_path / "self_supervised")
            )
        return self._self_supervised_learner
    
    @property
    def meta_learner(self):
        """Lazy-load meta-learner"""
        if self._meta_learner is None:
            from .meta_learner import MetaLearner
            self._meta_learner = MetaLearner(
                storage_path=str(self.storage_path / "meta_learning")
            )
        return self._meta_learner
    
    @property
    def curriculum_builder(self):
        """Lazy-load curriculum builder"""
        if self._curriculum_builder is None:
            from .curriculum_builder import CurriculumBuilder
            self._curriculum_builder = CurriculumBuilder(
                storage_path=str(self.storage_path / "curriculum")
            )
        return self._curriculum_builder
    
    @property
    def self_critic(self):
        """Lazy-load self-critic"""
        if self._self_critic is None:
            from .self_critic import SelfCritic
            self._self_critic = SelfCritic(
                storage_path=str(self.storage_path / "critique")
            )
        return self._self_critic
    
    @property
    def knowledge_distiller(self):
        """Lazy-load knowledge distiller"""
        if self._knowledge_distiller is None:
            from .knowledge_distiller import KnowledgeDistiller
            self._knowledge_distiller = KnowledgeDistiller(
                storage_path=str(self.storage_path / "distillation")
            )
        return self._knowledge_distiller
    
    def run_improvement_cycle(
        self,
        strategy: ImprovementStrategy,
        interaction_data: Optional[List[Dict]] = None,
        target_task: Optional[str] = None,
    ) -> ImprovementCycle:
        """
        Run a complete improvement cycle.
        
        Args:
            strategy: Improvement strategy to use
            interaction_data: Historical interaction data
            target_task: Specific task to improve on
            
        Returns:
            cycle: Completed improvement cycle
        """
        from uuid import uuid4
        
        cycle = ImprovementCycle(
            cycle_id=str(uuid4()),
            started_at=datetime.now(),
            strategy=strategy,
        )
        
        # Get baseline metrics
        cycle.baseline_metrics = self._baseline_metrics.copy()
        
        try:
            # Run strategy-specific improvement
            if strategy == ImprovementStrategy.SELF_SUPERVISED:
                result = self._run_self_supervised(interaction_data)
            elif strategy == ImprovementStrategy.META_LEARNING:
                result = self._run_meta_learning(target_task, interaction_data)
            elif strategy == ImprovementStrategy.CURRICULUM:
                result = self._run_curriculum_learning(interaction_data)
            elif strategy == ImprovementStrategy.SELF_CRITIQUE:
                result = self._run_self_critique(interaction_data)
            elif strategy == ImprovementStrategy.DISTILLATION:
                result = self._run_distillation()
            else:
                raise ValueError(f"Unknown strategy: {strategy}")
            
            # Update metrics
            cycle.improved_metrics = result.get('metrics', {})
            cycle.weaknesses_addressed = result.get('weaknesses_addressed', [])
            cycle.improvements_made = result.get('improvements', [])
            
            # Calculate improvement
            improvement = self._calculate_improvement(
                cycle.baseline_metrics,
                cycle.improved_metrics
            )
            cycle.improvement_percentage = improvement
            cycle.success = improvement >= self.improvement_threshold
            
            if cycle.success:
                self.successful_cycles += 1
                self.total_improvement += improvement
                # Update baseline
                self._baseline_metrics = cycle.improved_metrics.copy()
            
        except Exception as e:
            self.logger.error(f"Improvement cycle failed: {e}")
            cycle.success = False
            cycle.metadata['error'] = str(e)
        
        # Finalize cycle
        cycle.ended_at = datetime.now()
        self._cycles.append(cycle)
        self.total_cycles += 1
        
        # Save cycle
        self._save_cycle(cycle)
        
        self.logger.info(
            f"Improvement cycle completed: {strategy.value} - "
            f"improvement={cycle.improvement_percentage:.2f}%, "
            f"success={cycle.success}"
        )
        
        return cycle
    
    def _run_self_supervised(self, interaction_data: Optional[List[Dict]]) -> Dict:
        """Run self-supervised learning"""
        if not interaction_data:
            return {'metrics': self._baseline_metrics, 'improvements': []}
        
        # Learn from interactions
        learning_results = self.self_supervised_learner.learn_from_interactions(
            interactions=interaction_data
        )
        
        return {
            'metrics': learning_results.get('metrics', self._baseline_metrics),
            'weaknesses_addressed': learning_results.get('weaknesses', []),
            'improvements': ['Learned from successful interaction patterns'],
        }
    
    def _run_meta_learning(self, target_task: Optional[str], data: Optional[List[Dict]]) -> Dict:
        """Run meta-learning adaptation"""
        if not target_task:
            return {'metrics': self._baseline_metrics, 'improvements': []}
        
        # Adapt to task
        adaptation = self.meta_learner.adapt_to_task(
            task_name=target_task,
            examples=data or []
        )
        
        return {
            'metrics': adaptation.metrics,
            'weaknesses_addressed': ['Task-specific weaknesses'],
            'improvements': [f'Adapted to {target_task} task'],
        }
    
    def _run_curriculum_learning(self, data: Optional[List[Dict]]) -> Dict:
        """Run curriculum learning"""
        # Build curriculum
        curriculum = self.curriculum_builder.build_curriculum(
            examples=data or []
        )
        
        # Train through curriculum
        results = self.curriculum_builder.train_curriculum(curriculum)
        
        return {
            'metrics': results.get('final_metrics', self._baseline_metrics),
            'weaknesses_addressed': results.get('weaknesses', []),
            'improvements': ['Progressed through learning curriculum'],
        }
    
    def _run_self_critique(self, data: Optional[List[Dict]]) -> Dict:
        """Run self-critique and refinement"""
        if not data:
            return {'metrics': self._baseline_metrics, 'improvements': []}
        
        # Critique and refine outputs
        critiques = []
        for item in data[:10]:  # Sample
            critique = self.self_critic.critique_output(
                input_text=item.get('input', ''),
                output_text=item.get('output', ''),
            )
            critiques.append(critique)
        
        # Aggregate improvements
        avg_quality = sum(c.quality_score.overall for c in critiques) / len(critiques)
        
        return {
            'metrics': {
                **self._baseline_metrics,
                'coherence': avg_quality,
                'quality': avg_quality,
            },
            'weaknesses_addressed': list(set(
                w for c in critiques for w in c.weaknesses
            )),
            'improvements': ['Applied self-critique refinements'],
        }
    
    def _run_distillation(self) -> Dict:
        """Run knowledge distillation"""
        # Distill knowledge from larger model
        distillation = self.knowledge_distiller.distill(
            teacher_model="gpt-4",  # Example
            student_model="current",
        )
        
        return {
            'metrics': {
                **self._baseline_metrics,
                'efficiency': distillation.compression_ratio,
            },
            'weaknesses_addressed': ['Model size and efficiency'],
            'improvements': ['Distilled knowledge from larger model'],
        }
    
    def _calculate_improvement(
        self,
        baseline: Dict[str, float],
        improved: Dict[str, float]
    ) -> float:
        """Calculate percentage improvement"""
        if not baseline or not improved:
            return 0.0
        
        # Average improvement across target metrics
        improvements = []
        for metric in self.target_metrics:
            metric_name = metric.value
            if metric_name in baseline and metric_name in improved:
                base = baseline[metric_name]
                imp = improved[metric_name]
                if base > 0:
                    pct_change = ((imp - base) / base) * 100
                    improvements.append(pct_change)
        
        if not improvements:
            return 0.0
        
        return sum(improvements) / len(improvements)
    
    def auto_improve(
        self,
        interaction_data: List[Dict],
        strategies: Optional[List[ImprovementStrategy]] = None,
    ) -> List[ImprovementCycle]:
        """
        Automatically run multiple improvement cycles.
        
        Args:
            interaction_data: Historical interaction data
            strategies: Strategies to try (all if None)
            
        Returns:
            cycles: Completed improvement cycles
        """
        if not self.enable_auto_improvement:
            return []
        
        strategies = strategies or list(ImprovementStrategy)
        cycles = []
        
        for i in range(self.max_cycles):
            # Try each strategy
            best_cycle = None
            best_improvement = 0.0
            
            for strategy in strategies:
                cycle = self.run_improvement_cycle(
                    strategy=strategy,
                    interaction_data=interaction_data,
                )
                
                if cycle.improvement_percentage > best_improvement:
                    best_improvement = cycle.improvement_percentage
                    best_cycle = cycle
            
            if best_cycle and best_cycle.success:
                cycles.append(best_cycle)
                self.logger.info(
                    f"Cycle {i+1}: Best strategy={best_cycle.strategy.value}, "
                    f"improvement={best_cycle.improvement_percentage:.2f}%"
                )
            else:
                # No improvement, stop
                self.logger.info(f"Auto-improvement stopped after {i+1} cycles")
                break
        
        return cycles
    
    def analyze_performance(
        self,
        test_data: List[Dict]
    ) -> Dict[str, Any]:
        """
        Analyze current performance.
        
        Args:
            test_data: Test data for analysis
            
        Returns:
            analysis: Performance analysis report
        """
        return self.performance_analyzer.analyze(test_data)
    
    def _save_cycle(self, cycle: ImprovementCycle):
        """Save improvement cycle to disk"""
        cycle_file = self.storage_path / "cycles" / f"{cycle.cycle_id}.json"
        cycle_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(cycle_file, 'w') as f:
            json.dump(cycle.to_dict(), f, indent=2)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get self-improvement statistics"""
        return {
            'total_cycles': self.total_cycles,
            'successful_cycles': self.successful_cycles,
            'success_rate': (self.successful_cycles / self.total_cycles * 100) if self.total_cycles > 0 else 0,
            'total_improvement': round(self.total_improvement, 2),
            'average_improvement': round(self.total_improvement / self.successful_cycles, 2) if self.successful_cycles > 0 else 0,
            'baseline_metrics': self._baseline_metrics,
        }

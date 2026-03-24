"""
LLM Self-Improvement & Meta-Learning Module

Provides advanced self-improvement capabilities for LLMs:
- Automated performance analysis and bottleneck detection
- Self-supervised learning from successful interactions
- Meta-learning for few-shot adaptation
- Curriculum learning with progressive difficulty
- Self-critique and iterative refinement
- Knowledge distillation and compression
- Ensemble methods and model merging

Components:
- SelfImprovementModule: Main orchestrator for LLM enhancement
- PerformanceAnalyzer: Analyzes model performance and identifies weaknesses
- SelfSupervisedLearner: Learns from unlabeled data and interactions
- MetaLearner: Enables rapid adaptation to new tasks
- CurriculumBuilder: Constructs progressive learning curricula
- SelfCritic: Evaluates and refines own outputs
- KnowledgeDistiller: Compresses knowledge from larger models

Architecture:
    LLM Operations → PerformanceAnalyzer (identify weaknesses)
                   → SelfSupervisedLearner (learn from interactions)
                   → MetaLearner (few-shot adaptation)
                   → CurriculumBuilder (progressive learning)
                   → SelfCritic (iterative refinement)
                   → Knowledge Distillation
                   → Improved LLM
"""

from .core import (
    SelfImprovementModule,
    ImprovementStrategy,
    ImprovementMetric,
    WeaknessType,
    ImprovementCycle,
)

from .performance_analyzer import (
    PerformanceAnalyzer,
    PerformanceProfile,
    WeaknessReport,
    StrengthReport,
)

from .self_supervised import (
    SelfSupervisedLearner,
    LearningSignal,
    InteractionExample,
    ContrastiveLearner,
)

from .meta_learner import (
    MetaLearner,
    TaskAdapter,
    FewShotStrategy,
    AdaptationResult,
)

from .curriculum_builder import (
    CurriculumBuilder,
    CurriculumStage,
    DifficultyLevel,
    LearningPath,
)

from .self_critic import (
    SelfCritic,
    CritiqueResult,
    RefinementStrategy,
    QualityScore,
)

from .knowledge_distiller import (
    KnowledgeDistiller,
    DistillationStrategy,
    CompressionResult,
    TeacherModel,
)

__all__ = [
    # Core
    'SelfImprovementModule',
    'ImprovementStrategy',
    'ImprovementMetric',
    'WeaknessType',
    'ImprovementCycle',
    
    # Performance Analyzer
    'PerformanceAnalyzer',
    'PerformanceProfile',
    'WeaknessReport',
    'StrengthReport',
    
    # Self-Supervised Learning
    'SelfSupervisedLearner',
    'LearningSignal',
    'InteractionExample',
    'ContrastiveLearner',
    
    # Meta-Learning
    'MetaLearner',
    'TaskAdapter',
    'FewShotStrategy',
    'AdaptationResult',
    
    # Curriculum Learning
    'CurriculumBuilder',
    'CurriculumStage',
    'DifficultyLevel',
    'LearningPath',
    
    # Self-Critique
    'SelfCritic',
    'CritiqueResult',
    'RefinementStrategy',
    'QualityScore',
    
    # Knowledge Distillation
    'KnowledgeDistiller',
    'DistillationStrategy',
    'CompressionResult',
    'TeacherModel',
]

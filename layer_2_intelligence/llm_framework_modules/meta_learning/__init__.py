"""
Meta-Learning & Transfer Learning Module
=========================================

Learning to learn and knowledge transfer mechanisms.

This module provides:
- Meta-learning algorithms
- Transfer learning strategies
- Few-shot learning
- Domain adaptation
- Task adaptation
- Knowledge distillation
"""

from .core import (
    MetaLearningModule,
    LearningTask,
    TaskType,
    LearningStrategy,
    MetaKnowledge,
    TaskDistribution
)

from .few_shot import (
    FewShotLearner,
    SupportSet,
    QuerySet,
    Episode,
    PrototypicalNetwork,
    MatchingNetwork,
    MAML
)

from .transfer_learning import (
    TransferLearner,
    TransferStrategy,
    SourceDomain,
    TargetDomain,
    DomainGap,
    FeatureExtractor,
    DomainAdapter
)

from .task_adaptation import (
    TaskAdapter,
    AdaptationMethod,
    TaskEmbedding,
    TaskSimilarity,
    AdaptationStrategy,
    QuickAdaptation
)

from .knowledge_distillation import (
    KnowledgeDistiller,
    TeacherModel,
    StudentModel,
    DistillationLoss,
    SoftTargets,
    DistillationStrategy
)

from .curriculum_learning import (
    CurriculumLearner,
    Curriculum,
    DifficultyMetric,
    TaskOrdering,
    ProgressTracker,
    CurriculumStrategy
)

__all__ = [
    # Core
    'MetaLearningModule',
    'LearningTask',
    'TaskType',
    'LearningStrategy',
    'MetaKnowledge',
    'TaskDistribution',
    
    # Few-Shot Learning
    'FewShotLearner',
    'SupportSet',
    'QuerySet',
    'Episode',
    'PrototypicalNetwork',
    'MatchingNetwork',
    'MAML',
    
    # Transfer Learning
    'TransferLearner',
    'TransferStrategy',
    'SourceDomain',
    'TargetDomain',
    'DomainGap',
    'FeatureExtractor',
    'DomainAdapter',
    
    # Task Adaptation
    'TaskAdapter',
    'AdaptationMethod',
    'TaskEmbedding',
    'TaskSimilarity',
    'AdaptationStrategy',
    'QuickAdaptation',
    
    # Knowledge Distillation
    'KnowledgeDistiller',
    'TeacherModel',
    'StudentModel',
    'DistillationLoss',
    'SoftTargets',
    'DistillationStrategy',
    
    # Curriculum Learning
    'CurriculumLearner',
    'Curriculum',
    'DifficultyMetric',
    'TaskOrdering',
    'ProgressTracker',
    'CurriculumStrategy'
]

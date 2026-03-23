"""
Reflection & Refinement Module

Self-critique and iterative improvement for LLM outputs.
"""

from .core import (
    ReflectionRefinementModule,
    ReflectionResult,
    RefinementCycle,
    ReflectionStrategy,
    CriticResponse
)
from .reflection import (
    ReflectionEngine,
    CriticType,
    ReflectionPrompt,
    CritiqueAspect,
    SelfCritique
)
from .refinement import (
    RefinementEngine,
    RefinementStrategy,
    RefinementIteration,
    ConvergenceCriteria,
    ImprovementTracker
)
from .multi_perspective import (
    MultiPerspectiveReflection,
    PerspectiveType,
    PerspectiveEvaluator,
    ConsensusBuilder,
    ConflictResolver
)

__all__ = [
    # Core
    'ReflectionRefinementModule',
    'ReflectionResult',
    'RefinementCycle',
    'ReflectionStrategy',
    'CriticResponse',
    # Reflection
    'ReflectionEngine',
    'CriticType',
    'ReflectionPrompt',
    'CritiqueAspect',
    'SelfCritique',
    # Refinement
    'RefinementEngine',
    'RefinementStrategy',
    'RefinementIteration',
    'ConvergenceCriteria',
    'ImprovementTracker',
    # Multi-Perspective
    'MultiPerspectiveReflection',
    'PerspectiveType',
    'PerspectiveEvaluator',
    'ConsensusBuilder',
    'ConflictResolver'
]

"""
Model Compression & Optimization Module

Techniques for reducing model size and improving efficiency:
- Quantization (INT8, INT4, mixed precision)
- Pruning (structured, unstructured, magnitude-based)
- Knowledge distillation (student-teacher training)
- Model optimization and efficiency improvements
"""

from .core import (
    ModelCompressionModule,
    CompressionTechnique,
    CompressionResult,
    CompressionMetrics,
    OptimizationLevel
)
from .quantization import (
    QuantizationEngine,
    QuantizationType,
    QuantizationConfig,
    DynamicQuantizer,
    StaticQuantizer
)
from .pruning import (
    PruningEngine,
    PruningStrategy,
    PruningConfig,
    SparsityLevel,
    StructuredPruning,
    UnstructuredPruning
)
from .distillation import (
    KnowledgeDistillation,
    DistillationMode,
    TeacherStudentPair,
    DistillationLoss,
    DistillationConfig
)

__all__ = [
    'ModelCompressionModule',
    'CompressionTechnique',
    'CompressionResult',
    'CompressionMetrics',
    'OptimizationLevel',
    'QuantizationEngine',
    'QuantizationType',
    'QuantizationConfig',
    'DynamicQuantizer',
    'StaticQuantizer',
    'PruningEngine',
    'PruningStrategy',
    'PruningConfig',
    'SparsityLevel',
    'StructuredPruning',
    'UnstructuredPruning',
    'KnowledgeDistillation',
    'DistillationMode',
    'TeacherStudentPair',
    'DistillationLoss',
    'DistillationConfig'
]

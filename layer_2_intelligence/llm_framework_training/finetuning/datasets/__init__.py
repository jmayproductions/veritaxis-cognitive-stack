"""
Dataset Management for Fine-Tuning

Provider-agnostic dataset versioning with:
- Content-addressable storage (SHA-256)
- Full lineage tracking
- Train/val/test splitting
- Quality validation
- Bias detection
"""

from .manager import DatasetManager, VersionedDataset
from .versioning import DatasetVersion, DatasetLineage, DatasetDiff
from .validation import DatasetValidator, ValidationResult
from .transforms import DatasetTransformer, CanonicalSample
from .splits import DatasetSplitter, SplitConfig, SplitStrategy

__all__ = [
    'DatasetManager',
    'VersionedDataset',
    'DatasetVersion',
    'DatasetLineage',
    'DatasetDiff',
    'DatasetValidator',
    'ValidationResult',
    'DatasetTransformer',
    'CanonicalSample',
    'DatasetSplitter',
    'SplitConfig',
    'SplitStrategy',
]

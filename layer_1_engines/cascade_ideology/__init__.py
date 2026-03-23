"""
Cascade Ideology Models - Layer 1 Engines

Social influence cascade models for ideological belief propagation.
Implements Linear Threshold Model (LTM) and Independent Cascade Model (ICM).

Part of Phase 25-B Group 4: Cascade + Entropy Models
"""

from .ltm_metrics import LTMBasedIdeologyMetrics
from .icm_metrics import ICMBasedIdeologyMetrics

__all__ = [
    'LTMBasedIdeologyMetrics',
    'ICMBasedIdeologyMetrics',
]

__version__ = '1.0.0'

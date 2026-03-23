"""
Entropy & Complexity Ideology Models - Layer 1 Engines

Information-theoretic and algorithmic complexity metrics for ideological dynamics.
Measures cascade velocity, Shannon entropy, and Kolmogorov complexity.

Part of Phase 25-B Group 4: Cascade + Entropy Models
"""

from .velocity_metrics import VelocityBasedIdeologyMetrics
from .shannon_metrics import ShannonEntropyBasedIdeologyMetrics
from .complexity_metrics import ComplexityBasedIdeologyMetrics
from .gibbs_metrics import GibbsBasedIdeologyMetrics
from .boltzmann_metrics import BoltzmannDistributionMetrics

__all__ = [
    'VelocityBasedIdeologyMetrics',
    'ShannonEntropyBasedIdeologyMetrics',
    'ComplexityBasedIdeologyMetrics',
    'GibbsBasedIdeologyMetrics',
    'BoltzmannDistributionMetrics',
]

__version__ = '1.0.0'

"""
Evaluation Engine - Multi-Gate Model Promotion System

Comprehensive evaluation before any model promotion:
- Regression detection (vs baseline)
- Hallucination detection
- Safety validation
- Cost-quality analysis
- Multi-gate approval

CRITICAL: Prevents bad models from reaching production.
"""

from .engine import EvaluationEngine, EvalSuite, EvalResults
from .metrics import (
    AccuracyMetric, F1Metric, BLEUMetric, ROUGEMetric,
    LatencyMetric, CostMetric, ToxicityMetric
)
from .gates import (
    PromotionGate, GateResult, GateStatus,
    QualityGate, SafetyGate, LatencyGate, CostGate
)
from .hallucination import HallucinationDetector, HallucinationResult
from .regression import RegressionDetector, RegressionResult

__all__ = [
    'EvaluationEngine',
    'EvalSuite',
    'EvalResults',
    'AccuracyMetric',
    'F1Metric',
    'BLEUMetric',
    'ROUGEMetric',
    'LatencyMetric',
    'CostMetric',
    'ToxicityMetric',
    'PromotionGate',
    'GateResult',
    'GateStatus',
    'QualityGate',
    'SafetyGate',
    'LatencyGate',
    'CostGate',
    'HallucinationDetector',
    'HallucinationResult',
    'RegressionDetector',
    'RegressionResult',
]

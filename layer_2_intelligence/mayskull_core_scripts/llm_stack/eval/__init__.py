"""
Observability & Evaluation Loop
=================================

Comprehensive observability for LLM stack:
- Automatic regression testing
- Golden output comparison
- Drift detection
- Prompt/model A/B testing
- Continuous evaluation
"""

from .tracer import LLMTracer, Span
from .drift_detector import DriftDetector
from .ab_tester import ABTester
from .eval_loop import EvalLoop
from .metrics import MetricsCollector

__all__ = [
    "LLMTracer",
    "Span",
    "DriftDetector",
    "ABTester", 
    "EvalLoop",
    "MetricsCollector",
]

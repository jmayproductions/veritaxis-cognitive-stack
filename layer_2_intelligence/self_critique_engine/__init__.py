"""
Self-Critique Module
====================

Lightweight, real-time self-critique for LLM outputs.

This is the minimal, fast-path self-critique layer. For the full
learning loop with drift detection and rule evolution, see
`self_critique_learning`.

Key Components:
- SelfCritic: Core critique engine
- CritiqueResult: Structured critique output
- QuickCritique: One-liner for simple use cases

Usage:
    from self_critique import SelfCritic, quick_critique

    # Full usage
    critic = SelfCritic()
    result = critic.critique(
        output="The capital of France is Paris.",
        context={"question": "What is the capital of France?"}
    )
    print(result.is_acceptable)  # True
    print(result.confidence)     # 0.95

    # Quick usage
    result = quick_critique("LLM output here", context={})
"""

from .critic import (
    SelfCritic,
    CritiqueResult,
    CritiqueConfig,
    CritiqueAxis,
    quick_critique,
)

from .validators import (
    OutputValidator,
    FactualValidator,
    SafetyValidator,
    CoherenceValidator,
    CompositeValidator,
)

from .feedback import (
    FeedbackCollector,
    FeedbackType,
    FeedbackRecord,
)

__version__ = "1.0.0"
__all__ = [
    # Core
    "SelfCritic",
    "CritiqueResult",
    "CritiqueConfig",
    "CritiqueAxis",
    "quick_critique",
    # Validators
    "OutputValidator",
    "FactualValidator",
    "SafetyValidator",
    "CoherenceValidator",
    "CompositeValidator",
    # Feedback
    "FeedbackCollector",
    "FeedbackType",
    "FeedbackRecord",
]

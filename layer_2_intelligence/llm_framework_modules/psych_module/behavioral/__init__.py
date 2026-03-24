"""
Behavioral Module for PSYCH_MODULE.

Provides financial behavior analysis, habit formation,
and resilience modeling.
"""

from .finance import (
    WealthMindset,
    FinancialBehavior,
    SpendingDriver,
    FinancialProfile,
    WealthSchema,
    FINANCIAL_BIASES,
    FinancialBehaviorAnalyzer,
)

from .habits import (
    HabitStrength,
    ChangeStage,
    HabitType,
    HabitLoop,
    BehaviorChange,
    HabitAnalyzer,
)

from .resilience import (
    CopingStyle,
    StressLevel,
    ResilienceFactor,
    CopingMechanism,
    StressResponse,
    ResilienceProfile,
    MALADAPTIVE_PATTERNS,
    ResilienceAnalyzer,
)

__all__ = [
    # Financial behavior
    "WealthMindset",
    "FinancialBehavior",
    "SpendingDriver",
    "FinancialProfile",
    "WealthSchema",
    "FINANCIAL_BIASES",
    "FinancialBehaviorAnalyzer",
    # Habits
    "HabitStrength",
    "ChangeStage",
    "HabitType",
    "HabitLoop",
    "BehaviorChange",
    "HabitAnalyzer",
    # Resilience
    "CopingStyle",
    "StressLevel",
    "ResilienceFactor",
    "CopingMechanism",
    "StressResponse",
    "ResilienceProfile",
    "MALADAPTIVE_PATTERNS",
    "ResilienceAnalyzer",
]

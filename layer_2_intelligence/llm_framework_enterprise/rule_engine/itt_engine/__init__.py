"""
ITT++ Engine - If-This-Then-That Plus Plus
Production-Grade Conditional Reasoning Engine
"""

from .models import (
    Signal,
    Condition,
    ConditionSet,
    Rule,
    Decision,
    Conflict,
    Override,
    EvaluationContext,
    EngineOutput,
    SignalType,
    ConditionOperator,
    DecisionType,
    ConflictResolutionStrategy,
    OverrideType,
    PriorityGroup,
    FallbackStrategy,
)

from .engine import ITTPlusPlus

from .resolvers import (
    ConflictResolver,
    PriorityWinsResolver,
    ConfidenceWinsResolver,
    WeightedResolver,
    MultiWinnerResolver,
)

__version__ = "1.0.0"
__all__ = [
    "ITTPlusPlus",
    "Signal",
    "Condition",
    "ConditionSet",
    "Rule",
    "Decision",
    "Conflict",
    "Override",
    "EvaluationContext",
    "EngineOutput",
    "SignalType",
    "ConditionOperator",
    "DecisionType",
    "ConflictResolutionStrategy",
    "OverrideType",
    "PriorityGroup",
    "FallbackStrategy",
    "ConflictResolver",
    "PriorityWinsResolver",
    "ConfidenceWinsResolver",
    "WeightedResolver",
    "MultiWinnerResolver",
]

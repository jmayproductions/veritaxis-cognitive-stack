"""
LearningCore Module

Complete platform learning and adaptation system.
"""

__version__ = "1.0.0"

from .schemas import *
from .feedback_engine import FeedbackEngine
from .performance_learning import PerformanceLearningEngine
from .routing_learning import RoutingLearningEngine
from .failure_learning import FailureLearningEngine
from .strategy_evolution import StrategyEvolutionEngine

__all__ = [
    # Version
    "__version__",
    
    # Engines
    "FeedbackEngine",
    "PerformanceLearningEngine",
    "RoutingLearningEngine",
    "FailureLearningEngine",
    "StrategyEvolutionEngine",
    
    # Schemas - re-export all
    "FeedbackType",
    "FeedbackSentiment",
    "LearningMode",
    "OptimizationTarget",
    "LearningAlgorithm",
    "EvolutionStrategy",
    "LearningState",
    "FeedbackSignal",
    "PerformanceMetric",
    "LearningEpisode",
    "StrategyCandidate",
    "RoutingPattern",
    "FailurePattern",
    "PolicyUpdate",
    "ModelScore",
    "MemoryReinforcement",
    "EconomicOptimization",
    "AgentPerformance",
    "LearningSchedule",
    "LearningCheckpoint",
    "RollbackRecord",
    "LearningInsight",
    "AdaptationRule",
    "LearningStatistics",
]

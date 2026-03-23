"""Goal-Directed Intelligence (GDI) v1.0 — Layer 1, M-184. BDI agent architecture."""
__version__ = "1.0.0"; __module__ = "goal_directed"; __layer__ = 1

from .goal_directed_engine import (
    GoalDirectedAgent, create_bdi_agent,
    GoalTreeDecomposer, PlanLibrary, ReactiveToGoalTransition,
    BeliefBase, DesireSet, IntentionStack,
    Goal, Plan, Belief, ReactiveBehavior, AgentCycleResult,
    GoalStatus, GoalType, DecompositionOp,
)
__all__ = [
    "GoalDirectedAgent", "create_bdi_agent",
    "GoalTreeDecomposer", "PlanLibrary", "ReactiveToGoalTransition",
    "BeliefBase", "DesireSet", "IntentionStack",
    "Goal", "Plan", "Belief", "ReactiveBehavior", "AgentCycleResult",
    "GoalStatus", "GoalType", "DecompositionOp",
]

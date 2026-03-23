"""
Strategy Planner — Stage 3.

Selects execution strategy based on complexity, urgency, and mode:
  fast_path   — minimal agents, low latency
  deep_path   — full swarm, AEE enabled
  hybrid_path — staged: quick pass → deep refinement
"""
from __future__ import annotations

from ..models import Complexity, ExecutionMode, OrchestratorMode, QueryClassification, Urgency


class StrategyPlanner:
    """Choose fast_path / deep_path / hybrid_path."""

    def plan(
        self,
        classification: QueryClassification,
        mode: OrchestratorMode,
    ) -> ExecutionMode:
        # Builder mode always goes deep regardless of complexity
        if mode == OrchestratorMode.BUILDER:
            return ExecutionMode.DEEP_PATH

        # Production + realtime → fast path always wins
        if mode == OrchestratorMode.PRODUCTION and classification.urgency == Urgency.REALTIME:
            return ExecutionMode.FAST_PATH

        # Research mode: deep for complex, hybrid otherwise
        if mode == OrchestratorMode.RESEARCH:
            return (
                ExecutionMode.DEEP_PATH
                if classification.complexity == Complexity.HIGH
                else ExecutionMode.HYBRID_PATH
            )

        # Default: route by complexity
        if classification.complexity == Complexity.LOW:
            return ExecutionMode.FAST_PATH
        if classification.complexity == Complexity.HIGH:
            return ExecutionMode.DEEP_PATH
        return ExecutionMode.HYBRID_PATH

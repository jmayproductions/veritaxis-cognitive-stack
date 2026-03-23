"""
SEIS — Self-Evolving Intelligence System
=========================================

The intelligence layer that improves all other layers.

learn → adapt → validate → upgrade → repeat

Architecture:
─────────────────────────────────────────────────────────────────
  PEE   Performance Evaluation Engine    Score every system component
  FIS   Feedback Ingestion System        Collect real-world outcomes
  ALE   Adaptive Learning Engine         Adjust weights & parameters
  SOE   Strategy Optimization Engine     Find better ways to operate
  MMTS  Model Mutation & Testing System  Create & test variants
  VSL   Validation & Safety Layer        Gate against drift/overfitting
  UDE   Upgrade Deployment Engine        Ship validated improvements
  SES   System Evolution Score           Track intelligence growth
─────────────────────────────────────────────────────────────────

Agent Swarm:
  PerformanceAgent  → PEE: track system metrics
  FeedbackAgent     → FIS: collect real-world outcomes
  LearningAgent     → ALE: adjust models
  MutationAgent     → MMTS (create): generate variants
  TestAgent         → MMTS (test): run simulations
  ValidationAgent   → VSL: enforce truth + safety
  DeploymentAgent   → UDE: ship upgrades
  EvolutionAgent    → SES: track long-term growth

Integration:
  Inputs from: CISS, CDES, MRSS (performance signals)
  Outputs to:  Orchestrator, all lower layers (parameter updates)

Usage:
    >>> from layer_4_evolution.seis import SEISSystem
    >>> s = SEISSystem.load()
    >>> report = s.report()
    >>> print(report.evolution_score.current_ses)
    >>> agents = s.run_agents()
"""

from .models import (
    SEISRegistry, SEISReport, SystemMetrics, FeedbackSignal,
    LearningAdjustment, StrategyOptimization, ModelMutation,
    ValidationResult, UpgradeRecord, EvolutionCycle, EvolutionScore,
    PerformanceTier, FeedbackType, MutationType, ValidationStatus,
    UpgradeStatus, EvolutionCycleStatus,
)
from .data_loader import populate_seis_registry
from .scoring_engine import SEISEngine


class SEISSystem:
    """
    Public facade for the Self-Evolving Intelligence System.

    Example:
        >>> system = SEISSystem.load()
        >>> report = system.report()
        >>> print(report.system_health_assessment)
        >>> agents = system.run_agents()
    """

    def __init__(self, registry: SEISRegistry):
        self.registry = registry
        self._engine = SEISEngine(registry)
        self._report: SEISReport | None = None

    @classmethod
    def load(cls) -> "SEISSystem":
        """Load SEIS with fully populated baseline registry."""
        registry = populate_seis_registry()
        return cls(registry)

    def report(self) -> SEISReport:
        """Generate (and cache) the full SEIS report."""
        if self._report is None:
            self._report = self._engine.generate_report()
        return self._report

    def performance_metrics(self) -> SystemMetrics:
        """Return current system performance metrics."""
        return self._engine.evaluate_performance()

    def evolution_score(self) -> EvolutionScore:
        """Return current System Evolution Score."""
        return self._engine.compute_evolution_score()

    def adaptation_velocity(self) -> float:
        """Return SES points gained per cycle."""
        return self._engine.compute_adaptation_velocity()

    def mutation_hit_rate(self) -> float:
        """Return fraction of mutations that produced improvements."""
        return self._engine.compute_mutation_hit_rate()

    def safety_score(self) -> float:
        """Return VSL safety score (0–100)."""
        return self._engine.compute_safety_score()

    def cumulative_performance_gain(self) -> float:
        """Return total % performance gain from deployed upgrades."""
        return self._engine.compute_cumulative_performance_gain()

    def run_agents(self) -> dict:
        """
        Run all 8 SEIS agents and return consolidated output.

        Returns:
            dict mapping agent name → agent output dict.
        """
        from .agents import (
            performance_agent, feedback_agent, learning_agent,
            mutation_agent, test_agent, validation_agent,
            deployment_agent, evolution_agent,
        )
        return {
            "performance":  performance_agent.run(self.registry),
            "feedback":     feedback_agent.run(self.registry),
            "learning":     learning_agent.run(self.registry),
            "mutation":     mutation_agent.run(self.registry),
            "test":         test_agent.run(self.registry),
            "validation":   validation_agent.run(self.registry),
            "deployment":   deployment_agent.run(self.registry),
            "evolution":    evolution_agent.run(self.registry),
        }


__all__ = [
    "SEISSystem",
    "SEISRegistry",
    "SEISReport",
    "SEISEngine",
    "SystemMetrics",
    "FeedbackSignal",
    "LearningAdjustment",
    "StrategyOptimization",
    "ModelMutation",
    "ValidationResult",
    "UpgradeRecord",
    "EvolutionCycle",
    "EvolutionScore",
    "PerformanceTier",
    "FeedbackType",
    "MutationType",
    "ValidationStatus",
    "UpgradeStatus",
    "EvolutionCycleStatus",
]

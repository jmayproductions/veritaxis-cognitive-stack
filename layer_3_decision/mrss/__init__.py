"""
MRSS — Meta-Reality Simulation System
======================================

The final integration layer of the Veritaxis intelligence stack.
Turns everything known into probabilistic futures.

"A flight simulator for reality."

Architecture:
──────────────────────────────────────────────────────────────────
  WSC   World State Constructor    Build t=0 reality snapshot
  SE    Simulation Engine          Run forward timelines
  SG    Scenario Generator         Create alternative futures
  OPM   Outcome Probability Model  Score likelihood of each
  TSE   Trigger Sensitivity Engine Find small-change leverage points
  DMS   Divergence Mapping System  Map where futures split
  RST   Reality Stress Test        Test system limits
  INS   Insight Engine             Extract actionable intelligence
──────────────────────────────────────────────────────────────────

Agent Swarm:
  WorldBuilderAgent     → Constructs simulation starting state
  SimulationAgent       → Runs forward Monte Carlo timelines
  ScenarioAgent         → Generates alternative realities
  ProbabilityAgent      → Calibrates outcome probabilities
  TriggerAgent          → Finds leverage points
  DivergenceAgent       → Maps where futures branch
  StressTestAgent       → Tests system limits + resilience
  InsightAgent          → Extracts meaning from simulations

Integration:
  Inputs from: CISS, CDES, RFPWS, CMES, CIBFS, DCDS, AIDDS, IPMSIS
  Outputs to:  Decision layer, Orchestrator, Dashboard

Usage:
    >>> from layer_3_decision.mrss import MRSSSystem
    >>> s = MRSSSystem.load()
    >>> report = s.report()
    >>> print(report.baseline_scenario.label)
    >>> agents = s.run_agents()

Ethics:
    MRSS simulates futures to inform — never to manipulate.
    All outputs are probabilistic, uncertainty-tagged, and auditable.
    No coercive targeting. No adversarial use.
"""

from .models import (
    MRSSRegistry, MRSSReport, WorldStateSnapshot,
    Scenario, TriggerPoint, DivergencePoint, StressTestResult,
    SimulationInsight, ScenarioType, OutcomeType, ConfidenceLevel, TriggerType,
)
from .data_loader import populate_mrss_registry
from .scoring_engine import MRSSEngine


class MRSSSystem:
    """
    Public facade for the Meta-Reality Simulation System.

    Example:
        >>> system = MRSSSystem.load()
        >>> report = system.report()
        >>> print(report.baseline_scenario.label)
        >>> agents = system.run_agents()
    """

    def __init__(self, registry: MRSSRegistry):
        self.registry = registry
        self._engine = MRSSEngine(registry)
        self._report: MRSSReport | None = None

    @classmethod
    def load(cls) -> "MRSSSystem":
        """Load MRSS with fully populated baseline registry."""
        registry = populate_mrss_registry()
        return cls(registry)

    def report(self) -> MRSSReport:
        """Generate (and cache) the full MRSS report."""
        if self._report is None:
            self._report = self._engine.generate_report()
        return self._report

    def world_state(self) -> WorldStateSnapshot:
        """Return current world state snapshot."""
        return self.registry.current_world_state

    def scenarios(self) -> list[Scenario]:
        """Return all scenarios ranked by probability."""
        return self.report().scenarios

    def top_triggers(self) -> list[TriggerPoint]:
        """Return top leverage point triggers."""
        return self.report().top_triggers

    def run_simulation(self, months: int = 24) -> list[dict]:
        """Run analytical forward simulation."""
        return self._engine.simulate_forward(months=months)

    def sensitivity_analysis(self) -> dict:
        """Return full trigger sensitivity analysis."""
        return self._engine.compute_sensitivity_analysis()

    def divergence_timeline(self) -> list[dict]:
        """Return ordered divergence map timeline."""
        return self._engine.compute_divergence_timeline()

    def resilience_summary(self) -> dict:
        """Return system resilience scores from stress tests."""
        return self._engine.compute_system_resilience()

    def run_agents(self) -> dict:
        """
        Run all 8 MRSS agents and return consolidated output.

        Returns:
            dict mapping agent name → agent output dict.
        """
        from .agents import (
            world_builder_agent, simulation_agent, scenario_agent,
            probability_agent, trigger_agent, divergence_agent,
            stress_test_agent, insight_agent,
        )

        return {
            "world_builder":  world_builder_agent.run(self.registry),
            "simulation":     simulation_agent.run(self.registry),
            "scenario":       scenario_agent.run(self.registry),
            "probability":    probability_agent.run(self.registry),
            "trigger":        trigger_agent.run(self.registry),
            "divergence":     divergence_agent.run(self.registry),
            "stress_test":    stress_test_agent.run(self.registry),
            "insight":        insight_agent.run(self.registry),
        }


__all__ = [
    "MRSSSystem",
    "MRSSRegistry",
    "MRSSReport",
    "MRSSEngine",
    "WorldStateSnapshot",
    "Scenario",
    "TriggerPoint",
    "DivergencePoint",
    "StressTestResult",
    "SimulationInsight",
    "ScenarioType",
    "OutcomeType",
    "ConfidenceLevel",
    "TriggerType",
]

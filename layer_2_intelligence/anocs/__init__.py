"""ANOCS — Autonomous Narrative Orchestration & Control System (stack position 20).

The final autonomous intelligence layer that transforms Veritaxis from active defense
into a fully self-optimizing, closed-loop cognitive intelligence engine (ACIE).
"""
from typing import Any, Dict, List
from .models import ANOCSRegistry, OperationMode, CampaignType
from .data_loader import populate_anocs_registry
from .scoring_engine import ANOCSEngine
from .agents import (
    OrchestratorAgent, StrategyOptimizerAgent, ExecutionAgent,
    FeedbackAgent, LearningAgent, RiskGovernorAgent, SimulationAgent,
)


class ANOCSSystem:
    """Autonomous Narrative Orchestration & Control System facade."""

    def __init__(self, registry: ANOCSRegistry, engine: ANOCSEngine):
        self.registry = registry
        self.engine   = engine
        self._agents  = {
            "orchestrator":        OrchestratorAgent(engine),
            "strategy_optimizer":  StrategyOptimizerAgent(engine),
            "execution":           ExecutionAgent(engine),
            "feedback":            FeedbackAgent(engine),
            "learning":            LearningAgent(engine),
            "risk_governor":       RiskGovernorAgent(engine),
            "simulation":          SimulationAgent(engine),
        }

    @classmethod
    def load(cls) -> "ANOCSSystem":
        """Load ANOCS with fully populated registry."""
        registry = ANOCSRegistry()
        populate_anocs_registry(registry)
        engine = ANOCSEngine(registry)
        return cls(registry, engine)

    def report(self) -> Dict[str, Any]:
        """Generate comprehensive ANOCS report."""
        return self.engine.generate_anocs_report()

    def agents(self) -> Dict[str, Any]:
        """Get all meta-agent analyses."""
        return {name: agent.analyze() for name, agent in self._agents.items()}

    def run_agents(self) -> Dict[str, Any]:
        """Run all meta-agents and return combined analysis with summary."""
        agent_results = self.agents()

        autonomous   = self.engine.autonomous_operations()
        total_dom    = self.engine.total_dominance_operations()
        high_perf    = self.engine.high_performance_operations()
        crisis_ops   = self.engine.crisis_mode_operations()

        agent_results["summary"] = {
            "total_operations":           len(self.registry.operations),
            "autonomous_operations":      autonomous,
            "total_dominance_operations": total_dom,
            "high_performance_operations": high_perf,
            "crisis_operations":          crisis_ops,
            "autonomous_count":           len(autonomous),
            "system_status":              "AUTONOMOUS" if autonomous else "SUPERVISED",
            "apex_operation":             self.engine.rank_by_sse()[0][0],
            "fastest_response":           self.engine.rank_by_arl()[0][0],
            "best_learner":               self.engine.rank_by_slr()[0][0],
        }

        return agent_results

    def by_operation_mode(self, mode: str) -> List[str]:
        """Get operation IDs filtered by OperationMode value string."""
        try:
            target = OperationMode(mode)
            return [oid for oid, op in self.registry.operations.items()
                    if op.operation_mode == target]
        except ValueError:
            return []

    def by_campaign_type(self, campaign_type: str) -> List[str]:
        """Get operation IDs filtered by CampaignType value string."""
        try:
            target = CampaignType(campaign_type)
            return [oid for oid, op in self.registry.operations.items()
                    if op.campaign_type == target]
        except ValueError:
            return []

    def veritaxis_entry(self) -> Dict[str, Any]:
        """Return stack integration metadata for the Veritaxis system."""
        return self.engine.veritaxis_entry()

"""CNDS — Countermeasure & Narrative Defense System (stack position 19)."""
from typing import Any, Dict, List
from .models import CNDSRegistry
from .data_loader import populate_cnds_registry
from .scoring_engine import CNDSEngine
from .agents import (
    ThreatDetectionAgent, StrategyAgent, TruthAgent, NarrativeGeneratorAgent,
    DistributionAgent, ImpactAgent, ResilienceAgent
)


class CNDSSystem:
    """Countermeasure & Narrative Defense System facade."""
    
    def __init__(self, registry: CNDSRegistry, engine: CNDSEngine):
        self.registry = registry
        self.engine = engine
        self._agents = {
            "threat_detection": ThreatDetectionAgent(engine),
            "strategy": StrategyAgent(engine),
            "truth": TruthAgent(engine),
            "narrative_generator": NarrativeGeneratorAgent(engine),
            "distribution": DistributionAgent(engine),
            "impact": ImpactAgent(engine),
            "resilience": ResilienceAgent(engine),
        }
    
    @classmethod
    def load(cls) -> "CNDSSystem":
        """Load CNDS with populated registry."""
        registry = CNDSRegistry()
        populate_cnds_registry(registry)
        engine = CNDSEngine(registry)
        return cls(registry, engine)
    
    def report(self) -> Dict[str, Any]:
        """Generate comprehensive CNDS report."""
        return self.engine.generate_cnds_report()
    
    def agents(self) -> Dict[str, Any]:
        """Get all agent analyses."""
        return {name: agent.analyze() for name, agent in self._agents.items()}
    
    def run_agents(self) -> Dict[str, Any]:
        """Run all agents and return combined analysis."""
        agent_results = self.agents()
        
        # Add summary analysis
        crisis_scenarios = self.engine.crisis_scenarios()
        defense_gaps = self.engine.defense_gap_scenarios()
        
        agent_results["summary"] = {
            "total_scenarios": len(self.registry.scenarios),
            "crisis_scenarios": crisis_scenarios,
            "defense_gap_scenarios": defense_gaps,
            "crisis_count": len(crisis_scenarios),
            "defense_gap_count": len(defense_gaps),
            "system_status": "CRITICAL" if crisis_scenarios else "OPERATIONAL",
            "primary_threats": self.engine.rank_by_nts()[:3],
            "most_effective_defenses": self.engine.rank_by_cnes()[:3],
        }
        
        return agent_results
    
    def by_scenario_type(self, scenario_type: str) -> List[str]:
        """Get scenarios by type."""
        from .models import ScenarioType
        try:
            target_type = ScenarioType(scenario_type)
            return [sid for sid, scenario in self.registry.scenarios.items() 
                   if scenario.scenario_type == target_type]
        except ValueError:
            return []
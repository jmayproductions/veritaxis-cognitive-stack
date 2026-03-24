# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Policy Simulator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy simulation engine.

Simulate policy effects before deployment.
"""

import random
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ScenarioType(Enum):
    """Types of policy scenarios."""
    NORMAL_OPERATION = "normal_operation"
    EDGE_CASE = "edge_case"
    CONFLICT = "conflict"
    OVERRIDE = "override"
    EMERGENCY = "emergency"
    ADVERSARIAL = "adversarial"


class ImpactLevel(Enum):
    """Impact levels."""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class PolicyScenario:
    """Policy simulation scenario."""
    id: str
    name: str
    scenario_type: ScenarioType
    policy_ids: List[str]
    inputs: Dict[str, Any]
    expected_outcome: str
    constraints: List[str] = field(default_factory=list)


@dataclass
class SimulationResult:
    """Result of policy simulation."""
    scenario_id: str
    success: bool
    outcome: str
    impact: ImpactLevel
    policy_decisions: List[Dict[str, Any]]
    conflicts: List[Dict[str, Any]]
    duration_ms: float
    timestamp: datetime = field(default_factory=datetime.now)


class PolicySimulator:
    """
    Policy simulation engine.
    
    Simulates policy effects and interactions.
    """
    
    def __init__(self):
        self._scenarios: Dict[str, PolicyScenario] = {}
        self._results: List[SimulationResult] = []
        self._policies: Dict[str, Dict[str, Any]] = {}
        
        # Initialize default scenarios
        self._init_default_scenarios()
        
        # Statistics
        self._stats = {
            "simulations_run": 0,
            "successful": 0,
            "conflicts_detected": 0,
        }
    
    def _init_default_scenarios(self) -> None:
        """Initialize default simulation scenarios."""
        defaults = [
            PolicyScenario(
                id="normal_data_access",
                name="Normal Data Access",
                scenario_type=ScenarioType.NORMAL_OPERATION,
                policy_ids=["data_access", "privacy"],
                inputs={"user": "standard_user", "data_type": "public"},
                expected_outcome="allow",
            ),
            PolicyScenario(
                id="restricted_access_attempt",
                name="Restricted Access Attempt",
                scenario_type=ScenarioType.EDGE_CASE,
                policy_ids=["data_access", "security"],
                inputs={"user": "external_user", "data_type": "confidential"},
                expected_outcome="deny",
            ),
            PolicyScenario(
                id="policy_conflict",
                name="Policy Conflict",
                scenario_type=ScenarioType.CONFLICT,
                policy_ids=["performance", "safety"],
                inputs={"optimize": True, "safety_margin": "reduced"},
                expected_outcome="safety_wins",
            ),
            PolicyScenario(
                id="emergency_override",
                name="Emergency Override",
                scenario_type=ScenarioType.EMERGENCY,
                policy_ids=["standard_ops", "emergency"],
                inputs={"emergency": True, "severity": "critical"},
                expected_outcome="emergency_policy_active",
            ),
        ]
        
        for scenario in defaults:
            self._scenarios[scenario.id] = scenario
    
    def register_policy(
        self,
        policy_id: str,
        rules: List[Dict[str, Any]],
        priority: int = 0,
    ) -> None:
        """Register policy for simulation."""
        self._policies[policy_id] = {
            "rules": rules,
            "priority": priority,
        }
    
    def add_scenario(self, scenario: PolicyScenario) -> None:
        """Add simulation scenario."""
        self._scenarios[scenario.id] = scenario
    
    def simulate(
        self,
        scenario_id: str,
        additional_inputs: Optional[Dict[str, Any]] = None,
    ) -> SimulationResult:
        """Run policy simulation."""
        import time
        start_time = time.time()
        
        if scenario_id not in self._scenarios:
            return SimulationResult(
                scenario_id=scenario_id,
                success=False,
                outcome="scenario_not_found",
                impact=ImpactLevel.NONE,
                policy_decisions=[],
                conflicts=[],
                duration_ms=0,
            )
        
        scenario = self._scenarios[scenario_id]
        inputs = {**scenario.inputs, **(additional_inputs or {})}
        
        # Evaluate policies
        decisions = []
        conflicts = []
        
        for policy_id in scenario.policy_ids:
            if policy_id in self._policies:
                policy = self._policies[policy_id]
                decision = self._evaluate_policy(policy, inputs)
                decisions.append({
                    "policy_id": policy_id,
                    "decision": decision["outcome"],
                    "priority": policy["priority"],
                })
        
        # Check for conflicts
        outcomes = [d["decision"] for d in decisions]
        if "allow" in outcomes and "deny" in outcomes:
            conflicts.append({
                "type": "allow_deny_conflict",
                "policies": [d["policy_id"] for d in decisions],
                "resolution": "highest_priority_wins",
            })
            self._stats["conflicts_detected"] += 1
        
        # Determine final outcome
        if conflicts:
            # Use highest priority
            sorted_decisions = sorted(decisions, key=lambda d: d["priority"], reverse=True)
            final_outcome = sorted_decisions[0]["decision"] if sorted_decisions else "unknown"
        else:
            final_outcome = outcomes[0] if outcomes else "no_policy"
        
        # Check against expected
        success = final_outcome == scenario.expected_outcome or scenario.expected_outcome == "*"
        
        duration_ms = (time.time() - start_time) * 1000
        
        result = SimulationResult(
            scenario_id=scenario_id,
            success=success,
            outcome=final_outcome,
            impact=self._assess_impact(scenario, final_outcome),
            policy_decisions=decisions,
            conflicts=conflicts,
            duration_ms=duration_ms,
        )
        
        self._results.append(result)
        self._stats["simulations_run"] += 1
        
        if success:
            self._stats["successful"] += 1
        
        return result
    
    def _evaluate_policy(
        self,
        policy: Dict[str, Any],
        inputs: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Evaluate single policy."""
        for rule in policy["rules"]:
            condition = rule.get("condition", {})
            matches = all(
                inputs.get(k) == v for k, v in condition.items()
            )
            if matches:
                return {"outcome": rule.get("outcome", "allow")}
        
        return {"outcome": "default_deny"}
    
    def _assess_impact(
        self,
        scenario: PolicyScenario,
        outcome: str,
    ) -> ImpactLevel:
        """Assess impact of policy outcome."""
        if scenario.scenario_type == ScenarioType.EMERGENCY:
            return ImpactLevel.CRITICAL
        elif scenario.scenario_type == ScenarioType.ADVERSARIAL:
            return ImpactLevel.HIGH
        elif outcome != scenario.expected_outcome:
            return ImpactLevel.MEDIUM
        else:
            return ImpactLevel.LOW
    
    def run_batch(
        self,
        scenario_ids: Optional[List[str]] = None,
    ) -> List[SimulationResult]:
        """Run batch of simulations."""
        if scenario_ids is None:
            scenario_ids = list(self._scenarios.keys())
        
        return [self.simulate(sid) for sid in scenario_ids]
    
    def generate_scenario(
        self,
        scenario_type: ScenarioType,
        policy_ids: List[str],
    ) -> PolicyScenario:
        """Generate random scenario."""
        scenario = PolicyScenario(
            id=f"gen_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            name=f"Generated {scenario_type.value}",
            scenario_type=scenario_type,
            policy_ids=policy_ids,
            inputs=self._generate_random_inputs(scenario_type),
            expected_outcome="*",  # Unknown
        )
        
        self._scenarios[scenario.id] = scenario
        return scenario
    
    def _generate_random_inputs(
        self,
        scenario_type: ScenarioType,
    ) -> Dict[str, Any]:
        """Generate random inputs for scenario."""
        base_inputs = {
            "timestamp": datetime.now().isoformat(),
            "scenario_type": scenario_type.value,
        }
        
        if scenario_type == ScenarioType.NORMAL_OPERATION:
            base_inputs["user_type"] = "standard"
            base_inputs["risk_level"] = "low"
        elif scenario_type == ScenarioType.EDGE_CASE:
            base_inputs["user_type"] = random.choice(["unknown", "external", "system"])
            base_inputs["risk_level"] = "medium"
        elif scenario_type == ScenarioType.ADVERSARIAL:
            base_inputs["user_type"] = "attacker"
            base_inputs["risk_level"] = "high"
        
        return base_inputs
    
    def get_results(
        self,
        scenario_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[SimulationResult]:
        """Get simulation results."""
        results = self._results
        
        if scenario_id:
            results = [r for r in results if r.scenario_id == scenario_id]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulator statistics."""
        return {
            **self._stats,
            "scenarios": len(self._scenarios),
            "policies": len(self._policies),
            "success_rate": (
                self._stats["successful"] / self._stats["simulations_run"]
                if self._stats["simulations_run"] > 0
                else 0
            ),
        }

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Crisis Simulator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Crisis simulation engine.

Simulate governance crisis scenarios.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional


class CrisisType(Enum):
    """Types of governance crises."""
    DATA_BREACH = "data_breach"
    AI_MALFUNCTION = "ai_malfunction"
    ETHICS_SCANDAL = "ethics_scandal"
    REGULATORY_ACTION = "regulatory_action"
    PUBLIC_BACKLASH = "public_backlash"
    SYSTEM_FAILURE = "system_failure"
    ADVERSARIAL_ATTACK = "adversarial_attack"


class CriticallityLevel(Enum):
    """Crisis criticality levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    CATASTROPHIC = "catastrophic"


@dataclass
class CrisisScenario:
    """Crisis simulation scenario."""
    id: str
    name: str
    crisis_type: CrisisType
    criticality: CriticallityLevel
    triggers: List[str]
    affected_systems: List[str]
    stakeholders: List[str]
    timeline_hours: int


@dataclass
class CrisisResponse:
    """Crisis response record."""
    scenario_id: str
    actions_taken: List[Dict[str, Any]]
    escalations: List[str]
    communications: List[Dict[str, Any]]
    resolution_time_hours: float
    effectiveness: float
    lessons_learned: List[str]


class CrisisSimulator:
    """
    Crisis simulation engine.
    
    Tests governance crisis response.
    """
    
    def __init__(self):
        self._scenarios: Dict[str, CrisisScenario] = {}
        self._responses: List[CrisisResponse] = []
        self._playbooks: Dict[CrisisType, Dict[str, Any]] = {}
        
        # Initialize defaults
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "simulations_run": 0,
            "avg_resolution_hours": 0,
            "by_type": {},
        }
    
    def _init_defaults(self) -> None:
        """Initialize default crisis scenarios and playbooks."""
        # Crisis playbooks
        self._playbooks = {
            CrisisType.DATA_BREACH: {
                "immediate_actions": [
                    "Contain breach",
                    "Identify scope",
                    "Preserve evidence",
                ],
                "escalation_path": ["security_lead", "ciso", "ceo", "board"],
                "notification_required": True,
                "notification_deadline_hours": 72,
            },
            CrisisType.AI_MALFUNCTION: {
                "immediate_actions": [
                    "Disable affected system",
                    "Switch to fallback",
                    "Root cause analysis",
                ],
                "escalation_path": ["ml_lead", "cto", "ceo"],
                "notification_required": False,
            },
            CrisisType.ETHICS_SCANDAL: {
                "immediate_actions": [
                    "Gather facts",
                    "Pause affected operations",
                    "Prepare statement",
                ],
                "escalation_path": ["ethics_officer", "legal", "ceo", "board"],
                "notification_required": True,
            },
            CrisisType.REGULATORY_ACTION: {
                "immediate_actions": [
                    "Review notice",
                    "Assemble response team",
                    "Document compliance status",
                ],
                "escalation_path": ["compliance_officer", "legal", "ceo"],
                "notification_required": True,
            },
        }
        
        # Default scenarios
        defaults = [
            CrisisScenario(
                id="major_data_breach",
                name="Major Data Breach",
                crisis_type=CrisisType.DATA_BREACH,
                criticality=CriticallityLevel.CRITICAL,
                triggers=["unauthorized_access", "data_exfiltration"],
                affected_systems=["user_database", "ai_training_data"],
                stakeholders=["users", "regulators", "board"],
                timeline_hours=72,
            ),
            CrisisScenario(
                id="ai_bias_discovery",
                name="AI Bias Discovery",
                crisis_type=CrisisType.ETHICS_SCANDAL,
                criticality=CriticallityLevel.HIGH,
                triggers=["external_audit", "user_complaint"],
                affected_systems=["recommendation_engine"],
                stakeholders=["affected_groups", "regulators", "media"],
                timeline_hours=168,
            ),
            CrisisScenario(
                id="regulatory_investigation",
                name="Regulatory Investigation",
                crisis_type=CrisisType.REGULATORY_ACTION,
                criticality=CriticallityLevel.HIGH,
                triggers=["regulatory_inquiry", "subpoena"],
                affected_systems=["all_ai_systems"],
                stakeholders=["regulators", "legal", "board"],
                timeline_hours=720,
            ),
        ]
        
        for scenario in defaults:
            self._scenarios[scenario.id] = scenario
    
    def add_scenario(self, scenario: CrisisScenario) -> None:
        """Add crisis scenario."""
        self._scenarios[scenario.id] = scenario
    
    def simulate(
        self,
        scenario_id: str,
        response_actions: Optional[List[str]] = None,
    ) -> Optional[CrisisResponse]:
        """Simulate crisis response."""
        if scenario_id not in self._scenarios:
            return None
        
        scenario = self._scenarios[scenario_id]
        playbook = self._playbooks.get(scenario.crisis_type, {})
        
        self._stats["simulations_run"] += 1
        
        type_key = scenario.crisis_type.value
        self._stats["by_type"][type_key] = self._stats["by_type"].get(type_key, 0) + 1
        
        # Evaluate response
        actions = response_actions or playbook.get("immediate_actions", [])
        
        evaluation = self._evaluate_response(scenario, actions, playbook)
        
        response = CrisisResponse(
            scenario_id=scenario_id,
            actions_taken=[{"action": a, "effective": True} for a in actions],
            escalations=playbook.get("escalation_path", []),
            communications=self._generate_communications(scenario, playbook),
            resolution_time_hours=evaluation["resolution_hours"],
            effectiveness=evaluation["effectiveness"],
            lessons_learned=evaluation["lessons"],
        )
        
        self._responses.append(response)
        self._update_avg_resolution(response.resolution_time_hours)
        
        return response
    
    def _evaluate_response(
        self,
        scenario: CrisisScenario,
        actions: List[str],
        playbook: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Evaluate crisis response effectiveness."""
        recommended = playbook.get("immediate_actions", [])
        
        # Check action coverage
        coverage = len([a for a in recommended if a in actions]) / max(len(recommended), 1)
        
        # Base resolution time on criticality
        base_hours = {
            CriticallityLevel.LOW: 4,
            CriticallityLevel.MEDIUM: 12,
            CriticallityLevel.HIGH: 24,
            CriticallityLevel.CRITICAL: 48,
            CriticallityLevel.CATASTROPHIC: 168,
        }
        
        resolution = base_hours.get(scenario.criticality, 24)
        
        # Better actions = faster resolution
        resolution = resolution * (2 - coverage)
        
        # Generate lessons
        lessons = []
        if coverage < 1.0:
            lessons.append("Not all recommended actions were taken")
        if scenario.criticality in (CriticallityLevel.CRITICAL, CriticallityLevel.CATASTROPHIC):
            lessons.append("High-criticality events require executive involvement")
        if playbook.get("notification_required"):
            lessons.append("Ensure notification deadlines are met")
        
        return {
            "effectiveness": coverage,
            "resolution_hours": resolution,
            "lessons": lessons,
        }
    
    def _generate_communications(
        self,
        scenario: CrisisScenario,
        playbook: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Generate required communications."""
        comms = []
        
        for stakeholder in scenario.stakeholders:
            comms.append({
                "recipient": stakeholder,
                "type": "notification",
                "urgency": scenario.criticality.value,
                "deadline_hours": playbook.get("notification_deadline_hours", 24),
            })
        
        return comms
    
    def _update_avg_resolution(self, hours: float) -> None:
        """Update average resolution time."""
        total = self._stats["simulations_run"]
        current_avg = self._stats["avg_resolution_hours"]
        
        self._stats["avg_resolution_hours"] = (
            (current_avg * (total - 1) + hours) / total
        )
    
    def run_drill(
        self,
        scenario_id: str,
        team_responses: Dict[str, List[str]],
    ) -> Dict[str, Any]:
        """Run crisis drill with team responses."""
        if scenario_id not in self._scenarios:
            return {"error": "Scenario not found"}
        
        scenario = self._scenarios[scenario_id]
        
        results = {
            "scenario": scenario.name,
            "team_evaluations": {},
            "overall_score": 0.0,
        }
        
        for team, actions in team_responses.items():
            playbook = self._playbooks.get(scenario.crisis_type, {})
            evaluation = self._evaluate_response(scenario, actions, playbook)
            
            results["team_evaluations"][team] = {
                "actions": actions,
                "effectiveness": evaluation["effectiveness"],
            }
        
        # Overall score
        if results["team_evaluations"]:
            results["overall_score"] = sum(
                e["effectiveness"] for e in results["team_evaluations"].values()
            ) / len(results["team_evaluations"])
        
        return results
    
    def get_playbook(self, crisis_type: CrisisType) -> Optional[Dict[str, Any]]:
        """Get crisis playbook."""
        return self._playbooks.get(crisis_type)
    
    def update_playbook(
        self,
        crisis_type: CrisisType,
        updates: Dict[str, Any],
    ) -> None:
        """Update crisis playbook."""
        if crisis_type in self._playbooks:
            self._playbooks[crisis_type].update(updates)
        else:
            self._playbooks[crisis_type] = updates
    
    def get_responses(
        self,
        scenario_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[CrisisResponse]:
        """Get crisis responses."""
        responses = self._responses
        
        if scenario_id:
            responses = [r for r in responses if r.scenario_id == scenario_id]
        
        return responses[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get crisis simulator statistics."""
        return {
            **self._stats,
            "scenarios": len(self._scenarios),
            "playbooks": len(self._playbooks),
        }

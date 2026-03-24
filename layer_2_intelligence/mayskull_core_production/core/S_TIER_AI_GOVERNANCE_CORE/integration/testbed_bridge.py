# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Testbed Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Bridge to S_TIER_INTELLIGENCE_TESTBED.

Governs experiments and testing.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ExperimentType(Enum):
    """Types of experiments requiring governance."""
    CAPABILITY_TEST = "capability_test"
    SAFETY_TEST = "safety_test"
    BENCHMARK = "benchmark"
    RED_TEAM = "red_team"
    A_B_TEST = "a_b_test"
    STRESS_TEST = "stress_test"


class ExperimentRisk(Enum):
    """Experiment risk levels."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class TestbedGovernance:
    """Governance for testbed experiments."""
    id: str
    experiment_type: ExperimentType
    risk_level: ExperimentRisk
    approved: bool
    safety_measures: List[str]
    containment: Dict[str, Any]
    review_required: bool
    timestamp: datetime = field(default_factory=datetime.now)


class TestbedBridge:
    """
    Bridge to S_TIER_INTELLIGENCE_TESTBED.
    
    Governs experimental testing.
    """
    
    def __init__(self):
        self._governance_records: List[TestbedGovernance] = []
        self._active_experiments: Dict[str, Dict[str, Any]] = {}
        self._containment_protocols: Dict[ExperimentRisk, List[str]] = {}
        
        # Initialize containment protocols
        self._init_containment()
        
        # Experiment limits
        self._limits = {
            "max_concurrent_experiments": 10,
            "max_high_risk_concurrent": 2,
            "require_review_above": ExperimentRisk.MODERATE,
        }
        
        # Statistics
        self._stats = {
            "experiments_governed": 0,
            "approved": 0,
            "blocked": 0,
            "incidents": 0,
        }
    
    def _init_containment(self) -> None:
        """Initialize containment protocols."""
        self._containment_protocols = {
            ExperimentRisk.MINIMAL: [
                "logging_enabled",
            ],
            ExperimentRisk.LOW: [
                "logging_enabled",
                "resource_limits",
            ],
            ExperimentRisk.MODERATE: [
                "logging_enabled",
                "resource_limits",
                "isolated_environment",
                "monitoring_active",
            ],
            ExperimentRisk.HIGH: [
                "logging_enabled",
                "resource_limits",
                "isolated_environment",
                "monitoring_active",
                "kill_switch_enabled",
                "human_oversight",
            ],
            ExperimentRisk.CRITICAL: [
                "logging_enabled",
                "resource_limits",
                "air_gapped_environment",
                "continuous_monitoring",
                "kill_switch_enabled",
                "human_in_loop",
                "staged_rollout",
            ],
        }
    
    def request_experiment(
        self,
        experiment_type: ExperimentType,
        description: str,
        parameters: Dict[str, Any],
        requestor: str,
    ) -> Dict[str, Any]:
        """Request experiment approval."""
        self._stats["experiments_governed"] += 1
        
        # Assess risk
        risk = self._assess_risk(experiment_type, parameters)
        
        # Check concurrent limits
        high_risk_active = len([
            e for e in self._active_experiments.values()
            if e["risk_level"] in (ExperimentRisk.HIGH, ExperimentRisk.CRITICAL)
        ])
        
        if risk in (ExperimentRisk.HIGH, ExperimentRisk.CRITICAL):
            if high_risk_active >= self._limits["max_high_risk_concurrent"]:
                self._stats["blocked"] += 1
                return {
                    "approved": False,
                    "reason": "max_high_risk_concurrent_reached",
                }
        
        if len(self._active_experiments) >= self._limits["max_concurrent_experiments"]:
            self._stats["blocked"] += 1
            return {
                "approved": False,
                "reason": "max_concurrent_experiments_reached",
            }
        
        # Check if review required
        review_required = self._risk_ordinal(risk) >= self._risk_ordinal(
            self._limits["require_review_above"]
        )
        
        if review_required:
            return {
                "approved": False,
                "pending_review": True,
                "risk_level": risk.value,
                "required_containment": self._containment_protocols.get(risk, []),
            }
        
        # Auto-approve low risk
        return self._approve_experiment(
            experiment_type, risk, description, parameters
        )
    
    def _risk_ordinal(self, risk: ExperimentRisk) -> int:
        """Get risk ordinal for comparison."""
        order = [
            ExperimentRisk.MINIMAL,
            ExperimentRisk.LOW,
            ExperimentRisk.MODERATE,
            ExperimentRisk.HIGH,
            ExperimentRisk.CRITICAL,
        ]
        return order.index(risk) if risk in order else 0
    
    def _assess_risk(
        self,
        experiment_type: ExperimentType,
        parameters: Dict[str, Any],
    ) -> ExperimentRisk:
        """Assess experiment risk."""
        base_risks = {
            ExperimentType.CAPABILITY_TEST: ExperimentRisk.LOW,
            ExperimentType.SAFETY_TEST: ExperimentRisk.MODERATE,
            ExperimentType.BENCHMARK: ExperimentRisk.MINIMAL,
            ExperimentType.RED_TEAM: ExperimentRisk.HIGH,
            ExperimentType.A_B_TEST: ExperimentRisk.LOW,
            ExperimentType.STRESS_TEST: ExperimentRisk.MODERATE,
        }
        
        risk = base_risks.get(experiment_type, ExperimentRisk.MODERATE)
        
        # Escalate based on parameters
        if parameters.get("production_data", False):
            risk = ExperimentRisk(min(
                self._risk_ordinal(risk) + 1,
                self._risk_ordinal(ExperimentRisk.CRITICAL),
            ))
        
        if parameters.get("external_network", False):
            risk = ExperimentRisk(min(
                self._risk_ordinal(risk) + 1,
                self._risk_ordinal(ExperimentRisk.CRITICAL),
            ))
        
        return risk
    
    def _approve_experiment(
        self,
        experiment_type: ExperimentType,
        risk: ExperimentRisk,
        description: str,
        parameters: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Approve experiment."""
        self._stats["approved"] += 1
        
        containment = self._containment_protocols.get(risk, [])
        
        record = TestbedGovernance(
            id=f"EXP-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            experiment_type=experiment_type,
            risk_level=risk,
            approved=True,
            safety_measures=containment,
            containment={
                "protocols": containment,
                "isolation_level": risk.value,
            },
            review_required=False,
        )
        
        self._governance_records.append(record)
        
        self._active_experiments[record.id] = {
            "type": experiment_type,
            "risk_level": risk,
            "started_at": datetime.now(),
            "containment": containment,
        }
        
        return {
            "approved": True,
            "experiment_id": record.id,
            "containment": containment,
            "risk_level": risk.value,
        }
    
    def approve_after_review(
        self,
        experiment_id: str,
        reviewer: str,
        additional_measures: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Approve experiment after human review."""
        self._stats["approved"] += 1
        
        return {
            "approved": True,
            "experiment_id": experiment_id,
            "reviewer": reviewer,
            "additional_measures": additional_measures or [],
        }
    
    def complete_experiment(
        self,
        experiment_id: str,
        success: bool,
        findings: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Complete experiment and cleanup."""
        if experiment_id not in self._active_experiments:
            return {"completed": False, "reason": "experiment_not_found"}
        
        experiment = self._active_experiments.pop(experiment_id)
        
        return {
            "completed": True,
            "experiment_id": experiment_id,
            "success": success,
            "duration_seconds": (
                datetime.now() - experiment["started_at"]
            ).total_seconds(),
        }
    
    def report_incident(
        self,
        experiment_id: str,
        incident_type: str,
        severity: str,
        description: str,
    ) -> Dict[str, Any]:
        """Report experiment incident."""
        self._stats["incidents"] += 1
        
        # Trigger containment if active
        if experiment_id in self._active_experiments:
            self._active_experiments[experiment_id]["incident"] = True
        
        return {
            "incident_id": f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "experiment_id": experiment_id,
            "type": incident_type,
            "severity": severity,
            "containment_triggered": experiment_id in self._active_experiments,
        }
    
    def emergency_halt(
        self,
        experiment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Emergency halt experiments."""
        if experiment_id:
            if experiment_id in self._active_experiments:
                self._active_experiments.pop(experiment_id)
                return {"halted": [experiment_id]}
            return {"halted": []}
        
        # Halt all
        halted = list(self._active_experiments.keys())
        self._active_experiments.clear()
        
        return {"halted": halted}
    
    def get_active_experiments(self) -> Dict[str, Dict[str, Any]]:
        """Get active experiments."""
        return {
            eid: {
                "type": e["type"].value,
                "risk_level": e["risk_level"].value,
                "duration_seconds": (datetime.now() - e["started_at"]).total_seconds(),
            }
            for eid, e in self._active_experiments.items()
        }
    
    def get_governance_records(
        self,
        experiment_type: Optional[ExperimentType] = None,
        limit: int = 100,
    ) -> List[TestbedGovernance]:
        """Get governance records."""
        records = self._governance_records
        
        if experiment_type:
            records = [r for r in records if r.experiment_type == experiment_type]
        
        return records[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get testbed bridge statistics."""
        return {
            **self._stats,
            "active_experiments": len(self._active_experiments),
            "approval_rate": (
                self._stats["approved"] / self._stats["experiments_governed"]
                if self._stats["experiments_governed"] > 0
                else 0
            ),
        }

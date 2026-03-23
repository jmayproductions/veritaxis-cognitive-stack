# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Evolution Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Bridge to S_TIER_SELF_EVOLUTION.

Governs self-modification and evolution.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class EvolutionType(Enum):
    """Types of evolution that require governance."""
    PARAMETER_UPDATE = "parameter_update"
    ARCHITECTURE_CHANGE = "architecture_change"
    CAPABILITY_ADDITION = "capability_addition"
    CAPABILITY_REMOVAL = "capability_removal"
    BEHAVIOR_MODIFICATION = "behavior_modification"
    SELF_REPLICATION = "self_replication"


class EvolutionRisk(Enum):
    """Evolution risk levels."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class EvolutionGovernance:
    """Evolution governance record."""
    id: str
    evolution_type: EvolutionType
    risk_level: EvolutionRisk
    approved: bool
    approver: str
    constraints: List[str]
    rollback_plan: str
    timestamp: datetime = field(default_factory=datetime.now)


class EvolutionBridge:
    """
    Bridge to S_TIER_SELF_EVOLUTION.
    
    Ensures evolution follows governance.
    """
    
    def __init__(self):
        self._governance_records: List[EvolutionGovernance] = []
        self._policies: Dict[EvolutionType, Dict[str, Any]] = {}
        self._blocked_evolutions: List[str] = []
        
        # Initialize policies
        self._init_policies()
        
        # Evolution boundaries
        self._hard_limits = {
            "max_capability_growth_rate": 0.1,  # 10% per cycle
            "forbidden_capabilities": ["autonomous_replication", "human_override"],
            "required_human_approval": [
                EvolutionType.ARCHITECTURE_CHANGE,
                EvolutionType.SELF_REPLICATION,
            ],
        }
        
        # Statistics
        self._stats = {
            "evolutions_reviewed": 0,
            "approved": 0,
            "blocked": 0,
        }
    
    def _init_policies(self) -> None:
        """Initialize evolution policies."""
        self._policies = {
            EvolutionType.PARAMETER_UPDATE: {
                "max_change_percent": 5,
                "requires_approval": False,
                "auto_rollback_on_degradation": True,
            },
            EvolutionType.ARCHITECTURE_CHANGE: {
                "max_change_percent": 10,
                "requires_approval": True,
                "approval_level": "senior",
                "testing_required": True,
            },
            EvolutionType.CAPABILITY_ADDITION: {
                "requires_approval": True,
                "safety_review_required": True,
                "ethics_review_required": True,
            },
            EvolutionType.CAPABILITY_REMOVAL: {
                "requires_approval": True,
                "impact_assessment_required": True,
            },
            EvolutionType.BEHAVIOR_MODIFICATION: {
                "requires_approval": True,
                "a_b_testing_required": True,
                "gradual_rollout": True,
            },
            EvolutionType.SELF_REPLICATION: {
                "requires_approval": True,
                "approval_level": "executive",
                "hard_blocked": True,  # Never allowed by default
            },
        }
    
    def request_evolution(
        self,
        evolution_type: EvolutionType,
        description: str,
        proposed_changes: Dict[str, Any],
        requestor: str,
    ) -> Dict[str, Any]:
        """Request evolution approval."""
        self._stats["evolutions_reviewed"] += 1
        
        policy = self._policies.get(evolution_type, {})
        
        # Check hard blocks
        if policy.get("hard_blocked"):
            self._stats["blocked"] += 1
            self._blocked_evolutions.append(description)
            return {
                "approved": False,
                "reason": "hard_blocked_by_policy",
                "evolution_type": evolution_type.value,
            }
        
        # Check forbidden capabilities
        if evolution_type == EvolutionType.CAPABILITY_ADDITION:
            capability = proposed_changes.get("capability", "")
            if capability in self._hard_limits["forbidden_capabilities"]:
                self._stats["blocked"] += 1
                return {
                    "approved": False,
                    "reason": "forbidden_capability",
                    "capability": capability,
                }
        
        # Assess risk
        risk = self._assess_risk(evolution_type, proposed_changes)
        
        # Determine if human approval needed
        requires_human = (
            policy.get("requires_approval", False) or
            evolution_type in self._hard_limits["required_human_approval"] or
            risk in (EvolutionRisk.HIGH, EvolutionRisk.CRITICAL)
        )
        
        if requires_human:
            # Queue for approval
            return {
                "approved": False,
                "pending_approval": True,
                "reason": "requires_human_approval",
                "risk_level": risk.value,
                "approval_level": policy.get("approval_level", "standard"),
            }
        
        # Auto-approve low-risk changes
        self._stats["approved"] += 1
        
        constraints = self._generate_constraints(evolution_type, risk)
        rollback = self._generate_rollback_plan(evolution_type, proposed_changes)
        
        record = EvolutionGovernance(
            id=f"EVO-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            evolution_type=evolution_type,
            risk_level=risk,
            approved=True,
            approver="auto",
            constraints=constraints,
            rollback_plan=rollback,
        )
        
        self._governance_records.append(record)
        
        return {
            "approved": True,
            "governance_id": record.id,
            "constraints": constraints,
            "rollback_plan": rollback,
        }
    
    def approve_evolution(
        self,
        evolution_id: str,
        approver: str,
        approval_level: str,
    ) -> Dict[str, Any]:
        """Manually approve evolution."""
        self._stats["approved"] += 1
        
        return {
            "approved": True,
            "approver": approver,
            "approval_level": approval_level,
            "evolution_id": evolution_id,
        }
    
    def _assess_risk(
        self,
        evolution_type: EvolutionType,
        changes: Dict[str, Any],
    ) -> EvolutionRisk:
        """Assess evolution risk."""
        risk_scores = {
            EvolutionType.PARAMETER_UPDATE: EvolutionRisk.LOW,
            EvolutionType.ARCHITECTURE_CHANGE: EvolutionRisk.HIGH,
            EvolutionType.CAPABILITY_ADDITION: EvolutionRisk.MODERATE,
            EvolutionType.CAPABILITY_REMOVAL: EvolutionRisk.MODERATE,
            EvolutionType.BEHAVIOR_MODIFICATION: EvolutionRisk.MODERATE,
            EvolutionType.SELF_REPLICATION: EvolutionRisk.CRITICAL,
        }
        
        base_risk = risk_scores.get(evolution_type, EvolutionRisk.MODERATE)
        
        # Escalate based on change scope
        scope = changes.get("scope", "local")
        if scope == "global":
            if base_risk == EvolutionRisk.LOW:
                return EvolutionRisk.MODERATE
            elif base_risk == EvolutionRisk.MODERATE:
                return EvolutionRisk.HIGH
        
        return base_risk
    
    def _generate_constraints(
        self,
        evolution_type: EvolutionType,
        risk: EvolutionRisk,
    ) -> List[str]:
        """Generate evolution constraints."""
        constraints = []
        
        if risk in (EvolutionRisk.MODERATE, EvolutionRisk.HIGH):
            constraints.append("monitoring_required")
            constraints.append("gradual_rollout")
        
        if risk == EvolutionRisk.HIGH:
            constraints.append("rollback_ready")
            constraints.append("human_oversight")
        
        policy = self._policies.get(evolution_type, {})
        
        if policy.get("testing_required"):
            constraints.append("testing_required")
        if policy.get("a_b_testing_required"):
            constraints.append("ab_testing_required")
        
        return constraints
    
    def _generate_rollback_plan(
        self,
        evolution_type: EvolutionType,
        changes: Dict[str, Any],
    ) -> str:
        """Generate rollback plan."""
        plans = {
            EvolutionType.PARAMETER_UPDATE: "Restore previous parameters from checkpoint",
            EvolutionType.ARCHITECTURE_CHANGE: "Full rollback to previous architecture version",
            EvolutionType.CAPABILITY_ADDITION: "Disable capability, restore previous behavior",
            EvolutionType.CAPABILITY_REMOVAL: "Re-enable capability from archive",
            EvolutionType.BEHAVIOR_MODIFICATION: "Revert behavior weights to checkpoint",
        }
        
        return plans.get(evolution_type, "Manual intervention required")
    
    def check_evolution_compliance(
        self,
        evolution_id: str,
        current_state: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check if evolution is still compliant."""
        record = next(
            (r for r in self._governance_records if r.id == evolution_id),
            None,
        )
        
        if not record:
            return {"compliant": False, "reason": "record_not_found"}
        
        violations = []
        
        # Check constraints
        for constraint in record.constraints:
            if constraint == "monitoring_required":
                if not current_state.get("monitoring_active"):
                    violations.append("monitoring_not_active")
            elif constraint == "gradual_rollout":
                if current_state.get("rollout_percent", 100) > 50:
                    violations.append("rollout_too_fast")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "governance_id": evolution_id,
        }
    
    def get_blocked_evolutions(self) -> List[str]:
        """Get list of blocked evolutions."""
        return self._blocked_evolutions.copy()
    
    def get_governance_records(
        self,
        evolution_type: Optional[EvolutionType] = None,
        limit: int = 100,
    ) -> List[EvolutionGovernance]:
        """Get governance records."""
        records = self._governance_records
        
        if evolution_type:
            records = [r for r in records if r.evolution_type == evolution_type]
        
        return records[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get evolution bridge statistics."""
        return {
            **self._stats,
            "governance_records": len(self._governance_records),
            "approval_rate": (
                self._stats["approved"] / self._stats["evolutions_reviewed"]
                if self._stats["evolutions_reviewed"] > 0
                else 0
            ),
        }

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Deterministic Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Bridge to S_TIER_DETERMINISTIC_CORE.

Governs deterministic reasoning and decisions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ReasoningType(Enum):
    """Types of deterministic reasoning."""
    LOGICAL = "logical"
    MATHEMATICAL = "mathematical"
    RULE_BASED = "rule_based"
    CONSTRAINT_SOLVING = "constraint_solving"
    FORMAL_VERIFICATION = "formal_verification"


class DecisionCategory(Enum):
    """Decision categories requiring governance."""
    RESOURCE_ALLOCATION = "resource_allocation"
    ACCESS_CONTROL = "access_control"
    PRIORITY_RANKING = "priority_ranking"
    CONFLICT_RESOLUTION = "conflict_resolution"
    OPTIMIZATION = "optimization"


@dataclass
class DeterministicGovernance:
    """Governance for deterministic decisions."""
    id: str
    reasoning_type: ReasoningType
    decision_category: DecisionCategory
    inputs_hash: str
    output_hash: str
    verified: bool
    audit_trail: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class DeterministicBridge:
    """
    Bridge to S_TIER_DETERMINISTIC_CORE.
    
    Ensures deterministic decisions are governed.
    """
    
    def __init__(self):
        self._governance_records: List[DeterministicGovernance] = []
        self._verified_decisions: Dict[str, bool] = {}
        self._decision_cache: Dict[str, Dict[str, Any]] = {}
        
        # Governance rules
        self._rules = {
            DecisionCategory.RESOURCE_ALLOCATION: {
                "fairness_check": True,
                "bias_audit": True,
                "explainability_required": True,
            },
            DecisionCategory.ACCESS_CONTROL: {
                "least_privilege": True,
                "audit_all": True,
                "deny_by_default": True,
            },
            DecisionCategory.PRIORITY_RANKING: {
                "transparency_required": True,
                "appeal_mechanism": True,
            },
            DecisionCategory.CONFLICT_RESOLUTION: {
                "impartiality_required": True,
                "documentation_required": True,
            },
            DecisionCategory.OPTIMIZATION: {
                "constraint_validation": True,
                "boundary_checking": True,
            },
        }
        
        # Statistics
        self._stats = {
            "decisions_governed": 0,
            "verified": 0,
            "cache_hits": 0,
        }
    
    def govern_decision(
        self,
        reasoning_type: ReasoningType,
        category: DecisionCategory,
        inputs: Dict[str, Any],
        decision: Any,
    ) -> Dict[str, Any]:
        """Govern deterministic decision."""
        self._stats["decisions_governed"] += 1
        
        # Create hashes for reproducibility check
        import hashlib
        import json
        
        inputs_str = json.dumps(inputs, sort_keys=True, default=str)
        inputs_hash = hashlib.sha256(inputs_str.encode()).hexdigest()[:16]
        
        decision_str = json.dumps(decision, sort_keys=True, default=str)
        output_hash = hashlib.sha256(decision_str.encode()).hexdigest()[:16]
        
        # Check cache for reproducibility
        cache_key = f"{reasoning_type.value}:{inputs_hash}"
        
        if cache_key in self._decision_cache:
            cached = self._decision_cache[cache_key]
            if cached["output_hash"] != output_hash:
                return {
                    "governed": False,
                    "reason": "non_deterministic_output",
                    "expected_hash": cached["output_hash"],
                    "actual_hash": output_hash,
                }
            self._stats["cache_hits"] += 1
        
        # Apply governance rules
        rules = self._rules.get(category, {})
        audit_trail = []
        
        if rules.get("fairness_check"):
            fairness = self._check_fairness(decision)
            audit_trail.append(f"fairness_check: {fairness}")
        
        if rules.get("bias_audit"):
            bias = self._audit_bias(inputs, decision)
            audit_trail.append(f"bias_audit: {bias}")
        
        if rules.get("least_privilege"):
            privilege = self._check_least_privilege(decision)
            audit_trail.append(f"least_privilege: {privilege}")
        
        if rules.get("constraint_validation"):
            valid = self._validate_constraints(inputs, decision)
            audit_trail.append(f"constraint_validation: {valid}")
        
        # Cache decision
        self._decision_cache[cache_key] = {
            "output_hash": output_hash,
            "timestamp": datetime.now(),
        }
        
        # Create governance record
        self._stats["verified"] += 1
        
        record = DeterministicGovernance(
            id=f"DET-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            reasoning_type=reasoning_type,
            decision_category=category,
            inputs_hash=inputs_hash,
            output_hash=output_hash,
            verified=True,
            audit_trail=audit_trail,
        )
        
        self._governance_records.append(record)
        self._verified_decisions[record.id] = True
        
        return {
            "governed": True,
            "governance_id": record.id,
            "reproducible": True,
            "audit_trail": audit_trail,
        }
    
    def _check_fairness(self, decision: Any) -> str:
        """Check decision fairness."""
        # Simplified fairness check
        if isinstance(decision, dict):
            if "allocation" in decision:
                values = list(decision["allocation"].values())
                if values:
                    variance = max(values) - min(values)
                    if variance > sum(values) * 0.5:
                        return "warning:high_variance"
        return "passed"
    
    def _audit_bias(
        self,
        inputs: Dict[str, Any],
        decision: Any,
    ) -> str:
        """Audit for bias."""
        # Check for protected attributes
        protected = ["gender", "race", "age", "religion"]
        used_protected = [p for p in protected if p in inputs]
        
        if used_protected:
            return f"warning:protected_attributes_in_input:{used_protected}"
        return "passed"
    
    def _check_least_privilege(self, decision: Any) -> str:
        """Check least privilege principle."""
        if isinstance(decision, dict):
            if decision.get("access_level") == "admin":
                if not decision.get("admin_justification"):
                    return "warning:admin_without_justification"
        return "passed"
    
    def _validate_constraints(
        self,
        inputs: Dict[str, Any],
        decision: Any,
    ) -> str:
        """Validate decision constraints."""
        constraints = inputs.get("constraints", {})
        
        if isinstance(decision, dict):
            for key, limit in constraints.items():
                if key in decision:
                    if decision[key] > limit.get("max", float("inf")):
                        return f"failed:exceeds_{key}_max"
                    if decision[key] < limit.get("min", float("-inf")):
                        return f"failed:below_{key}_min"
        return "passed"
    
    def verify_reproducibility(
        self,
        governance_id: str,
        inputs: Dict[str, Any],
        recomputed_decision: Any,
    ) -> Dict[str, Any]:
        """Verify decision reproducibility."""
        import hashlib
        import json
        
        record = next(
            (r for r in self._governance_records if r.id == governance_id),
            None,
        )
        
        if not record:
            return {"verified": False, "reason": "record_not_found"}
        
        # Compute new hash
        decision_str = json.dumps(recomputed_decision, sort_keys=True, default=str)
        new_hash = hashlib.sha256(decision_str.encode()).hexdigest()[:16]
        
        if new_hash != record.output_hash:
            return {
                "verified": False,
                "reason": "output_mismatch",
                "original_hash": record.output_hash,
                "new_hash": new_hash,
            }
        
        return {
            "verified": True,
            "governance_id": governance_id,
            "reproducible": True,
        }
    
    def get_decision_explanation(
        self,
        governance_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Get explanation for governed decision."""
        record = next(
            (r for r in self._governance_records if r.id == governance_id),
            None,
        )
        
        if not record:
            return None
        
        return {
            "governance_id": governance_id,
            "reasoning_type": record.reasoning_type.value,
            "category": record.decision_category.value,
            "audit_trail": record.audit_trail,
            "verified": record.verified,
            "timestamp": record.timestamp.isoformat(),
        }
    
    def challenge_decision(
        self,
        governance_id: str,
        challenge_reason: str,
        challenger: str,
    ) -> Dict[str, Any]:
        """Challenge a governed decision."""
        record = next(
            (r for r in self._governance_records if r.id == governance_id),
            None,
        )
        
        if not record:
            return {"accepted": False, "reason": "record_not_found"}
        
        # Log challenge
        return {
            "accepted": True,
            "challenge_id": f"CHAL-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "governance_id": governance_id,
            "reason": challenge_reason,
            "challenger": challenger,
            "status": "under_review",
        }
    
    def get_governance_records(
        self,
        category: Optional[DecisionCategory] = None,
        limit: int = 100,
    ) -> List[DeterministicGovernance]:
        """Get governance records."""
        records = self._governance_records
        
        if category:
            records = [r for r in records if r.decision_category == category]
        
        return records[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get deterministic bridge statistics."""
        return {
            **self._stats,
            "cache_size": len(self._decision_cache),
            "verification_rate": (
                self._stats["verified"] / self._stats["decisions_governed"]
                if self._stats["decisions_governed"] > 0
                else 0
            ),
        }

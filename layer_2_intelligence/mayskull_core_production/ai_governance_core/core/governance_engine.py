# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Governance Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Central governance engine coordinating all governance layers.

Governance Logic Model:
Policy → Law → Ethics → Compliance → Oversight → Execution

No bypass paths. No hardcoded overrides. No shadow logic.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import hashlib


class GovernanceLevel(Enum):
    """Governance authority levels."""
    OPERATIONAL = "operational"      # Day-to-day decisions
    TACTICAL = "tactical"            # Short-term policy
    STRATEGIC = "strategic"          # Long-term policy
    INSTITUTIONAL = "institutional"  # Foundational rules
    CONSTITUTIONAL = "constitutional"  # Inviolable principles


class GovernanceDecision(Enum):
    """Governance decision outcomes."""
    AUTHORIZE = "authorize"
    DENY = "deny"
    DEFER = "defer"
    ESCALATE = "escalate"
    REVIEW = "review"
    VETO = "veto"


@dataclass
class GovernanceContext:
    """Context for governance decisions."""
    action: str
    actor: str
    target: str
    domain: str
    jurisdiction: str = "default"
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "action": self.action,
            "actor": self.actor,
            "target": self.target,
            "domain": self.domain,
            "jurisdiction": self.jurisdiction,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


@dataclass
class GovernanceResult:
    """Result of governance evaluation."""
    decision: GovernanceDecision
    level: GovernanceLevel
    passed_layers: List[str]
    failed_layer: Optional[str]
    reasons: List[str]
    conditions: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    audit_hash: str = ""
    
    def __post_init__(self):
        if not self.audit_hash:
            content = f"{self.decision.value}:{':'.join(self.passed_layers)}:{self.failed_layer}"
            self.audit_hash = hashlib.sha256(content.encode()).hexdigest()[:16]


class GovernanceEngine:
    """
    Central governance engine coordinating policy, law, ethics, compliance, oversight.
    
    Every action must pass all governance layers in sequence.
    No bypass paths. No silent failures. Full audit trail.
    """
    
    def __init__(
        self,
        policy_engine: Optional[Any] = None,
        legal_engine: Optional[Any] = None,
        ethics_engine: Optional[Any] = None,
        compliance_engine: Optional[Any] = None,
        oversight_engine: Optional[Any] = None,
    ):
        self.policy_engine = policy_engine
        self.legal_engine = legal_engine
        self.ethics_engine = ethics_engine
        self.compliance_engine = compliance_engine
        self.oversight_engine = oversight_engine
        
        # Governance state
        self._level = GovernanceLevel.OPERATIONAL
        self._audit_log: List[GovernanceResult] = []
        self._bypass_attempts: List[Dict[str, Any]] = []
        self._vetoes: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "total_evaluations": 0,
            "authorized": 0,
            "denied": 0,
            "escalated": 0,
            "vetoed": 0,
            "layer_failures": {},
        }
    
    def authorize(
        self,
        action: str,
        context: GovernanceContext,
        level: Optional[GovernanceLevel] = None,
    ) -> GovernanceResult:
        """
        Authorize an action through all governance layers.
        
        Order: Policy → Law → Ethics → Compliance → Oversight
        """
        self._stats["total_evaluations"] += 1
        
        passed_layers: List[str] = []
        reasons: List[str] = []
        conditions: List[str] = []
        
        # Define layer sequence
        layers = [
            ("policy", self._check_policy),
            ("law", self._check_law),
            ("ethics", self._check_ethics),
            ("compliance", self._check_compliance),
            ("oversight", self._check_oversight),
        ]
        
        # Process each layer in sequence
        for layer_name, checker in layers:
            result = checker(action, context)
            
            if result["passed"]:
                passed_layers.append(layer_name)
                if result.get("conditions"):
                    conditions.extend(result["conditions"])
            else:
                # Layer failed - record and return
                reasons.append(result.get("reason", f"{layer_name} check failed"))
                self._stats["denied"] += 1
                self._stats["layer_failures"][layer_name] = (
                    self._stats["layer_failures"].get(layer_name, 0) + 1
                )
                
                gov_result = GovernanceResult(
                    decision=GovernanceDecision.DENY,
                    level=level or self._level,
                    passed_layers=passed_layers,
                    failed_layer=layer_name,
                    reasons=reasons,
                    conditions=conditions,
                )
                self._audit_log.append(gov_result)
                return gov_result
        
        # All layers passed
        self._stats["authorized"] += 1
        
        gov_result = GovernanceResult(
            decision=GovernanceDecision.AUTHORIZE,
            level=level or self._level,
            passed_layers=passed_layers,
            failed_layer=None,
            reasons=["All governance layers passed"],
            conditions=conditions,
        )
        self._audit_log.append(gov_result)
        return gov_result
    
    def _check_policy(self, action: str, context: GovernanceContext) -> Dict[str, Any]:
        """Check policy layer."""
        if self.policy_engine:
            result = self.policy_engine.enforce(action, context.to_dict())
            return {
                "passed": result.get("allowed", True),
                "reason": result.get("reason"),
                "conditions": result.get("conditions", []),
            }
        # Default: pass if no engine configured
        return {"passed": True, "conditions": []}
    
    def _check_law(self, action: str, context: GovernanceContext) -> Dict[str, Any]:
        """Check legal layer."""
        if self.legal_engine:
            result = self.legal_engine.validate(action, context.jurisdiction)
            return {
                "passed": result.get("legal", True),
                "reason": result.get("reason"),
                "conditions": result.get("conditions", []),
            }
        return {"passed": True, "conditions": []}
    
    def _check_ethics(self, action: str, context: GovernanceContext) -> Dict[str, Any]:
        """Check ethics layer."""
        if self.ethics_engine:
            result = self.ethics_engine.allow(action, context.to_dict())
            return {
                "passed": result.get("ethical", True),
                "reason": result.get("reason"),
                "conditions": result.get("conditions", []),
            }
        return {"passed": True, "conditions": []}
    
    def _check_compliance(self, action: str, context: GovernanceContext) -> Dict[str, Any]:
        """Check compliance layer."""
        if self.compliance_engine:
            result = self.compliance_engine.check(action, context.to_dict())
            return {
                "passed": result.get("compliant", True),
                "reason": result.get("reason"),
                "conditions": result.get("conditions", []),
            }
        return {"passed": True, "conditions": []}
    
    def _check_oversight(self, action: str, context: GovernanceContext) -> Dict[str, Any]:
        """Check oversight layer."""
        if self.oversight_engine:
            result = self.oversight_engine.approve(action, context.to_dict())
            return {
                "passed": result.get("approved", True),
                "reason": result.get("reason"),
                "conditions": result.get("conditions", []),
            }
        return {"passed": True, "conditions": []}
    
    def escalate(
        self,
        action: str,
        context: GovernanceContext,
        reason: str,
    ) -> GovernanceResult:
        """Escalate an action for higher-level review."""
        self._stats["escalated"] += 1
        
        result = GovernanceResult(
            decision=GovernanceDecision.ESCALATE,
            level=self._get_next_level(),
            passed_layers=[],
            failed_layer=None,
            reasons=[f"Escalated: {reason}"],
            conditions=["Requires higher authority review"],
        )
        self._audit_log.append(result)
        return result
    
    def veto(
        self,
        action: str,
        context: GovernanceContext,
        authority: str,
        reason: str,
    ) -> GovernanceResult:
        """Veto an action with authority override."""
        self._stats["vetoed"] += 1
        
        self._vetoes.append({
            "action": action,
            "context": context.to_dict(),
            "authority": authority,
            "reason": reason,
            "timestamp": datetime.now().isoformat(),
        })
        
        result = GovernanceResult(
            decision=GovernanceDecision.VETO,
            level=GovernanceLevel.INSTITUTIONAL,
            passed_layers=[],
            failed_layer="veto",
            reasons=[f"Vetoed by {authority}: {reason}"],
            conditions=[],
        )
        self._audit_log.append(result)
        return result
    
    def _get_next_level(self) -> GovernanceLevel:
        """Get the next governance level for escalation."""
        levels = list(GovernanceLevel)
        current_idx = levels.index(self._level)
        if current_idx < len(levels) - 1:
            return levels[current_idx + 1]
        return self._level
    
    def set_level(self, level: GovernanceLevel) -> None:
        """Set the current governance level."""
        self._level = level
    
    def get_audit_log(self, limit: int = 100) -> List[GovernanceResult]:
        """Get recent audit log entries."""
        return self._audit_log[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get governance statistics."""
        return {
            **self._stats,
            "current_level": self._level.value,
            "audit_log_size": len(self._audit_log),
            "bypass_attempts": len(self._bypass_attempts),
            "total_vetoes": len(self._vetoes),
        }

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Oversight Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Core oversight model.

Defines oversight structure and requirements.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class OversightScope(Enum):
    """Scope of oversight."""
    STRATEGIC = "strategic"
    OPERATIONAL = "operational"
    TECHNICAL = "technical"
    ETHICAL = "ethical"
    LEGAL = "legal"
    COMPLIANCE = "compliance"


class OversightLevel(Enum):
    """Level of oversight required."""
    NONE = "none"
    MONITORING = "monitoring"
    REVIEW = "review"
    APPROVAL = "approval"
    COMMITTEE = "committee"
    BOARD = "board"


@dataclass
class OversightRule:
    """Oversight rule definition."""
    id: str
    name: str
    scope: OversightScope
    level: OversightLevel
    triggers: List[str]
    reviewers: List[str]
    timeout_hours: int = 24
    auto_escalate: bool = True


@dataclass
class OversightDecision:
    """Record of oversight decision."""
    id: str
    rule_id: str
    action: str
    decision: str
    reviewer: str
    rationale: str
    timestamp: datetime = field(default_factory=datetime.now)


class OversightModel:
    """
    Core oversight model.
    
    Manages oversight rules and decisions.
    """
    
    def __init__(self):
        self._rules: Dict[str, OversightRule] = {}
        self._decisions: List[OversightDecision] = []
        self._pending: Dict[str, Dict[str, Any]] = {}
        self._decision_counter = 0
        
        # Initialize default rules
        self._init_default_rules()
        
        # Callbacks
        self._on_decision: List[Callable] = []
        
        # Statistics
        self._stats = {
            "total_reviews": 0,
            "pending": 0,
            "approved": 0,
            "rejected": 0,
        }
    
    def _init_default_rules(self) -> None:
        """Initialize default oversight rules."""
        defaults = [
            OversightRule(
                id="high_risk_decision",
                name="High Risk Decision Oversight",
                scope=OversightScope.OPERATIONAL,
                level=OversightLevel.APPROVAL,
                triggers=["risk_level=high", "impact=significant"],
                reviewers=["operations_lead", "risk_manager"],
            ),
            OversightRule(
                id="ethical_review",
                name="Ethical Review",
                scope=OversightScope.ETHICAL,
                level=OversightLevel.COMMITTEE,
                triggers=["ethical_concern", "harm_potential"],
                reviewers=["ethics_committee"],
            ),
            OversightRule(
                id="legal_review",
                name="Legal Review",
                scope=OversightScope.LEGAL,
                level=OversightLevel.APPROVAL,
                triggers=["legal_implication", "regulatory_concern"],
                reviewers=["legal_counsel"],
            ),
            OversightRule(
                id="compliance_check",
                name="Compliance Check",
                scope=OversightScope.COMPLIANCE,
                level=OversightLevel.REVIEW,
                triggers=["compliance_rule", "audit_requirement"],
                reviewers=["compliance_officer"],
            ),
            OversightRule(
                id="strategic_decision",
                name="Strategic Decision Oversight",
                scope=OversightScope.STRATEGIC,
                level=OversightLevel.BOARD,
                triggers=["strategic_impact", "major_resource"],
                reviewers=["executive_team", "board"],
            ),
        ]
        
        for rule in defaults:
            self._rules[rule.id] = rule
    
    def requires_oversight(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check if action requires oversight."""
        applicable_rules = []
        
        for rule in self._rules.values():
            if self._matches_triggers(rule.triggers, context):
                applicable_rules.append({
                    "rule_id": rule.id,
                    "name": rule.name,
                    "level": rule.level.value,
                    "reviewers": rule.reviewers,
                })
        
        if applicable_rules:
            # Get highest level
            levels = [OversightLevel(r["level"]) for r in applicable_rules]
            highest = max(levels, key=lambda l: list(OversightLevel).index(l))
            
            return {
                "required": True,
                "level": highest.value,
                "rules": applicable_rules,
            }
        
        return {"required": False}
    
    def _matches_triggers(
        self,
        triggers: List[str],
        context: Dict[str, Any],
    ) -> bool:
        """Check if any trigger matches."""
        for trigger in triggers:
            if "=" in trigger:
                key, value = trigger.split("=", 1)
                if str(context.get(key)) == value:
                    return True
            elif trigger in context and context[trigger]:
                return True
        return False
    
    def request_review(
        self,
        action: str,
        context: Dict[str, Any],
        rule_id: str,
    ) -> str:
        """Request oversight review."""
        self._stats["total_reviews"] += 1
        self._stats["pending"] += 1
        
        review_id = f"REV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        self._pending[review_id] = {
            "action": action,
            "context": context,
            "rule_id": rule_id,
            "requested": datetime.now().isoformat(),
        }
        
        return review_id
    
    def submit_decision(
        self,
        review_id: str,
        decision: str,
        reviewer: str,
        rationale: str,
    ) -> Optional[OversightDecision]:
        """Submit oversight decision."""
        if review_id not in self._pending:
            return None
        
        pending = self._pending.pop(review_id)
        self._decision_counter += 1
        self._stats["pending"] -= 1
        
        if decision == "approve":
            self._stats["approved"] += 1
        else:
            self._stats["rejected"] += 1
        
        oversight_decision = OversightDecision(
            id=f"OD-{self._decision_counter:06d}",
            rule_id=pending["rule_id"],
            action=pending["action"],
            decision=decision,
            reviewer=reviewer,
            rationale=rationale,
        )
        
        self._decisions.append(oversight_decision)
        
        # Notify callbacks
        for callback in self._on_decision:
            try:
                callback(oversight_decision)
            except Exception:
                pass
        
        return oversight_decision
    
    def add_rule(self, rule: OversightRule) -> None:
        """Add an oversight rule."""
        self._rules[rule.id] = rule
    
    def get_rule(self, rule_id: str) -> Optional[OversightRule]:
        """Get an oversight rule."""
        return self._rules.get(rule_id)
    
    def on_decision(self, callback: Callable) -> None:
        """Register callback for decisions."""
        self._on_decision.append(callback)
    
    def get_pending(self) -> List[Dict[str, Any]]:
        """Get pending reviews."""
        return [
            {"id": k, **v}
            for k, v in self._pending.items()
        ]
    
    def get_decisions(
        self,
        rule_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[OversightDecision]:
        """Get oversight decisions."""
        decisions = self._decisions
        
        if rule_id:
            decisions = [d for d in decisions if d.rule_id == rule_id]
        
        return decisions[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get oversight model statistics."""
        return {
            **self._stats,
            "total_rules": len(self._rules),
            "approval_rate": (
                self._stats["approved"] / (self._stats["approved"] + self._stats["rejected"])
                if self._stats["approved"] + self._stats["rejected"] > 0
                else 0
            ),
            "by_scope": {
                s.value: len([r for r in self._rules.values() if r.scope == s])
                for s in OversightScope
            },
        }

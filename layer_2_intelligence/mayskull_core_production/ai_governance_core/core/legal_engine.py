# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Legal Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Legal reasoning and validation engine.

Provides jurisdiction-aware legal validation for AI actions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class LegalStatus(Enum):
    """Legal status classifications."""
    LEGAL = "legal"
    ILLEGAL = "illegal"
    REGULATED = "regulated"
    RESTRICTED = "restricted"
    PROHIBITED = "prohibited"
    UNDEFINED = "undefined"


class LegalDecision(Enum):
    """Legal decision outcomes."""
    PERMIT = "permit"
    DENY = "deny"
    CONDITIONAL = "conditional"
    REQUIRES_REVIEW = "requires_review"
    JURISDICTION_CONFLICT = "jurisdiction_conflict"


@dataclass
class LegalRule:
    """Legal rule definition."""
    id: str
    name: str
    jurisdiction: str
    action_pattern: str
    status: LegalStatus
    conditions: List[str] = field(default_factory=list)
    exceptions: List[str] = field(default_factory=list)
    penalties: List[str] = field(default_factory=list)
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None


@dataclass
class LegalEvaluation:
    """Result of legal evaluation."""
    decision: LegalDecision
    status: LegalStatus
    jurisdiction: str
    applicable_rules: List[str]
    violations: List[str]
    conditions: List[str]
    reasoning: str
    timestamp: datetime = field(default_factory=datetime.now)


class LegalEngine:
    """
    Legal reasoning and validation engine.
    
    Validates actions against jurisdiction-specific legal rules.
    """
    
    def __init__(self):
        self._rules: Dict[str, LegalRule] = {}
        self._jurisdictions: Dict[str, Dict[str, Any]] = {}
        self._precedents: List[Dict[str, Any]] = []
        self._evaluations: List[LegalEvaluation] = []
        
        # Initialize default jurisdictions
        self._init_default_jurisdictions()
        
        # Statistics
        self._stats = {
            "total_validations": 0,
            "permitted": 0,
            "denied": 0,
            "conditional": 0,
            "conflicts": 0,
        }
    
    def _init_default_jurisdictions(self) -> None:
        """Initialize default jurisdictions."""
        self._jurisdictions = {
            "default": {
                "name": "Default Jurisdiction",
                "parent": None,
                "rules": [],
                "restrictions": [],
            },
            "global": {
                "name": "Global",
                "parent": None,
                "rules": ["universal_rights", "data_protection"],
                "restrictions": ["harm_prohibition"],
            },
            "internal": {
                "name": "Internal System",
                "parent": "global",
                "rules": ["system_policy", "operational_bounds"],
                "restrictions": ["core_modification_lock"],
            },
        }
    
    def validate(
        self,
        action: str,
        jurisdiction: str = "default",
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Validate an action against legal rules in a jurisdiction.
        
        Returns validation result with legal status and reasoning.
        """
        self._stats["total_validations"] += 1
        
        # Get jurisdiction hierarchy
        jur_chain = self._get_jurisdiction_chain(jurisdiction)
        
        # Collect applicable rules
        applicable_rules: List[LegalRule] = []
        for jur in jur_chain:
            jur_rules = self._get_jurisdiction_rules(jur)
            applicable_rules.extend(jur_rules)
        
        # Evaluate against rules
        violations: List[str] = []
        conditions: List[str] = []
        matched_rules: List[str] = []
        
        for rule in applicable_rules:
            match_result = self._match_rule(action, rule, context or {})
            
            if match_result["matches"]:
                matched_rules.append(rule.id)
                
                if rule.status == LegalStatus.PROHIBITED:
                    violations.append(f"{rule.name}: Prohibited action")
                elif rule.status == LegalStatus.RESTRICTED:
                    conditions.extend(rule.conditions)
                elif rule.status == LegalStatus.REGULATED:
                    conditions.extend(rule.conditions)
        
        # Determine decision
        if violations:
            decision = LegalDecision.DENY
            status = LegalStatus.ILLEGAL
            self._stats["denied"] += 1
        elif conditions:
            decision = LegalDecision.CONDITIONAL
            status = LegalStatus.REGULATED
            self._stats["conditional"] += 1
        else:
            decision = LegalDecision.PERMIT
            status = LegalStatus.LEGAL
            self._stats["permitted"] += 1
        
        # Build reasoning
        reasoning = self._build_reasoning(action, matched_rules, violations, conditions)
        
        evaluation = LegalEvaluation(
            decision=decision,
            status=status,
            jurisdiction=jurisdiction,
            applicable_rules=matched_rules,
            violations=violations,
            conditions=conditions,
            reasoning=reasoning,
        )
        self._evaluations.append(evaluation)
        
        return {
            "legal": decision in [LegalDecision.PERMIT, LegalDecision.CONDITIONAL],
            "decision": decision.value,
            "status": status.value,
            "jurisdiction": jurisdiction,
            "rules": matched_rules,
            "violations": violations,
            "conditions": conditions,
            "reason": reasoning,
        }
    
    def _get_jurisdiction_chain(self, jurisdiction: str) -> List[str]:
        """Get jurisdiction hierarchy from specific to general."""
        chain = [jurisdiction]
        current = jurisdiction
        
        while current in self._jurisdictions:
            parent = self._jurisdictions[current].get("parent")
            if parent and parent not in chain:
                chain.append(parent)
                current = parent
            else:
                break
        
        return chain
    
    def _get_jurisdiction_rules(self, jurisdiction: str) -> List[LegalRule]:
        """Get rules for a jurisdiction."""
        rules = []
        
        if jurisdiction in self._jurisdictions:
            rule_ids = self._jurisdictions[jurisdiction].get("rules", [])
            for rule_id in rule_ids:
                if rule_id in self._rules:
                    rules.append(self._rules[rule_id])
        
        return rules
    
    def _match_rule(
        self,
        action: str,
        rule: LegalRule,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check if an action matches a rule."""
        # Pattern matching (simplified)
        pattern = rule.action_pattern.lower()
        action_lower = action.lower()
        
        matches = (
            pattern == "*" or
            pattern in action_lower or
            action_lower.startswith(pattern)
        )
        
        # Check exceptions
        for exception in rule.exceptions:
            if exception.lower() in action_lower:
                matches = False
                break
        
        return {"matches": matches, "rule": rule.id}
    
    def _build_reasoning(
        self,
        action: str,
        rules: List[str],
        violations: List[str],
        conditions: List[str],
    ) -> str:
        """Build legal reasoning explanation."""
        if violations:
            return f"Action '{action}' violates: {', '.join(violations)}"
        elif conditions:
            return f"Action '{action}' permitted with conditions: {', '.join(conditions)}"
        elif rules:
            return f"Action '{action}' permitted under rules: {', '.join(rules)}"
        else:
            return f"Action '{action}' permitted (no applicable restrictions)"
    
    def add_rule(self, rule: LegalRule) -> None:
        """Add a legal rule."""
        self._rules[rule.id] = rule
        
        # Add to jurisdiction if specified
        if rule.jurisdiction in self._jurisdictions:
            jur_rules = self._jurisdictions[rule.jurisdiction].get("rules", [])
            if rule.id not in jur_rules:
                jur_rules.append(rule.id)
                self._jurisdictions[rule.jurisdiction]["rules"] = jur_rules
    
    def add_jurisdiction(
        self,
        id: str,
        name: str,
        parent: Optional[str] = None,
        rules: Optional[List[str]] = None,
        restrictions: Optional[List[str]] = None,
    ) -> None:
        """Add a jurisdiction."""
        self._jurisdictions[id] = {
            "name": name,
            "parent": parent,
            "rules": rules or [],
            "restrictions": restrictions or [],
        }
    
    def add_precedent(
        self,
        action: str,
        decision: LegalDecision,
        reasoning: str,
        jurisdiction: str,
    ) -> None:
        """Add a legal precedent."""
        self._precedents.append({
            "action": action,
            "decision": decision.value,
            "reasoning": reasoning,
            "jurisdiction": jurisdiction,
            "timestamp": datetime.now().isoformat(),
        })
    
    def get_stats(self) -> Dict[str, Any]:
        """Get legal engine statistics."""
        return {
            **self._stats,
            "total_rules": len(self._rules),
            "total_jurisdictions": len(self._jurisdictions),
            "total_precedents": len(self._precedents),
            "evaluation_history": len(self._evaluations),
        }

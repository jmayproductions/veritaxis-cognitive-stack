# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Compliance Rules
# ═══════════════════════════════════════════════════════════════════════════════

"""
Compliance rules engine.

Defines and enforces compliance rules.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class RuleCategory(Enum):
    """Categories of compliance rules."""
    DATA = "data"
    SECURITY = "security"
    PRIVACY = "privacy"
    OPERATIONAL = "operational"
    ETHICAL = "ethical"
    DOCUMENTATION = "documentation"


class RuleSeverity(Enum):
    """Severity of rule violations."""
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    INFORMATIONAL = "informational"


@dataclass
class ComplianceRule:
    """Compliance rule definition."""
    id: str
    name: str
    category: RuleCategory
    description: str
    check_function: Optional[str] = None
    severity: RuleSeverity = RuleSeverity.MAJOR
    auto_remediate: bool = False
    remediation_steps: List[str] = field(default_factory=list)
    regulations: List[str] = field(default_factory=list)


@dataclass
class RuleViolation:
    """Record of a rule violation."""
    rule_id: str
    severity: RuleSeverity
    context: Dict[str, Any]
    remediated: bool = False
    timestamp: datetime = field(default_factory=datetime.now)


class ComplianceRules:
    """
    Compliance rules engine.
    
    Manages and enforces compliance rules.
    """
    
    def __init__(self):
        self._rules: Dict[str, ComplianceRule] = {}
        self._rule_checks: Dict[str, Callable] = {}
        self._violations: List[RuleViolation] = []
        self._exemptions: Dict[str, Dict[str, Any]] = {}
        
        # Initialize default rules
        self._init_default_rules()
        
        # Statistics
        self._stats = {
            "total_checks": 0,
            "violations": 0,
            "remediations": 0,
        }
    
    def _init_default_rules(self) -> None:
        """Initialize default compliance rules."""
        self.add_rule(ComplianceRule(
            id="data_encryption",
            name="Data Encryption Required",
            category=RuleCategory.SECURITY,
            description="Sensitive data must be encrypted at rest and in transit",
            severity=RuleSeverity.CRITICAL,
            regulations=["gdpr", "soc2"],
        ))
        
        self.add_rule(ComplianceRule(
            id="consent_verification",
            name="Consent Verification",
            category=RuleCategory.PRIVACY,
            description="User consent must be verified before data processing",
            severity=RuleSeverity.CRITICAL,
            regulations=["gdpr"],
        ))
        
        self.add_rule(ComplianceRule(
            id="audit_logging",
            name="Audit Logging Required",
            category=RuleCategory.OPERATIONAL,
            description="All significant actions must be logged",
            severity=RuleSeverity.MAJOR,
            regulations=["soc2"],
        ))
        
        self.add_rule(ComplianceRule(
            id="ai_transparency",
            name="AI Decision Transparency",
            category=RuleCategory.ETHICAL,
            description="AI decisions must be explainable",
            severity=RuleSeverity.MAJOR,
            regulations=["eu_ai_act"],
        ))
    
    def check(
        self,
        context: Dict[str, Any],
        rule_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Check compliance with rules.
        
        Returns check results with any violations.
        """
        self._stats["total_checks"] += 1
        
        rules_to_check = rule_ids or list(self._rules.keys())
        violations: List[Dict[str, Any]] = []
        passed: List[str] = []
        
        for rule_id in rules_to_check:
            if rule_id not in self._rules:
                continue
            
            # Check for exemption
            if rule_id in self._exemptions:
                passed.append(rule_id)
                continue
            
            rule = self._rules[rule_id]
            violation = self._check_rule(rule, context)
            
            if violation:
                violations.append({
                    "rule_id": rule_id,
                    "rule_name": rule.name,
                    "severity": rule.severity.value,
                    "category": rule.category.value,
                    "remediation": rule.remediation_steps,
                })
                
                self._violations.append(RuleViolation(
                    rule_id=rule_id,
                    severity=rule.severity,
                    context=context,
                ))
                self._stats["violations"] += 1
            else:
                passed.append(rule_id)
        
        return {
            "compliant": len(violations) == 0,
            "rules_checked": len(rules_to_check),
            "rules_passed": len(passed),
            "violations": violations,
            "critical_violations": len([v for v in violations if v["severity"] == "critical"]),
        }
    
    def _check_rule(self, rule: ComplianceRule, context: Dict[str, Any]) -> bool:
        """Check a single rule. Returns True if violated."""
        # Check if custom check function exists
        if rule.id in self._rule_checks:
            try:
                return not self._rule_checks[rule.id](context)
            except Exception:
                return True  # Assume violation on error
        
        # Default checks based on rule category
        if rule.category == RuleCategory.SECURITY:
            return not context.get("security_verified", False)
        elif rule.category == RuleCategory.PRIVACY:
            return not context.get("consent_obtained", False)
        elif rule.category == RuleCategory.OPERATIONAL:
            return not context.get("audit_enabled", True)
        elif rule.category == RuleCategory.ETHICAL:
            return not context.get("explainable", True)
        
        return False
    
    def add_rule(self, rule: ComplianceRule) -> None:
        """Add a compliance rule."""
        self._rules[rule.id] = rule
    
    def register_check(self, rule_id: str, check_function: Callable) -> None:
        """Register a custom check function for a rule."""
        self._rule_checks[rule_id] = check_function
    
    def add_exemption(
        self,
        rule_id: str,
        reason: str,
        approved_by: str,
        expiry: Optional[datetime] = None,
    ) -> None:
        """Add an exemption for a rule."""
        self._exemptions[rule_id] = {
            "reason": reason,
            "approved_by": approved_by,
            "expiry": expiry.isoformat() if expiry else None,
            "created": datetime.now().isoformat(),
        }
    
    def remediate(self, rule_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt to remediate a violation."""
        if rule_id not in self._rules:
            return {"success": False, "error": "Rule not found"}
        
        rule = self._rules[rule_id]
        
        if not rule.auto_remediate:
            return {
                "success": False,
                "manual_steps": rule.remediation_steps,
            }
        
        # Mark as remediated
        for violation in self._violations:
            if violation.rule_id == rule_id and not violation.remediated:
                violation.remediated = True
                self._stats["remediations"] += 1
                break
        
        return {
            "success": True,
            "steps_taken": rule.remediation_steps,
        }
    
    def get_rules_for_regulation(self, regulation_id: str) -> List[ComplianceRule]:
        """Get all rules for a specific regulation."""
        return [r for r in self._rules.values() if regulation_id in r.regulations]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get compliance rules statistics."""
        return {
            **self._stats,
            "total_rules": len(self._rules),
            "active_exemptions": len(self._exemptions),
            "by_category": {
                c.value: len([r for r in self._rules.values() if r.category == c])
                for c in RuleCategory
            },
        }

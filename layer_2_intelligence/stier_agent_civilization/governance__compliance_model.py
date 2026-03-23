# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Compliance Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ComplianceStatus(str, Enum):
    """Status of compliance check."""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIAL = "partial"
    PENDING = "pending"
    EXEMPT = "exempt"
    WAIVED = "waived"


class ComplianceCategory(str, Enum):
    """Categories of compliance."""
    POLICY = "policy"
    REGULATION = "regulation"
    ETHICS = "ethics"
    SECURITY = "security"
    OPERATIONAL = "operational"
    SAFETY = "safety"


@dataclass
class ComplianceCheck:
    """A compliance check definition."""
    check_id: str
    name: str
    category: ComplianceCategory
    description: str
    rule: str
    severity: str = "medium"
    required: bool = True
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ComplianceResult:
    """Result of a compliance check."""
    result_id: str
    check_id: str
    agent_id: str
    status: ComplianceStatus
    details: str
    evidence: Dict[str, Any]
    checked_at: datetime
    remediation: Optional[str] = None


@dataclass
class ComplianceViolation:
    """A compliance violation."""
    violation_id: str
    check_id: str
    agent_id: str
    severity: str
    description: str
    detected_at: datetime
    resolved_at: Optional[datetime] = None
    resolution: Optional[str] = None


class ComplianceModel:
    """
    Model for compliance management.
    
    Provides:
    - Compliance checks
    - Violation tracking
    - Compliance reporting
    """
    
    def __init__(self):
        self._checks: Dict[str, ComplianceCheck] = {}
        self._by_category: Dict[ComplianceCategory, List[str]] = {}
        self._results: Dict[str, ComplianceResult] = {}
        self._violations: Dict[str, ComplianceViolation] = {}
        self._evaluators: Dict[str, Callable] = {}
        self._waivers: Dict[str, Dict[str, Any]] = {}
    
    def register_check(self, check: ComplianceCheck) -> None:
        """Register a compliance check."""
        self._checks[check.check_id] = check
        
        if check.category not in self._by_category:
            self._by_category[check.category] = []
        self._by_category[check.category].append(check.check_id)
    
    def create_check(
        self,
        name: str,
        category: ComplianceCategory,
        description: str,
        rule: str,
        severity: str = "medium",
        required: bool = True,
    ) -> ComplianceCheck:
        """Create and register a compliance check."""
        check = ComplianceCheck(
            check_id=str(uuid.uuid4()),
            name=name,
            category=category,
            description=description,
            rule=rule,
            severity=severity,
            required=required,
        )
        self.register_check(check)
        return check
    
    def get_check(self, check_id: str) -> Optional[ComplianceCheck]:
        """Get a compliance check."""
        return self._checks.get(check_id)
    
    def get_checks_by_category(
        self,
        category: ComplianceCategory,
    ) -> List[ComplianceCheck]:
        """Get all checks in a category."""
        check_ids = self._by_category.get(category, [])
        return [
            self._checks[cid] for cid in check_ids
            if cid in self._checks
        ]
    
    def register_evaluator(
        self,
        rule: str,
        evaluator: Callable[[str, Dict[str, Any]], ComplianceStatus],
    ) -> None:
        """Register a rule evaluator."""
        self._evaluators[rule] = evaluator
    
    def evaluate(
        self,
        agent_id: str,
        context: Dict[str, Any],
        categories: Optional[List[ComplianceCategory]] = None,
    ) -> List[ComplianceResult]:
        """Evaluate compliance for an agent."""
        results = []
        now = datetime.now()
        
        checks = list(self._checks.values())
        if categories:
            checks = [c for c in checks if c.category in categories]
        
        for check in checks:
            if not check.enabled:
                continue
            
            # Check for waiver
            waiver_key = f"{agent_id}:{check.check_id}"
            if waiver_key in self._waivers:
                waiver = self._waivers[waiver_key]
                if not waiver.get("expires_at") or waiver["expires_at"] > now:
                    result = ComplianceResult(
                        result_id=str(uuid.uuid4()),
                        check_id=check.check_id,
                        agent_id=agent_id,
                        status=ComplianceStatus.WAIVED,
                        details="Waiver in effect",
                        evidence={"waiver": waiver},
                        checked_at=now,
                    )
                    results.append(result)
                    continue
            
            # Evaluate the rule
            status, details, evidence = self._evaluate_rule(
                check.rule, agent_id, context
            )
            
            result = ComplianceResult(
                result_id=str(uuid.uuid4()),
                check_id=check.check_id,
                agent_id=agent_id,
                status=status,
                details=details,
                evidence=evidence,
                checked_at=now,
            )
            
            self._results[result.result_id] = result
            
            # Record violation if non-compliant
            if status == ComplianceStatus.NON_COMPLIANT:
                violation = ComplianceViolation(
                    violation_id=str(uuid.uuid4()),
                    check_id=check.check_id,
                    agent_id=agent_id,
                    severity=check.severity,
                    description=details,
                    detected_at=now,
                )
                self._violations[violation.violation_id] = violation
            
            results.append(result)
        
        return results
    
    def _evaluate_rule(
        self,
        rule: str,
        agent_id: str,
        context: Dict[str, Any],
    ) -> tuple[ComplianceStatus, str, Dict[str, Any]]:
        """Evaluate a compliance rule."""
        # Check for custom evaluator
        if rule in self._evaluators:
            status = self._evaluators[rule](agent_id, context)
            return status, f"Evaluated by {rule}", {"evaluator": rule}
        
        # Simple rule patterns
        if rule == "always_compliant":
            return ComplianceStatus.COMPLIANT, "Always compliant", {}
        
        if rule.startswith("requires:"):
            key = rule[9:]
            if key in context:
                return ComplianceStatus.COMPLIANT, f"Has required: {key}", {}
            return ComplianceStatus.NON_COMPLIANT, f"Missing required: {key}", {}
        
        if rule.startswith("forbids:"):
            key = rule[8:]
            if key not in context:
                return ComplianceStatus.COMPLIANT, f"Does not have forbidden: {key}", {}
            return ComplianceStatus.NON_COMPLIANT, f"Has forbidden: {key}", {}
        
        return ComplianceStatus.PENDING, "Rule not evaluated", {"rule": rule}
    
    def grant_waiver(
        self,
        agent_id: str,
        check_id: str,
        reason: str,
        granted_by: str,
        expires_at: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Grant a compliance waiver."""
        waiver = {
            "agent_id": agent_id,
            "check_id": check_id,
            "reason": reason,
            "granted_by": granted_by,
            "granted_at": datetime.now(),
            "expires_at": expires_at,
        }
        
        waiver_key = f"{agent_id}:{check_id}"
        self._waivers[waiver_key] = waiver
        
        return waiver
    
    def revoke_waiver(self, agent_id: str, check_id: str) -> bool:
        """Revoke a compliance waiver."""
        waiver_key = f"{agent_id}:{check_id}"
        if waiver_key in self._waivers:
            del self._waivers[waiver_key]
            return True
        return False
    
    def get_violations(
        self,
        agent_id: Optional[str] = None,
        unresolved_only: bool = False,
    ) -> List[ComplianceViolation]:
        """Get compliance violations."""
        violations = list(self._violations.values())
        
        if agent_id:
            violations = [v for v in violations if v.agent_id == agent_id]
        
        if unresolved_only:
            violations = [v for v in violations if not v.resolved_at]
        
        return violations
    
    def resolve_violation(
        self,
        violation_id: str,
        resolution: str,
    ) -> bool:
        """Resolve a compliance violation."""
        if violation_id not in self._violations:
            return False
        
        self._violations[violation_id].resolved_at = datetime.now()
        self._violations[violation_id].resolution = resolution
        return True
    
    def get_compliance_score(self, agent_id: str) -> float:
        """Get compliance score for an agent."""
        agent_results = [
            r for r in self._results.values()
            if r.agent_id == agent_id
        ]
        
        if not agent_results:
            return 1.0
        
        compliant = sum(
            1 for r in agent_results
            if r.status in (ComplianceStatus.COMPLIANT, ComplianceStatus.WAIVED, ComplianceStatus.EXEMPT)
        )
        
        return compliant / len(agent_results)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get compliance model statistics."""
        return {
            "total_checks": len(self._checks),
            "by_category": {
                cat.value: len(ids)
                for cat, ids in self._by_category.items()
            },
            "total_results": len(self._results),
            "total_violations": len(self._violations),
            "unresolved_violations": sum(
                1 for v in self._violations.values()
                if not v.resolved_at
            ),
            "active_waivers": len(self._waivers),
        }

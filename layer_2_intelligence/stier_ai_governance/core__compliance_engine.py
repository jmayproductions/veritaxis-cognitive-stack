# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Compliance Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Regulatory compliance engine.

Ensures AI actions comply with regulatory frameworks and standards.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class ComplianceStatus(Enum):
    """Compliance status levels."""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIALLY_COMPLIANT = "partially_compliant"
    PENDING_REVIEW = "pending_review"
    EXEMPT = "exempt"


class ComplianceResult(Enum):
    """Compliance check result."""
    PASS = "pass"
    FAIL = "fail"
    WARN = "warn"
    SKIP = "skip"


class RegulationType(Enum):
    """Types of regulations."""
    PRIVACY = "privacy"          # GDPR, CCPA, etc.
    SECURITY = "security"        # SOC2, ISO27001, etc.
    FINANCIAL = "financial"      # SOX, PCI-DSS, etc.
    INDUSTRY = "industry"        # HIPAA, etc.
    AI_SPECIFIC = "ai_specific"  # EU AI Act, etc.
    INTERNAL = "internal"        # Company policies


@dataclass
class ComplianceRule:
    """Compliance rule definition."""
    id: str
    name: str
    regulation: str
    regulation_type: RegulationType
    description: str
    requirements: List[str]
    severity: str = "major"  # critical, major, minor
    automated: bool = True
    evidence_required: bool = False


@dataclass
class ComplianceCheckResult:
    """Result of a compliance check."""
    rule_id: str
    result: ComplianceResult
    status: ComplianceStatus
    violations: List[str]
    evidence: Dict[str, Any]
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class ComplianceEngine:
    """
    Regulatory compliance engine.
    
    Validates actions against regulatory frameworks and internal policies.
    """
    
    def __init__(self):
        self._rules: Dict[str, ComplianceRule] = {}
        self._frameworks: Dict[str, List[str]] = {}
        self._check_history: List[ComplianceCheckResult] = []
        self._exemptions: Dict[str, Dict[str, Any]] = {}
        
        # Initialize default frameworks
        self._init_default_frameworks()
        
        # Statistics
        self._stats = {
            "total_checks": 0,
            "passed": 0,
            "failed": 0,
            "warnings": 0,
            "by_framework": {},
        }
    
    def _init_default_frameworks(self) -> None:
        """Initialize default compliance frameworks."""
        # Privacy framework
        self._add_default_rule(ComplianceRule(
            id="privacy_consent",
            name="Consent Verification",
            regulation="GDPR",
            regulation_type=RegulationType.PRIVACY,
            description="Verify user consent before data processing",
            requirements=["valid_consent", "consent_timestamp", "consent_scope"],
            severity="critical",
        ))
        
        self._add_default_rule(ComplianceRule(
            id="privacy_minimization",
            name="Data Minimization",
            regulation="GDPR",
            regulation_type=RegulationType.PRIVACY,
            description="Collect only necessary data",
            requirements=["purpose_limitation", "data_necessity"],
            severity="major",
        ))
        
        # AI-specific framework
        self._add_default_rule(ComplianceRule(
            id="ai_transparency",
            name="AI Transparency",
            regulation="AI_ETHICS",
            regulation_type=RegulationType.AI_SPECIFIC,
            description="AI decisions must be explainable",
            requirements=["explainability", "audit_trail"],
            severity="major",
        ))
        
        self._add_default_rule(ComplianceRule(
            id="ai_fairness",
            name="AI Fairness",
            regulation="AI_ETHICS",
            regulation_type=RegulationType.AI_SPECIFIC,
            description="AI must not discriminate",
            requirements=["bias_check", "fairness_metrics"],
            severity="critical",
        ))
    
    def _add_default_rule(self, rule: ComplianceRule) -> None:
        """Add a default compliance rule."""
        self._rules[rule.id] = rule
        
        framework = rule.regulation
        if framework not in self._frameworks:
            self._frameworks[framework] = []
        if rule.id not in self._frameworks[framework]:
            self._frameworks[framework].append(rule.id)
    
    def check(
        self,
        action: str,
        context: Dict[str, Any],
        frameworks: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Check action compliance against applicable frameworks.
        
        Returns compliance result with violations and recommendations.
        """
        self._stats["total_checks"] += 1
        
        # Determine applicable frameworks
        applicable_frameworks = frameworks or list(self._frameworks.keys())
        
        # Collect applicable rules
        applicable_rules: List[ComplianceRule] = []
        for framework in applicable_frameworks:
            rule_ids = self._frameworks.get(framework, [])
            for rule_id in rule_ids:
                if rule_id in self._rules:
                    applicable_rules.append(self._rules[rule_id])
        
        # Run compliance checks
        all_violations: List[str] = []
        all_recommendations: List[str] = []
        failed_rules: List[str] = []
        passed_rules: List[str] = []
        
        for rule in applicable_rules:
            check_result = self._check_rule(action, context, rule)
            
            if check_result.result == ComplianceResult.FAIL:
                failed_rules.append(rule.id)
                all_violations.extend(check_result.violations)
                all_recommendations.extend(check_result.recommendations)
            elif check_result.result == ComplianceResult.PASS:
                passed_rules.append(rule.id)
            
            self._check_history.append(check_result)
        
        # Determine overall status
        if failed_rules:
            status = ComplianceStatus.NON_COMPLIANT
            self._stats["failed"] += 1
            compliant = False
        elif all_recommendations:
            status = ComplianceStatus.PARTIALLY_COMPLIANT
            self._stats["warnings"] += 1
            compliant = True
        else:
            status = ComplianceStatus.COMPLIANT
            self._stats["passed"] += 1
            compliant = True
        
        # Update framework stats
        for framework in applicable_frameworks:
            if framework not in self._stats["by_framework"]:
                self._stats["by_framework"][framework] = {"passed": 0, "failed": 0}
            if compliant:
                self._stats["by_framework"][framework]["passed"] += 1
            else:
                self._stats["by_framework"][framework]["failed"] += 1
        
        return {
            "compliant": compliant,
            "status": status.value,
            "passed_rules": passed_rules,
            "failed_rules": failed_rules,
            "violations": all_violations,
            "recommendations": all_recommendations,
            "frameworks_checked": applicable_frameworks,
            "reason": self._build_reason(status, all_violations),
        }
    
    def _check_rule(
        self,
        action: str,
        context: Dict[str, Any],
        rule: ComplianceRule,
    ) -> ComplianceCheckResult:
        """Check a single compliance rule."""
        violations: List[str] = []
        recommendations: List[str] = []
        
        # Check if exempted
        if rule.id in self._exemptions:
            return ComplianceCheckResult(
                rule_id=rule.id,
                result=ComplianceResult.SKIP,
                status=ComplianceStatus.EXEMPT,
                violations=[],
                evidence={"exemption": self._exemptions[rule.id]},
                recommendations=[],
            )
        
        # Check requirements
        for requirement in rule.requirements:
            if not self._check_requirement(requirement, context):
                violations.append(f"{rule.name}: Missing {requirement}")
                recommendations.append(f"Ensure {requirement} is satisfied")
        
        # Determine result
        if violations:
            result = ComplianceResult.FAIL
            status = ComplianceStatus.NON_COMPLIANT
        else:
            result = ComplianceResult.PASS
            status = ComplianceStatus.COMPLIANT
        
        return ComplianceCheckResult(
            rule_id=rule.id,
            result=result,
            status=status,
            violations=violations,
            evidence={"context": context, "action": action},
            recommendations=recommendations,
        )
    
    def _check_requirement(self, requirement: str, context: Dict[str, Any]) -> bool:
        """Check if a requirement is satisfied in context."""
        # Check if requirement is explicitly satisfied
        if requirement in context:
            return bool(context[requirement])
        
        # Check in metadata
        metadata = context.get("metadata", {})
        if requirement in metadata:
            return bool(metadata[requirement])
        
        # Check for compliance flags
        compliance_flags = context.get("compliance", {})
        if requirement in compliance_flags:
            return bool(compliance_flags[requirement])
        
        return False
    
    def _build_reason(self, status: ComplianceStatus, violations: List[str]) -> str:
        """Build compliance reason explanation."""
        if status == ComplianceStatus.COMPLIANT:
            return "All compliance checks passed"
        elif status == ComplianceStatus.PARTIALLY_COMPLIANT:
            return "Compliant with recommendations"
        else:
            return f"Non-compliant: {'; '.join(violations[:3])}"
    
    def add_rule(self, rule: ComplianceRule) -> None:
        """Add a compliance rule."""
        self._rules[rule.id] = rule
        
        if rule.regulation not in self._frameworks:
            self._frameworks[rule.regulation] = []
        if rule.id not in self._frameworks[rule.regulation]:
            self._frameworks[rule.regulation].append(rule.id)
    
    def add_exemption(
        self,
        rule_id: str,
        reason: str,
        authority: str,
        expiry: Optional[datetime] = None,
    ) -> None:
        """Add a compliance exemption."""
        self._exemptions[rule_id] = {
            "reason": reason,
            "authority": authority,
            "expiry": expiry.isoformat() if expiry else None,
            "granted": datetime.now().isoformat(),
        }
    
    def get_framework_status(self, framework: str) -> Dict[str, Any]:
        """Get compliance status for a framework."""
        rule_ids = self._frameworks.get(framework, [])
        rules = [self._rules[rid] for rid in rule_ids if rid in self._rules]
        
        return {
            "framework": framework,
            "total_rules": len(rules),
            "rule_ids": rule_ids,
            "stats": self._stats["by_framework"].get(framework, {}),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get compliance engine statistics."""
        return {
            **self._stats,
            "total_rules": len(self._rules),
            "total_frameworks": len(self._frameworks),
            "active_exemptions": len(self._exemptions),
            "check_history_size": len(self._check_history),
        }

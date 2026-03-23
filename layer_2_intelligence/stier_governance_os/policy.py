"""
Policy Enforcement System
=========================

Guardrails and compliance validation for AI workflows.

Features
--------
- **Policy Rules**: Declarative policy definitions
- **Validation**: Pre-execution and post-execution checks
- **Guardrails**: Safety constraints (cost, time, content)
- **Compliance**: Regulatory compliance checks
- **Violation Handling**: Automatic blocking or escalation

Policy Types
------------
1. **Cost Policies**: Maximum spend limits
2. **Time Policies**: Duration and SLA constraints
3. **Content Policies**: PII, safety, toxicity filters
4. **Data Policies**: Data access and retention rules
5. **Compliance Policies**: Regulatory requirements

Integration
-----------
Used by HITL Control Plane to validate workflows.
Policies evaluated before and after execution.

Example
-------
```python
from S_TIER_LLM_CORE.governance import PolicyEnforcer, Policy

# Initialize enforcer
enforcer = PolicyEnforcer()

# Add policy
enforcer.add_policy(Policy(
    policy_id="max_cost",
    name="Maximum Cost Limit",
    rule_type="cost",
    condition=lambda ctx: ctx.get("estimated_cost", 0) <= 10.0,
    violation_action="block",
    description="Block workflows costing more than $10"
))

# Validate workflow
decision = enforcer.validate_workflow(
    workflow_id="wf_123",
    context={"estimated_cost": 15.0}
)

if not decision.allowed:
    print(f"Blocked: {decision.violations[0].message}")
```
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class PolicyRuleType(Enum):
    """Types of policy rules."""
    COST = "cost"
    TIME = "time"
    CONTENT = "content"
    DATA = "data"
    COMPLIANCE = "compliance"
    SAFETY = "safety"
    CUSTOM = "custom"


class ViolationAction(Enum):
    """Actions to take on policy violation."""
    BLOCK = "block"  # Block execution
    ESCALATE = "escalate"  # Escalate to human
    WARN = "warn"  # Log warning but allow
    NOTIFY = "notify"  # Notify but allow


class PolicyDecisionType(Enum):
    """Policy decision outcomes."""
    ALLOW = "allow"
    BLOCK = "block"
    ESCALATE = "escalate"


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Policy:
    """
    Policy rule definition.
    
    Defines a constraint that workflows must satisfy.
    """
    
    policy_id: str
    name: str
    rule_type: PolicyRuleType
    
    # Rule logic
    condition: Callable[[Dict[str, Any]], bool]  # Returns True if policy is satisfied
    violation_action: ViolationAction
    
    # Metadata
    description: str = ""
    enabled: bool = True
    priority: int = 100  # Lower = higher priority
    
    # Constraints
    max_cost: Optional[float] = None
    max_duration_minutes: Optional[int] = None
    allowed_domains: Optional[List[str]] = None
    blocked_content: Optional[List[str]] = None
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        """
        Evaluate policy against context.
        
        Args:
            context: Workflow context
        
        Returns:
            satisfied: Whether policy is satisfied
        """
        if not self.enabled:
            return True
        
        try:
            return self.condition(context)
        except Exception as e:
            logger.error(f"Policy {self.policy_id} evaluation failed: {e}")
            return False


@dataclass
class PolicyViolation:
    """
    Record of policy violation.
    
    Created when workflow violates a policy.
    """
    
    policy_id: str
    policy_name: str
    rule_type: PolicyRuleType
    action: ViolationAction
    
    message: str
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "policy_id": self.policy_id,
            "policy_name": self.policy_name,
            "rule_type": self.rule_type.value,
            "action": self.action.value,
            "message": self.message,
            "context": self.context,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class PolicyDecision:
    """
    Policy enforcement decision.
    
    Result of evaluating all policies against a workflow.
    """
    
    decision: PolicyDecisionType
    allowed: bool
    
    violations: List[PolicyViolation] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    evaluated_policies: int = 0
    passed_policies: int = 0
    failed_policies: int = 0
    
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "decision": self.decision.value,
            "allowed": self.allowed,
            "violations": [v.to_dict() for v in self.violations],
            "warnings": self.warnings,
            "evaluated_policies": self.evaluated_policies,
            "passed_policies": self.passed_policies,
            "failed_policies": self.failed_policies,
            "timestamp": self.timestamp.isoformat(),
        }


# ============================================================================
# POLICY ENFORCER ENGINE
# ============================================================================

class PolicyEnforcer:
    """
    Policy enforcement engine with guardrails and compliance validation.
    
    Evaluates workflows against policy rules and determines whether
    to allow, block, or escalate.
    
    Features:
        - Multiple policy rule types
        - Priority-based evaluation
        - Violation tracking
        - Configurable actions
        - Compliance reporting
    
    Thread Safety:
        Not thread-safe. Use external synchronization if needed.
    """
    
    def __init__(
        self,
        enable_enforcement: bool = True,
        default_action: ViolationAction = ViolationAction.BLOCK,
    ):
        """
        Initialize policy enforcer.
        
        Args:
            enable_enforcement: Whether to enforce policies
            default_action: Default action for violations
        """
        self.enable_enforcement = enable_enforcement
        self.default_action = default_action
        
        # Policy storage
        self.policies: Dict[str, Policy] = {}
        
        # Violation tracking
        self.violations: List[PolicyViolation] = []
        
        # Statistics
        self.stats = {
            "total_evaluations": 0,
            "total_violations": 0,
            "blocked_workflows": 0,
            "escalated_workflows": 0,
        }
        
        # Add default policies
        self._add_default_policies()
        
        logger.info(f"🛡️ Policy Enforcer initialized (enforcement={enable_enforcement})")
    
    def _add_default_policies(self):
        """Add default policy rules."""
        # Cost policy
        self.add_policy(Policy(
            policy_id="default_cost_limit",
            name="Default Cost Limit",
            rule_type=PolicyRuleType.COST,
            condition=lambda ctx: ctx.get("estimated_cost", 0) <= 100.0,
            violation_action=ViolationAction.ESCALATE,
            description="Escalate workflows costing more than $100",
            max_cost=100.0,
        ))
        
        # Time policy
        self.add_policy(Policy(
            policy_id="default_time_limit",
            name="Default Time Limit",
            rule_type=PolicyRuleType.TIME,
            condition=lambda ctx: ctx.get("estimated_duration_minutes", 0) <= 60,
            violation_action=ViolationAction.ESCALATE,
            description="Escalate workflows taking more than 60 minutes",
            max_duration_minutes=60,
        ))
        
        # PII policy
        self.add_policy(Policy(
            policy_id="pii_detection",
            name="PII Detection",
            rule_type=PolicyRuleType.CONTENT,
            condition=lambda ctx: not ctx.get("pii_detected", False),
            violation_action=ViolationAction.ESCALATE,
            description="Escalate workflows with detected PII",
            priority=10,  # High priority
        ))
        
        # Production policy
        self.add_policy(Policy(
            policy_id="production_impact",
            name="Production Impact",
            rule_type=PolicyRuleType.SAFETY,
            condition=lambda ctx: not ctx.get("affects_production", False),
            violation_action=ViolationAction.ESCALATE,
            description="Escalate workflows affecting production",
            priority=5,  # Very high priority
        ))
    
    # ========================================================================
    # POLICY MANAGEMENT
    # ========================================================================
    
    def add_policy(self, policy: Policy):
        """Add policy rule."""
        self.policies[policy.policy_id] = policy
        logger.info(f"Policy added: {policy.name} ({policy.policy_id})")
    
    def remove_policy(self, policy_id: str) -> bool:
        """Remove policy rule."""
        if policy_id in self.policies:
            del self.policies[policy_id]
            logger.info(f"Policy removed: {policy_id}")
            return True
        return False
    
    def enable_policy(self, policy_id: str) -> bool:
        """Enable policy rule."""
        if policy_id in self.policies:
            self.policies[policy_id].enabled = True
            logger.info(f"Policy enabled: {policy_id}")
            return True
        return False
    
    def disable_policy(self, policy_id: str) -> bool:
        """Disable policy rule."""
        if policy_id in self.policies:
            self.policies[policy_id].enabled = False
            logger.info(f"Policy disabled: {policy_id}")
            return True
        return False
    
    def get_policy(self, policy_id: str) -> Optional[Policy]:
        """Get policy by ID."""
        return self.policies.get(policy_id)
    
    def get_all_policies(self, rule_type: Optional[PolicyRuleType] = None) -> List[Policy]:
        """Get all policies, optionally filtered by type."""
        policies = list(self.policies.values())
        if rule_type:
            policies = [p for p in policies if p.rule_type == rule_type]
        return sorted(policies, key=lambda p: p.priority)
    
    # ========================================================================
    # POLICY VALIDATION
    # ========================================================================
    
    def validate_workflow(
        self,
        workflow_id: str,
        context: Dict[str, Any],
    ) -> PolicyDecision:
        """
        Validate workflow against all policies.
        
        Args:
            workflow_id: Workflow identifier
            context: Workflow context with relevant data
        
        Returns:
            decision: Policy decision (allow/block/escalate)
        """
        self.stats["total_evaluations"] += 1
        
        if not self.enable_enforcement:
            return PolicyDecision(
                decision=PolicyDecisionType.ALLOW,
                allowed=True,
            )
        
        # Get enabled policies sorted by priority
        policies = [p for p in self.policies.values() if p.enabled]
        policies.sort(key=lambda p: p.priority)
        
        violations = []
        warnings = []
        passed = 0
        failed = 0
        
        # Evaluate each policy
        for policy in policies:
            is_satisfied = policy.evaluate(context)
            
            if is_satisfied:
                passed += 1
            else:
                failed += 1
                
                # Create violation
                violation = PolicyViolation(
                    policy_id=policy.policy_id,
                    policy_name=policy.name,
                    rule_type=policy.rule_type,
                    action=policy.violation_action,
                    message=f"Policy violated: {policy.name} - {policy.description}",
                    context={
                        "workflow_id": workflow_id,
                        "policy_context": context,
                    },
                )
                
                if policy.violation_action == ViolationAction.WARN:
                    warnings.append(violation.message)
                elif policy.violation_action == ViolationAction.NOTIFY:
                    warnings.append(f"Notification: {violation.message}")
                else:
                    violations.append(violation)
                    self.violations.append(violation)
                    self.stats["total_violations"] += 1
        
        # Determine overall decision
        if not violations:
            decision = PolicyDecision(
                decision=PolicyDecisionType.ALLOW,
                allowed=True,
                warnings=warnings,
                evaluated_policies=len(policies),
                passed_policies=passed,
                failed_policies=failed,
            )
        else:
            # Check for blocking violations
            blocking_violations = [
                v for v in violations
                if v.action == ViolationAction.BLOCK
            ]
            
            if blocking_violations:
                decision = PolicyDecision(
                    decision=PolicyDecisionType.BLOCK,
                    allowed=False,
                    violations=violations,
                    warnings=warnings,
                    evaluated_policies=len(policies),
                    passed_policies=passed,
                    failed_policies=failed,
                )
                self.stats["blocked_workflows"] += 1
            else:
                decision = PolicyDecision(
                    decision=PolicyDecisionType.ESCALATE,
                    allowed=False,
                    violations=violations,
                    warnings=warnings,
                    evaluated_policies=len(policies),
                    passed_policies=passed,
                    failed_policies=failed,
                )
                self.stats["escalated_workflows"] += 1
        
        logger.info(
            f"Policy decision for workflow {workflow_id}: "
            f"{decision.decision.value} "
            f"(passed={passed}, failed={failed}, violations={len(violations)})"
        )
        
        return decision
    
    def validate_content(
        self,
        content: str,
        content_type: str = "text",
    ) -> tuple[bool, List[str]]:
        """
        Validate content against content policies.
        
        Args:
            content: Content to validate
            content_type: Type of content
        
        Returns:
            (allowed, violations): Validation result
        """
        context = {
            "content": content,
            "content_type": content_type,
            "content_length": len(content),
        }
        
        # Check for PII (simple heuristic)
        pii_patterns = [
            "ssn", "social security",
            "credit card", "password",
            "api key", "secret",
        ]
        pii_detected = any(pattern in content.lower() for pattern in pii_patterns)
        context["pii_detected"] = pii_detected
        
        decision = self.validate_workflow("content_validation", context)
        
        violation_messages = [v.message for v in decision.violations]
        return (decision.allowed, violation_messages)
    
    # ========================================================================
    # QUERIES
    # ========================================================================
    
    def get_violations(
        self,
        rule_type: Optional[PolicyRuleType] = None,
        limit: Optional[int] = None,
    ) -> List[PolicyViolation]:
        """Get policy violations, optionally filtered."""
        violations = self.violations
        
        if rule_type:
            violations = [v for v in violations if v.rule_type == rule_type]
        
        violations.sort(key=lambda v: v.timestamp, reverse=True)
        
        if limit:
            violations = violations[:limit]
        
        return violations
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get policy enforcer statistics."""
        return {
            **self.stats,
            "total_policies": len(self.policies),
            "enabled_policies": sum(1 for p in self.policies.values() if p.enabled),
        }


__all__ = [
    "PolicyEnforcer",
    "Policy",
    "PolicyViolation",
    "PolicyDecision",
    "PolicyRuleType",
    "ViolationAction",
    "PolicyDecisionType",
]

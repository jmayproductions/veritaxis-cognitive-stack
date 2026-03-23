"""
GovernanceCore - Policy Engine
==============================

Rule-based and policy-based governance enforcement.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable
from collections import defaultdict
import re

from .schemas import (
    PolicyRule,
    PolicyEvaluation,
    PolicyType,
    DecisionType,
    RiskLevel,
    ComplianceFramework,
)


class PolicyEngine:
    """
    Policy enforcement engine.
    
    Features:
    - Rule-based policy enforcement
    - Priority-based rule evaluation
    - Dynamic policy management
    - Compliance mapping
    - Explainable decisions
    """
    
    def __init__(self):
        """Initialize policy engine."""
        # Storage
        self._rules: Dict[str, PolicyRule] = {}
        self._rules_by_type: Dict[PolicyType, List[str]] = defaultdict(list)
        self._rules_by_priority: List[str] = []  # Sorted by priority
        
        # Custom evaluators
        self._custom_evaluators: Dict[str, Callable] = {}
        
        # Statistics
        self._stats = {
            "total_rules": 0,
            "active_rules": 0,
            "evaluations_performed": 0,
            "violations_detected": 0
        }
        
        # Lock for thread-safety
        self._lock = asyncio.Lock()
    
    async def add_rule(
        self,
        name: str,
        description: str,
        policy_type: PolicyType,
        conditions: Dict[str, Any],
        action: DecisionType = DecisionType.DENY,
        priority: int = 100,
        compliance_frameworks: Optional[List[ComplianceFramework]] = None,
        risk_level: RiskLevel = RiskLevel.MEDIUM,
        remediation: Optional[str] = None,
        escalation_target: Optional[str] = None,
        enabled: bool = True,
        tags: Optional[List[str]] = None
    ) -> PolicyRule:
        """
        Add a policy rule.
        
        Args:
            name: Rule name
            description: Rule description
            policy_type: Type of policy
            conditions: Rule conditions (dict)
            action: Action to take
            priority: Rule priority (higher = higher priority)
            compliance_frameworks: Applicable frameworks
            risk_level: Risk level
            remediation: Remediation steps
            escalation_target: Escalation target
            enabled: Rule enabled status
            tags: Rule tags
            
        Returns:
            Created policy rule
        """
        async with self._lock:
            rule = PolicyRule(
                name=name,
                description=description,
                policy_type=policy_type,
                conditions=conditions,
                action=action,
                priority=priority,
                compliance_frameworks=compliance_frameworks or [],
                risk_level=risk_level,
                remediation=remediation,
                escalation_target=escalation_target,
                enabled=enabled,
                tags=tags or []
            )
            
            # Store rule
            self._rules[rule.rule_id] = rule
            self._rules_by_type[policy_type].append(rule.rule_id)
            
            # Update priority-sorted list
            self._rebuild_priority_list()
            
            # Update statistics
            self._stats["total_rules"] += 1
            if enabled:
                self._stats["active_rules"] += 1
            
            return rule
    
    async def evaluate(
        self,
        request_id: str,
        context: Dict[str, Any],
        policy_types: Optional[List[PolicyType]] = None
    ) -> PolicyEvaluation:
        """
        Evaluate policies against context.
        
        Args:
            request_id: Request identifier
            context: Evaluation context (dict with request data)
            policy_types: Filter by policy types (None = all)
            
        Returns:
            Policy evaluation result
        """
        async with self._lock:
            evaluation = PolicyEvaluation(
                request_id=request_id,
                decision=DecisionType.ALLOW,
                risk_level=RiskLevel.LOW,
                confidence=1.0
            )
            
            # Determine rules to evaluate
            rules_to_evaluate = self._get_applicable_rules(policy_types)
            
            # Evaluate rules in priority order
            for rule_id in rules_to_evaluate:
                rule = self._rules[rule_id]
                
                if not rule.enabled:
                    continue
                
                evaluation.rules_evaluated.append(rule_id)
                
                # Evaluate rule
                triggered = await self._evaluate_rule(rule, context)
                
                if triggered:
                    evaluation.rules_triggered.append(rule_id)
                    
                    # Record violation
                    violation = {
                        "rule_id": rule_id,
                        "rule_name": rule.name,
                        "policy_type": rule.policy_type.value,
                        "risk_level": rule.risk_level.value,
                        "action": rule.action.value,
                        "remediation": rule.remediation
                    }
                    evaluation.violations.append(violation)
                    
                    # Update decision based on action
                    if rule.action == DecisionType.DENY:
                        evaluation.decision = DecisionType.DENY
                        evaluation.risk_level = max(
                            evaluation.risk_level,
                            rule.risk_level,
                            key=lambda r: list(RiskLevel).index(r)
                        )
                    elif rule.action == DecisionType.REVIEW:
                        if evaluation.decision == DecisionType.ALLOW:
                            evaluation.decision = DecisionType.REVIEW
                    elif rule.action == DecisionType.ESCALATE:
                        evaluation.decision = DecisionType.ESCALATE
                        evaluation.recommendations.append(
                            f"Escalate to {rule.escalation_target}"
                        )
                    elif rule.action == DecisionType.WARN:
                        evaluation.warnings.append(
                            f"{rule.name}: {rule.description}"
                        )
                    
                    # Add compliance status
                    for framework in rule.compliance_frameworks:
                        if framework not in evaluation.compliance_status:
                            evaluation.compliance_status[framework] = True
                        # If any rule fails, compliance fails
                        if rule.action in [DecisionType.DENY, DecisionType.REVIEW]:
                            evaluation.compliance_status[framework] = False
            
            # Generate explanation
            evaluation.explanation = self._generate_explanation(evaluation)
            
            # Update statistics
            self._stats["evaluations_performed"] += 1
            if evaluation.violations:
                self._stats["violations_detected"] += len(evaluation.violations)
            
            return evaluation
    
    async def _evaluate_rule(
        self,
        rule: PolicyRule,
        context: Dict[str, Any]
    ) -> bool:
        """
        Evaluate if rule conditions are met.
        
        Args:
            rule: Policy rule
            context: Evaluation context
            
        Returns:
            True if rule triggered
        """
        conditions = rule.conditions
        
        # Check all conditions
        for key, condition in conditions.items():
            # Get value from context
            value = context.get(key)
            
            # Evaluate condition
            if isinstance(condition, dict):
                # Operator-based condition
                operator = condition.get("operator", "equals")
                expected = condition.get("value")
                
                if operator == "equals":
                    if value != expected:
                        return False
                elif operator == "not_equals":
                    if value == expected:
                        return False
                elif operator == "greater_than":
                    if not (value and value > expected):
                        return False
                elif operator == "less_than":
                    if not (value and value < expected):
                        return False
                elif operator == "contains":
                    if not (value and expected in str(value)):
                        return False
                elif operator == "regex":
                    if not (value and re.match(expected, str(value))):
                        return False
                elif operator == "in":
                    if not (value and value in expected):
                        return False
                elif operator == "custom":
                    # Use custom evaluator
                    evaluator_name = condition.get("evaluator")
                    evaluator = self._custom_evaluators.get(evaluator_name)
                    if evaluator:
                        if not evaluator(value, expected, context):
                            return False
            else:
                # Simple equality check
                if value != condition:
                    return False
        
        return True
    
    def _get_applicable_rules(
        self,
        policy_types: Optional[List[PolicyType]] = None
    ) -> List[str]:
        """Get list of applicable rule IDs in priority order."""
        if not policy_types:
            return self._rules_by_priority
        
        # Filter by policy type
        applicable = []
        for rule_id in self._rules_by_priority:
            rule = self._rules[rule_id]
            if rule.policy_type in policy_types:
                applicable.append(rule_id)
        
        return applicable
    
    def _rebuild_priority_list(self):
        """Rebuild priority-sorted rule list."""
        self._rules_by_priority = sorted(
            self._rules.keys(),
            key=lambda rid: self._rules[rid].priority,
            reverse=True  # Higher priority first
        )
    
    def _generate_explanation(
        self,
        evaluation: PolicyEvaluation
    ) -> str:
        """Generate human-readable explanation."""
        if evaluation.decision == DecisionType.ALLOW:
            if not evaluation.violations:
                return "Request allowed: No policy violations detected."
            else:
                return f"Request allowed with {len(evaluation.warnings)} warnings."
        elif evaluation.decision == DecisionType.DENY:
            violations = len(evaluation.violations)
            return f"Request denied: {violations} policy violation(s) detected."
        elif evaluation.decision == DecisionType.REVIEW:
            return "Request requires human review based on policy evaluation."
        elif evaluation.decision == DecisionType.ESCALATE:
            return "Request escalated for further review."
        else:
            return f"Request processed with decision: {evaluation.decision.value}"
    
    async def register_custom_evaluator(
        self,
        name: str,
        evaluator: Callable[[Any, Any, Dict], bool]
    ):
        """
        Register custom condition evaluator.
        
        Args:
            name: Evaluator name
            evaluator: Callable that returns bool
        """
        async with self._lock:
            self._custom_evaluators[name] = evaluator
    
    async def get_rule(self, rule_id: str) -> Optional[PolicyRule]:
        """Get rule by ID."""
        async with self._lock:
            return self._rules.get(rule_id)
    
    async def update_rule(
        self,
        rule_id: str,
        enabled: Optional[bool] = None,
        priority: Optional[int] = None,
        conditions: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Update rule properties."""
        async with self._lock:
            rule = self._rules.get(rule_id)
            if not rule:
                return False
            
            if enabled is not None:
                old_enabled = rule.enabled
                rule.enabled = enabled
                if old_enabled != enabled:
                    if enabled:
                        self._stats["active_rules"] += 1
                    else:
                        self._stats["active_rules"] -= 1
            
            if priority is not None:
                rule.priority = priority
                self._rebuild_priority_list()
            
            if conditions is not None:
                rule.conditions = conditions
            
            return True
    
    async def remove_rule(self, rule_id: str) -> bool:
        """Remove a rule."""
        async with self._lock:
            rule = self._rules.pop(rule_id, None)
            if not rule:
                return False
            
            # Remove from indexes
            if rule_id in self._rules_by_type[rule.policy_type]:
                self._rules_by_type[rule.policy_type].remove(rule_id)
            
            self._rebuild_priority_list()
            
            # Update statistics
            self._stats["total_rules"] -= 1
            if rule.enabled:
                self._stats["active_rules"] -= 1
            
            return True
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get policy engine statistics."""
        return dict(self._stats)

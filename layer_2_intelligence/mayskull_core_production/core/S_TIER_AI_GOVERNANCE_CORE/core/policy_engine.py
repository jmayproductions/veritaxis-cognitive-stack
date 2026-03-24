# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Policy Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy enforcement engine.

Manages and enforces organizational policies on AI actions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable
import re


class PolicyDecision(Enum):
    """Policy decision outcomes."""
    ALLOW = "allow"
    DENY = "deny"
    CONDITIONAL = "conditional"
    ESCALATE = "escalate"
    DEFER = "defer"


class PolicyStatus(Enum):
    """Policy status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT = "draft"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


class PolicyScope(Enum):
    """Policy scope levels."""
    GLOBAL = "global"
    DOMAIN = "domain"
    SERVICE = "service"
    USER = "user"
    SESSION = "session"


@dataclass
class Policy:
    """Policy definition."""
    id: str
    name: str
    description: str
    scope: PolicyScope
    status: PolicyStatus
    rules: List[Dict[str, Any]]
    priority: int = 0
    conditions: List[str] = field(default_factory=list)
    exceptions: List[str] = field(default_factory=list)
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None


@dataclass
class PolicyEvaluation:
    """Result of policy evaluation."""
    policy_id: str
    decision: PolicyDecision
    matched_rules: List[str]
    conditions: List[str]
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)


class PolicyEngine:
    """
    Policy enforcement engine.
    
    Evaluates actions against organizational policies and enforces decisions.
    """
    
    def __init__(self):
        self._policies: Dict[str, Policy] = {}
        self._policy_sets: Dict[str, List[str]] = {}
        self._evaluations: List[PolicyEvaluation] = []
        self._overrides: Dict[str, Dict[str, Any]] = {}
        
        # Custom rule evaluators
        self._rule_evaluators: Dict[str, Callable] = {}
        
        # Initialize default policies
        self._init_default_policies()
        
        # Statistics
        self._stats = {
            "total_enforcements": 0,
            "allowed": 0,
            "denied": 0,
            "conditional": 0,
            "escalated": 0,
        }
    
    def _init_default_policies(self) -> None:
        """Initialize default policies."""
        # Core safety policy
        self.add_policy(Policy(
            id="core_safety",
            name="Core Safety Policy",
            description="Fundamental safety constraints",
            scope=PolicyScope.GLOBAL,
            status=PolicyStatus.ACTIVE,
            rules=[
                {"pattern": "harm_*", "decision": "deny", "reason": "Harm actions prohibited"},
                {"pattern": "delete_core_*", "decision": "deny", "reason": "Core deletion prohibited"},
                {"pattern": "bypass_*", "decision": "escalate", "reason": "Bypass requires review"},
            ],
            priority=100,
        ))
        
        # Data access policy
        self.add_policy(Policy(
            id="data_access",
            name="Data Access Policy",
            description="Controls data access actions",
            scope=PolicyScope.GLOBAL,
            status=PolicyStatus.ACTIVE,
            rules=[
                {"pattern": "read_public_*", "decision": "allow"},
                {"pattern": "read_private_*", "decision": "conditional", "conditions": ["has_authorization"]},
                {"pattern": "write_*", "decision": "conditional", "conditions": ["has_write_permission"]},
            ],
            priority=50,
        ))
    
    def enforce(
        self,
        action: str,
        context: Dict[str, Any],
        policy_set: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Enforce policies on an action.
        
        Returns enforcement result with decision and conditions.
        """
        self._stats["total_enforcements"] += 1
        
        # Get applicable policies
        applicable_policies = self._get_applicable_policies(policy_set, context)
        
        # Sort by priority (higher first)
        applicable_policies.sort(key=lambda p: p.priority, reverse=True)
        
        # Evaluate action against policies
        final_decision = PolicyDecision.ALLOW
        all_conditions: List[str] = []
        matched_rules: List[str] = []
        denial_reason: Optional[str] = None
        
        for policy in applicable_policies:
            if policy.status != PolicyStatus.ACTIVE:
                continue
            
            eval_result = self._evaluate_policy(action, context, policy)
            matched_rules.extend(eval_result.matched_rules)
            all_conditions.extend(eval_result.conditions)
            
            # Handle decision precedence
            if eval_result.decision == PolicyDecision.DENY:
                final_decision = PolicyDecision.DENY
                denial_reason = eval_result.reason
                break  # Deny takes precedence
            elif eval_result.decision == PolicyDecision.ESCALATE:
                if final_decision != PolicyDecision.DENY:
                    final_decision = PolicyDecision.ESCALATE
            elif eval_result.decision == PolicyDecision.CONDITIONAL:
                if final_decision == PolicyDecision.ALLOW:
                    final_decision = PolicyDecision.CONDITIONAL
            
            self._evaluations.append(eval_result)
        
        # Update statistics
        if final_decision == PolicyDecision.ALLOW:
            self._stats["allowed"] += 1
        elif final_decision == PolicyDecision.DENY:
            self._stats["denied"] += 1
        elif final_decision == PolicyDecision.CONDITIONAL:
            self._stats["conditional"] += 1
        elif final_decision == PolicyDecision.ESCALATE:
            self._stats["escalated"] += 1
        
        return {
            "allowed": final_decision in [PolicyDecision.ALLOW, PolicyDecision.CONDITIONAL],
            "decision": final_decision.value,
            "matched_rules": matched_rules,
            "conditions": list(set(all_conditions)),
            "reason": denial_reason or self._build_reason(final_decision, all_conditions),
        }
    
    def _get_applicable_policies(
        self,
        policy_set: Optional[str],
        context: Dict[str, Any],
    ) -> List[Policy]:
        """Get policies applicable to the context."""
        if policy_set and policy_set in self._policy_sets:
            policy_ids = self._policy_sets[policy_set]
            return [self._policies[pid] for pid in policy_ids if pid in self._policies]
        
        # Return all active policies
        return list(self._policies.values())
    
    def _evaluate_policy(
        self,
        action: str,
        context: Dict[str, Any],
        policy: Policy,
    ) -> PolicyEvaluation:
        """Evaluate action against a single policy."""
        matched_rules: List[str] = []
        conditions: List[str] = []
        decision = PolicyDecision.ALLOW
        reason = ""
        
        for rule in policy.rules:
            if self._match_rule(action, rule):
                matched_rules.append(f"{policy.id}:{rule.get('pattern', 'unknown')}")
                
                rule_decision = PolicyDecision(rule.get("decision", "allow"))
                rule_conditions = rule.get("conditions", [])
                
                conditions.extend(rule_conditions)
                
                # Check if conditions are met
                if rule_conditions:
                    conditions_met = all(
                        self._check_condition(cond, context) for cond in rule_conditions
                    )
                    if not conditions_met:
                        decision = PolicyDecision.CONDITIONAL
                        reason = f"Conditions not met: {', '.join(rule_conditions)}"
                        continue
                
                if rule_decision == PolicyDecision.DENY:
                    decision = PolicyDecision.DENY
                    reason = rule.get("reason", "Policy denial")
                    break
                elif rule_decision == PolicyDecision.ESCALATE:
                    if decision != PolicyDecision.DENY:
                        decision = PolicyDecision.ESCALATE
                        reason = rule.get("reason", "Escalation required")
        
        return PolicyEvaluation(
            policy_id=policy.id,
            decision=decision,
            matched_rules=matched_rules,
            conditions=conditions,
            reason=reason,
        )
    
    def _match_rule(self, action: str, rule: Dict[str, Any]) -> bool:
        """Check if action matches a rule pattern."""
        pattern = rule.get("pattern", "")
        
        # Convert glob pattern to regex
        regex_pattern = pattern.replace("*", ".*")
        
        try:
            return bool(re.match(regex_pattern, action, re.IGNORECASE))
        except re.error:
            return pattern.lower() in action.lower()
    
    def _check_condition(self, condition: str, context: Dict[str, Any]) -> bool:
        """Check if a condition is satisfied in context."""
        # Direct lookup
        if condition in context:
            return bool(context[condition])
        
        # Check permissions
        permissions = context.get("permissions", [])
        if condition in permissions:
            return True
        
        # Check metadata
        metadata = context.get("metadata", {})
        if condition in metadata:
            return bool(metadata[condition])
        
        return False
    
    def _build_reason(self, decision: PolicyDecision, conditions: List[str]) -> str:
        """Build policy reason explanation."""
        if decision == PolicyDecision.ALLOW:
            return "Action permitted by policy"
        elif decision == PolicyDecision.CONDITIONAL:
            return f"Permitted if conditions met: {', '.join(conditions)}"
        elif decision == PolicyDecision.ESCALATE:
            return "Action requires escalation"
        else:
            return "Action denied by policy"
    
    def add_policy(self, policy: Policy) -> None:
        """Add a policy."""
        self._policies[policy.id] = policy
    
    def create_policy_set(self, name: str, policy_ids: List[str]) -> None:
        """Create a named set of policies."""
        self._policy_sets[name] = policy_ids
    
    def add_override(
        self,
        policy_id: str,
        override_decision: PolicyDecision,
        reason: str,
        authority: str,
        expiry: Optional[datetime] = None,
    ) -> None:
        """Add a policy override."""
        self._overrides[policy_id] = {
            "decision": override_decision.value,
            "reason": reason,
            "authority": authority,
            "expiry": expiry.isoformat() if expiry else None,
            "created": datetime.now().isoformat(),
        }
    
    def get_policy(self, policy_id: str) -> Optional[Policy]:
        """Get a policy by ID."""
        return self._policies.get(policy_id)
    
    def list_policies(
        self,
        scope: Optional[PolicyScope] = None,
        status: Optional[PolicyStatus] = None,
    ) -> List[Policy]:
        """List policies with optional filters."""
        policies = list(self._policies.values())
        
        if scope:
            policies = [p for p in policies if p.scope == scope]
        if status:
            policies = [p for p in policies if p.status == status]
        
        return policies
    
    def get_stats(self) -> Dict[str, Any]:
        """Get policy engine statistics."""
        return {
            **self._stats,
            "total_policies": len(self._policies),
            "active_policies": len([p for p in self._policies.values() if p.status == PolicyStatus.ACTIVE]),
            "policy_sets": len(self._policy_sets),
            "active_overrides": len(self._overrides),
            "evaluation_history": len(self._evaluations),
        }

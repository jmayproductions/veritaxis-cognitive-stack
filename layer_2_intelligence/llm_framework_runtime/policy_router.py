"""
PolicyRouter - Doctrine Enforcement
====================================

Where governance becomes executable.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class PolicyDecision(Enum):
    """Policy decision outcomes."""
    ALLOW = "allow"
    BLOCK = "block"
    REROUTE = "reroute"
    DOWNGRADE = "downgrade"
    ESCALATE = "escalate"


@dataclass
class PolicyResult:
    """Result of policy evaluation."""
    decision: PolicyDecision
    reason: str = ""
    reroute_to: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Policy:
    """A single policy rule."""
    name: str
    condition: Callable  # (node, context) -> bool
    action: PolicyDecision
    reason: str = ""
    reroute_to: Optional[str] = None
    priority: int = 0  # Higher = evaluated first
    enabled: bool = True


class PolicyRouter:
    """
    Doctrine enforcement engine.
    
    Decides:
    - What can run
    - What must be blocked
    - What must be rerouted
    - What requires escalation
    """
    
    def __init__(self):
        self.policies: List[Policy] = []
        self._blocked_reasons: List[str] = []
    
    def add_policy(self, policy: Policy) -> None:
        """Add a policy rule.
        
        RT-007: Validate condition is callable.
        """
        # RT-007: Validate condition is callable
        if not callable(policy.condition):
            from core.exceptions import InputValidationError
            raise InputValidationError(
                f"Policy condition must be callable, got {type(policy.condition).__name__}"
            )
        self.policies.append(policy)
        self.policies.sort(key=lambda p: -p.priority)
    
    def add_block_policy(
        self,
        name: str,
        condition: Callable,
        reason: str,
        priority: int = 0
    ) -> None:
        """Add a blocking policy."""
        self.add_policy(Policy(
            name=name,
            condition=condition,
            action=PolicyDecision.BLOCK,
            reason=reason,
            priority=priority
        ))
    
    def add_reroute_policy(
        self,
        name: str,
        condition: Callable,
        reroute_to: str,
        reason: str = "",
        priority: int = 0
    ) -> None:
        """Add a rerouting policy."""
        self.add_policy(Policy(
            name=name,
            condition=condition,
            action=PolicyDecision.REROUTE,
            reason=reason,
            reroute_to=reroute_to,
            priority=priority
        ))
    
    def add_escalation_policy(
        self,
        name: str,
        condition: Callable,
        reason: str = "",
        priority: int = 0
    ) -> None:
        """Add an escalation policy."""
        self.add_policy(Policy(
            name=name,
            condition=condition,
            action=PolicyDecision.ESCALATE,
            reason=reason,
            priority=priority
        ))
    
    def evaluate(self, node: Any, context: Any) -> PolicyResult:
        """Evaluate all policies for a node."""
        for policy in self.policies:
            if not policy.enabled:
                continue
            
            try:
                if policy.condition(node, context):
                    logger.debug(f"Policy '{policy.name}' triggered: {policy.action.value}")
                    return PolicyResult(
                        decision=policy.action,
                        reason=policy.reason or f"Policy '{policy.name}' triggered",
                        reroute_to=policy.reroute_to,
                        metadata={"policy_name": policy.name}
                    )
            except Exception as e:
                logger.warning(f"Policy '{policy.name}' evaluation failed: {e}")
        
        return PolicyResult(decision=PolicyDecision.ALLOW)
    
    def allow(self, node: Any, context: Any) -> bool:
        """Check if node execution is allowed."""
        result = self.evaluate(node, context)
        return result.decision == PolicyDecision.ALLOW
    
    def reroute(self, node: Any, context: Any) -> Optional[str]:
        """Get reroute target if policy requires it."""
        result = self.evaluate(node, context)
        if result.decision == PolicyDecision.REROUTE:
            return result.reroute_to
        return None
    
    def block(self, reason: str) -> None:
        """Record a block reason."""
        self._blocked_reasons.append(reason)
        logger.info(f"Policy block: {reason}")
    
    def get_blocked_reasons(self) -> List[str]:
        """Get all block reasons."""
        return self._blocked_reasons.copy()
    
    def clear_blocks(self) -> None:
        """Clear blocked reasons."""
        self._blocked_reasons.clear()


# Pre-built policy conditions

def low_confidence_in_legal_mode(node, context) -> bool:
    """Block low-confidence models in legal mode."""
    if context.mode.value == "conservative":
        if hasattr(node, 'min_confidence'):
            return node.min_confidence < context.confidence_floor
    return False


def high_risk_threshold(node, context) -> bool:
    """Require escalation above risk threshold."""
    risk = context.get_signal("current_risk", 0.0)
    return risk > context.risk_tolerance


def adversarial_detection(node, context) -> bool:
    """Block tools under adversarial detection."""
    return context.has_flag("adversarial_detected")


def budget_exhausted(node, context) -> bool:
    """Block if budget is exhausted."""
    return context.is_cost_exhausted() or context.is_time_exhausted()


def create_default_router() -> PolicyRouter:
    """Create router with sensible defaults."""
    router = PolicyRouter()
    
    router.add_block_policy(
        name="budget_exhausted",
        condition=budget_exhausted,
        reason="Budget exhausted",
        priority=100
    )
    
    router.add_block_policy(
        name="adversarial_block",
        condition=adversarial_detection,
        reason="Adversarial activity detected",
        priority=90
    )
    
    router.add_escalation_policy(
        name="high_risk_escalation",
        condition=high_risk_threshold,
        reason="Risk threshold exceeded",
        priority=80
    )
    
    return router

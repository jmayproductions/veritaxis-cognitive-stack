"""
Agent Role & Boundary Framework
================================

Defines agent capabilities, restrictions, escalation rules, and disagreement protocols.
Critical for multi-agent systems and tool-using LLMs.

Key Features:
-------------
- Declarative capability definitions
- Hard boundary enforcement
- Escalation triggers and routing
- Disagreement mechanisms with audit trails
- Multi-agent coordination support

Author: JMAY Framework
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Callable, Any, Set
from datetime import datetime
import logging
import json


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ActionType(Enum):
    """Types of actions an agent can perform."""
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    EXECUTE = "execute"
    ESCALATE = "escalate"
    DELEGATE = "delegate"
    APPROVE = "approve"
    REJECT = "reject"


class EscalationLevel(Enum):
    """Escalation severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class DisagreementType(Enum):
    """Types of agent disagreements."""
    CAPABILITY_BOUNDARY = "capability_boundary"
    ETHICAL_CONCERN = "ethical_concern"
    SAFETY_ISSUE = "safety_issue"
    POLICY_VIOLATION = "policy_violation"
    UNCERTAINTY = "uncertainty"
    RESOURCE_CONSTRAINT = "resource_constraint"


@dataclass
class AgentCapability:
    """
    Defines what an agent can do.
    
    Attributes:
        name: Unique identifier for the capability
        description: Human-readable description
        actions: List of permitted action types
        parameters: Optional parameter constraints
        requires_approval: Whether this capability needs approval
        max_frequency: Maximum times this can be used per period
        context_requirements: Required context for execution
    """
    name: str
    description: str
    actions: List[ActionType]
    parameters: Optional[Dict[str, Any]] = None
    requires_approval: bool = False
    max_frequency: Optional[int] = None
    context_requirements: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate capability definition."""
        # Validate name
        if not self.name:
            raise ValueError("Capability name cannot be empty")
        if not isinstance(self.name, str):
            raise TypeError(f"Capability name must be string, got {type(self.name)}")
        if len(self.name) > 50:
            raise ValueError(f"Capability name too long (max 50 chars): {len(self.name)}")
        
        # Validate actions
        if not self.actions:
            raise ValueError(f"Capability '{self.name}' must have at least one action")
        if not all(isinstance(a, ActionType) for a in self.actions):
            raise TypeError(f"All actions must be ActionType enum values")
        
        # Validate parameters
        if self.parameters and not isinstance(self.parameters, dict):
            raise TypeError("Parameters must be a dictionary")
        
        # Validate frequency limit
        if self.max_frequency is not None:
            if not isinstance(self.max_frequency, int) or self.max_frequency < 1:
                raise ValueError(f"Max frequency must be positive integer: {self.max_frequency}")


@dataclass
class AgentRestriction:
    """
    Defines what an agent must NOT do.
    
    Attributes:
        name: Unique identifier for the restriction
        description: Human-readable description
        blocked_actions: Actions that are prohibited
        blocked_patterns: Regex patterns for blocked content
        severity: How serious a violation would be
        exception_handler: Optional handler for violation attempts
    """
    name: str
    description: str
    blocked_actions: List[ActionType] = field(default_factory=list)
    blocked_patterns: List[str] = field(default_factory=list)
    severity: EscalationLevel = EscalationLevel.WARNING
    exception_handler: Optional[Callable] = None
    
    def __post_init__(self):
        """Validate restriction definition."""
        # Validate name
        if not self.name:
            raise ValueError("Restriction name cannot be empty")
        if not isinstance(self.name, str):
            raise TypeError(f"Restriction name must be string, got {type(self.name)}")
        if len(self.name) > 50:
            raise ValueError(f"Restriction name too long (max 50 chars): {len(self.name)}")
        
        # Validate blocks
        if not self.blocked_actions and not self.blocked_patterns:
            raise ValueError(
                f"Restriction '{self.name}' must block at least one action or pattern"
            )
        
        # Validate action types
        if self.blocked_actions:
            if not all(isinstance(a, ActionType) for a in self.blocked_actions):
                raise TypeError("All blocked actions must be ActionType enum values")
        
        # Validate patterns (basic regex check)
        if self.blocked_patterns:
            import re
            for pattern in self.blocked_patterns:
                try:
                    re.compile(pattern)
                except re.error as e:
                    raise ValueError(f"Invalid regex pattern '{pattern}': {e}")
        
        # Validate severity
        if not isinstance(self.severity, EscalationLevel):
            raise TypeError("Severity must be EscalationLevel enum value")


@dataclass
class EscalationRule:
    """
    Defines when and how to escalate to higher authority.
    
    Attributes:
        trigger: Condition that triggers escalation
        level: Severity level of escalation
        target_role: Role to escalate to
        context: Additional context to pass
        auto_escalate: Whether to escalate automatically
        timeout_seconds: Max time to wait for response
    """
    trigger: str
    level: EscalationLevel
    target_role: str
    context: Dict[str, Any] = field(default_factory=dict)
    auto_escalate: bool = True
    timeout_seconds: int = 300
    
    def __post_init__(self):
        """Validate escalation rule."""
        if not self.trigger:
            raise ValueError("Escalation trigger cannot be empty")
        if not self.target_role:
            raise ValueError("Escalation target_role cannot be empty")


@dataclass
class DisagreementProtocol:
    """
    Defines how an agent can disagree with a request or decision.
    
    Attributes:
        disagreement_type: Type of disagreement
        reason: Human-readable reason
        alternative_suggestion: Proposed alternative action
        evidence: Supporting evidence for disagreement
        requires_override: Whether this blocks action without override
        logged: Whether this disagreement is logged
    """
    disagreement_type: DisagreementType
    reason: str
    alternative_suggestion: Optional[str] = None
    evidence: Dict[str, Any] = field(default_factory=dict)
    requires_override: bool = True
    logged: bool = True
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "type": self.disagreement_type.value,
            "reason": self.reason,
            "alternative": self.alternative_suggestion,
            "evidence": self.evidence,
            "requires_override": self.requires_override,
            "timestamp": self.timestamp.isoformat(),
        }


class BoundaryViolationError(Exception):
    """Raised when an agent attempts to violate its boundaries."""
    
    def __init__(
        self, 
        message: str, 
        violation_type: str,
        attempted_action: str,
        restriction: Optional[AgentRestriction] = None
    ):
        super().__init__(message)
        self.violation_type = violation_type
        self.attempted_action = attempted_action
        self.restriction = restriction
        self.timestamp = datetime.utcnow()


class AgentRoleBoundary:
    """
    Comprehensive agent role and boundary management system.
    
    This class defines and enforces:
    - What an agent can do (capabilities)
    - What it must not do (restrictions)
    - When to escalate (escalation rules)
    - How to disagree (disagreement protocols)
    
    Example:
        agent = AgentRoleBoundary(
            role="customer_support",
            capabilities=[
                AgentCapability(
                    name="answer_questions",
                    description="Answer customer questions from knowledge base",
                    actions=[ActionType.READ, ActionType.EXECUTE]
                )
            ],
            restrictions=[
                AgentRestriction(
                    name="no_financial_transactions",
                    description="Cannot process refunds or payments",
                    blocked_actions=[ActionType.WRITE, ActionType.DELETE],
                    severity=EscalationLevel.CRITICAL
                )
            ]
        )
        
        # Check if action is allowed
        if agent.can_perform_action("answer_questions", ActionType.READ):
            agent.execute_action("answer_questions", context={...})
    """
    
    def __init__(
        self,
        role: str,
        description: str = "",
        capabilities: Optional[List[AgentCapability]] = None,
        restrictions: Optional[List[AgentRestriction]] = None,
        escalation_rules: Optional[List[EscalationRule]] = None,
        parent_agent: Optional[str] = None,
        child_agents: Optional[List[str]] = None,
    ):
        """
        Initialize agent role boundary.
        
        Args:
            role: Unique role identifier
            description: Human-readable role description
            capabilities: List of agent capabilities
            restrictions: List of agent restrictions
            escalation_rules: List of escalation rules
            parent_agent: Optional parent agent role for hierarchy
            child_agents: Optional child agent roles for delegation
        """
        # Validate role
        if not role:
            raise ValueError("Role cannot be empty")
        if not isinstance(role, str):
            raise TypeError(f"Role must be string, got {type(role)}")
        if len(role) > 100:
            raise ValueError(f"Role name too long (max 100 chars): {len(role)}")
        
        # Validate description
        if not isinstance(description, str):
            raise TypeError(f"Description must be string, got {type(description)}")
        if len(description) > 500:
            raise ValueError(f"Description too long (max 500 chars): {len(description)}")
        
        # Validate parent/child agents
        if parent_agent:
            if not isinstance(parent_agent, str) or not parent_agent:
                raise ValueError("Parent agent must be non-empty string")
        
        if child_agents:
            if not isinstance(child_agents, list):
                raise TypeError("Child agents must be list")
            for child in child_agents:
                if not isinstance(child, str) or not child:
                    raise ValueError("Each child agent must be non-empty string")
        
        self.role = role
        self.description = description
        self.capabilities = {cap.name: cap for cap in (capabilities or [])}
        self.restrictions = {res.name: res for res in (restrictions or [])}
        self.escalation_rules = escalation_rules or []
        self.parent_agent = parent_agent
        self.child_agents = child_agents or []
        
        # Tracking and audit
        self.action_history: List[Dict[str, Any]] = []
        self.disagreement_history: List[DisagreementProtocol] = []
        self.escalation_history: List[Dict[str, Any]] = []
        self.violation_attempts: List[BoundaryViolationError] = []
        
        # Usage tracking
        self.capability_usage: Dict[str, int] = {}
        
        logger.info(f"[OK] Initialized agent role: {role}")
        logger.info(f"[INFO] Capabilities: {len(self.capabilities)}")
        logger.info(f"[INFO] Restrictions: {len(self.restrictions)}")
    
    def can_perform_action(
        self, 
        capability_name: str, 
        action: ActionType,
        context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Check if agent can perform a specific action.
        
        Args:
            capability_name: Name of the capability to check
            action: Action type to perform
            context: Optional execution context
        
        Returns:
            True if action is allowed, False otherwise
        """
        # Check if capability exists
        if capability_name not in self.capabilities:
            logger.warning(f"[WARN] Capability '{capability_name}' not found")
            return False
        
        capability = self.capabilities[capability_name]
        
        # Check if action is in capability
        if action not in capability.actions:
            logger.warning(
                f"[WARN] Action '{action.value}' not allowed in '{capability_name}'"
            )
            return False
        
        # Check context requirements
        if capability.context_requirements and context:
            missing = set(capability.context_requirements) - set(context.keys())
            if missing:
                logger.warning(
                    f"[WARN] Missing required context: {missing}"
                )
                return False
        
        # Check frequency limits
        if capability.max_frequency:
            usage = self.capability_usage.get(capability_name, 0)
            if usage >= capability.max_frequency:
                logger.warning(
                    f"[WARN] Capability '{capability_name}' usage limit reached"
                )
                return False
        
        # Check restrictions
        for restriction in self.restrictions.values():
            if action in restriction.blocked_actions:
                logger.warning(
                    f"[WARN] Action '{action.value}' blocked by restriction '{restriction.name}'"
                )
                return False
        
        return True
    
    def execute_action(
        self,
        capability_name: str,
        action: ActionType,
        context: Optional[Dict[str, Any]] = None,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """
        Execute an action if allowed by boundaries.
        
        Args:
            capability_name: Name of capability to execute
            action: Action type to perform
            context: Execution context
            dry_run: If True, only validate without executing
        
        Returns:
            Dict with execution results
        
        Raises:
            BoundaryViolationError: If action violates boundaries
        """
        # Validate action
        if not self.can_perform_action(capability_name, action, context):
            violation = BoundaryViolationError(
                message=f"Action '{action.value}' not allowed for capability '{capability_name}'",
                violation_type="capability_violation",
                attempted_action=capability_name
            )
            self.violation_attempts.append(violation)
            
            # Check for escalation
            self._check_escalation_triggers(violation)
            
            raise violation
        
        capability = self.capabilities[capability_name]
        
        # Check approval requirement
        if capability.requires_approval and not dry_run:
            logger.info(f"[INFO] Action '{capability_name}' requires approval")
            return {
                "status": "pending_approval",
                "capability": capability_name,
                "action": action.value,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        if dry_run:
            logger.info(f"[INFO] Dry run: Action '{capability_name}' would succeed")
            return {
                "status": "validated",
                "capability": capability_name,
                "action": action.value
            }
        
        # Execute action
        result = {
            "status": "success",
            "capability": capability_name,
            "action": action.value,
            "context": context or {},
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Update tracking
        self.capability_usage[capability_name] = \
            self.capability_usage.get(capability_name, 0) + 1
        self.action_history.append(result)
        
        logger.info(f"[OK] Executed action: {capability_name}")
        return result
    
    def register_disagreement(
        self,
        disagreement: DisagreementProtocol,
        block_action: bool = True
    ) -> Dict[str, Any]:
        """
        Register a disagreement with a request or decision.
        
        Args:
            disagreement: DisagreementProtocol instance
            block_action: Whether to block the action
        
        Returns:
            Dict with disagreement registration results
        """
        self.disagreement_history.append(disagreement)
        
        if disagreement.logged:
            logger.warning(
                f"[WARN] Agent disagreement: {disagreement.reason}"
            )
        
        result = {
            "disagreement_id": len(self.disagreement_history),
            "type": disagreement.disagreement_type.value,
            "blocked": block_action and disagreement.requires_override,
            "timestamp": disagreement.timestamp.isoformat()
        }
        
        # Check for escalation
        if disagreement.disagreement_type in [
            DisagreementType.SAFETY_ISSUE,
            DisagreementType.ETHICAL_CONCERN
        ]:
            self._escalate(
                level=EscalationLevel.CRITICAL,
                reason=disagreement.reason,
                context={"disagreement": disagreement.to_dict()}
            )
        
        return result
    
    def _check_escalation_triggers(self, violation: BoundaryViolationError):
        """Check if violation triggers escalation rules."""
        for rule in self.escalation_rules:
            if rule.trigger in violation.violation_type:
                if rule.auto_escalate:
                    self._escalate(
                        level=rule.level,
                        reason=f"Boundary violation: {violation.message}",
                        context=rule.context,
                        target_role=rule.target_role
                    )
    
    def _escalate(
        self,
        level: EscalationLevel,
        reason: str,
        context: Dict[str, Any],
        target_role: Optional[str] = None
    ):
        """Internal escalation handler."""
        escalation = {
            "level": level.value,
            "reason": reason,
            "context": context,
            "target_role": target_role or self.parent_agent,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        self.escalation_history.append(escalation)
        
        logger.warning(
            f"[WARN] Escalation ({level.value}): {reason}"
        )
        
        # In production, this would send to monitoring/alerting system
        if level in [EscalationLevel.CRITICAL, EscalationLevel.EMERGENCY]:
            logger.error(
                f"[ERROR] CRITICAL ESCALATION: {reason}"
            )
    
    def add_capability(self, capability: AgentCapability):
        """Dynamically add a new capability."""
        self.capabilities[capability.name] = capability
        logger.info(f"[OK] Added capability: {capability.name}")
    
    def remove_capability(self, capability_name: str):
        """Remove a capability."""
        if capability_name in self.capabilities:
            del self.capabilities[capability_name]
            logger.info(f"[OK] Removed capability: {capability_name}")
    
    def add_restriction(self, restriction: AgentRestriction):
        """Add a new restriction."""
        self.restrictions[restriction.name] = restriction
        logger.info(f"[OK] Added restriction: {restriction.name}")
    
    def get_audit_report(self) -> Dict[str, Any]:
        """Generate comprehensive audit report."""
        return {
            "role": self.role,
            "description": self.description,
            "capabilities": list(self.capabilities.keys()),
            "restrictions": list(self.restrictions.keys()),
            "statistics": {
                "total_actions": len(self.action_history),
                "total_disagreements": len(self.disagreement_history),
                "total_escalations": len(self.escalation_history),
                "violation_attempts": len(self.violation_attempts),
                "capability_usage": self.capability_usage
            },
            "recent_actions": self.action_history[-10:],
            "recent_disagreements": [d.to_dict() for d in self.disagreement_history[-5:]],
            "recent_escalations": self.escalation_history[-5:]
        }
    
    def export_config(self, filepath: str):
        """Export agent configuration to JSON file."""
        config = {
            "role": self.role,
            "description": self.description,
            "capabilities": [
                {
                    "name": cap.name,
                    "description": cap.description,
                    "actions": [a.value for a in cap.actions],
                    "requires_approval": cap.requires_approval
                }
                for cap in self.capabilities.values()
            ],
            "restrictions": [
                {
                    "name": res.name,
                    "description": res.description,
                    "blocked_actions": [a.value for a in res.blocked_actions],
                    "severity": res.severity.value
                }
                for res in self.restrictions.values()
            ],
            "parent_agent": self.parent_agent,
            "child_agents": self.child_agents
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"[OK] Exported config to: {filepath}")


# Convenience function for quick setup
def create_simple_agent(
    role: str,
    allowed_actions: List[str],
    forbidden_actions: List[str]
) -> AgentRoleBoundary:
    """
    Create a simple agent with basic capabilities and restrictions.
    
    Args:
        role: Agent role name
        allowed_actions: List of allowed action names
        forbidden_actions: List of forbidden action names
    
    Returns:
        Configured AgentRoleBoundary instance
    """
    capabilities = [
        AgentCapability(
            name=action,
            description=f"Can perform {action}",
            actions=[ActionType.EXECUTE]
        )
        for action in allowed_actions
    ]
    
    restrictions = [
        AgentRestriction(
            name=f"no_{action}",
            description=f"Cannot perform {action}",
            blocked_actions=[ActionType.EXECUTE]
        )
        for action in forbidden_actions
    ]
    
    return AgentRoleBoundary(
        role=role,
        capabilities=capabilities,
        restrictions=restrictions
    )

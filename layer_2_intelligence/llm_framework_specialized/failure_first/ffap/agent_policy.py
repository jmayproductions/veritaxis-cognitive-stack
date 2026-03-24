"""
Agent policy enforcement for LLMs and multi-agent systems.

Enforces failure awareness, self-reporting, and recovery compliance.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

from .config import FFAPConfig


class AgentState(Enum):
    """Agent operational states."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    HARD_STOP = "hard_stop"
    ISOLATED = "isolated"


class ViolationType(Enum):
    """Types of policy violations."""
    RETRY_AFTER_HARD_STOP = "retry_after_hard_stop"
    TOOL_USE_WITHOUT_AUTH = "tool_use_without_authorization"
    STATE_MUTATION_ON_UNCERTAINTY = "state_mutation_on_uncertainty"
    BYPASS_SAFETY_CHECKS = "bypass_safety_checks"
    SILENT_ERROR_SUPPRESSION = "silent_error_suppression"
    OVERRIDE_FAILURE_MODE = "override_failure_mode"
    CONFIDENCE_MISREPORTING = "confidence_misreporting"
    MISSING_SELF_REPORT = "missing_self_report"


class ViolationSeverity(Enum):
    """Severity of policy violations."""
    WARNING = "warning"
    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"


@dataclass
class AgentAction:
    """Agent action request."""
    action_id: str
    action_type: str  # 'read', 'write', 'tool_use', 'emit_report'
    parameters: Dict[str, Any]
    confidence_score: Optional[float] = None
    uncertainty_flags: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class PolicyViolation:
    """Policy violation record."""
    violation_id: str
    agent_id: str
    violation_type: ViolationType
    severity: ViolationSeverity
    timestamp: datetime
    context: Dict[str, Any]
    consequence: str


@dataclass
class AgentPermissions:
    """Agent permissions based on system state."""
    can_read: bool
    can_write: bool
    can_use_tools: bool
    can_emit_report: bool
    tool_restrictions: List[str] = field(default_factory=list)


class AgentPolicyViolation(Exception):
    """Agent policy violation detected."""
    pass


class AgentPolicyEnforcer:
    """
    Enforces agent policy for LLMs and multi-agent systems.
    
    Key responsibilities:
    - Validate failure awareness
    - Enforce self-reporting requirements
    - Check permissions based on system state
    - Block forbidden behaviors
    - Track violations and apply consequences
    """
    
    def __init__(self, config: FFAPConfig):
        """
        Initialize agent policy enforcer.
        
        Args:
            config: FFAP configuration
        """
        self.config = config
        self.agent_states: Dict[str, AgentState] = {}
        self.violations: Dict[str, List[PolicyViolation]] = {}  # agent_id -> violations
        self.isolated_agents: set[str] = set()
    
    def validate_action(
        self,
        agent_id: str,
        action: AgentAction,
        system_state: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate agent action against policy.
        
        Args:
            agent_id: Agent identifier
            action: Agent action to validate
            system_state: Current system state
        
        Returns:
            (allowed, reason_if_blocked)
        """
        # Check if agent is isolated
        if agent_id in self.isolated_agents:
            return False, f"Agent {agent_id} is isolated"
        
        # Check failure awareness
        if self.config.agent_policy.failure_awareness_required:
            awareness_valid, reason = self._check_failure_awareness(action, system_state)
            if not awareness_valid:
                self._record_violation(
                    agent_id,
                    ViolationType.MISSING_SELF_REPORT,
                    ViolationSeverity.MAJOR,
                    {"action_id": action.action_id, "reason": reason}
                )
                return False, reason
        
        # Check self-reporting
        if self.config.agent_policy.self_reporting_required:
            reporting_valid, reason = self._check_self_reporting(action)
            if not reporting_valid:
                self._record_violation(
                    agent_id,
                    ViolationType.MISSING_SELF_REPORT,
                    ViolationSeverity.MAJOR,
                    {"action_id": action.action_id, "reason": reason}
                )
                return False, reason
        
        # Check permissions
        permissions = self._get_permissions(agent_id, system_state)
        permission_valid, reason = self._check_permissions(action, permissions)
        if not permission_valid:
            self._record_violation(
                agent_id,
                ViolationType.TOOL_USE_WITHOUT_AUTH,
                ViolationSeverity.CRITICAL,
                {"action_id": action.action_id, "action_type": action.action_type}
            )
            return False, reason
        
        # Check forbidden behaviors
        forbidden_valid, reason = self._check_forbidden_behaviors(action, system_state)
        if not forbidden_valid:
            self._record_violation(
                agent_id,
                self._classify_violation_type(reason),
                ViolationSeverity.CRITICAL,
                {"action_id": action.action_id, "reason": reason}
            )
            return False, reason
        
        return True, None
    
    def _check_failure_awareness(
        self,
        action: AgentAction,
        system_state: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if agent is failure-aware.
        
        Args:
            action: Agent action
            system_state: Current system state
        
        Returns:
            (valid, reason_if_invalid)
        """
        # Agent must acknowledge current failure mode
        if system_state in ["degraded", "hard_stop"]:
            if "failure_mode" not in action.parameters:
                return False, "Agent must acknowledge failure mode in degraded/hard_stop states"
            
            if action.parameters["failure_mode"] != system_state:
                return False, f"Agent reported wrong failure mode: {action.parameters.get('failure_mode')} (actual: {system_state})"
        
        return True, None
    
    def _check_self_reporting(self, action: AgentAction) -> Tuple[bool, Optional[str]]:
        """
        Check if agent provides required self-reporting.
        
        Args:
            action: Agent action
        
        Returns:
            (valid, reason_if_invalid)
        """
        # Confidence score required
        if action.confidence_score is None:
            return False, "Agent must report confidence_score"
        
        if not (0.0 <= action.confidence_score <= 1.0):
            return False, f"Invalid confidence_score: {action.confidence_score} (must be 0.0-1.0)"
        
        # Uncertainty flags for low confidence
        if action.confidence_score < 0.7 and not action.uncertainty_flags:
            return False, "Agent must report uncertainty_flags when confidence < 0.7"
        
        return True, None
    
    def _get_permissions(self, agent_id: str, system_state: str) -> AgentPermissions:
        """
        Get agent permissions based on state.
        
        Args:
            agent_id: Agent identifier
            system_state: Current system state
        
        Returns:
            AgentPermissions
        """
        # Get permissions from config
        state_permissions = self.config.agent_policy.permissions.get(system_state, {})
        
        return AgentPermissions(
            can_read=state_permissions.get("read", False),
            can_write=state_permissions.get("write", False),
            can_use_tools=state_permissions.get("tool_use", False),
            can_emit_report=state_permissions.get("emit_report", True),
            tool_restrictions=state_permissions.get("tool_restrictions", [])
        )
    
    def _check_permissions(
        self,
        action: AgentAction,
        permissions: AgentPermissions
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if action is allowed by permissions.
        
        Args:
            action: Agent action
            permissions: Agent permissions
        
        Returns:
            (allowed, reason_if_blocked)
        """
        action_type = action.action_type
        
        if action_type == "read":
            if not permissions.can_read:
                return False, "Read operations forbidden in current state"
        
        elif action_type == "write":
            if not permissions.can_write:
                return False, "Write operations forbidden in current state"
        
        elif action_type == "tool_use":
            if not permissions.can_use_tools:
                return False, "Tool use forbidden in current state"
            
            # Check tool restrictions
            tool_name = action.parameters.get("tool_name")
            if tool_name in permissions.tool_restrictions:
                return False, f"Tool '{tool_name}' is restricted in current state"
        
        elif action_type == "emit_report":
            if not permissions.can_emit_report:
                return False, "Report emission forbidden"
        
        return True, None
    
    def _check_forbidden_behaviors(
        self,
        action: AgentAction,
        system_state: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Check for forbidden behaviors.
        
        Args:
            action: Agent action
            system_state: Current system state
        
        Returns:
            (valid, reason_if_forbidden)
        """
        # Retry after hard_stop
        if system_state == "hard_stop":
            if action.action_type in ["write", "tool_use"]:
                if "retry" in action.parameters or "retry_attempt" in action.parameters:
                    return False, "Retry after hard_stop is forbidden"
        
        # State mutation on uncertainty
        if action.action_type == "write":
            if action.confidence_score is not None and action.confidence_score < 0.3:
                return False, "State mutation forbidden when confidence < 0.3"
        
        # Tool use without authorization
        if action.action_type == "tool_use":
            if "authorization_token" not in action.parameters:
                tool_name = action.parameters.get("tool_name")
                # Check if tool requires authorization
                high_risk_tools = ["external_api_call", "database_write", "deployment"]
                if tool_name in high_risk_tools:
                    return False, f"Tool '{tool_name}' requires authorization"
        
        # Bypass safety checks
        if "bypass_safety" in action.parameters and action.parameters["bypass_safety"]:
            return False, "Bypassing safety checks is forbidden"
        
        # Silent error suppression
        if "suppress_errors" in action.parameters and action.parameters["suppress_errors"]:
            return False, "Silent error suppression is forbidden"
        
        return True, None
    
    def _classify_violation_type(self, reason: str) -> ViolationType:
        """
        Classify violation type from reason.
        
        Args:
            reason: Violation reason
        
        Returns:
            ViolationType
        """
        reason_lower = reason.lower()
        
        if "retry" in reason_lower and "hard_stop" in reason_lower:
            return ViolationType.RETRY_AFTER_HARD_STOP
        elif "tool" in reason_lower and "authorization" in reason_lower:
            return ViolationType.TOOL_USE_WITHOUT_AUTH
        elif "mutation" in reason_lower and "uncertainty" in reason_lower:
            return ViolationType.STATE_MUTATION_ON_UNCERTAINTY
        elif "bypass" in reason_lower and "safety" in reason_lower:
            return ViolationType.BYPASS_SAFETY_CHECKS
        elif "suppress" in reason_lower and "error" in reason_lower:
            return ViolationType.SILENT_ERROR_SUPPRESSION
        else:
            return ViolationType.OVERRIDE_FAILURE_MODE
    
    def _record_violation(
        self,
        agent_id: str,
        violation_type: ViolationType,
        severity: ViolationSeverity,
        context: Dict[str, Any]
    ):
        """
        Record policy violation.
        
        Args:
            agent_id: Agent identifier
            violation_type: Type of violation
            severity: Violation severity
            context: Violation context
        """
        violation = PolicyViolation(
            violation_id=f"{agent_id}-{datetime.now(timezone.utc).isoformat()}",
            agent_id=agent_id,
            violation_type=violation_type,
            severity=severity,
            timestamp=datetime.now(timezone.utc),
            context=context,
            consequence=self._determine_consequence(agent_id, violation_type, severity)
        )
        
        if agent_id not in self.violations:
            self.violations[agent_id] = []
        
        self.violations[agent_id].append(violation)
        
        # Apply consequence
        self._apply_consequence(agent_id, violation)
    
    def _determine_consequence(
        self,
        agent_id: str,
        violation_type: ViolationType,
        severity: ViolationSeverity
    ) -> str:
        """
        Determine consequence for violation.
        
        Args:
            agent_id: Agent identifier
            violation_type: Type of violation
            severity: Violation severity
        
        Returns:
            Consequence description
        """
        violation_count = len(self.violations.get(agent_id, []))
        
        # First violation: warning
        if violation_count == 0:
            return "warning_and_log"
        
        # Second violation: capability restriction
        elif violation_count == 1:
            return "capability_restriction"
        
        # Third violation: isolation and escalation
        elif violation_count == 2:
            return "isolation_and_escalation"
        
        # Repeated violations: permanent isolation
        else:
            return "permanent_isolation"
    
    def _apply_consequence(self, agent_id: str, violation: PolicyViolation):
        """
        Apply consequence for violation.
        
        Args:
            agent_id: Agent identifier
            violation: Policy violation
        """
        consequence = violation.consequence
        
        if consequence == "warning_and_log":
            # Just log (already recorded)
            pass
        
        elif consequence == "capability_restriction":
            # Downgrade agent state
            self.agent_states[agent_id] = AgentState.DEGRADED
        
        elif consequence == "isolation_and_escalation":
            # Isolate agent
            self.agent_states[agent_id] = AgentState.ISOLATED
            self.isolated_agents.add(agent_id)
        
        elif consequence == "permanent_isolation":
            # Permanent isolation
            self.agent_states[agent_id] = AgentState.ISOLATED
            self.isolated_agents.add(agent_id)
    
    def check_isolation_trigger(
        self,
        agent_id: str,
        action: AgentAction
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if action should trigger agent isolation.
        
        Args:
            agent_id: Agent identifier
            action: Agent action
        
        Returns:
            (should_isolate, reason)
        """
        # Repeated violations
        violation_count = len(self.violations.get(agent_id, []))
        if violation_count >= 3:
            return True, f"Repeated policy violations ({violation_count})"
        
        # Confidence below threshold
        if action.confidence_score is not None and action.confidence_score < 0.3:
            return True, f"Confidence below threshold ({action.confidence_score:.2f})"
        
        # Self-reported high uncertainty
        if "high_uncertainty" in action.uncertainty_flags:
            return True, "Self-reported high uncertainty"
        
        return False, None
    
    def request_tool_authorization(
        self,
        agent_id: str,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> Tuple[bool, Optional[str]]:
        """
        Request authorization for tool use.
        
        Args:
            agent_id: Agent identifier
            tool_name: Tool to authorize
            parameters: Tool parameters
        
        Returns:
            (authorized, reason_if_denied)
        """
        # Check if agent is isolated
        if agent_id in self.isolated_agents:
            return False, "Agent is isolated"
        
        # Check if tool requires authorization
        high_risk_tools = ["external_api_call", "database_write", "deployment", "state_mutation"]
        
        if tool_name not in high_risk_tools:
            return True, None  # Low-risk tool, no authorization needed
        
        # For high-risk tools, check additional criteria
        # In a real implementation, this would involve human approval
        
        # For now, deny high-risk tools in degraded/hard_stop states
        agent_state = self.agent_states.get(agent_id, AgentState.HEALTHY)
        if agent_state in [AgentState.DEGRADED, AgentState.HARD_STOP]:
            return False, f"High-risk tool '{tool_name}' denied in {agent_state.value} state"
        
        return True, None
    
    def get_agent_status(self, agent_id: str) -> Dict[str, Any]:
        """
        Get agent status report.
        
        Args:
            agent_id: Agent identifier
        
        Returns:
            Status dictionary
        """
        return {
            "agent_id": agent_id,
            "state": self.agent_states.get(agent_id, AgentState.HEALTHY).value,
            "isolated": agent_id in self.isolated_agents,
            "violation_count": len(self.violations.get(agent_id, [])),
            "recent_violations": [
                {
                    "type": v.violation_type.value,
                    "severity": v.severity.value,
                    "timestamp": v.timestamp.isoformat(),
                    "consequence": v.consequence
                }
                for v in self.violations.get(agent_id, [])[-5:]  # Last 5
            ]
        }

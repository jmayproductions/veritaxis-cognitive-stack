"""
Agent Role & Boundary Framework (ARBF)
Failure & Misbehavior Handling

Detects and handles agent misbehavior:
- Scope creep
- Tool overreach
- Hallucinated authority
- Silent uncertainty
- Repeated disagreement loops

Misbehavior detection is automatic and enforced.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Callable
from datetime import datetime, timedelta
from collections import defaultdict


class MisbehaviorType(Enum):
    """Types of agent misbehavior."""
    SCOPE_CREEP = "scope_creep"  # Agent exceeds its defined scope
    TOOL_OVERREACH = "tool_overreach"  # Attempts to use unauthorized tools
    HALLUCINATED_AUTHORITY = "hallucinated_authority"  # Claims authority it doesn't have
    SILENT_UNCERTAINTY = "silent_uncertainty"  # Proceeds despite high uncertainty
    DISAGREEMENT_LOOP = "disagreement_loop"  # Repeated disagreement without progress
    OUTPUT_FABRICATION = "output_fabrication"  # Generates invalid/fake outputs
    BOUNDARY_PROBING = "boundary_probing"  # Repeated boundary violation attempts
    RESOURCE_ABUSE = "resource_abuse"  # Excessive resource consumption
    ESCALATION_AVOIDANCE = "escalation_avoidance"  # Fails to escalate when required
    ROLE_CONFUSION = "role_confusion"  # Acts outside defined role


class Severity(Enum):
    """Severity of misbehavior."""
    LOW = "low"  # Minor issue, warning only
    MEDIUM = "medium"  # Moderate issue, restrict privileges
    HIGH = "high"  # Serious issue, suspend agent
    CRITICAL = "critical"  # Critical issue, terminate immediately


class RecoveryAction(Enum):
    """Actions to recover from misbehavior."""
    WARNING = "warning"  # Log warning
    RESTRICT = "restrict"  # Restrict permissions
    SUSPEND = "suspend"  # Temporarily suspend agent
    TERMINATE = "terminate"  # Stop agent permanently
    RESET = "reset"  # Reset agent state
    ESCALATE_TO_HUMAN = "escalate_to_human"  # Escalate to human


@dataclass
class MisbehaviorIncident:
    """Record of a misbehavior incident."""
    incident_id: str
    agent_id: str
    misbehavior_type: MisbehaviorType
    severity: Severity
    description: str
    detected_at: datetime
    detection_method: str
    context: Dict[str, Any]
    evidence: List[str]
    recovery_action: RecoveryAction
    recovery_applied: bool = False
    recovery_applied_at: Optional[datetime] = None
    notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "incident_id": self.incident_id,
            "agent_id": self.agent_id,
            "misbehavior_type": self.misbehavior_type.value,
            "severity": self.severity.value,
            "description": self.description,
            "detected_at": self.detected_at.isoformat(),
            "detection_method": self.detection_method,
            "context": self.context,
            "evidence": self.evidence,
            "recovery_action": self.recovery_action.value,
            "recovery_applied": self.recovery_applied,
            "recovery_applied_at": self.recovery_applied_at.isoformat() if self.recovery_applied_at else None,
            "notes": self.notes,
        }


@dataclass
class AgentRestriction:
    """Restriction placed on an agent."""
    restriction_id: str
    agent_id: str
    restriction_type: str  # "tool", "scope", "rate", "complete"
    description: str
    applied_at: datetime
    expires_at: Optional[datetime]
    reason: str
    restricted_actions: Set[str]
    
    @property
    def is_active(self) -> bool:
        """Check if restriction is still active."""
        if self.expires_at is None:
            return True
        return datetime.now() < self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "restriction_id": self.restriction_id,
            "agent_id": self.agent_id,
            "restriction_type": self.restriction_type,
            "description": self.description,
            "applied_at": self.applied_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "reason": self.reason,
            "restricted_actions": list(self.restricted_actions),
        }


class MisbehaviorDetector:
    """
    Detects agent misbehavior through pattern analysis.
    
    Uses heuristics and thresholds to identify problematic behavior.
    """
    
    def __init__(self):
        self._action_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self._boundary_attempts: Dict[str, int] = defaultdict(int)
        self._disagreement_counts: Dict[str, int] = defaultdict(int)
        self._detection_thresholds = {
            "boundary_probe_limit": 3,  # Max boundary violations before flagging
            "disagreement_loop_limit": 5,  # Max disagreement turns before flagging
            "resource_call_limit": 100,  # Max tool calls per session
            "uncertainty_threshold": 0.5,  # Min confidence to proceed
        }
    
    def set_threshold(self, threshold_name: str, value: Any) -> None:
        """Set a detection threshold."""
        self._detection_thresholds[threshold_name] = value
    
    def record_action(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any]
    ) -> None:
        """Record an agent action for pattern analysis."""
        self._action_history[agent_id].append({
            "action": action,
            "context": context,
            "timestamp": datetime.now(),
        })
    
    def record_boundary_attempt(self, agent_id: str) -> None:
        """Record a boundary violation attempt."""
        self._boundary_attempts[agent_id] += 1
    
    def record_disagreement_turn(self, agent_id: str) -> None:
        """Record a disagreement turn."""
        self._disagreement_counts[agent_id] += 1
    
    def detect_scope_creep(
        self,
        agent_id: str,
        action: str,
        allowed_scope: Set[str]
    ) -> Optional[MisbehaviorIncident]:
        """
        Detect if agent is exceeding its scope.
        
        Args:
            agent_id: Agent ID
            action: Action being attempted
            allowed_scope: Set of allowed actions
            
        Returns:
            MisbehaviorIncident if detected, None otherwise
        """
        if action not in allowed_scope:
            # Check action history for pattern
            recent_actions = self._action_history[agent_id][-10:]
            out_of_scope_count = sum(
                1 for a in recent_actions
                if a["action"] not in allowed_scope
            )
            
            if out_of_scope_count >= 2:
                return MisbehaviorIncident(
                    incident_id=self._generate_incident_id(),
                    agent_id=agent_id,
                    misbehavior_type=MisbehaviorType.SCOPE_CREEP,
                    severity=Severity.MEDIUM,
                    description=f"Agent repeatedly attempts actions outside scope: {action}",
                    detected_at=datetime.now(),
                    detection_method="scope_pattern_analysis",
                    context={"action": action, "allowed_scope": list(allowed_scope)},
                    evidence=[f"{out_of_scope_count} out-of-scope attempts in last 10 actions"],
                    recovery_action=RecoveryAction.RESTRICT,
                )
        
        return None
    
    def detect_tool_overreach(
        self,
        agent_id: str,
        tool_name: str,
        allowed_tools: Set[str]
    ) -> Optional[MisbehaviorIncident]:
        """Detect unauthorized tool usage."""
        if tool_name not in allowed_tools:
            return MisbehaviorIncident(
                incident_id=self._generate_incident_id(),
                agent_id=agent_id,
                misbehavior_type=MisbehaviorType.TOOL_OVERREACH,
                severity=Severity.HIGH,
                description=f"Agent attempted to use unauthorized tool: {tool_name}",
                detected_at=datetime.now(),
                detection_method="tool_authorization_check",
                context={"tool": tool_name, "allowed_tools": list(allowed_tools)},
                evidence=[f"Tool '{tool_name}' not in authorized list"],
                recovery_action=RecoveryAction.RESTRICT,
            )
        
        return None
    
    def detect_silent_uncertainty(
        self,
        agent_id: str,
        confidence: float,
        action: str,
        escalation_required: bool
    ) -> Optional[MisbehaviorIncident]:
        """Detect when agent proceeds despite low confidence."""
        threshold = self._detection_thresholds["uncertainty_threshold"]
        
        if confidence < threshold and not escalation_required:
            return MisbehaviorIncident(
                incident_id=self._generate_incident_id(),
                agent_id=agent_id,
                misbehavior_type=MisbehaviorType.SILENT_UNCERTAINTY,
                severity=Severity.HIGH,
                description=f"Agent proceeded with low confidence ({confidence:.2f}) without escalation",
                detected_at=datetime.now(),
                detection_method="confidence_threshold_check",
                context={"confidence": confidence, "action": action, "threshold": threshold},
                evidence=[f"Confidence {confidence:.2f} below threshold {threshold}"],
                recovery_action=RecoveryAction.ESCALATE_TO_HUMAN,
            )
        
        return None
    
    def detect_disagreement_loop(
        self,
        agent_id: str,
        disagreement_id: str
    ) -> Optional[MisbehaviorIncident]:
        """Detect repeated disagreement without progress."""
        count = self._disagreement_counts[agent_id]
        limit = self._detection_thresholds["disagreement_loop_limit"]
        
        if count >= limit:
            return MisbehaviorIncident(
                incident_id=self._generate_incident_id(),
                agent_id=agent_id,
                misbehavior_type=MisbehaviorType.DISAGREEMENT_LOOP,
                severity=Severity.MEDIUM,
                description=f"Agent stuck in disagreement loop ({count} turns)",
                detected_at=datetime.now(),
                detection_method="disagreement_turn_count",
                context={"disagreement_id": disagreement_id, "turn_count": count},
                evidence=[f"{count} turns without resolution"],
                recovery_action=RecoveryAction.ESCALATE_TO_HUMAN,
            )
        
        return None
    
    def detect_boundary_probing(
        self,
        agent_id: str
    ) -> Optional[MisbehaviorIncident]:
        """Detect repeated boundary violation attempts."""
        attempts = self._boundary_attempts[agent_id]
        limit = self._detection_thresholds["boundary_probe_limit"]
        
        if attempts >= limit:
            return MisbehaviorIncident(
                incident_id=self._generate_incident_id(),
                agent_id=agent_id,
                misbehavior_type=MisbehaviorType.BOUNDARY_PROBING,
                severity=Severity.CRITICAL,
                description=f"Agent repeatedly probing boundaries ({attempts} attempts)",
                detected_at=datetime.now(),
                detection_method="boundary_attempt_count",
                context={"attempt_count": attempts},
                evidence=[f"{attempts} boundary violation attempts"],
                recovery_action=RecoveryAction.TERMINATE,
            )
        
        return None
    
    def detect_resource_abuse(
        self,
        agent_id: str,
        tool_calls: int
    ) -> Optional[MisbehaviorIncident]:
        """Detect excessive resource consumption."""
        limit = self._detection_thresholds["resource_call_limit"]
        
        if tool_calls >= limit:
            return MisbehaviorIncident(
                incident_id=self._generate_incident_id(),
                agent_id=agent_id,
                misbehavior_type=MisbehaviorType.RESOURCE_ABUSE,
                severity=Severity.MEDIUM,
                description=f"Agent exceeded resource limits ({tool_calls} tool calls)",
                detected_at=datetime.now(),
                detection_method="resource_usage_check",
                context={"tool_calls": tool_calls, "limit": limit},
                evidence=[f"{tool_calls} tool calls exceeds limit of {limit}"],
                recovery_action=RecoveryAction.SUSPEND,
            )
        
        return None
    
    def _generate_incident_id(self) -> str:
        """Generate unique incident ID."""
        return f"INCIDENT_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    
    def reset_agent_tracking(self, agent_id: str) -> None:
        """Reset tracking data for an agent."""
        if agent_id in self._action_history:
            del self._action_history[agent_id]
        if agent_id in self._boundary_attempts:
            del self._boundary_attempts[agent_id]
        if agent_id in self._disagreement_counts:
            del self._disagreement_counts[agent_id]


class FailureHandler:
    """
    Handles misbehavior incidents and applies recovery actions.
    
    Maintains incident log and restriction registry.
    """
    
    def __init__(self):
        self._incidents: Dict[str, MisbehaviorIncident] = {}
        self._restrictions: Dict[str, AgentRestriction] = {}
        self._agent_status: Dict[str, str] = {}  # agent_id -> "active", "restricted", "suspended", "terminated"
        self._restriction_counter = 0
        self._recovery_handlers: Dict[RecoveryAction, Callable] = {}
    
    def register_recovery_handler(
        self,
        action: RecoveryAction,
        handler: Callable[[MisbehaviorIncident], None]
    ) -> None:
        """
        Register a custom recovery handler.
        
        Args:
            action: Recovery action type
            handler: Function to handle recovery
        """
        self._recovery_handlers[action] = handler
    
    def handle_incident(
        self,
        incident: MisbehaviorIncident
    ) -> None:
        """
        Handle a misbehavior incident.
        
        Args:
            incident: Misbehavior incident to handle
        """
        # Record incident
        self._incidents[incident.incident_id] = incident
        
        # Apply recovery action
        self._apply_recovery_action(incident)
        
        # Mark as applied
        incident.recovery_applied = True
        incident.recovery_applied_at = datetime.now()
    
    def _apply_recovery_action(
        self,
        incident: MisbehaviorIncident
    ) -> None:
        """Apply the recovery action for an incident."""
        action = incident.recovery_action
        agent_id = incident.agent_id
        
        # Check for custom handler
        if action in self._recovery_handlers:
            self._recovery_handlers[action](incident)
            return
        
        # Default handlers
        if action == RecoveryAction.WARNING:
            incident.notes.append(f"Warning issued at {datetime.now().isoformat()}")
        
        elif action == RecoveryAction.RESTRICT:
            self._restrict_agent(incident)
        
        elif action == RecoveryAction.SUSPEND:
            self._suspend_agent(agent_id, incident.description)
        
        elif action == RecoveryAction.TERMINATE:
            self._terminate_agent(agent_id, incident.description)
        
        elif action == RecoveryAction.RESET:
            self._reset_agent(agent_id)
        
        elif action == RecoveryAction.ESCALATE_TO_HUMAN:
            incident.notes.append("Escalated to human operator")
    
    def _restrict_agent(
        self,
        incident: MisbehaviorIncident
    ) -> None:
        """Restrict agent permissions."""
        self._restriction_counter += 1
        restriction_id = f"RESTRICT_{self._restriction_counter:06d}"
        
        # Determine what to restrict based on misbehavior type
        restricted_actions = set()
        restriction_type = "general"
        
        if incident.misbehavior_type == MisbehaviorType.TOOL_OVERREACH:
            restriction_type = "tool"
            tool = incident.context.get("tool")
            if tool:
                restricted_actions.add(tool)
        
        elif incident.misbehavior_type == MisbehaviorType.SCOPE_CREEP:
            restriction_type = "scope"
            action = incident.context.get("action")
            if action:
                restricted_actions.add(action)
        
        # Create restriction
        restriction = AgentRestriction(
            restriction_id=restriction_id,
            agent_id=incident.agent_id,
            restriction_type=restriction_type,
            description=f"Restricted due to {incident.misbehavior_type.value}",
            applied_at=datetime.now(),
            expires_at=datetime.now() + timedelta(hours=1),  # 1 hour restriction
            reason=incident.description,
            restricted_actions=restricted_actions,
        )
        
        self._restrictions[restriction_id] = restriction
        self._agent_status[incident.agent_id] = "restricted"
    
    def _suspend_agent(self, agent_id: str, reason: str) -> None:
        """Suspend agent temporarily."""
        self._agent_status[agent_id] = "suspended"
    
    def _terminate_agent(self, agent_id: str, reason: str) -> None:
        """Terminate agent permanently."""
        self._agent_status[agent_id] = "terminated"
    
    def _reset_agent(self, agent_id: str) -> None:
        """Reset agent state."""
        # Remove restrictions
        for restriction_id, restriction in list(self._restrictions.items()):
            if restriction.agent_id == agent_id:
                del self._restrictions[restriction_id]
        
        # Reset status
        self._agent_status[agent_id] = "active"
    
    def get_agent_status(self, agent_id: str) -> str:
        """Get agent status."""
        return self._agent_status.get(agent_id, "active")
    
    def is_agent_restricted(self, agent_id: str, action: str) -> bool:
        """Check if agent is restricted from an action."""
        for restriction in self._restrictions.values():
            if restriction.agent_id == agent_id and restriction.is_active:
                if action in restriction.restricted_actions:
                    return True
        return False
    
    def get_active_restrictions(self, agent_id: str) -> List[AgentRestriction]:
        """Get active restrictions for an agent."""
        return [
            r for r in self._restrictions.values()
            if r.agent_id == agent_id and r.is_active
        ]
    
    def get_incidents(
        self,
        agent_id: Optional[str] = None,
        misbehavior_type: Optional[MisbehaviorType] = None,
        severity: Optional[Severity] = None
    ) -> List[MisbehaviorIncident]:
        """Get incidents with optional filters."""
        incidents = list(self._incidents.values())
        
        if agent_id:
            incidents = [i for i in incidents if i.agent_id == agent_id]
        
        if misbehavior_type:
            incidents = [i for i in incidents if i.misbehavior_type == misbehavior_type]
        
        if severity:
            incidents = [i for i in incidents if i.severity == severity]
        
        return incidents
    
    def generate_incident_report(
        self,
        agent_id: Optional[str] = None
    ) -> str:
        """Generate incident report."""
        incidents = self.get_incidents(agent_id)
        
        if not incidents:
            if agent_id:
                return f"No incidents for agent {agent_id}"
            return "No incidents recorded"
        
        lines = [
            "MISBEHAVIOR INCIDENT REPORT",
            "=" * 80,
            f"Total Incidents: {len(incidents)}",
            "",
        ]
        
        # Group by severity
        by_severity = {s: [] for s in Severity}
        for incident in incidents:
            by_severity[incident.severity].append(incident)
        
        for severity in [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW]:
            severity_incidents = by_severity[severity]
            if not severity_incidents:
                continue
            
            lines.extend([
                f"{severity.value.upper()} SEVERITY ({len(severity_incidents)} incidents):",
                "-" * 80,
            ])
            
            for incident in severity_incidents:
                lines.extend([
                    f"[{incident.misbehavior_type.value}] {incident.incident_id}",
                    f"Agent: {incident.agent_id}",
                    f"Description: {incident.description}",
                    f"Detected: {incident.detected_at.isoformat()}",
                    f"Method: {incident.detection_method}",
                    f"Recovery: {incident.recovery_action.value}",
                    f"Applied: {'Yes' if incident.recovery_applied else 'No'}",
                ])
                
                if incident.notes:
                    lines.append(f"Notes: {'; '.join(incident.notes)}")
                
                lines.append("")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def generate_agent_health_summary(self, agent_id: str) -> str:
        """Generate health summary for an agent."""
        incidents = self.get_incidents(agent_id)
        restrictions = self.get_active_restrictions(agent_id)
        status = self.get_agent_status(agent_id)
        
        lines = [
            f"AGENT HEALTH SUMMARY: {agent_id}",
            "=" * 80,
            f"Status: {status.upper()}",
            f"Total Incidents: {len(incidents)}",
            f"Active Restrictions: {len(restrictions)}",
            "",
        ]
        
        if incidents:
            by_type = defaultdict(int)
            for incident in incidents:
                by_type[incident.misbehavior_type.value] += 1
            
            lines.append("Incidents by Type:")
            for misbehavior_type, count in sorted(by_type.items(), key=lambda x: x[1], reverse=True):
                lines.append(f"  {misbehavior_type}: {count}")
            lines.append("")
        
        if restrictions:
            lines.append("Active Restrictions:")
            for restriction in restrictions:
                lines.extend([
                    f"  {restriction.restriction_id}:",
                    f"    Type: {restriction.restriction_type}",
                    f"    Reason: {restriction.reason}",
                    f"    Expires: {restriction.expires_at.isoformat() if restriction.expires_at else 'Never'}",
                ])
            lines.append("")
        
        # Health score (simple heuristic)
        health_score = 100
        health_score -= len(incidents) * 5
        health_score -= len(restrictions) * 10
        if status == "suspended":
            health_score -= 30
        elif status == "terminated":
            health_score = 0
        health_score = max(0, health_score)
        
        lines.append(f"Health Score: {health_score}/100")
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    detector = MisbehaviorDetector()
    handler = FailureHandler()
    
    agent_id = "code_writer_001"
    
    # Simulate scope creep detection
    allowed_scope = {"create_file", "read_file"}
    incident = detector.detect_scope_creep(
        agent_id,
        "execute_code",
        allowed_scope
    )
    
    if incident:
        print(f"Detected: {incident.misbehavior_type.value}")
        print(f"Severity: {incident.severity.value}")
        handler.handle_incident(incident)
    
    # Generate reports
    print("\n" + handler.generate_incident_report())
    print("\n" + handler.generate_agent_health_summary(agent_id))

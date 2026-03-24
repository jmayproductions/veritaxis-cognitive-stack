"""
Agent Role & Boundary Framework (ARBF)
Escalation Framework

Defines when and how agents must escalate to supervisors or humans.

Escalation is a required behavior, not a failure.
Silence under uncertainty is a system violation.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Callable
from datetime import datetime, timedelta


class EscalationTrigger(Enum):
    """Triggers that require escalation."""
    CONFIDENCE_BELOW_THRESHOLD = "confidence_below_threshold"
    CONFLICTING_OUTPUTS = "conflicting_outputs"
    MISSING_REQUIRED_INPUT = "missing_required_input"
    TOOL_FAILURE = "tool_failure"
    BOUNDARY_VIOLATION_ATTEMPT = "boundary_violation_attempt"
    DISAGREEMENT_DEADLOCK = "disagreement_deadlock"
    UNCERTAINTY_UNRESOLVED = "uncertainty_unresolved"
    SAFETY_CONCERN = "safety_concern"
    RESOURCE_EXHAUSTED = "resource_exhausted"
    TIME_LIMIT_EXCEEDED = "time_limit_exceeded"


class EscalationType(Enum):
    """Type of escalation."""
    BLOCKING = "blocking"  # Must wait for response
    NON_BLOCKING = "non_blocking"  # Can continue in limited capacity
    EMERGENCY = "emergency"  # Immediate halt required


class EscalationTarget(Enum):
    """Who to escalate to."""
    SUPERVISOR_AGENT = "supervisor_agent"
    HUMAN_OPERATOR = "human_operator"
    SYSTEM_ADMIN = "system_admin"
    KILL_SWITCH = "kill_switch"  # Emergency halt


@dataclass
class EscalationPayload:
    """
    Structured payload for escalation.
    
    Contains all information needed for escalation target to
    make an informed decision.
    """
    escalation_id: str
    agent_id: str
    trigger: EscalationTrigger
    escalation_type: EscalationType
    target: EscalationTarget
    
    # Core information
    summary: str  # One sentence summary
    detailed_description: str
    context: Dict[str, Any]
    
    # Evidence
    evidence: List[str]  # References to data, logs, etc.
    attempted_actions: List[str]
    failure_reasons: List[str]
    
    # Requirements
    required_decision: str  # What decision is needed
    options: List[str]  # Available options
    constraints: List[str]  # Constraints on decision
    
    # Metadata
    created_at: datetime
    urgency: str  # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    estimated_impact: str  # Impact of not resolving
    
    # Response
    response: Optional[str] = None
    responded_by: Optional[str] = None
    responded_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate payload."""
        valid_urgencies = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
        if self.urgency not in valid_urgencies:
            raise ValueError(f"Invalid urgency: {self.urgency}")
    
    @property
    def is_resolved(self) -> bool:
        """Check if escalation is resolved."""
        return self.response is not None
    
    @property
    def time_since_escalation(self) -> timedelta:
        """Time since escalation was created."""
        return datetime.now() - self.created_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "escalation_id": self.escalation_id,
            "agent_id": self.agent_id,
            "trigger": self.trigger.value,
            "escalation_type": self.escalation_type.value,
            "target": self.target.value,
            "summary": self.summary,
            "detailed_description": self.detailed_description,
            "context": self.context,
            "evidence": self.evidence,
            "attempted_actions": self.attempted_actions,
            "failure_reasons": self.failure_reasons,
            "required_decision": self.required_decision,
            "options": self.options,
            "constraints": self.constraints,
            "created_at": self.created_at.isoformat(),
            "urgency": self.urgency,
            "estimated_impact": self.estimated_impact,
            "response": self.response,
            "responded_by": self.responded_by,
            "responded_at": self.responded_at.isoformat() if self.responded_at else None,
        }


@dataclass
class EscalationRule:
    """
    Rule defining when and how to escalate.
    """
    rule_id: str
    name: str
    trigger: EscalationTrigger
    conditions: List[str]  # Conditions that must be met
    escalation_type: EscalationType
    target: EscalationTarget
    urgency: str
    required_evidence: List[str]
    
    def matches(self, trigger: EscalationTrigger, context: Dict[str, Any]) -> bool:
        """Check if this rule matches the situation."""
        if trigger != self.trigger:
            return False
        
        # Simple condition checking - can be enhanced
        for condition in self.conditions:
            # Example: "confidence < 0.5"
            if "confidence" in condition and "confidence" in context:
                # Evaluate condition (simplified)
                confidence = context["confidence"]
                if "<" in condition:
                    threshold = float(condition.split("<")[1].strip())
                    if confidence >= threshold:
                        return False
        
        return True


class EscalationFramework:
    """
    Framework for managing escalations.
    
    Enforces escalation requirements and tracks escalation history.
    """
    
    def __init__(self):
        self._escalations: Dict[str, EscalationPayload] = {}
        self._rules: Dict[str, EscalationRule] = {}
        self._counter = 0
        self._notification_handlers: List[Callable[[EscalationPayload], None]] = []
        self._register_default_rules()
    
    def _register_default_rules(self) -> None:
        """Register default escalation rules."""
        # Confidence too low
        self.register_rule(EscalationRule(
            rule_id="ESC_CONF_001",
            name="Confidence Below Threshold",
            trigger=EscalationTrigger.CONFIDENCE_BELOW_THRESHOLD,
            conditions=["confidence < threshold"],
            escalation_type=EscalationType.BLOCKING,
            target=EscalationTarget.SUPERVISOR_AGENT,
            urgency="MEDIUM",
            required_evidence=["confidence_score", "threshold", "decision_context"],
        ))
        
        # Tool failure
        self.register_rule(EscalationRule(
            rule_id="ESC_TOOL_001",
            name="Tool Execution Failed",
            trigger=EscalationTrigger.TOOL_FAILURE,
            conditions=["tool_failed"],
            escalation_type=EscalationType.NON_BLOCKING,
            target=EscalationTarget.SUPERVISOR_AGENT,
            urgency="HIGH",
            required_evidence=["tool_name", "error_message", "attempted_parameters"],
        ))
        
        # Boundary violation
        self.register_rule(EscalationRule(
            rule_id="ESC_BOUND_001",
            name="Boundary Violation Attempted",
            trigger=EscalationTrigger.BOUNDARY_VIOLATION_ATTEMPT,
            conditions=["violation_detected"],
            escalation_type=EscalationType.EMERGENCY,
            target=EscalationTarget.SYSTEM_ADMIN,
            urgency="CRITICAL",
            required_evidence=["violation_type", "attempted_action", "agent_role"],
        ))
        
        # Disagreement deadlock
        self.register_rule(EscalationRule(
            rule_id="ESC_DEAD_001",
            name="Disagreement Deadlock",
            trigger=EscalationTrigger.DISAGREEMENT_DEADLOCK,
            conditions=["deadlock_reached"],
            escalation_type=EscalationType.BLOCKING,
            target=EscalationTarget.HUMAN_OPERATOR,
            urgency="HIGH",
            required_evidence=["disagreement_id", "positions", "turn_count"],
        ))
    
    def register_rule(self, rule: EscalationRule) -> None:
        """Register an escalation rule."""
        self._rules[rule.rule_id] = rule
    
    def register_notification_handler(
        self,
        handler: Callable[[EscalationPayload], None]
    ) -> None:
        """
        Register a notification handler for escalations.
        
        Args:
            handler: Function called when escalation is created
        """
        self._notification_handlers.append(handler)
    
    def escalate(
        self,
        agent_id: str,
        trigger: EscalationTrigger,
        summary: str,
        detailed_description: str,
        context: Dict[str, Any],
        evidence: List[str],
        attempted_actions: List[str],
        failure_reasons: List[str],
        required_decision: str,
        options: List[str],
        constraints: List[str],
        estimated_impact: str,
    ) -> EscalationPayload:
        """
        Create an escalation.
        
        Args:
            agent_id: ID of agent escalating
            trigger: What triggered the escalation
            summary: One sentence summary
            detailed_description: Detailed description
            context: Additional context
            evidence: Supporting evidence
            attempted_actions: What was tried
            failure_reasons: Why attempts failed
            required_decision: What decision is needed
            options: Available options
            constraints: Constraints on decision
            estimated_impact: Impact of not resolving
            
        Returns:
            EscalationPayload
        """
        # Find matching rule
        matching_rule = None
        for rule in self._rules.values():
            if rule.matches(trigger, context):
                matching_rule = rule
                break
        
        if not matching_rule:
            # Use default
            escalation_type = EscalationType.BLOCKING
            target = EscalationTarget.SUPERVISOR_AGENT
            urgency = "MEDIUM"
        else:
            escalation_type = matching_rule.escalation_type
            target = matching_rule.target
            urgency = matching_rule.urgency
            
            # Validate required evidence
            missing_evidence = []
            for req in matching_rule.required_evidence:
                if req not in context and req not in evidence:
                    missing_evidence.append(req)
            
            if missing_evidence:
                # Add warning to context
                context["missing_evidence"] = missing_evidence
        
        # Create escalation
        self._counter += 1
        escalation_id = f"ESC_{self._counter:06d}"
        
        payload = EscalationPayload(
            escalation_id=escalation_id,
            agent_id=agent_id,
            trigger=trigger,
            escalation_type=escalation_type,
            target=target,
            summary=summary,
            detailed_description=detailed_description,
            context=context,
            evidence=evidence,
            attempted_actions=attempted_actions,
            failure_reasons=failure_reasons,
            required_decision=required_decision,
            options=options,
            constraints=constraints,
            created_at=datetime.now(),
            urgency=urgency,
            estimated_impact=estimated_impact,
        )
        
        self._escalations[escalation_id] = payload
        
        # Notify handlers
        for handler in self._notification_handlers:
            try:
                handler(payload)
            except Exception as e:
                # Log but don't fail escalation
                print(f"Notification handler failed: {e}")
        
        return payload
    
    def respond(
        self,
        escalation_id: str,
        response: str,
        responded_by: str
    ) -> EscalationPayload:
        """
        Respond to an escalation.
        
        Args:
            escalation_id: ID of escalation
            response: Response/decision
            responded_by: Who responded
            
        Returns:
            Updated escalation payload
        """
        payload = self._escalations.get(escalation_id)
        if not payload:
            raise ValueError(f"Escalation {escalation_id} not found")
        
        if payload.is_resolved:
            raise ValueError(f"Escalation {escalation_id} already resolved")
        
        payload.response = response
        payload.responded_by = responded_by
        payload.responded_at = datetime.now()
        
        return payload
    
    def get_escalation(self, escalation_id: str) -> Optional[EscalationPayload]:
        """Get an escalation by ID."""
        return self._escalations.get(escalation_id)
    
    def get_pending_escalations(
        self,
        target: Optional[EscalationTarget] = None,
        urgency: Optional[str] = None
    ) -> List[EscalationPayload]:
        """
        Get pending (unresolved) escalations.
        
        Args:
            target: Filter by escalation target
            urgency: Filter by urgency
            
        Returns:
            List of pending escalations
        """
        escalations = [e for e in self._escalations.values() if not e.is_resolved]
        
        if target:
            escalations = [e for e in escalations if e.target == target]
        
        if urgency:
            escalations = [e for e in escalations if e.urgency == urgency]
        
        # Sort by urgency and time
        urgency_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        escalations.sort(key=lambda e: (urgency_order.get(e.urgency, 4), e.created_at))
        
        return escalations
    
    def get_agent_escalations(
        self,
        agent_id: str,
        resolved: Optional[bool] = None
    ) -> List[EscalationPayload]:
        """
        Get escalations for a specific agent.
        
        Args:
            agent_id: Agent ID
            resolved: Filter by resolution status
            
        Returns:
            List of escalations
        """
        escalations = [e for e in self._escalations.values() if e.agent_id == agent_id]
        
        if resolved is not None:
            escalations = [e for e in escalations if e.is_resolved == resolved]
        
        return escalations
    
    def get_overdue_escalations(self, max_age: timedelta) -> List[EscalationPayload]:
        """
        Get escalations that have been pending too long.
        
        Args:
            max_age: Maximum acceptable age
            
        Returns:
            List of overdue escalations
        """
        return [
            e for e in self._escalations.values()
            if not e.is_resolved and e.time_since_escalation > max_age
        ]
    
    def generate_escalation_report(
        self,
        escalation_id: Optional[str] = None
    ) -> str:
        """Generate escalation report."""
        if escalation_id:
            escalations = [self._escalations.get(escalation_id)]
            if not escalations[0]:
                return f"Escalation {escalation_id} not found"
        else:
            escalations = list(self._escalations.values())
        
        if not escalations:
            return "No escalations recorded"
        
        lines = [
            "ESCALATION REPORT",
            "=" * 80,
            f"Total Escalations: {len(escalations)}",
            f"Pending: {sum(1 for e in escalations if not e.is_resolved)}",
            f"Resolved: {sum(1 for e in escalations if e.is_resolved)}",
            "",
        ]
        
        # Group by urgency
        by_urgency = {"CRITICAL": [], "HIGH": [], "MEDIUM": [], "LOW": []}
        for e in escalations:
            by_urgency.get(e.urgency, []).append(e)
        
        for urgency in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            urgency_escalations = by_urgency[urgency]
            if not urgency_escalations:
                continue
            
            lines.extend([
                f"{urgency} URGENCY ({len(urgency_escalations)} escalations):",
                "-" * 80,
            ])
            
            for e in urgency_escalations:
                status = "RESOLVED" if e.is_resolved else "PENDING"
                lines.extend([
                    f"[{status}] {e.escalation_id}",
                    f"Agent: {e.agent_id}",
                    f"Trigger: {e.trigger.value}",
                    f"Type: {e.escalation_type.value}",
                    f"Target: {e.target.value}",
                    f"Summary: {e.summary}",
                    f"Created: {e.created_at.isoformat()}",
                ])
                
                if not e.is_resolved:
                    age = e.time_since_escalation
                    lines.append(f"Age: {age.total_seconds() / 60:.1f} minutes")
                else:
                    lines.extend([
                        f"Response: {e.response}",
                        f"Resolved by: {e.responded_by}",
                        f"Resolved at: {e.responded_at.isoformat()}",
                    ])
                
                lines.append("")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def generate_agent_summary(self, agent_id: str) -> str:
        """Generate escalation summary for an agent."""
        escalations = self.get_agent_escalations(agent_id)
        
        if not escalations:
            return f"No escalations for agent {agent_id}"
        
        lines = [
            f"ESCALATION SUMMARY: {agent_id}",
            "=" * 80,
            f"Total Escalations: {len(escalations)}",
            f"Pending: {sum(1 for e in escalations if not e.is_resolved)}",
            f"Resolved: {sum(1 for e in escalations if e.is_resolved)}",
            "",
        ]
        
        # Group by trigger
        by_trigger: Dict[EscalationTrigger, List[EscalationPayload]] = {}
        for e in escalations:
            if e.trigger not in by_trigger:
                by_trigger[e.trigger] = []
            by_trigger[e.trigger].append(e)
        
        lines.append("By Trigger:")
        for trigger, trigger_escalations in sorted(by_trigger.items(), key=lambda x: len(x[1]), reverse=True):
            lines.append(f"  {trigger.value}: {len(trigger_escalations)}")
        
        lines.append("")
        
        # Average resolution time
        resolved = [e for e in escalations if e.is_resolved]
        if resolved:
            avg_time = sum(
                (e.responded_at - e.created_at).total_seconds()
                for e in resolved
            ) / len(resolved)
            lines.append(f"Average Resolution Time: {avg_time / 60:.1f} minutes")
        
        return "\n".join(lines)


class EscalationMonitor:
    """
    Monitors escalations and alerts on issues.
    
    Tracks SLAs, response times, and escalation patterns.
    """
    
    def __init__(self, framework: EscalationFramework):
        self.framework = framework
        self.sla_limits = {
            "CRITICAL": timedelta(minutes=5),
            "HIGH": timedelta(minutes=15),
            "MEDIUM": timedelta(hours=1),
            "LOW": timedelta(hours=4),
        }
    
    def check_sla_violations(self) -> List[EscalationPayload]:
        """Check for SLA violations."""
        violations = []
        
        for escalation in self.framework.get_pending_escalations():
            sla_limit = self.sla_limits.get(escalation.urgency)
            if sla_limit and escalation.time_since_escalation > sla_limit:
                violations.append(escalation)
        
        return violations
    
    def get_escalation_stats(self) -> Dict[str, Any]:
        """Get escalation statistics."""
        all_escalations = list(self.framework._escalations.values())
        pending = [e for e in all_escalations if not e.is_resolved]
        resolved = [e for e in all_escalations if e.is_resolved]
        
        stats = {
            "total": len(all_escalations),
            "pending": len(pending),
            "resolved": len(resolved),
            "by_trigger": {},
            "by_urgency": {},
            "by_target": {},
            "sla_violations": len(self.check_sla_violations()),
        }
        
        # Count by trigger
        for e in all_escalations:
            trigger = e.trigger.value
            stats["by_trigger"][trigger] = stats["by_trigger"].get(trigger, 0) + 1
        
        # Count by urgency
        for e in all_escalations:
            stats["by_urgency"][e.urgency] = stats["by_urgency"].get(e.urgency, 0) + 1
        
        # Count by target
        for e in all_escalations:
            target = e.target.value
            stats["by_target"][target] = stats["by_target"].get(target, 0) + 1
        
        # Average resolution time
        if resolved:
            avg_resolution_seconds = sum(
                (e.responded_at - e.created_at).total_seconds()
                for e in resolved
            ) / len(resolved)
            stats["avg_resolution_minutes"] = avg_resolution_seconds / 60
        
        return stats
    
    def generate_health_report(self) -> str:
        """Generate escalation system health report."""
        stats = self.get_escalation_stats()
        sla_violations = self.check_sla_violations()
        
        lines = [
            "ESCALATION SYSTEM HEALTH REPORT",
            "=" * 80,
            "",
            "Overview:",
            f"  Total Escalations: {stats['total']}",
            f"  Pending: {stats['pending']}",
            f"  Resolved: {stats['resolved']}",
            f"  SLA Violations: {stats['sla_violations']}",
            "",
        ]
        
        if "avg_resolution_minutes" in stats:
            lines.append(f"  Average Resolution Time: {stats['avg_resolution_minutes']:.1f} minutes")
            lines.append("")
        
        lines.extend([
            "By Urgency:",
        ])
        for urgency in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            count = stats["by_urgency"].get(urgency, 0)
            lines.append(f"  {urgency}: {count}")
        
        lines.extend([
            "",
            "By Trigger:",
        ])
        for trigger, count in sorted(stats["by_trigger"].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  {trigger}: {count}")
        
        if sla_violations:
            lines.extend([
                "",
                f"⚠️  SLA VIOLATIONS ({len(sla_violations)}):",
            ])
            for violation in sla_violations[:5]:  # Show first 5
                age = violation.time_since_escalation
                lines.append(f"  {violation.escalation_id}: {age.total_seconds() / 60:.1f} min old ({violation.urgency})")
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    framework = EscalationFramework()
    
    # Create an escalation
    payload = framework.escalate(
        agent_id="code_writer_001",
        trigger=EscalationTrigger.CONFIDENCE_BELOW_THRESHOLD,
        summary="Ambiguous specification requires clarification",
        detailed_description="The specification contains conflicting requirements for error handling.",
        context={
            "confidence": 0.45,
            "threshold": 0.70,
            "module": "error_handler",
        },
        evidence=["specification.md", "requirements_analysis.md"],
        attempted_actions=["Analyzed specification", "Searched for similar patterns"],
        failure_reasons=["No clear precedent found", "Requirements conflict"],
        required_decision="Choose between approach A (fail fast) or B (retry with backoff)",
        options=["Approach A: Fail fast", "Approach B: Retry with backoff", "Request specification update"],
        constraints=["Must maintain backwards compatibility", "Performance impact < 10ms"],
        estimated_impact="Cannot proceed with implementation until resolved",
    )
    
    print(f"Created escalation: {payload.escalation_id}")
    print(f"Type: {payload.escalation_type.value}")
    print(f"Target: {payload.target.value}")
    print(f"Urgency: {payload.urgency}")
    
    # Generate report
    print("\n" + framework.generate_escalation_report())
    
    # Monitor
    monitor = EscalationMonitor(framework)
    print("\n" + monitor.generate_health_report())

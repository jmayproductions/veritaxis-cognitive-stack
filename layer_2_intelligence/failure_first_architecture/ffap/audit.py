"""
Audit and Escalation System
Structured logging, audit trails, and human escalation.
"""

import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass, field
from pathlib import Path

from .state import FailureState, StateTransition

try:
    from .contract import EscalationLevel
except ImportError:
    # Fallback for import order issues
    from enum import Enum
    
    class EscalationLevel(Enum):
        INFO = "info"
        WARNING = "warning"
        URGENT = "urgent"
        CRITICAL = "critical"


@dataclass
class AuditEvent:
    """Structured audit event for compliance and forensics."""

    event_type: str
    component: str
    timestamp: datetime
    severity: str
    details: Dict[str, Any]
    user: Optional[str] = None
    trace_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_type": self.event_type,
            "component": self.component,
            "timestamp": self.timestamp.isoformat(),
            "severity": self.severity,
            "details": self.details,
            "user": self.user,
            "trace_id": self.trace_id,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())


class AuditLogger:
    """
    Immutable audit trail for all system actions.
    Enforces recover_without_audit_log prevention.
    """

    def __init__(self, log_path: Optional[str] = None):
        self.log_path = Path(log_path) if log_path else Path("ffap_audit.jsonl")
        self._ensure_log_file()

    def _ensure_log_file(self) -> None:
        """Ensure audit log file exists."""
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.log_path.exists():
            self.log_path.touch()

    def record(self, event: AuditEvent) -> None:
        """
        Record event to immutable audit trail.
        Events are append-only and never deleted.
        """
        with open(self.log_path, "a") as f:
            f.write(event.to_json() + "\n")

    def record_state_transition(self, component: str, transition: StateTransition) -> None:
        """Record state transition to audit log."""
        event = AuditEvent(
            event_type="state_transition",
            component=component,
            timestamp=transition.timestamp,
            severity=transition.to_state.severity,
            details=transition.to_dict(),
        )
        self.record(event)

    def record_recovery_attempt(
        self,
        component: str,
        failure_mode: str,
        strategy_name: str,
        attempt_number: int,
        success: bool,
    ) -> None:
        """Record recovery attempt to audit log."""
        event = AuditEvent(
            event_type="recovery_attempt",
            component=component,
            timestamp=datetime.utcnow(),
            severity="warning" if not success else "info",
            details={
                "failure_mode": failure_mode,
                "strategy": strategy_name,
                "attempt": attempt_number,
                "success": success,
            },
        )
        self.record(event)

    def record_escalation(
        self,
        component: str,
        failure_mode: str,
        escalation_level: EscalationLevel,
        recipient: str,
        context: Dict[str, Any],
    ) -> None:
        """Record human escalation to audit log."""
        event = AuditEvent(
            event_type="escalation",
            component=component,
            timestamp=datetime.utcnow(),
            severity="critical",
            details={
                "failure_mode": failure_mode,
                "escalation_level": escalation_level.value,
                "recipient": recipient,
                "context": context,
            },
        )
        self.record(event)

    def query(
        self,
        component: Optional[str] = None,
        event_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[AuditEvent]:
        """Query audit trail with filters."""
        events = []

        with open(self.log_path, "r") as f:
            for line in f:
                if not line.strip():
                    continue

                event_dict = json.loads(line)
                event = AuditEvent(
                    event_type=event_dict["event_type"],
                    component=event_dict["component"],
                    timestamp=datetime.fromisoformat(event_dict["timestamp"]),
                    severity=event_dict["severity"],
                    details=event_dict["details"],
                    user=event_dict.get("user"),
                    trace_id=event_dict.get("trace_id"),
                )

                # Apply filters
                if component and event.component != component:
                    continue
                if event_type and event.event_type != event_type:
                    continue
                if start_time and event.timestamp < start_time:
                    continue
                if end_time and event.timestamp > end_time:
                    continue

                events.append(event)

        return events


@dataclass
class EscalationPayload:
    """
    Context-rich escalation to humans.
    Enforces alert_without_diagnosis prevention.
    """

    component: str
    failure_mode: str
    escalation_level: EscalationLevel
    timestamp: datetime
    current_state: FailureState
    affected_operations: List[str]
    recovery_attempts: List[Dict[str, Any]]
    state_snapshot: Dict[str, Any]
    suggested_actions: List[str]
    runbook_url: Optional[str] = None
    related_incidents: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "component": self.component,
            "failure_mode": self.failure_mode,
            "escalation_level": self.escalation_level.value,
            "timestamp": self.timestamp.isoformat(),
            "current_state": self.current_state.name,
            "affected_operations": self.affected_operations,
            "recovery_attempts": self.recovery_attempts,
            "state_snapshot": self.state_snapshot,
            "suggested_actions": self.suggested_actions,
            "runbook_url": self.runbook_url,
            "related_incidents": self.related_incidents,
        }

    def to_markdown(self) -> str:
        """Format as human-readable Markdown for incident response."""
        md = f"""# Incident Alert: {self.component}

**Severity:** {self.escalation_level.value.upper()}  
**Time:** {self.timestamp.isoformat()}  
**State:** {self.current_state.name}

## Failure Mode
{self.failure_mode}

## Affected Operations
{chr(10).join(f"- {op}" for op in self.affected_operations)}

## Recovery Attempts
{chr(10).join(f"- {attempt['strategy']} (Attempt {attempt['attempt']}): {'✓ Success' if attempt['success'] else '✗ Failed'}" for attempt in self.recovery_attempts)}

## Current State Snapshot
```json
{json.dumps(self.state_snapshot, indent=2)}
```

## Suggested Actions
{chr(10).join(f"{i+1}. {action}" for i, action in enumerate(self.suggested_actions))}
"""

        if self.runbook_url:
            md += f"\n## Runbook\n{self.runbook_url}\n"

        if self.related_incidents:
            md += f"\n## Related Incidents\n{chr(10).join(f'- {inc}' for inc in self.related_incidents)}\n"

        return md


class EscalationManager:
    """
    Manages human escalations with context.
    Enforces humans_are_last_resort axiom.
    """

    def __init__(self, audit_logger: AuditLogger):
        self.audit_logger = audit_logger
        self.escalation_history: List[EscalationPayload] = []

    def escalate(self, payload: EscalationPayload) -> None:
        """
        Escalate to human with full context.
        This is the ONLY way to page humans.
        """
        # Record to audit log
        self.audit_logger.record_escalation(
            component=payload.component,
            failure_mode=payload.failure_mode,
            escalation_level=payload.escalation_level,
            recipient="on_call_engineer",  # Would be configurable
            context=payload.to_dict(),
        )

        # Store in history
        self.escalation_history.append(payload)

        # In production, this would integrate with PagerDuty, Slack, etc.
        self._send_alert(payload)

    def _send_alert(self, payload: EscalationPayload) -> None:
        """
        Send alert to configured channels.
        Stub for actual alerting system integration.
        """
        logger = logging.getLogger("ffap.escalation")
        logger.critical(
            f"ESCALATION: {payload.component} - {payload.failure_mode}",
            extra={"payload": payload.to_dict()},
        )

        # In production, integrate with:
        # - PagerDuty for on-call escalation
        # - Slack for team notifications
        # - Email for critical alerts
        # - SMS for urgent escalations

    def get_recent_escalations(self, component: Optional[str] = None, limit: int = 10) -> List[EscalationPayload]:
        """Get recent escalations for analysis."""
        escalations = self.escalation_history

        if component:
            escalations = [e for e in escalations if e.component == component]

        return escalations[-limit:]


class StructuredLogger:
    """
    Structured logging for machine-readable logs.
    Supports log aggregation and analysis.
    """

    def __init__(self, component: str):
        self.component = component
        self.logger = logging.getLogger(f"ffap.{component}")
        self._configure()

    def _configure(self) -> None:
        """Configure structured JSON logging."""
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%dT%H:%M:%S",
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    def log(self, level: str, message: str, **kwargs) -> None:
        """
        Log structured event.

        Args:
            level: Log level (debug, info, warning, error, critical)
            message: Human-readable message
            **kwargs: Structured fields for machine parsing
        """
        log_func = getattr(self.logger, level.lower())
        log_func(message, extra={**kwargs, "component": self.component, "timestamp": datetime.utcnow().isoformat()})

    def debug(self, message: str, **kwargs) -> None:
        self.log("debug", message, **kwargs)

    def info(self, message: str, **kwargs) -> None:
        self.log("info", message, **kwargs)

    def warning(self, message: str, **kwargs) -> None:
        self.log("warning", message, **kwargs)

    def error(self, message: str, **kwargs) -> None:
        self.log("error", message, **kwargs)

    def critical(self, message: str, **kwargs) -> None:
        self.log("critical", message, **kwargs)

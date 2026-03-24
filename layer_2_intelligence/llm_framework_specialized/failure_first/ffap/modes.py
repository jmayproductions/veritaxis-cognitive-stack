"""
Failure Modes - Section 3
Deterministic failure response system.

Every failure resolves to exactly ONE primary response mode:
- Soft Fail: Degrade safely, preserve continuity
- Hard Stop: Freeze, isolate, protect integrity
- Immediate Escalation: Bypass automation, involve humans now
"""

import yaml
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field


class FailureMode(Enum):
    """
    The three failure modes (closed set).
    Nothing else is permitted.
    """

    SOFT_FAIL = "soft_fail"
    HARD_STOP = "hard_stop"
    IMMEDIATE_ESCALATION = "immediate_escalation"

    @property
    def automation_allowed(self) -> bool:
        """Is automation allowed in this mode?"""
        return self == FailureMode.SOFT_FAIL

    @property
    def human_involvement_required(self) -> bool:
        """Does this mode require human action?"""
        return self in (FailureMode.HARD_STOP, FailureMode.IMMEDIATE_ESCALATION)


@dataclass
class ModeDecision:
    """
    Result of mode selection with rationale.
    """

    mode: FailureMode
    rule_id: str
    rationale: str
    confidence: float
    override_allowed: bool
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode.value,
            "rule_id": self.rule_id,
            "rationale": self.rationale,
            "confidence": self.confidence,
            "override_allowed": self.override_allowed,
            "metadata": self.metadata,
        }


class ModeSelector:
    """
    Selects failure mode using decision matrix.
    Section 3.4 - Machine-evaluated decision law.
    """

    def __init__(self, config_dir: Optional[str] = None):
        if config_dir:
            self.config_dir = Path(config_dir)
        else:
            self.config_dir = Path(__file__).parent.parent

        # Load configuration
        self.decision_matrix = self._load_yaml("decision_matrix.yaml")
        self.response_matrix = self._load_yaml("response_matrix.yaml")

        self.rules = self.decision_matrix.get("decision_rules", [])

    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file."""
        path = self.config_dir / filename
        with open(path, "r") as f:
            return yaml.safe_load(f)

    def select_mode(
        self,
        failure_class: str,
        failure_type: str,
        severity: str,
        reversibility: bool,
        blast_radius: str,
        confidence: float,
        state_integrity: bool = True,
        context: Optional[Dict[str, Any]] = None,
    ) -> ModeDecision:
        """
        Select failure mode using decision matrix.

        Args:
            failure_class: Failure classification (from taxonomy)
            failure_type: Specific failure type
            severity: Severity level (low/medium/high/critical/existential)
            reversibility: Can this be undone?
            blast_radius: Impact scope (user/service/system/organization)
            confidence: Detection confidence (0.0-1.0)
            state_integrity: Is state currently intact?
            context: Additional context

        Returns:
            ModeDecision with selected mode and rationale
        """
        context = context or {}

        # Create failure context for rule evaluation
        failure_context = {
            "failure_class": failure_class,
            "failure_type": failure_type,
            "severity": severity,
            "reversibility": reversibility,
            "blast_radius": blast_radius,
            "confidence": confidence,
            "state_integrity": state_integrity,
            **context,
        }

        # Evaluate rules in priority order
        for rule in sorted(self.rules, key=lambda r: r.get("priority", 999)):
            if self._evaluate_rule(rule, failure_context):
                return ModeDecision(
                    mode=FailureMode(rule["decision"]),
                    rule_id=rule["rule_id"],
                    rationale=rule["rationale"],
                    confidence=confidence,
                    override_allowed=rule.get("override_allowed", False),
                    metadata={
                        "rule_priority": rule.get("priority"),
                        "conditions_matched": rule.get("conditions", {}),
                    },
                )

        # Should never reach here due to default rule R999
        return ModeDecision(
            mode=FailureMode.HARD_STOP,
            rule_id="DEFAULT",
            rationale="No rule matched - defaulting to hard stop",
            confidence=confidence,
            override_allowed=False,
        )

    def _evaluate_rule(self, rule: Dict[str, Any], context: Dict[str, Any]) -> bool:
        """Evaluate if a rule matches the failure context."""
        conditions = rule.get("conditions", {})

        # Empty conditions match everything (default rule)
        if not conditions:
            return True

        # Check each condition
        for key, expected_value in conditions.items():
            actual_value = context.get(key)

            if actual_value is None:
                return False

            # Handle list of acceptable values
            if isinstance(expected_value, list):
                if actual_value not in expected_value:
                    return False

            # Handle comparison operators (e.g., ">= 0.8")
            elif isinstance(expected_value, str) and any(
                op in expected_value for op in [">=", "<=", ">", "<", "!="]
            ):
                if not self._evaluate_comparison(actual_value, expected_value):
                    return False

            # Handle exact match
            else:
                if actual_value != expected_value:
                    return False

        return True

    def _evaluate_comparison(self, actual: Any, expression: str) -> bool:
        """Evaluate comparison expression like '>= 0.8'."""
        try:
            if ">=" in expression:
                threshold = float(expression.split(">=")[1].strip())
                return float(actual) >= threshold
            elif "<=" in expression:
                threshold = float(expression.split("<=")[1].strip())
                return float(actual) <= threshold
            elif ">" in expression:
                threshold = float(expression.split(">")[1].strip())
                return float(actual) > threshold
            elif "<" in expression:
                threshold = float(expression.split("<")[1].strip())
                return float(actual) < threshold
            elif "!=" in expression:
                value = expression.split("!=")[1].strip()
                return str(actual) != value
        except (ValueError, AttributeError):
            return False

        return False

    def get_response_hint(self, failure_class: str, failure_type: str) -> Optional[str]:
        """
        Get response hint from response matrix.
        Note: Decision matrix has final say, this is just a hint.
        
        Returns:
            Mode hint (soft_fail/hard_stop/immediate_escalation) or None
        """
        category_data = self.response_matrix.get(failure_class, {})
        if failure_type in category_data:
            response = category_data[failure_type]
            if isinstance(response, dict):
                return response.get("mode")
            else:
                return response  # Direct mode string

        return None


@dataclass
class Permission:
    """
    Permission that can be granted or revoked.
    """

    name: str
    description: str
    granted: bool = True


class PermissionManager:
    """
    Manages permission stripping for soft fail mode.
    Section 3.5 - Soft fail removes power.
    """

    def __init__(self):
        # Define all permissions
        self.permissions = {
            "write_access": Permission("write_access", "Can mutate state"),
            "external_calls": Permission("external_calls", "Can call external services"),
            "irreversible_actions": Permission(
                "irreversible_actions", "Can perform irreversible operations"
            ),
            "state_mutation": Permission("state_mutation", "Can modify system state"),
            "privileged_operations": Permission(
                "privileged_operations", "Can perform privileged ops"
            ),
            "read_access": Permission("read_access", "Can read data"),
            "internal_queries": Permission("internal_queries", "Can query internal services"),
            "logging": Permission("logging", "Can write logs"),
            "monitoring": Permission("monitoring", "Can emit metrics"),
        }

    def enter_soft_fail(self) -> List[str]:
        """
        Strip permissions for soft fail mode.
        Returns list of revoked permissions.
        """
        revoked = []

        # Revoke dangerous permissions
        revoke_list = [
            "write_access",
            "external_calls",
            "irreversible_actions",
            "state_mutation",
            "privileged_operations",
        ]

        for perm_name in revoke_list:
            if perm_name in self.permissions:
                self.permissions[perm_name].granted = False
                revoked.append(perm_name)

        return revoked

    def exit_soft_fail(self) -> List[str]:
        """
        Restore permissions after soft fail.
        Returns list of restored permissions.
        """
        restored = []

        for perm_name, perm in self.permissions.items():
            if not perm.granted:
                perm.granted = True
                restored.append(perm_name)

        return restored

    def check_permission(self, permission_name: str) -> bool:
        """Check if permission is currently granted."""
        perm = self.permissions.get(permission_name)
        return perm.granted if perm else False

    def get_granted_permissions(self) -> List[str]:
        """Get list of currently granted permissions."""
        return [name for name, perm in self.permissions.items() if perm.granted]


class EscalationGuardrails:
    """
    Prevents alert storms and panic paging.
    Section 3.9 - Escalation rate limiting.
    """

    def __init__(self, max_escalations_per_hour: int = 3):
        self.max_escalations_per_hour = max_escalations_per_hour
        self.escalation_history: List[datetime] = []
        self.suppressed_duplicates: Dict[str, datetime] = {}

    def can_escalate(
        self, failure_type: str, confidence: float, min_confidence: float = 0.8
    ) -> tuple[bool, Optional[str]]:
        """
        Check if escalation is allowed.

        Returns:
            (allowed, reason_if_blocked)
        """
        # Check confidence threshold
        if confidence < min_confidence:
            return False, f"Confidence {confidence} below threshold {min_confidence}"

        # Check rate limit
        now = datetime.utcnow()
        cutoff = now - timedelta(hours=1)

        # Remove old escalations
        self.escalation_history = [ts for ts in self.escalation_history if ts > cutoff]

        if len(self.escalation_history) >= self.max_escalations_per_hour:
            return False, f"Rate limit: {self.max_escalations_per_hour}/hour exceeded"

        # Check for duplicate suppression
        if failure_type in self.suppressed_duplicates:
            last_escalation = self.suppressed_duplicates[failure_type]
            if (now - last_escalation).total_seconds() < 300:  # 5 minutes
                return False, f"Duplicate suppressed (last escalation {(now - last_escalation).seconds}s ago)"

        return True, None

    def record_escalation(self, failure_type: str) -> None:
        """Record that an escalation occurred."""
        now = datetime.utcnow()
        self.escalation_history.append(now)
        self.suppressed_duplicates[failure_type] = now

    def reset(self) -> None:
        """Reset guardrails (for testing or manual override)."""
        self.escalation_history.clear()
        self.suppressed_duplicates.clear()


@dataclass
class ModeResponse:
    """
    Response actions for a failure mode.
    """

    mode: FailureMode
    actions_taken: List[str]
    permissions_changed: List[str]
    state_change_requested: Optional[str]
    escalation_triggered: bool
    metadata: Dict[str, Any] = field(default_factory=dict)


class FailureModeHandler:
    """
    Executes failure mode responses.
    Section 3 - Deterministic failure handling.
    """

    def __init__(self, config_dir: Optional[str] = None):
        self.selector = ModeSelector(config_dir)
        self.permission_mgr = PermissionManager()
        self.escalation_guardrails = EscalationGuardrails()

        # Load mode configuration
        if config_dir:
            config_path = Path(config_dir) / "failure_modes.yaml"
        else:
            config_path = Path(__file__).parent.parent / "failure_modes.yaml"

        with open(config_path, "r") as f:
            self.mode_config = yaml.safe_load(f)

    def handle_failure(
        self,
        failure_class: str,
        failure_type: str,
        severity: str,
        reversibility: bool,
        blast_radius: str,
        confidence: float,
        **kwargs,
    ) -> ModeResponse:
        """
        Handle failure using appropriate mode.

        Returns:
            ModeResponse describing actions taken
        """
        # Select mode
        decision = self.selector.select_mode(
            failure_class=failure_class,
            failure_type=failure_type,
            severity=severity,
            reversibility=reversibility,
            blast_radius=blast_radius,
            confidence=confidence,
            **kwargs,
        )

        # Execute mode-specific response
        if decision.mode == FailureMode.SOFT_FAIL:
            return self._handle_soft_fail(decision, failure_type)
        elif decision.mode == FailureMode.HARD_STOP:
            return self._handle_hard_stop(decision, failure_type)
        elif decision.mode == FailureMode.IMMEDIATE_ESCALATION:
            return self._handle_immediate_escalation(decision, failure_type, confidence)

        # Should never reach here
        return ModeResponse(
            mode=FailureMode.HARD_STOP,
            actions_taken=["unknown_mode_defaulted_to_hard_stop"],
            permissions_changed=[],
            state_change_requested="failed",
            escalation_triggered=False,
        )

    def _handle_soft_fail(self, decision: ModeDecision, failure_type: str) -> ModeResponse:
        """Execute soft fail response."""
        actions = []
        permissions_changed = []

        # Revoke permissions
        revoked = self.permission_mgr.enter_soft_fail()
        permissions_changed.extend([f"revoked: {p}" for p in revoked])
        actions.append("permissions_stripped")

        # Enable fallback mechanisms
        actions.append("fallback_enabled")
        actions.append("retry_with_backoff_configured")
        actions.append("non_critical_features_disabled")

        # Increase monitoring
        actions.append("monitoring_elevated")

        return ModeResponse(
            mode=FailureMode.SOFT_FAIL,
            actions_taken=actions,
            permissions_changed=permissions_changed,
            state_change_requested="degraded",
            escalation_triggered=False,
            metadata={
                "rule_id": decision.rule_id,
                "rationale": decision.rationale,
                "timeout_minutes": 15,
            },
        )

    def _handle_hard_stop(self, decision: ModeDecision, failure_type: str) -> ModeResponse:
        """Execute hard stop response."""
        actions = []

        # Freeze state
        actions.append("state_frozen")
        actions.append("request_processing_stopped")
        actions.append("external_calls_blocked")

        # Preserve forensics
        actions.append("state_snapshot_captured")
        actions.append("audit_log_preserved")
        actions.append("forensics_enabled")

        # Isolate component
        actions.append("component_isolated")
        actions.append("health_check_only_mode")

        return ModeResponse(
            mode=FailureMode.HARD_STOP,
            actions_taken=actions,
            permissions_changed=["all_permissions_revoked"],
            state_change_requested="failed",
            escalation_triggered=False,
            metadata={
                "rule_id": decision.rule_id,
                "rationale": decision.rationale,
                "manual_recovery_required": True,
            },
        )

    def _handle_immediate_escalation(
        self, decision: ModeDecision, failure_type: str, confidence: float
    ) -> ModeResponse:
        """Execute immediate escalation response."""
        actions = []

        # Check escalation guardrails
        can_escalate, reason = self.escalation_guardrails.can_escalate(
            failure_type, confidence
        )

        if not can_escalate:
            # Escalation blocked - fall back to hard stop
            actions.append(f"escalation_blocked: {reason}")
            actions.append("falling_back_to_hard_stop")

            return ModeResponse(
                mode=FailureMode.HARD_STOP,
                actions_taken=actions,
                permissions_changed=["all_permissions_revoked"],
                state_change_requested="failed",
                escalation_triggered=False,
                metadata={"escalation_blocked_reason": reason},
            )

        # Record escalation
        self.escalation_guardrails.record_escalation(failure_type)

        # Isolate and prepare for humans
        actions.append("component_isolated")
        actions.append("state_snapshot_captured")
        actions.append("diagnosis_generated")
        actions.append("incident_ticket_created")

        # Trigger alerts
        actions.append("pagerduty_triggered")
        actions.append("slack_critical_alerted")
        actions.append("stakeholders_notified")

        return ModeResponse(
            mode=FailureMode.IMMEDIATE_ESCALATION,
            actions_taken=actions,
            permissions_changed=["all_permissions_revoked"],
            state_change_requested="isolated",
            escalation_triggered=True,
            metadata={
                "rule_id": decision.rule_id,
                "rationale": decision.rationale,
                "response_sla_minutes": 5,
            },
        )

"""
Failure Router - Automatic escalation routing based on taxonomy
Section 1 - Routes failures to correct teams with appropriate urgency.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass

from .taxonomy import TaxonomyEntry, TaxonomyLoader, Severity, BlastRadius
from .audit import EscalationPayload, EscalationLevel, AuditLogger
from .state import FailureState


@dataclass
class RoutingDecision:
    """Result of routing analysis."""

    primary_team: str
    notify_teams: List[str]
    escalation_level: EscalationLevel
    response_sla: str
    use_pagerduty: bool
    alert_channels: List[str]
    escalation_policy: str
    special_handling: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "primary_team": self.primary_team,
            "notify_teams": self.notify_teams,
            "escalation_level": self.escalation_level.value,
            "response_sla": self.response_sla,
            "use_pagerduty": self.use_pagerduty,
            "alert_channels": self.alert_channels,
            "escalation_policy": self.escalation_policy,
            "special_handling": self.special_handling,
        }


class FailureRouter:
    """
    Routes failures to appropriate teams based on taxonomy.
    Enforces ownership and escalation policies.
    """

    def __init__(self, taxonomy_loader: TaxonomyLoader, audit_logger: AuditLogger):
        self.taxonomy = taxonomy_loader
        self.audit = audit_logger

    def route(
        self,
        failure_entry: TaxonomyEntry,
        current_state: FailureState,
        context: Optional[Dict[str, Any]] = None,
    ) -> RoutingDecision:
        """
        Determine routing for a classified failure.

        Args:
            failure_entry: Classified failure from taxonomy
            current_state: Current component state
            context: Additional context

        Returns:
            RoutingDecision with team assignments and urgency
        """
        context = context or {}

        # Get primary owner from taxonomy
        primary_team = failure_entry.owner

        # Determine notification list based on severity and blast radius
        notify_teams = self._get_notification_list(failure_entry)

        # Map severity to escalation level
        escalation_level = self._map_escalation_level(failure_entry.severity)

        # Get SLA from ownership map
        response_sla = self._get_response_sla(primary_team, failure_entry.severity)

        # Determine if pagerduty is needed
        use_pagerduty = self._should_page(failure_entry.severity, current_state)

        # Get alert channels
        alert_channels = self._get_alert_channels(failure_entry.severity, failure_entry.blast_radius)

        # Get escalation policy
        escalation_policy = self._get_escalation_policy(failure_entry)

        # Check for special handling
        special_handling = self._get_special_handling(failure_entry)

        decision = RoutingDecision(
            primary_team=primary_team,
            notify_teams=notify_teams,
            escalation_level=escalation_level,
            response_sla=response_sla,
            use_pagerduty=use_pagerduty,
            alert_channels=alert_channels,
            escalation_policy=escalation_policy,
            special_handling=special_handling,
        )

        # Log routing decision to audit trail
        self.audit.record(
            event_type="routing_decision",
            component="failure_router",
            timestamp=datetime.utcnow(),
            severity=failure_entry.severity.value,
            details={
                "failure": failure_entry.to_dict(),
                "routing": decision.to_dict(),
                "context": context,
            },
        )

        return decision

    def _get_notification_list(self, failure_entry: TaxonomyEntry) -> List[str]:
        """Determine which teams to notify based on severity and blast radius."""
        teams = [failure_entry.owner]  # Always notify primary owner

        # Get routing rules from ownership map
        routing_rules = self.taxonomy.ownership_map.get("routing_rules", {})

        # Check severity-based routing
        severity_routing = routing_rules.get("by_severity", {}).get("rules", {})
        if failure_entry.severity == Severity.EXISTENTIAL:
            notify_config = severity_routing.get("existential", {}).get("notify", [])
            for team in notify_config:
                if team == "primary_owner":
                    continue  # Already added
                elif team not in teams:
                    teams.append(team)
        elif failure_entry.severity == Severity.CRITICAL:
            notify_config = severity_routing.get("critical", {}).get("notify", [])
            for team in notify_config:
                if team == "primary_owner":
                    continue
                elif team not in teams:
                    teams.append(team)

        # Check blast radius routing
        blast_routing = routing_rules.get("by_blast_radius", {}).get("rules", {})
        if failure_entry.blast_radius == BlastRadius.ORGANIZATION:
            notify_config = blast_routing.get("organization", {}).get("notify", [])
            for team in notify_config:
                if team not in teams and team != "primary_owner":
                    teams.append(team)
        elif failure_entry.blast_radius == BlastRadius.LEGAL:
            notify_config = blast_routing.get("legal", {}).get("notify", [])
            for team in notify_config:
                if team not in teams and team != "primary_owner":
                    teams.append(team)

        return teams

    def _map_escalation_level(self, severity: Severity) -> EscalationLevel:
        """Map taxonomy severity to escalation level."""
        mapping = {
            Severity.LOW: EscalationLevel.INFO,
            Severity.MEDIUM: EscalationLevel.WARNING,
            Severity.HIGH: EscalationLevel.URGENT,
            Severity.CRITICAL: EscalationLevel.CRITICAL,
            Severity.EXISTENTIAL: EscalationLevel.CRITICAL,
        }
        return mapping[severity]

    def _get_response_sla(self, team: str, severity: Severity) -> str:
        """Get response SLA for team and severity."""
        teams = self.taxonomy.ownership_map.get("teams", {})
        team_config = teams.get(team, {})
        sla_config = team_config.get("response_sla", {})

        # Map severity to SLA
        sla_map = {
            Severity.LOW: "24 hours",
            Severity.MEDIUM: "4 hours",
            Severity.HIGH: sla_config.get("high", "30 minutes"),
            Severity.CRITICAL: sla_config.get("critical", "15 minutes"),
            Severity.EXISTENTIAL: sla_config.get("existential", "immediate"),
        }

        return sla_map.get(severity, "1 hour")

    def _should_page(self, severity: Severity, current_state: FailureState) -> bool:
        """Determine if pagerduty should be triggered."""
        # Always page for critical situations
        if severity in [Severity.CRITICAL, Severity.EXISTENTIAL]:
            return True

        # Page for high severity if state is unstable or failed
        if severity == Severity.HIGH:
            if current_state in [FailureState.UNSTABLE, FailureState.FAILED, FailureState.ISOLATED]:
                return True

        return False

    def _get_alert_channels(self, severity: Severity, blast_radius: BlastRadius) -> List[str]:
        """Determine alert channels based on severity."""
        severity_scale = self.taxonomy.severity_scale.get("severity_levels", {})
        severity_config = severity_scale.get(severity.value, {})

        channels = []

        # Primary channel from severity config
        primary_channel = severity_config.get("alert_channel")
        if primary_channel:
            channels.append(primary_channel)

        # Add dashboard for all
        if "monitoring_dashboard" not in channels:
            channels.append("monitoring_dashboard")

        # Executive alert for existential
        if severity == Severity.EXISTENTIAL:
            channels.append("executive_alert")

        # Compliance notification for legal blast radius
        if blast_radius == BlastRadius.LEGAL:
            channels.append("compliance_channel")

        return channels

    def _get_escalation_policy(self, failure_entry: TaxonomyEntry) -> str:
        """Get escalation policy for failure type."""
        policies = self.taxonomy.ownership_map.get("escalation_policies", {})

        # Special policies for certain classes
        if failure_entry.failure_class.value == "security":
            return "security"
        elif failure_entry.failure_class.value == "agent":
            return "agent"
        else:
            return "standard"

    def _get_special_handling(self, failure_entry: TaxonomyEntry) -> List[str]:
        """Get any special handling requirements."""
        teams = self.taxonomy.ownership_map.get("teams", {})
        team_config = teams.get(failure_entry.owner, {})

        special = team_config.get("special_handling", [])

        # Add security-specific requirements
        if failure_entry.failure_class.value == "security":
            special.extend(
                [
                    "Forensic evidence preservation required",
                    "Do not restart systems - preserve state",
                    "Document all actions in incident timeline",
                ]
            )

        # Add compliance requirements for policy violations
        if failure_entry.name == "policy_violation":
            special.extend(["Legal team must review", "Document external notification requirements"])

        return special

    def create_escalation_payload(
        self,
        failure_entry: TaxonomyEntry,
        routing: RoutingDecision,
        component_name: str,
        current_state: FailureState,
        recovery_attempts: List[Dict[str, Any]],
        state_snapshot: Dict[str, Any],
    ) -> EscalationPayload:
        """
        Create context-rich escalation payload for humans.
        Prevents alert_without_diagnosis anti-pattern.
        """
        return EscalationPayload(
            component=component_name,
            failure_mode=failure_entry.name,
            escalation_level=routing.escalation_level,
            timestamp=datetime.utcnow(),
            current_state=current_state,
            affected_operations=self._get_affected_operations(failure_entry),
            recovery_attempts=recovery_attempts,
            state_snapshot=state_snapshot,
            suggested_actions=self._get_suggested_actions(failure_entry, routing),
            runbook_url=self._get_runbook_url(failure_entry),
            related_incidents=self._find_related_incidents(failure_entry),
        )

    def _get_affected_operations(self, failure_entry: TaxonomyEntry) -> List[str]:
        """Extract affected operations from taxonomy entry."""
        # In a full implementation, this would be in the taxonomy
        return ["operation_affected_by_" + failure_entry.name]

    def _get_suggested_actions(self, failure_entry: TaxonomyEntry, routing: RoutingDecision) -> List[str]:
        """Generate suggested actions for responders."""
        actions = []

        # Add recovery strategies from taxonomy
        actions.extend([f"Attempt: {strategy}" for strategy in failure_entry.recovery_strategies[:3]])

        # Add team-specific guidance
        actions.append(f"Contact {routing.primary_team} for domain expertise")

        # Add rollback if available
        if failure_entry.reversibility:
            actions.append("Consider rollback to previous stable version")

        # Add special handling
        actions.extend(routing.special_handling)

        return actions

    def _get_runbook_url(self, failure_entry: TaxonomyEntry) -> Optional[str]:
        """Get runbook URL for this failure type."""
        # In production, this would link to actual runbooks
        return f"https://runbooks.company.com/{failure_entry.failure_class.value}/{failure_entry.name}"

    def _find_related_incidents(self, failure_entry: TaxonomyEntry) -> List[str]:
        """Find related historical incidents."""
        # In production, this would query incident database
        return [f"Previous occurrence: {failure_entry.name}-2024-11-15"]

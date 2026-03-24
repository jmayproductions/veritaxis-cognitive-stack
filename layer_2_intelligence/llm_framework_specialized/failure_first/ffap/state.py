"""
Failure State Model Implementation
Section 0.5 - Required state machine for all components.
"""

from enum import Enum
from typing import Optional, Dict, Any, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, field

from .exceptions import InvalidStateTransition


class FailureState(Enum):
    """
    Explicit failure states as defined in Section 0.5.
    No component may exist outside this state machine.
    """

    HEALTHY = (0, "Operating within expected bounds")
    DEGRADED = (1, "Soft-fail active, functionality reduced")
    UNSTABLE = (2, "Repeated failures, recovery in progress")
    FAILED = (3, "Hard stop triggered")
    ISOLATED = (4, "Component quarantined to protect system")

    def __init__(self, code: int, description: str):
        self.code = code
        self.description = description

    @property
    def severity(self) -> str:
        severity_map = {
            self.HEALTHY: "none",
            self.DEGRADED: "warning",
            self.UNSTABLE: "error",
            self.FAILED: "critical",
            self.ISOLATED: "critical",
        }
        return severity_map[self]

    @property
    def requires_escalation(self) -> bool:
        return self in [self.UNSTABLE, self.FAILED, self.ISOLATED]


@dataclass
class StateTransition:
    """Record of a state transition for audit trail."""

    from_state: FailureState
    to_state: FailureState
    timestamp: datetime
    reason: str
    triggered_by: str
    context: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "from_state": self.from_state.name,
            "to_state": self.to_state.name,
            "timestamp": self.timestamp.isoformat(),
            "reason": self.reason,
            "triggered_by": self.triggered_by,
            "context": self.context,
        }


class FailureStateMachine:
    """
    State machine enforcing valid transitions per Section 0.5.
    Maintains audit trail and enforces timing constraints.
    """

    # Valid transitions as defined in failure_state_model.yaml
    VALID_TRANSITIONS: Dict[FailureState, Set[FailureState]] = {
        FailureState.HEALTHY: {FailureState.DEGRADED, FailureState.UNSTABLE},
        FailureState.DEGRADED: {FailureState.HEALTHY, FailureState.UNSTABLE, FailureState.FAILED},
        FailureState.UNSTABLE: {
            FailureState.HEALTHY,
            FailureState.DEGRADED,
            FailureState.FAILED,
            FailureState.ISOLATED,
        },
        FailureState.FAILED: {FailureState.ISOLATED, FailureState.HEALTHY},
        FailureState.ISOLATED: {FailureState.HEALTHY},
    }

    # Maximum duration in each state before automatic transition
    MAX_DURATIONS: Dict[FailureState, Optional[timedelta]] = {
        FailureState.HEALTHY: None,
        FailureState.DEGRADED: timedelta(minutes=15),
        FailureState.UNSTABLE: timedelta(minutes=10),
        FailureState.FAILED: None,
        FailureState.ISOLATED: None,
    }

    def __init__(self, component_name: str, initial_state: FailureState = FailureState.HEALTHY):
        self.component_name = component_name
        self._current_state = initial_state
        self._state_entered_at = datetime.utcnow()
        self._transition_history: list[StateTransition] = []

    @property
    def current_state(self) -> FailureState:
        """Get current state, checking for timeout transitions."""
        self._check_state_timeout()
        return self._current_state

    @property
    def time_in_current_state(self) -> timedelta:
        """Calculate duration in current state."""
        return datetime.utcnow() - self._state_entered_at

    def transition_to(
        self,
        new_state: FailureState,
        reason: str,
        triggered_by: str = "system",
        context: Optional[Dict[str, Any]] = None,
        force: bool = False,
    ) -> StateTransition:
        """
        Attempt state transition with validation.

        Args:
            new_state: Target state
            reason: Human-readable reason for transition
            triggered_by: What/who triggered this transition
            context: Additional diagnostic context
            force: Skip validation (requires manual approval in production)

        Returns:
            StateTransition record

        Raises:
            InvalidStateTransition: If transition is not allowed
        """
        current = self._current_state

        # Validate transition is allowed
        if not force and new_state not in self.VALID_TRANSITIONS.get(current, set()):
            # Exception: any state can transition to ISOLATED for safety
            if new_state != FailureState.ISOLATED:
                raise InvalidStateTransition(
                    current_state=current.name,
                    requested_state=new_state.name,
                    reason=f"Transition not allowed per state model",
                    context={"allowed_transitions": [s.name for s in self.VALID_TRANSITIONS[current]]},
                )

        # Create transition record
        transition = StateTransition(
            from_state=current,
            to_state=new_state,
            timestamp=datetime.utcnow(),
            reason=reason,
            triggered_by=triggered_by,
            context=context or {},
        )

        # Apply transition
        self._current_state = new_state
        self._state_entered_at = transition.timestamp
        self._transition_history.append(transition)

        return transition

    def _check_state_timeout(self) -> None:
        """Check if current state has exceeded max duration and force transition."""
        max_duration = self.MAX_DURATIONS.get(self._current_state)
        if max_duration is None:
            return

        if self.time_in_current_state > max_duration:
            timeout_transitions = {
                FailureState.DEGRADED: FailureState.UNSTABLE,
                FailureState.UNSTABLE: FailureState.FAILED,
            }

            next_state = timeout_transitions.get(self._current_state)
            if next_state:
                self.transition_to(
                    new_state=next_state,
                    reason=f"State timeout exceeded ({max_duration})",
                    triggered_by="state_machine",
                    context={"timeout_duration": str(max_duration), "actual_duration": str(self.time_in_current_state)},
                )

    def get_transition_history(self, limit: Optional[int] = None) -> list[StateTransition]:
        """Get audit trail of state transitions."""
        history = self._transition_history
        if limit:
            history = history[-limit:]
        return history

    def requires_escalation(self) -> bool:
        """Check if current state requires human escalation."""
        return self._current_state.requires_escalation

    def get_state_summary(self) -> Dict[str, Any]:
        """Get comprehensive state information for monitoring."""
        return {
            "component": self.component_name,
            "current_state": self._current_state.name,
            "state_code": self._current_state.code,
            "severity": self._current_state.severity,
            "time_in_state": str(self.time_in_current_state),
            "requires_escalation": self.requires_escalation(),
            "transition_count": len(self._transition_history),
            "last_transition": self._transition_history[-1].to_dict() if self._transition_history else None,
        }

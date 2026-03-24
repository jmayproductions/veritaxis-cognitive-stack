"""
Example: Database Connection Component
Demonstrates how to build a FFAP-compliant component.
"""

from typing import Dict, Any
import time

from ffap import (
    FailureFirstComponent,
    FailureContract,
    FailureMode,
    DetectionSignal,
    RecoveryStrategy,
    EscalationCondition,
    RollbackCapability,
    Probability,
    Impact,
    RecoveryType,
    EscalationLevel,
)
from ffap.decorators import retry_with_backoff, circuit_breaker, audit_state_mutation


class DatabaseComponent(FailureFirstComponent):
    """
    Example component implementing FFAP axioms.
    Real-world database connection manager.
    """

    def __init__(self):
        # Define failure contract
        contract = FailureContract(
            module_name="database_component",
            version="1.0.0",
            owner="data_team",
            dependencies=["postgresql", "connection_pool"],
            known_failure_modes=[
                FailureMode(
                    name="connection_timeout",
                    probability=Probability.OCCASIONAL,
                    impact=Impact.MAJOR,
                    triggering_conditions=[
                        "Database server overloaded",
                        "Network partition",
                        "Connection pool exhausted",
                    ],
                    affected_operations=["read_user_profile", "write_user_preferences"],
                ),
                FailureMode(
                    name="query_timeout",
                    probability=Probability.FREQUENT,
                    impact=Impact.MINOR,
                    triggering_conditions=["Slow query", "Missing index", "Lock contention"],
                    affected_operations=["complex_analytics_query"],
                ),
            ],
            detection_signals=[
                DetectionSignal(
                    name="connection_latency",
                    signal_type="metric",
                    threshold={"operator": ">", "value": 5000, "unit": "ms"},
                    detection_latency="10s",
                    false_positive_rate="<1%",
                ),
                DetectionSignal(
                    name="error_rate",
                    signal_type="metric",
                    threshold={"operator": ">", "value": 0.05, "unit": "ratio"},
                    detection_latency="30s",
                ),
            ],
            recovery_strategies=[
                RecoveryStrategy(
                    name="retry_with_backoff",
                    applies_to_failures=["connection_timeout", "query_timeout"],
                    recovery_type=RecoveryType.RETRY,
                    parameters={
                        "initial_delay": "100ms",
                        "max_delay": "10s",
                        "backoff_multiplier": 2,
                        "jitter": True,
                    },
                    max_attempts=3,
                    timeout="30s",
                    success_criteria={"response_received": True, "status_code": 200},
                ),
                RecoveryStrategy(
                    name="use_read_replica",
                    applies_to_failures=["connection_timeout"],
                    recovery_type=RecoveryType.FALLBACK,
                    parameters={"replica_endpoint": "replica.db.local"},
                    max_attempts=1,
                    timeout="5s",
                    success_criteria={"connection_established": True},
                ),
            ],
            escalation_conditions=[
                EscalationCondition(
                    name="recovery_exhausted",
                    trigger={"condition": "max_recovery_attempts_exceeded", "threshold": 3},
                    escalation_level=EscalationLevel.URGENT,
                    recipient="on_call_dba",
                    context_included=[
                        "failure_timeline",
                        "recovery_attempts",
                        "connection_pool_state",
                        "database_server_metrics",
                    ],
                    suggested_actions=[
                        "Check database server health",
                        "Verify network connectivity",
                        "Review slow query log",
                        "Check connection pool configuration",
                    ],
                )
            ],
            rollback_capability=RollbackCapability(
                supported=True,
                mechanism="feature_flag",
                rollback_duration="5s",
                data_loss_risk="none",
                validation_required=True,
            ),
        )

        super().__init__("database_component", contract)

        # Component-specific state
        self.connection_pool = []
        self.using_replica = False

    def health_check(self) -> Dict[str, Any]:
        """Implement required health check."""
        # Simulate health check
        return {
            "status": "healthy",
            "connections_active": len(self.connection_pool),
            "using_replica": self.using_replica,
            "latency_ms": 50,
        }

    @retry_with_backoff(max_attempts=3, initial_delay=0.1)
    def query(self, sql: str) -> Any:
        """
        Execute database query with failure handling.
        Decorated with retry pattern - prevents retry_without_backoff.
        """
        # Simulate query execution
        latency = 100  # milliseconds

        # Check for failure via detection signal
        failure = self.detect_failure("connection_latency", latency)

        if failure:
            # Failure detected - trigger FFAP workflow
            self.handle_failure(failure, context={"sql": sql, "latency_ms": latency})

        # Simulate successful query
        return {"result": "data"}

    @circuit_breaker(failure_threshold=5, recovery_timeout=60)
    @audit_state_mutation
    def switch_to_replica(self) -> bool:
        """
        Recovery strategy: switch to read replica.
        Protected by circuit breaker and audit logging.
        """
        self.logger.info("Switching to read replica")
        self.using_replica = True
        return True

    def _execute_recovery_strategy(self, strategy, context=None) -> bool:
        """
        Override to implement actual recovery logic.
        Called by base class attempt_recovery method.
        """
        if strategy.name == "use_read_replica":
            return self.switch_to_replica()
        elif strategy.name == "retry_with_backoff":
            # Retry is handled by decorator
            return True

        return False

    def _capture_state(self) -> Dict[str, Any]:
        """
        Capture current state for audit trail.
        Used by @audit_state_mutation decorator.
        """
        return {
            "using_replica": self.using_replica,
            "connection_count": len(self.connection_pool),
            "current_state": self.state_machine.current_state.name,
        }


# Example usage
if __name__ == "__main__":
    # Initialize component
    db = DatabaseComponent()

    print("Component initialized:")
    print(f"Status: {db.get_status()}")
    print()

    # Emit heartbeat
    db.emit_heartbeat()

    # Simulate query execution
    try:
        result = db.query("SELECT * FROM users")
        print(f"Query result: {result}")
    except Exception as e:
        print(f"Query failed: {e}")

    print()
    print("Final status:")
    print(f"State: {db.state_machine.current_state.name}")
    print(f"Transition history: {len(db.state_machine.get_transition_history())} transitions")

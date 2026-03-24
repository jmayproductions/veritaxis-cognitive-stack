"""
Structured Logging - Correlation Without Chaos

Provides structured JSON logging for:
- Degradation decisions
- Strategy executions
- Tenant policy enforcement
- Errors and exceptions

All logs include correlation IDs for request tracing.

Use this instead of print() or basic logging - structured logs are:
- Machine parseable
- Correlation-aware
- Easily aggregated
- Splunk/Datadog/CloudWatch friendly
"""

import json
import sys
from datetime import datetime, timezone
from typing import Any, Optional
from gde.observability.tracing import get_correlation_id


def structured_log(
    event: str,
    level: str = "INFO",
    correlation_id: Optional[str] = None,
    **fields
):
    """
    Emit structured JSON log.
    
    Args:
        event: Event name (snake_case)
        level: Log level (INFO, WARN, ERROR)
        correlation_id: Optional correlation ID
        **fields: Additional fields to include
        
    Example:
        structured_log("gde_decision",
            strategy="cache_stale",
            latency_ms=150,
            cost_usd=0.5
        )
    """
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "event": event,
        "correlation_id": correlation_id or get_correlation_id(),
        **fields,
    }
    
    # Print to stdout (will be captured by logging infrastructure)
    print(json.dumps(record), file=sys.stdout, flush=True)


def log_decision(
    strategy: Optional[str],
    latency_ms: float,
    cost_usd: float,
    severity: Optional[str] = None,
    correlation_id: Optional[str] = None,
):
    """
    Log a degradation decision.
    
    Args:
        strategy: Selected strategy (or None)
        latency_ms: Request latency
        cost_usd: Request cost
        severity: Assessed severity
        correlation_id: Optional correlation ID
    """
    structured_log(
        "gde_decision",
        level="INFO",
        correlation_id=correlation_id,
        strategy=strategy,
        latency_ms=latency_ms,
        cost_usd=cost_usd,
        severity=severity,
    )


def log_degradation(
    strategy: str,
    success: bool,
    execution_time_ms: float,
    correlation_id: Optional[str] = None,
    **extra
):
    """
    Log a strategy execution.
    
    Args:
        strategy: Strategy executed
        success: Whether execution succeeded
        execution_time_ms: Execution time
        correlation_id: Optional correlation ID
        **extra: Additional fields
    """
    structured_log(
        "gde_strategy_executed",
        level="INFO",
        correlation_id=correlation_id,
        strategy=strategy,
        success=success,
        execution_time_ms=execution_time_ms,
        **extra
    )


def log_error(
    error: Exception,
    context: str,
    correlation_id: Optional[str] = None,
    **extra
):
    """
    Log an error.
    
    Args:
        error: Exception that occurred
        context: Context where error occurred
        correlation_id: Optional correlation ID
        **extra: Additional fields
    """
    structured_log(
        "gde_error",
        level="ERROR",
        correlation_id=correlation_id,
        error_type=type(error).__name__,
        error_message=str(error),
        context=context,
        **extra
    )


def log_tenant_action(
    action: str,
    tenant_id: str,
    tier: str,
    correlation_id: Optional[str] = None,
    **extra
):
    """
    Log tenant-specific action.
    
    Args:
        action: Action taken (budget_exceeded, fairness_degradation, etc)
        tenant_id: Tenant identifier (OK in logs, not metrics!)
        tier: Tenant tier
        correlation_id: Optional correlation ID
        **extra: Additional fields
        
    Note: tenant_id is high cardinality but OK in logs/traces.
    """
    structured_log(
        f"gde_tenant_{action}",
        level="INFO",
        correlation_id=correlation_id,
        tenant_id=tenant_id,
        tier=tier,
        **extra
    )


def log_recovery(
    strategy: str,
    success: bool,
    correlation_id: Optional[str] = None,
    **extra
):
    """
    Log recovery action.
    
    Args:
        strategy: Strategy recovered from
        success: Whether recovery succeeded
        correlation_id: Optional correlation ID
        **extra: Additional fields
    """
    structured_log(
        "gde_recovery",
        level="INFO",
        correlation_id=correlation_id,
        strategy=strategy,
        success=success,
        **extra
    )


def log_chaos_event(
    event_type: str,
    scenario: Optional[str] = None,
    fault: Optional[str] = None,
    correlation_id: Optional[str] = None,
    **extra
):
    """
    Log chaos testing event.
    
    Args:
        event_type: Event type (scenario_start, fault_injected, etc)
        scenario: Scenario name
        fault: Fault type
        correlation_id: Optional correlation ID
        **extra: Additional fields
    """
    structured_log(
        f"gde_chaos_{event_type}",
        level="INFO",
        correlation_id=correlation_id,
        scenario=scenario,
        fault=fault,
        **extra
    )


def log_circuit_breaker(
    circuit: str,
    state: str,
    reason: Optional[str] = None,
    correlation_id: Optional[str] = None,
):
    """
    Log circuit breaker state change.
    
    Args:
        circuit: Circuit name
        state: New state (closed, half_open, open)
        reason: Reason for state change
        correlation_id: Optional correlation ID
    """
    structured_log(
        "gde_circuit_breaker_state",
        level="WARN" if state == "open" else "INFO",
        correlation_id=correlation_id,
        circuit=circuit,
        state=state,
        reason=reason,
    )

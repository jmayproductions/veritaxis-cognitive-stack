# Failsafes Layer

## Purpose
Circuit breakers, retry logic, fallback handlers, and error recovery mechanisms.

## Responsibilities
- Retry failed operations with backoff
- Implement circuit breakers for external services
- Provide fallback responses when systems are down
- Handle timeout scenarios
- Graceful degradation
- Error recovery and compensation

## Rules
- Wrap all external calls
- Log all failure events
- Make failure behavior configurable
- Don't cascade failures
- Fail fast when appropriate

## Patterns

### Retry with Exponential Backoff
```
retry(operation, max_attempts, backoff_ms) -> result | error
```

### Circuit Breaker
```
circuit_breaker.execute(operation) -> result | fallback
states: CLOSED | OPEN | HALF_OPEN
```

### Timeout Guard
```
with_timeout(operation, timeout_ms) -> result | timeout_error
```

### Fallback Handler
```
try_with_fallback(primary_op, fallback_op) -> result
```

## Examples
- Retry database connection
- Circuit breaker for external API
- Timeout HTTP requests
- Fallback to cache when service down
- Dead letter queue for failed messages

## Failsafe Policies

See `/policies` directory for executable failsafe specifications:

| Policy | Failure Case | Severity |
|--------|--------------|----------|
| [A001](policies/A001_cross_layer_coupling.policy) | Cross-Layer Coupling | HIGH |
| [A003](policies/A003_non_idempotent_retry.policy) | Non-Idempotent Retry | CRITICAL |
| [A004](policies/A004_cascade_failure.policy) | Cascade Failure | CRITICAL |
| [A006](policies/A006_telemetry_bottleneck.policy) | Telemetry Bottleneck | MEDIUM |
| [A010](policies/A010_terminal_error.policy) | Terminal Error | CRITICAL |
| [A019](policies/A019_error_dominant_system.policy) | Error Dominant System | MEDIUM |

Each policy includes:
- Detection methods
- Immediate response actions
- Degraded mode behavior
- Escalation conditions
- Human intervention triggers

## Configuration
- Max retry attempts
- Backoff strategy
- Timeout thresholds
- Circuit breaker thresholds
- Fallback behavior

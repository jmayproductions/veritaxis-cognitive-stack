# Telemetry Layer

## Purpose
Logging, metrics, tracing, and observability instrumentation.

## Responsibilities
- Structured logging
- Performance metrics
- Distributed tracing
- Error tracking
- Business metrics
- Health checks

## Rules
- Use structured logging (JSON)
- Include correlation IDs
- Log at appropriate levels (DEBUG, INFO, WARN, ERROR)
- Capture timing data
- Don't log sensitive data
- Make telemetry injectable

## Patterns

### Structured Logger
```
log(level, message, context) -> void
levels: DEBUG | INFO | WARN | ERROR | FATAL
```

### Metrics Collector
```
record_metric(name, value, tags) -> void
types: counter | gauge | histogram | timer
```

### Tracer
```
start_span(name) -> span
span.end() -> duration
```

## Examples
- Request/response logging
- Performance timing
- Error rate tracking
- Business event logging
- System health metrics
- Distributed trace spans

## Best Practices
- Use correlation IDs to trace requests across layers
- Sample high-volume events to control costs
- Never log sensitive data (passwords, tokens, PII)
- Use async logging in production
- Set appropriate log retention policies

## Telemetry Schema

See [schema.telemetry](schema.telemetry) for complete observability specification:

**Events (28 defined):**
- Input validation lifecycle
- Business logic execution
- Output formatting
- Failsafe activations (retries, circuit breakers, fallbacks)
- Cross-cutting concerns (requests, errors, performance)
- Security and architecture violations

**Metrics (30+ defined):**
- Request metrics (duration, size, rate)
- Layer-specific metrics (validation, logic, output)
- Failsafe metrics (retries, circuit breakers, timeouts)
- Error metrics (by class, severity, recoverability)
- Performance metrics (CPU, memory, GC)
- Business metrics (operations, transactions)

**Error Classes (9 defined):**
- ValidationError (WARN, not retryable)
- BusinessRuleViolation (ERROR, not retryable)
- TransientError (WARN, retryable)
- DependencyError (ERROR, conditionally retryable)
- TerminalError (FATAL, never retry)
- ConfigurationError (ERROR, not retryable)
- TimeoutError (WARN, retryable)
- ConcurrencyError (WARN, retryable)
- ArchitectureViolation (ERROR, not retryable)

**Confidence Scores:**
- Use when: ML predictions, heuristics, fallback data
- Range: 0.0 (uncertain) to 1.0 (definite)
- Adjust for data staleness and degraded modes

See [implementation_guide.md](implementation_guide.md) for language-specific instrumentation patterns.
- Add correlation IDs to all logs
- Log entry and exit of major operations
- Record timing for all external calls
- Track error rates and types
- Monitor resource usage
- Include contextual metadata

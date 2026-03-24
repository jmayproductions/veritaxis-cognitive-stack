# FFAP Quick Reference

**Failure-First Architecture Pack - One-page guide**

## Installation

```bash
# Option 1: Direct copy
cp -r ffap/ your_project/

# Option 2: pip install
pip install -e .

# Option 3: Git submodule  
git submodule add <repo> vendor/ffap
pip install -e vendor/ffap
```

**Zero dependencies** - only Python stdlib.

## Basic Pattern

```python
from ffap import (
    FailureContract, FailureMode, DetectionSignal,
    RecoveryStrategy, EscalationCondition,
    FFAPMiddleware, RecoveryEngine
)

# 1. Define contract (what can fail + how to recover)
contract = FailureContract(
    module_name="my_service",
    known_failure_modes=[
        FailureMode(name="database_timeout", ...)
    ],
    detection_signals=[
        DetectionSignal(name="slow_query", ...)
    ],
    recovery_strategies=[
        RecoveryStrategy(name="retry", ...)
    ],
    escalation_conditions=[
        EscalationCondition(name="max_attempts_exceeded", ...)
    ]
)

# 2. Add to your app
app.use(FFAPMiddleware(contract=contract))

# 3. Done - failures now auto-handled
```

## Patterns

### Middleware (Easiest)
```python
# Automatic - all failure handling built-in
app.use(FFAPMiddleware(contract=contract))
```

### Manual Recovery
```python
try:
    return operation()
except Exception as e:
    result = recovery.execute(
        failure_mode=classify(e),
        current_state=system_state
    )
    if result.success:
        return result.value
    else:
        escalate(result)
```

### Agent Policy
```python
enforcer = AgentPolicyEnforcer(contract=contract)

check = enforcer.validate_action(
    agent_id=agent,
    action=action,
    state=system_state
)
if check.allowed:
    execute(action)
else:
    log_violation(agent, action)
```

## Components

| Component | Purpose | When to Use |
|-----------|---------|------------|
| **Detection** | See failures | Always - 4 signal types work together |
| **Recovery** | Fix failures | Automatic - retry, fallback, rollback, degrade, isolate |
| **Escalation** | Wake humans | Only when recovery fails |
| **Validation** | Prove promises | Continuous - config, startup, runtime, chaos |
| **Audit** | Track everything | Always - immutable, encrypted logs |
| **Policy** | Safety rules | Multi-agent systems only |

## Detection Signals

```python
from ffap.detection import (
    MetricsDetector,      # latency, error rate, etc.
    SemanticDetector,     # error messages, log patterns
    BehavioralDetector,   # anomalies, unusual patterns
    SilenceDetector       # missing heartbeats
)

detection_signals=[
    MetricsDetector.create("latency > 5000ms"),
    SemanticDetector.create("FATAL_ERROR in logs"),
    BehavioralDetector.create("error_rate_2_sigma"),
    SilenceDetector.create("heartbeat missing 30s")
]
```

## Recovery Strategies

```python
from ffap.recovery import RecoveryType

RecoveryStrategy(
    name="retry_backoff",
    recovery_type=RecoveryType.RETRY,
    max_attempts=3,
    backoff="exponential"
)

RecoveryStrategy(
    name="fallback",
    recovery_type=RecoveryType.FALLBACK,
    fallback_action="use_cached_data"
)

RecoveryStrategy(
    name="degrade",
    recovery_type=RecoveryType.DEGRADE,
    degraded_mode="limited_features"
)

RecoveryStrategy(
    name="isolate",
    recovery_type=RecoveryType.ISOLATE,
    isolation_duration="30s"
)

RecoveryStrategy(
    name="rollback",
    recovery_type=RecoveryType.ROLLBACK,
    rollback_duration="5s"
)
```

## States

```
HEALTHY ─────────→ DEGRADED ─────────→ FAILED
  ↑                   ↑                   ↑
  └───────── recovery paths ────────────┘

HEALTHY:   System operating normally
DEGRADED:  Partial failure, reduced capacity
FAILED:    Can't serve traffic, escalate only
```

## Modes

```python
# Config
mode: "strict"      # Production: block on error, fail fast
mode: "permissive"  # Staging: warn but allow
mode: "audit_only"  # Development: observe only

# When to use
phase 1: audit_only       # Learn what fails
phase 2: permissive       # Verify recovery works  
phase 3: strict           # Production ready
```

## Configuration

```yaml
mode: strict
environment: production

detection:
  profile: production
  enabled: true

response:
  block_on_violation: true

recovery:
  enabled: true
  max_attempts: 3
  timeout_ms: 30000

escalation:
  enabled: true
  channels:
    - type: slack
    - type: pagerduty

agent_policy:
  failure_awareness_required: true

observability:
  audit_enabled: true
```

## Validation

```python
from ffap.validation import ValidationEngine, FailureInjector

validation = ValidationEngine()

# 1. Config validation (startup)
config_report = validation.validate_config(config)
assert config_report.valid

# 2. Startup validation (before traffic)
startup_report = validation.validate_startup()
assert startup_report.overall_passed

# 3. Runtime invariants (continuous)
runtime_report = validation.validate_runtime()

# 4. Failure injection (weekly)
injector = FailureInjector()
failure = injector.inject_failure(
    failure_type="database_timeout",
    target="my_database",
    duration_ms=5000
)
assert failure.recovery_successful

# Trust score
trust_score = proof_manager.calculate_trust_score()
assert trust_score.score >= 0.9  # Excellent
```

## Audit Logs

```json
{
  "timestamp": "2024-01-05T14:23:45Z",
  "event_type": "FAILURE_DETECTED",
  "failure_mode": "database_timeout",
  "detection_signal": "latency_5250ms",
  "system_state": "HEALTHY"
}

{
  "timestamp": "2024-01-05T14:23:48Z",
  "event_type": "RECOVERY_ATTEMPTED",
  "failure_mode": "database_timeout",
  "recovery_strategy": "retry_with_backoff",
  "success": true
}
```

## Monitoring

```python
logs = AuditLogger().read_logs()

# Calculate metrics
detection_latency = avg(log['timestamp'] - log['failure_time'])
recovery_success_rate = count(success) / count(total)
escalation_rate = count(escalations) / count(failures)

# Trust score
trust = (
    drill_pass_rate * 0.4 +
    recovery_success_rate * 0.4 +
    escalation_accuracy * 0.2
)

# Thresholds
if trust >= 0.9: "EXCELLENT"
elif trust >= 0.75: "GOOD"
elif trust >= 0.6: "ACCEPTABLE"
else: "POOR"
```

## Testing

```python
def test_failure_recovery():
    injector = FailureInjector()
    
    # Inject failure
    failure = injector.inject_failure(
        failure_type="database_timeout",
        target="my_database",
        duration_ms=5000
    )
    
    # Verify recovery
    assert failure.recovery_attempted
    assert failure.recovery_successful
    assert system_is_healthy()

def test_failure_escalation():
    # Simulate recovery failure
    escalation = escalation_engine.escalate(
        failure_mode="database_timeout",
        recovery_attempt=failed_recovery
    )
    
    # Verify escalation
    assert escalation.recipient == "on_call_engineer"
    assert len(escalation.context) > 0
```

## Troubleshooting

| Issue | Check | Fix |
|-------|-------|-----|
| "Contract invalid" | `validator.validate(contract)` | Fix errors/warnings |
| "Recovery never ran" | `detector.is_enabled()` | Enable detection |
| "Escalation not triggered" | `config.escalation.enabled` | Enable escalation |
| "No audit logs" | `config.observability.audit_enabled` | Enable audit |
| "Performance slow" | Detection overhead? | Use async detection |

## Key Files

- **README.md** - Overview and quick start
- **INTEGRATION.md** - Add FFAP to your project
- **ARCHITECTURE.md** - Design deep dive
- **ffap/*** - Implementation
- **schemas/*** - YAML config schemas
- **examples/*** - Working examples
- **tests/*** - Test suite

## Guarantees

✅ **Failure Detection** - Every known failure mode detected  
✅ **Recovery Attempt** - Every detected failure triggers recovery  
✅ **Escalation** - Every failed recovery escalates to human  
✅ **Audit Trail** - Every event immutably logged  
✅ **State Integrity** - Invariants continuously verified  

## Next Steps

1. Read [README.md](README.md)
2. Follow [INTEGRATION.md](INTEGRATION.md) 
3. Review [ARCHITECTURE.md](ARCHITECTURE.md)
4. Check [examples/](examples/)
5. Run [tests/](tests/)

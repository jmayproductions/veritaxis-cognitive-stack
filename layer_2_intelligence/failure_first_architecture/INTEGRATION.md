# FFAP Integration Guide

**Failure-First Architecture Pack (FFAP)** is designed to be a modular, drop-in enhancement for existing systems. This guide shows how to integrate FFAP into your project.

## Installation

### Option 1: Direct Integration (Recommended for most projects)

```bash
# Copy the ffap package into your project
cp -r ffap/ your_project/
```

### Option 2: Pip Installation

```bash
# Install from the FFAP directory
pip install -e /path/to/ffap

# Or use requirements.txt
echo "ffap @ file:///path/to/ffap" >> requirements.txt
pip install -r requirements.txt
```

### Option 3: Git Submodule

```bash
git submodule add https://your-repo/ffap.git vendor/ffap
pip install -e vendor/ffap
```

## Zero Dependencies

FFAP has **zero external dependencies** - it uses only Python standard library. This makes it extremely portable:

```python
# Pure stdlib - no external packages needed
import json
import yaml
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import time
import uuid
```

## Quick Integration (3 steps)

### Step 1: Import FFAP Components

```python
from ffap import (
    FailureContract,
    FailureMode,
    DetectionSignal,
    RecoveryStrategy,
    EscalationCondition,
    ModeSelector,
    RecoveryEngine,
    EscalationEngine,
    FFAPMiddleware
)
```

### Step 2: Define Your Failure Contract

```python
contract = FailureContract(
    module_name="my_service",
    version="1.0.0",
    owner="my_team@company.com",
    dependencies=["database", "cache"],
    
    known_failure_modes=[
        FailureMode(
            name="database_timeout",
            probability=Probability.OCCASIONAL,
            impact=Impact.MAJOR,
            triggering_conditions=["DB overload"],
            affected_operations=["query", "write"]
        )
    ],
    
    detection_signals=[
        DetectionSignal(
            name="slow_query",
            signal_type="metric",
            threshold={"operator": ">", "value": 5000, "unit": "ms"},
            detection_latency="5s"
        )
    ],
    
    recovery_strategies=[
        RecoveryStrategy(
            name="retry_backoff",
            applies_to_failures=["database_timeout"],
            recovery_type=RecoveryType.RETRY,
            parameters={"initial_delay": "100ms", "max_delay": "10s"},
            max_attempts=3
        )
    ],
    
    escalation_conditions=[
        EscalationCondition(
            name="recovery_exhausted",
            trigger={"condition": "max_attempts_exceeded"},
            escalation_level=EscalationLevel.URGENT
        )
    ]
)

# Validate the contract
validator = ContractValidator()
validation_report = validator.validate(contract)
assert validation_report.is_valid, f"Contract invalid: {validation_report.errors}"
```

### Step 3: Integrate Into Your Code

#### Option A: Middleware Pattern (HTTP/RPC)

```python
from ffap import FFAPMiddleware, AgentMiddleware

# HTTP server
app = YourWebFramework()

# Add FFAP middleware
ffap_middleware = FFAPMiddleware(contract=contract)
app.use(ffap_middleware)

# Every request now has failure handling
@app.route("/api/data")
def get_data():
    # FFAP middleware automatically:
    # - Detects failures
    # - Triggers recovery
    # - Escalates if needed
    return database.query("SELECT * FROM data")
```

#### Option B: Manual Recovery Pattern

```python
from ffap import RecoveryEngine, EscalationEngine, ModeSelector

recovery = RecoveryEngine(contract=contract)
escalation = EscalationEngine(contract=contract)
mode_selector = ModeSelector(contract=contract)

def critical_operation():
    try:
        # Your code here
        return database.query("SELECT * FROM data")
    except Exception as e:
        # Detect failure
        failure_mode = classify_failure(e)
        
        # Try recovery
        current_mode = mode_selector.current_mode
        result = recovery.execute(
            failure_mode=failure_mode,
            current_mode=current_mode,
            context={"operation": "critical_operation"}
        )
        
        if result.success:
            return result.value
        else:
            # Escalate to humans
            escalation.escalate(
                failure_mode=failure_mode,
                recovery_attempt=result,
                recommended_actions=result.recommended_actions
            )
            raise
```

#### Option C: Agent Policy Pattern (Multi-agent Systems)

```python
from ffap import AgentPolicyEnforcer, AgentAction

enforcer = AgentPolicyEnforcer(contract=contract)

def agent_perform_action(agent_id, action):
    # Check if action is allowed in current system state
    policy_check = enforcer.validate_action(
        agent_id=agent_id,
        action=action,
        current_state=system.current_state
    )
    
    if not policy_check.allowed:
        logger.error(f"Action denied: {policy_check.reason}")
        return {"allowed": False, "reason": policy_check.reason}
    
    # Execute action with failure handling
    try:
        result = action.execute()
        enforcer.track_success(agent_id=agent_id, action=action)
        return result
    except Exception as e:
        # Action failed - track violation
        enforcer.track_violation(
            agent_id=agent_id,
            violation_type=ViolationType.ACTION_FAILURE,
            severity=ViolationSeverity.MEDIUM
        )
        raise
```

## Framework-Specific Examples

### Django Integration

```python
# settings.py
MIDDLEWARE = [
    # ... other middleware
    'ffap.django_middleware.FFAPMiddleware',
]

FFAP = {
    'ENABLED': True,
    'CONTRACT_PATH': 'config/failure_contract.yaml',
    'DETECTION_PROFILE': 'production',
    'MODE': 'strict'
}
```

### FastAPI Integration

```python
from fastapi import FastAPI
from ffap import FFAPMiddleware

app = FastAPI()

# Add FFAP before other middleware
ffap = FFAPMiddleware(contract_path="config/failure_contract.yaml")
app.add_middleware(type(ffap), contract=ffap.contract)
```

### Flask Integration

```python
from flask import Flask
from ffap import FFAPMiddleware

app = Flask(__name__)
app.wsgi_app = FFAPMiddleware(app.wsgi_app, contract_path="config/failure_contract.yaml")
```

### Async/Background Jobs

```python
from ffap import RecoveryEngine

recovery_engine = RecoveryEngine(contract=contract)

async def job_with_failures():
    max_retries = 3
    attempt = 0
    
    while attempt < max_retries:
        try:
            # Your async code
            return await critical_async_operation()
        except Exception as e:
            attempt += 1
            result = recovery_engine.execute_retry(
                failure_mode=classify_failure(e),
                attempt=attempt,
                max_attempts=max_retries
            )
            
            if not result.should_retry:
                raise
            
            await asyncio.sleep(result.backoff_delay_ms / 1000)
```

## Configuration

FFAP uses YAML for configuration. Create a `ffap.config.yaml`:

```yaml
mode: strict  # strict | permissive | audit_only
environment: production  # production | staging | development

detection:
  profile: production  # production | staging | development
  enabled: true

response:
  block_on_violation: true
  emit_events: true
  escalate_on_repeat: true

recovery:
  enabled: true
  max_attempts: 3
  timeout_ms: 30000

escalation:
  enabled: true
  channels:
    - type: slack
      webhook_url: $SLACK_WEBHOOK
    - type: pagerduty
      integration_key: $PAGERDUTY_KEY

agent_policy:
  failure_awareness_required: true
  self_reporting_required: true
  enforcement_level: strict

observability:
  audit_enabled: true
  audit_log_path: ./audit_logs/
  metrics_enabled: true
```

Load config:

```python
from ffap import ConfigLoader

config_loader = ConfigLoader()
config = config_loader.load("ffap.config.yaml")
```

## Validation

FFAP continuously proves its promises:

```python
from ffap.validation import ValidationEngine

validation = ValidationEngine()

# 1. Config validation
config_report = validation.validate_config(config)
assert config_report.valid, f"Config invalid: {config_report.errors}"

# 2. Startup validation  
startup_report = validation.validate_startup()
assert startup_report.overall_passed, "Startup checks failed"

# 3. Runtime invariants (continuous)
runtime_report = validation.validate_runtime(system_state)
if not runtime_report.overall_passed:
    log.warning(f"Invariant violation: {runtime_report.checks}")
```

## Monitoring & Observability

FFAP emits structured audit logs:

```python
# Logs available at: ./audit_logs/
# Format: JSONL (JSON Lines) for easy parsing

# Each entry contains:
{
    "timestamp": "2024-01-01T12:00:00Z",
    "event_type": "FAILURE_DETECTED | RECOVERY_ATTEMPTED | ESCALATION_TRIGGERED",
    "failure_mode": "database_timeout",
    "system_state": "DEGRADED | HEALTHY | FAILED",
    "recovery_strategy": "retry_with_backoff",
    "success": true,
    "context": {...}
}
```

Parse logs:

```python
import json
from pathlib import Path

def parse_audit_logs():
    logs = []
    for line in Path("audit_logs/").glob("*.jsonl"):
        for log_line in line.read_text().splitlines():
            logs.append(json.loads(log_line))
    return logs
```

## Testing

FFAP provides testing utilities:

```python
from ffap.validation import FailureInjector

injector = FailureInjector()

# Test that your code handles timeout
def test_database_timeout_recovery():
    # Inject failure
    failure = injector.inject_failure(
        failure_type="database_timeout",
        target="my_database",
        method="deterministic",
        duration_ms=5000
    )
    
    assert failure.recovery_attempted
    assert failure.recovery_successful
    assert system_is_healthy()
```

## Best Practices

### 1. Define Contracts Early

Define failure contracts before building systems. Contracts are "executable documentation":

```python
# Good: Contract defined first
contract = FailureContract(...)
# Then build system against contract

# Bad: Contract added after system exists
```

### 2. Test All Failure Paths

```python
def test_all_failure_modes():
    for failure_mode in contract.known_failure_modes:
        # Inject that failure
        # Verify recovery works
        # Check escalation if recovery fails
        pass
```

### 3. Monitor Trust Score

```python
from ffap.validation import ProofManager

proof = ProofManager()
trust_score = proof.calculate_trust_score()

# Trust score >= 0.9 (excellent): Production ready
# Trust score >= 0.75 (good): Acceptable
# Trust score >= 0.6 (acceptable): Needs work
# Trust score < 0.6 (poor): Not production ready

assert trust_score.score >= 0.9, f"Not ready: {trust_score.score}"
```

### 4. Rotate Escalation Contacts

Escalation must go to humans who are on-call:

```python
escalation_config = {
    "channels": [
        {"type": "slack", "channel": "#sre-oncall"},
        {"type": "pagerduty", "service_id": "PROD_API"}
    ]
}
```

### 5. Version Your Contracts

```python
contract = FailureContract(
    module_name="payment_service",
    version="2.1.0",  # Bump when failure modes change
    ...
)
```

## Troubleshooting

### Issue: "Contract validation failed"

```python
# Check what's invalid
validator = ContractValidator()
report = validator.validate(contract)

for error in report.errors:
    print(f"❌ {error}")

for warning in report.warnings:
    print(f"⚠️  {warning}")
```

### Issue: "Recovery never executed"

Check your failure detection:

```python
# Verify detection is enabled
assert detector.is_enabled()

# Check detection signals are registered
assert len(detector.registered_signals) > 0

# Verify failure classification
failure_mode = classifier.classify(exception)
assert failure_mode is not None
```

### Issue: "Escalation never triggered"

```python
# Check escalation config
assert config.escalation.enabled

# Verify channels are configured
for channel in config.escalation.channels:
    assert channel.is_valid()

# Check on-call contact is up-to-date
assert contact_manager.get_on_call() is not None
```

## Migration Checklist

When integrating FFAP into an existing system:

- [ ] Define failure contract (list all known failure modes)
- [ ] Add detection signals (metrics, logs, semantic signals)
- [ ] Implement recovery strategies (retry, fallback, rollback, isolation)
- [ ] Configure escalation (define on-call contacts)
- [ ] Add validation (config, startup, runtime)
- [ ] Set up monitoring (audit logs, metrics, alerts)
- [ ] Test failure paths (inject each failure, verify recovery)
- [ ] Deploy with audit_only mode first
- [ ] Gradually move to strict mode as confidence increases
- [ ] Monitor trust score (track drill_pass_rate, recovery_success_rate)

## Support

For issues or questions:

1. Check [README.md](README.md) for overview
2. Review [ARCHITECTURE.md](ARCHITECTURE.md) for design principles
3. Check specific section docs: `SECTION_*.md`
4. Review examples: `examples/`
5. Run tests: `pytest tests/`

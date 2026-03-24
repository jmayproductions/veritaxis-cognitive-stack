# Failure-First Architecture Pack (FFAP)

**Constitutional foundation for production-grade failure handling in Python.**

> "Failure is inevitable. Stop pretending it's not. Engineer for it."

## Why FFAP?

Most systems fail because:
1. Failures are treated as edge cases, not first-class states
2. Recovery is improvised, not architected
3. Humans are paged without context
4. Systems silently degrade instead of failing fast

FFAP makes **failure a core architectural concern** — not an afterthought.

## What FFAP Provides

### ✅ Failure Contracts

Define *what* can fail and *how* before you build:

```python
from ffap import FailureContract, FailureMode, Probability, Impact

contract = FailureContract(
    module_name="payment_service",
    version="1.0.0",
    owner="payments-team@company.com",
    
    known_failure_modes=[
        FailureMode(
            name="payment_gateway_timeout",
            probability=Probability.OCCASIONAL,
            impact=Impact.MAJOR,
            triggering_conditions=["Gateway overload", "Network partition"],
            affected_operations=["process_payment", "refund"]
        )
    ]
)
```

### ✅ Multi-Signal Detection

Detect failures using 4 signal types:

```python
detection_signals=[
    # Metrics: Latency, error rate, queue depth
    MetricsDetector.create("request_latency > 5000ms"),
    
    # Semantics: Specific error messages, log patterns
    SemanticDetector.create("FATAL_ERROR in logs"),
    
    # Behavioral: Unusual patterns over time
    BehavioralDetector.create("error_rate_spike"),
    
    # Silence: Missing signals indicate failure
    SilenceDetector.create("heartbeat missing for 30s")
]
```

### ✅ Automatic Recovery

Multiple recovery strategies execute automatically:

```python
recovery_strategies=[
    # Retry with exponential backoff
    RecoveryStrategy(
        name="retry_backoff",
        recovery_type=RecoveryType.RETRY,
        max_attempts=3,
        backoff="exponential"
    ),
    
    # Fallback to alternate implementation
    RecoveryStrategy(
        name="fallback_cache",
        recovery_type=RecoveryType.FALLBACK,
        fallback_action="serve_from_cache"
    ),
    
    # Graceful degradation
    RecoveryStrategy(
        name="degrade_gracefully",
        recovery_type=RecoveryType.DEGRADE,
        degraded_mode="limited_features"
    ),
    
    # Isolate the failure
    RecoveryStrategy(
        name="circuit_breaker",
        recovery_type=RecoveryType.ISOLATE,
        isolation_duration="30s"
    )
]
```

### ✅ Human Escalation (Last Resort)

When recovery is exhausted, escalate with context:

```python
escalation_conditions=[
    EscalationCondition(
        name="recovery_exhausted",
        trigger={"condition": "max_attempts_exceeded"},
        escalation_level=EscalationLevel.URGENT,
        recipient="on_call_engineer",
        context_included=[
            "failure_timeline",
            "recovery_attempts", 
            "system_state",
            "recommended_actions"
        ]
    )
]
```

### ✅ Continuous Validation

Prove FFAP keeps its promises:

```python
from ffap.validation import ValidationEngine, FailureInjector

validation = ValidationEngine()

# Config validation
config_report = validation.validate_config(config)

# Startup validation
startup_report = validation.validate_startup()

# Runtime invariants (continuous)
runtime_report = validation.validate_runtime()

# Failure injection (controlled chaos)
injector = FailureInjector()
failure = injector.inject_failure(
    failure_type="database_timeout",
    target="my_database",
    duration_ms=5000
)
assert failure.recovery_successful  # Proof
```

## Core Axioms

FFAP is built on 6 non-negotiable axioms:

1. **Failure is inevitable** - Design for it
2. **Detection precedes recovery** - Blind recovery is guessing
3. **Recovery precedes escalation** - Humans are the last resort
4. **Humans are error-prone** - Minimize their work
5. **Silence is failure** - Missing signals indicate problems  
6. **State integrity > Availability** - Better to stop than corrupt data

## Key Features

| Feature | Benefit |
|---------|---------|
| **Zero Dependencies** | Drop into any Python project |
| **Framework Agnostic** | Works with Django, FastAPI, Flask, async, background jobs, etc. |
| **Executable Contracts** | Failure modes are validated, not documents |
| **Multi-Signal Detection** | Catches failures no single detector would see |
| **Automatic Recovery** | Failures fixed before humans notice |
| **Controlled Chaos** | Failure injection proves recovery works |
| **Audit Trail** | Complete record of every failure + recovery |
| **Trust Scoring** | Quantified confidence in system reliability |
| **Policy Enforcement** | Multi-agent systems can't violate safety rules |
| **Modular Design** | Use what you need, leave what you don't |

## Quick Start

### 1️⃣ Install (zero external dependencies)

```bash
pip install -e .
# Or just copy the ffap/ folder into your project
```

### 2️⃣ Define Your Failure Contract

```python
from ffap import FailureContract, FailureMode, Probability, Impact

contract = FailureContract(
    module_name="my_service",
    version="1.0.0",
    owner="my_team",
    dependencies=["database", "cache"],
    
    known_failure_modes=[
        FailureMode(
            name="database_timeout",
            probability=Probability.OCCASIONAL,
            impact=Impact.MAJOR,
            triggering_conditions=["DB overload"],
            affected_operations=["query"]
        )
    ]
)
```

### 3️⃣ Add Failure Handling

```python
from ffap import FFAPMiddleware

# HTTP/RPC servers
app.use(FFAPMiddleware(contract=contract))

# Or manually
from ffap import RecoveryEngine

recovery = RecoveryEngine(contract=contract)
result = recovery.execute(failure_mode="database_timeout")
```

### 4️⃣ Test It

```python
from ffap.validation import FailureInjector

injector = FailureInjector()
failure = injector.inject_failure(
    failure_type="database_timeout",
    target="my_database",
    duration_ms=5000
)
assert failure.recovery_successful
```

That's it. You now have production-grade failure handling.

## Architecture Sections

FFAP is organized into 7 sections:

| Section | Purpose | Status |
|---------|---------|--------|
| **0: Axioms** | Foundation principles | ✅ Complete |
| **1: Contract** | Executable failure specs | ✅ Complete |
| **2: Detection** | Multi-signal failure detection | ✅ Complete |
| **3: Failure Modes** | System state management | ✅ Complete |
| **4: Recovery** | Automatic failure recovery | ✅ Complete |
| **5: Escalation** | Human-in-the-loop resolution | ✅ Complete |
| **6: Interfaces** | Drop-in middleware & policies | ✅ Complete |
| **7: Validation** | Continuous proof of promises | ✅ Complete |

## Documentation

- **[INTEGRATION.md](INTEGRATION.md)** - How to add FFAP to your project (start here)
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Design principles and patterns
- **[SECTION_*.md](SECTION_2_DETECTION.md)** - Deep dives into each section
- **[examples/](examples/)** - Runnable examples for each pattern
- **[tests/](tests/)** - Comprehensive test suite

## Example: E-Commerce Checkout

```python
from ffap import (
    FailureContract, FailureMode, RecoveryStrategy, 
    EscalationCondition, FFAPMiddleware, RecoveryEngine
)

# Define what can fail
contract = FailureContract(
    module_name="checkout_service",
    version="1.0.0",
    owner="commerce_team",
    
    known_failure_modes=[
        # Failure 1: Payment processor is slow
        FailureMode(
            name="payment_processor_slow",
            probability=Probability.RARE,
            impact=Impact.MAJOR,
            triggering_conditions=["Payment API latency > 10s"],
            affected_operations=["process_payment"]
        ),
        
        # Failure 2: Inventory service is down
        FailureMode(
            name="inventory_unavailable",
            probability=Probability.OCCASIONAL,
            impact=Impact.MAJOR,
            triggering_conditions=["Inventory service returns 503"],
            affected_operations=["reserve_inventory"]
        ),
    ],
    
    detection_signals=[
        # Detect slow payment processing
        MetricsDetector.create("payment_latency > 10000ms"),
        
        # Detect inventory service down
        MetricsDetector.create("inventory_error_rate > 0.5"),
        
        # Detect missing heartbeat
        SilenceDetector.create("inventory_heartbeat missing for 30s")
    ],
    
    recovery_strategies=[
        # If payment processor is slow: retry with backoff
        RecoveryStrategy(
            name="retry_payment",
            applies_to_failures=["payment_processor_slow"],
            recovery_type=RecoveryType.RETRY,
            max_attempts=3,
            backoff="exponential"
        ),
        
        # If inventory is down: use last-known state from cache
        RecoveryStrategy(
            name="fallback_inventory",
            applies_to_failures=["inventory_unavailable"],
            recovery_type=RecoveryType.FALLBACK,
            fallback_action="use_cached_inventory"
        ),
    ],
    
    escalation_conditions=[
        # If payment retry fails 3 times: escalate to SRE
        EscalationCondition(
            name="payment_recovery_exhausted",
            trigger={"condition": "max_attempts_exceeded"},
            escalation_level=EscalationLevel.URGENT,
            recipient="sre_oncall"
        ),
        
        # If inventory is down > 5 minutes: escalate to ops
        EscalationCondition(
            name="inventory_outage_long",
            trigger={"condition": "failure_duration > 300s"},
            escalation_level=EscalationLevel.CRITICAL,
            recipient="ops_lead"
        ),
    ]
)

# Add to your Flask/FastAPI/Django app
app.use(FFAPMiddleware(contract=contract))

# Now every checkout request automatically:
# ✅ Detects failures using multiple signals
# ✅ Attempts recovery (retry, fallback, degrade)
# ✅ Escalates to humans if recovery fails
# ✅ Logs complete audit trail
```

## Testing Failure Paths

```python
from ffap.validation import FailureInjector, DrillScheduler

def test_payment_timeout_recovery():
    """Prove payment timeout recovery works"""
    injector = FailureInjector()
    
    # Inject payment processor timeout
    failure = injector.inject_failure(
        failure_type="payment_processor_slow",
        target="payment_api",
        duration_ms=15000
    )
    
    # Verify recovery was attempted
    assert failure.recovery_attempted
    
    # Verify it succeeded
    assert failure.recovery_successful
    
    # Verify confidence was restored
    assert failure.state_after["confidence_score"] >= 0.8

def test_inventory_fallback_recovery():
    """Prove inventory fallback recovery works"""
    injector = FailureInjector()
    
    # Inject inventory service down
    failure = injector.inject_failure(
        failure_type="inventory_unavailable",
        target="inventory_service",
        duration_ms=5000
    )
    
    # Verify fallback strategy was used
    assert failure.state_after["recovery_strategy"] == "fallback_inventory"
    assert failure.recovery_successful
```

## Monitoring

FFAP writes immutable audit logs:

```json
{
    "timestamp": "2024-01-05T14:23:45Z",
    "event_type": "FAILURE_DETECTED",
    "failure_mode": "payment_processor_slow",
    "detection_signal": "payment_latency_5250ms",
    "system_state": "HEALTHY"
}

{
    "timestamp": "2024-01-05T14:23:48Z",
    "event_type": "RECOVERY_ATTEMPTED",
    "failure_mode": "payment_processor_slow",
    "recovery_strategy": "retry_with_backoff",
    "attempt": 1,
    "success": true
}
```

Parse and monitor:

```python
from ffap import AuditLogger

logs = AuditLogger().read_logs()

# Calculate trust score
trust_score = sum(1 for log in logs if log["event_type"] == "RECOVERY_ATTEMPTED" and log["success"]) / len(logs)

print(f"Recovery success rate: {trust_score:.1%}")
```

## License

MIT - Use freely in commercial projects

## Support

- 📖 [INTEGRATION.md](INTEGRATION.md) - How to integrate FFAP
- 🏗️ [ARCHITECTURE.md](ARCHITECTURE.md) - Design deep dive
- 📚 [SECTION_*.md](SECTION_2_DETECTION.md) - Detailed documentation
- 💬 [examples/](examples/) - Working examples
- ✅ [tests/](tests/) - Test suite

## Next Steps

1. Read [INTEGRATION.md](INTEGRATION.md) to add FFAP to your project
2. Review [ARCHITECTURE.md](ARCHITECTURE.md) for design patterns
3. Run `pytest tests/` to validate your environment
4. Check `examples/` for your use case
5. Define your failure contract
6. Start with `audit_only` mode
7. Move to `strict` mode when confident


```python
from ffap import (
    FailureContract, FailureMode, DetectionSignal,
    RecoveryStrategy, EscalationCondition, RollbackCapability,
    Probability, Impact, RecoveryType, EscalationLevel
)

contract = FailureContract(
    module_name="my_service",
    version="1.0.0",
    owner="my_team",
    dependencies=["database", "cache"],
    
    # What can fail?
    known_failure_modes=[
        FailureMode(
            name="database_timeout",
            probability=Probability.OCCASIONAL,
            impact=Impact.MAJOR,
            triggering_conditions=["DB overload", "Network partition"],
            affected_operations=["user_query", "data_write"]
        )
    ],
    
    # How do we detect it?
    detection_signals=[
        DetectionSignal(
            name="query_latency",
            signal_type="metric",
            threshold={"operator": ">", "value": 5000, "unit": "ms"},
            detection_latency="10s"
        )
    ],
    
    # How do we recover?
    recovery_strategies=[
        RecoveryStrategy(
            name="retry_with_backoff",
            applies_to_failures=["database_timeout"],
            recovery_type=RecoveryType.RETRY,
            parameters={"initial_delay": "100ms", "max_delay": "10s"},
            max_attempts=3,
            timeout="30s",
            success_criteria={"response_received": True}
        )
    ],
    
    # When do we escalate to humans?
    escalation_conditions=[
        EscalationCondition(
            name="recovery_exhausted",
            trigger={"condition": "max_attempts_exceeded"},
            escalation_level=EscalationLevel.URGENT,
            recipient="on_call_engineer",
            context_included=["failure_timeline", "recovery_attempts"],
            suggested_actions=["Check DB health", "Review logs"]
        )
    ],
    
    # Can we rollback?
    rollback_capability=RollbackCapability(
        supported=True,
        mechanism="feature_flag",
        rollback_duration="5s",
        data_loss_risk="none",
        validation_required=True
    )
)
```

### 2. Build FFAP-Compliant Component

```python
from ffap import FailureFirstComponent

class MyService(FailureFirstComponent):
    def __init__(self):
        super().__init__("my_service", contract)
        
    def health_check(self):
        return {
            "status": "healthy",
            "latency_ms": 45,
            "error_rate": 0.001
        }
        
    def do_work(self):
        # Emit heartbeat (axiom: silence_is_failure)
        self.emit_heartbeat()
        
        # Detect failures
        latency = self.measure_latency()
        failure = self.detect_failure("query_latency", latency)
        
        if failure:
            # Automatic recovery workflow
            self.handle_failure(failure, context={"latency": latency})
```

### 3. Use Pattern Enforcement Decorators

```python
from ffap.decorators import retry_with_backoff, circuit_breaker

@retry_with_backoff(max_attempts=3, initial_delay=0.1)
@circuit_breaker(failure_threshold=5)
def risky_operation():
    # Your code here
    pass
```

## Project Structure

```
ffap/
├── __init__.py           # Package exports
├── exceptions.py         # Exception hierarchy
├── state.py              # State machine (HEALTHY → DEGRADED → UNSTABLE → FAILED → ISOLATED)
├── contract.py           # Failure contract definitions & validation
├── component.py          # Base component class
├── decorators.py         # Pattern enforcement decorators
└── audit.py              # Audit logging & escalation

examples/
├── database_component.py # Real-world example
└── test_ffap.py         # Unit tests

YAML Contracts:
├── ffap_axioms.yaml
├── forbidden_patterns.yaml
├── failure_state_model.yaml
└── failure_contract.schema.yaml
```

## State Machine

All components follow this state model:

```
HEALTHY ──┐
          ├──→ DEGRADED ──→ UNSTABLE ──→ FAILED ──→ ISOLATED
          │                    ↓           ↓
          └────────────────────┴───────────┘
```

- **HEALTHY**: Operating within expected bounds
- **DEGRADED**: Soft-fail active, functionality reduced
- **UNSTABLE**: Repeated failures, recovery in progress
- **FAILED**: Hard stop triggered
- **ISOLATED**: Component quarantined to protect system

## Forbidden Patterns

FFAP prevents these anti-patterns:

- ❌ `catch_and_ignore` - Silent failures
- ❌ `retry_without_backoff` - Thundering herd
- ❌ `retry_without_limit` - Infinite loops
- ❌ `alert_without_diagnosis` - Alert fatigue
- ❌ `mutate_state_on_unknown` - State corruption
- ❌ `escalate_without_context` - Useless pages
- ❌ `recover_without_audit_log` - No forensics

## Running Tests

```bash
python examples/test_ffap.py
```

## Running Example

```bash
python examples/database_component.py
```

## Integration Gate

Before integration, components must pass contract validation:

```python
from ffap import ContractValidator

# Blocks integration if incomplete
ContractValidator.validate_or_raise(your_contract)
```

## License

MIT License - See LICENSE file

## Contributing

See CONTRIBUTING.md for development guidelines.

---

**Built with Claude Opus 4.5** - Adversarial reasoning for production resilience

# API Reference

## Core Classes

### GracefulDegradationEngine

Main engine class that handles all degradation logic.

```python
from gde import GracefulDegradationEngine, EngineConfig

engine = GracefulDegradationEngine(config)
```

#### Initialization

```python
config = EngineConfig(
    max_failures_before_degradation=5,
    recovery_timeout_seconds=60,
    alert_on_degradation=True
)

engine = GracefulDegradationEngine(config)
```

**EngineConfig Parameters:**
- `max_failures_before_degradation` (int): Consecutive failures before triggering degradation
- `recovery_timeout_seconds` (int): Seconds to wait before attempting recovery
- `alert_on_degradation` (bool): Whether to emit alerts when degrading
- `enable_observability` (bool): Enable Prometheus/OTEL metrics
- `config_file_path` (str): Path to YAML config file

#### Methods

##### `get_decision()`
Get degradation decision for a request.

```python
decision = engine.get_decision(
    user_id="user123",
    request_type="summarize",
    context_tokens=1500
)

if decision.is_degraded:
    # Serve degraded response
    handle_degradation(decision)
else:
    # Normal processing
    handle_normal(decision)
```

**Parameters:**
- `user_id` (str, required): User making request
- `request_type` (str, optional): Type of request for routing
- `context_tokens` (int, optional): Estimated token usage
- `tenant_id` (str, optional): Multi-tenant identifier

**Returns: Decision object**
```python
{
    "is_degraded": False,
    "strategy": None,
    "reason": None,
    "metadata": {},
    "can_retry": False
}
```

##### `signal_system_state()`
Update system health signals.

```python
engine.signal_system_state(
    service_name="llm-api",
    latency_ms=2500,
    error_rate=0.15,
    cpu_percent=75,
    memory_percent=60
)
```

**Parameters:**
- `service_name` (str, required): Service identifier
- `latency_ms` (float): Request latency in milliseconds
- `error_rate` (float): Error rate 0.0–1.0
- `cpu_percent` (float): CPU usage 0–100
- `memory_percent` (float): Memory usage 0–100
- `disk_io_ops` (int): Disk I/O operations/sec
- `network_bandwidth_bytes` (int): Network bytes/sec
- `queue_depth` (int): Pending requests in queue
- `provider_quota_remaining` (int): Remaining API quota
- `token_rate_per_sec` (float): Token consumption rate

##### `set_tenant_budget()`
Set budget limits for a tenant (v1.6+).

```python
engine.set_tenant_budget(
    tenant_id="acme-corp",
    daily_tokens=1_000_000,
    priority_tier="gold",
    max_concurrent_requests=100
)
```

**Parameters:**
- `tenant_id` (str): Tenant identifier
- `daily_tokens` (int): Daily token budget
- `priority_tier` (str): "free" | "standard" | "gold" | "platinum"
- `max_concurrent_requests` (int): Max parallel requests

##### `set_sla_target()`
Set SLA targets for a tenant (v1.6+).

```python
engine.set_sla_target(
    tenant_id="acme-corp",
    p99_latency_ms=500,
    availability_percent=99.95,
    error_rate_max=0.01
)
```

**Parameters:**
- `tenant_id` (str): Tenant identifier
- `p99_latency_ms` (int): P99 latency SLA
- `availability_percent` (float): Availability target
- `error_rate_max` (float): Max acceptable error rate

##### `get_audit_logs()`
Retrieve audit trail of decisions.

```python
logs = engine.get_audit_logs(
    limit=100,
    tenant_id="acme-corp",
    since_timestamp="2026-01-15T10:00:00Z"
)

for event in logs:
    print(event)
```

**Parameters:**
- `limit` (int): Max events to return
- `tenant_id` (str, optional): Filter by tenant
- `user_id` (str, optional): Filter by user
- `since_timestamp` (str, optional): ISO 8601 timestamp

**Returns: List of audit events**
```python
[
    {
        "timestamp": "2026-01-15T10:30:45Z",
        "event": "degradation_triggered",
        "reason": "latency",
        "strategy": "model_switch",
        "user_id": "user123",
        "tenant_id": "acme-corp"
    }
]
```

##### `get_status()`
Get current engine status and degradation stats.

```python
status = engine.get_status()
print(f"Degradations active: {status['active_degradations']}")
print(f"Recovery in progress: {status['recovery_in_progress']}")
```

**Returns:**
```python
{
    "active_degradations": 2,
    "recovery_in_progress": False,
    "last_decision_at": "2026-01-15T10:30:45Z",
    "tenants_affected": ["acme-corp", "startup-inc"],
    "total_decisions": 145230,
    "total_degradations": 234,
    "uptime_percent": 99.87
}
```

---

## FastAPI Integration

### GracefulDegradationMiddleware

Drop-in middleware for FastAPI applications.

```python
from fastapi import FastAPI
from gde.middleware import GracefulDegradationMiddleware

app = FastAPI()
app.add_middleware(
    GracefulDegradationMiddleware,
    config_path="config.yaml"
)

@app.post("/api/complete")
async def complete(request: CompletionRequest):
    return {"response": "..."}
```

The middleware automatically:
- Intercepts all requests
- Gets degradation decision
- Tracks latency and errors
- Adds response headers
- Logs audit trail

**Response Headers Added:**
```
X-GDE-Degraded: true|false
X-GDE-Strategy: model_switch|cached|queued|rejected
X-GDE-Request-ID: unique-id
```

---

## Configuration

### YAML Configuration (v1.4+)

```yaml
# config.yaml
engine:
  max_failures_before_degradation: 5
  recovery_timeout_seconds: 60
  enable_observability: true

degradation_rules:
  - name: high_latency
    condition: latency_ms > 2000
    action: serve_cached
    threshold_duration: 5  # seconds

  - name: high_error_rate
    condition: error_rate > 0.15
    action: use_fallback_model
    threshold_duration: 10

  - name: quota_exceeded
    condition: provider_quota_remaining < 100
    action: queue_and_retry
    retry_backoff: exponential
    max_retries: 3

strategies:
  model_switch:
    priority: 5
    primary: openai
    fallbacks:
      - anthropic
      - local_model

  serve_cached:
    priority: 6
    max_cache_age_seconds: 3600

  queue_and_retry:
    priority: 7
    queue_timeout: 300
    backoff_base: 2
    max_backoff: 60

tenants:
  acme-corp:
    daily_tokens: 1_000_000
    priority: gold
    sla:
      p99_latency_ms: 500
      availability_percent: 99.95
```

### Environment Variables

```bash
GDE_MAX_FAILURES=5
GDE_RECOVERY_TIMEOUT=60
GDE_CONFIG_FILE=/etc/gde/config.yaml
GDE_ENABLE_PROMETHEUS=true
GDE_PROMETHEUS_PORT=8001
GDE_ENABLE_OTEL=true
GDE_OTEL_ENDPOINT=http://localhost:4317
```

---

## Observability (v1.7+)

### Prometheus Metrics

All metrics are prefixed with `gde_`.

```python
# Counter: Total decisions made
gde_decisions_total{
    strategy="normal",
    tenant="acme-corp"
} 145230

# Gauge: Currently degraded services
gde_degradations_active{
    reason="latency",
    tenant="acme-corp"
} 2

# Histogram: Recovery time
gde_recovery_time_seconds_bucket{
    le="1.0"
} 45
gde_recovery_time_seconds_bucket{
    le="60.0"
} 234
```

### OpenTelemetry Tracing

All decisions emit OpenTelemetry spans:

```python
# Trace structure
gde.decision
  ├─ attributes:
  │  ├─ gde.user_id = "user123"
  │  ├─ gde.tenant_id = "acme-corp"
  │  ├─ gde.strategy = "model_switch"
  │  ├─ gde.reason = "latency"
  │  └─ gde.decision_time_ms = 0.8
```

### Structured Logging

All audit logs emitted as JSON:

```json
{
  "timestamp": "2026-01-15T10:30:45.123Z",
  "event": "degradation_triggered",
  "event_id": "evt-xyz123",
  "request_id": "req-abc456",
  "user_id": "user123",
  "tenant_id": "acme-corp",
  "reason": "latency",
  "threshold_value": 2000,
  "actual_value": 2500,
  "strategy": "model_switch",
  "duration_ms": 0.8,
  "level": "info"
}
```

---

## Error Handling

### Decision Failures

If decision engine encounters an error, it returns a safe default:

```python
decision = engine.get_decision(user_id="user123")
# Even if error, returns: {"is_degraded": False, "strategy": None}
```

### Exceptions

```python
from gde import DegradationError, ConfigurationError

try:
    engine.set_tenant_budget(tenant_id="bad", daily_tokens=-1)
except ConfigurationError as e:
    print(f"Invalid config: {e}")

try:
    decision = engine.get_decision(user_id=None)
except DegradationError as e:
    print(f"Engine error: {e}")
```

---

## Type Hints

All APIs are fully type-hinted for IDE support:

```python
from gde import GracefulDegradationEngine, EngineConfig, Decision
from typing import Optional

engine: GracefulDegradationEngine = GracefulDegradationEngine(config)

decision: Decision = engine.get_decision(
    user_id="user123",
    request_type="summarize"
)

status: dict = engine.get_status()
```

---

## Backwards Compatibility

GDE v1.7 maintains backwards compatibility with v1.0 APIs:

```python
# v1.0 style (still works)
decision = engine.get_decision(user_id="user123")

# v1.6+ style (with tenant support)
decision = engine.get_decision(
    user_id="user123",
    tenant_id="acme-corp"
)
```

---

See [examples/](../examples/) for complete working code samples.

# Architecture Guide

## System Overview

The Graceful Degradation Engine (GDE) is a reliability system for AI services that automatically manages failure scenarios. It operates at the request level, making split-second decisions about whether to:

1. **Serve normally** — Full processing with primary provider
2. **Degrade gracefully** — Use fallback model, cached data, reduced features
3. **Queue and retry** — Buffer request for later processing
4. **Fail safely** — Reject with clear explanation

## Core Components

### 1. Failure Detector
Monitors 9 system signals:
- Latency (p50, p95, p99)
- Error rate (percent)
- CPU and memory usage
- Disk I/O operations
- Network bandwidth
- Queue depth
- Provider quota
- Token consumption rate

### 2. Decision Engine
Evaluates decisions in order:
1. **Security** (auth/authz failures fail-secure)
2. **Cost** (budget enforcement)
3. **Service Health** (model switching, caching)
4. **Recovery** (retry with backoff)
5. **Load Shedding** (reject gracefully)

Decisions return:
- `is_degraded` — boolean, indicates reduced service
- `strategy` — which degradation strategy to apply
- `reason` — why this decision was made
- `metadata` — recovery info, retry params

### 3. Strategy Executor
Implements 20 degradation strategies:

| Priority | Strategy | Use Case |
|----------|----------|----------|
| 1 | Auth Fail-Secure | Security boundaries |
| 2 | Cost Limit Reject | Budget protection |
| 3 | Model Switch | Provider unavailable |
| 4 | Cached Response | Quick recovery |
| 5 | Context Truncation | Token limits |
| 6 | Queue Request | Temporary overload |
| 7 | Load Shed | Sustained overload |

### 4. Recovery Manager
Handles automatic recovery:
- Exponential backoff (10s → 60s)
- Provider health checks
- Automatic retry of queued requests
- Recovery event logging

### 5. Audit Logger
Records all decisions for compliance:
```json
{
  "timestamp": "2026-01-15T10:30:45Z",
  "event": "degradation_triggered",
  "reason": "latency",
  "threshold": 2000,
  "actual_value": 2500,
  "strategy": "model_switch",
  "user_id": "user123",
  "tenant_id": "acme-corp",
  "request_id": "req-xyz"
}
```

## Request Flow

```
Incoming Request
    ↓
[Tenant Router] → Check tenant budget/SLA
    ↓ (OK)
[Failure Detector] → Signal latest system state
    ↓
[Decision Engine] → Evaluate 5 decision layers
    ↓
┌─────────────────────────────────────────────────┐
│                  DECISION                       │
├─────────────────────────────────────────────────┤
│ Proceed?           → Normal processing          │
│ Degrade?           → Apply strategy             │
│ Queue?             → Store for async            │
│ Reject?            → Fail with explanation      │
└─────────────────────────────────────────────────┘
    ↓
[Strategy Executor] → Implement chosen strategy
    ↓
[Audit Logger] → Record event
    ↓
[Observability] → Emit metrics/traces/logs
    ↓
Response to Client
```

## Data Flow

### State Tracking
GDE maintains per-tenant, per-user state:
```python
{
  "tenant_id": {
    "daily_tokens_used": 500_000,
    "daily_tokens_budget": 1_000_000,
    "active_degradations": 2,
    "last_recovery_attempt": "2026-01-15T10:30:00Z",
    "users": {
      "user123": {
        "current_quota_tier": "standard",
        "requests_today": 150,
        "degradation_count": 3
      }
    }
  }
}
```

### Configuration Loading
1. **Startup:** Load from YAML/env
2. **Hot Reload:** Watch config file for changes
3. **Runtime Override:** API endpoints for manual control
4. **Validation:** All config changes validated before apply

### Metrics Emission
- **Prometheus:** Gauge/counter/histogram metrics (v1.7)
- **OpenTelemetry:** Traces with baggage (v1.7)
- **Logs:** Structured JSON (v1.7)

## Failure Handling Strategies

### 1. Model Switching (Priority 3)
When primary LLM unavailable:
```
OpenAI (unavailable)
    ↓
Anthropic (fallback)
    ↓
Local model (fallback-2)
    ↓
Cached response (fallback-3)
    ↓
Reject
```

### 2. Context Reduction (Priority 4)
When context window exceeded:
1. Truncate oldest context
2. Summarize context
3. Reduce output length
4. Use shorter prompt format

### 3. Load Shedding (Priority 7)
When sustained overload:
1. Queue new requests (30s window)
2. Reject excess queue
3. Fail with 503 Service Unavailable

### 4. Cost Control (Priority 2)
When approaching token budget:
1. Switch to cheaper model
2. Compress prompts
3. Reject non-essential requests
4. Hard-fail when budget exceeded

## Recovery Sequence

Recovery happens automatically when system stabilizes:

```
DEGRADED STATE
    ↓
Wait 10 seconds
    ↓
Check provider health (latency, error rate)
    ↓
If healthy:
    ↓
Process queued requests with backoff
    ↓
Re-enable primary model
    ↓
Monitor for regression (60s)
    ↓
NORMAL STATE
```

## Integration Points

### FastAPI Middleware
```python
app.add_middleware(GracefulDegradationMiddleware)
# Intercepts all requests before routing
```

### LLM Router
```python
response = engine.route_llm(
    prompt=user_input,
    providers=["openai", "anthropic", "local"]
)
```

### YAML Configuration
```yaml
degradation_rules:
  - name: high_latency
    condition: latency_ms > 2000
    action: serve_cached
```

### Observability Export
```python
# Automatic Prometheus metrics
# gde_degradations_active{tenant="acme-corp"}
# gde_recovery_time_seconds

# OpenTelemetry spans
# gde.decision {span_id, baggage}

# JSON audit logs
# {"event": "degradation", ...}
```

## Multi-Tenant Isolation

Each tenant is isolated:
- Separate budget tracking
- Per-tenant SLA targets
- Tenant-specific strategies
- Audit logs per tenant

```python
engine.set_tenant_budget(
    tenant_id="acme-corp",
    daily_tokens=1_000_000,
    priority_tier="gold"
)

decision = engine.get_decision(
    tenant_id="acme-corp",
    user_id="user123"
)
# Decision respects acme-corp's budget
```

## Performance Characteristics

- **Decision latency:** < 1ms (p99)
- **Memory overhead:** ~5MB base + 1MB per 10k users
- **CPU overhead:** < 2% typical load
- **Recovery time:** 60s default (configurable)
- **Async-compatible:** No blocking I/O

## Error Boundaries

GDE protects against:
- LLM provider failures
- Cache layer failures
- Database connection issues
- Rate limiting from providers
- Quota/cost explosions
- Network timeouts
- Token counter desync

GDE does NOT protect against:
- Malformed user input
- Invalid API keys
- Completely unreachable infrastructure
- Cascading failures beyond thresholds

---

See [DEPLOYMENT.md](DEPLOYMENT.md) for production setup details.

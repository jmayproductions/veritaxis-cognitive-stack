# Getting Started with Graceful Degradation Engine

## 60-Second Install & Test

```bash
# 1. Install (no dependencies required)
pip install graceful-degradation-engine

# 2. Create a Python file
cat > test_gde.py << 'EOF'
from gde import GracefulDegradationEngine, EngineConfig

# Initialize engine
config = EngineConfig(max_failures_before_degradation=5)
engine = GracefulDegradationEngine(config)

# Signal system health
engine.signal_system_state(
    service_name="my-api",
    latency_ms=1200,
    error_rate=0.05
)

# Get decision for a user
decision = engine.get_decision(user_id="user123")

print(f"Degraded: {decision.is_degraded}")
print(f"Strategy: {decision.strategy}")
print("✓ GDE is working!")
EOF

# 3. Run it
python test_gde.py
```

**Output**: `Degraded: False` + `✓ GDE is working!`

---

## What Is GDE?

Graceful Degradation Engine is a **reliability module** that automatically protects your AI services from failures by:

1. **Detecting** when systems degrade (latency, errors, quota)
2. **Deciding** how to respond (cache data, switch models, queue requests)
3. **Recovering** automatically when systems stabilize

**Key idea**: Never hard-fail. Always serve something useful.

---

## Installation Options

### Option 1: Core Only (Zero Dependencies)
```bash
pip install graceful-degradation-engine
```
Perfect for: Lightweight integration, no external dependencies

### Option 2: With FastAPI Support
```bash
pip install graceful-degradation-engine[fastapi]
```
Perfect for: Modern async Python services

### Option 3: Full Stack
```bash
pip install graceful-degradation-engine[full]
```
Perfect for: Multi-tenant SaaS, production observability

### Option 4: Custom Features
```bash
# LLM routing + Prometheus metrics
pip install graceful-degradation-engine[llm,metrics]

# FastAPI + YAML config + OpenTelemetry
pip install graceful-degradation-engine[fastapi,yaml,tracing]
```

---

## Basic Usage

### 1. Core Engine (10 lines)

```python
from gde import GracefulDegradationEngine, EngineConfig

# Create with defaults
engine = GracefulDegradationEngine()

# Tell GDE about system health
engine.signal_system_state(
    service_name="llm-api",
    latency_ms=2500,      # High latency
    error_rate=0.10       # 10% errors
)

# Get degradation decision
decision = engine.get_decision(user_id="user123")

# Use the decision
if decision.is_degraded:
    return cached_response()  # Serve cached data
else:
    return fresh_response()   # Normal processing
```

### 2. FastAPI Integration (15 lines)

```python
from fastapi import FastAPI
from gde.middleware import GracefulDegradationMiddleware

app = FastAPI()

# Add one middleware
app.add_middleware(
    GracefulDegradationMiddleware,
    config_path="config.yaml"
)

@app.post("/api/complete")
async def complete(request: CompletionRequest):
    # GDE handles degradation automatically
    return await llm.complete(request)

# Run with: uvicorn app:app --port 8000
```

### 3. With Configuration (config.yaml)

```yaml
engine:
  max_failures_before_degradation: 5
  recovery_timeout_seconds: 60

degradation_rules:
  - name: high_latency
    condition: latency_ms > 2000
    action: serve_cached
  
  - name: high_error_rate
    condition: error_rate > 0.15
    action: use_fallback_model
  
  - name: quota_exceeded
    condition: provider_quota_remaining < 1000
    action: queue_and_retry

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
```

---

## Common Patterns

### Pattern 1: Standalone (No Framework)

```python
engine = GracefulDegradationEngine()

for user_request in incoming_requests:
    engine.signal_system_state(
        service_name="api",
        latency_ms=measure_latency(),
        error_rate=calculate_error_rate()
    )
    
    decision = engine.get_decision(user_id=user_request.user_id)
    
    response = handle_request(decision)
```

### Pattern 2: FastAPI Middleware

```python
app = FastAPI()
app.add_middleware(GracefulDegradationMiddleware, config_path="config.yaml")
# That's it! Middleware handles everything
```

### Pattern 3: LLM Routing

```python
from gde.router import LLMRouter

router = LLMRouter(
    providers=["openai", "anthropic", "local"],
    config_path="config.yaml"
)

response = router.route(
    prompt=user_prompt,
    max_tokens=100
)
# Automatically selects best provider
```

### Pattern 4: Multi-Tenant

```python
engine = GracefulDegradationEngine()

# Set up tenant budgets
engine.set_tenant_budget(
    tenant_id="acme-corp",
    daily_tokens=1_000_000,
    priority_tier="gold"
)

# Decisions respect tenant budgets
decision = engine.get_decision(
    user_id="user123",
    tenant_id="acme-corp"
)
```

---

## What Happens When Systems Degrade?

### Degradation Flow

```
Healthy State
    ↓
Latency spike detected
    ↓
Switch to cached responses (or fallback model)
    ↓
Monitor for recovery
    ↓
After 60 seconds of health: Resume normal
```

### Example: OpenAI Unavailable

```python
# Scenario: OpenAI API is down
engine.signal_system_state(
    service_name="llm",
    error_rate=1.0  # 100% failures
)

# GDE automatically:
decision = engine.get_decision(user_id="user123")

# decision.strategy = "model_switch"
# decision.is_degraded = True

# Use fallback
if decision.strategy == "model_switch":
    response = anthropic.call(prompt)  # Use Anthropic instead
```

---

## Observability (Optional)

### Enable Prometheus Metrics

```python
engine = GracefulDegradationEngine(
    config=EngineConfig(enable_observability=True)
)

# Metrics automatically exported:
# gde_decisions_total
# gde_degradations_active
# gde_recovery_time_seconds

# Scrape with Prometheus:
# curl http://localhost:8001/metrics
```

### View Decision Logs

```python
logs = engine.get_audit_logs(limit=100)

for event in logs:
    print(f"{event['timestamp']}: {event['event']}")
    print(f"  Reason: {event['reason']}")
    print(f"  Strategy: {event['strategy']}")
    print()
```

---

## Testing & Validation

### Run Basic Test

```bash
pytest examples/test_basic.py -v
```

### Run Chaos Tests

```python
from gde.chaos import FailureInjector, ResilienceScorer

scorer = ResilienceScorer()

# Inject provider latency
metrics = scorer.measure_resilience(
    system=my_api,
    failure_scenario="provider_latency_5s"
)

print(f"Resilience score: {metrics.score}/100")
```

### Validate Configuration

```python
from gde.config import ConfigLoader

loader = ConfigLoader()
config = loader.load("config.yaml")
print(f"✓ Config valid: {len(config.degradation_rules)} rules")
```

---

## Documentation

| Document | Purpose | Best For |
|----------|---------|----------|
| [README.md](../README.md) | Project overview | Quick understanding |
| [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) | System design | Deep dive |
| [docs/API.md](../docs/API.md) | API reference | Implementation |
| [docs/DEPLOYMENT.md](../docs/DEPLOYMENT.md) | Production setup | DevOps/SRE |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Development guide | Contributing |
| [examples/](../examples/) | Working code | Learning by example |

---

## Examples Included

1. **basic_example.py** — Core engine usage
2. **fastapi_example.py** — FastAPI integration
3. **multi_tenant_example.py** — Multi-tenant setup
4. **observability_example.py** — Prometheus + OpenTelemetry
5. **chaos_test_example.py** — Resilience testing

**Run any example:**
```bash
python examples/basic_example.py
python examples/fastapi_example.py
python examples/chaos_test_example.py
```

---

## Performance

- **Decision latency**: < 1ms (p99)
- **Memory overhead**: ~5MB base
- **CPU impact**: < 2% typical load
- **No blocking I/O**: Fully async-compatible
- **Scalability**: Works at any request rate

---

## Failure Classes Handled

GDE covers **30 failure classes** across:
- Model unavailability
- Infrastructure issues
- Latency problems
- Cost overages
- Context/token limits
- Dependency failures
- Data integrity issues

See [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md#failure-handling-strategies) for complete list.

---

## Next Steps

1. **Install**: `pip install graceful-degradation-engine[full]`
2. **Try example**: `python examples/basic_example.py`
3. **Read README**: [README.md](../README.md)
4. **Check API**: [docs/API.md](../docs/API.md)
5. **Deploy**: [docs/DEPLOYMENT.md](../docs/DEPLOYMENT.md)

---

## Questions?

- See [docs/FAQ.md](../docs/FAQ.md) for common questions
- Check [examples/](../examples/) for working code
- Read [CONTRIBUTING.md](../CONTRIBUTING.md) for development
- File an issue on GitHub

---

**v1.7.0** — Production-ready reliability for AI services  
**License**: MIT — Free for commercial use  
**Install**: `pip install graceful-degradation-engine`

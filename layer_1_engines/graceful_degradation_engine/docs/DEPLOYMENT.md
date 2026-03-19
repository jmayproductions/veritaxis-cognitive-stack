# Deployment Guide

## Quick Start (5 minutes)

### 1. Install
```bash
# Core engine (no dependencies)
pip install graceful-degradation-engine

# With FastAPI support
pip install graceful-degradation-engine[fastapi]

# Full stack with all features
pip install graceful-degradation-engine[full]
```

### 2. Basic Integration
```python
from gde import GracefulDegradationEngine, EngineConfig

# Create engine
config = EngineConfig(
    max_failures_before_degradation=5,
    recovery_timeout_seconds=60
)
engine = GracefulDegradationEngine(config)

# Use in request handler
def handle_request(user_id, prompt):
    # Check system health
    engine.signal_system_state(
        service_name="llm-api",
        latency_ms=1200,
        error_rate=0.05
    )
    
    # Get decision
    decision = engine.get_decision(user_id=user_id)
    
    if decision.is_degraded:
        return cached_response()
    else:
        return llm_response(prompt)
```

### 3. FastAPI Integration (Optional)
```python
from fastapi import FastAPI
from gde.middleware import GracefulDegradationMiddleware

app = FastAPI()

# Add GDE middleware
app.add_middleware(
    GracefulDegradationMiddleware,
    config_path="config.yaml"
)

@app.post("/api/complete")
async def complete(request: CompletionRequest):
    # GDE automatically handles degradation
    return await llm_api.complete(request)
```

---

## Production Deployment

### Prerequisites
- Python 3.11+
- Virtual environment (venv, conda, or poetry)
- For FastAPI: Uvicorn server
- For observability: Prometheus + Grafana (optional)

### Step 1: Set Up Environment

```bash
# Create virtual environment
python3.11 -m venv gde-env
source gde-env/bin/activate  # Linux/Mac
# or
gde-env\Scripts\activate  # Windows

# Install GDE with all features
pip install graceful-degradation-engine[full]
```

### Step 2: Create Configuration

```bash
# Copy example config
cp examples/config.yaml config/production.yaml

# Edit for your environment
vim config/production.yaml
```

**Minimal production config:**
```yaml
engine:
  max_failures_before_degradation: 5
  recovery_timeout_seconds: 60
  enable_observability: true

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

  serve_cached:
    priority: 6
    max_cache_age_seconds: 3600

tenants:
  default:
    daily_tokens: 1_000_000
    priority: standard
```

### Step 3: Validate Configuration

```python
from gde.config import ConfigLoader

loader = ConfigLoader()
config = loader.load("config/production.yaml")
print(f"✓ Config valid: {len(config.degradation_rules)} rules loaded")
```

### Step 4: Deploy FastAPI Service

**app.py:**
```python
from fastapi import FastAPI
from gde.middleware import GracefulDegradationMiddleware
import uvicorn

app = FastAPI(title="API with GDE")

# Add GDE middleware first (before other middleware)
app.add_middleware(
    GracefulDegradationMiddleware,
    config_path="config/production.yaml"
)

@app.post("/api/complete")
async def complete(request):
    # Your handler code
    return {"response": "..."}

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
```

**Run:**
```bash
python app.py
# or
uvicorn app:app --host 0.0.0.0 --port 8000
```

### Step 5: Enable Observability (Optional)

**Prometheus:**
```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'gde'
    static_configs:
      - targets: ['localhost:8001']
```

**Grafana Dashboard:**
```bash
# Add data source: http://prometheus:9090
# Import dashboard: examples/grafana-dashboard.json
```

### Step 6: Run Health Checks

```bash
# Test endpoint
curl http://localhost:8000/health

# Test API with degradation
curl -X POST http://localhost:8000/api/complete \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello"}'

# View metrics
curl http://localhost:8001/metrics

# View audit logs
curl http://localhost:8000/gde/audit-logs
```

---

## Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app.py .
COPY config/ config/

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Run
CMD ["python", "app.py"]
```

### requirements.txt

```
graceful-degradation-engine[full]==1.7.0
uvicorn>=0.20.0
fastapi>=0.95.0
```

### Build and Run

```bash
# Build
docker build -t my-api:latest .

# Run
docker run -p 8000:8000 -p 8001:8001 \
  -e GDE_CONFIG_FILE=/app/config/production.yaml \
  my-api:latest

# With volume mount
docker run -p 8000:8000 -p 8001:8001 \
  -v $(pwd)/config:/app/config \
  my-api:latest
```

---

## Kubernetes Deployment

### StatefulSet

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-api-gde
spec:
  replicas: 3
  selector:
    matchLabels:
      app: my-api
  template:
    metadata:
      labels:
        app: my-api
    spec:
      containers:
      - name: api
        image: my-api:latest
        ports:
        - containerPort: 8000
        - containerPort: 8001  # Prometheus
        env:
        - name: GDE_CONFIG_FILE
          value: /etc/gde/config.yaml
        - name: PYTHONUNBUFFERED
          value: "1"
        volumeMounts:
        - name: config
          mountPath: /etc/gde
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
      volumes:
      - name: config
        configMap:
          name: gde-config

---
apiVersion: v1
kind: ConfigMap
metadata:
  name: gde-config
data:
  config.yaml: |
    engine:
      max_failures_before_degradation: 5
      recovery_timeout_seconds: 60
      enable_observability: true
    degradation_rules:
      - name: high_latency
        condition: latency_ms > 2000
        action: serve_cached

---
apiVersion: v1
kind: Service
metadata:
  name: my-api
spec:
  selector:
    app: my-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

**Deploy:**
```bash
kubectl apply -f deployment.yaml
kubectl get pods  # Verify 3 replicas
kubectl port-forward svc/my-api 8000:80
```

---

## Performance Tuning

### Decision Latency < 1ms
GDE adds < 0.1ms latency per decision. To optimize:

```python
# Cache config in memory
config = loader.load_once("config.yaml")

# Pre-allocate decision objects
engine = GracefulDegradationEngine(config)

# Batch signal updates
engine.signal_system_state(
    service_name="api",
    latency_ms=1200,
    # ... other signals
)
```

### Memory Usage
Typical memory profile:
- Engine base: ~5MB
- Per 10,000 tracked users: ~1MB
- Audit log buffer: ~10MB

To reduce:
```python
config = EngineConfig(
    max_audit_log_size=1000,  # Limit history
    enable_observability=False  # Disable if not needed
)
```

### High Throughput (10k+ req/s)
```python
# Use thread pool for I/O
from concurrent.futures import ThreadPoolExecutor

executor = ThreadPoolExecutor(max_workers=8)
decision = executor.submit(engine.get_decision, user_id).result()

# Or async
import asyncio

async def get_decision_async(user_id):
    return await asyncio.get_event_loop().run_in_executor(
        None,
        engine.get_decision,
        user_id
    )
```

---

## Monitoring & Alerts

### Key Metrics to Monitor

```
# Alert if degradations active > 0
alert: DegradationsActive
  expr: gde_degradations_active > 0
  for: 5m

# Alert if recovery failing
alert: RecoveryFailures
  expr: rate(gde_recovery_failures_total[5m]) > 0.1

# Alert if decision errors
alert: DecisionErrors
  expr: rate(gde_decision_errors_total[5m]) > 0

# SLA violation
alert: SLAViolation
  expr: histogram_quantile(0.99, gde_decision_time_seconds) > 0.001
```

### Health Checks

```bash
# Liveness probe (is service running?)
curl http://localhost:8000/health

# Readiness probe (can accept requests?)
curl http://localhost:8001/metrics | grep gde_degradations_active

# Deep health check
curl -X POST http://localhost:8000/gde/health-check \
  -d '{"test_scenario": "provider_latency"}'
```

---

## Troubleshooting

### High Decision Latency
```bash
# Check system load
top -p $(pgrep -f app.py)

# Check GDE metrics
curl http://localhost:8001/metrics | grep gde_decision_time

# Reduce audit log size
# Edit config: max_audit_log_size: 1000
```

### Configuration Errors
```python
from gde.config import ConfigLoader

loader = ConfigLoader()
try:
    config = loader.load("config.yaml")
except Exception as e:
    print(f"Config error: {e}")
```

### Degradations Not Triggering
```python
# Check signal updates
engine.signal_system_state(
    service_name="api",
    latency_ms=5000  # Should trigger
)

# Verify rules
print(engine.config.degradation_rules)

# Check logs
tail -f app.log | grep "degradation"
```

### Recovery Not Working
```python
# Verify recovery timeout
print(engine.config.recovery_timeout_seconds)

# Check recovery logs
curl http://localhost:8000/gde/audit-logs?event=recovery_started

# Manually trigger recovery
engine.force_recovery()
```

---

## Scaling Considerations

| Scale | Approach | Config |
|-------|----------|--------|
| < 100 req/s | Single process | Use `uvicorn` directly |
| 100-1k req/s | Multi-worker | `gunicorn -w 4` |
| 1k-10k req/s | Load balancer + multiple instances | Kubernetes deployment |
| > 10k req/s | Dedicated GDE sidecar per service | Daemonset pattern |

---

## Security Checklist

- [ ] Run as non-root user
- [ ] Use environment variables for secrets (API keys)
- [ ] Enable audit logging for compliance
- [ ] Restrict /gde endpoints to internal network
- [ ] Use HTTPS for all traffic
- [ ] Enable rate limiting on degradation endpoints
- [ ] Rotate audit logs regularly
- [ ] Monitor for unauthorized overrides

```yaml
# Kubernetes network policy
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: gde-metrics-internal-only
spec:
  podSelector:
    matchLabels:
      app: my-api
  policyTypes:
  - Ingress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: monitoring
    ports:
    - protocol: TCP
      port: 8001
```

---

See [ARCHITECTURE.md](ARCHITECTURE.md) for system design details.

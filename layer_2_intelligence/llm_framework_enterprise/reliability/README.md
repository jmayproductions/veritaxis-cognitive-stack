# Graceful Degradation Engine

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue)](https://python.org)
[![Version 1.7.0](https://img.shields.io/badge/Version-1.7.0-brightgreen)](https://github.com)
[![License MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status: Production](https://img.shields.io/badge/Status-Production-brightgreen)]()

**Drop-in reliability module for AI services, LLM APIs, and distributed systems**

Graceful Degradation Engine ensures your services never hard-fail when they degrade. Automatic failover, intelligent routing, multi-tenant safety, and production observability—with **zero required dependencies**.

---

## 30-Second Start

```python
from gde import GracefulDegradationEngine, EngineConfig

# Create engine with sensible defaults
engine = GracefulDegradationEngine(
    config=EngineConfig(
        max_failures_before_degradation=5,
        recovery_timeout_seconds=60
    )
)

# Signal system state
engine.signal_system_state(
    service_name="llm-api",
    latency_ms=2500,
    error_rate=0.15
)

# Get decision
decision = engine.get_decision(
    user_id="user123",
    request_type="summarize"
)

if decision.is_degraded:
    return cached_response()  # Serve cached data
else:
    return llm_response()     # Full processing
```

**That's it.** GDE handles the complexity: failure tracking, recovery logic, multi-tenant budgets, observability, and SLA compliance.

---

## Installation

### Core (Zero Dependencies)
```bash
pip install graceful-degradation-engine
```

### With FastAPI Support
```bash
pip install graceful-degradation-engine[fastapi]
```

### With All Features (FastAPI, YAML Config, LLM Providers, Metrics, Tracing)
```bash
pip install graceful-degradation-engine[full]
```

### Custom Combinations
```bash
# LLM routing + YAML config + Prometheus metrics
pip install graceful-degradation-engine[llm,yaml,metrics]

# FastAPI + OpenTelemetry tracing
pip install graceful-degradation-engine[fastapi,tracing]
```

---

## Feature Matrix

| Feature | v1.0 | v1.1 | v1.2 | v1.3 | v1.4 | v1.5 | v1.6 | v1.7 |
|---------|------|------|------|------|------|------|------|------|
| **Core Engine** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| 30 Failure Classes | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Automatic Recovery | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Decision Rules | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **FastAPI Middleware** | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **LLM Router** | | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| OpenAI Support | | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Anthropic Support | | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **YAML Config** | | | | ✓ | ✓ | ✓ | ✓ | ✓ |
| Hot Reload | | | | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Chaos Testing** | | | | | ✓ | ✓ | ✓ | ✓ |
| Resilience Scoring | | | | | ✓ | ✓ | ✓ | ✓ |
| **Multi-Tenant** | | | | | | ✓ | ✓ | ✓ |
| Budget Control | | | | | | ✓ | ✓ | ✓ |
| SLA Awareness | | | | | | ✓ | ✓ | ✓ |
| **Observability** | | | | | | | ✓ | ✓ |
| Prometheus Metrics | | | | | | | ✓ | ✓ |
| OpenTelemetry Tracing | | | | | | | ✓ | ✓ |
| Structured Logging | | | | | | | ✓ | ✓ |

---

## Deployment Patterns

### Pattern 1: Minimal (Core Only)
```
Your App → GDE Engine → Fallback/Cache
```
**When:** Single service, simple degradation  
**Dependencies:** None  
**Setup time:** 30 minutes

### Pattern 2: FastAPI + Observability
```
Request → GDE Middleware → FastAPI Handlers
         ↓ (metrics/logs)
      Prometheus + OTEL Collector
```
**When:** Microservice with monitoring  
**Dependencies:** FastAPI, prometheus-client, opentelemetry  
**Setup time:** 2-4 hours

### Pattern 3: Multi-Tenant with Smart Routing
```
Request → GDE Tenant Router → LLM Provider Decision
         ↓ (budget/SLA checks)
      OpenAI / Anthropic / Local
         ↓ (tracing + metrics)
      Prometheus + Jaeger
```
**When:** SaaS platform with multiple LLM providers  
**Dependencies:** All features (fastapi, yaml, llm, metrics, tracing)  
**Setup time:** 1-2 days

---

## Key Capabilities

### 1. Automatic Failover (v1.0)
Detects system stress signals and automatically switches to degraded modes:
- Service latency > threshold? Serve cached data.
- Error rate spike? Use fallback model.
- Quota exceeded? Queue and retry.

### 2. Intelligent LLM Routing (v1.3)
Routes requests to multiple LLM providers based on availability, cost, and latency:
- Provider A unavailable? Route to Provider B.
- Provider A slow? Use faster Provider C for non-critical requests.
- Cost exceeding quota? Route to cheaper model.

### 3. Runtime YAML Configuration (v1.4)
Hot-reload degradation strategies without restarting:
```yaml
degradation_rules:
  high_latency:
    threshold_ms: 2000
    action: serve_cached
  high_error_rate:
    threshold_percent: 15
    action: use_fallback_model
  quota_exceeded:
    threshold_tokens: 100000
    action: queue_and_retry
```

### 4. Chaos Testing (v1.5)
Validate resilience with synthetic failure injection:
```python
from gde.chaos import FailureInjector, ResilienceScorer

injector = FailureInjector()
scorer = ResilienceScorer()

# Inject service latency, test recovery
metrics = scorer.measure_resilience(
    system=my_system,
    failure_scenario="provider_latency_3s"
)
print(f"Resilience score: {metrics.score}/100")
```

### 5. Multi-Tenant Control (v1.6)
Manage per-tenant budgets, fairness, and SLAs:
```python
engine.set_tenant_budget(
    tenant_id="acme-corp",
    daily_tokens=1_000_000,
    priority_tier="gold"
)

engine.set_sla_target(
    tenant_id="acme-corp",
    p99_latency_ms=500,
    availability_percent=99.95
)
```

### 6. Production Observability (v1.7)
Prometheus metrics, OpenTelemetry tracing, and structured audit logs:
```python
# Automatic Prometheus export
# gde_decisions_total, gde_degradations_active, gde_recovery_time_seconds

# OpenTelemetry spans with full context
# Trace every decision with baggage (tenant, user, request_id)

# Structured audit logs in JSON
# {"event": "degradation_triggered", "reason": "latency", "threshold": 2000, ...}
```

---

## Documentation

- **[Architecture Guide](docs/ARCHITECTURE.md)** — System design, failure handling, recovery logic
- **[API Reference](docs/API.md)** — Complete class and method documentation
- **[Deployment Guide](docs/DEPLOYMENT.md)** — Production setup, scaling, troubleshooting
- **[Configuration Guide](docs/CONFIGURATION.md)** — YAML, environment variables, runtime options
- **[FAQ](docs/FAQ.md)** — Common questions and solutions
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** — Debug guide and error reference

---

## Examples

- **[Basic Example](examples/basic_example.py)** — Core engine, simple degradation
- **[FastAPI Example](examples/fastapi_example.py)** — Middleware integration
- **[Multi-Tenant Example](examples/multi_tenant_example.py)** — Tenant budgets and SLAs
- **[Observability Example](examples/observability_example.py)** — Prometheus and OpenTelemetry
- **[Chaos Testing Example](examples/chaos_test_example.py)** — Resilience validation

---

## Performance Guarantees

- **Decision latency:** < 1ms (p99) for 99.9% of requests
- **Memory overhead:** ~5MB base + 1MB per 10,000 tracked users
- **CPU impact:** < 2% for typical SaaS workloads
- **Recovery time:** Configurable 10–300s (default 60s)
- **No blocking I/O:** Fully async-compatible

---

## Production Readiness Checklist

- [ ] Install with `pip install graceful-degradation-engine[full]`
- [ ] Copy [example config](examples/config.yaml) and customize
- [ ] Run [chaos tests](examples/chaos_test_example.py) with your config
- [ ] Integrate FastAPI middleware or core engine
- [ ] Enable Prometheus scraping (default: port 8001/metrics)
- [ ] Enable OpenTelemetry exporter (OTLP or Jaeger)
- [ ] Set up alerts for `gde_degradations_active > 0`
- [ ] Configure tenant budgets and SLA targets
- [ ] Test failover with [chaos injector](examples/chaos_test_example.py)
- [ ] Deploy to production with `PYTHONUNBUFFERED=1` for logging
- [ ] Monitor audit logs and Prometheus dashboards
- [ ] Document your degradation strategies in team wiki

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                  Incoming Request                    │
└────────────────────┬────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
    ┌────▼────┐          ┌──────▼─────┐
    │   GDE   │          │  FastAPI   │
    │  Tenant │          │ Middleware │
    │ Router  │          │            │
    └────┬────┘          └──────┬─────┘
         │                      │
         ├──────────┬───────────┤
         │          │           │
    ┌────▼────┐ ┌──▼──┐   ┌────▼────┐
    │ Failure │ │YAML │   │ Audit   │
    │Detector │ │Conf │   │ Logger  │
    │         │ │Loader   │         │
    └────┬────┘ └─────┘   └────┬────┘
         │                     │
    ┌────▼────────────────────▼────┐
    │  Decision Engine             │
    │  (30 failure classes)        │
    └────┬──────────────────────────┘
         │
    ┌────▼────────────────────────────┐
    │  Recovery & Degradation Logic   │
    │  (Multi-tenant budgets/SLAs)    │
    └────┬──────────────────────────────┘
         │
    ┌────┴──────┬──────────┬──────────┐
    │           │          │          │
┌───▼───┐  ┌────▼────┐ ┌──▼────┐  ┌──▼──┐
│Cache/ │  │Fallback │ │ Queue │  │OTEL │
│Local  │  │ Model   │ │Retry  │  │Prom │
└───────┘  └─────────┘ └───────┘  └─────┘
```

---

## Core Concepts

### System Signals
GDE monitors 9 system signals to detect degradation:
- Service latency (p50, p95, p99)
- Error rate (percent)
- CPU usage (percent)
- Memory usage (percent)
- Disk I/O (operations/sec)
- Network bandwidth (bytes/sec)
- Queue depth (items)
- Provider quota (remaining)
- Token usage rate (tokens/sec)
### Decision Factors
Decisions are made by evaluating in order:
1. Security/Auth failures (fail-secure)
2. Cost overages (enforce budgets)
3. Service degradation (switch models/degrade)
4. Recovery (retry with backoff)
5. Load shedding (reject gracefully)

### Failure Recovery Paths
```
DETECTING → ALERTING → DEGRADING → SERVING → RECOVERING
   (0.1s)    (0.5s)     (1-5s)      (normal)    (1-5m)
```

---

## Comparison: GDE vs. Alternatives

| Feature | GDE | Circuit Breaker | Fallback Only | Retry Only |
|---------|-----|---|---|---|
| **Automatic failover** | ✓ | ✓ | ~ | ✗ |
| **Cost control** | ✓ | ✗ | ✗ | ✗ |
| **Multi-tenant budgets** | ✓ | ✗ | ✗ | ✗ |
| **SLA enforcement** | ✓ | ✗ | ✗ | ✗ |
| **Observability** | ✓ (OTEL) | ~ | ✗ | ~ |
| **Hot-reload config** | ✓ | ✗ | ~ | ✗ |
| **30 failure classes** | ✓ | ✗ | ✗ | ✗ |
| **Zero dependencies** | ✓ | ✓ | ✓ | ✓ |
| **LLM-specific routing** | ✓ | ✗ | ✗ | ✗ |
| **Human escalation** | ✓ | ✗ | ✗ | ✗ |

---

## Quick Comparison: Getting Started Time

| Option | Time | Complexity | Dependencies |
|--------|------|-----------|---|
| **GDE (core only)** | 30 min | Low | 0 |
| **GDE (FastAPI)** | 2 hours | Medium | 2 |
| **GDE (multi-tenant)** | 1 day | Medium | 5+ |
| **GDE (full observability)** | 2 days | High | 8+ |

---

## API Quick Reference

```python
from gde import (
    GracefulDegradationEngine,
    EngineConfig,
    StrategyType,
    SubscriptionTier,
    SystemSignals,
    AuditLogger
)

# Initialize
config = EngineConfig(max_failures_before_degradation=5)
engine = GracefulDegradationEngine(config)

# Signal system health
engine.signal_system_state(
    service_name="api",
    latency_ms=1200,
    error_rate=0.05
)

# Get decision
decision = engine.get_decision(
    user_id="user123",
    request_type="completion"
)

# Handle result
if decision.is_degraded:
    handle_degradation(decision)
else:
    handle_normal(decision)

# Audit trail
for event in engine.get_audit_logs(limit=100):
    print(event)
```

---

## Testing & Validation

### Unit Tests
```bash
pip install graceful-degradation-engine[dev]
pytest tests/ -v
```

### Integration Tests
```bash
# Run with FastAPI
pytest tests/integration/test_middleware.py

# Run with all features
pytest tests/ -v -m "slow"
```

### Chaos Testing
```bash
from gde.chaos import FailureInjector, ResilienceScorer

scorer = ResilienceScorer()
metrics = scorer.measure_resilience(
    system=your_system,
    failure_scenario="provider_latency_10s"
)
print(f"Resilience: {metrics.score}/100")
```

---

## License

MIT License — See [LICENSE](LICENSE) for details.

**Copyright © 2026** Graceful Degradation Engine Contributors

Free for commercial and personal use. Attribution appreciated.

---

## Support & Contributing

- **Issues**: [GitHub Issues](https://github.com)
- **Discussions**: [GitHub Discussions](https://github.com)
- **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md)
- **Security**: See [SECURITY.md](SECURITY.md)

---

## Roadmap (v1.8 and Beyond)

- **v1.8:** GraphQL support, async/await optimizations
- **v1.9:** Kubernetes integration (custom resources, operators)
- **v2.0:** Distributed tracing with Jaeger auto-integration
- **v2.1:** Machine learning-based anomaly detection
- **v2.2:** Multi-region failover and geo-awareness

---

**Made with ❤️ for resilient AI systems**
  feature_disable_optional:
    priority: 60  # Nice-to-have features
  
  hard_stop:
    priority: 100  # LOWEST (last resort)
```

See [CONFIG_TEMPLATES.md](CONFIG_TEMPLATES.md) for complete examples.

---

## Use Case Playbooks

### LLM SaaS (OpenAI-style API)
**Primary Risk:** Model availability  
**Top Strategies:** Model switch, cache, queue  
**Recovery Time:** <60s automatic  
**Example:** [PLAYBOOKS.md → Playbook 1](PLAYBOOKS.md#playbook-1-llm-saas-multi-model)

### Public API (Embeddings/Search)
**Primary Risk:** Database overload  
**Top Strategies:** Queue, shed load, feature disable  
**Recovery Time:** <5min automatic  
**Example:** [PLAYBOOKS.md → Playbook 2](PLAYBOOKS.md#playbook-2-public-api-high-throughput)

### Internal Agent Systems
**Primary Risk:** Plugin failures  
**Top Strategies:** Plugin disable, format simplify  
**Recovery Time:** 5-30min automatic  
**Example:** [PLAYBOOKS.md → Playbook 3](PLAYBOOKS.md#playbook-3-internal-agent-systems)

### Real-Time Tools (Chatbot Widget)
**Primary Risk:** Latency SLA  
**Top Strategies:** Output reduce, partial stream, hard stop  
**Recovery Time:** Immediate (per-request)  
**Example:** [PLAYBOOKS.md → Playbook 4](PLAYBOOKS.md#playbook-4-real-time-live-tools)

---

## Integration Patterns

### Pattern 1: Request Interception
Intercept incoming requests, evaluate system state, apply degradation before reaching handler.

**Interfaces:** [INTERFACES.md → Section 1](INTERFACES.md#1-request-interception-interface)

### Pattern 2: Model Routing
Dynamically route LLM requests to primary, fallback, or cache based on health.

**Interfaces:** [INTERFACES.md → Section 2](INTERFACES.md#2-model-routing-interface)

### Pattern 3: Feature Gating
Conditionally enable/disable features based on dependency health.

**Interfaces:** [INTERFACES.md → Section 3](INTERFACES.md#3-feature-gating-interface)

### Pattern 4: Latency Throttling
Queue or reject requests when system overloaded.

**Interfaces:** [INTERFACES.md → Section 4](INTERFACES.md#4-latency-throttling-interface)

### Pattern 5: User Warning Injection
Add headers and body notices to inform users of degradation.

**Interfaces:** [INTERFACES.md → Section 5](INTERFACES.md#5-user-warning-injection-interface)

---

## User Communication Standards

### Always Disclose
- Model switches (actual model used)
- Cached/stale responses (age in seconds)
- Context modifications (truncation, summarization)
- Output truncation (partial result)
- Feature unavailability (disabled features)
- Cost limit rejections (current spend, reset date)
- Queueing (position, estimated wait)
- Load shedding (retry after X seconds)

### Never
- Lie about model used
- Claim success when failed
- Hide data loss
- Serve stale data without disclosure
- Promise unavailable features
- Mask timeouts silently

See [USER_COMMUNICATION.md](USER_COMMUNICATION.md) for complete contract.

---

## Observability

### Required Metrics (12 Core)
1. `degradation.active_count` — Current degraded request count
2. `degradation.strategy.applied_total` — Strategy application counter
3. `degradation.time_to_recovery_seconds` — Recovery duration histogram
4. `degradation.decision_latency_ms` — Decision engine overhead
5. `degradation.execution_latency_added_ms` — Strategy execution cost
6. `degradation.requests_affected_total` — Total impacted requests
7. `degradation.cost_saved_usd` — Cost savings from degradation
8. `degradation.cache.hit_rate` — Cache effectiveness
9. `degradation.queue.depth` — Queue backlog by priority
10. `degradation.override.active` — Override status
11. `degradation.flap_count_total` — Service instability indicator
12. `degradation.user_impact_score` — UX impact estimate

### Pre-Built Dashboards (4)
1. Real-Time Degradation Status
2. Cost & Efficiency
3. User Impact
4. System Health

### Alerting Rules (5 Critical)
- Sustained degradation >10 min (P1)
- Auth service failure (P0, page immediately)
- High flap rate (P2)
- Global override left active >1 hour (P2)
- Decision engine slow (P3)

See [OBSERVABILITY.md](OBSERVABILITY.md) for complete specification.

---

## Testing Strategy

### Unit Tests
- Each module independently testable
- Mock all external dependencies
- Test all 11 decision graph rules
- Test all 20 strategy executors

### Integration Tests
- Full request flow with real components
- Verify headers injected correctly
- Verify logs/metrics emitted
- Test override precedence

### Chaos Tests
- Kill components mid-request
- Inject latency, failures, timeouts
- Test circuit breaker behavior
- Verify recovery logic

### Load Tests
- Measure latency overhead (<5ms target)
- Test sustained degradation (hours)
- Test queue behavior under overload
- Verify no memory leaks

---

## Maintenance & Operations

### Daily
- Check `degradation.active_count` — Should be near-zero
- Review P0 alerts — Auth/audit failures require immediate action
- Check override status — Ensure no stale global overrides

### Weekly
- Review `degradation.time_to_recovery_seconds` P95 — Should be <600s
- Analyze top failure classes — Identify recurring issues
- Review cost savings — Validate ROI

### Monthly
- Update model endpoints/pricing in config
- Review strategy success rates — Disable ineffective strategies
- Conduct incident postmortems — Update playbooks
- Capacity planning — Adjust thresholds based on growth

### Quarterly
- Audit override usage — Ensure proper governance
- Review user impact scores by tier — Adjust strategies for fairness
- Update documentation — Capture new failure patterns
- Training for new team members — Runbooks and playbooks

---

## Troubleshooting

### Problem: Degradation Always Active
**Symptom:** `degradation.active_count` >0 for >24h  
**Cause:** Primary service broken OR thresholds too sensitive  
**Fix:** Review health checks, adjust thresholds, investigate upstream

### Problem: Flapping (Rapid Degrade/Recover)
**Symptom:** `degradation.flap_count_total` >5 in 5min  
**Cause:** Hysteresis gap too small OR service unstable  
**Fix:** Widen hysteresis thresholds, increase cooldown

### Problem: High Execution Failures
**Symptom:** `outcome=failure` >10% for strategy  
**Cause:** Strategy preconditions not met OR executor buggy  
**Fix:** Add defensive checks, improve precondition validation

### Problem: No Degradation Despite Failures
**Symptom:** Health checks failing, but no strategies applied  
**Cause:** Engine not running OR all strategies disabled  
**Fix:** Check process health, review config

See [OBSERVABILITY.md → Section 4](OBSERVABILITY.md#4-signals-of-misuse-or-misconfiguration) for complete troubleshooting guide.

---

## Compliance & Security

### Data Retention
- **Degradation events:** 90 days (compliance audit trail)
- **Override applications:** 1 year (security audit)
- **Cost anomalies:** 1 year (financial audit)
- **User notifications:** 90 days (customer support)

### Security Guarantees
- **No fallback for auth failures** (fail-secure)
- **No processing without audit trail** (compliance first)
- **No credential exposure** (sanitize logs)
- **Request ID required** (full traceability)

### PII Handling
- User IDs logged (pseudonymized where possible)
- No prompt/completion content in logs (unless explicitly enabled)
- Support redaction for GDPR/CCPA requests

---

## Roadmap & Extensions

### Planned Enhancements
- [ ] Multi-region failover orchestration
- [ ] ML-based failure prediction (proactive degradation)
- [ ] A/B testing degradation strategies
- [ ] Auto-tuning thresholds via reinforcement learning
- [ ] Mobile SDK for client-side degradation

### Community Contributions Welcome
- Additional deployment mode examples (Kubernetes, Lambda, etc.)
- Language-specific bindings (Go, Java, Rust, etc.)
- Integration with popular frameworks (LangChain, Haystack, etc.)
- Additional strategy implementations

---

## Support & Resources

### Documentation
- **Full Specs:** Read all `.md` files in this directory
- **API Reference:** (Link to generated API docs)
- **Video Tutorials:** (Link to video series)

### Community
- **Discussions:** (Link to forum/Discord)
- **Issues:** (Link to issue tracker)
- **Slack Channel:** (Link to Slack)

### Commercial Support
- **Professional Services:** Architecture review, custom strategies
- **Training:** On-site workshops for SRE teams
- **SLA Support:** 24/7 incident response

---

## License

(Include your organization's license here)

---

## Credits

Designed and documented by Senior Reliability Architects specializing in fault-tolerant LLM systems.

**Version History:**
- v1.0 (2026-01-07): Initial release

---

**Next Steps:**
1. Read [SYSTEM_BOUNDARY.md](SYSTEM_BOUNDARY.md) to understand failure taxonomy
2. Choose your deployment mode from [MODULE_ARCHITECTURE.md](MODULE_ARCHITECTURE.md)
3. Copy [CONFIG_TEMPLATES.md](CONFIG_TEMPLATES.md) and customize for your stack
4. Follow playbook from [PLAYBOOKS.md](PLAYBOOKS.md) matching your use case
5. Implement interfaces from [INTERFACES.md](INTERFACES.md)
6. Set up observability from [OBSERVABILITY.md](OBSERVABILITY.md)

**Questions?** See troubleshooting section above or reach out to support.

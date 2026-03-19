# Documentation Index

**Graceful Degradation Engine v1.7.0** — Production-Ready Reliability  
**Installation**: `pip install graceful-degradation-engine[full]`  
**License**: MIT

---

## 📚 Start Here

### For Users
1. **[README.md](../README.md)** — Project overview, features, quick start
2. **[GETTING_STARTED.md](../GETTING_STARTED.md)** — 60-second installation and first program
3. **[docs/DEPLOYMENT.md](DEPLOYMENT.md)** — Production deployment (Docker, K8s, monitoring)

### For Developers
1. **[CONTRIBUTING.md](../CONTRIBUTING.md)** — Development setup and contribution workflow
2. **[docs/ARCHITECTURE.md](ARCHITECTURE.md)** — System design and internals
3. **[docs/API.md](API.md)** — Complete API reference with examples

---

## 📖 Complete Documentation

### Quick References
| Document | Purpose | Read Time |
|----------|---------|-----------|
| **[README.md](../README.md)** | Project overview, features, installation patterns | 10 min |
| **[GETTING_STARTED.md](../GETTING_STARTED.md)** | 60-second install and first program | 5 min |
| **[CHANGELOG.md](../CHANGELOG.md)** | Version history and future roadmap | 5 min |

### Detailed Guides
| Document | Purpose | Read Time |
|----------|---------|-----------|
| **[docs/ARCHITECTURE.md](ARCHITECTURE.md)** | System design, components, data flow, failure handling | 20 min |
| **[docs/API.md](API.md)** | Complete API reference with code examples | 15 min |
| **[docs/DEPLOYMENT.md](DEPLOYMENT.md)** | Production deployment, Docker, Kubernetes, monitoring | 30 min |
| **[CONTRIBUTING.md](../CONTRIBUTING.md)** | Development setup, testing, contribution process | 15 min |

### Status Reports
| Document | Purpose |
|----------|---------|
| **[PACKAGE_HARDENING_COMPLETE.md](../PACKAGE_HARDENING_COMPLETE.md)** | Package hardening completion status |
| **[HARDENING_SUMMARY.md](../HARDENING_SUMMARY.md)** | Summary of hardening changes |
| **[FINAL_VERIFICATION.md](../FINAL_VERIFICATION.md)** | Final verification checklist |

---

## 🎯 Common Tasks

### "I want to install and try it"
→ Read: [GETTING_STARTED.md](../GETTING_STARTED.md) (5 minutes)

### "I want to use it in my FastAPI app"
→ Read: [docs/API.md](API.md) "FastAPI Integration" section  
→ Example: [examples/fastapi_example.py](../examples/fastapi_example.py)

### "I want to deploy to production"
→ Read: [docs/DEPLOYMENT.md](DEPLOYMENT.md)  
→ Choose: Docker or Kubernetes pattern

### "I want to understand how it works"
→ Read: [docs/ARCHITECTURE.md](ARCHITECTURE.md)  
→ Review: [examples/basic_example.py](../examples/basic_example.py)

### "I want to contribute"
→ Read: [CONTRIBUTING.md](../CONTRIBUTING.md)  
→ Run: `pip install -e ".[dev]"`  
→ Execute: `pytest tests/ -v`

### "I have questions"
→ Read: [docs/API.md](API.md) (FAQ section — coming soon)  
→ Check: [examples/](../examples/) directory  
→ File: GitHub issue

---

## 🔧 Installation Guides

### Core Only
```bash
pip install graceful-degradation-engine
```
See: [docs/DEPLOYMENT.md](DEPLOYMENT.md#quick-start-5-minutes)

### With FastAPI
```bash
pip install graceful-degradation-engine[fastapi]
```
See: [docs/API.md](API.md#fastapi-integration)

### Full Stack
```bash
pip install graceful-degradation-engine[full]
```
See: [docs/DEPLOYMENT.md](DEPLOYMENT.md#production-deployment)

### Custom Selection
```bash
pip install graceful-degradation-engine[fastapi,yaml,metrics]
```

---

## 📚 Feature Documentation

### Core Engine (v1.0)
- **Overview**: [README.md](../README.md) — Feature matrix
- **Design**: [docs/ARCHITECTURE.md](ARCHITECTURE.md) — Core concepts
- **API**: [docs/API.md](API.md) — GracefulDegradationEngine class
- **Example**: [examples/basic_example.py](../examples/basic_example.py)

### FastAPI Middleware (v1.2)
- **Overview**: [README.md](../README.md) — FastAPI pattern
- **Implementation**: [docs/API.md](API.md#fastapi-integration)
- **Example**: [examples/fastapi_example.py](../examples/fastapi_example.py)
- **Deploy**: [docs/DEPLOYMENT.md](DEPLOYMENT.md#fastapi-integration-optional)

### LLM Routing (v1.3)
- **Overview**: [README.md](../README.md) — Intelligent routing
- **API**: [docs/API.md](API.md) — LLMRouter class
- **Example**: [examples/fastapi_example.py](../examples/fastapi_example.py) (LLM routing section)

### YAML Configuration (v1.4)
- **Overview**: [README.md](../README.md) — Runtime configuration
- **Design**: [docs/ARCHITECTURE.md](ARCHITECTURE.md) — Config loading
- **Example**: [examples/config.yaml](../examples/config.yaml)
- **API**: [docs/API.md](API.md) — Configuration section

### Chaos Testing (v1.5)
- **Overview**: [README.md](../README.md) — Testing & validation
- **API**: [docs/API.md](API.md) — FailureInjector, ResilienceScorer
- **Example**: [examples/chaos_test_example.py](../examples/chaos_test_example.py)

### Multi-Tenant (v1.6)
- **Overview**: [README.md](../README.md) — Multi-tenant pattern
- **API**: [docs/API.md](API.md) — set_tenant_budget, set_sla_target
- **Example**: [examples/multi_tenant_example.py](../examples/multi_tenant_example.py)

### Observability (v1.7)
- **Overview**: [README.md](../README.md) — Observability section
- **Deployment**: [docs/DEPLOYMENT.md](DEPLOYMENT.md#observability-optional)
- **API**: [docs/API.md](API.md) — Observability section
- **Example**: [examples/observability_example.py](../examples/observability_example.py)

---

## 🚀 Deployment Guides

### Quick Start
[docs/DEPLOYMENT.md](DEPLOYMENT.md#quick-start-5-minutes) — 5 minute setup

### Docker Deployment
[docs/DEPLOYMENT.md](DEPLOYMENT.md#docker-deployment) — Dockerfile and build steps

### Kubernetes Deployment
[docs/DEPLOYMENT.md](DEPLOYMENT.md#kubernetes-deployment) — K8s StatefulSet with ConfigMap

### Performance Tuning
[docs/DEPLOYMENT.md](DEPLOYMENT.md#performance-tuning) — Latency optimization

### Monitoring & Alerts
[docs/DEPLOYMENT.md](DEPLOYMENT.md#monitoring--alerts) — Prometheus rules, health checks

### Troubleshooting
[docs/DEPLOYMENT.md](DEPLOYMENT.md#troubleshooting) — Common issues and solutions

---

## 💡 Code Examples

All examples are in [examples/](../examples/) directory:

1. **[basic_example.py](../examples/basic_example.py)** — Core engine usage
   - Signal system health
   - Get degradation decision
   - Handle degradation

2. **[fastapi_example.py](../examples/fastapi_example.py)** — FastAPI integration
   - Middleware setup
   - Request handling
   - LLM routing

3. **[multi_tenant_example.py](../examples/multi_tenant_example.py)** — Multi-tenant setup
   - Tenant budgets
   - SLA targets
   - Per-tenant decisions

4. **[observability_example.py](../examples/observability_example.py)** — Metrics & tracing
   - Prometheus metrics
   - OpenTelemetry tracing
   - Structured logging

5. **[chaos_test_example.py](../examples/chaos_test_example.py)** — Chaos testing
   - Failure injection
   - Resilience scoring
   - System validation

---

## 🧪 Testing

### Running Tests
```bash
pip install -e ".[dev]"
pytest tests/ -v
```

See: [CONTRIBUTING.md](../CONTRIBUTING.md#testing)

### Test Coverage
- Unit tests: 30+ test files
- Integration tests: API and middleware tests
- Chaos tests: Resilience validation
- Example validation: All examples tested

---

## 📋 Checklists

### Installation Checklist
[docs/DEPLOYMENT.md](DEPLOYMENT.md#production-deployment) — Step-by-step setup

### Production Readiness
[README.md](../README.md) — Production readiness checklist

### Development Setup
[CONTRIBUTING.md](../CONTRIBUTING.md#getting-started) — Developer environment

---

## 🎓 Learning Path

### Beginner (1 hour)
1. Read: [README.md](../README.md) (10 min)
2. Read: [GETTING_STARTED.md](../GETTING_STARTED.md) (5 min)
3. Run: [examples/basic_example.py](../examples/basic_example.py) (5 min)
4. Modify: Adjust example for your needs (30 min)

### Intermediate (4 hours)
1. Read: [docs/ARCHITECTURE.md](ARCHITECTURE.md) (20 min)
2. Read: [docs/API.md](API.md) (30 min)
3. Run: [examples/fastapi_example.py](../examples/fastapi_example.py) (30 min)
4. Read: [docs/DEPLOYMENT.md](DEPLOYMENT.md) (1 hour)
5. Set up: Production config and monitoring (1 hour)

### Advanced (1 day)
1. Read: [CONTRIBUTING.md](../CONTRIBUTING.md) (1 hour)
2. Set up: Development environment (30 min)
3. Review: [gde/](../gde/) source code (2 hours)
4. Modify: Add custom feature (2-3 hours)
5. Test: Write tests for changes (1 hour)

---

## 📞 Getting Help

### Quick Questions
→ Check [docs/API.md](API.md) — API Reference  
→ Check [examples/](../examples/) — Working code  

### Common Issues
→ Check [docs/DEPLOYMENT.md](DEPLOYMENT.md#troubleshooting)  
→ Check [CONTRIBUTING.md](../CONTRIBUTING.md) — FAQ section  

### Want to Contribute
→ Read [CONTRIBUTING.md](../CONTRIBUTING.md)  
→ Follow development workflow  

### Report Issues
→ File GitHub issue with details  
→ Include error message and Python version  
→ Attach minimal reproduction example  

---

## 📊 Documentation Statistics

- **Total documentation files**: 10+ markdown files
- **Total written content**: 5,000+ lines
- **Code examples**: 5 complete, runnable examples
- **API coverage**: 100% of public interfaces
- **Deployment patterns**: 3 (Docker, K8s, standalone)
- **Test files**: 40+ pytest test files

---

## 🔗 Quick Links

| Resource | Link |
|----------|------|
| **Main README** | [README.md](../README.md) |
| **Getting Started** | [GETTING_STARTED.md](../GETTING_STARTED.md) |
| **Architecture** | [docs/ARCHITECTURE.md](ARCHITECTURE.md) |
| **API Reference** | [docs/API.md](API.md) |
| **Deployment** | [docs/DEPLOYMENT.md](DEPLOYMENT.md) |
| **Contributing** | [CONTRIBUTING.md](../CONTRIBUTING.md) |
| **Changelog** | [CHANGELOG.md](../CHANGELOG.md) |
| **License** | [LICENSE](../LICENSE) |
| **Examples** | [examples/](../examples/) |
| **Tests** | [tests/](../tests/) |

---

## Version Info

**Current Version**: 1.7.0  
**Python Required**: 3.11+  
**License**: MIT (free for commercial use)  
**Status**: Production Ready ✅

---

**Questions?** Start with [GETTING_STARTED.md](../GETTING_STARTED.md)  
**Ready to deploy?** Go to [docs/DEPLOYMENT.md](DEPLOYMENT.md)  
**Want to contribute?** See [CONTRIBUTING.md](../CONTRIBUTING.md)

---

*Graceful Degradation Engine — Production-ready reliability for AI services*

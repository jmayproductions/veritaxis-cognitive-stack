# Directory Structure

## Base Directory (Clean & Minimal)

```
graceful-degradation-engine/
├── gde/                     ← Package code (24 modules)
├── docs/                    ← Professional documentation
├── examples/                ← 5 working examples
├── tests/                   ← Test suite (40+ files)
├── config/                  ← Example configurations
│
├── README.md                ← Start here (professional overview)
├── GETTING_STARTED.md       ← 60-second quick start
├── CONTRIBUTING.md          ← Developer guide
├── CHANGELOG.md             ← Version history
├── LICENSE                  ← MIT License
├── SUCCESS.md               ← Project completion summary
│
├── setup.py                 ← Distribution metadata
├── pyproject.toml           ← Build configuration
├── requirements.txt         ← Modular dependencies
├── .python-version          ← Python 3.11 enforcement
└── .gitignore               ← Distribution-safe
```

## Documentation Structure

```
docs/
├── INDEX.md                 ← Documentation hub
├── ARCHITECTURE.md          ← System design & data flow
├── API.md                   ← Complete API reference
└── DEPLOYMENT.md            ← Production deployment guide
```

## Configuration Examples

```
config/
├── policies.yaml            ← Example policies
└── schema.yaml              ← Configuration schema
```

## Code Organization

```
gde/
├── __init__.py              ← Package exports (v1.7.0)
├── core.py                  ← Simplified core API
├── engine.py                ← Main degradation engine
├── config.py                ← Configuration management
├── signals.py               ← System signal monitoring
├── decisions.py             ← Decision engine logic
├── strategies.py            ← 20 degradation strategies
├── recovery.py              ← Automatic recovery
├── audit.py                 ← Audit logging
│
├── middleware/              ← Framework integrations
│   └── fastapi.py           ← FastAPI middleware
│
├── router/                  ← LLM provider routing
│   └── router.py            ← Smart routing logic
│
├── config_loader/           ← Configuration loading
│   └── loader.py            ← YAML config support
│
├── chaos/                   ← Chaos testing framework
│   ├── injector.py          ← Failure injection
│   └── scorer.py            ← Resilience scoring
│
├── tenancy/                 ← Multi-tenant support
│   └── tenant.py            ← Tenant management
│
└── observability/           ← Production observability
    ├── prometheus.py        ← Prometheus metrics
    └── otel.py              ← OpenTelemetry tracing
```

## Examples

```
examples/
├── basic_example.py         ← Core engine usage
├── fastapi_example.py       ← FastAPI integration
├── multi_tenant_example.py  ← Multi-tenant setup
├── observability_example.py ← Metrics & tracing
├── chaos_test_example.py    ← Resilience testing
└── config.yaml              ← Example configuration
```

## Test Suite

```
tests/
├── test_engine.py           ← Core engine tests
├── test_config.py           ← Configuration tests
├── middleware/              ← Middleware tests
├── router/                  ← Router tests
├── chaos/                   ← Chaos testing tests
├── tenancy/                 ← Multi-tenant tests
├── observability/           ← Observability tests
└── fixtures/                ← Test fixtures & mocks
```

---

## Key Files

### For End Users
- **README.md** — Start here
- **GETTING_STARTED.md** — Quick 60-second setup
- **docs/DEPLOYMENT.md** — Production deployment

### For Developers
- **CONTRIBUTING.md** — How to contribute
- **docs/ARCHITECTURE.md** — System design
- **docs/API.md** — API reference

### For Distribution
- **setup.py** — Package metadata
- **LICENSE** — MIT License
- **CHANGELOG.md** — Version history

---

## Installation

```bash
# From source
pip install -e ".[full]"

# From PyPI (when published)
pip install graceful-degradation-engine[full]
```

## What's In Each Directory

| Directory | Purpose | Contents |
|-----------|---------|----------|
| **gde/** | Package code | 24 modules, core + optional features |
| **docs/** | Documentation | Architecture, API, deployment guides |
| **examples/** | Working code | 5 complete examples |
| **tests/** | Test suite | 40+ test files |
| **config/** | Examples | Sample YAML configurations |

---

## Base Directory Purpose

Only essential files in root:
- **README.md** — Quick start and overview
- **setup.py** — Package configuration
- **LICENSE** — Legal
- **CONTRIBUTING.md** — Development guide
- **CHANGELOG.md** — Version history
- **GETTING_STARTED.md** — Getting started
- **SUCCESS.md** — Completion summary

All other documentation organized in **docs/**  
All examples in **examples/**  
All tests in **tests/**  
All code in **gde/**  

✅ **Clean. Professional. Production-ready.**

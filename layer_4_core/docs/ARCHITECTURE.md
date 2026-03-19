# MaySkull AI OS - Architecture & Component Inventory

## Overview

MaySkull AI OS is a unified, production-ready framework consolidating:
- **S_TIER_LLM_CORE** → `mayskull.core` (Logic, Reliability, Memory, Agents)
- **MaySkull Integration** → `mayskull.integration` (Adapters, Fusion Layers)

## Directory Structure

```
MaySkull_Core/
├── mayskull/                      # Root Package
│   ├── __init__.py                # Version info, top-level exports
│   ├── cli.py                     # Unified CLI (typer-based)
│   ├── core/                      # Core Logic (from S_TIER)
│   │   ├── adapters/              # LLM provider adapters
│   │   ├── agents/                # Agent systems
│   │   ├── api/                   # REST API layer
│   │   ├── cognition/             # Cognitive reasoning
│   │   ├── confidence/            # Bayesian confidence
│   │   ├── core/                  # Base modules
│   │   ├── economics/             # Cost tracking
│   │   ├── enterprise/            # Multi-tenancy, RBAC
│   │   ├── governance/            # Compliance, audit
│   │   ├── hardening/             # Security hardening
│   │   ├── identity/              # Identity management
│   │   ├── intelligence/          # Advanced reasoning
│   │   ├── interfaces/            # External interfaces
│   │   ├── langchain_compat/      # LangChain compatibility
│   │   ├── learning/              # Meta-learning, RL
│   │   ├── memory/                # Memory systems
│   │   ├── metrics/               # Metrics collection
│   │   ├── observability/         # Logging, tracing
│   │   ├── orchestration/         # Multi-agent orchestration
│   │   ├── plugins/               # Plugin system
│   │   ├── profiling/             # Performance profiling
│   │   ├── providers/             # Provider management
│   │   ├── rag/                   # RAG systems
│   │   ├── registries/            # Service registries
│   │   ├── reliability/           # Circuit breakers, rate limiting
│   │   ├── safety/                # Content moderation, PII
│   │   ├── security/              # Security controls
│   │   ├── tests/                 # Test suite (migrated)
│   │   ├── tools/                 # Agent tools
│   │   └── utils/                 # Utility functions
│   ├── integration/               # Integration Layer (from MaySkull)
│   │   ├── agent_fusion.py        # Agent system integration
│   │   ├── api_fusion.py          # API fusion layer
│   │   ├── compatibility_layer.py # Legacy compatibility
│   │   ├── config_fusion.py       # Config unification
│   │   ├── deployment_fusion.py   # Deployment helpers
│   │   ├── diagnostics_fusion.py  # System diagnostics
│   │   ├── distribution_fusion.py # Distribution utilities
│   │   ├── economic_fusion.py     # Economics integration
│   │   ├── governance_fusion.py   # Governance integration
│   │   ├── identity_fusion.py     # Identity integration
│   │   ├── learning_fusion.py     # Learning integration
│   │   ├── legacy_mapper.py       # Legacy mapping
│   │   ├── memory_fusion.py       # Memory integration
│   │   ├── orchestration_fusion.py # Orchestration integration
│   │   ├── routing_fusion.py      # Request routing
│   │   ├── schema_fusion.py       # Schema integration
│   │   ├── schemas.py             # Pydantic schemas
│   │   ├── system_graph.py        # System dependency graph
│   │   └── ui_binding_fusion.py   # UI bindings
│   └── common/                    # Shared Utilities
│       ├── config.py              # Configuration manager
│       └── __init__.py
├── config/                        # Configuration Files
│   └── mayskull.yaml              # Default system config
├── docs/                          # Documentation
│   └── AUDIT_AND_ROADMAP.md       # Architecture audit
├── scripts/                       # Utility Scripts
│   └── verify_install.py          # Installation verification
├── tests/                         # Test Suite
│   └── core/                      # Core tests (from S_TIER)
├── .env.template                  # Environment template
├── .gitignore                     # Git ignore rules
├── CHANGELOG.md                   # Version history
├── CONTRIBUTING.md                # Contribution guidelines
├── docker-compose.yml             # Docker Compose config
├── Dockerfile                     # Container definition
├── INSTALLATION_GUIDE.md          # Detailed installation
├── LICENSE                        # MIT License
├── MANIFEST.in                    # Package manifest
├── MAYSKULL_CORE_COMPLETION_REPORT.md  # Migration report
├── pyproject.toml                 # Package metadata
├── QUICKSTART.md                  # Quick start guide
├── README.md                      # Main documentation
├── requirements.txt               # Production dependencies
├── requirements-dev.txt           # Development dependencies
└── setup.cfg                      # Tool configuration
```

## Key Components

### Core Modules (mayskull.core.*)
- **reliability/**: Circuit breakers, rate limiters, backpressure
- **agents/**: Multi-agent systems, orchestration
- **memory/**: Semantic memory, knowledge graphs
- **providers/**: LLM provider abstractions
- **governance/**: Compliance, audit trails, RBAC
- **enterprise/**: Multi-tenancy, SSO, billing

### Integration Modules (mayskull.integration.*)
- **fusion layers**: Connect core modules to external systems
- **compatibility**: Legacy S_TIER compatibility
- **routing**: Intelligent request routing

### Common Utilities (mayskull.common.*)
- **config**: Unified configuration management
- **types**: Shared type definitions

## Import Paths

**Old S_TIER imports:**
```python
from S_TIER_LLM_CORE.reliability import CircuitBreaker
```

**New MaySkull imports:**
```python
from mayskull.core.reliability import CircuitBreaker
```

## CLI Commands

```bash
mayskull info       # System information
mayskull audit      # System integrity check
```

## Version

- **Current:** 1.0.0
- **Status:** Production Ready
- **Python:** 3.10+

## Dependencies

See `requirements.txt` for full list. Key dependencies:
- pydantic (validation)
- typer (CLI)
- networkx (graphs)
- numpy, scipy (scientific computing)
- aiohttp (async HTTP)
- psutil (system metrics)

## Testing

```bash
pytest tests/ -v
```

## Documentation

- `README.md` - Overview and usage
- `QUICKSTART.md` - 5-minute setup guide
- `INSTALLATION_GUIDE.md` - Detailed installation
- `MAYSKULL_CORE_COMPLETION_REPORT.md` - Migration details

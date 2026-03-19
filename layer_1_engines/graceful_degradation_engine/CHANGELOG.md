# Changelog

All notable changes to Graceful Degradation Engine are documented in this file.

## [1.7.0] - 2026-01-15

### Added

**Observability v1.7** - Production-grade monitoring and tracing

- **Prometheus Metrics**: Export key metrics for alerting and dashboards
  - `gde_decisions_total` - Total decisions made by strategy
  - `gde_degradations_active` - Currently active degradations
  - `gde_recovery_time_seconds` - Time to recovery from degradation
  - `gde_decision_time_seconds` - Decision latency histogram
  
- **OpenTelemetry Integration**: Distributed tracing support
  - Automatic span creation for all decisions
  - Baggage propagation (user_id, tenant_id, request_id)
  - OTLP exporter for Jaeger/Tempo
  - Context preservation across async boundaries
  
- **Structured Logging**: JSON audit logs with full context
  - Event-based logging (decision, degradation, recovery)
  - Request ID and tenant ID tracking
  - Configurable log levels and outputs

- **Professional Package Hardening**
  - New professional README.md with 30-second quick start
  - Feature matrix showing progression v1.0 → v1.7
  - Architecture diagrams and deployment patterns
  - Installation instructions with modular extras
  - Production readiness checklist
  - Comprehensive documentation in docs/ directory

- **Documentation Suite**
  - Architecture Guide (docs/ARCHITECTURE.md)
  - API Reference (docs/API.md)
  - Deployment Guide (docs/DEPLOYMENT.md)
  - Contributing Guide (CONTRIBUTING.md)
  - MIT License

- **Package Distribution Ready**
  - Standard setuptools setup.py with extras_require
  - Modular requirements files (core, fastapi, yaml, llm, metrics, tracing, full, dev)
  - Python 3.11+ enforcement via .python-version
  - Proper .gitignore for distribution
  - Zero core dependencies (all features optional)

### Technical Details

- **Language**: Python 3.11+
- **Core Dependencies**: 0 (completely optional)
- **Optional Features**: 8+ (FastAPI, YAML, LLM, Metrics, Tracing, Chaos, Multi-tenant, Observability)
- **Package Name**: `graceful-degradation-engine`
- **Installation**: `pip install graceful-degradation-engine[full]`

### Breaking Changes
None. Backwards compatible with v1.0 through v1.6 APIs.

---

## [1.6.0] - 2026-01-10

### Added

**Multi-Tenant Control v1.6** - Enterprise-grade tenant management

- Per-tenant token budgets and daily limits
- Subscription tier enforcement (free, standard, gold, platinum)
- SLA target configuration (latency, availability, error rates)
- Priority queuing based on tier
- Fair sharing across tenants
- Tenant-specific degradation policies

### Features
- `engine.set_tenant_budget(tenant_id, daily_tokens, priority_tier)`
- `engine.set_sla_target(tenant_id, p99_latency_ms, availability_percent)`
- Automatic quota enforcement with graceful failure
- Tenant isolation and audit trails

---

## [1.5.0] - 2026-01-05

### Added

**Chaos Testing Framework v1.5** - Resilience validation

- Failure injection for synthetic testing
- Latency injection
- Error rate injection
- Provider unavailability simulation
- Resilience scoring (0-100 scale)
- Performance under failure conditions

### Features
- `FailureInjector` for controllable failure scenarios
- `ResilienceScorer` for quantitative testing
- Automated recovery validation
- Load testing with failures

---

## [1.4.0] - 2025-12-28

### Added

**YAML Configuration v1.4** - Runtime configuration management

- YAML-based degradation rule definition
- Hot reload of configuration without restart
- Environment variable overrides
- Configuration validation
- Strategy prioritization
- Per-strategy parameters

### Features
- `ConfigLoader` for YAML parsing
- Watch-based hot reloading
- Backward-compatible with hardcoded configs
- Comprehensive validation with helpful errors

---

## [1.3.0] - 2025-12-20

### Added

**LLM Router v1.3** - Multi-provider routing and selection

- Support for multiple LLM providers (OpenAI, Anthropic, local)
- Cost-aware routing
- Latency-based provider selection
- Automatic failover between providers
- Provider health tracking
- Token counter synchronization

### Features
- `LLMRouter` for intelligent provider selection
- Provider-specific configuration
- Fallback chain management
- Cost tracking per provider

---

## [1.2.0] - 2025-12-10

### Added

**FastAPI Middleware v1.2** - Framework integration

- Drop-in middleware for FastAPI applications
- Automatic request/response interception
- Response header injection (degradation status)
- Latency tracking
- Error rate calculation
- Transparent integration

### Features
- `GracefulDegradationMiddleware` for FastAPI
- Zero code changes required in handlers
- Automatic metric collection
- Request context preservation

---

## [1.1.0] - 2025-12-01

### Added

- Audit logging for all decisions
- Request ID tracking and correlation
- User communication (HTTP headers)
- Recovery event logging
- System signal collection (latency, errors, etc.)

---

## [1.0.0] - 2025-11-15

### Added

**Core Engine v1.0** - Foundation for graceful degradation

- 30 failure classes covering common scenarios
- 20 degradation strategies
- Decision engine with 5-layer evaluation
- Automatic recovery with exponential backoff
- Per-user degradation tracking
- Failure detection from system signals
- Deterministic decision paths
- Override capabilities (global, tenant, user, route, cost)

### Core Features
- `GracefulDegradationEngine` main class
- `EngineConfig` for configuration
- `Decision` object with strategy and metadata
- `AuditLogger` for compliance
- `SystemSignals` for health monitoring
- `StrategyType` and `SubscriptionTier` enums

---

## Future Roadmap

### v1.8 (Q1 2026)
- GraphQL API support
- Async/await optimizations
- Connection pooling for fallback services

### v1.9 (Q2 2026)
- Kubernetes integration (CRDs, operators)
- Service mesh support (Istio)
- Advanced anomaly detection

### v2.0 (Q3 2026)
- Jaeger auto-integration for distributed tracing
- ML-based failure prediction
- Automatic strategy recommendation

---

## Format Notes

This changelog follows [Keep a Changelog](https://keepachangelog.com/) conventions.

Versions follow [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking API changes
- **MINOR**: New features (backwards compatible)
- **PATCH**: Bug fixes

# Changelog

All notable changes to DecisionOS will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-01-05

### Added
- **Core Engine**: Main `DecisionEngine` orchestrator with deterministic execution
- **Layer 1**: Conflict detection with 14 canonical conflict types
- **Layer 2**: Weight calculation with 6 components and bias detection
- **Layer 3**: Deadlock detection with 10 types and formal proofs
- **Layer 4**: Escalation pathways with 6 classes and authority transfer
- **Layer 5**: Resolution with 7 strategies and cryptographic audit trails
- **Layer 6**: Truth-preserving learning with outcome memory (Enterprise)
- **Layer 7**: Adversarial defense with trust scoring and quarantine (Enterprise)
- **Layer 8**: Human governance with versioning and explainability diffs (Enterprise)
- **Configuration**: Type-safe configuration system with builder pattern
- **Contracts**: Explicit input/output contracts for all modules
- **Errors**: Typed error hierarchy with recovery information
- **Documentation**: Complete ARCHITECTURE.md, SECURITY.md, GOVERNANCE.md, CONTRIBUTING.md

### Guarantees
- Deterministic: Same inputs always produce same outputs
- Auditable: Full cryptographic audit trails
- Zero Dependencies: Pure Python stdlib
- Backward Compatible: API stability within major version

### Security
- SHA-256 cryptographic hashing
- Immutable audit trails
- Adversarial defense against 7 threat types
- No hidden side effects or global state

## [Unreleased]

### Planned for 1.1.0
- Performance optimizations (parallel conflict detection)
- Additional resolution strategies
- Enhanced audit trail compression
- Prometheus metrics integration

### Planned for 2.0.0 (Enterprise)
- Distributed consensus protocol
- Multi-region deployments
- Advanced analytics dashboard
- Custom extension SDK

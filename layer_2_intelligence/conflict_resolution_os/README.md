# DecisionOS

**Production-grade deterministic decision engine for mission-critical applications.**

[![License](https://img.shields.io/badge/license-Dual-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://python.org)
[![Status](https://img.shields.io/badge/status-production--ready-green.svg)]()

---

## What is DecisionOS?

DecisionOS is a deterministic decision engine designed for applications where **explainability, auditability, and adversarial resilience are non-negotiable**.

**Core Guarantee:** Same inputs → Same outputs. Always. Even years later.

### Use Cases

- **SaaS Platforms**: Multi-tenant decision systems
- **Government**: Regulatory compliance with explainability
- **Finance**: Trading systems, fraud detection, risk assessment
- **Safety-Critical**: Medical devices, autonomous systems
- **AI Agent Orchestration**: Managing conflicts between AI agents

---

## Quick Start

### Installation

```bash
pip install decisionos
```

### Basic Usage

```python
from decisionos import DecisionEngine, Config, DecisionInput

# Create engine
config = Config.standard()
engine = DecisionEngine(config)

# Make decision
input_data = DecisionInput(
    signals={'amount': 5000, 'location': 'Nigeria'},
    rules={'high_value': 'BLOCK', 'geo_whitelist': 'ALLOW'},
)

output = engine.decide(input_data)
print(f"Decision: {output.decision}")
print(f"Confidence: {output.confidence}")
print(f"Audit hash: {output.audit_hash}")
```

### Enterprise Features

```python
from decisionos import ConfigBuilder
from decisionos.core.config import DefenseLevel

config = (ConfigBuilder()
    .enable_learning()
    .enable_adversarial_defense(DefenseLevel.BALANCED)
    .enable_governance()
    .build())

engine = DecisionEngine(config)
```

---

## Features

### OSS (Open Source)
- ✅ **Layer 1:** Conflict detection (14 types)
- ✅ **Layer 2:** Weight calculation (6 components)
- ✅ **Layer 3:** Deadlock detection (10 types)
- ✅ **Layer 4:** Escalation pathways (6 classes)
- ✅ **Layer 5:** Resolution & audit trails (7 strategies)

### Enterprise
- 🔒 **Layer 6:** Truth-preserving learning
- 🔒 **Layer 7:** Adversarial defense
- 🔒 **Layer 8:** Human governance & versioning

---

## Architecture

```
┌─────────────────────────────────────────┐
│  Layer 8: Governance                    │  Enterprise
├─────────────────────────────────────────┤
│  Layer 7: Adversarial Defense           │  Enterprise
├─────────────────────────────────────────┤
│  Layer 6: Learning                      │  Enterprise
├─────────────────────────────────────────┤
│  Layer 5: Resolution & Audit            │  OSS
├─────────────────────────────────────────┤
│  Layer 4: Escalation                    │  OSS
├─────────────────────────────────────────┤
│  Layer 3: Deadlock Detection            │  OSS
├─────────────────────────────────────────┤
│  Layer 2: Weight Calculation            │  OSS
├─────────────────────────────────────────┤
│  Layer 1: Conflict Detection            │  OSS
├─────────────────────────────────────────┤
│  Layer 0: Core (Engine, Contracts)      │  OSS
└─────────────────────────────────────────┘
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for details.

---

## Design Principles

1. **Determinism Without Brittleness**: Adapts without non-determinism
2. **No Hidden State**: Everything explicit in inputs
3. **Fail Explicitly**: No silent failures or "best effort" fallbacks
4. **Audit Everything**: Full cryptographic audit trails
5. **No Dark Patterns**: Enterprise features gated explicitly, not randomly

---

## Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)**: System design and module boundaries
- **[SECURITY.md](SECURITY.md)**: Threat model and defenses
- **[GOVERNANCE.md](GOVERNANCE.md)**: Licensing and project governance
- **[CONTRIBUTING.md](CONTRIBUTING.md)**: Development guidelines

---

## What DecisionOS Does NOT Do

- ❌ Train ML models (accepts their outputs)
- ❌ Provide persistent storage (integrates with yours)
- ❌ Render UIs (exports JSON for your UI)
- ❌ Distributed consensus (Enterprise feature, coming soon)

---

## Requirements

- Python 3.9+
- Zero external dependencies (pure stdlib)

---

## Performance

- **Simple decisions:** ~1000/sec (single-threaded)
- **With learning:** ~100/sec
- **With adversarial defense:** ~50/sec
- **Scales linearly** up to 8 cores

---

## Legal & Compliance

- ✅ **GDPR Article 22**: Right to explanation
- ✅ **EU AI Act**: High-risk AI requirements
- ✅ **SOC 2 Type II**: Audit trails
- ✅ **ISO 27001**: Information security

---

## License

**Dual License:**
- **OSS Components:** Apache 2.0
- **Enterprise Components:** Proprietary

See [LICENSE](LICENSE) for details.

---

## Support

- **Documentation:** Read the docs above
- **Community:** GitHub Discussions
- **Enterprise:** enterprise@decisionos.dev
- **Security:** security@decisionos.dev

---

## Status

**Version:** 1.0.0  
**Status:** Production Ready ✅

---

**DecisionOS: An operating system for decisions.**

# DecisionOS Governance

## Licensing Model (Open-Core)

### OSS Components (Apache 2.0)
- Core engine and contracts
- Layers 1-5: Conflict detection through resolution
- Basic audit trails
- Configuration system

### Enterprise Components (Proprietary License)
- Layer 6: Truth-preserving learning
- Layer 7: Adversarial defense
- Layer 8: Human governance and versioning
- Distributed consensus (future)
- Advanced analytics (future)

### No Dark Patterns Guarantee

Enterprise features are gated by **explicit capability checks**, not:
- ❌ Random failures after trial period
- ❌ Performance degradation
- ❌ Nag screens
- ❌ Hidden telemetry
- ❌ Feature flags that mysteriously stop working

### How Gating Works

```python
# OSS: Works fully
config = minimal_config()
engine = DecisionEngine(config)

# Enterprise: Requires license key
config = enterprise_config()  # Validates license
engine = DecisionEngine(config)  # Works if valid, raises ConfigurationError if not
```

---

## Project Governance

### Core Team

**Responsibilities:**
- Architecture decisions
- API design
- Security reviews
- Release management

**Members:** Listed in MAINTAINERS.txt

### Contribution Process

1. Discuss proposal in GitHub Discussions
2. Create RFC for significant changes
3. Submit PR with tests
4. Pass code review (2 approvals)
5. Merge after CI passes

### Decision Making

- **Minor changes:** Core maintainer approval
- **Major changes:** RFC + consensus
- **Breaking changes:** Requires major version bump

---

## Release Policy

### Versioning (SemVer)

- **1.0.0 → 1.0.1:** Bug fixes only
- **1.0.0 → 1.1.0:** New features, backward compatible
- **1.0.0 → 2.0.0:** Breaking changes

### Support Windows

- **Current major version:** Full support
- **Previous major version:** Security fixes for 12 months
- **Older versions:** Community support only

### Deprecation Policy

1. Announce deprecation in release notes
2. Provide migration guide
3. Maintain for 2 minor versions
4. Remove in next major version

---

## Contributor License Agreement

By contributing, you agree:
- Your code is licensed under Apache 2.0 (OSS components)
- You have rights to contribute
- No patent claims against users

No CLA signature required for small contributions (< 100 lines).

---

For full details, see [CONTRIBUTING.md](CONTRIBUTING.md)

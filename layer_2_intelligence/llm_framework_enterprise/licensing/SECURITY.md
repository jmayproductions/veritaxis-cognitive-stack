# Security Policy

## Overview

This document describes the security policies for the Marketplace Licensing Layer.

## Supported Versions

| Version | Supported | Notes |
|---------|-----------|-------|
| 1.0.0   | ✅ Yes    | Current release |

## Reporting Security Vulnerabilities

**DO NOT** open a public GitHub issue for security vulnerabilities.

### Private Disclosure

1. **Email**: security@mayskull.io
2. **Response**: Within 24 hours
3. **Timeline**: Patch within 1 week
4. **Disclosure**: Public advisory with credit

### Severity

| Level | Timeline |
|-------|----------|
| Critical (license forge) | 24 hours |
| High (bypass) | 3 days |
| Medium (info leak) | 1 week |
| Low (edge cases) | Monthly |

## Security Features

### Cryptographic License Tokens
- ✅ JWT-based license validation
- ✅ Entity fingerprinting (SHA-256)
- ✅ Offline grace period (30 days default)
- ✅ Usage audit trail

### Compliance
- ✅ Supports all major license types (13 types)
- ✅ Attribution tracking
- ✅ Usage limiting
- ✅ Commercial enforcement

## Best Practices

### License Management
```python
from marketplace_licensing import validate_license_or_block

outcome = validate_license_or_block(
    entity_path=Path("./dataset.json"),
    entity_type=EntityType.DATASET,
    usage_context="local"
)

if outcome.granted:
    print("✓ License valid")
else:
    print(f"✗ License denied: {outcome.denial_reason}")
```

### Offline Usage
- Default grace period: 30 days
- Require online validation: Every 30 days minimum
- Expired licenses: Blocks usage

### Audit Trail
- Track all license validations
- Monitor usage patterns
- Alert on violation attempts

## Compliance

### Standards
- ✅ Supports open licenses (MIT, Apache, GPL)
- ✅ Supports commercial licenses
- ✅ DMCA compliance patterns
- ✅ Attribution requirements

### Suitable For
- ✅ Asset distribution (3D models, textures)
- ✅ Dataset licensing
- ✅ Software components
- ✅ Pipeline licensing

## Version Pinning

```bash
pip install "marketplace-licensing==1.0.0"
```

---

**Last Updated**: January 7, 2026

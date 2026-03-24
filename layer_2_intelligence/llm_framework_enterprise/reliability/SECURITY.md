# Security Policy

## Overview

This document describes the security policies and vulnerability management procedures for the Graceful Degradation Engine.

## Supported Versions

| Version | Supported | Notes |
|---------|-----------|-------|
| 1.7.0   | ✅ Yes    | Current release |
| 1.6.x   | ✅ Yes    | Security patches |
| 1.5.x   | ⚠️ Limited| Critical patches only |
| < 1.5   | ❌ No     | End of life |

## Reporting Security Vulnerabilities

**DO NOT** open a public GitHub issue for security vulnerabilities.

### Private Disclosure Process

1. **Email**: Send vulnerability details to `security@graceful-degradation.dev`
   - Include: description, affected versions, reproduction steps, impact
   - Do not include proof-of-concept code that exploits critical vulnerabilities

2. **Response Timeline**:
   - Acknowledgment: Within 24 hours
   - Assessment: Within 3 days
   - Patch release: Within 1 week (or timeline depends on severity)

3. **Disclosure**:
   - Security advisory published on GitHub
   - CVE requested if applicable
   - Credit given to researcher

### Severity Levels

| Severity | Impact | Timeline |
|----------|--------|----------|
| **Critical** | Code execution, data breach | 24 hours |
| **High** | Bypass of degradation policies, SLA violations | 3 days |
| **Medium** | Information disclosure, resource exhaustion | 1 week |
| **Low** | Minor bugs, documentation issues | Monthly |

## Security Best Practices

### For Users

1. **Keep updated**:
   ```bash
   pip install --upgrade graceful-degradation-engine
   ```

2. **Enable observability**:
   - Configure Prometheus metrics
   - Enable OpenTelemetry tracing
   - Monitor degradation events

3. **Validate configuration**:
   - Review degradation policies
   - Test failover scenarios
   - Verify SLA settings

4. **Audit trails**:
   - Enable structured logging
   - Monitor policy violations
   - Alert on cascading failures

### For Developers

1. **Dependency scanning**:
   ```bash
   pip-audit
   bandit -r gde/
   ```

2. **Testing**:
   - Unit tests for all policies
   - Integration tests with external services
   - Chaos engineering tests

3. **No hardcoded values**:
   - Use configuration files
   - Environment variables for secrets
   - Key vault integration for production

## Known Limitations

### Performance
- No real-time guarantees (may exceed SLA under extreme load)
- Depends on external system response times
- Metrics collection has overhead (~5-10%)

### Scope
- Does NOT fix bugs (only degrades gracefully)
- Does NOT replace proper error handling
- Does NOT guarantee uptime (only improves it)

## Compliance

### Standards Met
- ✅ PEP 8 code style
- ✅ Type hints (100% on public APIs)
- ✅ Input validation (100%)
- ✅ Error handling
- ✅ Logging (structured)

### Industry Standards
- ✅ Suitable for SaaS (configurable SLAs)
- ✅ Suitable for APIs (circuit breakers)
- ✅ Suitable for LLM systems (token budgets)

### Not Compliant With
- ❌ Real-time systems (<50ms latency)
- ❌ Deterministic systems (probabilistic recovery)

## Version Pinning (Production)

```bash
pip install "graceful-degradation-engine==1.7.0"
pip install -r requirements-prod.txt
```

## Support

- 📧 Security issues: security@graceful-degradation.dev
- 🐛 Bug reports: GitHub Issues
- 💬 Questions: GitHub Discussions

---

**Last Updated**: January 7, 2026  
**Next Review**: April 7, 2026

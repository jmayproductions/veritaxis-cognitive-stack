# Security Policy

## Overview

This document describes the security policies and vulnerability management procedures for the Assumption-to-System Translator framework.

## Supported Versions

| Version | Supported | Notes |
|---------|-----------|-------|
| 7.0.0   | ✅ Yes    | Current release |
| 6.x     | ⚠️ Limited| Security patches only |
| < 6.0   | ❌ No     | End of life |

## Reporting Security Vulnerabilities

**DO NOT** open a public GitHub issue for security vulnerabilities.

### Private Disclosure Process

1. **Email**: Send vulnerability details to `security@stacktemplate.com`
   - Include: description, affected versions, reproduction steps, impact
   - Do not include proof-of-concept code that exploits critical vulnerabilities

2. **Response Timeline**:
   - Acknowledgment: Within 48 hours
   - Assessment: Within 1 week
   - Patch release: Within 2 weeks (or timeline depends on severity)

3. **Disclosure**:
   - CVE request filed if applicable
   - Security advisory published with patch
   - Credit given (unless anonymity requested)

### Severity Levels

| Severity | Impact | Timeline |
|----------|--------|----------|
| **Critical** | Code execution, data breach risk | 24-48 hours |
| **High** | Authentication bypass, privilege escalation | 1 week |
| **Medium** | Information disclosure, DoS | 2 weeks |
| **Low** | Minor information leak, edge cases | Monthly |

## Security Best Practices

### For Users

1. **Keep dependencies updated**:
   ```bash
   pip install --upgrade assumption-to-system-translator
   pip install --upgrade -r requirements.txt
   ```

2. **Use environment variables for secrets**:
   ```bash
   # ✅ Good
   export ANTHROPIC_API_KEY="sk-ant-..."
   
   # ❌ Bad
   ast = AST(api_key="sk-ant-...")  # Don't hardcode
   ```

3. **Validate input data**:
   ```python
   from pydantic import BaseModel, ValidationError
   
   # Use Pydantic models to validate assumptions
   validated_data = Model(**user_input)
   ```

4. **Audit logs**:
   - Enable structured logging to file
   - Review logs regularly for unusual patterns
   - Archive logs for compliance

### For Developers

1. **Code review process**:
   - All changes require peer review
   - Security-critical changes require 2 approvals
   - Use automated code scanning (SAST)

2. **Dependency management**:
   - Use `pip-audit` to check for known vulnerabilities
   - Pin versions in production
   - Update dependencies quarterly

3. **Testing**:
   - Write security tests (adversarial inputs)
   - Test error handling and edge cases
   - Test authentication/authorization

4. **Secrets management**:
   - Never commit API keys, tokens, credentials
   - Use `.env.example` for templates
   - Rotate credentials regularly

## Known Limitations

### Input Size
- Maximum assumption text: 10,000 characters
- Maximum logic blocks: 100
- Maximum failure taxonomy: 50 items

### Dependencies
- Anthropic API rate limits apply
- Python-dotenv has no encryption (use environment manager for production)
- Pydantic v2.0+ recommended for security features

### Not Recommended For
- ❌ Real-time systems (sub-100ms latency requirements)
- ❌ Air-gapped systems (requires API connectivity)
- ❌ Highly classified systems (uses external API)

## Compliance

### Standards Met
- ✅ PEP 8 code style
- ✅ Type hints (70%+ coverage)
- ✅ Input validation (100% on user input)
- ✅ Error handling (no silent failures)

### Not Compliant With
- ❌ HIPAA (uses external API)
- ❌ FedRAMP (third-party API dependency)
- ❌ Offline-only (requires internet)

## Security Scanning

### Automated Scanning
- GitHub Actions runs on every commit:
  - `bandit` - Python security linter
  - `pip-audit` - Dependency vulnerability scanner
  - `CodeQL` - Code analysis

### Manual Audits
- Quarterly security review
- Annual external penetration test
- Continuous dependency monitoring (Dependabot)

## Version Pinning (Production)

```bash
# Create a lock file for reproducible builds
pip freeze > requirements-lock.txt

# In production, use locked versions
pip install -r requirements-lock.txt
```

## Support

- 📧 Security issues: security@stacktemplate.com
- 🐛 Bug reports: github.com/stacktemplate/ast/issues
- 💬 Questions: Discussions on GitHub

## License

This security policy is part of the Assumption-to-System Translator framework, licensed under MIT License.

---

**Last Updated**: January 7, 2026  
**Next Review**: April 7, 2026

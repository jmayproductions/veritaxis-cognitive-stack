# Security Policy

## Supported Versions

| Version | Status | Support Until |
|---------|--------|---------------|
| 1.0.x | Active | 2027-01-01 |
| < 1.0.0 | Unsupported | N/A |

## Reporting a Vulnerability

We take security seriously. If you discover a vulnerability in conflict_resolution, please email **security@stacktemplate.com** with:

1. Description of the vulnerability
2. Steps to reproduce
3. Affected versions
4. Suggested remediation (if any)

**Response Timeline**:
- **Critical** (0-24 hours): Immediate response, fix within 48 hours
- **High** (0-48 hours): Response within 24 hours, fix within 1 week
- **Medium** (0-72 hours): Response within 48 hours, fix within 2 weeks
- **Low** (0-7 days): Response within 1 week, included in next release

## Security Best Practices

### 1. Version Pinning
Always pin to specific versions in production:
```
conflict_resolution==1.0.0
```

### 2. Dependency Management
Keep all dependencies updated. Use `pip-audit` to check for vulnerabilities:
```bash
pip install pip-audit
pip-audit
```

### 3. Conflict Resolution Engine Security
- Never pass untrusted data directly to resolution engines
- Validate all inputs before processing
- Use structured logging to track resolution decisions
- Implement audit trails for sensitive conflict scenarios

### 4. Scope Limitations
Be aware of these framework limitations:
- Conflict resolution operates on provided data only
- Does not validate business logic correctness
- Does not enforce compliance or policy constraints
- Does not protect against adversarial inputs without validation

### 5. Configuration Security
- Store sensitive configuration in environment variables
- Never commit secrets to version control
- Rotate credentials regularly
- Use `.env` files (add to `.gitignore`)

## Known Vulnerabilities

None currently known. Check [GitHub Security Advisories](https://github.com/advisories) for latest information.

## Compliance

- Follows Python security best practices
- No cryptographic operations (plain Python logic)
- Suitable for internal use and non-sensitive conflict data
- For sensitive operations, implement additional validation layer

## Additional Resources

- [Python Security Best Practices](https://python.readthedocs.io/en/latest/library/security_warnings.html)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [pip-audit Documentation](https://github.com/pypa/pip-audit)

## Security Team

For security matters, contact: **security@stacktemplate.com**

Last Updated: January 7, 2026

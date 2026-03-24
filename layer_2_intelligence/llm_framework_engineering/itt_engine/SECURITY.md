# Security Policy

## Supported Versions

| Version | Status | Support Until |
|---------|--------|---------------|
| 1.0.x | Active | 2027-01-01 |
| < 1.0.0 | Unsupported | N/A |

## Reporting a Vulnerability

We take security seriously. If you discover a vulnerability in if_this_then_that++ engine, please email **security@stacktemplate.com** with:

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
if-this-then-that-plus-plus==1.0.0
```

### 2. Dependency Management
Keep all dependencies updated. Use `pip-audit` to check for vulnerabilities:
```bash
pip install pip-audit
pip-audit
```

### 3. Rule Engine Security
- Validate all rules before registration
- Implement rule whitelisting for sensitive operations
- Monitor rule execution for anomalies
- Use sandboxed execution for untrusted rules
- Log all rule triggers for audit trail
- Implement rate limiting on rule execution

### 4. Condition Validation
- Validate all conditions for injection vulnerabilities
- Implement timeout guards for condition evaluation
- Monitor condition performance for anomalies
- Use parameterized conditions to prevent injection
- Implement depth limits for nested conditions
- Use checksums for condition integrity

### 5. Action Execution Security
- Implement action whitelisting (only pre-approved actions)
- Validate all action parameters before execution
- Monitor action execution for anomalies
- Use isolated execution environments for actions
- Log all action executions with full context
- Implement rollback mechanisms for failed actions

### 6. Scope Limitations
Be aware of these framework limitations:
- Requires careful rule design to prevent unintended triggers
- Does not validate business logic correctness
- May have ordering dependencies between rules
- Requires monitoring to prevent rule conflicts
- May exhibit cascading effects if not guarded

### 7. Configuration Security
- Store sensitive configuration in environment variables
- Never commit secrets to version control
- Rotate credentials regularly
- Use `.env` files (add to `.gitignore`)

## Known Vulnerabilities

None currently known. Check [GitHub Security Advisories](https://github.com/advisories) for latest information.

## Compliance

- Follows Python security best practices
- Implements rule validation and action whitelisting
- Suitable for controlled automation scenarios
- For mission-critical automation, implement human approval gates

## Additional Resources

- [Python Security Best Practices](https://python.readthedocs.io/en/latest/library/security_warnings.html)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [pip-audit Documentation](https://github.com/pypa/pip-audit)

## Security Team

For security matters, contact: **security@stacktemplate.com**

Last Updated: January 7, 2026

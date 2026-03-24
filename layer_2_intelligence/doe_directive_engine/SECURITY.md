# Security Policy

## Supported Versions

| Version | Status | Support Until |
|---------|--------|---------------|
| 1.0.x | Active | 2027-01-01 |
| < 1.0.0 | Unsupported | N/A |

## Reporting a Vulnerability

We take security seriously. If you discover a vulnerability in DOE, please email **security@stacktemplate.com** with:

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
doe==1.0.0
```

### 2. Dependency Management
Keep all dependencies updated. Use `pip-audit` to check for vulnerabilities:
```bash
pip install pip-audit
pip-audit
```

### 3. Design of Experiments Security
- Validate all experimental parameters before execution
- Implement resource limits for experiment execution
- Monitor experimental results for anomalies
- Use isolated environments for experiment execution
- Log all experiments and results for reproducibility
- Implement access controls for sensitive experiments

### 4. Parameter Validation
- Validate all input parameters before experiment setup
- Implement parameter range checks
- Monitor parameter distributions for anomalies
- Use schema validation for experiment configs
- Prevent parameter injection attacks
- Implement parameter whitelisting where applicable

### 5. Result Integrity
- Implement checksums for experimental results
- Use immutable result logs
- Monitor results for statistical anomalies
- Implement data integrity checks
- Use cryptographic signing for critical results
- Maintain audit trail of all result modifications

### 6. Scope Limitations
Be aware of these framework limitations:
- Results are data-dependent and reproducible only with identical conditions
- Statistical significance requires proper sample sizes
- Does not handle adaptive or online experimentation
- Requires proper experimental design knowledge
- May produce misleading results with poor experimental setup

### 7. Configuration Security
- Store sensitive configuration in environment variables
- Never commit secrets to version control
- Rotate credentials regularly
- Use `.env` files (add to `.gitignore`)

## Known Vulnerabilities

None currently known. Check [GitHub Security Advisories](https://github.com/advisories) for latest information.

## Compliance

- Follows Python security best practices
- Implements parameter validation and resource limits
- Suitable for controlled experimental environments
- For critical experiments, implement external oversight and validation

## Additional Resources

- [Python Security Best Practices](https://python.readthedocs.io/en/latest/library/security_warnings.html)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [pip-audit Documentation](https://github.com/pypa/pip-audit)

## Security Team

For security matters, contact: **security@stacktemplate.com**

Last Updated: January 7, 2026

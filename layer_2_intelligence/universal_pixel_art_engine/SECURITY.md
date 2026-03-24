# Security Policy

## Supported Versions

| Version | Status | Support Until |
|---------|--------|---------------|
| 1.0.x | Active | 2027-01-01 |
| < 1.0.0 | Unsupported | N/A |

## Reporting a Vulnerability

We take security seriously. If you discover a vulnerability in upas, please email **security@stacktemplate.com** with:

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
upas==1.0.0
```

### 2. Dependency Management
Keep all dependencies updated. Use `pip-audit` to check for vulnerabilities:
```bash
pip install pip-audit
pip-audit
```

### 3. Dataset Processing Security
- Validate all datasets before processing
- Implement data lineage tracking
- Monitor processing jobs for resource anomalies
- Use resource limits (CPU, memory, disk)
- Implement sandboxed processing for untrusted data
- Log all processing operations for audit trail

### 4. Data Pipeline Security
- Validate data at each pipeline stage
- Implement data quality checks
- Monitor pipeline performance for anomalies
- Use immutable audit logs for all transformations
- Implement data validation checkpoints
- Use checksums to verify data integrity

### 5. Processing Environment Security
- Run processing in isolated environments
- Implement resource quotas and timeouts
- Monitor process spawning for abuse
- Use containerization for additional isolation
- Implement access controls for processing results
- Monitor for resource exhaustion attacks

### 6. Scope Limitations
Be aware of these framework limitations:
- Designed for offline dataset processing
- Not suitable for real-time streaming data
- Memory usage scales with dataset size
- Processing time depends on dataset complexity
- Requires pre-ingestion data validation

### 7. Configuration Security
- Store sensitive configuration in environment variables
- Never commit secrets to version control
- Rotate credentials regularly
- Use `.env` files (add to `.gitignore`)

## Known Vulnerabilities

None currently known. Check [GitHub Security Advisories](https://github.com/advisories) for latest information.

## Compliance

- Follows Python security best practices
- Implements resource limits and isolation
- Suitable for trusted dataset processing
- For untrusted data, implement additional validation and sandboxing

## Additional Resources

- [Python Security Best Practices](https://python.readthedocs.io/en/latest/library/security_warnings.html)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [pip-audit Documentation](https://github.com/pypa/pip-audit)

## Security Team

For security matters, contact: **security@stacktemplate.com**

Last Updated: January 7, 2026

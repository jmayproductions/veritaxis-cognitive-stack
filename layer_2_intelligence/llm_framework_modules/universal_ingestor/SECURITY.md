# Security Policy

## Supported Versions

| Version | Status | Support Until |
|---------|--------|---------------|
| 1.0.x | Active | 2027-01-01 |
| < 1.0.0 | Unsupported | N/A |

## Reporting a Vulnerability

We take security seriously. If you discover a vulnerability in universal-ingestor, please email **security@stacktemplate.com** with:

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
universal-ingestor==1.0.0
```

### 2. Dependency Management
Keep all dependencies updated. Use `pip-audit` to check for vulnerabilities:
```bash
pip install pip-audit
pip-audit
```

### 3. Data Ingestion Security
- Validate all input files before processing
- Implement file type whitelisting (only expected formats)
- Use sandboxed processing for untrusted data
- Monitor ingestion patterns for anomalies
- Implement file size limits to prevent DoS
- Scan files for malware using antivirus APIs

### 4. Format Handler Security
- Each format handler has specific security considerations:
  - **CSV/TSV**: Validate headers, prevent CSV injection
  - **JSON**: Limit nesting depth, prevent XXE attacks
  - **XML**: Disable external entity processing, use safe parsing
  - **PDF**: Use safe PDF extraction, watch for embedded code
  - **Images**: Validate image format, check metadata, prevent EXIF leaks
  - **Text**: Limit file size, validate encoding
  - **Database**: Validate connection strings, use connection pooling

### 5. Data Handling Security
- Store ingested data securely with encryption
- Implement data access controls (RBAC)
- Log all data access for audit trail
- Implement data retention policies
- Monitor for data exfiltration patterns
- Use data masking for sensitive fields

### 6. Scope Limitations
Be aware of these framework limitations:
- Handles common formats only; custom formats need extensions
- Does not validate data semantic correctness
- Requires pre-ingestion malware scanning
- File size limits apply to prevent memory exhaustion
- Encoding issues may occur with non-standard files

### 7. Configuration Security
- Store sensitive configuration in environment variables
- Never commit secrets to version control
- Rotate credentials regularly
- Use `.env` files (add to `.gitignore`)

## Known Vulnerabilities

None currently known. Check [GitHub Security Advisories](https://github.com/advisories) for latest information.

## Compliance

- Follows Python security best practices
- Implements input validation and sandboxing
- Suitable for trusted data ingestion
- For untrusted sources, implement malware scanning and additional validation

## Additional Resources

- [Python Security Best Practices](https://python.readthedocs.io/en/latest/library/security_warnings.html)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [pip-audit Documentation](https://github.com/pypa/pip-audit)

## Security Team

For security matters, contact: **security@stacktemplate.com**

Last Updated: January 7, 2026

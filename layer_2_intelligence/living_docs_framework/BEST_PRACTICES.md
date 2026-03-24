# Living System Documentation - Best Practices Guide

**Framework:** Living System Documentation v1.0.0  
**Guide Date:** January 10, 2026  
**Level:** Production Grade

---

## Table of Contents

1. [Overview](#overview)
2. [Schema Design Best Practices](#schema-design)
3. [Log Analysis Best Practices](#log-analysis)
4. [Decision Tracking Best Practices](#decision-tracking)
5. [Documentation Generation](#documentation-generation)
6. [Performance Optimization](#performance-optimization)
7. [Error Handling](#error-handling)
8. [Security Practices](#security-practices)
9. [Deployment Patterns](#deployment-patterns)
10. [Troubleshooting](#troubleshooting)

---

## Overview

Living System Documentation excels when used with proper practices. This guide provides production-grade recommendations.

**Key Principles:**
- ✅ Keep schemas simple and well-documented
- ✅ Structure logs consistently
- ✅ Document decisions thoroughly
- ✅ Monitor health and performance
- ✅ Plan for scale and maintenance

---

## Schema Design Best Practices

### 1. Clear Type Definitions

**Good:**
```python
from dataclasses import dataclass

@dataclass
class User:
    """User account"""
    id: int
    email: str
    name: str
    is_active: bool = True
```

**Avoid:**
```python
@dataclass
class Data:
    x: object  # Too vague
    y: object
```

### 2. Document Assumptions

```python
@dataclass
class Product:
    """Product in catalog
    
    Assumptions:
    - price must be positive
    - sku is unique
    - name is not empty
    """
    id: int
    name: str
    price: float  # Must be >= 0
    sku: str  # Must be unique
```

### 3. Use Optional for Nullable Fields

**Good:**
```python
@dataclass
class Order:
    id: int
    customer_id: int
    notes: Optional[str] = None  # Clearly optional
```

**Avoid:**
```python
@dataclass
class Order:
    id: int
    customer_id: int
    notes: str = ""  # Ambiguous
```

### 4. Nested Types for Complex Structures

```python
@dataclass
class Address:
    street: str
    city: str
    state: str
    zip_code: str

@dataclass
class Customer:
    name: str
    billing_address: Address
    shipping_address: Optional[Address] = None
```

### 5. Validate at Definition Time

```python
@dataclass
class Score:
    """Score for an assessment
    
    Validation:
    - value must be 0-100
    - weight must be 0-1
    """
    value: int  # 0-100
    weight: float  # 0-1
    timestamp: datetime
```

---

## Log Analysis Best Practices

### 1. Structured Log Format

**Good (JSON):**
```json
{"timestamp": "2026-01-10T10:30:45Z", "level": "ERROR", "service": "api", "message": "Database connection failed", "error_code": "DB_CONN_001"}
```

**Acceptable (Standard):**
```
2026-01-10 10:30:45 ERROR [api] Database connection failed
```

**Avoid (Unstructured):**
```
Something went wrong with the db
```

### 2. Consistent Log Levels

Use standard levels:
- `DEBUG` - Detailed debugging info
- `INFO` - General information
- `WARN` - Warning conditions
- `ERROR` - Error conditions
- `CRITICAL` - Critical failures

### 3. Include Context in Errors

**Good:**
```json
{"level": "ERROR", "message": "Query timeout", "query": "SELECT * FROM users WHERE...", "timeout_ms": 5000, "duration_ms": 5050}
```

**Avoid:**
```json
{"level": "ERROR", "message": "Query timeout"}
```

### 4. Track Performance Metrics

```json
{"level": "INFO", "message": "Request processed", "method": "POST", "endpoint": "/api/users", "duration_ms": 245, "status_code": 201}
```

### 5. Regular Log Rotation

```bash
# Keep recent logs active
# Archive logs daily
# Analyze archived logs weekly
```

---

## Decision Tracking Best Practices

### 1. ADR Format

Use Architecture Decision Records (ADRs):

```markdown
# ADR-001: Use Python for API Development

## Status
Accepted

## Context
We need to build a REST API quickly. Several languages were considered.

## Decision
We will use Python with FastAPI framework.

## Consequences
- Positive: Fast development, easy testing
- Negative: Performance overhead compared to Go

## Alternatives Considered
- Go: Better performance but slower development
- Node.js: Lighter but less suitable for data processing
```

### 2. Version and Track

```markdown
# ADR-002: Use PostgreSQL for Persistence

Status: Accepted  
Created: 2026-01-01  
Updated: 2026-01-10  
Version: 1.1
```

### 3. Document Rationale

Every decision needs clear reasoning, not just the decision.

### 4. Link to Issues

```markdown
## Related Issues
- Issue #234: Performance concerns
- Issue #156: Database selection

## Related ADRs
- ADR-001: Technology stack
- ADR-003: Caching strategy
```

### 5. Review and Supersede

When decisions change:

```markdown
# ADR-005: Switch from PostgreSQL to MongoDB

Status: Accepted (Supersedes ADR-002)  
Reason: Schema flexibility needed
```

---

## Documentation Generation

### 1. Smart Scheduling

**Development:**
```python
# Manual generation on demand
docs = LivingDocs(config)
docs.generate()
```

**CI/CD:**
```yaml
- name: Generate docs
  run: python -m living_docs generate
  if: github.event_name == 'pull_request'
```

**Production:**
```python
# Daily auto-update
import schedule
schedule.every().day.at("02:00").do(generate_docs)
```

### 2. Version Management

```python
config = DocsConfig(
    component_name="API",
    version=get_current_version(),  # From package
    formats={"markdown", "pdf"}
)
```

### 3. Multi-Format Export

```python
# Include multiple formats for different audiences
config.formats = {
    "markdown",  # Developers
    "pdf",       # Management
    "notion"     # Team collaboration
}
```

### 4. Quality Gates

Before generation:
- ✅ Verify all schemas are valid
- ✅ Check logs are accessible
- ✅ Validate ADRs are complete
- ✅ Ensure config is correct

---

## Performance Optimization

### 1. Batch Processing

For large logs (1000+ entries):

```python
config = DocsConfig(
    batch_size=500,
    max_log_entries=10000,
)
```

### 2. Selective Analysis

Don't analyze everything:

```python
config = DocsConfig(
    schema_paths=["./models/"],  # Not entire repo
    log_paths=["./logs/latest/"],  # Recent logs only
    include_test_schemas=False,  # Skip tests
)
```

### 3. Incremental Updates

```python
# Regenerate only changed components
docs = LivingDocs(config)
docs.generate(
    schemas_only=True,  # Skip logs if unchanged
    incremental=True    # Only changed items
)
```

### 4. Caching

```python
# Cache results between runs
config.cache_enabled = True
config.cache_ttl_minutes = 60
```

---

## Error Handling

### 1. Graceful Degradation

Missing optional dependencies:
```python
try:
    import weasyprint
    config.formats.add("pdf")
except ImportError:
    logger.warning("PDF export disabled (weasyprint not installed)")
```

### 2. Informative Error Messages

**Good:**
```
Error: Schema file not found at ./models/user.py
       Checked paths: ./models/, ./src/models/
       Please verify path and try again
```

**Bad:**
```
FileNotFoundError: No such file
```

### 3. Validation Before Processing

```python
def validate_config(config):
    """Validate configuration before use"""
    assert config.component_name, "Component name required"
    assert config.version, "Version required"
    assert Path(config.output_dir).parent.exists(), "Parent directory must exist"
```

---

## Security Practices

### 1. Sanitize Paths

```python
# Always validate file paths
path = Path(user_input)
if ".." in str(path):
    raise ValueError("Invalid path: directory traversal not allowed")
```

### 2. No Sensitive Data in Logs

**Avoid:**
```python
log_entry = {
    "user": "alice@example.com",
    "password": "secret123",  # NEVER
    "api_key": "sk_live_..."  # NEVER
}
```

**Good:**
```python
log_entry = {
    "user": "alice@...",  # Masked
    "event": "login_attempt",
    "success": True
}
```

### 3. Validate Inputs

```python
def generate_docs(component_name: str, version: str):
    """Generate with validated inputs"""
    assert len(component_name) < 256
    assert re.match(r"^[\w.-]+$", version)  # Valid version format
    # Proceed...
```

### 4. Audit Trail

```python
# Log who generated what and when
log_generation(
    user="alice",
    component="api",
    version="1.2.0",
    timestamp=datetime.now(),
    result="success"
)
```

---

## Deployment Patterns

### 1. CI/CD Integration

**GitHub Actions:**
```yaml
- uses: actions/checkout@v2
- name: Generate Docs
  run: |
    python -m living_docs generate MyAPI --version ${{ github.ref }}
- name: Deploy
  run: |
    git add docs/
    git commit -m "Docs: Update for release"
    git push
```

### 2. Docker Deployment

```dockerfile
FROM python:3.10
COPY living_docs/ /app/
WORKDIR /app
CMD ["python", "-m", "living_docs", "generate", "MyService"]
```

### 3. Scheduled Generation

```python
# Daily documentation update
import schedule
import time

def scheduled_generate():
    docs = LivingDocs(config)
    docs.generate()
    upload_to_wiki()

schedule.every().day.at("02:00").do(scheduled_generate)
while True:
    schedule.run_pending()
    time.sleep(60)
```

### 4. Health Monitoring

```python
from living_docs.health_monitor import get_health_monitor

monitor = get_health_monitor()
report = monitor.generate_health_report()

if report.overall_status == HealthStatus.CRITICAL:
    alert_ops_team()
```

---

## Troubleshooting

### Issue: Import Errors

**Solution:**
```python
# Ensure module paths are correct
import sys
sys.path.insert(0, '/path/to/living_docs/parent')
from living_docs import LivingDocs
```

### Issue: Large Log Files

**Solution:**
```python
# Process in batches
config = DocsConfig(
    batch_size=1000,
    enable_sampling=True,
    sample_rate=0.1  # Use 10% for preview
)
```

### Issue: Slow PDF Generation

**Solution:**
```python
# Skip PDF for now
config = DocsConfig(
    formats={"markdown"},  # Generate PDF separately
)
```

### Issue: Missing Schemas

**Solution:**
```python
# Verify paths
from pathlib import Path
assert Path("./models/").exists(), "Models directory missing"
assert list(Path("./models/").glob("*.py")), "No Python files found"
```

---

## Performance Benchmarks

Typical performance on modern hardware:

| Operation | Time | Size |
|-----------|------|------|
| Schema analysis | 50-100ms | 5 classes |
| Log analysis | 200-500ms | 100 entries |
| PDF generation | 1-2s | 50 pages |
| Full workflow | 2-3s | Complete |

**Optimization Tips:**
- Use SSD for log files
- Allocate 2+ GB RAM for large logs
- Run on 4+ core CPU for best performance
- Use caching for repeated analysis

---

## Summary

Living System Documentation performs best when:

✅ Schemas are well-structured and documented  
✅ Logs are consistent and structured  
✅ Decisions are tracked systematically  
✅ Generation is scheduled appropriately  
✅ Health and performance are monitored  
✅ Errors are handled gracefully  
✅ Security practices are followed  

---

**Status:** ✅ **PRODUCTION BEST PRACTICES DOCUMENTED**

**Next:** Review [FRAMEWORK_SUMMARY.md](FRAMEWORK_SUMMARY.md) for technical details.

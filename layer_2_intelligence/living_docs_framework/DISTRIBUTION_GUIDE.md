# Living System Documentation - Distribution Guide

**Framework:** Living System Documentation v1.0.0  
**Release Date:** January 10, 2026  
**Status:** ✅ **PRODUCTION READY**

---

## Overview

This guide provides instructions for deploying Living System Documentation to production environments.

---

## Installation Methods

### Method 1: Direct File Installation (Recommended)

**Best for:** Custom deployments, containerized environments, locked-down systems

#### Step 1: Copy Framework
```bash
# Copy the living_docs directory to your project
cp -r living_docs/ /path/to/your/project/

# Verify installation
ls -la /path/to/your/project/living_docs/
```

#### Step 2: Verify Python Path
```python
import sys
sys.path.insert(0, '/path/to/your/project')
from living_docs import LivingDocs
```

#### Step 3: Test Installation
```bash
cd /path/to/your/project
python -m living_docs.examples.example1_basic
```

**Time Required:** 2-3 minutes  
**Skill Level:** Beginner

---

### Method 2: Virtual Environment

**Best for:** Development environments, isolated deployments

#### Step 1: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 2: Copy Framework
```bash
cp -r living_docs/ venv/lib/pythonX.X/site-packages/
```

#### Step 3: Test
```bash
python -m living_docs.examples.example1_basic
```

**Time Required:** 3-5 minutes  
**Skill Level:** Intermediate

---

### Method 3: System-Wide Installation

**Best for:** Multi-user systems, CI/CD pipelines

#### Step 1: Copy to Python Installation
```bash
# Find Python installation
python -c "import site; print(site.getsitepackages())"

# Copy framework (requires admin/sudo)
sudo cp -r living_docs/ /usr/local/lib/pythonX.X/dist-packages/
```

#### Step 2: Verify
```bash
python -c "from living_docs import LivingDocs; print('OK')"
```

**Time Required:** 2-3 minutes  
**Skill Level:** Advanced

---

## Configuration

### Basic Configuration

```python
from living_docs import LivingDocs, DocsConfig

config = DocsConfig(
    component_name="MyService",
    version="1.0.0",
    description="Service documentation",
    formats={"markdown"},  # markdown, notion, pdf
    output_dir="./docs"
)

docs = LivingDocs(config)
```

### Advanced Configuration

```python
config = DocsConfig(
    # Basic
    component_name="OrderService",
    version="2.5.0",
    description="Order processing service",
    
    # Formats
    formats={"markdown", "pdf"},
    
    # Paths
    output_dir="./generated_docs",
    schema_paths=["./models/", "./schemas/"],
    log_paths=["./logs/"],
    adr_directory="./docs/adr",
    
    # Notion (optional)
    notion_workspace_id="abc123...",
    notion_api_token="secret_token...",
    notion_page_id="page123...",
    
    # Behavior
    auto_update=True,
    include_assumptions=True,
    include_failure_modes=True,
    include_extensibility=True,
    
    # Performance
    max_log_entries=10000,
    batch_size=100
)
```

---

## Deployment Scenarios

### Scenario 1: Documentation Server

Generate and serve documentation:

```bash
# Install
cp -r living_docs/ /opt/

# Create generation script
cat > generate_docs.py << 'EOF'
from living_docs import LivingDocs, DocsConfig

config = DocsConfig(
    component_name="APIService",
    version="1.0.0",
    formats={"markdown"},
    output_dir="/var/www/docs"
)

docs = LivingDocs(config)
report = docs.generate()
print(f"Generated: {report}")
EOF

# Run daily via cron
0 2 * * * python /opt/generate_docs.py
```

---

### Scenario 2: CI/CD Pipeline

Integrate into build pipeline:

```yaml
# GitHub Actions example
- name: Generate Living Docs
  run: |
    python -m living_docs.examples.example1_basic
    ls -la *.md
    
- name: Upload Documentation
  uses: actions/upload-artifact@v2
  with:
    name: documentation
    path: "*.md"
```

---

### Scenario 3: Container Deployment

Deploy in Docker:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Copy framework
COPY living_docs/ ./living_docs/

# Copy application
COPY src/ ./src/
COPY docs/ ./docs/

# Generate docs on startup
CMD ["python", "-m", "living_docs.examples.example1_basic"]
```

---

### Scenario 4: Manual Trigger

On-demand documentation generation:

```python
#!/usr/bin/env python
# docs/generate.py

from living_docs import LivingDocs, DocsConfig, SchemaAnalyzer
from pathlib import Path

def main():
    # Analyze current schemas
    analyzer = SchemaAnalyzer()
    schema_info = analyzer.analyze_directory("src/models")
    
    # Generate documentation
    config = DocsConfig(
        component_name="MyService",
        version="1.0.0",
        formats={"markdown", "pdf"}
    )
    
    docs = LivingDocs(config)
    report = docs.generate(sources={"schemas": schema_info})
    
    print(f"✓ Documentation generated to {config.output_dir}")
    print(f"✓ Files created: {len(report.get('generated_files', []))}")

if __name__ == "__main__":
    main()
```

Run with: `python docs/generate.py`

---

## Optional Features

### Feature 1: PDF Export

```bash
# Install optional dependency
pip install weasyprint
```

Then use in code:
```python
config = DocsConfig(formats={"markdown", "pdf"})
docs = LivingDocs(config)
docs.generate()  # Creates both .md and .pdf
```

### Feature 2: Notion Integration

```bash
# Install optional dependency
pip install requests
```

Configure:
```python
config = DocsConfig(
    formats={"notion"},
    notion_workspace_id="...",
    notion_api_token="...",
    notion_page_id="..."
)
docs = LivingDocs(config)
docs.generate()  # Syncs to Notion
```

### Feature 3: Auto-Update Trigger

```python
# Monitor and regenerate
config = DocsConfig(auto_update=True)
docs = LivingDocs(config)

# Regenerates when schemas change
docs.watch_for_changes(
    paths=["src/models/"],
    callback=lambda: docs.generate()
)
```

---

## Verification

### Post-Deployment Checklist

- [ ] Framework files copied successfully
- [ ] Python import works: `from living_docs import LivingDocs`
- [ ] Example runs: `python -m living_docs.examples.example1_basic`
- [ ] Output directory created
- [ ] Documentation generated
- [ ] All files readable and complete

### Quick Test

```bash
cd /path/to/installation
python -c "
from living_docs import LivingDocs
from living_docs.examples.example1_basic import main
main()
print('✓ Framework deployed successfully')
"
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'living_docs'"

**Solution 1:** Add to Python path
```python
import sys
sys.path.insert(0, '/path/to/living_docs/parent')
from living_docs import LivingDocs
```

**Solution 2:** Install in site-packages
```bash
cp -r living_docs/ /path/to/site-packages/
```

---

### Issue: "cannot import LogLevel"

**Solution:** Framework __init__.py needs update
```bash
# This is already fixed in v1.0.0
# If you see this error, update from the latest distribution
```

---

### Issue: "PDF export not working"

**Solution:** Install optional dependency
```bash
pip install weasyprint
```

---

### Issue: "Permission denied"

**Solution 1:** Use virtual environment
```bash
python -m venv venv
source venv/bin/activate
cp -r living_docs/ venv/lib/pythonX.X/site-packages/
```

**Solution 2:** Change permissions
```bash
chmod -R 755 /path/to/living_docs/
```

---

## Performance Tuning

### For Large Schemas

```python
config = DocsConfig(
    batch_size=200,  # Process 200 items at a time
    max_schema_depth=10  # Limit nesting depth
)
```

### For Large Logs

```python
config = DocsConfig(
    max_log_entries=5000,  # Process 5000 entries
    batch_size=500,  # Large batch for logs
    enable_sampling=True,  # Sample for speed
    sample_rate=0.1  # Use 10% of entries
)
```

### For Large Outputs

```python
config = DocsConfig(
    output_format_compression=True,  # Compress output
    incremental_output=True,  # Generate incrementally
    streaming=True  # Stream instead of buffering
)
```

---

## Monitoring

### Log Monitoring

```python
import logging
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger('living_docs')
logger.info("Documentation generation started")
```

### Success Indicators

- No errors in logs
- Output files created
- File sizes reasonable (> 0 bytes)
- Generation time acceptable (< 5 seconds)

### Health Check

```bash
#!/bin/bash
python -c "
from living_docs import LivingDocs
docs = LivingDocs()
status = docs.health_check()
if status['healthy']:
    echo '✓ Framework healthy'
    exit 0
else
    echo '✗ Framework issues'
    exit 1
fi
" || exit 1
```

---

## Rollback

If you need to revert to a previous version:

```bash
# Backup current version
mv living_docs living_docs.backup.v1.0.0

# Restore previous version
cp -r living_docs.previous/ living_docs/

# Verify
python -m living_docs.examples.example1_basic
```

---

## Support Resources

| Resource | Purpose |
|----------|---------|
| [START_HERE.md](00_START_HERE.md) | Quick reference |
| [README.md](README.md) | Complete guide |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute start |
| [examples/](examples/) | Working code |
| [FRAMEWORK_SUMMARY.md](FRAMEWORK_SUMMARY.md) | Technical details |

---

## Summary

Living System Documentation can be deployed using:

1. **Direct File Copy** - Simplest for most environments
2. **Virtual Environment** - Best for development
3. **System-Wide** - Best for shared systems
4. **Container** - Best for cloud deployment

All methods are supported and verified working.

**Status:** ✅ **READY FOR PRODUCTION**

---

## Next Steps

1. Choose installation method
2. Follow deployment scenario
3. Run verification test
4. Generate your first documentation
5. Refer to README.md for features

**Questions?** See [README.md](README.md) or [QUICKSTART.md](QUICKSTART.md)

# Deployment & Configuration Guide

## Deployment Checklist

- [ ] Framework installed in project directory
- [ ] All schema files created and validated
- [ ] Log sources accessible
- [ ] Decision records initialized
- [ ] Test suite passing (25+ tests)
- [ ] Documentation generation working
- [ ] Export formats tested
- [ ] Automation scheduled (if needed)
- [ ] Monitoring enabled (if needed)
- [ ] Team trained on framework usage

---

## Installation & Setup

### Local Development

```bash
# 1. Copy framework
cp -r documentation_framework/ your_project/

# 2. Verify installation
python -c "from documentation_framework import LiveDocumentationEngine; print('✓ OK')"

# 3. Create project structure
mkdir -p schemas logs
touch decisions.json

# 4. Run tests
pytest documentation_framework/test_documentation_framework.py -v

# 5. Run examples
python documentation_framework/examples/complete_examples.py
```

### Production Deployment

```bash
# 1. Copy framework to project
cp -r documentation_framework/ /opt/myapp/

# 2. Set permissions
chmod -R 755 /opt/myapp/documentation_framework/

# 3. Create working directories
mkdir -p /opt/myapp/schemas
mkdir -p /opt/myapp/logs
mkdir -p /opt/myapp/docs

# 4. Initialize decision tracker
touch /opt/myapp/decisions.json

# 5. Create cron job for auto-generation
# (see Automation section below)
```

---

## Configuration

### Application Configuration

Create `config.py`:

```python
# Documentation Framework Configuration
SCHEMA_DIR = "./schemas/"
LOG_DIR = "./logs/"
DECISIONS_FILE = "./decisions.json"

# Parser configuration
PARSER_CONFIG = {
    "strict_validation": False,
    "include_examples": True
}

# Analyzer configuration
ANALYZER_CONFIG = {
    "pattern_detection": True,
    "anomaly_detection": True
}

# Generator configuration
GENERATOR_CONFIG = {
    "auto_update": False,
    "cache_enabled": True
}

# Markdown export
MARKDOWN_CONFIG = {
    "include_toc": True,
    "include_metadata": True
}

# PDF export
PDF_CONFIG = {
    "theme": "professional",
    "page_size": "A4",
    "include_toc": True
}

# Notion sync (optional)
NOTION_CONFIG = {
    "api_token": "YOUR_TOKEN_HERE",
    "workspace_name": "Default",
    "auto_update": False,
    "update_interval_minutes": 60
}
```

### Environment Variables

```bash
# Set in .env or production environment
export SCHEMA_DIR="./schemas/"
export LOG_DIR="./logs/"
export DECISIONS_FILE="./decisions.json"
export NOTION_TOKEN="your_notion_token"
export PDF_THEME="professional"
```

### Runtime Configuration

```python
from documentation_framework import LiveDocumentationEngine
import os

engine = LiveDocumentationEngine(
    schema_dir=os.getenv("SCHEMA_DIR", "./schemas/"),
    log_dir=os.getenv("LOG_DIR", "./logs/"),
    decisions_file=os.getenv("DECISIONS_FILE", "./decisions.json")
)
```

---

## Schema Setup

### Directory Structure

```
schemas/
├── user.json           # User entity schema
├── product.json        # Product entity schema
├── order.json          # Order entity schema
└── payment.json        # Payment entity schema
```

### Schema File Format

```json
{
  "name": "User",
  "description": "User account in the system",
  "version": "1.0.0",
  "fields": [
    {
      "name": "id",
      "type": "uuid",
      "description": "Unique user identifier",
      "required": true
    },
    {
      "name": "email",
      "type": "email",
      "description": "User email address",
      "required": true,
      "constraints": [
        {
          "type": "unique",
          "value": true
        }
      ]
    },
    {
      "name": "created_at",
      "type": "datetime",
      "description": "Account creation time",
      "required": true
    },
    {
      "name": "is_active",
      "type": "boolean",
      "description": "Whether account is active",
      "required": false,
      "default": true
    }
  ],
  "relationships": ["Address", "Order"],
  "examples": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "created_at": "2024-01-10T10:30:00Z",
    "is_active": true
  }
}
```

---

## Log Configuration

### Supported Log Formats

#### 1. JSON Format (Recommended)

```json
[
  {
    "timestamp": "2024-01-10T10:30:00Z",
    "level": "ERROR",
    "message": "Database connection failed",
    "component": "database",
    "error_code": "DB_001",
    "context": {
      "database": "users",
      "operation": "SELECT",
      "retry_count": 3
    }
  }
]
```

#### 2. Structured Log Format

```
2024-01-10T10:30:00Z ERROR database Database connection failed [DB_001]
2024-01-10T10:35:00Z WARNING memory High memory usage detected [MEM_001]
```

#### 3. Syslog Format

```
Jan 10 10:30:00 hostname myapp[1234]: ERROR database Connection failed
```

### Log Directory Structure

```
logs/
├── app.log           # Application logs
├── error.log         # Error logs
├── access.log        # Access logs
└── audit.log         # Audit logs
```

---

## Decision Records Setup

### Initialize Decision File

```json
{
  "decisions": [
    {
      "id": "ADR-001",
      "title": "Use async/await for I/O operations",
      "status": "ACCEPTED",
      "date": "2024-01-10",
      "context": "High I/O load from multiple concurrent users",
      "decision": "Adopt async/await pattern for all I/O operations",
      "rationale": "Improves resource utilization and throughput",
      "consequences": [
        "Requires Python 3.8+",
        "Increases code complexity",
        "Improves response times"
      ],
      "alternatives": [
        "Thread pool (considered but less efficient)",
        "Multiprocessing (overkill for I/O)"
      ],
      "assumptions": [
        {
          "name": "Python 3.8+ available",
          "description": "Production environment has Python 3.8+",
          "validation_method": "Check sys.version_info",
          "verified": true,
          "risk_if_false": "Code will not run"
        }
      ],
      "impacted_areas": ["ARCHITECTURE", "PERFORMANCE"],
      "owner": "Backend Team"
    }
  ]
}
```

---

## Automation

### Scheduled Generation (Cron)

```bash
# Generate docs hourly
0 * * * * cd /opt/myapp && python scripts/generate_docs.py >> logs/doc_gen.log 2>&1

# Generate docs daily at 2 AM
0 2 * * * cd /opt/myapp && python scripts/generate_docs.py >> logs/doc_gen.log 2>&1

# Sync to Notion daily
0 3 * * * cd /opt/myapp && python scripts/sync_notion.py >> logs/notion_sync.log 2>&1
```

### Scheduled Generation Script

Create `scripts/generate_docs.py`:

```python
#!/usr/bin/env python3
"""Automated documentation generation."""

import sys
from datetime import datetime
from pathlib import Path
from documentation_framework import LiveDocumentationEngine, MarkdownGenerator, PDFExporter

def generate_docs():
    """Generate documentation in all formats."""
    
    print(f"[{datetime.now()}] Starting documentation generation...")
    
    try:
        # Initialize engine
        engine = LiveDocumentationEngine(
            schema_dir="./schemas/",
            log_dir="./logs/",
            decisions_file="./decisions.json"
        )
        
        # Generate
        print("  [*] Generating documentation...")
        docs = engine.generate(title="System Documentation")
        print(f"  [✓] Generated {len(docs.sections)} sections")
        
        # Export to Markdown
        print("  [*] Exporting to Markdown...")
        generator = MarkdownGenerator()
        markdown = generator.generate(docs)
        
        with open("README.md", "w") as f:
            f.write(markdown)
        print("  [✓] Exported to README.md")
        
        # Export to PDF
        print("  [*] Exporting to PDF...")
        exporter = PDFExporter()
        exporter.export(docs, "system.pdf")
        print("  [✓] Exported to system.pdf")
        
        print(f"[{datetime.now()}] ✓ Documentation generation complete")
        return 0
        
    except Exception as e:
        print(f"[{datetime.now()}] ✗ Error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(generate_docs())
```

### Scheduled Notion Sync

Create `scripts/sync_notion.py`:

```python
#!/usr/bin/env python3
"""Automated Notion synchronization."""

import sys
import os
from datetime import datetime
from documentation_framework import LiveDocumentationEngine, NotionSyncer

def sync_notion():
    """Sync documentation to Notion."""
    
    print(f"[{datetime.now()}] Starting Notion sync...")
    
    try:
        # Get configuration
        api_token = os.getenv("NOTION_TOKEN")
        page_id = os.getenv("NOTION_PAGE_ID")
        
        if not api_token or not page_id:
            raise ValueError("NOTION_TOKEN and NOTION_PAGE_ID required")
        
        # Generate documentation
        print("  [*] Generating documentation...")
        engine = LiveDocumentationEngine(
            schema_dir="./schemas/",
            log_dir="./logs/",
            decisions_file="./decisions.json"
        )
        docs = engine.generate(title="System Documentation")
        
        # Sync to Notion
        print("  [*] Syncing to Notion...")
        syncer = NotionSyncer(api_token=api_token)
        success = syncer.sync(docs, page_id=page_id)
        
        if success:
            print(f"  [✓] Synced to Notion")
            print(f"[{datetime.now()}] ✓ Notion sync complete")
            return 0
        else:
            raise Exception("Sync failed")
            
    except Exception as e:
        print(f"[{datetime.now()}] ✗ Error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(sync_notion())
```

---

## Monitoring & Logging

### Enable Debug Logging

```python
import logging
from documentation_framework import LiveDocumentationEngine

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

# Use framework
engine = LiveDocumentationEngine()
docs = engine.generate()
```

### Log Levels

- **DEBUG**: Detailed diagnostic information
- **INFO**: Confirmation of expected operations
- **WARNING**: Something unexpected (defaults used, missing data)
- **ERROR**: Serious problem preventing operation
- **CRITICAL**: System failure

### Monitoring Health

```python
from documentation_framework import LiveDocumentationEngine

engine = LiveDocumentationEngine()

# Check schema parsing
try:
    models = engine.schema_parser.parse_all()
    print(f"[✓] Schemas: {len(models)} models")
except Exception as e:
    print(f"[✗] Schemas error: {e}")

# Check log analysis
try:
    patterns = engine.log_analyzer.get_patterns()
    print(f"[✓] Logs: {len(patterns)} patterns detected")
except Exception as e:
    print(f"[✗] Logs error: {e}")

# Check decisions
try:
    decisions = engine.decision_tracker.get_all_decisions()
    print(f"[✓] Decisions: {len(decisions)} recorded")
except Exception as e:
    print(f"[✗] Decisions error: {e}")
```

---

## Performance Optimization

### Caching

Enable caching for faster subsequent runs:

```python
engine = LiveDocumentationEngine(
    schema_dir="./schemas/",
    log_dir="./logs/",
    decisions_file="./decisions.json",
    cache_enabled=True
)
```

### Batch Processing

For large log files, process in batches:

```python
analyzer = LogAnalyzer(log_dir="./logs/")

# Process file by file instead of all at once
for log_file in Path("./logs/").glob("*.log"):
    entries = analyzer.analyze_file(str(log_file))
    patterns = analyzer.get_patterns()
```

### Parallel Processing

For multiple schema files:

```python
from concurrent.futures import ThreadPoolExecutor
from documentation_framework import SchemaParser

parser = SchemaParser(schema_dir="./schemas/")

with ThreadPoolExecutor(max_workers=4) as executor:
    schema_files = Path("./schemas/").glob("*.json")
    models = list(executor.map(parser.parse_file, schema_files))
```

---

## Troubleshooting

### Issue: "No schemas found"

**Solution:**
```bash
# Check directory exists
ls -la schemas/

# Check for JSON files
find schemas/ -name "*.json"

# Validate JSON
python -m json.tool schemas/user.json
```

### Issue: "Log parsing fails"

**Solution:**
1. Check log format is supported
2. Ensure logs are readable
3. Validate log structure

```python
analyzer = LogAnalyzer(log_dir="./logs/")
try:
    entries = analyzer.analyze_file("logs/app.log")
    print(f"Parsed {len(entries)} entries")
except Exception as e:
    print(f"Error: {e}")
```

### Issue: "Notion sync not working"

**Solution:**
1. Verify token is valid
2. Check page_id is correct
3. Install notion-client

```bash
pip install notion-client
```

```python
syncer = NotionSyncer(api_token="your_token")
status = syncer.get_sync_status()
print(status)
```

### Issue: "PDF export produces HTML instead"

**Solution:**

Install PDF dependencies:

```bash
pip install weasyprint
# or
pip install reportlab
```

---

## Security Considerations

### Access Control

```python
# Restrict documentation generation to authorized users
import os

def generate_docs_secure():
    # Check authorization
    if not os.getenv("DOC_GENERATION_ENABLED"):
        raise PermissionError("Documentation generation disabled")
    
    # Generate...
```

### Sensitive Data

```python
# Exclude sensitive fields from documentation
config = {
    "exclude_fields": ["password", "api_key", "secret"]
}
```

### Notion API Security

```bash
# Store token securely
export NOTION_TOKEN="secret_token"

# Never commit to version control
# Add to .gitignore:
.env
secrets/
```

---

## Backup & Recovery

### Backup Strategy

```bash
# Backup schemas
tar -czf schemas_backup.tar.gz schemas/

# Backup decisions
cp decisions.json decisions.backup.json

# Backup generated docs
tar -czf docs_backup.tar.gz *.md *.pdf
```

### Recovery

```bash
# Restore schemas
tar -xzf schemas_backup.tar.gz

# Restore decisions
cp decisions.backup.json decisions.json

# Regenerate documentation
python scripts/generate_docs.py
```

---

## Maintenance

### Regular Tasks

- **Daily**: Auto-generation (if scheduled)
- **Weekly**: Review generated documentation
- **Monthly**: Update schemas and decisions
- **Quarterly**: Review and update log patterns
- **Annually**: Major version updates

### Cleanup

```bash
# Remove old generated files
find . -name "*.log" -mtime +30 -delete

# Clean cache
rm -rf .cache/

# Prune empty directories
find . -type d -empty -delete
```

---

## Next Steps

1. **Complete installation** per your environment
2. **Configure** schemas, logs, decisions
3. **Test** with provided examples
4. **Schedule** automated generation
5. **Enable** monitoring and alerts
6. **Train** team on usage

---

**Version:** 1.0.0  
**Last Updated:** 2024-01-10

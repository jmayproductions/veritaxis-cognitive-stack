# Quick Start Guide - Documentation Framework

## Installation

### 1. Copy Framework Files

```bash
cp -r documentation_framework/ your_project/
cd your_project/
```

### 2. Verify Installation

```bash
python -c "from documentation_framework import LiveDocumentationEngine; print('✓ Framework installed')"
```

---

## 5-Minute Setup

### Step 1: Create Schema Files

Create `schemas/user.json`:

```json
{
  "name": "User",
  "description": "User account",
  "version": "1.0.0",
  "fields": [
    {
      "name": "id",
      "type": "uuid",
      "description": "Unique user ID",
      "required": true
    },
    {
      "name": "email",
      "type": "email",
      "description": "User email",
      "required": true
    },
    {
      "name": "created_at",
      "type": "datetime",
      "description": "Account creation time",
      "required": true
    }
  ]
}
```

### Step 2: Create Log File

Create `logs/app.log`:

```json
[
  {
    "timestamp": "2024-01-10T10:30:00Z",
    "level": "ERROR",
    "message": "Database connection failed",
    "component": "database",
    "error_code": "DB_CONN_001"
  },
  {
    "timestamp": "2024-01-10T10:35:00Z",
    "level": "WARNING",
    "message": "High memory usage detected",
    "component": "memory"
  }
]
```

### Step 3: Record Decisions

Create `decisions.json`:

```json
{
  "decisions": [
    {
      "id": "ADR-001",
      "title": "Use async/await for I/O operations",
      "status": "ACCEPTED",
      "date": "2024-01-10",
      "context": "High I/O load from multiple sources",
      "decision": "Adopt async/await pattern",
      "rationale": "Better resource utilization",
      "assumptions": [
        {
          "name": "Python 3.8+ available",
          "verified": true
        }
      ]
    }
  ]
}
```

### Step 4: Generate Documentation

Create `generate_docs.py`:

```python
from documentation_framework import LiveDocumentationEngine, MarkdownGenerator

# Initialize engine
engine = LiveDocumentationEngine(
    schema_dir="./schemas/",
    log_dir="./logs/",
    decisions_file="./decisions.json"
)

# Generate documentation
print("[*] Generating documentation...")
docs = engine.generate(title="My System")
print(f"[✓] Generated {len(docs.sections)} sections")

# Export to Markdown
print("[*] Exporting to Markdown...")
generator = MarkdownGenerator()
markdown = generator.generate(docs)

with open("README.md", "w") as f:
    f.write(markdown)
print("[✓] Markdown exported to README.md")

# Show summary
for section in docs.sections:
    print(f"  - {section.title}")
```

### Step 5: Run

```bash
python generate_docs.py
cat README.md
```

---

## Common Tasks

### Parse Existing Schemas

```python
from documentation_framework import SchemaParser

parser = SchemaParser(schema_dir="./schemas/")
models = parser.parse_all()

for model in models:
    print(f"Model: {model.name}")
    print(f"  Fields: {len(model.fields)}")
    print(f"  Relationships: {model.relationships}")
```

### Analyze Logs for Patterns

```python
from documentation_framework import LogAnalyzer

analyzer = LogAnalyzer(log_dir="./logs/")
analyzer.analyze_all()

patterns = analyzer.get_patterns()
for pattern in patterns:
    print(f"{pattern.pattern_name}: {pattern.frequency} occurrences")

failures = analyzer.get_failure_modes()
print(f"\nFailure Modes:")
for failure in failures:
    print(f"  - {failure['description']}")
```

### Track Architectural Decisions

```python
from documentation_framework import DecisionTracker, Decision, DecisionStatus

tracker = DecisionTracker()

# Add decision
decision = Decision(
    id="ADR-001",
    title="Use async/await",
    status=DecisionStatus.ACCEPTED,
    date="2024-01-10",
    context="High I/O load",
    decision="Adopt async/await",
    rationale="Better resource utilization"
)
tracker.add_decision(decision)

# Load existing
tracker.load("decisions.json")

# Save
tracker.save("decisions.json")

# Query
active = tracker.get_active_decisions()
print(f"Active decisions: {len(active)}")
```

### Export to Markdown

```python
from documentation_framework import MarkdownGenerator

generator = MarkdownGenerator(include_toc=True)
markdown = generator.generate(documentation)

with open("output.md", "w") as f:
    f.write(markdown)
```

### Sync to Notion

```python
from documentation_framework import NotionSyncer

syncer = NotionSyncer(api_token="your_token_here")
syncer.sync(documentation, page_id="your_page_id")

# Enable auto-sync
syncer.enable_auto_sync(
    documentation,
    page_id="your_page_id",
    update_interval_minutes=60
)
```

### Export to PDF

```python
from documentation_framework import PDFExporter, PDFConfig

config = PDFConfig(
    theme="professional",
    include_toc=True,
    page_size="A4"
)

exporter = PDFExporter()
exporter.export(documentation, "output.pdf", config=config)
```

---

## Project Structure

```
your_project/
├── documentation_framework/     # Framework files
├── schemas/                      # JSON schema files
│   ├── user.json
│   ├── product.json
│   └── order.json
├── logs/                         # Application logs
│   ├── app.log
│   └── error.log
├── decisions.json                # Decision records
├── generate_docs.py              # Your generation script
└── README.md                     # Generated documentation
```

---

## Configuration

### Schema Parser

```python
parser = SchemaParser(
    schema_dir="./schemas/",
    strict_validation=True,  # Strict schema validation
    include_examples=True    # Include field examples
)
```

### Log Analyzer

```python
analyzer = LogAnalyzer(
    log_dir="./logs/",
    pattern_detection=True,   # Enable pattern detection
    anomaly_detection=True    # Enable anomaly detection
)
```

### Documentation Generator

```python
engine = LiveDocumentationEngine(
    schema_dir="./schemas/",
    log_dir="./logs/",
    decisions_file="./decisions.json",
    auto_update=True,         # Auto-update docs
    cache_enabled=True        # Cache parsing results
)
```

---

## Troubleshooting

### Issue: "FileNotFoundError: schemas/ not found"

**Solution:** Create the directory:

```bash
mkdir -p schemas/
```

### Issue: "No models found"

**Solution:** Ensure schema files exist:

```bash
ls schemas/
# Should list your JSON files
```

### Issue: "JSONDecodeError in schema file"

**Solution:** Validate JSON:

```bash
python -m json.tool schemas/user.json
```

### Issue: "Notion sync fails silently"

**Solution:** Check token and page_id:

```python
syncer = NotionSyncer(api_token="your_token")
status = syncer.get_sync_status()
print(status)
```

### Issue: "PDF export not working"

**Solution:** Install optional dependency:

```bash
pip install weasyprint
```

Or use HTML output instead:

```python
exporter = PDFExporter()
html = exporter._generate_html(docs)
with open("output.html", "w") as f:
    f.write(html)
```

---

## Next Steps

1. **✓ Install framework**
2. **Create schema files** for your system
3. **Add application logs** to `logs/` directory
4. **Record decisions** in `decisions.json`
5. **Generate docs** with `engine.generate()`
6. **Export to preferred format** (Markdown, PDF, Notion)
7. **Set up automation** to regenerate periodically

---

## Examples

For more complete examples, see:

```bash
python documentation_framework/examples/complete_examples.py
```

This demonstrates:
- Schema parsing with relationships
- Log analysis with pattern detection
- Decision tracking with assumptions
- Documentation generation
- Markdown export
- Complete workflow integration

---

## Getting Help

### Run Tests

```bash
pytest documentation_framework/test_documentation_framework.py -v
```

### Check Framework Status

```python
from documentation_framework import __version__
print(f"Framework version: {__version__}")
```

### View Documentation

- **Architecture**: See `documentation_framework/README.md`
- **Configuration**: See `CONFIGURATION.md`
- **Examples**: Run `examples/complete_examples.py`
- **API Docs**: See `API_DOCUMENTATION.md`

---

**Next:** Customize for your system, then move to automation setup.

# Living Docs - Quick Start Guide

Get documentation auto-generated in 5 minutes.

## Installation

```bash
# Navigate to frameworks directory
cd "S:\Stack Template\frameworks"

# Activate virtual environment (if not already active)
.venv\Scripts\Activate.ps1

# Install (no dependencies needed for core features)
pip install -e living_docs/
```

## Your First Documentation

### Step 1: Create a Simple Model

```python
# my_model.py
from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    """User account"""
    id: str
    username: str
    email: str
    is_active: bool = True
    role: Optional[str] = None
```

### Step 2: Generate Documentation

```python
# generate_docs.py
from living_docs import LivingDocs, DocsConfig

config = DocsConfig(
    component_name="UserService",
    version="1.0.0",
    formats={"markdown"}
)

docs = LivingDocs(config)
report = docs.generate()

print(f"✓ Generated documentation with {report.sections_generated} sections")
print(f"✓ Saved to: {report.output_files[0]}")
```

### Step 3: Run It

```bash
python generate_docs.py
```

**Output:**
- `docs/UserService_documentation.md`

## Run the Examples

### Example 1: Schema Analysis
```bash
python -m living_docs.examples.example1_basic
```

**What it shows:**
- Analyzing Python classes
- Extracting assumptions
- Extracting validation rules
- Generating 4 core sections

### Example 2: Log Analysis
```bash
python -m living_docs.examples.example2_logs
```

**What it shows:**
- Parsing log entries
- Detecting error patterns
- Finding performance issues
- Generating failure mode docs

### Example 3: Complete System
```bash
python -m living_docs.examples.example3_complete
```

**What it shows:**
- Analyzing schemas + decisions
- Generating all sections
- Exporting to multiple formats
- Creating decision logs

## Common Tasks

### Analyze Your Schema Files

```python
from living_docs import SchemaAnalyzer

analyzer = SchemaAnalyzer()
info = analyzer.analyze_module("path/to/models.py")

# Extract insights
assumptions = analyzer.extract_assumptions(info)
validations = analyzer.extract_validation_rules(info)
extensions = analyzer.extract_extension_points(info)
```

### Analyze Your Logs

```python
from living_docs import LogAnalyzer

analyzer = LogAnalyzer(lookback_days=7)
analyzer.parse_log_file("logs/app.log")

insights = analyzer.analyze()
print(f"Found {len(insights.error_patterns)} error patterns")
print(f"Total entries: {insights.total_entries}")
```

### Track Your Decisions

```python
from living_docs import DecisionTracker, DecisionStatus, DecisionImpact

tracker = DecisionTracker()

tracker.add_decision(
    id="ADR-001",
    title="Use PostgreSQL",
    context="Need ACID compliance",
    decision="Selected PostgreSQL 14",
    consequences="Strong consistency",
    status=DecisionStatus.ACCEPTED,
    impact=DecisionImpact.HIGH
)

# Generate log
log = tracker.generate_decision_log()
```

### Export to PDF

```python
from living_docs import PDFExporter

exporter = PDFExporter()
exporter.export(markdown_content, "output.pdf")
```

**Note:** Requires `weasyprint`:
```bash
pip install weasyprint
```

### Sync to Notion

```python
from living_docs import NotionSync, NotionConfig

config = NotionConfig(
    api_token="your_token_here",
    parent_page_id="your_page_id"
)

sync = NotionSync(config)
pages = sync.sync_documentation(sections)
```

## Configuration Options

### Minimal
```python
config = DocsConfig(
    component_name="MyService",
    version="1.0.0"
)
```

### With Sources
```python
config = DocsConfig(
    component_name="MyService",
    version="1.0.0",
    source_paths={
        "schemas": "src/models",
        "logs": "logs/app.log",
        "decisions": "docs/adr"
    }
)
```

### With Multiple Formats
```python
config = DocsConfig(
    component_name="MyService",
    version="1.0.0",
    formats={"markdown", "pdf", "notion"}
)
```

### With Auto-Update
```python
from living_docs import UpdateTrigger

config = DocsConfig(
    component_name="MyService",
    version="1.0.0",
    auto_update=True,
    update_triggers={
        UpdateTrigger.SCHEMA_CHANGE,
        UpdateTrigger.LOG_ANALYSIS
    }
)
```

## File Locations

After running examples:

```
docs_output/
├── UserProductService_documentation.md    # Example 1
├── ApiGateway_documentation.md            # Example 2
├── OrderManagementSystem_documentation.md # Example 3
├── OrderManagementSystem_documentation.html
└── DECISION_LOG.md                        # Example 3
```

## The 4 Sections

Every generated document includes:

1. **What It Does**
   - Functionality from schemas
   - Behavior from logs
   - Purpose from code

2. **What It Assumes**
   - Required fields
   - Type constraints
   - Dependencies

3. **What Breaks It**
   - Error patterns from logs
   - Known issues from decisions
   - Validation failures

4. **How To Extend It**
   - Override methods
   - Optional configuration
   - Plugin points

## Tips

### Best Practices
1. Run schema analysis after model changes
2. Run log analysis daily/weekly
3. Update after each architectural decision
4. Version control your generated docs

### Performance
- Schema analysis: ~1000 classes/sec
- Log parsing: ~10,000 entries/sec
- Doc generation: Near instant

### Debugging
```python
# Enable verbose output
import logging
logging.basicConfig(level=logging.DEBUG)

# Check what was analyzed
report = docs.generate()
print(report.sources_analyzed)  # {'schemas': 5, 'logs': 1000}
```

## Next Steps

1. ✅ Run the 3 examples
2. ✅ Try with your own models
3. ✅ Analyze your logs
4. ✅ Add your decisions
5. ✅ Export to your preferred format

## Troubleshooting

### Import Errors
```bash
# Make sure you're in the right directory
cd "S:\Stack Template\frameworks"

# Activate venv
.venv\Scripts\Activate.ps1

# Install in development mode
pip install -e living_docs/
```

### PDF Not Generating
```bash
# Install PDF support
pip install weasyprint

# Or use HTML fallback (automatic)
```

### No Sections Generated
```python
# Check your sources
config = DocsConfig(
    component_name="Test",
    version="1.0.0",
    source_paths={
        "schemas": "path/to/models",  # Must exist
    }
)
```

## Get Help

- Read [README.md](README.md) for full documentation
- Check [FRAMEWORK_SUMMARY.md](FRAMEWORK_SUMMARY.md) for overview
- Run examples for working code
- Check docstrings in source code

## Summary

```python
# 1. Install
pip install -e living_docs/

# 2. Configure
config = DocsConfig(component_name="MyService", version="1.0.0")

# 3. Generate
docs = LivingDocs(config)
report = docs.generate()

# 4. Done!
```

That's it! Your documentation is ready. 🚀

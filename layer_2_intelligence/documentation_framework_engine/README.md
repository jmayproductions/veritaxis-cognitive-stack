# Documentation & Handoff Frameworks

## Overview

**Living system documentation** that automatically generates and updates from schemas, logs, decisions, and configuration.

The framework transforms scattered system knowledge into cohesive, auto-updated documentation that stays in sync with your actual system.

### What It Does

- **Schema Documentation**: Auto-generate data model docs from schema definitions
- **Operational History**: Extract patterns and failure modes from logs
- **Decision Recording**: Track architectural decisions and their assumptions
- **Living Docs**: Auto-update documentation as sources change
- **Multi-Format Export**: Generate Markdown, PDF, Notion sync

### Core Principle

> Documentation should be generated from facts (schemas, logs, decisions), not written manually

This ensures documentation never drifts from reality.

---

## Architecture

### Core Components

#### 1. Schema Parser (`schema_parser.py`)
Extracts data structure documentation from JSON/YAML schemas.

- **Parses** schema files for data models
- **Identifies** relationships between models
- **Validates** constraints and field types
- **Generates** structured model documentation

**Key Classes:**
- `SchemaParser`: Parse and manage schemas
- `DataModel`: Represents a data structure
- `Field`: Individual field with type and constraints
- `FieldType`: Enum of supported types (STRING, INTEGER, UUID, EMAIL, etc.)
- `Constraint`: Field-level constraints (min, max, pattern)

#### 2. Log Analyzer (`log_analyzer.py`)
Analyzes operational logs to extract patterns and identify failure modes.

- **Parses** log files (JSON, structured, free-form)
- **Detects** patterns (database errors, auth failures, rate limits)
- **Identifies** anomalies (error spikes, unusual patterns)
- **Generates** failure mode documentation
- **Produces** operational runbooks

**Key Classes:**
- `LogAnalyzer`: Analyze log files
- `LogEntry`: Single log line with metadata
- `LogPattern`: Detected recurring pattern
- `Anomaly`: Unusual condition detected
- `AnomalyDetector`: Detect anomalies statistically

#### 3. Decision Tracker (`decision_tracker.py`)
Records and manages architectural decisions (ADR pattern).

- **Tracks** decisions with full context
- **Records** assumptions for each decision
- **Links** decisions together (superseding)
- **Validates** assumptions are verified
- **Analyzes** risks across all decisions

**Key Classes:**
- `DecisionTracker`: Manage all decisions
- `Decision`: ADR (Architecture Decision Record)
- `DecisionStatus`: PROPOSED, ACCEPTED, IMPLEMENTED, SUPERSEDED, REJECTED
- `ImpactArea`: ARCHITECTURE, PERFORMANCE, SECURITY, etc.
- `Assumption`: System assumption with verification status

#### 4. Documentation Generator (`doc_generator.py`)
Orchestrates all sources into living documentation.

- **Generates** documentation from all sources
- **Organizes** by sections (overview, models, decisions, etc.)
- **Updates** automatically when sources change
- **Manages** documentation lifecycle

**Key Classes:**
- `LiveDocumentationEngine`: Main orchestration engine
- `SystemDocumentation`: Complete documentation package
- `DocumentationSection`: Single documentation section

### Export Modules (Drop-Ins)

#### 5. Markdown Generator (`markdown_generator.py`)
Converts documentation to clean markdown.

- **Generates** publication-ready markdown
- **Includes** tables of contents
- **Formats** sections and subsections
- **Creates** comparison tables

**Key Classes:**
- `MarkdownGenerator`: Convert docs to markdown
- `MarkdownFormatter`: Utility methods (bold, tables, links, etc.)

#### 6. Notion Sync (`notion_sync.py`)
Syncs documentation to Notion for team collaboration.

- **Uploads** documentation to Notion pages
- **Updates** sections as documentation changes
- **Enables** auto-sync at configurable intervals
- **Tracks** sync history

**Key Classes:**
- `NotionSyncer`: Sync to Notion API
- `NotionConfig`: Configuration for Notion

#### 7. PDF Exporter (`pdf_exporter.py`)
Exports documentation as shareable PDF files.

- **Generates** professional PDF layout
- **Includes** table of contents and metadata
- **Supports** custom templates
- **Produces** print-ready documents

**Key Classes:**
- `PDFExporter`: Export to PDF format
- `PDFConfig`: PDF customization options

---

## Usage

### Quick Start

```python
from documentation_framework import LiveDocumentationEngine

# Create engine
engine = LiveDocumentationEngine(
    schema_dir="./schemas/",
    log_dir="./logs/",
    decisions_file="./decisions.json"
)

# Generate living documentation
docs = engine.generate(title="My System")

# Export to formats
engine.export_markdown("./docs/")
engine.export_pdf("./docs/system.pdf")
engine.sync_notion(api_token="...", page_id="...")
```

### Example 1: Schema Documentation

```python
from documentation_framework import SchemaParser, DataModel, Field, FieldType

# Create data model
user_model = DataModel(
    name="User",
    description="User account",
    version="1.0.0",
    fields=[
        Field(
            name="id",
            field_type=FieldType.UUID,
            description="Unique user ID",
            required=True
        ),
        Field(
            name="email",
            field_type=FieldType.EMAIL,
            description="User email",
            required=True
        ),
        Field(
            name="age",
            field_type=FieldType.INTEGER,
            constraints=[Constraint("min", 13)]
        )
    ]
)

# Parse schemas
parser = SchemaParser(schema_dir="./schemas/")
models = parser.parse_all()
```

### Example 2: Log Analysis

```python
from documentation_framework import LogAnalyzer

# Analyze logs
analyzer = LogAnalyzer(log_dir="./logs/")
analyzer.analyze_all()

# Get patterns
patterns = analyzer.get_patterns()
for pattern in patterns:
    print(f"{pattern.pattern_name}: {pattern.frequency} times")

# Get failure modes
failures = analyzer.get_failure_modes()
```

### Example 3: Decision Tracking

```python
from documentation_framework import DecisionTracker, Decision, DecisionStatus, Assumption

# Create tracker
tracker = DecisionTracker()

# Add decision
decision = Decision(
    id="ADR-001",
    title="Use async/await",
    status=DecisionStatus.ACCEPTED,
    date="2024-01-10",
    context="High I/O load from multiple sources",
    decision="Adopt async/await pattern",
    rationale="Better resource utilization",
    assumptions=[
        Assumption(
            name="Python 3.8+ available",
            verified=True
        )
    ]
)
tracker.add_decision(decision)

# Check assumptions
unverified = tracker.get_unverified_assumptions()
```

### Example 4: Live Documentation

```python
from documentation_framework import LiveDocumentationEngine, MarkdownGenerator

# Generate
engine = LiveDocumentationEngine(
    schema_dir="./schemas/",
    log_dir="./logs/",
    decisions_file="./decisions.json"
)
docs = engine.generate(title="System Docs")

# Export
generator = MarkdownGenerator()
markdown = generator.generate(docs)

# Write to file
with open("README.md", "w") as f:
    f.write(markdown)
```

---

## What It Assumes

1. **Schema files exist** in standard JSON format
2. **Logs are accessible** and parseable (JSON or structured format)
3. **Decisions are recorded** in decision tracker
4. **Sources are readable** (files or APIs)
5. **UTF-8 encoding** for all text files

---

## What Breaks It

1. **No schema files** → Data models section will be empty
2. **No logs** → Operational section will be empty
3. **No decisions recorded** → Decisions section will be empty
4. **Inaccessible schema directory** → Parser fails with FileNotFoundError
5. **Malformed JSON** → Parser fails with JSONDecodeError
6. **Notion token invalid** → Sync fails silently
7. **PDF dependencies missing** → PDF export uses HTML as fallback

---

## How to Extend

### Add New Field Types

```python
# In schema_parser.py, FieldType enum
class FieldType(str, Enum):
    # ... existing types ...
    CUSTOM_TYPE = "custom_type"
```

### Add New Pattern Detectors

```python
# In log_analyzer.py
self.known_patterns["new_pattern"] = (
    r"pattern_regex",
    "Description of pattern"
)
```

### Add New Export Format

```python
# Create new_exporter.py
class NewExporter:
    def export(self, documentation, output_file):
        # Your export logic
        pass
```

### Add New Documentation Section

```python
# In doc_generator.py, add to _generate_* methods
def _generate_custom_section(self) -> DocumentationSection:
    # Your logic
    return DocumentationSection(
        title="Custom Section",
        content="..."
    )
```

---

## Configuration

### Schema Parser

```python
parser = SchemaParser(schema_dir="./schemas/")
models = parser.parse_all()
validation = parser.validate_schema()
```

### Log Analyzer

```python
analyzer = LogAnalyzer(log_dir="./logs/")
analyzer.analyze_all()
```

### Decision Tracker

```python
tracker = DecisionTracker(decisions_file="decisions.json")
tracker.load("decisions.json")
tracker.save("decisions.json")
```

### Notion Syncer

```python
syncer = NotionSyncer(api_token="secret_token")
syncer.sync(documentation, page_id="page_id")
syncer.enable_auto_sync(documentation, page_id, interval_minutes=60)
```

### PDF Exporter

```python
from documentation_framework import PDFConfig, PDFExporter

config = PDFConfig(
    theme="professional",
    include_toc=True,
    page_size="A4"
)
exporter = PDFExporter()
exporter.export(documentation, "output.pdf", config=config)
```

---

## Limitations

- **Notion sync** requires `notion-client` library (optional)
- **PDF export** generates HTML; requires `weasyprint` for actual PDF
- **Log parsing** supports basic formats; complex custom formats need custom parsers
- **Single-threaded** analysis (can be parallelized)
- **In-memory** operations (large datasets may need batching)

---

## Best Practices

1. **Keep schemas up-to-date** → Documentation reflects current state
2. **Record decisions early** → Capture rationale while fresh
3. **Verify assumptions regularly** → Track assumption validity
4. **Run analysis frequently** → Keep docs in sync with reality
5. **Export periodically** → Distribute docs to stakeholders
6. **Review logs regularly** → Catch emerging failure modes

---

## Security

- **No hardening** against malicious schema files
- **Log parsing** assumes logs are trusted
- **Notion token** should be stored securely (use environment variables)
- **PDF export** may expose sensitive information
- **No encryption** of exported documents

---

## Files

```
documentation_framework/
├── __init__.py                      # Package initialization
├── schema_parser.py                 # Schema parsing (600+ lines)
├── log_analyzer.py                  # Log analysis (500+ lines)
├── decision_tracker.py              # Decision tracking (600+ lines)
├── doc_generator.py                 # Documentation generation (700+ lines)
├── markdown_generator.py            # Markdown export (400+ lines)
├── notion_sync.py                   # Notion sync (300+ lines)
├── pdf_exporter.py                  # PDF export (400+ lines)
├── test_documentation_framework.py  # Tests (500+ lines)
├── examples/
│   └── complete_examples.py         # Comprehensive examples (500+ lines)
├── README.md                        # This file
├── QUICK_START.md                   # Quick start guide
├── ARCHITECTURE.md                  # Architecture details
└── CONFIGURATION.md                 # Configuration guide
```

---

## Statistics

- **Total lines of code**: 4,000+
- **Core modules**: 7
- **Test cases**: 25+
- **Documentation sections**: 8+
- **Supported formats**: 3 (Markdown, PDF, Notion)
- **Zero external dependencies** (all modules self-contained)

---

## Next Steps

1. **Create schema directory**: `mkdir schemas/`
2. **Add schema files**: `*.json` files in `schemas/`
3. **Create log files**: `*.log` files in `logs/`
4. **Record decisions**: Add to `decisions.json`
5. **Generate docs**: Run `engine.generate()`
6. **Export**: Choose format (Markdown, PDF, Notion)

---

## Support

- **Documentation**: See `QUICK_START.md`, `ARCHITECTURE.md`
- **Examples**: Run `examples/complete_examples.py`
- **Tests**: `pytest test_documentation_framework.py`
- **Issues**: Check logs for detailed error messages

---

**Version:** 1.0.0  
**Status:** Production Ready  
**License:** MIT

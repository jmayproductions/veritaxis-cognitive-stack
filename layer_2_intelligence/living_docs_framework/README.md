# Living System Documentation Framework

**Version 1.0.0** | Auto-updating documentation from code, logs, and decisions

## Overview

Living System Documentation is a framework that automatically generates and maintains documentation by analyzing your system's artifacts:

- **Schemas** → Type definitions, data models, API contracts
- **Logs** → Usage patterns, errors, performance issues  
- **Decisions** → ADRs, design choices, rationale
- **Code** → Docstrings, comments, structure

## What Makes It "Living"?

Traditional docs go stale. Living docs **auto-update** by:

1. **Watching** your schemas, logs, and decision files
2. **Analyzing** what they reveal about your system
3. **Generating** comprehensive documentation sections
4. **Exporting** to multiple formats (Markdown, Notion, PDF)

## Key Features

### 📊 Multi-Source Analysis
- Python type hints & dataclasses
- JSON schemas
- Application logs (structured & unstructured)
- ADR (Architecture Decision Records)
- Database schemas

### 📝 Smart Documentation Sections
Every generated doc answers 4 critical questions:

1. **What it does** - Functionality and behavior
2. **What it assumes** - Preconditions and requirements
3. **What breaks it** - Failure modes and errors
4. **How to extend it** - Extension points and customization

### 🚀 Multiple Export Formats
- **Markdown** - Clean, readable files
- **Notion** - Sync to your workspace
- **PDF** - Professional exports with styling

### 🔄 Auto-Update Triggers
- Schema changes
- New log entries
- Decision updates
- Manual trigger
- Scheduled updates

## Installation

```bash
# Basic installation
pip install -e .

# With PDF support
pip install -e .[pdf]

# With Notion sync
pip install -e .[notion]

# Everything
pip install -e .[all]
```

## Quick Start

### 1. Basic Documentation Generation

```python
from living_docs import LivingDocs, DocsConfig

# Configure
config = DocsConfig(
    component_name="UserService",
    version="1.0.0",
    source_paths={
        "schemas": "src/models",
        "logs": "logs/app.log",
        "decisions": "docs/adr"
    },
    formats={"markdown", "pdf"}
)

# Generate
docs = LivingDocs(config)
report = docs.generate()

print(f"Generated {report.sections_generated} sections")
print(f"Exported to: {', '.join(report.output_files)}")
```

### 2. Analyze Schemas

```python
from living_docs import SchemaAnalyzer
from dataclasses import dataclass

@dataclass
class User:
    id: str
    email: str
    is_active: bool = True

analyzer = SchemaAnalyzer()
info = analyzer.analyze_python_class(User)

# Extract insights
assumptions = analyzer.extract_assumptions(info)
# → ["Requires 2 mandatory fields: id, email"]

validations = analyzer.extract_validation_rules(info)
# → [{"name": "Type Mismatch: id", "description": "Must be string"}]

extensions = analyzer.extract_extension_points(info)
# → [{"name": "Optional Configuration", "description": "Configure via optional fields: is_active"}]
```

### 3. Analyze Logs

```python
from living_docs import LogAnalyzer

analyzer = LogAnalyzer(lookback_days=7)
analyzer.parse_log_file("logs/app.log")

insights = analyzer.analyze()

print(f"Total entries: {insights.total_entries}")
print(f"Error patterns: {len(insights.error_patterns)}")
print(f"Performance issues: {len(insights.performance_issues)}")

# Generate error documentation
errors = analyzer.extract_error_descriptions(insights)
# → List of failure modes with frequencies
```

### 4. Track Decisions

```python
from living_docs import DecisionTracker, DecisionStatus, DecisionImpact

tracker = DecisionTracker()

# Add decision
tracker.add_decision(
    id="ADR-001",
    title="Use PostgreSQL for primary database",
    context="Need ACID-compliant storage",
    decision="Selected PostgreSQL 14",
    consequences="Strong consistency, connection pool needed",
    status=DecisionStatus.ACCEPTED,
    impact=DecisionImpact.HIGH,
    alternatives=["MongoDB", "MySQL"]
)

# Extract insights
assumptions = tracker.extract_assumptions()
failures = tracker.extract_failure_modes()
extensions = tracker.extract_extension_points()

# Generate decision log
log = tracker.generate_decision_log()
```

## Architecture

```
living_docs/
├── __init__.py              # Package exports
├── doc_generator.py         # Core documentation generator
├── schema_analyzer.py       # Schema/type analysis
├── log_analyzer.py          # Log parsing and pattern detection
├── decision_tracker.py      # ADR tracking and analysis
├── markdown_generator.py    # Markdown export
├── notion_sync.py           # Notion integration
├── pdf_exporter.py          # PDF export
├── living_docs.py           # Main orchestrator
└── examples/
    ├── example1_basic.py    # Basic usage
    ├── example2_logs.py     # Log analysis
    └── example3_complete.py # Full system docs
```

## Core Components

### DocumentationGenerator

Orchestrates doc generation from multiple sources:

```python
from living_docs import DocumentationGenerator, GenerationConfig, SectionType

config = GenerationConfig(
    include_sections={
        SectionType.WHAT_IT_DOES,
        SectionType.WHAT_IT_ASSUMES,
        SectionType.WHAT_BREAKS_IT,
        SectionType.HOW_TO_EXTEND,
    },
    analyze_schemas=True,
    analyze_logs=True,
    analyze_decisions=True,
)

generator = DocumentationGenerator(config)
sections = generator.generate(
    component_name="PaymentService",
    version="2.0.0",
    sources={
        "schemas": schema_info,
        "logs": log_insights,
        "decisions": decision_tracker,
    }
)
```

### SchemaAnalyzer

Extracts documentation from type definitions:

- Python classes with type hints
- Dataclasses
- JSON schemas
- Enum types

**Capabilities:**
- Field types and constraints
- Required vs optional fields
- Default values
- Nested types
- Method signatures

### LogAnalyzer

Analyzes logs for patterns:

- Error frequency and patterns
- Performance issues
- Usage patterns
- Component activity

**Supports:**
- JSON logs
- Standard application logs
- Custom formats via regex

### DecisionTracker

Manages architectural decisions:

- ADR format support
- Decision history
- Impact tracking
- Alternative analysis

## Export Formats

### Markdown

```python
from living_docs import MarkdownGenerator, MarkdownConfig

config = MarkdownConfig(
    include_toc=True,
    toc_depth=3,
    emoji_support=True,
    mermaid_diagrams=True,
)

generator = MarkdownGenerator(config)
markdown = generator.generate(
    title="API Documentation",
    sections=sections,
    metadata={"version": "1.0.0"}
)

generator.save(markdown, "docs/API.md")
```

### Notion

```python
from living_docs import NotionSync, NotionConfig

config = NotionConfig(
    api_token="secret_xxx",
    parent_page_id="page_id_xxx",
    auto_publish=True,
)

sync = NotionSync(config)
pages = sync.sync_documentation(sections)

print(f"Created {len(pages)} Notion pages")
```

### PDF

```python
from living_docs import PDFExporter, PDFConfig, PDFStyle

style = PDFStyle(
    font_family="Arial",
    font_size=11,
    include_page_numbers=True,
)

config = PDFConfig(
    style=style,
    title="System Documentation",
    author="Engineering Team",
)

exporter = PDFExporter(config)
exporter.export(markdown_content, "docs/output.pdf")
```

## Configuration

### DocsConfig

```python
from living_docs import DocsConfig, UpdateTrigger

config = DocsConfig(
    component_name="OrderService",
    version="3.0.0",
    source_paths={
        "schemas": "src/models",
        "logs": "logs/orders.log",
        "decisions": "docs/adr",
    },
    output_dir="docs",
    formats={"markdown", "notion", "pdf"},
    auto_update=True,
    update_triggers={
        UpdateTrigger.SCHEMA_CHANGE,
        UpdateTrigger.LOG_ANALYSIS,
        UpdateTrigger.DECISION_UPDATE,
    }
)
```

## Real-World Use Cases

### 1. API Documentation

Generate API docs from schema definitions:

```python
# Analyze API models
schema_info = analyzer.analyze_module("api/models.py")

# Generate docs
docs = LivingDocs(config)
docs.doc_generator.generate(
    component_name="PublicAPI",
    version="1.0.0",
    sources={"schemas": schema_info}
)

# Export to Notion for team access
docs.export_notion()
```

### 2. Incident Documentation

Document errors from production logs:

```python
# Analyze recent logs
log_analyzer.parse_log_file("prod.log")
insights = log_analyzer.analyze()

# Generate failure mode docs
errors = log_analyzer.extract_error_descriptions(insights)

# Add to runbook
docs.add_custom_section(
    title="Known Issues",
    content="\n".join(f"- {e['name']}: {e['description']}" for e in errors)
)
```

### 3. Onboarding Documentation

Help new engineers understand architectural decisions:

```python
# Load ADRs
tracker.load_from_adr_directory("docs/adr")

# Generate decision log
decision_log = tracker.generate_decision_log()

# Export as PDF for onboarding pack
pdf_exporter.export(decision_log, "onboarding/decisions.pdf")
```

## Best Practices

### 1. Source Organization

```
project/
├── src/
│   └── models/          # Schemas here
├── logs/
│   └── app.log          # Logs here
├── docs/
│   ├── adr/             # Decisions here
│   └── generated/       # Output here
```

### 2. Update Frequency

- **Schemas:** After major model changes
- **Logs:** Daily or weekly
- **Decisions:** After each ADR
- **Complete regeneration:** Monthly

### 3. Version Control

```python
# Tag generated docs with version
config = DocsConfig(
    component_name="MyService",
    version=os.getenv("VERSION", "dev"),  # From CI/CD
    ...
)
```

### 4. CI/CD Integration

```yaml
# .github/workflows/docs.yml
- name: Generate Documentation
  run: |
    python -m living_docs.examples.example3_complete
    git add docs/
    git commit -m "docs: auto-update from CI"
```

## Advanced Features

### Custom Sections

```python
docs.add_custom_section(
    title="Performance Characteristics",
    content="Handles 10K requests/sec with p99 latency < 50ms",
    section_type=SectionType.ARCHITECTURE
)
```

### Pattern Detection

```python
# Custom log patterns
log_analyzer.parse_log_file("app.log", format_pattern=r'(\d{4}-\d{2}-\d{2}) (\w+) (.+)')

# Extract custom insights
patterns = log_analyzer._extract_patterns(entries, max_patterns=20)
```

### Schema Relationships

```python
# Analyze module for type relationships
schema_info = analyzer.analyze_module("models.py")

# Access relationship graph
print(schema_info.relationships)
# → {"User": ["Order", "Profile"], "Order": ["OrderItem"]}
```

## Troubleshooting

### PDF Export Not Working

```bash
# Install PDF support
pip install weasyprint

# Or alternative
pip install pdfkit
```

### Notion Sync Failing

```python
# Check API token
config = NotionConfig(api_token="secret_xxx")
sync = NotionSync(config)

if not sync._api_available:
    print("Notion API not configured correctly")
```

### Log Parsing Issues

```python
# Try custom pattern
analyzer.parse_log_file(
    "app.log",
    format_pattern=r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (\w+) (.+)'
)

# Or use JSON logs
analyzer.parse_json_logs(json_log_data)
```

## API Reference

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for complete API reference.

## Examples

See `examples/` directory:
- `example1_basic.py` - Basic documentation generation
- `example2_logs.py` - Log analysis and error docs
- `example3_complete.py` - Full system documentation

## Contributing

Contributions welcome! Areas for enhancement:
- Additional schema formats (GraphQL, Protobuf)
- More export formats (Confluence, GitHub Wiki)
- Advanced pattern detection (ML-based)
- Real-time log streaming
- Diagram generation (architecture, flow)

## License

MIT License - see LICENSE file

## What's Next?

- [ ] Real-time log streaming support
- [ ] ML-based pattern detection
- [ ] Confluence export
- [ ] GraphQL schema support
- [ ] Architecture diagram generation
- [ ] Interactive documentation UI

---

**Generated by Living Docs Framework v1.0.0**  
*Documentation that stays fresh automatically* 🌱

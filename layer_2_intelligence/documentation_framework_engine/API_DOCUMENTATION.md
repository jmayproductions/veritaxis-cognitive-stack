# API Documentation - Documentation Framework

## Package Initialization

```python
from documentation_framework import (
    # Core modules
    SchemaParser, DataModel, Field, FieldType, Constraint,
    LogAnalyzer, LogEntry, LogLevel, LogPattern, Anomaly, AnomalyDetector,
    DecisionTracker, Decision, DecisionStatus, Assumption, ImpactArea,
    LiveDocumentationEngine, SystemDocumentation, DocumentationSection,
    MarkdownGenerator, MarkdownFormatter,
    NotionSyncer, NotionConfig,
    PDFExporter, PDFConfig
)
```

---

## Schema Parser Module

### SchemaParser

Main class for parsing schema files.

#### Constructor

```python
parser = SchemaParser(
    schema_dir: str = "./schemas/",
    strict_validation: bool = False,
    include_examples: bool = False
)
```

**Parameters:**
- `schema_dir` (str): Directory containing JSON schema files
- `strict_validation` (bool): Enforce strict schema validation
- `include_examples` (bool): Include field examples in documentation

#### Methods

##### `parse_file(filepath: str) -> DataModel`

Parse a single schema file.

```python
model = parser.parse_file("schemas/user.json")
# Returns: DataModel(name="User", fields=[...], ...)
```

**Returns:** `DataModel` instance

**Raises:** 
- `FileNotFoundError` if file doesn't exist
- `JSONDecodeError` if JSON is malformed

##### `parse_all() -> List[DataModel]`

Parse all schemas in directory.

```python
models = parser.parse_all()
# Returns: [DataModel(...), DataModel(...), ...]
```

**Returns:** List of `DataModel` instances

##### `validate_schema(model: DataModel) -> Dict[str, Any]`

Validate schema for consistency.

```python
issues = parser.validate_schema(model)
# Returns: {"valid": True, "issues": []}
```

**Returns:** Validation report dictionary

##### `get_model_relationships() -> Dict[str, List[str]]`

Get relationships between models.

```python
relationships = parser.get_model_relationships()
# Returns: {"User": ["Address", "Order"], ...}
```

**Returns:** Dictionary of model relationships

---

### DataModel

Represents a parsed data model.

#### Constructor

```python
model = DataModel(
    name: str,
    description: str = "",
    version: str = "1.0.0",
    fields: List[Field] = None,
    relationships: List[str] = None,
    examples: Dict[str, Any] = None
)
```

**Parameters:**
- `name` (str): Model name
- `description` (str): Model description
- `version` (str): Model version
- `fields` (List[Field]): List of fields
- `relationships` (List[str]): Related model names
- `examples` (Dict): Example instances

#### Methods

##### `to_dict() -> Dict[str, Any]`

Convert to dictionary.

```python
data = model.to_dict()
# Returns: {"name": "User", "fields": [...], ...}
```

**Returns:** Dictionary representation

##### `to_json(filepath: str) -> None`

Save to JSON file.

```python
model.to_json("schemas/user.json")
```

---

### Field

Represents a single field in a data model.

#### Constructor

```python
field = Field(
    name: str,
    field_type: FieldType,
    description: str = "",
    required: bool = False,
    constraints: List[Constraint] = None,
    relationships: List[str] = None
)
```

**Parameters:**
- `name` (str): Field name
- `field_type` (FieldType): Field type enum
- `description` (str): Field description
- `required` (bool): Whether field is required
- `constraints` (List[Constraint]): Field constraints
- `relationships` (List[str]): Related models

---

### FieldType Enum

Supported field types:

```python
class FieldType(str, Enum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    OBJECT = "object"
    ARRAY = "array"
    DATE = "date"
    DATETIME = "datetime"
    UUID = "uuid"
    EMAIL = "email"
    URL = "url"
    ENUM = "enum"
    REFERENCE = "reference"
```

---

### Constraint

Field-level constraint.

#### Constructor

```python
constraint = Constraint(
    constraint_type: str,
    value: Any,
    description: str = ""
)
```

**Parameters:**
- `constraint_type` (str): Type of constraint (min, max, pattern, enum, length)
- `value` (Any): Constraint value
- `description` (str): Description of constraint

---

## Log Analyzer Module

### LogAnalyzer

Main class for analyzing log files.

#### Constructor

```python
analyzer = LogAnalyzer(
    log_dir: str = "./logs/",
    pattern_detection: bool = True,
    anomaly_detection: bool = True
)
```

**Parameters:**
- `log_dir` (str): Directory containing log files
- `pattern_detection` (bool): Enable pattern detection
- `anomaly_detection` (bool): Enable anomaly detection

#### Methods

##### `analyze_file(filepath: str) -> List[LogEntry]`

Analyze single log file.

```python
entries = analyzer.analyze_file("logs/app.log")
# Returns: [LogEntry(...), LogEntry(...), ...]
```

**Returns:** List of `LogEntry` instances

##### `analyze_all() -> Dict[str, List[LogEntry]]`

Analyze all logs in directory.

```python
all_logs = analyzer.analyze_all()
# Returns: {"app.log": [...], "error.log": [...]}
```

**Returns:** Dictionary mapping filenames to entries

##### `get_patterns() -> List[LogPattern]`

Get detected patterns.

```python
patterns = analyzer.get_patterns()
for pattern in patterns:
    print(f"{pattern.pattern_name}: {pattern.frequency} times")
```

**Returns:** List of `LogPattern` instances

##### `get_anomalies() -> List[Anomaly]`

Get detected anomalies.

```python
anomalies = analyzer.get_anomalies()
for anomaly in anomalies:
    print(f"{anomaly.anomaly_type}: {anomaly.description}")
```

**Returns:** List of `Anomaly` instances

##### `get_error_summary() -> Dict[str, int]`

Get error code counts.

```python
summary = analyzer.get_error_summary()
# Returns: {"DB_001": 5, "AUTH_002": 3, ...}
```

**Returns:** Dictionary of error codes and counts

##### `get_failure_modes() -> List[Dict[str, Any]]`

Get identified failure modes.

```python
failures = analyzer.get_failure_modes()
for failure in failures:
    print(f"{failure['component']}: {failure['description']}")
```

**Returns:** List of failure mode descriptions

---

### LogEntry

Single log entry.

#### Constructor

```python
entry = LogEntry(
    timestamp: str,
    level: LogLevel,
    message: str,
    component: str = "unknown",
    error_code: str = None,
    context: Dict[str, Any] = None
)
```

---

### LogLevel Enum

```python
class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
```

---

### LogPattern

Detected log pattern.

#### Constructor

```python
pattern = LogPattern(
    pattern_name: str,
    regex: str,
    frequency: int,
    severity: str,
    examples: List[str] = None
)
```

---

### Anomaly

Detected anomaly in logs.

#### Constructor

```python
anomaly = Anomaly(
    anomaly_type: str,
    description: str,
    component: str,
    severity: str,
    related_logs: List[LogEntry] = None
)
```

---

## Decision Tracker Module

### DecisionTracker

Main class for tracking decisions.

#### Constructor

```python
tracker = DecisionTracker(
    decisions_file: str = "./decisions.json"
)
```

**Parameters:**
- `decisions_file` (str): Path to decisions JSON file

#### Methods

##### `add_decision(decision: Decision) -> None`

Add a decision.

```python
tracker.add_decision(decision)
```

##### `get_decision(decision_id: str) -> Decision`

Get specific decision.

```python
decision = tracker.get_decision("ADR-001")
```

**Returns:** `Decision` instance

##### `get_all_decisions() -> List[Decision]`

Get all decisions.

```python
decisions = tracker.get_all_decisions()
```

**Returns:** List of `Decision` instances

##### `get_decisions_by_status(status: DecisionStatus) -> List[Decision]`

Get decisions by status.

```python
accepted = tracker.get_decisions_by_status(DecisionStatus.ACCEPTED)
```

**Returns:** Filtered list of `Decision` instances

##### `get_active_decisions() -> List[Decision]`

Get active (not superseded) decisions.

```python
active = tracker.get_active_decisions()
```

**Returns:** List of active `Decision` instances

##### `get_decision_chain(decision_id: str) -> List[Decision]`

Get decision superseding chain.

```python
chain = tracker.get_decision_chain("ADR-001")
# Returns: [ADR-001, ADR-002, ADR-003] if chain exists
```

**Returns:** List showing superseding chain

##### `verify_assumption(decision_id: str, assumption_name: str) -> bool`

Mark assumption as verified.

```python
tracker.verify_assumption("ADR-001", "Python 3.8+ available")
```

**Returns:** True if verified

##### `get_unverified_assumptions() -> List[Assumption]`

Get all unverified assumptions.

```python
unverified = tracker.get_unverified_assumptions()
```

**Returns:** List of unverified `Assumption` instances

##### `get_risk_analysis() -> Dict[str, Any]`

Analyze risks across decisions.

```python
risks = tracker.get_risk_analysis()
# Returns: {"high_risk": [...], "assumptions": [...], ...}
```

**Returns:** Risk analysis report

##### `save(filepath: str = None) -> None`

Save decisions to JSON.

```python
tracker.save("decisions.json")
```

##### `load(filepath: str) -> None`

Load decisions from JSON.

```python
tracker.load("decisions.json")
```

---

### Decision

Represents an architectural decision (ADR).

#### Constructor

```python
decision = Decision(
    id: str,
    title: str,
    status: DecisionStatus,
    date: str,
    context: str,
    decision: str,
    rationale: str,
    consequences: List[str] = None,
    alternatives: List[str] = None,
    assumptions: List[Assumption] = None,
    impacted_areas: List[ImpactArea] = None,
    owner: str = None
)
```

**Parameters:**
- `id` (str): Decision ID (e.g., "ADR-001")
- `title` (str): Decision title
- `status` (DecisionStatus): Current status
- `date` (str): Decision date (YYYY-MM-DD)
- `context` (str): Problem context
- `decision` (str): Decision statement
- `rationale` (str): Why this decision
- `consequences` (List[str]): Expected consequences
- `alternatives` (List[str]): Considered alternatives
- `assumptions` (List[Assumption]): Required assumptions
- `impacted_areas` (List[ImpactArea]): Impact areas
- `owner` (str): Decision owner

---

### DecisionStatus Enum

```python
class DecisionStatus(str, Enum):
    PROPOSED = "PROPOSED"
    ACCEPTED = "ACCEPTED"
    IMPLEMENTED = "IMPLEMENTED"
    SUPERSEDED = "SUPERSEDED"
    REJECTED = "REJECTED"
```

---

### ImpactArea Enum

```python
class ImpactArea(str, Enum):
    ARCHITECTURE = "architecture"
    PERFORMANCE = "performance"
    SCALABILITY = "scalability"
    SECURITY = "security"
    MAINTAINABILITY = "maintainability"
    COST = "cost"
    TEAM = "team"
```

---

### Assumption

System assumption required by decision.

#### Constructor

```python
assumption = Assumption(
    name: str,
    description: str,
    validation_method: str,
    verified: bool = False,
    risk_if_false: str = None
)
```

**Parameters:**
- `name` (str): Assumption name
- `description` (str): What is assumed
- `validation_method` (str): How to validate
- `verified` (bool): Whether verified
- `risk_if_false` (str): Risk if false

---

## Documentation Generator Module

### LiveDocumentationEngine

Main orchestration engine.

#### Constructor

```python
engine = LiveDocumentationEngine(
    schema_dir: str = "./schemas/",
    log_dir: str = "./logs/",
    decisions_file: str = "./decisions.json",
    auto_update: bool = False,
    cache_enabled: bool = True
)
```

#### Methods

##### `generate(title: str = "System Documentation") -> SystemDocumentation`

Generate complete documentation.

```python
docs = engine.generate(title="My System")
```

**Returns:** `SystemDocumentation` instance

##### `get_documentation() -> SystemDocumentation`

Get last generated documentation.

```python
docs = engine.get_documentation()
```

##### `get_section(section_title: str) -> DocumentationSection`

Get specific section.

```python
overview = engine.get_section("System Overview")
```

##### `export_markdown(output_dir: str = "./") -> str`

Export to Markdown.

```python
engine.export_markdown("./docs/")
# Returns path to generated file
```

##### `export_pdf(output_file: str) -> str`

Export to PDF.

```python
engine.export_pdf("./system.pdf")
# Returns path to generated file
```

##### `sync_notion(api_token: str, page_id: str) -> bool`

Sync to Notion.

```python
success = engine.sync_notion(
    api_token="your_token",
    page_id="page_123"
)
```

---

### SystemDocumentation

Complete documentation package.

#### Constructor

```python
docs = SystemDocumentation(
    title: str,
    sections: List[DocumentationSection],
    metadata: Dict[str, Any] = None
)
```

---

### DocumentationSection

Single documentation section.

#### Constructor

```python
section = DocumentationSection(
    title: str,
    content: str,
    subsections: List['DocumentationSection'] = None
)
```

---

## Markdown Generator Module

### MarkdownGenerator

Convert documentation to markdown.

#### Constructor

```python
generator = MarkdownGenerator(
    include_toc: bool = True,
    include_metadata: bool = True
)
```

#### Methods

##### `generate(documentation: SystemDocumentation) -> str`

Generate complete markdown.

```python
markdown = generator.generate(docs)
```

**Returns:** Complete markdown string

##### `generate_section(section: DocumentationSection, level: int = 1) -> str`

Generate section markdown.

```python
section_md = generator.generate_section(section, level=2)
```

##### `generate_data_models_table(models: List[DataModel]) -> str`

Generate models table.

```python
table = generator.generate_data_models_table(models)
```

##### `generate_decisions_table(decisions: List[Decision]) -> str`

Generate decisions table.

```python
table = generator.generate_decisions_table(decisions)
```

---

### MarkdownFormatter

Utility formatting methods.

```python
# Headings
MarkdownFormatter.heading("Title", level=1)  # # Title
MarkdownFormatter.heading("Subtitle", level=2)  # ## Subtitle

# Text formatting
MarkdownFormatter.bold("text")  # **text**
MarkdownFormatter.italic("text")  # *text*
MarkdownFormatter.inline_code("code")  # `code`
MarkdownFormatter.code_block("code", language="python")

# Lists
MarkdownFormatter.bullet_list(["item1", "item2"])

# Tables
MarkdownFormatter.table(
    headers=["Column 1", "Column 2"],
    rows=[["value1", "value2"]]
)

# Links
MarkdownFormatter.link("text", "url")
```

---

## Notion Sync Module

### NotionSyncer

Cloud sync to Notion.

#### Constructor

```python
syncer = NotionSyncer(
    api_token: str,
    workspace_name: str = "Default"
)
```

#### Methods

##### `sync(documentation: SystemDocumentation, page_id: str) -> bool`

Sync documentation to Notion page.

```python
success = syncer.sync(docs, page_id="page_123")
```

**Returns:** True if successful

##### `create_page(title: str, parent_id: str = None) -> str`

Create new Notion page.

```python
page_id = syncer.create_page("New Section")
```

**Returns:** Created page ID

##### `update_section(page_id: str, section: DocumentationSection) -> bool`

Update Notion page section.

```python
success = syncer.update_section(page_id, section)
```

**Returns:** True if successful

##### `enable_auto_sync(documentation: SystemDocumentation, page_id: str, update_interval_minutes: int = 60)`

Enable automatic syncing.

```python
syncer.enable_auto_sync(docs, page_id="page_123", update_interval_minutes=30)
```

##### `get_sync_status() -> Dict[str, Any]`

Get sync status.

```python
status = syncer.get_sync_status()
```

##### `get_sync_history() -> List[Dict[str, Any]]`

Get sync history.

```python
history = syncer.get_sync_history()
```

---

### NotionConfig

Configuration for Notion sync.

#### Constructor

```python
config = NotionConfig(
    api_token: str,
    page_id: str,
    workspace_name: str = "Default",
    auto_update: bool = False,
    update_interval_minutes: int = 60
)
```

---

## PDF Exporter Module

### PDFExporter

Export to PDF.

#### Constructor

```python
exporter = PDFExporter()
```

#### Methods

##### `export(documentation: SystemDocumentation, output_file: str, config: PDFConfig = None) -> str`

Export documentation to PDF.

```python
exporter.export(docs, "output.pdf")
```

**Returns:** Path to generated PDF

##### `export_with_template(documentation: SystemDocumentation, template: str, output_file: str) -> str`

Export with custom template.

```python
exporter.export_with_template(docs, "custom.html", "output.pdf")
```

##### `estimate_page_count(documentation: SystemDocumentation) -> int`

Estimate page count.

```python
pages = exporter.estimate_page_count(docs)
```

**Returns:** Estimated page count

##### `get_export_history() -> List[Dict[str, Any]]`

Get export history.

```python
history = exporter.get_export_history()
```

---

### PDFConfig

Configuration for PDF export.

#### Constructor

```python
config = PDFConfig(
    font_name: str = "Arial",
    font_size: int = 11,
    page_size: str = "A4",
    theme: str = "professional",
    include_toc: bool = True,
    include_metadata: bool = True
)
```

**Parameters:**
- `font_name` (str): Font name
- `font_size` (int): Font size in points
- `page_size` (str): "A4", "Letter", "Legal"
- `theme` (str): Color theme
- `include_toc` (bool): Include table of contents
- `include_metadata` (bool): Include metadata

---

## Complete Usage Example

```python
from documentation_framework import (
    LiveDocumentationEngine, MarkdownGenerator, PDFExporter, NotionSyncer
)

# Initialize
engine = LiveDocumentationEngine(
    schema_dir="./schemas/",
    log_dir="./logs/",
    decisions_file="./decisions.json"
)

# Generate
print("[*] Generating documentation...")
docs = engine.generate(title="My System")

# Export to Markdown
print("[*] Exporting to Markdown...")
generator = MarkdownGenerator()
markdown = generator.generate(docs)
with open("README.md", "w") as f:
    f.write(markdown)

# Export to PDF
print("[*] Exporting to PDF...")
exporter = PDFExporter()
exporter.export(docs, "system.pdf")

# Sync to Notion
print("[*] Syncing to Notion...")
syncer = NotionSyncer(api_token="your_token")
syncer.sync(docs, page_id="your_page_id")

print("[✓] Documentation generated in all formats!")
```

---

**Version:** 1.0.0  
**Status:** Complete

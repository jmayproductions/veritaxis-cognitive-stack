# Meta Framework - API Reference

Complete API documentation for the Meta Framework.

## Core Classes

### SystemAuditor

Main auditor class for performing system readiness assessments.

```python
class SystemAuditor:
    def __init__(self, config: AuditConfig)
    def audit_system(self, project_path: str) -> AuditReport
```

**Methods:**

- `audit_system(project_path: str) -> AuditReport`
  - Performs complete system audit
  - Returns comprehensive AuditReport
  - Raises ValueError if project path doesn't exist

**Example:**
```python
auditor = SystemAuditor(AuditConfig.default())
report = auditor.audit_system("/path/to/project")
```

---

### AuditConfig

Configuration for audit behavior and thresholds.

```python
class AuditConfig:
    project_root: Optional[Path]
    output_dir: Optional[Path]
    category_weights: CategoryWeight
    scoring_thresholds: ScoringThresholds
    audit_rules: AuditRules
    report_config: ReportConfig
    stop_on_critical: bool = False
    parallel_execution: bool = True
    max_workers: int = 4
    verbose: bool = False
```

**Class Methods:**
- `default() -> AuditConfig` - Balanced configuration
- `strict() -> AuditConfig` - Enterprise-grade standards
- `lenient() -> AuditConfig` - Early-stage project standards

**Example:**
```python
config = AuditConfig.strict()
config.verbose = True
config.report_config.honesty_level = "brutal"
```

---

### AuditReport

Complete audit report with scores and findings.

```python
@dataclass
class AuditReport:
    project_name: str
    project_path: str
    audit_timestamp: datetime
    overall_score: int
    overall_level: ReadinessLevel
    category_scores: Dict[AuditCategory, AuditScore]
    next_steps: List[NextStep]
    executive_summary: str
    honest_assessment: str
    scaling_recommendation: str
    metadata: Dict[str, Any]
```

**Properties:**
- `critical_findings: List[Finding]` - All critical issues
- `warning_findings: List[Finding]` - All warnings
- `is_production_ready: bool` - Whether system can go to production
- `is_scale_ready: bool` - Whether system is ready to scale

**Methods:**
- `get_priority_actions(top_n: int) -> List[NextStep]` - Get top N actions
- `to_dict() -> Dict[str, Any]` - Convert to dictionary

---

### ReportExporter

Export reports in various formats.

```python
class ReportExporter:
    def __init__(self, report: AuditReport)
    def to_markdown(self, include_details: bool = True) -> str
    def to_html() -> str
    def to_json() -> str
    def to_summary() -> str
    def save_to_file(output_path: Path, format: str) -> Path
```

**Example:**
```python
exporter = ReportExporter(report)
markdown = exporter.to_markdown()
path = exporter.save_to_file(Path("./reports"), "html")
```

---

## Enums

### ReadinessLevel

System readiness levels.

```python
class ReadinessLevel(Enum):
    RED = "red"       # Not ready
    YELLOW = "yellow" # Ready with caution
    GREEN = "green"   # Production ready
```

**Properties:**
- `emoji: str` - Emoji representation (🔴/🟡/🟢)
- `label: str` - Human-readable label

---

### AuditCategory

Audit categories.

```python
class AuditCategory(Enum):
    ARCHITECTURE = "architecture"
    FAILURE_HANDLING = "failure_handling"
    EXTENDABILITY = "extendability"
    RISK_EXPOSURE = "risk_exposure"
```

**Properties:**
- `display_name: str` - Formatted display name

---

## Configuration Classes

### CategoryWeight

Weights for each audit category (must sum to 1.0).

```python
@dataclass
class CategoryWeight:
    architecture: float = 0.30
    failure_handling: float = 0.30
    extendability: float = 0.20
    risk_exposure: float = 0.20
```

---

### ScoringThresholds

Thresholds for scoring various aspects.

```python
@dataclass
class ScoringThresholds:
    # Architecture
    min_documentation_coverage: float = 0.70
    max_cyclomatic_complexity: int = 15
    max_function_length: int = 100
    
    # Failure handling
    min_error_handling_coverage: float = 0.80
    required_retry_mechanisms: bool = True
    required_circuit_breakers: bool = True
    
    # Extendability
    min_modularity_score: float = 0.70
    required_interfaces: bool = True
    
    # Risk
    max_security_vulnerabilities: int = 0
    min_test_coverage: float = 0.80
    required_input_validation: bool = True
```

---

### AuditRules

Rules for what to audit.

```python
@dataclass
class AuditRules:
    include_patterns: List[str]
    exclude_patterns: List[str]
    check_imports: bool = True
    check_circular_dependencies: bool = True
    check_exception_handling: bool = True
    check_security_patterns: bool = True
    # ... more checks
```

---

### ReportConfig

Configuration for report generation.

```python
@dataclass
class ReportConfig:
    include_code_snippets: bool = True
    max_snippet_lines: int = 10
    format: str = "markdown"
    honest_mode: bool = True
    honesty_level: str = "direct"  # gentle, direct, brutal
    include_encouragement: bool = True
```

---

## Data Classes

### Finding

A single audit finding.

```python
@dataclass
class Finding:
    category: AuditCategory
    severity: ReadinessLevel
    title: str
    description: str
    impact: str
    recommendation: str
    code_location: Optional[str] = None
    evidence: List[str] = field(default_factory=list)
```

---

### AuditScore

Score for a specific category.

```python
@dataclass
class AuditScore:
    category: AuditCategory
    score: int  # 0-100
    level: ReadinessLevel
    findings: List[Finding]
    strengths: List[str]
    weaknesses: List[str]
```

**Properties:**
- `percentage: float` - Score as percentage

---

### NextStep

Concrete next step recommendation.

```python
@dataclass
class NextStep:
    priority: int  # 1 (highest) to 5 (lowest)
    category: AuditCategory
    title: str
    description: str
    effort: str  # Low, Medium, High
    impact: str  # Low, Medium, High
    dependencies: List[str] = field(default_factory=list)
```

---

## CLI Commands

### audit

Run comprehensive system audit.

```bash
python -m meta_framework audit <project_path> [options]

Options:
  -o, --output DIR          Output directory for reports
  -f, --format FORMAT       Report format (markdown, html, json)
  --strict                  Use strict thresholds
  --lenient                 Use lenient thresholds
  --fail-on-red            Exit with error if status is RED
  -v, --verbose            Verbose output
  -q, --quiet              Minimal output
```

---

### check

Quick readiness check.

```bash
python -m meta_framework check <project_path>
```

Returns exit code 0 if production ready, 1 otherwise.

---

## Usage Patterns

### Basic Audit

```python
from meta_framework import SystemAuditor, AuditConfig

config = AuditConfig.default()
auditor = SystemAuditor(config)
report = auditor.audit_system(".")

print(f"Score: {report.overall_score}/100")
```

---

### Custom Configuration

```python
config = AuditConfig.default()
config.category_weights.risk_exposure = 0.40
config.scoring_thresholds.min_test_coverage = 0.90
config.report_config.honesty_level = "brutal"

auditor = SystemAuditor(config)
report = auditor.audit_system(".")
```

---

### Export Reports

```python
from meta_framework import ReportExporter

exporter = ReportExporter(report)

# Save in multiple formats
exporter.save_to_file(Path("./reports"), "markdown")
exporter.save_to_file(Path("./reports"), "html")
exporter.save_to_file(Path("./reports"), "json")

# Get content as string
markdown = exporter.to_markdown()
html = exporter.to_html()
json_str = exporter.to_json()
```

---

### CI/CD Integration

```python
auditor = SystemAuditor(AuditConfig.default())
report = auditor.audit_system(".")

if not report.is_production_ready:
    print("CRITICAL ISSUES:")
    for finding in report.critical_findings:
        print(f"  - {finding.title}")
    exit(1)
```

---

## Extension Points

### Custom Auditor

```python
from meta_framework import SystemAuditor, AuditScore

class MyCustomAuditor(SystemAuditor):
    def _audit_custom_category(self) -> AuditScore:
        # Your custom audit logic
        findings = []
        # ... analyze code
        return AuditScore(
            category=AuditCategory.CUSTOM,
            score=85,
            findings=findings
        )
```

---

## Type Hints

All classes and functions are fully typed. Use type checkers like mypy:

```bash
mypy your_code.py
```

---

## Error Handling

All methods can raise:
- `ValueError` - Invalid configuration or paths
- `IOError` - File system errors
- `Exception` - Unexpected errors during analysis

Always wrap in try-except for production use:

```python
try:
    report = auditor.audit_system(project_path)
except ValueError as e:
    print(f"Invalid project: {e}")
except Exception as e:
    print(f"Audit failed: {e}")
```

---

For more examples, see [example.py](example.py) and [QUICK_START.md](QUICK_START.md).

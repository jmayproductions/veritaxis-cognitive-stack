# Meta Framework - System Readiness Audit

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-green)

> **The brutally honest framework that positions you as the adult in the room.**

A comprehensive system readiness audit framework that scores your architecture, failure handling, extendability, and risk exposure. Outputs actionable red/yellow/green reports with concrete next steps.

## 🎯 What It Does

The Meta Framework audits your systems across four critical dimensions:

1. **🏗️ Architecture Clarity** - Is your code organized, documented, and maintainable?
2. **🛡️ Failure Handling** - Can your system handle errors gracefully?
3. **🔧 Extendability** - Is your system flexible and easy to modify?
4. **⚠️ Risk Exposure** - Are there security vulnerabilities or operational risks?

### Output

- **Red/Yellow/Green scoring** for each category
- **Honest assessment** - "You're not ready to scale yet" level honesty
- **Concrete next steps** - Prioritized, actionable recommendations
- **Executive summary** - What leadership needs to know

## 🚀 Quick Start

### Installation

```bash
pip install meta-framework
```

Or from source:

```bash
cd meta_framework
pip install -e .
```

### Basic Usage

```bash
# Audit a project
python -m meta_framework audit /path/to/project

# Quick check (for CI/CD)
python -m meta_framework check /path/to/project

# Strict mode (enterprise standards)
python -m meta_framework audit /path/to/project --strict

# Generate HTML report
python -m meta_framework audit /path/to/project --format html --output ./reports
```

## 📊 Example Output

```
==============================================================
AUDIT COMPLETE: 🟡 72/100
==============================================================

📊 Category Breakdown:
  🟢 Architecture: 85/100
  🟡 Failure Handling: 68/100
  🟡 Extendability: 70/100
  🔴 Risk Exposure: 55/100

🔍 Findings:
  - Critical Issues: 2
  - Warnings: 5

✅ Readiness:
  - Production Ready: Yes
  - Scale Ready: No

💬 The Honest Assessment:
  You're in the danger zone. You CAN go live, but you WILL have incidents. 
  The question is: can you handle them when they happen? Fix the red items 
  first, then ship with monitoring on high alert.

🎯 Top 3 Next Steps:
  1. Hardcoded Secrets Detected
     Move all secrets to environment variables or secret manager
     Effort: Medium | Impact: High

  2. No Input Validation
     Implement input validation for all external data
     Effort: High | Impact: High

  3. No Circuit Breakers
     Implement circuit breakers for external service calls
     Effort: Medium | Impact: Medium
```

## 💻 Programmatic Usage

```python
from meta_framework import SystemAuditor, AuditConfig

# Create configuration
config = AuditConfig.default()

# Run audit
auditor = SystemAuditor(config)
report = auditor.audit_system("/path/to/project")

# Check readiness
if report.is_production_ready:
    print("Ready to deploy!")
else:
    print("Not ready yet. Critical issues:")
    for finding in report.critical_findings:
        print(f"  - {finding.title}")

# Generate report
from meta_framework import ReportExporter
exporter = ReportExporter(report)
exporter.save_to_file("./reports", "markdown")
```

## 🔧 Configuration

### Strictness Levels

```python
# Default - balanced thresholds
config = AuditConfig.default()

# Strict - enterprise-grade standards
config = AuditConfig.strict()

# Lenient - for early-stage projects
config = AuditConfig.lenient()
```

### Custom Configuration

```python
config = AuditConfig.default()

# Adjust category weights
config.category_weights.risk_exposure = 0.40
config.category_weights.architecture = 0.25

# Adjust thresholds
config.scoring_thresholds.min_test_coverage = 0.90
config.scoring_thresholds.required_circuit_breakers = True

# Set honesty level
config.report_config.honesty_level = "brutal"  # gentle, direct, brutal
```

## 📋 What Gets Audited

### Architecture Clarity (30% weight)
- Documentation coverage
- Code complexity (cyclomatic complexity)
- Circular dependencies
- Modularity and organization
- Code duplication

### Failure Handling (30% weight)
- Error handling coverage
- Retry mechanisms
- Circuit breakers
- Logging infrastructure
- Graceful degradation patterns
- Resource cleanup

### Extendability (20% weight)
- Interface/protocol definitions
- Configuration management
- Dependency injection
- Plugin/extension systems
- API versioning

### Risk Exposure (20% weight)
- Hardcoded secrets
- Input validation
- Authentication/authorization
- Rate limiting
- SQL injection risks
- Security patterns

## 🎨 Report Formats

### Markdown
```bash
python -m meta_framework audit . --format markdown
```

### HTML (with styling)
```bash
python -m meta_framework audit . --format html
```

### JSON (for automation)
```bash
python -m meta_framework audit . --format json
```

## 🔄 CI/CD Integration

### GitHub Actions

```yaml
- name: System Readiness Audit
  run: |
    pip install meta-framework
    python -m meta_framework audit . --fail-on-red
```

### GitLab CI

```yaml
audit:
  script:
    - pip install meta-framework
    - python -m meta_framework audit . --format json --output ./reports
  artifacts:
    reports:
      paths:
        - reports/
```

## 📈 Use Cases

### Pre-Deployment Checks
```bash
# Fail build if not production ready
python -m meta_framework audit . --fail-on-red
```

### Architecture Reviews
```bash
# Generate comprehensive report for review
python -m meta_framework audit . --strict --format html
```

### Team Dashboards
```python
from meta_framework import SystemAuditor, DashboardGenerator

# Audit multiple projects
reports = []
for project in ["service-a", "service-b", "service-c"]:
    auditor = SystemAuditor(AuditConfig.default())
    reports.append(auditor.audit_system(project))

# Generate dashboard
dashboard = DashboardGenerator.generate_team_dashboard(reports)
print(dashboard)
```

### Continuous Monitoring
```bash
# Daily audit, save to timestamped reports
python -m meta_framework audit . --output ./daily_audits
```

## 🎯 The "Adult in the Room" Philosophy

This framework doesn't sugarcoat. It tells you:

- **🟢 Green (80-100)**: "You've done the work. Ship it."
- **🟡 Yellow (60-79)**: "You CAN go live, but you WILL have incidents."
- **🔴 Red (0-59)**: "Let's be real: you're not ready. Fix the foundation first."

No corporate speak. No false reassurance. Just honest assessment and concrete action items.

## 📚 Advanced Features

### Custom Auditors

Extend the framework with your own audit logic:

```python
from meta_framework import SystemAuditor

class CustomAuditor(SystemAuditor):
    def _audit_custom_category(self) -> AuditScore:
        # Your custom audit logic
        pass
```

### Multi-Project Audits

```python
projects = ["service-a", "service-b", "service-c"]
reports = [auditor.audit_system(p) for p in projects]

# Find worst offenders
worst = sorted(reports, key=lambda r: r.overall_score)[0]
print(f"Needs most work: {worst.project_name}")
```

### Progress Tracking

```bash
# Baseline audit
python -m meta_framework audit . --output ./baseline

# After improvements
python -m meta_framework audit . --output ./current

# Compare (future feature)
python -m meta_framework compare baseline/report.json current/report.json
```

## 🤝 Contributing

Contributions welcome! This framework is designed to be extended.

Areas for contribution:
- Additional audit rules
- Language-specific analyzers (currently Python-focused)
- Report formats (PDF, Slack, email)
- Integration plugins (Jira, PagerDuty, etc.)

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

Inspired by:
- The failure-first architecture philosophy
- Production engineering best practices
- Years of 3am production incidents

---

**Remember:** A good audit isn't about making you feel good. It's about making your system better.

For more bolt-on frameworks, check out the [frameworks repository](../).

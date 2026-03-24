# Meta Framework - Quick Start Guide

Get your first system audit running in 5 minutes.

## Installation

```bash
cd meta_framework
pip install -e .
```

## Your First Audit

### 1. Basic Audit
```bash
python -m meta_framework audit /path/to/your/project
```

This will:
- Analyze your codebase
- Score architecture, failure handling, extendability, and risk
- Give you an honest assessment
- Provide concrete next steps

### 2. Programmatic Usage

Create a file `audit_my_system.py`:

```python
from meta_framework import SystemAuditor, AuditConfig, ReportExporter

# Configure
config = AuditConfig.default()
config.verbose = True

# Audit
auditor = SystemAuditor(config)
report = auditor.audit_system(".")

# Results
print(f"Score: {report.overall_score}/100 {report.overall_level.emoji}")
print(f"\nHonest Assessment:")
print(report.honest_assessment)

# Save report
exporter = ReportExporter(report)
exporter.save_to_file("./reports", "markdown")
```

Run it:
```bash
python audit_my_system.py
```

### 3. CI/CD Integration

Add to your GitHub Actions:

```yaml
# .github/workflows/audit.yml
name: System Readiness Audit

on: [push, pull_request]

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      
      - name: Install Meta Framework
        run: pip install meta-framework
      
      - name: Run Audit
        run: python -m meta_framework audit . --fail-on-red
      
      - name: Upload Report
        uses: actions/upload-artifact@v2
        with:
          name: audit-report
          path: audit_report_*.md
```

## Understanding the Output

### Scoring
- **🟢 Green (80-100)**: Production ready, can scale
- **🟡 Yellow (60-79)**: Can deploy with caution
- **🔴 Red (0-59)**: Not ready, fix critical issues first

### Categories

1. **Architecture** (30%) - Code organization, documentation, complexity
2. **Failure Handling** (30%) - Error handling, retries, circuit breakers
3. **Extendability** (20%) - Interfaces, config, flexibility
4. **Risk Exposure** (20%) - Security, validation, secrets

### Example Output

```
🟡 Overall Score: 72/100

📊 Category Breakdown:
  🟢 Architecture: 85/100
  🟡 Failure Handling: 68/100
  🔴 Risk Exposure: 55/100

💬 The Honest Assessment:
  You're in the danger zone. You CAN go live, but you WILL 
  have incidents. Fix the red items first.

🎯 Top 3 Next Steps:
  1. Move hardcoded secrets to environment variables
  2. Add input validation for external data
  3. Implement circuit breakers for external calls
```

## Configuration Options

### Strictness Levels

```bash
# Default (balanced)
python -m meta_framework audit .

# Strict (enterprise)
python -m meta_framework audit . --strict

# Lenient (early-stage)
python -m meta_framework audit . --lenient
```

### Output Formats

```bash
# Markdown (default)
python -m meta_framework audit . --format markdown

# HTML (styled)
python -m meta_framework audit . --format html

# JSON (for automation)
python -m meta_framework audit . --format json
```

### Custom Configuration

```python
config = AuditConfig.default()

# Prioritize security
config.category_weights.risk_exposure = 0.40

# Higher test coverage requirement
config.scoring_thresholds.min_test_coverage = 0.90

# Brutal honesty mode
config.report_config.honesty_level = "brutal"

auditor = SystemAuditor(config)
report = auditor.audit_system(".")
```

## Common Workflows

### Pre-Deployment Check
```bash
# Gate deployments on readiness
python -m meta_framework audit . --fail-on-red
if [ $? -eq 0 ]; then
    echo "✅ Ready to deploy"
    ./deploy.sh
else
    echo "❌ Fix issues before deploying"
    exit 1
fi
```

### Weekly Team Review
```bash
# Generate HTML report for team review
python -m meta_framework audit . --strict \
  --format html \
  --output ./weekly_reports
```

### Quick Health Check
```bash
# Just show the summary
python -m meta_framework check .
```

## Next Steps

- Read the full [README.md](README.md)
- Check out [example.py](example.py) for more usage patterns
- Customize configuration for your needs
- Integrate into your CI/CD pipeline

## Troubleshooting

### "No files analyzed"
- Check your include/exclude patterns in config
- Ensure project path is correct

### "Score is too strict"
```bash
# Use lenient mode for early-stage projects
python -m meta_framework audit . --lenient
```

### "Want more detail"
```bash
# Enable verbose mode
python -m meta_framework audit . -v
```

## Support

For issues or questions:
- Check the main [README.md](README.md)
- Review [example.py](example.py)
- File an issue in the repository

---

**Remember:** The goal is honest assessment, not perfect scores. Use this framework to guide improvements, not to gate progress unnecessarily.

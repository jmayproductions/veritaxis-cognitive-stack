# Meta Framework - Deployment Guide

Complete guide for deploying Meta Framework in production environments.

## Table of Contents
1. [Pre-Deployment Verification](#pre-deployment-verification)
2. [Installation Methods](#installation-methods)
3. [Configuration for Production](#configuration-for-production)
4. [Integration Patterns](#integration-patterns)
5. [Monitoring & Logging](#monitoring--logging)
6. [Troubleshooting](#troubleshooting)
7. [Scaling Considerations](#scaling-considerations)

## Pre-Deployment Verification

### System Requirements
```
Python: 3.8 - 3.12
RAM: 512MB minimum, 2GB recommended
Disk: 1GB available (for logs and reports)
OS: Linux, macOS, Windows
```

### Dependency Check
```bash
python --version  # Should be 3.8+
pip --version     # Latest pip recommended
```

### Performance Baseline
```bash
# Test on your largest codebase
time python -m meta_framework audit /path/to/large/project

# Expected times:
# - 10k files: ~10-15 seconds
# - 100k files: ~60-90 seconds
# - Memory: <500MB peak usage
```

## Installation Methods

### Method 1: pip (Recommended)

```bash
pip install meta-framework
```

Verify installation:
```bash
meta-audit --help
python -m meta_framework --help
```

### Method 2: From Source

```bash
git clone https://github.com/yourusername/meta-framework.git
cd meta_framework
pip install -e .
```

### Method 3: Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /audit
RUN pip install meta-framework
COPY . .

CMD ["meta-audit", "audit", ".", "--format", "json"]
```

Build and run:
```bash
docker build -t meta-audit .
docker run -v $(pwd):/audit meta-audit
```

### Method 4: Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\Activate.ps1  # Windows

# Install
pip install meta-framework
```

## Configuration for Production

### 1. Environment Setup

```bash
# Create config directory
mkdir -p /etc/meta-framework
mkdir -p /var/log/meta-framework
mkdir -p /var/lib/meta-framework/reports

# Set permissions
chmod 755 /var/log/meta-framework
chmod 755 /var/lib/meta-framework/reports
```

### 2. Production Configuration

```python
# config/production.py
from meta_framework import AuditConfig

config = AuditConfig.strict()
config.report_config.honesty_level = "direct"
config.output_dir = Path("/var/lib/meta-framework/reports")

# Adjust for your environment
config.category_weights.risk_exposure = 0.40
config.scoring_thresholds.min_test_coverage = 0.90
```

### 3. Logging Configuration

```python
# config/logging.py
from meta_framework.logging_config import LogConfig
from pathlib import Path

# Set up production logging
logger = LogConfig.setup(
    level='INFO',
    log_file=Path('/var/log/meta-framework/audit.log'),
)

# Rotating logs (max 100MB, keep 10 files)
import logging.handlers
rotating_handler = logging.handlers.RotatingFileHandler(
    '/var/log/meta-framework/audit.log',
    maxBytes=100 * 1024 * 1024,  # 100MB
    backupCount=10,
)
```

## Integration Patterns

### Pattern 1: Scheduled Audits

```bash
# /etc/cron.d/meta-audit
0 2 * * * root /usr/local/bin/meta-audit audit /opt/myapp --format html --output /var/lib/meta-framework/reports
```

Or using systemd timer:

```ini
# /etc/systemd/system/meta-audit.timer
[Unit]
Description=Daily System Readiness Audit

[Timer]
OnCalendar=daily
OnCalendar=*-*-* 02:00:00

[Install]
WantedBy=timers.target
```

```ini
# /etc/systemd/system/meta-audit.service
[Unit]
Description=Meta Framework System Audit

[Service]
Type=oneshot
ExecStart=/usr/local/bin/meta-audit audit /opt/myapp --format json --output /var/lib/meta-framework/reports
StandardOutput=journal
StandardError=journal
```

### Pattern 2: Pre-Deployment Gate

```bash
#!/bin/bash
# scripts/pre-deploy.sh

set -e

echo "Running pre-deployment system audit..."

if ! meta-audit audit /opt/myapp --strict --fail-on-red; then
    echo "DEPLOYMENT BLOCKED: System not ready"
    exit 1
fi

echo "Audit passed. Proceeding with deployment."
./deploy.sh
```

### Pattern 3: Webhook Integration

```python
# scripts/audit_webhook.py
import json
import requests
from pathlib import Path
from meta_framework import SystemAuditor, AuditConfig

def audit_and_notify(project_path, webhook_url):
    """Run audit and send results to webhook."""
    config = AuditConfig.default()
    auditor = SystemAuditor(config)
    report = auditor.audit_system(project_path)
    
    payload = {
        "project": report.project_name,
        "score": report.overall_score,
        "status": report.overall_level.value,
        "critical_issues": len(report.critical_findings),
        "warnings": len(report.warning_findings),
        "production_ready": report.is_production_ready,
        "timestamp": report.audit_timestamp.isoformat(),
    }
    
    response = requests.post(webhook_url, json=payload)
    response.raise_for_status()
    
    return report

if __name__ == "__main__":
    webhook = "https://your-company.com/webhooks/audit"
    audit_and_notify("/opt/myapp", webhook)
```

## Monitoring & Logging

### 1. Log Aggregation (ELK Stack)

```yaml
# filebeat.yml
filebeat.inputs:
  - type: log
    enabled: true
    paths:
      - /var/log/meta-framework/audit.log
    
output.elasticsearch:
  hosts: ["elasticsearch:9200"]
  
processors:
  - add_kubernetes_metadata: ~
  - add_docker_metadata: ~
```

### 2. Prometheus Metrics

```python
# scripts/export_metrics.py
from meta_framework import SystemAuditor, AuditConfig

def export_prometheus(project_path, metrics_file):
    """Export audit results as Prometheus metrics."""
    auditor = SystemAuditor(AuditConfig.default())
    report = auditor.audit_system(project_path)
    
    metrics = f"""
# HELP meta_audit_score System readiness score
# TYPE meta_audit_score gauge
meta_audit_score{{project="{report.project_name}"}} {report.overall_score}

# HELP meta_audit_critical_issues Number of critical issues
# TYPE meta_audit_critical_issues gauge
meta_audit_critical_issues{{project="{report.project_name}"}} {len(report.critical_findings)}

# HELP meta_audit_warnings Number of warnings
# TYPE meta_audit_warnings gauge
meta_audit_warnings{{project="{report.project_name}"}} {len(report.warning_findings)}

# HELP meta_audit_production_ready Is system production ready
# TYPE meta_audit_production_ready gauge
meta_audit_production_ready{{project="{report.project_name}"}} {1 if report.is_production_ready else 0}
"""
    
    with open(metrics_file, 'w') as f:
        f.write(metrics)
```

### 3. Alert Rules (Prometheus)

```yaml
# alert_rules.yml
groups:
  - name: meta_audit
    rules:
      - alert: SystemNotProductionReady
        expr: meta_audit_production_ready == 0
        for: 1h
        annotations:
          summary: "{{ $labels.project }} is not production ready"
      
      - alert: CriticalAuditIssues
        expr: meta_audit_critical_issues > 0
        for: 15m
        annotations:
          summary: "{{ $labels.project }} has {{ $value }} critical issues"
```

## Troubleshooting

### Issue: Audit Runs Too Slowly

```bash
# Check what's being analyzed
meta-audit audit . -v 2>&1 | grep "Analyzing"

# Profile the audit
python -m cProfile -s cumtime -m meta_framework.cli audit . > profile.txt
```

**Solutions:**
- Exclude large directories: `--exclude "**/node_modules/**"`
- Use lenient mode for faster results: `--lenient`
- Run on subset: `meta-audit audit /path/to/subset`

### Issue: Out of Memory

```bash
# Check system resources
free -h

# Run with reduced scope
meta-audit audit . --include "**/*.py" --exclude "**/test/**"
```

**Solutions:**
- Increase available RAM
- Audit subdirectories separately
- Use swap (if available)

### Issue: Permission Errors

```bash
# Check permissions
ls -la /var/lib/meta-framework/
chmod 755 /var/lib/meta-framework/

# Run with appropriate user
sudo meta-audit audit /opt/myapp --output /var/lib/meta-framework/reports
```

### Issue: Encoding Errors

```bash
# Set UTF-8 encoding
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8

meta-audit audit .
```

## Scaling Considerations

### 1. Multiple Projects

```python
# audit_all_projects.py
from pathlib import Path
from meta_framework import SystemAuditor, AuditConfig, ReportExporter
import concurrent.futures

def audit_project(project_path):
    config = AuditConfig.default()
    auditor = SystemAuditor(config)
    return auditor.audit_system(str(project_path))

projects = [
    Path("/opt/service-a"),
    Path("/opt/service-b"),
    Path("/opt/service-c"),
]

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    reports = executor.map(audit_project, projects)
    
    for report in reports:
        exporter = ReportExporter(report)
        exporter.save_to_file(Path("/var/lib/meta-framework/reports"), "html")
```

### 2. Distributed Audits

```bash
# Distribute across servers
for server in server1 server2 server3; do
    ssh $server "meta-audit audit /opt/app --output /tmp/reports"
    scp -r $server:/tmp/reports /reports/$server/
done
```

### 3. Report Aggregation

```python
# aggregate_reports.py
import json
from pathlib import Path
from meta_framework import DashboardGenerator

reports = []
for report_file in Path("/var/lib/meta-framework/reports").glob("*.json"):
    with open(report_file) as f:
        reports.append(json.load(f))

dashboard = DashboardGenerator.generate_team_dashboard(reports)
print(dashboard)
```

## Production Checklist

Before deploying to production:

- [ ] Python version verified (3.8+)
- [ ] Installation tested
- [ ] Logging configured
- [ ] Report directory created
- [ ] Permissions set correctly
- [ ] Cron job configured (if scheduled)
- [ ] CI/CD integration tested
- [ ] Monitoring configured
- [ ] Alerts configured
- [ ] Runbooks created
- [ ] Team trained
- [ ] Rollback plan documented

---

**Deployment Ready:** Yes ✅  
**Support Required:** Documentation available  
**Enterprise Ready:** Yes ✅

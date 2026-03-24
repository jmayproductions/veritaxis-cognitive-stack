# Meta Framework - CI/CD Integration Guide

Complete guide for integrating Meta Framework into your continuous integration and deployment pipelines.

## GitHub Actions

### Basic Integration

```yaml
# .github/workflows/system-audit.yml
name: System Readiness Audit

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  audit:
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Install Meta Framework
        run: |
          pip install meta-framework
      
      - name: Run System Audit
        run: |
          python -m meta_framework audit . --format json --output ./reports
      
      - name: Upload Audit Report
        uses: actions/upload-artifact@v3
        if: always()
        with:
          name: audit-report
          path: reports/audit_report_*.json
```

### With Quality Gate

```yaml
# .github/workflows/quality-gate.yml
name: Quality Gate

on: [push, pull_request]

jobs:
  quality-gate:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Install Meta Framework
        run: pip install meta-framework
      
      - name: Check System Readiness
        id: audit
        run: |
          python -m meta_framework audit . --fail-on-red --format json --output ./reports
          echo "status=$?" >> $GITHUB_OUTPUT
      
      - name: Comment on PR
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v6
        with:
          script: |
            const fs = require('fs');
            const report = JSON.parse(fs.readFileSync('./reports/audit_report.json'));
            
            const comment = `## System Readiness Audit
            
            **Score:** ${report.overall_score}/100 ${report.overall_level === 'green' ? '🟢' : report.overall_level === 'yellow' ? '🟡' : '🔴'}
            **Status:** ${report.overall_level.toUpperCase()}
            
            **Critical Issues:** ${report.critical_findings?.length || 0}
            **Warnings:** ${report.warning_findings?.length || 0}
            
            **Production Ready:** ${report.is_production_ready ? 'Yes ✅' : 'No ❌'}
            **Scale Ready:** ${report.is_scale_ready ? 'Yes ✅' : 'No ❌'}
            
            ${report.honest_assessment}
            `;
            
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });
      
      - name: Fail on Critical Issues
        if: steps.audit.outputs.status != '0'
        run: exit 1
```

### Scheduled Audits

```yaml
# .github/workflows/weekly-audit.yml
name: Weekly System Audit

on:
  schedule:
    - cron: '0 9 * * 1'  # Every Monday at 9 AM
  workflow_dispatch:

jobs:
  audit:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Install Meta Framework
        run: pip install meta-framework
      
      - name: Run Comprehensive Audit
        run: |
          python -m meta_framework audit . --strict --format html --output ./weekly-reports
      
      - name: Upload Report
        uses: actions/upload-artifact@v3
        with:
          name: weekly-audit-report
          path: weekly-reports/
          retention-days: 90
      
      - name: Send Slack Notification
        if: always()
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {
              "text": "Weekly System Audit Complete",
              "blocks": [
                {
                  "type": "section",
                  "text": {
                    "type": "mrkdwn",
                    "text": "*Weekly System Audit Results*\nCheck the artifacts for detailed report."
                  }
                }
              ]
            }
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
```

## GitLab CI

### Basic Integration

```yaml
# .gitlab-ci.yml
system-audit:
  stage: test
  image: python:3.9
  script:
    - pip install meta-framework
    - python -m meta_framework audit . --format json --output ./reports
  artifacts:
    reports:
      paths:
        - reports/
    expire_in: 30 days
  only:
    - branches
```

### With Quality Gate

```yaml
# .gitlab-ci.yml
stages:
  - audit
  - deploy

system-audit:
  stage: audit
  image: python:3.9
  script:
    - pip install meta-framework
    - python -m meta_framework audit . --format json --output ./reports
    - python -m meta_framework audit . --fail-on-red
  artifacts:
    paths:
      - reports/
    expire_in: 30 days
  allow_failure: false

deploy-production:
  stage: deploy
  script:
    - ./deploy.sh
  only:
    - main
  dependencies:
    - system-audit
  when: on_success
```

## Jenkins

### Jenkinsfile

```groovy
pipeline {
    agent any
    
    stages {
        stage('System Audit') {
            steps {
                sh '''
                    pip install meta-framework
                    python -m meta_framework audit . --format json --output ./reports
                '''
            }
        }
        
        stage('Quality Gate') {
            steps {
                script {
                    def auditResult = sh(
                        script: 'python -m meta_framework check .',
                        returnStatus: true
                    )
                    
                    if (auditResult != 0) {
                        error("System is not production ready")
                    }
                }
            }
        }
        
        stage('Publish Report') {
            steps {
                publishHTML([
                    reportDir: 'reports',
                    reportFiles: 'audit_report_*.html',
                    reportName: 'System Audit Report'
                ])
            }
        }
    }
    
    post {
        always {
            archiveArtifacts artifacts: 'reports/**/*', allowEmptyArchive: true
        }
    }
}
```

## CircleCI

### config.yml

```yaml
# .circleci/config.yml
version: 2.1

jobs:
  system-audit:
    docker:
      - image: python:3.9
    steps:
      - checkout
      - run:
          name: Install Meta Framework
          command: pip install meta-framework
      - run:
          name: Run System Audit
          command: |
            python -m meta_framework audit . --format html --output ./reports
      - store_artifacts:
          path: reports
      - run:
          name: Check Production Readiness
          command: python -m meta_framework check .

workflows:
  version: 2
  audit-and-deploy:
    jobs:
      - system-audit
      - deploy:
          requires:
            - system-audit
          filters:
            branches:
              only: main
```

## Azure Pipelines

### azure-pipelines.yml

```yaml
# azure-pipelines.yml
trigger:
  - main
  - develop

pool:
  vmImage: 'ubuntu-latest'

steps:
- task: UsePythonVersion@0
  inputs:
    versionSpec: '3.9'
    addToPath: true

- script: |
    pip install meta-framework
  displayName: 'Install Meta Framework'

- script: |
    python -m meta_framework audit . --format json --output $(Build.ArtifactStagingDirectory)/reports
  displayName: 'Run System Audit'

- task: PublishBuildArtifacts@1
  inputs:
    pathToPublish: '$(Build.ArtifactStagingDirectory)/reports'
    artifactName: 'audit-report'

- script: |
    python -m meta_framework check .
  displayName: 'Quality Gate'
```

## Docker Integration

### Dockerfile for Audit Container

```dockerfile
FROM python:3.9-slim

WORKDIR /audit

# Install Meta Framework
RUN pip install --no-cache-dir meta-framework

# Copy project to audit
COPY . .

# Run audit
CMD ["python", "-m", "meta_framework", "audit", ".", "--format", "json", "--output", "/audit/reports"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  system-audit:
    build:
      context: .
      dockerfile: Dockerfile.audit
    volumes:
      - ./reports:/audit/reports
    environment:
      - AUDIT_MODE=strict
```

## Pre-commit Hook

### .pre-commit-config.yaml

```yaml
repos:
  - repo: local
    hooks:
      - id: system-audit
        name: System Readiness Audit
        entry: python -m meta_framework check .
        language: system
        pass_filenames: false
        always_run: true
```

## Custom Scripts

### Pre-deployment Check

```bash
#!/bin/bash
# pre-deploy.sh

echo "Running system readiness audit..."

python -m meta_framework audit . \
  --strict \
  --format json \
  --output ./deploy-reports

AUDIT_EXIT_CODE=$?

if [ $AUDIT_EXIT_CODE -ne 0 ]; then
    echo "❌ System is not ready for deployment"
    python -m meta_framework audit . --format markdown
    exit 1
fi

echo "✅ System is ready for deployment"
exit 0
```

### Slack Notification Script

```python
# notify_slack.py
import json
import sys
from pathlib import Path
import requests

def send_audit_to_slack(report_path, webhook_url):
    """Send audit results to Slack."""
    with open(report_path) as f:
        report = json.load(f)
    
    color = {
        'green': '#10b981',
        'yellow': '#f59e0b',
        'red': '#ef4444'
    }[report['overall_level']]
    
    message = {
        "attachments": [{
            "color": color,
            "title": f"System Audit: {report['project_name']}",
            "fields": [
                {"title": "Score", "value": f"{report['overall_score']}/100", "short": True},
                {"title": "Status", "value": report['overall_level'].upper(), "short": True},
                {"title": "Critical Issues", "value": str(len(report.get('critical_findings', []))), "short": True},
                {"title": "Warnings", "value": str(len(report.get('warning_findings', []))), "short": True},
                {"title": "Assessment", "value": report['honest_assessment'], "short": False}
            ]
        }]
    }
    
    response = requests.post(webhook_url, json=message)
    return response.status_code == 200

if __name__ == "__main__":
    report_file = sys.argv[1]
    webhook = sys.argv[2]
    send_audit_to_slack(report_file, webhook)
```

## Monitoring Dashboard

### Prometheus Metrics Export

```python
# export_metrics.py
from meta_framework import SystemAuditor, AuditConfig
import json

def export_prometheus_metrics(project_path):
    """Export audit results as Prometheus metrics."""
    auditor = SystemAuditor(AuditConfig.default())
    report = auditor.audit_system(project_path)
    
    metrics = f"""
# HELP system_readiness_score Overall system readiness score
# TYPE system_readiness_score gauge
system_readiness_score{{project="{report.project_name}"}} {report.overall_score}

# HELP system_critical_issues Number of critical issues
# TYPE system_critical_issues gauge
system_critical_issues{{project="{report.project_name}"}} {len(report.critical_findings)}

# HELP system_warnings Number of warnings
# TYPE system_warnings gauge
system_warnings{{project="{report.project_name}"}} {len(report.warning_findings)}

# HELP system_production_ready Whether system is production ready (1=yes, 0=no)
# TYPE system_production_ready gauge
system_production_ready{{project="{report.project_name}"}} {1 if report.is_production_ready else 0}
"""
    
    with open('/var/metrics/system_audit.prom', 'w') as f:
        f.write(metrics)

if __name__ == "__main__":
    export_prometheus_metrics(".")
```

## Best Practices

### 1. Run on Every PR
```yaml
on:
  pull_request:
    branches: [main]
```

### 2. Use Appropriate Strictness
- **Development**: lenient
- **Staging**: default
- **Production**: strict

### 3. Cache Dependencies
```yaml
- name: Cache pip
  uses: actions/cache@v3
  with:
    path: ~/.cache/pip
    key: ${{ runner.os }}-pip-meta-framework
```

### 4. Set Thresholds per Environment
```bash
# Development
python -m meta_framework audit . --lenient

# Staging
python -m meta_framework audit .

# Production
python -m meta_framework audit . --strict --fail-on-red
```

### 5. Archive Historical Reports
Keep reports for trend analysis and compliance.

---

**Integration complete!** The Meta Framework now gates your deployments with honest, actionable assessments.

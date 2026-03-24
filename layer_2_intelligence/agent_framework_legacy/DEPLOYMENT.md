# Agent Framework - Distribution & Deployment Guide

**Version**: 1.0.0  
**Status**: Production Ready  
**Last Updated**: January 10, 2026

---

## 📦 Distribution Checklist

Before distributing Agent Framework:

### Code Quality
- [x] All type hints in place
- [x] Docstrings complete
- [x] Error handling comprehensive
- [x] Logging implemented
- [x] Tests passing
- [x] No hardcoded secrets
- [x] No external dependencies
- [x] Code reviewed

### Documentation
- [x] README.md complete
- [x] QUICK_START.md written
- [x] Full docs (AGENT_FRAMEWORK_DOCS.md)
- [x] API reference complete
- [x] Examples working
- [x] CLI documented
- [x] Security guide (SECURITY.md)
- [x] Deployment guide (this file)

### Security
- [x] Input validation added
- [x] Boundary enforcement verified
- [x] Cost controls tested
- [x] Audit logging enabled
- [x] Error messages safe
- [x] No data leaks
- [x] License included
- [x] Security policy written

### Testing
- [x] Unit tests (25+ test cases)
- [x] Integration tests
- [x] Example code tested
- [x] CLI tested
- [x] Error cases covered
- [x] Edge cases handled

---

## 🚀 Installation Guide

### For End Users

#### Option 1: Direct Install
```bash
# Copy agent_framework directory
cp -r agent_framework /path/to/your/project

# Import in Python
from agent_framework import *
```

#### Option 2: Virtual Environment
```bash
# Create environment
python -m venv agent_env
source agent_env/bin/activate

# Copy framework
cp -r agent_framework ./

# Use it
python -c "from agent_framework import *"
```

#### Option 3: Docker Container
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY agent_framework ./agent_framework
RUN pip install -r requirements.txt  # If any

CMD ["python"]
```

### For Developers

```bash
# Clone/download
git clone <repo> agent_framework
cd agent_framework

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install for development
pip install pytest

# Run tests
pytest test_agent_framework.py -v

# Run example
python -m examples.basic_usage
```

---

## 🔧 Deployment Steps

### Step 1: Pre-Deployment Checks
```bash
# Verify directory structure
ls -la agent_framework/

# Expected files:
# - __init__.py
# - agent_role_boundary.py
# - model_cost_governor.py
# - orchestrator.py
# - cli.py
# - test_agent_framework.py
# - *.md (documentation)
```

### Step 2: Configure Environment
```python
# Create config file (config.yaml)
agent_role: "production_agent"
monthly_budget: 500.0
default_model_tier: "standard"
audit_log_path: "./logs/audit"
cost_tracking_path: "./data/costs.json"
```

### Step 3: Initialize Agent
```python
from agent_framework import *

# Load configuration
config = load_config("config.yaml")

# Create agent
agent = AgentRoleBoundary(
    role=config['agent_role'],
    capabilities=[...],
    restrictions=[...]
)

# Create governor
governor = ModelCostGovernor(
    monthly_budget_usd=config['monthly_budget'],
    storage_path=config['cost_tracking_path']
)

# Create orchestrator
orchestrator = AgentFrameworkOrchestrator(
    agent=agent,
    governor=governor
)
```

### Step 4: Test Configuration
```python
# Dry run test
result = orchestrator.execute_task(
    capability="test_action",
    dry_run=True
)

assert result['status'] == 'validated'
print("[OK] Configuration validated")
```

### Step 5: Enable Monitoring
```python
# Set up regular reporting
from datetime import datetime
import json

def generate_report():
    report = orchestrator.get_comprehensive_report()
    timestamp = datetime.utcnow().isoformat()
    filename = f"reports/report_{timestamp}.json"
    with open(filename, 'w') as f:
        json.dump(report, f, indent=2)

# Schedule daily
schedule.every().day.at("00:00").do(generate_report)
```

### Step 6: Deploy to Production
```bash
# Copy to production directory
cp -r agent_framework /opt/production/agent_framework

# Set permissions (if needed)
chmod -R 755 /opt/production/agent_framework

# Create data directories
mkdir -p /opt/production/agent_framework/{data,logs,reports}
chmod -R 755 /opt/production/agent_framework/{data,logs,reports}

# Start monitoring
# (integrate with your monitoring system)
```

---

## 📋 Production Configuration

### Recommended Settings

#### For Strict Environments
```python
governor = ModelCostGovernor(
    monthly_budget_usd=100.0,
    warning_threshold=0.5,  # Warn at 50%
    default_tier=ModelTier.STANDARD
)

agent = AgentRoleBoundary(
    role="restricted_agent",
    restrictions=[
        AgentRestriction(
            name="require_approval_for_all",
            blocked_actions=[ActionType.EXECUTE],
            severity=EscalationLevel.CRITICAL
        )
    ]
)
```

#### For Balanced Environments
```python
governor = ModelCostGovernor(
    monthly_budget_usd=500.0,
    warning_threshold=0.8,  # Warn at 80%
    default_tier=ModelTier.STANDARD
)

agent = AgentRoleBoundary(
    role="standard_agent",
    restrictions=[
        AgentRestriction(
            name="no_dangerous_actions",
            blocked_actions=[ActionType.DELETE],
            severity=EscalationLevel.CRITICAL
        )
    ]
)
```

#### For Flexible Environments
```python
governor = ModelCostGovernor(
    monthly_budget_usd=2000.0,
    warning_threshold=0.9,  # Warn at 90%
    default_tier=ModelTier.PREMIUM
)

agent = AgentRoleBoundary(
    role="flexible_agent",
    restrictions=[]  # Minimal restrictions
)
```

---

## 🔍 Health Checks

### Daily Health Check Script
```python
import json
from datetime import datetime

def health_check():
    """Run daily health checks."""
    report = orchestrator.get_comprehensive_report()
    
    checks = {
        "timestamp": datetime.utcnow().isoformat(),
        "status": "healthy",
        "issues": []
    }
    
    # Check budget utilization
    util = report['cost_governance']['budget_utilization_pct']
    if util > 95:
        checks['issues'].append(f"Budget utilization critical: {util:.1f}%")
        checks['status'] = "warning"
    elif util > 80:
        checks['issues'].append(f"Budget utilization high: {util:.1f}%")
    
    # Check violation rate
    violations = report['agent']['statistics']['violation_attempts']
    total_actions = report['agent']['statistics']['total_actions']
    if total_actions > 0:
        violation_rate = violations / total_actions
        if violation_rate > 0.1:
            checks['issues'].append(f"Violation rate high: {violation_rate:.1%}")
            checks['status'] = "warning"
    
    # Check escalations
    escalations = len(report['agent']['recent_escalations'])
    if escalations > 0:
        checks['issues'].append(f"Recent escalations: {escalations}")
    
    return checks

# Run and log
result = health_check()
print(json.dumps(result, indent=2))
```

---

## 📊 Monitoring Integration

### Prometheus Metrics
```python
from prometheus_client import Counter, Gauge, Histogram

# Create metrics
agent_actions = Counter('agent_actions_total', 'Total agent actions')
agent_violations = Counter('agent_violations_total', 'Total violations')
model_cost = Gauge('model_cost_usd', 'Current month cost')
budget_utilization = Gauge('budget_utilization_pct', 'Budget utilization %')
request_latency = Histogram('request_latency_ms', 'Request latency')

# Update metrics
def update_metrics():
    report = orchestrator.get_comprehensive_report()
    model_cost.set(report['cost_governance']['current_month_spend'])
    budget_utilization.set(report['cost_governance']['budget_utilization_pct'])
```

### ELK Stack Integration
```python
from elasticsearch import Elasticsearch

es = Elasticsearch(['localhost:9200'])

def log_to_elasticsearch():
    report = orchestrator.get_comprehensive_report()
    es.index(
        index='agent-framework',
        doc_type='report',
        body=report
    )
```

### DataDog Integration
```python
from datadog import api

api.api_key = "YOUR_API_KEY"

def send_to_datadog():
    report = orchestrator.get_comprehensive_report()
    api.Metric.send(
        metric='agent.framework.cost',
        points=report['cost_governance']['current_month_spend']
    )
```

---

## 🔄 Backup & Recovery

### Daily Backups
```bash
#!/bin/bash
# backup_agent_framework.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/agent_framework"
SOURCE_DIR="/opt/production/agent_framework"

# Create backup
mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/agent_framework_$DATE.tar.gz \
    $SOURCE_DIR/data/ \
    $SOURCE_DIR/logs/ \
    $SOURCE_DIR/reports/

# Keep last 30 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

### Recovery Procedure
```bash
# Find latest backup
LATEST=$(ls -t /backups/agent_framework/*.tar.gz | head -1)

# Extract to recovery location
tar -xzf $LATEST -C /recovery/

# Verify
ls -la /recovery/

# Restore when ready
cp -r /recovery/* /opt/production/agent_framework/
```

---

## 🚨 Incident Response

### If Agent Boundary Violated
```python
def handle_boundary_violation(error):
    """Handle boundary violation incident."""
    # 1. Log incident
    logger.error(f"Boundary violation: {error}")
    
    # 2. Get full context
    report = agent.get_audit_report()
    
    # 3. Alert team
    send_alert(f"Boundary violation detected: {error.violation_type}")
    
    # 4. Export evidence
    with open('incident_report.json', 'w') as f:
        json.dump(report, f)
    
    # 5. Pause operations if critical
    if error.restriction.severity == EscalationLevel.EMERGENCY:
        pause_operations()
```

### If Budget Exceeded
```python
def handle_budget_exceeded(error):
    """Handle budget exceeded incident."""
    # 1. Stop immediately
    stop_processing()
    
    # 2. Get cost breakdown
    summary = governor.get_cost_summary()
    
    # 3. Alert team
    send_critical_alert(f"Budget exceeded: ${error.current_spend} / ${error.budget_limit}")
    
    # 4. Export report
    with open('budget_exceeded_report.json', 'w') as f:
        json.dump(summary, f)
    
    # 5. Wait for manual intervention
    logger.error("Waiting for budget increase or cost reduction")
```

---

## 📈 Performance Tuning

### For High-Volume Environments
```python
# Use async recording
import asyncio

async def record_usage_async(model_name, tokens, cost):
    await asyncio.to_thread(
        governor.record_usage,
        model_name, tokens, cost
    )

# Batch operations
tasks = [record_usage_async(...) for _ in range(100)]
await asyncio.gather(*tasks)
```

### For Low-Latency Requirements
```python
# Cache cost estimates
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_model_selection(complexity, task_type):
    return governor.select_model(
        complexity=complexity,
        task_type=task_type
    )
```

---

## 🔐 Security Hardening

### Production Environment
```bash
# Set restricted permissions
chmod -R 750 /opt/production/agent_framework

# Disable write on config
chmod 440 /opt/production/agent_framework/config.yaml

# Secure logs
chmod 640 /opt/production/agent_framework/logs/*
chown root:adm /opt/production/agent_framework/logs
```

### Network Security
```python
# No external calls needed (self-contained)
# But if integrating with LLM APIs:
import ssl
import certifi

# Use verified SSL certificates
ssl_context = ssl.create_default_context(cafile=certifi.where())

# Implement API key rotation
# Don't store in code - use environment variables
api_key = os.environ['OPENAI_API_KEY']
```

---

## ✅ Pre-Production Checklist

- [ ] All tests passing
- [ ] Code review complete
- [ ] Security review done
- [ ] Documentation reviewed
- [ ] Configuration prepared
- [ ] Monitoring configured
- [ ] Backups tested
- [ ] Recovery procedure documented
- [ ] Team trained
- [ ] Go/no-go decision made

---

## 📞 Support

For issues during deployment:
1. Check [QUICK_START.md](QUICK_START.md)
2. Review [AGENT_FRAMEWORK_DOCS.md](AGENT_FRAMEWORK_DOCS.md)
3. Check logs for errors
4. See [SECURITY.md](SECURITY.md) for security issues

---

**Status**: ✅ READY FOR PRODUCTION DEPLOYMENT

*Built with the JMAY Framework Stack*

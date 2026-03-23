# 🛡️ EXTERNAL MESH INGEST MODULE
## Production Deployment & Operations Guide

**Version:** 1.0.0  
**Date:** 2026-01-04  
**Status:** PRODUCTION DEPLOYMENT READY

---

## 📋 PRE-DEPLOYMENT CHECKLIST

### 1. Environment Verification

- [ ] Blender 3.0+ installed and headless mode working
- [ ] Python environment configured with required packages
- [ ] blender_agent module path in PYTHONPATH
- [ ] File system permissions verified (read/write to temp directories)
- [ ] Network access configured (if using API integrations)
- [ ] Memory limits appropriate for workload (min 512MB per ingest)
- [ ] Disk space available for temporary files (min 10GB recommended)

### 2. Code Validation

- [ ] All unit tests passing (`pytest tests/test_external_mesh_ingest.py`)
- [ ] Integration tests completed
- [ ] Performance benchmarks within acceptable ranges
- [ ] No memory leaks detected
- [ ] Error handling verified with corrupted test assets
- [ ] API hooks tested with valid credentials (if applicable)

### 3. Configuration Review

- [ ] Default strictness levels reviewed and approved
- [ ] Poly budgets set appropriately for each pipeline
- [ ] Material policies aligned with security requirements
- [ ] Rejection rules documented and validated
- [ ] Timeout values configured for expected workloads
- [ ] Memory limits set based on available resources

### 4. Security Hardening

- [ ] Script execution disabled in .blend imports
- [ ] Material stripping enabled by default
- [ ] API keys stored securely (not hardcoded)
- [ ] File path validation implemented
- [ ] Sandboxed import collections verified
- [ ] Audit logging configured
- [ ] Network isolation applied (if air-gapped environment)

### 5. Integration Testing

- [ ] AssetQALintModule integration tested
- [ ] PixelSynth pipeline integration verified
- [ ] Game engine export pipeline tested
- [ ] ML dataset generation validated
- [ ] Batch ingestion performance acceptable
- [ ] Error propagation working correctly

### 6. Documentation

- [ ] Security documentation reviewed by security team
- [ ] Quick reference distributed to operators
- [ ] API integration guides validated
- [ ] Example workflows tested
- [ ] Troubleshooting guide available
- [ ] Incident response procedures documented

---

## 🚀 DEPLOYMENT PROCEDURE

### Step 1: Staging Deployment

```bash
# 1. Deploy to staging environment
cd /path/to/blender_agent
git checkout main
git pull origin main

# 2. Run full test suite
python -m pytest tests/test_external_mesh_ingest.py -v

# 3. Test with real assets (non-production)
python examples/ingest_workflows.py

# 4. Monitor for errors
tail -f logs/ingest.log
```

### Step 2: Performance Validation

```bash
# Run performance benchmarks
python tests/benchmark_ingestion.py

# Expected results:
# - Average ingest time: < 2s for <10K poly models
# - Average ingest time: < 5s for <50K poly models
# - Memory usage: < 500MB per asset
# - No memory leaks over 1000+ ingests
```

### Step 3: Production Deployment

```bash
# 1. Backup current production version
cp -r blender_agent blender_agent_backup_$(date +%Y%m%d)

# 2. Deploy new version
rsync -av --exclude='*.pyc' blender_agent/ /production/blender_agent/

# 3. Restart services (if applicable)
systemctl restart blender-pipeline-service

# 4. Verify deployment
python -c "from blender_agent.modules.external_mesh_ingest_module import MODULE_VERSION; print(f'Version: {MODULE_VERSION}')"
```

### Step 4: Smoke Testing

```python
# Run smoke test in production
from blender_agent.modules.external_mesh_ingest_module import ingest_for_game_engine
from blender_agent.modules.external_mesh_ingest_schemas import FileFormat

# Test with known-good asset
report = ingest_for_game_engine("/test_assets/smoke_test.glb", FileFormat.GLB)

assert report.pipeline_ready, f"Smoke test failed: {report.rejection_reason}"
print("✅ Smoke test passed")
```

### Step 5: Gradual Rollout

1. **Phase 1 (Day 1-3):** 10% of traffic
2. **Phase 2 (Day 4-7):** 50% of traffic
3. **Phase 3 (Day 8-14):** 100% of traffic

Monitor error rates, rejection rates, and performance metrics at each phase.

---

## 📊 MONITORING & ALERTING

### Key Metrics to Track

#### Ingestion Metrics

```python
# Track in production monitoring
metrics = {
    "total_ingests": 0,
    "trusted_count": 0,
    "conditional_count": 0,
    "rejected_count": 0,
    "avg_risk_score": 0.0,
    "avg_ingest_time": 0.0,
    "p95_ingest_time": 0.0,
    "p99_ingest_time": 0.0
}
```

#### Alert Thresholds

| Metric | Warning | Critical | Action |
|--------|---------|----------|--------|
| Rejection Rate | >30% | >50% | Investigate source quality |
| Avg Risk Score | >25 | >40 | Review validation rules |
| Avg Ingest Time | >5s | >10s | Check system resources |
| Memory Usage | >1GB | >2GB | Memory leak investigation |
| Error Rate | >5% | >10% | Emergency rollback |

### Logging Configuration

```python
import logging

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/blender_agent/ingest.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('external_mesh_ingest')

# Log all ingestion attempts
logger.info(f"Ingest started: {request.source_identifier}")
logger.info(f"Ingest complete: {report.trust_classification.value} | Risk: {report.risk_score}")
```

### Health Check Endpoint

```python
def health_check():
    """Production health check."""
    try:
        # Test basic functionality
        from blender_agent.modules.external_mesh_ingest_module import MODULE_VERSION
        
        # Test Blender import
        import bpy
        
        # Test schema serialization
        from blender_agent.modules.external_mesh_ingest_schemas import IngestRequest
        
        return {
            "status": "healthy",
            "module_version": MODULE_VERSION,
            "blender_version": bpy.app.version_string
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
```

---

## 🔧 OPERATIONAL PROCEDURES

### Daily Operations

#### Morning Health Check

```bash
#!/bin/bash
# daily_health_check.sh

echo "=== External Mesh Ingest Health Check ==="
echo "Date: $(date)"
echo ""

# Check service status
echo "1. Service Status:"
systemctl status blender-pipeline-service

# Check yesterday's metrics
echo ""
echo "2. Yesterday's Metrics:"
python scripts/generate_daily_report.py --date yesterday

# Check disk space
echo ""
echo "3. Disk Space:"
df -h /tmp /var/log

# Check memory
echo ""
echo "4. Memory Usage:"
free -h

echo ""
echo "Health check complete."
```

#### Log Review

```bash
# Review error logs
grep "ERROR" /var/log/blender_agent/ingest.log | tail -50

# Review rejections
grep "REJECTED" /var/log/blender_agent/ingest.log | tail -50

# Check for anomalies
python scripts/analyze_logs.py --anomalies
```

### Weekly Operations

#### Performance Review

```python
# weekly_performance_review.py

from pathlib import Path
import json
from datetime import datetime, timedelta

def analyze_weekly_performance():
    """Analyze last 7 days of ingestion reports."""
    
    report_dir = Path("/var/logs/ingest_reports")
    reports = []
    
    # Load all reports from last 7 days
    cutoff = datetime.now() - timedelta(days=7)
    
    for report_file in report_dir.glob("*.json"):
        with open(report_file) as f:
            report = json.load(f)
            report_time = datetime.fromisoformat(report["timestamp"].rstrip("Z"))
            
            if report_time > cutoff:
                reports.append(report)
    
    # Calculate metrics
    total = len(reports)
    trusted = sum(1 for r in reports if r["trust_classification"] == "trusted")
    rejected = sum(1 for r in reports if r["trust_classification"] == "rejected")
    
    avg_risk = sum(r["risk_score"] for r in reports) / total if total > 0 else 0
    avg_time = sum(r["ingest_time_seconds"] for r in reports) / total if total > 0 else 0
    
    print(f"Weekly Performance Report:")
    print(f"  Total Ingests: {total}")
    print(f"  Trusted: {trusted} ({trusted/total*100:.1f}%)")
    print(f"  Rejected: {rejected} ({rejected/total*100:.1f}%)")
    print(f"  Avg Risk Score: {avg_risk:.1f}/100")
    print(f"  Avg Ingest Time: {avg_time:.2f}s")
    
    # Check for trends
    if rejected / total > 0.3:
        print("\n⚠️ WARNING: High rejection rate. Investigate asset sources.")
    
    if avg_risk > 30:
        print("\n⚠️ WARNING: High average risk score. Review validation rules.")

if __name__ == "__main__":
    analyze_weekly_performance()
```

#### Cleanup Operations

```bash
# cleanup_old_reports.sh

# Delete ingest reports older than 90 days
find /var/logs/ingest_reports -name "*.json" -mtime +90 -delete

# Clean up temporary files
find /tmp -name "INGEST_*" -mtime +7 -delete

# Rotate logs
logrotate /etc/logrotate.d/blender_agent
```

### Monthly Operations

#### Security Audit

```python
# monthly_security_audit.py

def security_audit():
    """Monthly security audit checklist."""
    
    print("=== MONTHLY SECURITY AUDIT ===\n")
    
    # 1. Review rejection patterns
    print("1. Reviewing rejection patterns...")
    # Analyze common rejection reasons
    
    # 2. Check for bypass attempts
    print("2. Checking for bypass attempts...")
    # Look for suspicious patterns in logs
    
    # 3. Review API key usage
    print("3. Reviewing API key usage...")
    # Check for unauthorized API access
    
    # 4. Validate material stripping
    print("4. Validating material stripping...")
    # Ensure no materials are leaking through
    
    # 5. Check for new threat patterns
    print("5. Checking for new threat patterns...")
    # Review industry threat reports
    
    print("\nAudit complete.")
```

#### Performance Optimization

```python
# monthly_optimization.py

def analyze_performance_bottlenecks():
    """Identify performance optimization opportunities."""
    
    # Analyze slow ingests
    slow_ingests = find_ingests_over_threshold(threshold=10.0)
    
    print(f"Found {len(slow_ingests)} slow ingests (>10s)")
    
    # Analyze by file format
    by_format = {}
    for ingest in slow_ingests:
        format_type = ingest["file_format"]
        by_format[format_type] = by_format.get(format_type, 0) + 1
    
    print("\nSlow ingests by format:")
    for format_type, count in by_format.items():
        print(f"  {format_type}: {count}")
    
    # Recommendations
    print("\nRecommendations:")
    if by_format.get("fbx", 0) > 10:
        print("  - Consider optimizing FBX import settings")
    if by_format.get("blend", 0) > 10:
        print("  - Consider restricting .blend imports")
```

---

## 🚨 INCIDENT RESPONSE

### Severity Levels

| Level | Definition | Response Time | Escalation |
|-------|------------|---------------|------------|
| **P0 - Critical** | Pipeline completely blocked | Immediate | On-call engineer |
| **P1 - High** | Rejection rate >50% | <30 minutes | Team lead |
| **P2 - Medium** | Performance degradation | <4 hours | Regular engineering |
| **P3 - Low** | Minor issues, no impact | <24 hours | Next sprint |

### Incident Response Procedures

#### P0 - Pipeline Blocked

```bash
# IMMEDIATE ACTIONS

# 1. Verify the issue
python scripts/health_check.py

# 2. Check system resources
top
df -h
free -h

# 3. Review recent logs
tail -100 /var/log/blender_agent/ingest.log

# 4. Attempt emergency restart
systemctl restart blender-pipeline-service

# 5. If restart fails, rollback to previous version
systemctl stop blender-pipeline-service
rm -rf /production/blender_agent
mv /production/blender_agent_backup_YYYYMMDD /production/blender_agent
systemctl start blender-pipeline-service

# 6. Notify team
python scripts/send_alert.py --severity P0 --message "Pipeline blocked, rolled back"
```

#### P1 - High Rejection Rate

```python
# high_rejection_investigation.py

def investigate_high_rejections():
    """Investigate sudden spike in rejections."""
    
    # 1. Get recent rejections
    recent_rejections = get_recent_reports(
        classification="rejected",
        hours=24
    )
    
    # 2. Analyze common patterns
    reasons = {}
    for report in recent_rejections:
        reason = report["rejection_reason"]
        reasons[reason] = reasons.get(reason, 0) + 1
    
    print("Rejection reasons (last 24h):")
    for reason, count in sorted(reasons.items(), key=lambda x: x[1], reverse=True):
        print(f"  {count:3d}: {reason}")
    
    # 3. Check if from specific source
    sources = {}
    for report in recent_rejections:
        source = report["source_identifier"]
        sources[source] = sources.get(source, 0) + 1
    
    print("\nTop rejection sources:")
    for source, count in list(sorted(sources.items(), key=lambda x: x[1], reverse=True))[:10]:
        print(f"  {count:3d}: {source}")
    
    # 4. Recommendations
    if len(reasons) == 1:
        print("\n⚠️ Single failure mode - likely validation rule issue")
    elif len(sources) < 5:
        print("\n⚠️ Concentrated in few sources - likely source quality issue")
```

#### P2 - Performance Degradation

```bash
# performance_investigation.sh

echo "=== Performance Investigation ==="

# Check CPU usage
echo "1. CPU Usage:"
mpstat 1 5

# Check I/O wait
echo ""
echo "2. I/O Wait:"
iostat -x 1 5

# Check for memory leaks
echo ""
echo "3. Memory Over Time:"
python scripts/check_memory_leak.py

# Profile slow ingests
echo ""
echo "4. Profiling Slow Ingests:"
python -m cProfile -o profile.stats scripts/test_ingest.py
python -m pstats profile.stats
```

### Rollback Procedure

```bash
#!/bin/bash
# rollback.sh

VERSION_TO_ROLLBACK=$1

if [ -z "$VERSION_TO_ROLLBACK" ]; then
    echo "Usage: ./rollback.sh YYYYMMDD"
    exit 1
fi

BACKUP_PATH="/production/blender_agent_backup_${VERSION_TO_ROLLBACK}"

if [ ! -d "$BACKUP_PATH" ]; then
    echo "Error: Backup not found at $BACKUP_PATH"
    exit 1
fi

echo "Rolling back to version: $VERSION_TO_ROLLBACK"

# Stop service
echo "Stopping service..."
systemctl stop blender-pipeline-service

# Backup current (broken) version
echo "Backing up current version..."
mv /production/blender_agent "/production/blender_agent_broken_$(date +%Y%m%d_%H%M%S)"

# Restore backup
echo "Restoring backup..."
cp -r "$BACKUP_PATH" /production/blender_agent

# Start service
echo "Starting service..."
systemctl start blender-pipeline-service

# Verify
echo "Verifying rollback..."
sleep 5
python scripts/health_check.py

echo "Rollback complete."
```

---

## 📈 SCALING CONSIDERATIONS

### Horizontal Scaling

For high-volume ingestion, deploy multiple workers:

```python
# worker_pool.py

from multiprocessing import Pool, cpu_count
from blender_agent.modules.external_mesh_ingest_module import ExternalMeshIngestModule

def process_batch(requests):
    """Process batch of requests in parallel."""
    
    # Use 80% of available CPUs
    num_workers = max(1, int(cpu_count() * 0.8))
    
    with Pool(num_workers) as pool:
        reports = pool.map(ExternalMeshIngestModule.ingest, requests)
    
    return reports
```

### Resource Limits

Set appropriate limits per worker:

```python
# Configure resource limits
request = IngestRequest(
    # ... other settings ...
    timeout_seconds=60,      # Max time per ingest
    memory_limit_mb=1024,    # Max memory per ingest
    poly_budget=100000       # Max poly count
)
```

### Caching Strategy

Implement fingerprint-based caching:

```python
# cache_layer.py

import redis

cache = redis.Redis(host='localhost', port=6379, db=0)

def ingest_with_cache(request):
    """Ingest with fingerprint-based caching."""
    
    # Check cache first
    cache_key = f"ingest:{request.source_identifier}"
    cached = cache.get(cache_key)
    
    if cached:
        return IngestReport.from_json(cached)
    
    # Not cached, perform ingestion
    report = ExternalMeshIngestModule.ingest(request)
    
    # Cache successful ingests
    if report.pipeline_ready:
        cache.setex(cache_key, 86400, report.to_json())  # 24h TTL
    
    return report
```

---

## 🎓 TRAINING & ONBOARDING

### New Operator Training

**Day 1: Introduction**
- Security threat model overview
- Trust classification system
- Read quick reference guide
- Review example workflows

**Day 2: Hands-On**
- Run basic ingestion examples
- Practice with corrupted assets
- Review rejection reports
- Learn error handling

**Day 3: Production**
- Shadow experienced operator
- Handle actual production assets
- Respond to simulated incidents
- Review monitoring dashboards

### Knowledge Check

Operators should be able to answer:

1. What does TRUSTED classification mean?
2. When should you manually review an asset?
3. What is the default material policy and why?
4. How do you investigate a high rejection rate?
5. What are the top 3 security threats?

---

## 📞 SUPPORT & ESCALATION

### Support Contacts

| Issue Type | Contact | SLA |
|------------|---------|-----|
| Critical Production | On-call engineer | Immediate |
| Security Incident | Security team | <30 min |
| Performance Issues | DevOps team | <4 hours |
| Feature Requests | Product team | Next sprint |

### Escalation Matrix

**Level 1:** Operator (handles routine operations)  
**Level 2:** Engineering team (handles incidents)  
**Level 3:** Security team (handles security issues)  
**Level 4:** Architecture team (handles design issues)

---

## ✅ QUARTERLY REVIEW

Every quarter, review:

- [ ] Security audit results
- [ ] Performance trends
- [ ] Rejection rate analysis
- [ ] New threat assessments
- [ ] Capacity planning
- [ ] Training effectiveness
- [ ] Documentation updates
- [ ] Tool improvements

---

**This guide should be reviewed and updated quarterly.**

**Last Updated:** 2026-01-04  
**Next Review:** 2026-04-04  
**Owner:** MaySkull Pipeline Security Team

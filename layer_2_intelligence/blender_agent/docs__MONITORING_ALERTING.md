# PHASE 1C: MONITORING & ALERTING SETUP GUIDE
═══════════════════════════════════════════════════════════════════════════════

## Overview

Comprehensive monitoring and alerting strategy for the Blender Agent hardening system in production.

---

## Monitoring Architecture

### Components

```
┌─────────────────────────────────────────────────────────────┐
│                   Blender Agent System                      │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Hardening Module                                    │   │
│  │  • Path Validation     → Metrics                     │   │
│  │  • Parameter Bounds    → Logs                        │   │
│  │  • Rate Limiting       → Events                      │   │
│  │  • CRS Validation      → Errors                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
              ↓               ↓               ↓
        ┌─────────┐    ┌─────────┐    ┌──────────┐
        │ Metrics │    │  Logs   │    │  Events  │
        └─────────┘    └─────────┘    └──────────┘
              ↓               ↓               ↓
        ┌──────────────────────────────────────────┐
        │    Monitoring & Collection Layer        │
        │  (Prometheus, ELK, etc.)                │
        └──────────────────────────────────────────┘
              ↓               ↓               ↓
        ┌─────────┐    ┌─────────┐    ┌──────────┐
        │Alerting │    │Dashboard │    │Analytics │
        └─────────┘    └─────────┘    └──────────┘
```

---

## Key Metrics to Monitor

### 1. Performance Metrics

#### Path Validation
```
metric_name: "blender_agent_path_validation_duration_ms"
description: "Time taken to validate paths"
thresholds:
  warning: 2ms (p95)
  critical: 5ms (p95)
type: histogram
```

#### Script Generation
```
metric_name: "blender_agent_script_generation_duration_ms"
description: "Time to generate safe scripts"
thresholds:
  warning: 5ms (p95)
  critical: 10ms (p95)
type: histogram
```

#### Parameter Validation
```
metric_name: "blender_agent_parameter_validation_duration_ms"
description: "Time to validate parameters"
thresholds:
  warning: 1ms (p95)
  critical: 2ms (p95)
type: histogram
```

#### Rate Limiting
```
metric_name: "blender_agent_rate_limit_check_duration_us"
description: "Time to check rate limits"
thresholds:
  warning: 500us (p95)
  critical: 1000us (p95)
type: histogram
```

### 2. Security Metrics

#### Attack Attempts
```
metric_name: "blender_agent_security_violations_total"
description: "Total security violations blocked"
labels:
  type: ["path_traversal", "code_injection", "parameter_bypass"]
  severity: ["low", "medium", "high"]
type: counter
```

#### Rate Limit Violations
```
metric_name: "blender_agent_rate_limit_violations_total"
description: "Total rate limit violations"
labels:
  user: <user_id>
  reason: ["too_many_requests", "exceeded_burst"]
type: counter
```

#### Validation Failures
```
metric_name: "blender_agent_validation_failures_total"
description: "Total validation failures"
labels:
  validator: ["path", "script", "parameter", "crs", "coordinate", "mesh"]
  error_type: ["invalid_input", "bounds_exceeded", "type_mismatch"]
type: counter
```

### 3. System Metrics

#### Resource Usage
```
metric_name: "blender_agent_memory_usage_bytes"
description: "Memory used by hardening system"
thresholds:
  warning: 100MB
  critical: 500MB
type: gauge
```

#### Cache Performance
```
metric_name: "blender_agent_cache_hits_total"
metric_name: "blender_agent_cache_misses_total"
description: "Validation cache performance"
thresholds:
  min_hit_rate: 80%
type: counter
```

---

## Alerting Rules

### Critical Alerts (Page On-Call)

#### Alert 1: High Error Rate
```
condition: error_rate > 1% for 5 minutes
severity: CRITICAL
action: Page on-call engineer
message: "Blender Agent error rate exceeded 1%: {value}%"
escalate: If not resolved in 15 minutes
```

#### Alert 2: Performance Degradation
```
condition: p95_latency > 10ms for 10 minutes
severity: CRITICAL
action: Page on-call engineer
message: "Blender Agent latency exceeded 10ms: {value}ms"
escalate: If not resolved in 20 minutes
```

#### Alert 3: Rate Limiting Cascade
```
condition: rate_limit_violations > 100 per minute
severity: CRITICAL
action: Page on-call engineer
message: "Possible DoS attack: {count} rate limit violations"
escalate: Immediately
```

#### Alert 4: Security Violation Spike
```
condition: security_violations increase > 500% in 5 minutes
severity: CRITICAL
action: Page security team
message: "Potential security attack detected: {count} violations"
escalate: Immediately to security
```

### High Alerts (Team Notification)

#### Alert 5: Moderate Error Rate
```
condition: error_rate > 0.5% for 10 minutes
severity: HIGH
action: Notify engineering team
message: "Elevated error rate: {value}%"
auto_action: Create incident ticket
```

#### Alert 6: Approaching Memory Limits
```
condition: memory_usage > 250MB
severity: HIGH
action: Notify ops team
message: "Memory usage approaching limit: {value}MB"
auto_action: Trigger scaling review
```

#### Alert 7: Cache Hit Rate Degradation
```
condition: cache_hit_rate < 70% for 30 minutes
severity: HIGH
action: Notify engineering team
message: "Cache performance degraded: {value}%"
auto_action: Trigger cache analysis
```

### Medium Alerts (Ticket Creation)

#### Alert 8: Slow Validation
```
condition: p95_latency > 5ms for 30 minutes
severity: MEDIUM
action: Create engineering ticket
message: "Validation latency higher than target: {value}ms"
auto_action: Add to performance optimization queue
```

#### Alert 9: Increased Rate Limiting
```
condition: rate_limit_violations > 10 per minute
severity: MEDIUM
action: Create monitoring ticket
message: "Rate limiting being triggered: {count}/min"
auto_action: Analyze user patterns
```

---

## Dashboard Configuration

### Dashboard 1: Overview Dashboard

**Purpose**: Executive/manager view of system health

```
Panels:
1. System Status (green/yellow/red)
2. Error Rate (last 24h graph)
3. Performance SLA Compliance (%)
4. Security Violations (last 24h counter)
5. Rate Limiting Events (last 24h counter)
6. Resource Usage (CPU, memory, disk)
7. Top Errors (pie chart)
8. User Activity (time series)
```

### Dashboard 2: Performance Dashboard

**Purpose**: Engineering team view

```
Panels:
1. Response Time Distribution (p50, p95, p99)
2. Throughput (operations/sec)
3. Memory Usage Over Time
4. Cache Performance (hit rate %)
5. Validation Types (breakdown pie)
6. Latency by Validator (bar chart)
7. Error Trends (line graph)
8. Load (current requests)
```

### Dashboard 3: Security Dashboard

**Purpose**: Security team view

```
Panels:
1. Security Violations (time series)
2. Attack Types (breakdown pie)
   - Path traversal attempts
   - Code injection attempts
   - Parameter bypass attempts
   - CRS injection attempts
3. Blocked Requests (counter)
4. Rate Limit Violations (time series)
5. Suspicious Activity (alerts)
6. Top Blocked Users (table)
7. Geographic Distribution (if applicable)
8. Timeline of Incidents (recent)
```

### Dashboard 4: Operations Dashboard

**Purpose**: On-call operations team

```
Panels:
1. System Health (status)
2. Active Alerts (list)
3. Recent Errors (table)
4. Resource Metrics (gauges)
5. Service Dependencies (status)
6. Incident Timeline (recent)
7. Deployment Status
8. Rollback Status
```

---

## Logging Strategy

### Log Levels

```
DEBUG:    Detailed diagnostic info (development only)
INFO:     General operational events
WARNING:  Unusual conditions (not errors)
ERROR:    Error conditions, should be investigated
CRITICAL: System failures, immediate action needed
```

### Log Formats

```json
{
  "timestamp": "2026-01-04T10:30:45.123Z",
  "level": "ERROR",
  "component": "SecurePathValidator",
  "event": "path_traversal_attempt",
  "message": "Path traversal detected in export path",
  "user_id": "user_123",
  "input": "/tmp/../../../etc/passwd",
  "action_taken": "request_rejected",
  "request_id": "req_abc123",
  "duration_ms": 2.5,
  "tags": ["security", "validation"]
}
```

### Log Collection

#### Blender Agent Logs
```
Location: S:\Stack Template\Modules\blender_agent\logs\
Files:
  - hardening.log       (Main hardening events)
  - security.log        (Security violations)
  - performance.log     (Performance metrics)
  - error.log          (Error events)
Retention: 90 days
Rotation: Daily at 00:00 UTC
```

#### Log Aggregation
```
System: ELK Stack (Elasticsearch, Logstash, Kibana)
Collection: Filebeat
Indexing: Daily indices
Retention: 30 days hot, 90 days cold storage
```

---

## Incident Response Integration

### When Alert Fires

```
1. Alert triggered in monitoring system
2. Notification sent to on-call engineer
   ├─ Slack message
   ├─ Phone call (if critical)
   └─ Email summary
3. Engineer acknowledges alert
4. Investigation begins
5. Actions taken:
   ├─ Review logs
   ├─ Check metrics
   ├─ Assess impact
   └─ Determine action (fix vs. rollback)
6. Resolution or escalation
7. Post-incident review
```

### Incident Classification

| Severity | Response Time | Escalation | Communication |
|----------|---------------|-----------|---------------|
| CRITICAL | 15 minutes | Level 1 → Level 4 | Immediate |
| HIGH | 1 hour | Level 2 → Level 3 | Within 15 min |
| MEDIUM | 4 hours | Level 2 | Within 1 hour |
| LOW | Next business day | L1/L2 | Daily update |

---

## Monitoring Setup Procedures

### Step 1: Metrics Export

```python
# In blender_agent/core/hardening.py

from prometheus_client import Counter, Histogram, Gauge

# Define metrics
path_validation_duration = Histogram(
    'blender_agent_path_validation_duration_ms',
    'Path validation time',
    buckets=[0.5, 1, 2, 5, 10]
)

security_violations = Counter(
    'blender_agent_security_violations_total',
    'Security violations blocked',
    ['violation_type']
)

# Export metrics
@app.route('/metrics')
def metrics():
    return generate_latest()
```

### Step 2: Dashboard Creation

```bash
# Grafana Dashboard
1. Create new dashboard
2. Import JSON from: MONITORING_DASHBOARDS.json
3. Configure data source: Prometheus
4. Set refresh interval: 30 seconds
5. Save dashboard
```

### Step 3: Alert Configuration

```bash
# Prometheus Alerting Rules
1. Create alerting_rules.yaml
2. Configure alert manager
3. Set notification channels (Slack, PagerDuty, email)
4. Test alert firing
5. Document run-books
```

### Step 4: Log Aggregation

```bash
# ELK Stack Setup
1. Deploy Elasticsearch cluster
2. Configure Logstash pipeline
3. Deploy Filebeat to servers
4. Create Kibana dashboards
5. Configure index lifecycle
```

---

## Health Checks

### Readiness Check

```bash
GET /health/ready
Response:
{
  "ready": true,
  "validators": {
    "path": "ok",
    "script": "ok",
    "parameter": "ok",
    "crs": "ok"
  }
}
```

### Liveness Check

```bash
GET /health/live
Response:
{
  "alive": true,
  "uptime_seconds": 86400,
  "memory_mb": 45
}
```

### Deep Health Check

```bash
GET /health/deep
Response:
{
  "status": "healthy",
  "components": {
    "cache": "ok",
    "database": "ok",
    "external_api": "ok"
  },
  "metrics": {
    "response_time_ms": 2.5,
    "error_rate": 0.001,
    "uptime_percent": 99.99
  }
}
```

---

## SLA Targets

### Availability

```
Target: 99.99% (52 minutes downtime per year)
Method: Uptime monitoring
Alert: If drops below 99.95%
```

### Performance

```
Response Time:
  p50: < 1ms
  p95: < 5ms  (Alert if > 5ms for 10 min)
  p99: < 10ms

Throughput:
  Target: > 1000 ops/sec
  Alert: If drops below 800 ops/sec
```

### Error Rate

```
Target: < 0.01% (1 in 10,000)
Alert: If exceeds 0.1% for 5 minutes
Critical: If exceeds 1% for 5 minutes
```

### Security

```
Attack Blocking: 100%
False Positives: < 0.1%
Response Time to Security Events: < 5 seconds
```

---

## Maintenance & Optimization

### Weekly Tasks

- [ ] Review error logs
- [ ] Analyze performance trends
- [ ] Check alert accuracy
- [ ] Verify backup integrity
- [ ] Update dashboards if needed

### Monthly Tasks

- [ ] Performance trend analysis
- [ ] Capacity planning review
- [ ] Alert rule optimization
- [ ] Dashboard refresh
- [ ] Team training (if needed)

### Quarterly Tasks

- [ ] Full system assessment
- [ ] Disaster recovery drill
- [ ] Security audit
- [ ] Infrastructure optimization
- [ ] SLA review

---

## Monitoring Contacts

| Role | Name | Contact | Availability |
|------|------|---------|--------------|
| On-Call | [Name] | [Phone] | 24/7 |
| Monitoring Lead | [Name] | [Contact] | Business hours |
| Security On-Call | [Name] | [Phone] | 24/7 |

---

**Monitoring Status**: Ready for Implementation
**Next Step**: Deploy monitoring infrastructure
**Estimated Setup Time**: 4-6 hours


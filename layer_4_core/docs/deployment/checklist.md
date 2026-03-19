# Production Deployment Checklist

Complete this checklist before deploying MaySkull to production.

## ✅ Pre-Deployment

### Security
- [ ] Secrets Manager configured with vault backend (HashiCorp/AWS/Azure)
- [ ] All API keys stored in secrets manager (not environment variables)
- [ ] TLS/SSL certificates configured
- [ ] Network security groups configured
- [ ] Authentication middleware enabled
- [ ] Rate limiting configured
- [ ] CORS policies defined

### Configuration
- [ ] Environment set to "production"
- [ ] Log level set to INFO or WARNING
- [ ] Error tracking configured (Sentry/Rollbar)
- [ ] Monitoring endpoints configured
- [ ] Health check endpoints configured
- [ ] Redis configured for distributed caching
- [ ] Database connection pool sized appropriately

### Compliance
- [ ] Run compliance verification
- [ ] Document compliance findings
- [ ] Configure audit logging
- [ ] Set up data retention policies
- [ ] Configure right-to-forget workflows
- [ ] Review privacy policy

```python
from mayskull.compliance import ComplianceVerifier

verifier = ComplianceVerifier()
report = verifier.generate_compliance_report()
print(report['overall_summary'])
```

### Performance
- [ ] Load testing completed (see benchmarks below)
- [ ] Database indexes created
- [ ] Caching strategy validated
- [ ] CDN configured for static assets
- [ ] Resource limits configured

### Observability
- [ ] Prometheus metrics exporter running
- [ ] Grafana dashboards imported
- [ ] Alert rules configured
- [ ] Distributed tracing enabled
- [ ] Log aggregation configured
- [ ] On-call rotation defined

### Disaster Recovery
- [ ] Backup schedule configured
- [ ] Backup restoration tested
- [ ] RTO/RPO defined and documented
- [ ] DR runbook created
- [ ] DR drill completed successfully

```python
from mayskull.deployment import DisasterRecoveryManager, BackupType

dr = DisasterRecoveryManager()
backup = dr.create_backup(BackupType.FULL)
print(f"Backup created: {backup['backup_id']}")
```

## ✅ Deployment

### Pre-Flight Checks
- [ ] All tests passing (unit, integration, e2e)
- [ ] Code review completed
- [ ] Security scan completed
- [ ] Dependencies updated
- [ ] Changelog updated
- [ ] Documentation updated

### Deployment Process
- [ ] Create deployment snapshot
- [ ] Deploy to staging first
- [ ] Run smoke tests on staging
- [ ] Monitor staging for 24 hours
- [ ] Deploy to production (canary first)
- [ ] Monitor canary deployment
- [ ] Roll out to remaining instances

```python
from mayskull.deployment import RollbackManager

rollback = RollbackManager()
snapshot = rollback.create_snapshot("v2.0.0", "Production deployment")
print(f"Snapshot ID: {snapshot.snapshot_id}")
```

### Canary Deployment
```python
from mayskull.routing import CanaryConfig, get_router

router = get_router()
config = CanaryConfig(
    stable_model="v1.9.0",
    canary_model="v2.0.0",
    canary_percent=5.0,  # Start with 5%
    error_threshold=0.05  # Rollback if >5% errors
)
```

### Post-Deployment
- [ ] Verify health checks
- [ ] Check error rates
- [ ] Monitor latency (P50, P95, P99)
- [ ] Verify cache hit rates
- [ ] Check database connections
- [ ] Review logs for errors
- [ ] Update status page

## ✅ Monitoring

### Key Metrics to Monitor

**Availability**
- Uptime > 99.9%
- Health check success rate > 99%
- Error rate < 0.1%

**Performance**
- P50 latency < 100ms
- P95 latency < 500ms
- P99 latency < 1000ms
- Cache hit rate > 80%

**Resources**
- CPU utilization < 70%
- Memory utilization < 80%
- Disk usage < 85%
- Database connections < 80% of pool

**Business Metrics**
- Requests per second
- Cost per request
- Model selection distribution
- Cache efficiency

### Alerts to Configure

**Critical Alerts** (PagerDuty)
```yaml
- name: High Error Rate
  condition: error_rate > 5%
  severity: critical
  
- name: Service Down
  condition: health_check_failures > 3
  severity: critical
  
- name: Database Connection Pool Exhausted
  condition: db_connections >= pool_size
  severity: critical
```

**Warning Alerts** (Slack)
```yaml
- name: Elevated Latency
  condition: p95_latency > 1000ms
  severity: warning
  
- name: Low Cache Hit Rate
  condition: cache_hit_rate < 70%
  severity: warning
  
- name: High Memory Usage
  condition: memory_percent > 85%
  severity: warning
```

## ✅ Scaling

### Horizontal Scaling
```yaml
# Kubernetes HPA
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: mayskull-core
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: mayskull-core
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Load Balancing
- [ ] Load balancer health checks configured
- [ ] Session affinity configured (if needed)
- [ ] Connection draining enabled
- [ ] SSL termination at load balancer

## ✅ Multi-Region (Optional)

If deploying multi-region:

```python
from mayskull.deployment import get_region_manager, RegionEndpoint, Region

manager = get_region_manager()

# Register regions
manager.register_region(RegionEndpoint(
    region=Region.US_EAST_1,
    endpoint_url="https://us-east.mayskull.ai",
    latency_ms=50
))

manager.register_region(RegionEndpoint(
    region=Region.EU_WEST_1,
    endpoint_url="https://eu-west.mayskull.ai",
    latency_ms=120
))

# Enable failover
manager.health_check_interval = 30
manager.failure_threshold = 3
```

Checklist:
- [ ] Primary region deployed
- [ ] Secondary regions deployed
- [ ] Cross-region replication configured
- [ ] Geo-routing configured
- [ ] Failover tested
- [ ] Data residency requirements met

## ✅ Post-Production

### Week 1
- [ ] Monitor metrics daily
- [ ] Review error logs
- [ ] Optimize cache settings
- [ ] Tune database queries
- [ ] Collect user feedback

### Month 1
- [ ] Conduct performance review
- [ ] Review cost efficiency
- [ ] Update documentation
- [ ] Plan optimization initiatives
- [ ] Conduct DR drill

### Ongoing
- [ ] Weekly performance reviews
- [ ] Monthly DR drills
- [ ] Quarterly compliance audits
- [ ] Annual security audits

## Benchmarks

### Expected Performance

**Single Instance**
- Throughput: 500-1000 RPS
- P95 Latency: < 200ms (with cache)
- Memory: 500MB baseline, 2GB under load
- CPU: 30-50% under normal load

**Scaled Deployment (10 instances)**
- Throughput: 5000-10000 RPS
- P95 Latency: < 200ms
- Cache Hit Rate: 85%+
- Error Rate: < 0.1%

### Load Testing Results

Run load tests before production:

```python
from tests.load import LoadTestSuite

suite = LoadTestSuite()

# Test 1000 concurrent users
results = suite.run_concurrent_load_test(
    concurrent_requests=1000,
    total_requests=100000
)

print(f"P95 Latency: {results['p95_latency_ms']}ms")
print(f"Success Rate: {results['success_rate']}%")
print(f"RPS: {results['requests_per_second']}")
```

## Troubleshooting

Common issues and solutions:

**High Latency**
- Check cache hit rate
- Review database query performance
- Check external API latency
- Verify resource utilization

**Memory Leaks**
- Review profiling data
- Check for circular references
- Monitor object creation rates
- Review cache eviction policies

**Cache Miss Storm**
- Implement cache warming
- Add request coalescing
- Review TTL settings
- Enable semantic caching

## Support

Need help? Contact:
- DevOps: ops@mayskull.ai
- Security: security@mayskull.ai
- On-call: [PagerDuty link]

---

**Ready to deploy?** Review this checklist with your team before proceeding.

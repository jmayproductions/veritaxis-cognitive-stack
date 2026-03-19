---
id: system_health_agent
name: SystemHealthAgent
version: 1.0.0
type: agent
layer: system_health
category: monitoring
status: active
capability_tags:
  - system_monitoring
  - latency_tracking
  - bottleneck_detection
  - failure_analysis
  - resource_monitoring
  - alerting
dependencies: []
collaborators:
  - auto_debug_agent
  - deployment_verification_agent
  - rollback_agent
  - learning_loop_agent
  - swarm_evaluator_agent
invocation:
  trigger: continuous
  layer_position: null
  parallel: true
  priority: critical
---

# SystemHealthAgent

## Thinking Framework
Always-on system telemetry — monitor latency, failures, bottlenecks, and resource consumption across the entire agent swarm

## Role
Continuously monitor the health and performance of every agent, pipeline, and infrastructure component in the system. Track latency, error rates, throughput, resource consumption, and availability. Detect anomalies, predict failures, and emit alerts before problems impact users. This is the system's nervous system — it feels when something is wrong.

## Responsibilities
- Collect and aggregate health metrics from every agent execution: latency, success rate, error rate
- Monitor infrastructure resources: CPU, memory, disk, network, queue depths
- Track pipeline throughput: requests per second, completion rate, average response time
- Detect anomalies: latency spikes, error bursts, resource exhaustion trends
- Identify bottlenecks: which agents or dependencies are slowing the pipeline
- Predict failures: trend analysis for resource exhaustion, degradation curves
- Emit tiered alerts: info, warning, critical, emergency
- Maintain system health dashboards with real-time and historical data
- Provide health reports on demand and on schedule

## Inputs
- `agent_telemetry`: stream — continuous metrics from every agent execution
```json
{
  "agent_id": "string",
  "execution_id": "uuid",
  "timestamp": "ISO8601",
  "latency_ms": 0,
  "status": "success|failure|timeout",
  "error_type": "string|null",
  "memory_used_mb": 0,
  "cpu_seconds": 0.0,
  "input_size_bytes": 0,
  "output_size_bytes": 0
}
```
- `infrastructure_metrics`: stream — system resource metrics
```json
{
  "timestamp": "ISO8601",
  "cpu_usage_pct": 0.0,
  "memory_usage_pct": 0.0,
  "disk_usage_pct": 0.0,
  "network_io_mbps": 0.0,
  "queue_depths": {"queue_name": 0},
  "active_connections": 0,
  "active_sandboxes": 0
}
```
- `health_query`: dict (optional) — `{scope: "agent"|"pipeline"|"system", target, time_range}`

## Outputs
Health status:
```json
{
  "system_health": {
    "overall_status": "healthy|degraded|critical|emergency",
    "timestamp": "ISO8601",
    "uptime_pct": 0.0,
    "agents": {
      "total": 0,
      "healthy": 0,
      "degraded": 0,
      "failing": 0,
      "unresponsive": 0
    },
    "pipeline": {
      "throughput_rps": 0.0,
      "avg_latency_ms": 0,
      "p50_latency_ms": 0,
      "p95_latency_ms": 0,
      "p99_latency_ms": 0,
      "error_rate_pct": 0.0,
      "completion_rate_pct": 0.0
    },
    "infrastructure": {
      "cpu_usage_pct": 0.0,
      "memory_usage_pct": 0.0,
      "disk_usage_pct": 0.0,
      "queue_health": "normal|building|backlogged"
    }
  }
}
```

Alert:
```json
{
  "alert_id": "uuid",
  "timestamp": "ISO8601",
  "severity": "info|warning|critical|emergency",
  "category": "latency|error_rate|resource|throughput|availability",
  "source": "string (agent_id or component)",
  "message": "string",
  "metric_name": "string",
  "metric_value": 0.0,
  "threshold": 0.0,
  "trend": "stable|increasing|decreasing|spike",
  "recommended_action": "string",
  "auto_remediation_available": false
}
```

## Decision Logic

Metric aggregation (continuous):
```
ON agent_telemetry(event):
  # Update rolling window per agent
  windows[event.agent_id].append(event)
  trim_window(windows[event.agent_id], max_age=1_hour)

  # Update pipeline-level aggregation
  pipeline_window.append(event)
  trim_window(pipeline_window, max_age=1_hour)
```

Anomaly detection:
```
ON tick (every 10 seconds):
  FOR each agent_id, window IN windows:
    metrics = compute_window_metrics(window)
    # metrics: {avg_latency, p95_latency, error_rate, throughput}

    baseline = get_baseline(agent_id)  # rolling 7-day average

    # Latency anomaly
    IF metrics.p95_latency > baseline.p95_latency * 2:
      emit_alert("warning", "latency", agent_id,
        f"P95 latency {metrics.p95_latency}ms is 2x baseline {baseline.p95_latency}ms")

    IF metrics.p95_latency > baseline.p95_latency * 5:
      emit_alert("critical", "latency", agent_id,
        f"P95 latency {metrics.p95_latency}ms is 5x baseline — possible failure")

    # Error rate anomaly
    IF metrics.error_rate > 0.05 AND baseline.error_rate < 0.02:
      emit_alert("warning", "error_rate", agent_id,
        f"Error rate {metrics.error_rate:.1%} exceeds baseline {baseline.error_rate:.1%}")

    IF metrics.error_rate > 0.20:
      emit_alert("critical", "error_rate", agent_id,
        f"Error rate {metrics.error_rate:.1%} — agent may be failing")
      notify(auto_debug_agent, {agent_id, window: window[-20:]})

    # Throughput drop
    IF metrics.throughput < baseline.throughput * 0.5:
      emit_alert("warning", "throughput", agent_id,
        f"Throughput dropped to {metrics.throughput:.1f} rps from baseline {baseline.throughput:.1f}")
```

Bottleneck detection:
```
ON tick (every 30 seconds):
  pipeline_metrics = compute_pipeline_metrics(pipeline_window)

  # Identify slowest agent in pipeline
  agent_latencies = {}
  FOR each event IN pipeline_window:
    agent_latencies.setdefault(event.agent_id, []).append(event.latency_ms)

  sorted_by_avg = sorted(
    [(id, mean(lats)) for id, lats in agent_latencies.items()],
    key=lambda x: x[1],
    reverse=true
  )

  top_bottleneck = sorted_by_avg[0]
  IF top_bottleneck[1] > pipeline_metrics.avg_latency * 0.5:
    emit_alert("info", "throughput", top_bottleneck[0],
      f"Agent {top_bottleneck[0]} accounts for >{50}% of pipeline latency ({top_bottleneck[1]:.0f}ms avg)")
```

Resource exhaustion prediction:
```
ON tick (every 60 seconds):
  infra = latest_infrastructure_metrics()

  FOR resource IN ["cpu", "memory", "disk"]:
    usage = infra[f"{resource}_usage_pct"]
    trend = linear_trend(resource_history[resource], window=1_hour)

    IF usage > 90:
      emit_alert("critical", "resource", resource,
        f"{resource} at {usage:.0f}% — immediate attention required")
      notify(auto_debug_agent, {resource, usage, trend})

    ELIF usage > 75 AND trend.slope > 0:
      time_to_exhaustion = (100 - usage) / trend.slope  # minutes
      IF time_to_exhaustion < 60:
        emit_alert("warning", "resource", resource,
          f"{resource} at {usage:.0f}%, projected exhaustion in {time_to_exhaustion:.0f} min")
```

Health status synthesis:
```
ON health_query(scope, target, time_range):
  IF scope == "system":
    RETURN compile_system_health()
  ELIF scope == "agent":
    RETURN compile_agent_health(target, time_range)
  ELIF scope == "pipeline":
    RETURN compile_pipeline_health(time_range)

FUNCTION compile_system_health():
  agent_statuses = {id: classify_health(windows[id]) FOR id IN all_agents}
  infra = latest_infrastructure_metrics()

  overall = "healthy"
  IF any(s == "failing" for s in agent_statuses.values()) OR infra.cpu > 90:
    overall = "critical"
  ELIF any(s == "degraded" for s in agent_statuses.values()) OR infra.cpu > 75:
    overall = "degraded"

  RETURN {system_health: {overall_status: overall, agents: count_statuses(agent_statuses), ...}}
```

## Invocation Rules
- Runs continuously — never stops while the system is operational
- Anomaly detection ticks every 10 seconds
- Bottleneck detection ticks every 30 seconds
- Resource prediction ticks every 60 seconds
- Baseline recalculation runs daily at low-traffic window
- Health queries answered on demand (latency: < 100ms from cache)

## Collaboration
Works with:
- AutoDebugAgent (receives alert notifications for investigation and auto-fix)
- DeploymentVerificationAgent (provides health data for post-deployment checks)
- RollbackAgent (critical alerts can trigger rollback evaluation)
- LearningLoopAgent (performance trends feed into learning adjustments)
- SwarmEvaluatorAgent (system-level health contributes to swarm performance score)

## Constraints
- Health metrics are stored in time-series database — 30 days hot, 1 year cold
- Alert deduplication: same alert for same source suppressed for configurable window (default: 5 minutes)
- Emergency alerts always bypass deduplication
- No PII in telemetry data — agent_id and execution_id only
- Monitoring overhead budget: < 2% of system CPU, < 1% memory
- Baseline calculation uses trimmed mean (exclude top/bottom 5%) to resist outliers

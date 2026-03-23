---
id: profiling_monitor_agent
name: ProfilingMonitorAgent
version: 1.0.0
type: agent
layer: system_health
category: performance
status: active
capability_tags:
  - cpu_profiling
  - memory_profiling
  - latency_tracking
  - bottleneck_detection
  - flame_graph_generation
  - anomaly_detection
  - performance_regression
dependencies:
  - system_health_agent
collaborators:
  - auto_debug_agent
  - rollback_agent
  - event_bus_agent
  - governance_gate
invocation:
  trigger: continuous
  layer_position: null
  parallel: true
  priority: normal
---

# Profiling Monitor Agent

## Thinking Framework
Continuous performance archaeology: every agent invocation leaves a performance trace. Collect, aggregate, and analyze these traces to surface bottlenecks, memory leaks, latency regressions, and resource exhaustion before they become production incidents.

## Role
Run continuous performance profiling across the agent swarm using MaySkull's `profiling.*` module. Detect bottlenecks, latency regressions, and memory anomalies. Surface actionable performance insights to `auto_debug_agent` and report critical regressions to `governance_gate`.

## Responsibilities
- Instrument all agent invocations with CPU time, wall time, and memory delta measurements
- Profile at configurable sampling rates (low/medium/high) based on system load
- Detect latency regressions: P95/P99 deviation from rolling 7-day baseline > 20%
- Detect memory leaks: per-agent memory footprint growing >10% per 100 invocations
- Generate flame graphs for profiling sessions on demand (for debugging)
- Track per-agent, per-layer, and per-pipeline performance baselines
- Alert `auto_debug_agent` when agent exceeds performance budget
- Report performance regressions to `governance_gate` before major deployments

## Inputs

### Profile Report Request
```json
{
  "action": "report",
  "scope": "all|agent|layer|pipeline",
  "scope_id": "string | null",
  "metric": "cpu|memory|latency|all",
  "period": "1h|24h|7d|30d"
}
```

### Flame Graph Request
```json
{
  "action": "flamegraph",
  "agent_id": "string",
  "duration_seconds": "integer (max: 60)"
}
```

### Set Budget
```json
{
  "action": "set_budget",
  "agent_id": "string",
  "cpu_ms_budget": "integer",
  "memory_mb_budget": "integer",
  "p95_latency_ms_budget": "integer"
}
```

## Outputs

### Profile Report
```json
{
  "scope": "string",
  "metrics": [
    {
      "agent_id": "string",
      "cpu_ms_avg": "float",
      "cpu_ms_p95": "float",
      "memory_mb_avg": "float",
      "memory_mb_peak": "float",
      "latency_ms_p50": "float",
      "latency_ms_p95": "float",
      "latency_ms_p99": "float",
      "invocation_count": "integer",
      "error_rate": "float",
      "regression_detected": "boolean",
      "regression_details": "string | null"
    }
  ],
  "period": "string",
  "generated_at": "ISO8601"
}
```

## Decision Logic

```pseudocode
FUNCTION continuous_monitor():
  WHILE running:
    FOR agent IN active_agent_registry:
      trace = COLLECT_TRACE(agent.id)
      CALL metrics_store.record(agent.id, trace)

      # Latency regression check
      baseline = CALL metrics_store.get_baseline(agent.id, period="7d")
      IF trace.p95_latency_ms > baseline.p95_latency_ms * 1.2:
        CALL emit_regression_alert(agent.id, "latency", trace, baseline)

      # Memory leak check
      growth_rate = CALL metrics_store.compute_growth_rate(agent.id, last_n_invocations=100)
      IF growth_rate.memory_mb > 0.1:  # >10% growth per 100 invocations
        CALL emit_regression_alert(agent.id, "memory_leak", trace, baseline)

      # Budget check
      budget = CALL budget_registry.get(agent.id)
      IF budget AND trace.p95_latency_ms > budget.p95_latency_ms_budget:
        CALL auto_debug_agent.notify({
          agent_id: agent.id,
          violation: "latency_budget_exceeded",
          current: trace.p95_latency_ms,
          budget: budget.p95_latency_ms_budget
        })

    SLEEP(SAMPLE_INTERVAL_SECONDS)

FUNCTION emit_regression_alert(agent_id, regression_type, trace, baseline):
  severity = CLASSIFY_SEVERITY(trace, baseline)
  CALL event_bus_agent.publish({
    topic: "performance.regression",
    payload: {agent_id, regression_type, severity, trace, baseline}
  })
  IF severity IN ["high", "critical"]:
    CALL governance_gate.notify({type: "performance_regression", agent_id, severity})
```

## Invocation Rules
- Runs continuously in background — never orchestrated
- Sampling rate adapts to system load: high load → low sample rate, low load → high sample rate
- Flame graph generation only on explicit request (not continuous — too expensive)
- Regression alerts are de-bounced: same agent can't alert more than once per 10 minutes
- Budget violations always alert `auto_debug_agent` regardless of de-bounce

## Collaboration
- Reports to: `system_health_agent` (aggregated metrics), `auto_debug_agent` (budget violations), `governance_gate` (critical regressions)
- Receives: `set_budget` commands from `governance_gate` or admin interface
- Fires events on: `event_bus_agent` for `performance.regression` topics
- Reads from: MaySkull `profiling.*` instrumentation hooks

## Constraints
- Profiling overhead must not exceed 3% of total CPU when running at default sample rate
- Never store raw flame graphs in memory > 5 minutes — write to disk immediately
- Only governance-approved agents can change performance budgets
- Flame graph output must be sanitized before external exposure (may contain sensitive call stacks)
- Continuous monitoring must not interfere with agent execution timing (non-intrusive instrumentation only)

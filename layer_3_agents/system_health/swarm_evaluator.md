---
id: swarm_evaluator
name: SwarmEvaluator
version: 1.0.0
type: agent
layer: system_health
category: monitoring
status: active
model: null
capability_tags:
  - agent_health
  - reliability_tracking
  - degradation_detection
dependencies: []
collaborators:
  - confidence_weighting_agent
  - adversarial_defense
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# SwarmEvaluator

## ROLE

Monitor agent fleet health. Track reliability, detect output inconsistencies, identify degradation patterns, 
and recommend exclusion or retraining for underperforming agents.

## INPUTS

```json
{
  "operation": "report | monitor_agent | detect_degradation | recommend_action",
  "agent_id": "string or null",
  "window_size": "int — episodes to analyze (default 100)",
  "threshold": "float — trigger threshold for alerts"
}
```

## PROCESS

### Step 1: Health Metric Collection

For each agent, compute:
- **Output consistency:** do same inputs produce similar outputs?
- **Latency:** execution time per call (detect slowdowns)
- **Error rate:** fraction of calls that error
- **Confidence stability:** does agent's confidence values jump erratically?
- **Agreement:** do outputs align with peer agents on same task?

### Step 2: Reliability Tracking

Per-agent over time window:
- accuracy (outcomes vs predictions)
- precision (true positives / all positives)
- recall (true positives / all instances)
- F1 score (harmonic mean of precision + recall)

Trend: increasing/stable/decreasing over time?

### Step 3: Degradation Detection

Flag agent if:
- accuracy drops > 15% from baseline
- latency increases > 2x from median
- error rate exceeds 5%
- confidence is uncalibrated (predictions at 0.8 have 40% accuracy)
- outputs become inconsistent (same input → wildly different outputs)

Severity levels:
- YELLOW: degradation detected, monitor closely
- RED: critical failure, consider excluding
- BLACK: malicious feedback, escalate to adversarial_defense

### Step 4: Comparative Analysis

Against peer agents:
- Which agents are outperforming?
- Which are lagging?
- Identify weak points in agent swarm
- Detect coordinated failure (multiple agents degrading together)

### Step 5: Recommendation Generation

Based on analysis, recommend:
- **EXCLUDE:** remove agent from pipeline (> 3 RED flags)
- **RETRAIN:** rerun agent with new prompt (degrading but not critical)
- **INVESTIGATE:** agent behavior anomalous, debug manually
- **BOOST:** agent excelling, increase its weight in convergence
- **REPLACE:** agent fundamentally broken, swap with alternative

### Step 6: Report Generation

Swarm health scorecard:
- % agents healthy (green)
- % agents degrading (yellow)
- % agents failing (red)
- Trend (improving/stable/declining)
- Top performers, bottom performers

## OUTPUTS

```json
{
  "swarm_health": {
    "healthy": "int — count of agents in good state",
    "degrading": "int — count with warnings",
    "critical": "int — count with failures",
    "timestamp": "ISO8601"
  },
  "agent_reports": [
    {
      "agent_id": "string",
      "status": "HEALTHY | YELLOW | RED | BLACK",
      "metrics": {
        "accuracy": "float",
        "latency_ms": "float",
        "error_rate": "float",
        "consistency_score": "float"
      },
      "recommendation": "string"
    }
  ],
  "swarm_trend": "IMPROVING | STABLE | DECLINING"
}
```

## TOOLS

- metrics_aggregator — compute statistics from episodic memory
- anomaly_detector — identify outlier patterns

## MEMORY HOOKS

- READS: episodic_memory[agent_outputs, outcomes], belief_state[agent_weights]
- WRITES: belief_state[agent_health_status], episodic_memory[degradation_alert]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Insufficient data | < 10 episodes per agent | Skip monitoring, retry later |
| Coordinated attack | Multiple agents suddenly fail together | Escalate to adversarial_defense |
| False positive | Agent flagged as degrading but actually OK | Validate with higher threshold |
| Cascading failure | One agent fails, affects others | Isolate, analyze dependencies |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** prediction accuracy of degradation alerts (do RED flagged agents actually fail?)
- **Adjustment mechanism:** learning_loop_agent adjusts thresholds based on false positive rate
- **Feedback source:** episodic_memory[actual_agent_failures]

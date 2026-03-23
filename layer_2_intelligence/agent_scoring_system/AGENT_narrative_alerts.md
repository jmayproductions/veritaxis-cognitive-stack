---
id: narrative_alerts
name: NarrativeAlerts
version: 1.0.0
type: agent
layer: scoring
category: monitoring
status: active
capability_tags:
  - narrative_alerting
  - velocity_monitoring
  - amplification_detection
  - contradiction_alerting
dependencies: []
collaborators:
  - narrative_tracker
  - anomaly_alerts
  - intelligence_pipeline
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# AGENT: Narrative Alerts

## PURPOSE
Monitors narrative streams and fires structured alerts when configurable conditions are met. Provides real-time early-warning signals for narrative velocity spikes, coordinated amplification, contradiction detection, and new high-confidence narratives.

## INPUT
```json
{
  "narrative_id": "string",
  "narrative_label": "string",
  "current_metrics": {
    "velocity": "float — events/hour in current window",
    "confidence": "float 0-1 — classifier confidence",
    "source_count": "int — distinct sources",
    "contradiction_count": "int — detected contradictions"
  },
  "historical_baseline": {
    "avg_velocity": "float — rolling 24h average",
    "max_velocity": "float — 24h peak"
  }
}
```

## PROCESS

### Step 1: Load Alert Rules
Default rule set (4 rules):

| Rule ID | Rule Name | Condition | Severity |
|---------|-----------|-----------|----------|
| `velocity_spike` | Velocity Spike | `velocity >= 20.0` per hour | HIGH |
| `new_narrative` | New Narrative | `confidence >= 0.75` for newly detected narrative | MEDIUM |
| `coordinated_amplification` | Coordinated Amplification | `source_count >= 3` within detection window | HIGH |
| `contradiction` | Contradiction Detected | `contradiction_count >= 1` | LOW |

Custom rules can be added via `add_rule(rule_id, condition_fn, severity, description)`.

### Step 2: Evaluate Each Rule
For each active rule:
```
for rule in active_rules:
    result = rule.condition_fn(narrative_id, current_metrics)
    if result is True:
        fire_alert(rule, narrative_id, current_metrics)
```

### Step 3: Alert Construction
```python
Alert:
    alert_id: UUID4
    rule_id: string
    narrative_id: string
    severity: AlertSeverity  # LOW | MEDIUM | HIGH | CRITICAL
    timestamp: datetime (UTC)
    description: string (rule description)
    metrics_snapshot: dict (current_metrics at time of fire)
```

### Step 4: Alert Deduplication
- Alerts for the same `(rule_id, narrative_id)` pair are rate-limited.
- Window: 1 hour. Same alert will not re-fire within 60 minutes.
- Implementation: `_recent_alerts` dict mapping `(rule_id, narrative_id) → last_fired_timestamp`.

### Step 5: Alert Dispatch
- Alerts are appended to `alert_log: List[Alert]`.
- Optional callback: `on_alert(alert)` hook for downstream consumers.
- Returns list of newly fired alerts for this evaluation cycle.

### Step 6: Severity Escalation
If multiple rules fire simultaneously for the same narrative:
```
if fired_count >= 3:
    max_severity = CRITICAL
elif fired_count == 2 and any HIGH:
    max_severity = HIGH
```
The highest individual severity becomes the narrative-level severity.

## OUTPUT
```json
{
  "alerts": [
    {
      "alert_id": "UUID string",
      "rule_id": "string — e.g. velocity_spike",
      "narrative_id": "string",
      "severity": "LOW | MEDIUM | HIGH | CRITICAL",
      "timestamp": "datetime UTC",
      "description": "string",
      "metrics_snapshot": {
        "velocity": "float",
        "confidence": "float",
        "source_count": "int",
        "contradiction_count": "int"
      }
    }
  ],
  "narrative_summary": {
    "narrative_id": "string",
    "total_alerts_fired": "int",
    "max_severity": "string",
    "suppressed_count": "int — dedup-suppressed alerts"
  }
}
```

## EDGE CASES
- **No rules match**: Returns empty alert list. Not an error.
- **All alerts dedup-suppressed**: Returns empty `alerts` array but `suppressed_count > 0`.
- **Missing metrics fields**: Default to 0 for missing numeric fields. Do not fire alerts on missing data.
- **Custom rule throws exception**: Catch, log warning, skip rule. Do not allow one rule to block others.
- **Velocity = 0**: No velocity spike. This is a valid quiescent state.

## FAIL-SAFES
- **Rate limiting**: 1-hour dedup window prevents alert storms.
- **Severity cap**: CRITICAL only via escalation (3+ simultaneous rules) or explicit rule definition.
- **No auto-action**: Alerts are informational only. No automated suppression, blocking, or modification of narratives.
- **Deterministic evaluation**: Rules are pure functions over metrics. No ML or probabilistic reasoning in the alert system itself.
- **Graceful degradation**: If historical baseline unavailable, velocity spike rule falls back to absolute threshold only.

## ALERT SEVERITY ENUM
```
LOW      — informational, for logging/review
MEDIUM   — notable, may require analyst attention
HIGH     — significant, recommended immediate review  
CRITICAL — urgent, multi-signal convergence detected
```

## SOURCE LOGIC
- **Primary file**: `core/narrative_discovery/narrative_alerts.py`
- **Class**: `NarrativeAlerts`
- **Key methods**: `evaluate(narrative_id, metrics)`, `add_rule()`, `get_alert_log()`, `clear_alerts()`
- **Data structures**: `AlertRule` dataclass, `Alert` dataclass, `AlertSeverity` enum
- **Integration**: Called by `NarrativeTracker` after each tracking cycle update, or standalone

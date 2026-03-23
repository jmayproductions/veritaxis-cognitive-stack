---
id: anomaly_alerts
name: AnomalyAlerts
version: 1.0.0
type: agent
layer: scoring
category: monitoring
status: active
capability_tags:
  - anomaly_detection
  - black_swan_detection
  - burst_detection
  - risk_banding
dependencies: []
collaborators:
  - narrative_alerts
  - intelligence_pipeline
  - swarm_evaluator
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# AGENT: Anomaly Alerts

## PURPOSE
Lightweight black-swan and burst detection service for the live OSINT pipeline. Evaluates one `GodTierOrchestrator` analysis result at a time against three anomaly detectors: risk-band threshold crossing, source burst rate, and coordinated keyword amplification. Fires structured alerts persisted to SQLite and surfaced via `/api/v3/alerts`. All thresholds are env-var configurable.

## INPUT
```json
{
  "item_id": "string",
  "source_name": "string — collector/source identifier",
  "title": "string — document title",
  "url": "string",
  "analysis": {
    "aggregate_assessment": {
      "integrity_band": "string — Low|Medium|High|Critical",
      "confidence": "float",
      "total_issues_found": "int",
      "key_themes": ["string"],
      "keywords": ["string"]
    },
    "status": "string"
  }
}
```
Called via `evaluate_result(item_id, source_name, title, url, analysis)`.

## PROCESS

### Configuration (env-var overridable)
| Variable | Default | Description |
|----------|---------|-------------|
| `ANOMALY_ALERT_RISK_BANDS` | `"High,Critical"` | Bands that trigger risk-band alerts |
| `ANOMALY_BURST_THRESHOLD` | `8` | Max items/source within window before burst alert |
| `ANOMALY_BURST_WINDOW_MINUTES` | `30` | Rolling window for burst detection |
| `ANOMALY_COORDINATION_THRESHOLD` | `5` | Min distinct sources for coordination alert |
| `ANOMALY_COORDINATION_WINDOW_MINUTES` | `60` | Rolling window for coordination detection |

### Detector 1: Risk-Band Alert
```python
band = analysis["aggregate_assessment"]["integrity_band"]
if band in ALERT_RISK_BANDS:
    severity = "critical" if band == "Critical" else "warning"
    fire alert(type="risk_band", ...)
```

### Detector 2: Burst Detection
```python
# Append current timestamp to per-source ring buffer
_source_timestamps[source_name].append(now)
# Prune entries older than BURST_WINDOW_MINUTES
prune(_source_timestamps[source_name], cutoff=now - window)
recent_count = len(_source_timestamps[source_name])

if recent_count >= BURST_THRESHOLD:
    fire alert(type="burst", severity="warning")
    _source_timestamps[source_name] = []  # Reset to avoid alert flooding
```
- Ring buffer per source, in-memory across calls within the same process.

### Detector 3: Coordination Detection
```python
keywords = agg.get("key_themes") or agg.get("keywords", [])
# Check only top 5 keywords

for kw in keywords[:5]:
    _keyword_sources[kw_lower][source_name] = now
    prune(_keyword_sources[kw_lower], cutoff=now - window)
    active_sources = _keyword_sources[kw_lower]

    if len(active_sources) >= COORDINATION_THRESHOLD:
        fire alert(type="coordination", severity="critical")
        _keyword_sources[kw_lower] = {}  # Reset to avoid flooding
```
- Tracks `keyword → {source_name: last_seen_timestamp}`.

### Alert Construction
```json
{
  "alert_id": "UUID4",
  "alert_type": "risk_band | burst | coordination",
  "severity": "info | warning | critical",
  "source_name": "string | null",
  "title": "string",
  "description": "string",
  "metadata": {},
  "acknowledged": false,
  "created_at": "ISO UTC datetime"
}
```

### Persistence
- Alerts written to SQLite table `anomaly_alerts` via `DatabaseAdapter`.
- Indexed on `(acknowledged, created_at DESC)` for efficient unacknowledged alert queries.

## OUTPUT
Returns `List[Dict]` — list of all alerts fired for this item (0-3 possible per call):
```json
[
  {
    "alert_id": "UUID",
    "alert_type": "risk_band",
    "severity": "critical",
    "source_name": "BBC",
    "title": "[Critical] Headline text",
    "description": "...",
    "metadata": {"item_id": "...", "band": "Critical", "confidence": 0.95},
    "acknowledged": false,
    "created_at": "2025-01-01T12:00:00Z"
  }
]
```
Empty list = no anomalies detected.

## SEVERITY MAPPING
| Alert Type | Severity |
|-----------|----------|
| risk_band = "Critical" | critical |
| risk_band = "High" | warning |
| burst | warning |
| coordination | critical |

## EDGE CASES
- **Band not in ALERT_RISK_BANDS**: No risk-band alert. No action.
- **First item from source**: Burst count = 1. Threshold not crossed. No burst alert.
- **Burst window expired**: Old timestamps pruned. Counter resets naturally.
- **Keyword with no prior sources**: Coordination count = 1. Threshold not crossed.
- **Missing key_themes AND keywords**: No coordination check for this item.
- **keywords is string not list**: Handled — single string wrapped in list.
- **DatabaseAdapter unavailable**: Alerts not persisted but still returned to caller.

## FAIL-SAFES
- **Anti-flood resets**: Both burst and coordination detectors reset their state after firing to prevent repeated alerts per cycle.
- **Module-level state**: `_source_timestamps` and `_keyword_sources` are process-level singletons — state persists across multiple `evaluate_result()` calls automatically.
- **Independent detectors**: All 3 detectors run per call regardless of each other's results.
- **DB failure isolation**: Persistence wrapped in try/except — alert firing not blocked by DB errors.
- **Top-5 keyword cap**: Coordination check limited to 5 keywords per item to prevent noise.

## SOURCE LOGIC
- **Primary file**: `backend/services/anomaly_alerts.py`
- **Pattern**: Module-level function (not a class) — `evaluate_result(item_id, source_name, title, url, analysis)`
- **SQLite table**: `anomaly_alerts` (created on first DB connection)
- **In-memory state**: `_source_timestamps: Dict[str, List[datetime]]`, `_keyword_sources: Dict[str, Dict[str, datetime]]`
- **Dependencies**: `backend.storage.database_adapter.DatabaseAdapter` (optional)
- **Called from**: `IntelligencePipeline._run_god_tier_batch()` after each GodTier analysis

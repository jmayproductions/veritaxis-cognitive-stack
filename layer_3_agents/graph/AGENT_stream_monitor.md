---
id: stream_monitor
name: StreamMonitor
version: 1.0.0
type: agent
layer: graph
category: monitoring
status: active
capability_tags:
  - stream_monitoring
  - osint_health
  - throughput_dashboard
dependencies: []
collaborators:
  - feed_scheduler
  - ingest_router
  - swarm_evaluator
invocation:
  trigger: startup
  layer_position: null
  parallel: false
  priority: low
---

# AGENT: Stream Monitor

## PURPOSE
Real-time health and throughput dashboard for the OSINT sensor grid. Tracks per-collector status, item counts, error streaks, and fires structured alerts when a collector crosses the consecutive-error threshold. Exposes a dashboard dict consumed by the analyst UI and IntelligencePipeline status endpoint.

## INPUT

### record_success(name, item_count)
```json
{ "name": "string — collector name", "item_count": "int" }
```

### record_error(name, error)
```json
{ "name": "string", "error": "string — error message" }
```

### record_items(items)
```json
{ "items": ["SensorItem — list of collected items"] }
```

## PROCESS

### Initialization
```python
StreamMonitor(alert_threshold_errors=5)
→ _collectors: Dict[str, CollectorHealth] = {}
→ _recent_items: deque(maxlen=10000)
→ _alert_threshold: int = 5
→ _alerts: List[Dict] = []
```

### record_success(name, item_count)
```python
health.last_success = UTC now
health.total_items += item_count
health.items_last_hour += item_count
health.consecutive_errors = 0   # Reset streak
health.status = "healthy"
```

### record_error(name, error)
```python
health.last_error = error
health.consecutive_errors += 1

if consecutive_errors >= alert_threshold:
    health.status = "error"
    _raise_alert(name, error)   # Severity: "high"
else:
    health.status = "degraded"
```

### _raise_alert(name, error)
```python
alert = {
    "collector": name,
    "error": error,
    "timestamp": UTC ISO,
    "severity": "high"
}
_alerts.append(alert)
log warning
```
- Alert list is unbounded but `get_dashboard()` returns only last 20.

### record_items(items)
```python
for item in items:
    _recent_items.appendleft({
        "id": item.item_id,
        "source": item.source_name,
        "type": item.source_type,
        "time": UTC ISO
    })
```
- `deque(maxlen=10000)` — oldest items auto-evicted.

### CollectorHealth States
| Status | Condition |
|--------|-----------|
| `idle` | Registered but no poll recorded yet |
| `healthy` | Last poll succeeded |
| `degraded` | 1 to (threshold-1) consecutive errors |
| `error` | ≥ threshold consecutive errors |

### Auto-registration
Calling `record_success()` or `record_error()` on an unregistered name automatically calls `register_collector(name)` first. No pre-registration required.

## OUTPUT

### get_dashboard()
```json
{
  "collectors": {
    "rss": {
      "status": "healthy | degraded | error | idle",
      "total_items": "int",
      "items_last_hour": "int",
      "last_success": "ISO datetime | null",
      "last_error": "string | null",
      "consecutive_errors": "int"
    }
  },
  "total_recent": "int — items in 10k ring buffer",
  "alerts": [
    {
      "collector": "string",
      "error": "string",
      "timestamp": "ISO datetime",
      "severity": "high"
    }
  ]
}
```
Note: `alerts` returns the most recent 20 entries.

## EDGE CASES
- **Alert threshold = 1**: First error immediately fires alert and sets status to "error".
- **Error streak resets on success**: Any successful poll resets `consecutive_errors = 0` and status to "healthy".
- **items_last_hour not time-windowed**: Field is a simple additive counter per session, not a true 60-minute sliding window.
- **deque overflow**: Items beyond 10,000 are silently evicted (FIFO).
- **No polls yet**: Status = "idle", all counters = 0, timestamps = null.

## FAIL-SAFES
- **No external dependencies**: Pure Python. No imports that can fail (only `collections.deque`, `datetime`).
- **Alert cap in output**: `get_dashboard()` returns `_alerts[-20:]` — UI never receives unbounded alert history.
- **Auto-register on first use**: Prevents KeyError on first `record_success`/`record_error` for unknown collector.
- **Thread-safe for read**: `get_dashboard()` reads only — no write contention. Not thread-safe for concurrent writes (single async pipeline context assumed).

## SOURCE LOGIC
- **Primary file**: `core/osint_sensor_grid/stream_monitor.py`
- **Class**: `StreamMonitor`
- **Data structure**: `CollectorHealth` dataclass
- **Key methods**: `register_collector()`, `record_success()`, `record_error()`, `record_items()`, `get_dashboard()`
- **Internal**: `_raise_alert()`
- **Called from**: `IntelligencePipeline._on_sensor_items()` via `self.monitor.record_items(items)`

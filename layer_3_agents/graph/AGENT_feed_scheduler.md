---
id: feed_scheduler
name: FeedScheduler
version: 1.0.0
type: agent
layer: graph
category: routing
status: active
capability_tags:
  - feed_scheduling
  - osint_polling
  - apscheduler
dependencies: []
collaborators:
  - osint_collectors
  - ingest_router
  - stream_monitor
invocation:
  trigger: startup
  layer_position: null
  parallel: false
  priority: normal
---

# AGENT: Feed Scheduler

## PURPOSE
APScheduler-based polling orchestrator that drives continuous OSINT collection. Registers collectors (RSS, Twitter, Telegram, Reddit, YouTube), polls each at its configured interval, and dispatches `SensorItem` batches to a registered downstream callback (typically `IntelligencePipeline._on_sensor_items`). Falls back to a basic asyncio round-robin loop when APScheduler is unavailable.

## INPUT

### At registration
```json
{
  "name": "string — collector key (rss | twitter | telegram | reddit | youtube)",
  "collector": "collector instance — any object with async collect_all() → List[SensorItem]"
}
```

### At runtime
Triggered internally by schedule intervals. No external input per cycle.

## PROCESS

### Default Polling Intervals

| Collector | Interval |
|-----------|----------|
| `rss` | 300 s (5 min) |
| `twitter` | 120 s (2 min) |
| `telegram` | 300 s (5 min) |
| `reddit` | 600 s (10 min) |
| `youtube` | 1800 s (30 min) |
| (custom) | 600 s default |

### Initialization
```python
FeedScheduler()
→ collectors = {}
→ stats = SchedulerStats()
→ _on_items callback = None
```

### Registration
```python
register_collector(name, collector_instance)
→ stores in self.collectors[name]
→ initializes stats.per_collector[name] = 0
```

### Callback Registration
```python
on_items(async_callback)
→ stored as self._on_items
→ called with List[SensorItem] after every successful poll
```

### Start Sequence
```
if APScheduler available:
    AsyncIOScheduler.start()
    for each collector:
        add_job(_poll_collector, IntervalTrigger(seconds=interval), id=f"sensor_{name}")
else:
    asyncio.create_task(_fallback_loop())
        → round-robin all collectors every 60s
```

### Poll Cycle (per collector)
```python
async _poll_collector(name, collector):
    items = await collector.collect_all()
    stats.total_polls += 1
    stats.total_items_collected += len(items)
    stats.per_collector[name] += len(items)
    stats.last_poll = UTC now

    if items and _on_items callback registered:
        await _on_items(items)
```
- On error: `stats.errors += 1`, log error, continue other collectors.

### Stop
```python
stop()
→ _running = False
→ APScheduler.shutdown(wait=False) if active
```

## OUTPUT

### get_stats()
```json
{
  "total_items": "int — cumulative items dispatched",
  "total_polls": "int — total poll cycles completed",
  "errors": "int — failed polls",
  "last_poll": "ISO datetime | null",
  "started_at": "ISO datetime | null",
  "per_collector": {
    "rss": "int",
    "twitter": "int",
    "telegram": "int",
    "reddit": "int",
    "youtube": "int"
  },
  "running": "bool"
}
```

## EDGE CASES
- **APScheduler not installed**: Fallback asyncio loop runs all collectors sequentially every 60s, ignoring per-collector intervals.
- **No collectors registered**: No jobs added. Scheduler starts but does nothing.
- **No callback registered**: Items collected but silently discarded (no `_on_items` call).
- **Collector raises exception**: Caught per-poll. Error counted. Other collectors' next poll unaffected.
- **start() called while running**: Warning logged. Returns immediately without double-starting.
- **Custom collector names**: Looked up in `DEFAULT_INTERVALS` — unknown names default to 600s.

## FAIL-SAFES
- **Per-collector error isolation**: Exception in one collector's poll does not block others.
- **APScheduler fallback**: Never crashes on missing optional dependency.
- **replace_existing=True**: APScheduler jobs use `replace_existing=True` — safe to re-register without duplicates.
- **Async-safe**: All public methods and poll cycle are `async`. No blocking I/O on event loop.
- **Stats accumulation**: Counters are additive, never reset. Provides monotonic history.

## SOURCE LOGIC
- **Primary file**: `core/osint_sensor_grid/feed_scheduler.py`
- **Class**: `FeedScheduler`
- **Data structures**: `SchedulerStats` dataclass, `CollectorType` enum
- **Key methods**: `register_collector()`, `on_items()`, `start()`, `stop()`, `get_stats()`, `_poll_collector()`
- **Dependencies**: `apscheduler` (optional), all 5 collector classes

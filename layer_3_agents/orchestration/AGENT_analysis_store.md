---
id: analysis_store
name: AnalysisStore
version: 1.0.0
type: agent
layer: orchestration
category: persistence
status: active
capability_tags:
  - analysis_storage
  - sqlite_persistence
  - result_retrieval
dependencies: []
collaborators:
  - intelligence_pipeline
  - unified_orchestrator
invocation:
  trigger: event_driven
  layer_position: null
  parallel: false
  priority: normal
---

# AGENT: Analysis Store

## PURPOSE
Thin SQLite persistence layer for `GodTierOrchestrator` analysis results. Provides indexed storage by timestamp and risk band, enabling filtered retrieval for analyst dashboards and review queues. Degrades gracefully to a no-op when `DatabaseAdapter` is unavailable.

## INPUT

### save_result
```json
{
  "item_id": "string — source SensorItem ID",
  "source_name": "string",
  "source_type": "string",
  "title": "string",
  "url": "string",
  "collected_at": "ISO datetime string",
  "analysis": {
    "aggregate_assessment": {
      "integrity_band": "string",
      "confidence": "float"
    },
    "status": "string",
    "...": "full GodTierOrchestrator result dict"
  }
}
```

### get_results
```json
{
  "limit": "int (default 50)",
  "risk_band": "string | null — optional filter"
}
```

### get_result
```json
{ "result_id": "string — UUID" }
```

## PROCESS

### Schema
```sql
CREATE TABLE IF NOT EXISTS analysis_results (
    result_id    TEXT PRIMARY KEY,
    item_id      TEXT,
    source_name  TEXT,
    source_type  TEXT,
    title        TEXT,
    url          TEXT,
    collected_at TEXT,
    analyzed_at  TEXT NOT NULL,
    status       TEXT,
    risk_band    TEXT,        -- extracted from aggregate_assessment.integrity_band
    confidence   REAL,        -- extracted from aggregate_assessment.confidence
    payload      TEXT NOT NULL  -- full JSON of analysis dict
)

INDEX idx_ar_analyzed_at ON analysis_results (analyzed_at DESC)
INDEX idx_ar_risk_band   ON analysis_results (risk_band)
```

### save_result(item_id, source_name, source_type, title, url, collected_at, analysis)
```python
result_id = UUID4()
analyzed_at = UTC now ISO

extracted from analysis:
  status    = analysis.get("status", "COMPLETE")
  risk_band = aggregate_assessment.get("integrity_band", "unknown")
  confidence = float(aggregate_assessment.get("confidence", 0.0))
  payload   = json.dumps(analysis)

INSERT INTO analysis_results (...) VALUES (...)
return result_id
```
- Returns UUID even if DB unavailable (no write, just returns ID for caller tracking).

### get_results(limit=50, risk_band=None)
```sql
-- Without filter:
SELECT result_id, item_id, source_name, source_type, title, url,
       collected_at, analyzed_at, status, risk_band, confidence
FROM analysis_results
ORDER BY analyzed_at DESC
LIMIT $limit

-- With risk_band filter:
WHERE risk_band = $risk_band
```
Returns list of dicts (no `payload` column — use `get_result` for full data).

### get_result(result_id)
```sql
SELECT * FROM analysis_results WHERE result_id = $result_id
```
Returns single dict with full `payload` JSON parsed back to dict.

## OUTPUT

### save_result → str
UUID string (generated regardless of write success).

### get_results → List[Dict]
```json
[
  {
    "result_id": "UUID",
    "item_id": "string",
    "source_name": "string",
    "source_type": "string",
    "title": "string",
    "url": "string",
    "collected_at": "ISO datetime",
    "analyzed_at": "ISO datetime",
    "status": "string",
    "risk_band": "string",
    "confidence": "float"
  }
]
```

### get_result → Dict | None
Full row including `payload` as parsed dict.

## EDGE CASES
- **DatabaseAdapter not importable**: `AnalysisStore` initializes but `_db = None`. All writes are no-ops. `get_results` returns `[]`. `get_result` returns `None`.
- **DB init fails**: Same as above — degrades to no-op with warning log.
- **confidence field not a valid float**: `float()` cast may throw. Caller should ensure analysis dict is well-formed.
- **Duplicate result_id**: UUID4 collision is astronomically unlikely. No `INSERT OR REPLACE` guard.
- **payload too large**: No size limit enforced. SQLite TEXT is only limited by `max_page_count`. Very large analyses (10KB+) will persist normally.
- **risk_band filter unknown value**: Returns empty list. Not an error.

## FAIL-SAFES
- **UUID always returned**: `save_result` always generates and returns a UUID regardless of DB state. Callers using the result_id for cross-reference can proceed safely.
- **No-op on DB unavailability**: Never raises to caller. Logs warning at init.
- **payload serialization**: `json.dumps(analysis, default=str)` — non-serializable objects (e.g. datetime) are string-converted.
- **DB init wrapped**: `_ensure_schema()` called only if `DatabaseAdapter` init succeeded.

## SOURCE LOGIC
- **Primary file**: `backend/storage/analysis_store.py`
- **Class**: `AnalysisStore`
- **SQLite table**: `analysis_results` (auto-created on init)
- **Key methods**: `save_result()`, `get_results()`, `get_result()`
- **Dependencies**: `backend.storage.database_adapter.DatabaseAdapter` (optional)
- **Called from**: `IntelligencePipeline._run_god_tier_batch()` after each GodTier result

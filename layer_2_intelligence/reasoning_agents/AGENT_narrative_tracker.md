---
id: narrative_tracker
name: NarrativeTracker
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - narrative_tracking
  - lifecycle_monitoring
  - drift_detection
  - contradiction_tracking
dependencies: []
collaborators:
  - narrative_classifier
  - narrative_alerts
  - convergence_engine
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Narrative Tracker

## PURPOSE
Persistent narrative lifecycle management. Tracks discovered narratives over time, measuring velocity (growth rate), sentiment drift, actor linkage evolution, and contradictions between narratives. Maintains a registry of active narratives with temporal snapshots for trend analysis.

## INPUT
```json
{
  "classification": {
    "cluster_topic_id": "int",
    "primary_frame": "NarrativeFrame enum value",
    "confidence": "float",
    "keywords": ["string"],
    "actors": ["string"],
    "label": "string"
  },
  "source_names": ["string — sources promoting this narrative"],
  "doc_count": "int — number of new documents (default: 1)"
}
```

## PROCESS

### Step 1: Matching Existing Narrative
Search for an existing narrative with:
- **Same primary_frame** (must match exactly)
- **Significant keyword overlap**: `overlap >= max(2, len(target_keywords) * 0.3)`
  - At least 2 overlapping keywords, OR
  - At least 30% of the new classification's keywords.

### Step 2a: Update Existing Narrative
If match found:
- Increment `document_count` by `doc_count`.
- Update `last_updated` to UTC now.
- Update `confidence` = `max(existing, new)`.
- Merge keywords (append new, skip duplicates).
- Merge source names (append new, skip duplicates).
- Append snapshot: `{time: ISO, doc_count: total, confidence: current}`.
- Recalculate velocity.

### Step 2b: Create New Narrative
If no match:
- Generate `narrative_id`: `"narr-{topic_id}-{YYYYMMDDHHMMSS}"`.
- Initialize all fields from classification.
- Set `document_count = doc_count`.
- Create first snapshot.

### Step 3: Velocity Calculation
```
hours = max((last_snapshot_time - first_snapshot_time).total_seconds() / 3600, 0.01)
velocity_per_hour = total_document_count / hours
```
- At least 2 snapshots needed; otherwise velocity = 0.0.
- Minimum 0.01 hours to prevent division by zero.

### Step 4: Contradiction Marking
- `mark_contradiction(narr_a_id, narr_b_id)`: Bidirectional linking.
- Appends each narrative's ID to the other's `contradicts` list.
- Duplicate-safe (checks before appending).

### Step 5: Active Narrative Filtering
- `get_active(max_age_hours=72)`: Returns narratives updated within last N hours.
- Default window: 72 hours.

### Step 6: Top Velocity Ranking
- `get_top_velocity(top_n=10)`: Returns active narratives sorted by `velocity_per_hour` descending.

## OUTPUT
```json
{
  "narrative_id": "string — narr-{topic_id}-{timestamp}",
  "label": "string — narrative label",
  "primary_frame": "string — NarrativeFrame value",
  "confidence": "float 0-1",
  "keywords": ["string"],
  "actors": ["string"],
  "first_seen": "datetime UTC",
  "last_updated": "datetime UTC",
  "document_count": "int",
  "velocity_per_hour": "float",
  "sentiment_trend": "float -1 to +1",
  "contradicts": ["string — narrative_ids"],
  "promoting_sources": ["string — source names"],
  "snapshots": [
    {
      "time": "ISO datetime",
      "doc_count": "int",
      "confidence": "float"
    }
  ]
}
```

## EDGE CASES
- **First update for a frame**: Always creates new narrative (no existing match possible).
- **Only 1 snapshot**: Velocity = 0.0 (insufficient data for rate calculation).
- **Keyword overlap < 2**: Even 100% match on a single keyword won't trigger merge. New narrative created.
- **Same frame, different keywords**: Creates separate narrative (considered distinct subtopic).
- **Contradiction self-reference**: Not prevented but harmless (narrative lists itself in contradicts).
- **High-frequency updates**: Snapshots accumulate indefinitely. No pruning mechanism.

## FAIL-SAFES
- **Anti-hallucination**: Velocity is purely mathematical. No predicted/estimated values.
- **Snapshot integrity**: Each update creates a timestamped snapshot — full audit trail.
- **Bidirectional contradictions**: Both sides always updated.
- **Export**: `export_json()` serializes entire registry. Default `str` serializer handles datetime.
- **No data loss on merge**: Keywords and sources are always appended, never replaced.

## SOURCE LOGIC
- **Primary file**: `core/narrative_discovery/narrative_tracker.py`
- **Class**: `NarrativeTracker`
- **Key methods**: `update()`, `get_active()`, `get_top_velocity()`, `mark_contradiction()`, `export_json()`, `_find_matching()`, `_update_velocity()`
- **Data structure**: `TrackedNarrative` dataclass
- **Matching threshold**: `max(2, len(keywords) * 0.3)` keyword overlap
- **Default activity window**: 72 hours

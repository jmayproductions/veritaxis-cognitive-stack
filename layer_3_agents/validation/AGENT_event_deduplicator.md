---
id: event_deduplicator
name: EventDeduplicator
version: 1.0.0
type: agent
layer: validation
category: analysis
status: active
capability_tags:
  - event_deduplication
  - event_merging
  - source_consolidation
dependencies: []
collaborators:
  - event_extractor
  - event_graph_writer
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Event Deduplicator

## PURPOSE
Merges duplicate event mentions into canonical events using embedding similarity. When the same real-world event is reported by 14 outlets, this agent collapses them into one canonical event with 14 source references, merged actor lists, and increasing confidence.

## INPUT
```json
{
  "events": [
    {
      "event_id": "string — UUID[:12]",
      "event_type": "string — military_action | diplomatic | economic | political | humanitarian | other",
      "description": "string — event description (max 500 chars)",
      "actors": ["string"],
      "location": "string",
      "date_text": "string",
      "parsed_date": "datetime | null",
      "source_doc_id": "string",
      "source_name": "string",
      "confidence": "float"
    }
  ],
  "config": {
    "model_name": "string — embedding model (default: 'all-MiniLM-L6-v2')",
    "similarity_threshold": "float — merge threshold (default: 0.80)"
  }
}
```

## PROCESS

### Step 1: Model Initialization
- Load `SentenceTransformer(model_name)` (default: `all-MiniLM-L6-v2`).
- If unavailable, treat every event as unique (no deduplication).
- Initialize `_canonical` list and `_canonical_embeddings` array.

### Step 2: Batch Embedding
- Extract description text from all raw events.
- Encode all descriptions in single batch: `model.encode(descriptions, convert_to_numpy=True)`.

### Step 3: Per-Event Deduplication
For each `(event, embedding)` pair:

#### Step 3a: Similarity Match
- If canonical embeddings exist:
  - Compute cosine similarity against all canonical event embeddings:
    ```
    sims = dot(canonical_embeddings, event_embedding) / (norms * norm + 1e-9)
    ```
  - If `max(sims) >= threshold` (default: `0.80`):
    - Merge into matched canonical event.

#### Step 3b: Merge Logic
When merging into existing canonical:
- `source_count += 1`
- Append `source_name` to sources list (if not already present).
- Append `event_id` to `raw_event_ids` list.
- Merge actors: append new actors not already present.
- **Confidence boost**: `confidence = min(confidence + 0.05, 0.99)`
  - Each confirming source adds +0.05 confidence.
  - Hard cap at 0.99 (never reaches 1.0).

#### Step 3c: New Canonical Event
If no match:
- Create `CanonicalEvent` from raw event.
- `canonical_id`: `"ev-{event_id}"`.
- Append embedding to `_canonical_embeddings` array.

### Step 4: Semantic Search
- `search(query, top_n=5)`:
  - Encode query string.
  - Compute cosine similarity against all canonical embeddings.
  - Return top N with similarity > 0.3.

## OUTPUT
```json
{
  "canonical_events": [
    {
      "canonical_id": "string — ev-{id}",
      "event_type": "string",
      "description": "string",
      "actors": ["string — merged from all sources"],
      "location": "string",
      "date": "datetime | null",
      "source_count": "int — number of reporting sources",
      "sources": ["string — source names"],
      "raw_event_ids": ["string — original event IDs"],
      "confidence": "float — boosted per confirming source (max 0.99)",
      "metadata": {}
    }
  ],
  "dedup_stats": {
    "raw_events_in": "int",
    "canonical_events_out": "int",
    "dedup_ratio": "float"
  }
}
```

## EDGE CASES
- **No embedder**: Every event becomes its own canonical (no deduplication). Explicitly documented behavior.
- **Similar events, different types**: Still merged if descriptions are similar enough. Type comes from first event.
- **Confidence approaching 0.99**: Each merge adds 0.05 but capped at 0.99. 20+ sources won't push above.
- **Empty descriptions**: Produces valid but low-information embeddings. May merge with other empty events.
- **Single event input**: Returns one canonical event (no merging needed).
- **Actor deduplication**: New actors only added if not already in list (string equality check).

## FAIL-SAFES
- **Anti-hallucination**: Merging is purely mathematical (embedding cosine sim). No content generation.
- **Confidence ceiling**: Hard cap at 0.99 — system never claims certainty.
- **Source tracking**: All contributing sources preserved in `sources` and `raw_event_ids`.
- **Epsilon guard**: `1e-9` in denominator prevents division by zero.
- **Threshold**: 0.80 is conservative for events — reduces false merges.

## SOURCE LOGIC
- **Primary file**: `core/event_intelligence/event_deduplicator.py`
- **Class**: `EventDeduplicator`
- **Key methods**: `deduplicate()`, `get_events()`, `search()`, `_find_match()`, `_merge()`, `_raw_to_canonical()`
- **Data structure**: `CanonicalEvent` dataclass
- **Default model**: `all-MiniLM-L6-v2`
- **Default threshold**: `0.80`
- **Confidence increment**: `+0.05` per confirming source, max `0.99`

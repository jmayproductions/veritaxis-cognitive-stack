---
id: event_graph_writer
name: EventGraphWriter
version: 1.0.0
type: agent
layer: graph
category: persistence
status: active
capability_tags:
  - event_graph
  - knowledge_graph_write
  - canonical_event_persistence
dependencies:
  - graph_writer
collaborators:
  - event_extractor
  - graph_queries
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Event Graph Writer

## PURPOSE
Writes canonical events into the knowledge graph by converting `CanonicalEvent` objects to `ResolvedEntity` nodes and creating `ExtractedRelation` edges linking actors to events. Delegates all actual graph writes to `GraphWriter`. Provides an event-centric view of the knowledge graph, complementing the entity-centric `GraphWriter`.

## INPUT
```json
{
  "events": [
    {
      "canonical_id": "string — unique event identifier",
      "description": "string — event description (first 100 chars used as node name)",
      "event_type": "string",
      "location": "string",
      "date": "datetime | null",
      "actors": ["string — names of involved actors"],
      "sources": ["string — source names"],
      "source_count": "int",
      "confidence": "float 0-1",
      "raw_event_ids": ["string — source raw event IDs"]
    }
  ]
}
```
Input: `CanonicalEvent` list from `EventDeduplicator`.

## PROCESS

### Step 1: Event Node Construction
For each `CanonicalEvent`, construct a `ResolvedEntity` with:
```python
ResolvedEntity(
    canonical_id = event.canonical_id,
    canonical_name = event.description[:100],   # Truncated
    entity_type = EntityType.EVENT,
    aliases = [],
    mention_count = event.source_count,
    source_doc_ids = event.raw_event_ids,
    metadata = {
        "event_type": event.event_type,
        "location": event.location,
        "date": event.date.isoformat() if event.date else "",
        "sources": event.sources,
        "confidence": event.confidence
    }
)
```
Then: `GraphWriter.write_entities([entity])`

### Step 2: Actor-Event Edge Construction
For each actor in `event.actors`:
```python
actor_id = safe_id(actor)        # alphanumeric + underscores, max 50 chars
actor_node_id = f"actor-{actor_id}"

ExtractedRelation(
    source_entity_id = actor_node_id,
    target_entity_id = event.canonical_id,
    relation_type = RelationType.MENTIONED_WITH,  # Actor → MENTIONED_WITH → Event
    confidence = event.confidence,
    evidence_text = event.description[:300],
    metadata = {"event_type": event.event_type}
)
```
Then: `GraphWriter.write_relations([rel])`

### safe_id(text)
```python
return "".join(c if c.isalnum() else "_" for c in text.lower())[:50]
```

### Step 3: Stats
```python
self._written += count   # cumulative across all write_events() calls
```

## OUTPUT

### write_events(events) → int
Returns count of events written.

### get_stats()
```json
{
  "events_written": "int — cumulative total",
  "graph_available": "bool — whether GraphWriter is connected"
}
```

## EDGE CASES
- **No graph writer provided**: `write_events()` logs warning, returns 0. No error raised.
- **GraphWriter backend = "none"**: Writes silently succeed but store nothing.
- **Actor name with special chars**: `safe_id()` normalizes to alphanumeric+underscores. "John P. Smith" → "actor-john_p__smith".
- **Actor node not pre-existing**: Node `actor-{id}` created implicitly via `write_relations`. If `GraphWriter` uses Neo4j MATCH, relation write may silently fail if actor node doesn't exist. Safe with NetworkX: edge creates nodes automatically.
- **Empty actors list**: No edges written. Only event node written.
- **event.date is None**: `date` metadata field = empty string.
- **description > 100 chars**: Truncated to 100 for canonical_name. Full description stored in metadata.

## FAIL-SAFES
- **Thin wrapper pattern**: All writes delegate to GraphWriter. No independent storage.
- **Evidence truncation**: `evidence_text` capped at 300 chars.
- **Relation type fixed**: Always `MENTIONED_WITH` for actor-event edges. Avoids type inference errors.
- **Graceful import**: `graph_intelligence` module wrapped in try/except at import. If unavailable, `GRAPH_AVAILABLE = False` and writes become no-ops.

## SOURCE LOGIC
- **Primary file**: `core/event_intelligence/event_graph_writer.py`
- **Class**: `EventGraphWriter`
- **Key methods**: `write_events(List[CanonicalEvent]) → int`, `get_stats() → Dict`
- **Internal**: `_write_event_node()`, `_write_event_edges()`, `_safe_id()`
- **Dependencies**: `CanonicalEvent` from event_deduplicator, `GraphWriter`, `ResolvedEntity`, `EntityType.EVENT`, `ExtractedRelation`, `RelationType.MENTIONED_WITH`

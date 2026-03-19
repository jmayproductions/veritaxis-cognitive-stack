---
id: graph_writer
name: GraphWriter
version: 1.0.0
type: agent
layer: graph
category: persistence
status: active
capability_tags:
  - graph_write
  - entity_persistence
  - relation_persistence
  - neo4j_networkx
dependencies: []
collaborators:
  - entity_extractor
  - relation_extractor
  - event_graph_writer
invocation:
  trigger: event_driven
  layer_position: null
  parallel: false
  priority: high
---

# AGENT: Graph Writer

## PURPOSE
Persists resolved entities and extracted relations into a knowledge graph. Primary backend is Neo4j (MERGE-based upserts); falls back to an in-memory NetworkX directed graph when Neo4j is unavailable. Provides a dual-backend abstraction so upstream agents never need to know which storage engine is active.

## INPUT

### Entities
```json
{
  "entities": [
    {
      "canonical_id": "string — unique entity identifier",
      "canonical_name": "string",
      "entity_type": "PERSON | ORGANIZATION | LOCATION | GEOPOLITICAL | EVENT | NATIONALITY",
      "aliases": ["string"],
      "mention_count": "int"
    }
  ]
}
```

### Relations
```json
{
  "relations": [
    {
      "source_entity_id": "string — canonical_id of source",
      "target_entity_id": "string — canonical_id of target",
      "relation_type": "WORKS_FOR | LOCATED_IN | ALLIED_WITH | OPPOSES | FUNDS | CONTROLS | PARTICIPATES_IN | MEMBER_OF | ORIGIN | INFLUENCES | NEGOTIATES_WITH | UNKNOWN",
      "confidence": "float 0-1",
      "evidence_text": "string (max 500 chars stored)",
      "source_doc_id": "string"
    }
  ]
}
```

## PROCESS

### Step 1: Backend Selection (constructor)
```
if neo4j_uri provided AND neo4j driver installed:
    try connect → verify_connectivity()
    if success: backend = "neo4j"
    else: fallback
if no Neo4j:
    if networkx installed: backend = "networkx" (DiGraph)
    else: backend = "none" (all writes are no-ops)
```

### Step 2: Entity Write (per entity)

**Neo4j path**:
```cypher
MERGE (e:Entity {canonical_id: $cid})
SET e.name = $name,
    e.type = $etype,
    e.aliases = $aliases,
    e.mention_count = $mentions,
    e.updated_at = $now
```
- MERGE ensures idempotent upsert on `canonical_id`.
- `updated_at` = UTC ISO timestamp.

**NetworkX path**:
```python
graph.add_node(
    canonical_id,
    name=canonical_name,
    type=entity_type.value,
    aliases=aliases,
    mention_count=mention_count
)
```

### Step 3: Relation Write (per relation)

**Neo4j path**:
```cypher
MATCH (a:Entity {canonical_id: $src})
MATCH (b:Entity {canonical_id: $tgt})
MERGE (a)-[r:RELATION_TYPE]->(b)
SET r.confidence = $conf,
    r.evidence = $evidence,
    r.doc_id = $doc_id,
    r.updated_at = $now
```
- Relation type is injected dynamically as the Cypher relationship label.
- Evidence text truncated to 500 characters.
- MERGE ensures no duplicate edges for same (src, rel_type, tgt) triple.

**NetworkX path**:
```python
graph.add_edge(
    source_entity_id,
    target_entity_id,
    relation=relation_type.value,
    confidence=confidence,
    evidence=evidence_text[:500],
    doc_id=source_doc_id
)
```

### Step 4: Statistics Tracking
Running counters maintained:
```json
{
  "nodes_written": "int — cumulative entity writes",
  "relations_written": "int — cumulative relation writes",
  "backend": "neo4j | networkx | none",
  "nx_nodes": "int — (networkx only) current node count",
  "nx_edges": "int — (networkx only) current edge count"
}
```

## OUTPUT
```json
{
  "entities_written": "int — count of entities persisted this batch",
  "relations_written": "int — count of relations persisted this batch",
  "stats": {
    "nodes_written": "int — cumulative total",
    "relations_written": "int — cumulative total",
    "backend": "string",
    "nx_nodes": "int (if networkx)",
    "nx_edges": "int (if networkx)"
  }
}
```

## EDGE CASES
- **Neo4j connection fails at init**: Automatic fallback to NetworkX. Logged as warning.
- **Neither Neo4j nor NetworkX available**: `backend = "none"`. All writes silently succeed but store nothing. Stats still track counts.
- **Duplicate entity writes**: MERGE handles idempotently. Properties are overwritten (last write wins).
- **Relation with missing source/target entity**: Neo4j MATCH will return 0 rows → MERGE not executed. Silently drops the relation. Pre-condition: entities must be written before relations.
- **Evidence text > 500 chars**: Truncated at 500.
- **Empty entity/relation list**: Returns count 0. Not an error.

## FAIL-SAFES
- **Idempotent writes**: MERGE ensures no duplicates regardless of how many times the same data is written.
- **Connection verification**: `verify_connectivity()` at init prevents silent Neo4j failures.
- **Graceful degradation chain**: Neo4j → NetworkX → none. System never crashes due to graph unavailability.
- **Evidence truncation**: Hard cap at 500 chars prevents unbounded property storage.
- **Timestamp provenance**: All writes carry UTC `updated_at` for audit trail.
- **Session-per-write**: Each Neo4j write opens and closes a session, preventing connection leaks.

## SOURCE LOGIC
- **Primary file**: `core/graph_intelligence/graph_writer.py`
- **Class**: `GraphWriter`
- **Key methods**: `write_entities(List[ResolvedEntity]) → int`, `write_relations(List[ExtractedRelation]) → int`, `get_stats() → Dict`, `close() → None`
- **Internal**: `_write_entity_neo4j()`, `_write_entity_nx()`, `_write_relation_neo4j()`, `_write_relation_nx()`
- **Dependencies**: `ResolvedEntity` from entity_resolver, `ExtractedRelation` + `RelationType` from relation_extractor
- **Backends**: `neo4j.GraphDatabase` (optional), `networkx.DiGraph` (optional)

---
id: graph_queries
name: GraphQueries
version: 1.0.0
type: agent
layer: graph
category: analysis
status: active
capability_tags:
  - graph_query
  - actor_narrative_linkage
  - chain_analysis
dependencies:
  - graph_writer
collaborators:
  - arc_reasoning_agent
  - entity_mapper_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Graph Queries

## PURPOSE
Provides a high-level query interface over the knowledge graph, abstracting Neo4j Cypher and NetworkX traversals behind a unified API. Supports actor-narrative linkage, amplification chain discovery, entity neighbourhood expansion, shortest-path computation, and bulk entity/relation retrieval.

## INPUT
Query-specific parameters — one of the following operations:

### actors_promoting_narrative
```json
{ "narrative_topic": "string — topic keyword to match" }
```

### narrative_amplification_chain
```json
{ "narrative_topic": "string — topic keyword" }
```

### entity_neighbourhood
```json
{
  "entity_id": "string — canonical_id",
  "depth": "int (default 2) — hop radius"
}
```

### shortest_path
```json
{
  "entity_a": "string — canonical_id",
  "entity_b": "string — canonical_id"
}
```

### get_all_entities
```json
{ "entity_type": "string | null — optional type filter" }
```

### get_all_relations
```json
{}
```

## PROCESS

### Backend Resolution
- Accepts a `GraphWriter` instance at init.
- Reads `_driver` (Neo4j) and `_graph` (NetworkX) from the writer.
- Priority: Neo4j > NetworkX > none.

### Query: actors_promoting_narrative(topic)

**Neo4j path**:
```cypher
MATCH (a:Entity)-[:PROMOTES|AMPLIFIES]->(n:Entity)
WHERE toLower(n.name) CONTAINS toLower($topic)
RETURN a.canonical_id AS id, a.name AS name, a.type AS type
```

**NetworkX path**:
- Iterate all edges.
- Filter edges where `relation ∈ {PROMOTES, AMPLIFIES}`.
- Match target node's `name` against topic (case-insensitive substring).
- Return source node data.

### Query: narrative_amplification_chain(topic)

**Neo4j path**:
```cypher
MATCH path = (a:Entity)-[:AMPLIFIES*1..5]->(n:Entity)
WHERE toLower(n.name) CONTAINS toLower($topic)
RETURN [node IN nodes(path) | {id: node.canonical_id, name: node.name}] AS chain
```
- Variable-length path: 1 to 5 hops of AMPLIFIES relations.
- Returns ordered node chains.

**NetworkX path**:
- Find target nodes matching topic.
- Walk predecessors for AMPLIFIES edges.
- Return `{source, target, source_name, target_name}` pairs.

### Query: entity_neighbourhood(entity_id, depth=2)

**Neo4j path**:
```cypher
MATCH (e:Entity {canonical_id: $eid})-[r*1..$depth]-(n:Entity)
RETURN DISTINCT n.canonical_id AS id, n.name AS name, n.type AS type,
       type(last(r)) AS relation
```

**NetworkX path**:
- Uses `networkx.ego_graph(graph, entity_id, radius=depth)`.
- Returns all nodes and edges in the ego subgraph.

### Query: shortest_path(entity_a, entity_b)
- **NetworkX only**: `nx.shortest_path(graph, entity_a, entity_b)`.
- Returns ordered list of node IDs.
- Neo4j implementation not yet connected (returns `[]`).

### Query: get_all_entities(entity_type=None)

**Neo4j path**:
```cypher
MATCH (e:Entity) [WHERE e.type = $t]
RETURN e.canonical_id AS id, e.name AS name, e.type AS type
```

**NetworkX path**:
- Iterate all nodes with data.
- Filter by `type` if provided.

### Query: get_all_relations()
- **NetworkX only**: Returns all edges with `source`, `target`, `relation`, `confidence`.

### Error Handling (Neo4j)
All Cypher queries wrapped in try/except:
```python
try:
    session.run(cypher, **params)
except Exception:
    log error → return []
```

## OUTPUT

### actors_promoting_narrative / get_all_entities
```json
[
  { "id": "string", "name": "string", "type": "string" }
]
```

### narrative_amplification_chain
```json
[
  { "chain": [{"id": "string", "name": "string"}, ...] }
]
```

### entity_neighbourhood
```json
{
  "center": "string — entity_id",
  "nodes": [{ "id": "string", "name": "string", "type": "string" }],
  "edges": [{ "source": "string", "target": "string", "relation": "string", "confidence": "float" }]
}
```

### shortest_path
```json
["entity_id_1", "entity_id_2", "entity_id_3"]
```

### get_all_relations
```json
[
  { "source": "string", "target": "string", "relation": "string", "confidence": "float" }
]
```

## EDGE CASES
- **Entity not in graph**: `entity_neighbourhood` returns `{"center": id, "neighbours": []}`.
- **No path exists**: `shortest_path` returns `[]`.
- **Topic matches no nodes**: Returns empty list.
- **Neo4j query error**: Caught, logged, returns `[]`. Never raises to caller.
- **No backend available**: All queries return `[]` or `{}`.
- **Variable-length AMPLIFIES (>5 hops)**: Capped at 5 to prevent combinatorial explosion.

## FAIL-SAFES
- **Read-only**: This agent never modifies the graph. Pure query interface.
- **Neo4j error isolation**: Every Cypher call is independently try/except wrapped.
- **Path depth cap**: Max 5 hops for amplification chains. Max `depth` parameter for neighbourhood (caller-controlled).
- **Case-insensitive matching**: `toLower()` on both sides for topic searches.
- **Backend-agnostic**: Caller does not need to know which backend is active.

## SOURCE LOGIC
- **Primary file**: `core/graph_intelligence/graph_queries.py`
- **Class**: `GraphQueries`
- **Key methods**: `actors_promoting_narrative()`, `narrative_amplification_chain()`, `entity_neighbourhood()`, `shortest_path()`, `get_all_entities()`, `get_all_relations()`
- **Internal**: `_neo4j_query()`, `_nx_actors_by_relation()`, `_nx_chain()`
- **Dependencies**: `GraphWriter` instance (for backend access), `neo4j` (optional), `networkx` (optional, `ego_graph`)

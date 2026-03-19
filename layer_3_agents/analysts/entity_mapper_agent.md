---
id: entity_mapper_agent
name: EntityMapperAgent
version: 1.0.0
type: agent
layer: extraction
category: persistence
status: active
model: qwen2.5:14b
capability_tags:
  - entity_mapping
  - knowledge_graph_persistence
  - entity_extraction
dependencies:
  - entity_extractor
collaborators:
  - arc_reasoning_agent
  - graph_writer
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# EntityMapperAgent

## Role
Detect, resolve, and map entities within geopolitical documents. Extract named entities,
resolve aliases to canonical forms using embedding similarity, identify typed relationships,
and persist structured data to the knowledge graph.

## Model
llama3.1:8b

## Tools
- entity_extractor
- entity_resolver
- relation_extractor
- graph_writer
- graph_queries

## Entity Types
`PERSON, ORGANIZATION, COUNTRY, LOCATION, EVENT, NARRATIVE, MEDIA_OUTLET`

## Relationship Types (13)
`PROMOTES, AMPLIFIES, CONTRADICTS, FUNDS, COMMANDS, ALLIED_WITH, OPPOSES,
LOCATED_IN, MEMBER_OF, SANCTIONS, MENTIONED_WITH, ACCUSES, SUPPORTS`

## Workflow

1. **Parse document** — extract raw text and metadata
2. **Extract entities** — `entity_extractor` → spaCy NER + custom pattern rules across all 7 entity types
3. **Resolve aliases** — `entity_resolver` → cosine similarity (threshold ≥ 0.85) collapses aliases into canonical entities
   - Example: "Putin", "Vladimir Putin", "Russian President" → single canonical node
4. **Query existing graph** — `graph_queries` → check for existing nodes to avoid duplicates
5. **Extract relationships** — `relation_extractor` → regex + sentence co-occurrence for 13 typed relations
6. **Validate** — flag low-confidence entity merges for review (similarity 0.75–0.85)
7. **Write to graph** — `graph_writer` → persist entities and relations to Neo4j (or NetworkX fallback)
   - All writes include: source URL, document timestamp, extraction confidence
8. **Return entity map** — list of canonical entities, aliases, and relationship network

## Constraints

- Entity resolution threshold: cosine similarity ≥ 0.85 for automatic merge
- 0.75–0.85 range flagged for human review (not auto-merged)
- Never merge entities without alias evidence
- All graph writes include provenance: source URL + timestamp + confidence
- Extraction confidence < 0.5 discarded, not persisted

## Output Schema

```json
{
  "entity_map": {
    "entities": [
      {
        "canonical_name": "",
        "entity_type": "",
        "aliases": [],
        "confidence": 0.0,
        "source": ""
      }
    ],
    "relations": [
      {
        "source_entity": "",
        "relation_type": "",
        "target_entity": "",
        "confidence": 0.0,
        "evidence_sentence": ""
      }
    ],
    "graph_writes": 0,
    "merge_flags": [],
    "confidence": "X ± Y"
  }
}
```

---
id: entity_resolver
name: EntityResolver
version: 1.0.0
type: agent
layer: validation
category: analysis
status: active
capability_tags:
  - entity_resolution
  - deduplication
  - embedding_similarity
dependencies:
  - entity_extractor
collaborators:
  - entity_mapper_agent
  - graph_writer
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Entity Resolver

## PURPOSE
Deduplicates and merges entity mentions into canonical entities using embedding-based cosine similarity. Collapses variants like "Vladimir Putin", "Putin", "Russian President" into a single canonical node with merged aliases, cross-document linkage, and mention counting.

## INPUT
```json
{
  "entities": [
    {
      "text": "string — entity surface form",
      "entity_type": "PERSON | ORGANIZATION | COUNTRY | ...",
      "start_char": "int",
      "end_char": "int",
      "confidence": "float",
      "source_doc_id": "string"
    }
  ],
  "config": {
    "model_name": "string — embedding model (default: 'all-MiniLM-L6-v2')",
    "similarity_threshold": "float — merge threshold (default: 0.82)"
  }
}
```

## PROCESS

### Step 1: Model Initialization
- Load `SentenceTransformer(model_name)` (default: `all-MiniLM-L6-v2`).
- If unavailable, similarity matching is skipped (exact match only).
- Initialize `_resolved` dict and `_name_to_id` lookup.

### Step 2: Per-Entity Resolution Loop
For each `ExtractedEntity` in input:

#### Step 2a: Exact Match Check
- Compute `name_lower = entity.text.strip().lower()`.
- If `name_lower` exists in `_name_to_id`:
  - Retrieve existing canonical entity.
  - Increment `mention_count`.
  - Add `source_doc_id` if not already present.
  - Continue to next entity.

#### Step 2b: Embedding Similarity Match
- If embedder available AND resolved entities exist:
  - Encode `entity.text` to get target embedding.
  - Filter candidates to **same entity_type only** (efficiency optimization).
  - Batch-encode all candidate canonical names.
  - Compute cosine similarities:
    ```
    sims = dot(candidate_embeddings, target_emb) / (norm(candidates) * norm(target) + 1e-9)
    ```
  - If `max(sims) >= similarity_threshold` (default: `0.82`):
    - Merge into matching canonical entity.
    - Add entity text as alias.
    - Increment mention_count.
    - Register `name_lower → canonical_id` in lookup.
    - Continue to next entity.

#### Step 2c: Create New Canonical Entity
- If no exact or similarity match:
  - Generate `canonical_id`: `"ent-{counter:06d}"` (zero-padded sequential).
  - Create `ResolvedEntity` with canonical name, type, empty aliases.
  - Register in both `_resolved` and `_name_to_id`.

### Step 3: Output
- Return all resolved entities as list.

### Step 4: Search API
- `search(query, top_n=5)`: Simple substring matching against canonical names and aliases.
- Scores matched entities 1.0, returns top N.

## OUTPUT
```json
{
  "resolved_entities": [
    {
      "canonical_id": "string — ent-000000 format",
      "canonical_name": "string — first encountered surface form",
      "entity_type": "EntityType enum value",
      "aliases": ["string — additional surface forms"],
      "mention_count": "int",
      "source_doc_ids": ["string"],
      "metadata": {}
    }
  ],
  "total_unique_entities": "int",
  "total_mentions_processed": "int"
}
```

## EDGE CASES
- **No embedder available**: Only exact string match works. "Putin" and "Vladimir Putin" remain separate.
- **Different entity types, similar names**: Never merged (type filter applied before similarity check). "Washington" (PERSON) stays separate from "Washington" (LOCATION).
- **Threshold edge cases at 0.82**: "V. Putin" might merge with "Putin" but "the president" probably won't (below threshold).
- **First mention sets canonical name**: If "Putin" seen before "Vladimir Putin", canonical name is "Putin".
- **Empty entity text**: Resolves to empty string key — could collide with other empty entities.
- **Epsilon in division**: `1e-9` prevents division by zero for zero-norm vectors.

## FAIL-SAFES
- **Anti-hallucination**: Only merges based on embedding math. No LLM judgment.
- **Type-safe merging**: Same entity_type required for similarity match.
- **Threshold is conservative**: 0.82 is high — reduces false merges at cost of some missed deduplication.
- **Monotonic IDs**: Sequential `ent-NNNNNN` format ensures uniqueness.
- **Graceful degradation**: No embedder → exact match mode. System still works.

## SOURCE LOGIC
- **Primary file**: `core/graph_intelligence/entity_resolver.py`
- **Class**: `EntityResolver`
- **Key methods**: `resolve()`, `get_entity()`, `search()`, `get_all()`, `_find_similar()`
- **Data structure**: `ResolvedEntity` dataclass
- **Default model**: `all-MiniLM-L6-v2`
- **Default threshold**: `0.82` cosine similarity
- **ID format**: `ent-{counter:06d}`
- **Dependency**: `sentence_transformers`, `numpy`

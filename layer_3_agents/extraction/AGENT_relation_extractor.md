---
id: relation_extractor
name: RelationExtractor
version: 1.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - relation_extraction
  - typed_relations
  - entity_linking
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

# AGENT: Relation Extractor

## PURPOSE
Extracts typed directed relationships between resolved entities using verb-pattern matching on a per-sentence basis, with co-occurrence fallback for entity pairs that lack explicit relational language.

## INPUT
```json
{
  "text": "string — raw document text",
  "entities": [
    {
      "canonical_id": "string",
      "canonical_name": "string",
      "entity_type": "EntityType enum value",
      "aliases": ["string"]
    }
  ],
  "doc_id": "string — document identifier (optional)"
}
```

## PROCESS

### Step 1: Entity Mention Discovery
- For each resolved entity, check if `canonical_name.lower()` OR any alias appears in `text.lower()`.
- Build `entity_mentions` list: `[(canonical_id, entity)]`.

### Step 2: Sentence Splitting
- Split text using regex: `(?<=[.!?])\s+`
- Filter sentences shorter than 10 characters.

### Step 3: Per-Sentence Entity Pair Analysis
For each sentence:
1. Find which entities are present (by checking `canonical_name.lower()` and aliases against `sent_lower`).
2. If fewer than 2 entities in sentence, skip.
3. For each unique entity pair `(A, B)` where `i < j`:

   **Step 3a: Pattern-Based Extraction** — Check sentence against these verb pattern rules (in order):

   | Regex Pattern | Relation Type |
   |--------------|---------------|
   | `(?:promote\|push\|spread\|propagat)` | PROMOTES |
   | `(?:amplif\|boost\|echo\|retweet\|share)` | AMPLIFIES |
   | `(?:contradict\|deny\|refute\|counter)` | CONTRADICTS |
   | `(?:fund\|financ\|sponsor\|bankroll)` | FUNDS |
   | `(?:command\|order\|direct\|instruct)` | COMMANDS |
   | `(?:ally\|alliance\|partner\|coalition)` | ALLIED_WITH |
   | `(?:oppose\|resist\|fight\|combat\|confront)` | OPPOSES |
   | `(?:locat\|based in\|headquarter\|situate)` | LOCATED_IN |
   | `(?:member\|part of\|belong\|affiliate)` | MEMBER_OF |
   | `(?:sanction\|embargo\|restrict\|ban)` | SANCTIONS |
   | `(?:accus\|blam\|charg\|indict)` | ACCUSES |
   | `(?:support\|back\|endors\|defend)` | SUPPORTS |

   - First pattern match wins. Confidence: `0.70`.
   - Evidence: original sentence text (max 300 chars).

   **Step 3b: Co-occurrence Fallback**
   - If no pattern matches, emit `MENTIONED_WITH` relation.
   - Confidence: `0.40`.
   - Evidence: sentence text (max 300 chars).

### Step 4: Batch Processing
- `extract_batch()` iterates over multiple texts, accumulating all relations.

## OUTPUT
```json
{
  "relations": [
    {
      "source_entity_id": "string — canonical ID of source entity",
      "target_entity_id": "string — canonical ID of target entity",
      "relation_type": "PROMOTES | AMPLIFIES | CONTRADICTS | FUNDS | COMMANDS | ALLIED_WITH | OPPOSES | LOCATED_IN | MEMBER_OF | SANCTIONS | MENTIONED_WITH | ACCUSES | SUPPORTS",
      "confidence": "float — 0.70 (pattern) or 0.40 (co-occurrence)",
      "evidence_text": "string — max 300 chars",
      "source_doc_id": "string",
      "metadata": {}
    }
  ],
  "total_relations": "int"
}
```

## EDGE CASES
- **No entities in text**: Return empty relations list.
- **Single entity in sentence**: Sentence skipped (need ≥2 for a relation).
- **Multiple pattern matches**: First match wins (pattern order matters — PROMOTES checked before SUPPORTS).
- **Entity A appears before Entity B**: Direction is always `(first_entity → second_entity)` based on iteration order, NOT text position. This is a known limitation.
- **Very long sentences**: Evidence text truncated to 300 chars.

## FAIL-SAFES
- **Anti-hallucination**: Only emits relations where either (a) verb pattern matched or (b) two entities co-occur. No inferred relationships.
- **Evidence required**: Every relation includes the source sentence text.
- **No LLM involved**: Entirely deterministic pattern-based extraction.
- **Confidence separation**: Pattern matches get 0.70, co-occurrence gets 0.40 — downstream can threshold.

## SOURCE LOGIC
- **Primary file**: `core/graph_intelligence/relation_extractor.py`
- **Class**: `RelationExtractor`
- **Key methods**: `extract_from_text()`, `extract_batch()`, `_find_mentions()`, `_match_pattern()`, `_split_sentences()`
- **Pattern rules**: `_PATTERN_RULES` list of `(regex, RelationType)` tuples
- **Data structures**: `ExtractedRelation` dataclass, `RelationType` enum

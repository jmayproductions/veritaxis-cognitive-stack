---
id: event_extractor
name: EventExtractor
version: 1.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - event_extraction
  - structured_event_parsing
  - regex_spacy_hybrid
dependencies: []
collaborators:
  - entity_extractor
  - temporal_parser
  - event_graph_writer
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Event Extractor

## PURPOSE
Extracts structured event records from unstructured text using regex pattern matching for event type classification combined with spaCy NER for actor/location/date extraction. Designed for geopolitical, military, and humanitarian event detection.

## INPUT
```json
{
  "text": "string — raw document text",
  "doc_id": "string — document identifier (optional)",
  "source_name": "string — source attribution (optional)",
  "spacy_model": "string — model name (default: 'en_core_web_sm')"
}
```

## PROCESS

### Step 1: Sentence Splitting
- Split text on sentence boundaries using regex: `(?<=[.!?])\s+`
- Filter out sentences shorter than 20 characters (noise removal).

### Step 2: Event Pattern Matching (per sentence)
For each sentence, match against these compiled regex patterns (case-insensitive):

| Pattern | Event Type |
|---------|-----------|
| `(?:missile\|rocket\|bomb\|shell\|artillery)\s+(?:strike\|attack\|hit\|barrage)` | military_action |
| `(?:troops\|forces\|soldiers\|military)\s+(?:deploy\|advance\|retreat\|withdraw\|mobiliz)` | military_action |
| `(?:ceasefire\|truce\|armistice\|peace\s+(?:deal\|agreement\|talk))` | diplomatic |
| `(?:summit\|meeting\|negotiation\|bilateral\s+talk)` | diplomatic |
| `(?:sanction\|embargo\|tariff\|trade\s+(?:war\|ban\|restriction))` | economic |
| `(?:election\|referendum\|vote\|inaugurat\|coup\|protest\|demonstrat)` | political |
| `(?:humanitarian\|refugee\|evacuati\|aid\s+convoy\|civilian\s+casualt)` | humanitarian |
| `(?:explosion\|blast\|fire\|disaster\|earthquake\|flood)` | other |

- **First match wins** — only one event extracted per sentence.
- On match, generate `event_id` = UUID[:12].
- Confidence: `0.65` (fixed for pattern match).
- Description: sentence text truncated to 500 chars.

### Step 3: Actor Extraction (per matched sentence)
- If spaCy available: run NER on sentence (capped at 5000 chars).
- Collect entities with labels: `PERSON`, `ORG`, `GPE`, `NORP`.
- Deduplicate actors within event.
- If spaCy unavailable: return empty actors list.

### Step 4: Location Extraction (per matched sentence)
- If spaCy available: collect entities with labels `GPE`, `LOC`, `FAC`.
- Return first match as primary location string.
- If spaCy unavailable: return empty string.

### Step 5: Date Text Extraction (per matched sentence)
- If spaCy available: collect entities with label `DATE`. Return first match.
- Fallback regex: `\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b`
- If no date found: return empty string.

### Step 6: Batch Mode
- `extract_batch()` processes multiple texts, concatenating results.
- Auto-generates `doc-N` IDs if not provided.

## OUTPUT
```json
{
  "events": [
    {
      "event_id": "string — UUID[:12]",
      "event_type": "military_action | diplomatic | economic | political | humanitarian | other",
      "description": "string — sentence text (max 500 chars)",
      "actors": ["string — entity names"],
      "location": "string — first GPE/LOC entity or empty",
      "date_text": "string — raw date reference or empty",
      "parsed_date": "datetime | null",
      "source_doc_id": "string",
      "source_name": "string",
      "confidence": 0.65,
      "metadata": {}
    }
  ],
  "total_extracted": "int"
}
```

## EDGE CASES
- **No pattern match in sentence**: Sentence skipped entirely. No event emitted.
- **Multiple patterns match same sentence**: First match wins (pattern list order matters).
- **Very short sentences (<20 chars)**: Filtered out during splitting.
- **No spaCy model**: Actors, location, date_text all return empty. Event still emitted with type + description.
- **Overlapping events across sentences**: Each sentence treated independently. Deduplication is handled by EventDeduplicator agent downstream.

## FAIL-SAFES
- **Anti-hallucination**: Only emits events where regex pattern explicitly matches. No inference.
- **spaCy cap**: NER runs on max 5000 chars per sentence (safety).
- **Description cap**: 500 chars max to prevent payload bloat.
- **No invented dates**: If no date found by NER or regex, field is empty string, not guessed.

## SOURCE LOGIC
- **Primary file**: `core/event_intelligence/event_extractor.py`
- **Class**: `EventExtractor`
- **Key methods**: `extract()`, `extract_batch()`, `_extract_actors()`, `_extract_location()`, `_extract_date_text()`
- **Pattern list**: `_EVENT_PATTERNS` (compiled into `_COMPILED`)
- **Data structure**: `RawEvent` dataclass

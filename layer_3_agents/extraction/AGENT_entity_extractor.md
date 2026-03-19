---
id: entity_extractor
name: EntityExtractor
version: 1.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - entity_extraction
  - ner_spacy
  - deterministic_fallback
dependencies: []
collaborators:
  - data_ingest_engine
  - entity_mapper_agent
  - relation_extractor
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# AGENT: Entity Extractor

## PURPOSE
Extracts named entities (persons, organizations, countries, locations, events, narratives, media outlets, military units) from raw text using NLP NER models with a deterministic fallback dictionary for environments without NLP dependencies.

## INPUT
```json
{
  "text": "string — raw document text (max 100,000 chars, truncated at boundary)",
  "doc_id": "string — unique document identifier (optional, defaults to empty)",
  "model_name": "string — spaCy model name (default: 'en_core_web_sm')"
}
```

## PROCESS

### Step 1: Model Initialization
- Load spaCy NLP model by `model_name`.
- If model not found locally, attempt `spacy.cli.download(model_name)`.
- If spaCy entirely unavailable, set mode to `FALLBACK`.

### Step 2: Text Preprocessing
- Truncate input text to 100,000 characters (safety cap).
- No other normalization — raw text passed directly to NER.

### Step 3: Entity Extraction (NLP Mode)
- Run `nlp(text[:100000])` through spaCy pipeline.
- Iterate `doc.ents`.
- For each entity:
  - Build dedup key: `(ent.text.strip(), ent.label_)`.
  - Skip if key already seen (deduplication within document).
  - Map spaCy label to internal EntityType using this mapping:
    ```
    PERSON, PER      → PERSON
    ORG               → ORGANIZATION
    GPE               → COUNTRY
    LOC, FAC          → LOCATION
    EVENT             → EVENT
    NORP              → ORGANIZATION
    (anything else)   → UNKNOWN
    ```
  - Assign fixed confidence: `0.85`.
  - Record `start_char`, `end_char`, `source_doc_id`.

### Step 3 (alt): Entity Extraction (FALLBACK Mode)
- Use hardcoded dictionary of known entities:
  ```
  Russia, Ukraine, China, United States → COUNTRY
  NATO, EU → ORGANIZATION
  RT, BBC, CNN, Al Jazeera, Xinhua, Global Times, TASS → MEDIA_OUTLET
  ```
- For each known entity, do substring search `text.find(name)`.
- If found, emit entity with confidence `0.60`.

### Step 4: Output Assembly
- Collect all ExtractedEntity objects.
- Return as ordered list (order of appearance in text).

## OUTPUT
```json
{
  "entities": [
    {
      "text": "string — entity surface form",
      "entity_type": "PERSON | ORGANIZATION | COUNTRY | LOCATION | EVENT | NARRATIVE | MEDIA_OUTLET | MILITARY_UNIT | UNKNOWN",
      "start_char": "int — start character offset",
      "end_char": "int — end character offset",
      "confidence": "float — 0.85 (NLP) or 0.60 (fallback)",
      "source_doc_id": "string"
    }
  ],
  "extraction_mode": "nlp | fallback",
  "entity_count": "int"
}
```

## EDGE CASES
- **Empty text**: Return empty entities list.
- **Text > 100k chars**: Silently truncate to 100,000. Entities near truncation boundary may be lost.
- **spaCy model download fails**: Fall to FALLBACK mode. No crash.
- **Duplicate entities in same doc**: Deduplicated by `(text, label)` tuple. First occurrence kept.
- **Overlapping NER spans**: spaCy handles this internally; agent trusts spaCy output.

## FAIL-SAFES
- **Anti-hallucination**: Does NOT infer entities beyond what NER or dictionary matching produces. No LLM generation of entities.
- **Validation**: `confidence` field always set. Never null/undefined.
- **Graceful degradation**: NLP failure → fallback. Never crashes.
- **Input cap**: 100k chars hard limit prevents memory issues.

## SOURCE LOGIC
- **Primary file**: `core/graph_intelligence/entity_extractor.py`
- **Class**: `EntityExtractor`
- **Key methods**: `extract()`, `extract_batch()`, `_fallback_extract()`
- **Data structures**: `ExtractedEntity` dataclass, `EntityType` enum
- **spaCy label map**: `_SPACY_MAP` dict (lines 30-40)
- **Fallback dictionary**: `_KNOWN_ENTITIES` class variable

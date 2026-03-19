---
id: data_ingest_engine
name: DataIngestEngine
version: 2.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - data_ingestion
  - cryptographic_provenance
  - quality_assessment
  - entity_extraction
  - multi_format_ingestion
  - ocr_ingestion
  - chunking
  - embedding_generation
dependencies:
  - universal_ingestion_engine
collaborators:
  - entity_extractor
  - document_embedder
invocation:
  trigger: event_driven
  layer_position: null
  parallel: false
  priority: high
---

# AGENT: Data Ingest Engine

## PURPOSE
Multi-source data ingestion hub with cryptographic provenance tracking. Normalizes data from heterogeneous sources (Twitter, news, documents, testimony, financial records, APIs) into a unified format with quality assessment, entity extraction, and SHA-256 blockchain-style provenance chain.

## INPUT
```json
{
  "source": {
    "source_id": "string — unique source identifier",
    "source_type": "TWITTER | NEWS_ARTICLE | DOCUMENT | TESTIMONY | FINANCIAL_RECORD | SOCIAL_MEDIA | WEB_SCRAPE | API_FEED | USER_INPUT | INTERNAL_ANALYSIS",
    "url": "string | null",
    "api_endpoint": "string | null",
    "credentials": {"key": "value"} | null,
    "metadata": {},
    "active": true
  },
  "content": "string — raw content to ingest",
  "content_type": "string — MIME type or category"
}
```

## PROCESS

### Step 1: Source Registration
- Register `DataSource` object in `sources` dict, keyed by `source_id`.
- Log registration event.

### Step 2: Data Quality Assessment
Apply heuristic quality scoring based on source type:

| Source Type | Quality | Rule |
|------------|---------|------|
| DOCUMENT, FINANCIAL_RECORD | HIGH | Structured, typically authenticated |
| NEWS_ARTICLE, API_FEED | MEDIUM | Credible but unverified |
| TWITTER, SOCIAL_MEDIA | LOW if `len(content) < 50`, else MEDIUM | Short social posts are lower quality |
| All others | UNKNOWN | Quality not assessed |

### Step 3: Entity Extraction
- Attempt NER via initialized NLP models (`spaCy/NLTK`).
- If NLP unavailable, return empty entity list.
- Store extracted entity names as `List[str]`.

### Step 4: Provenance Ledger Recording
The ProvenanceLedger maintains a blockchain-style chain:

1. **Genesis block**: SHA-256 hash of `"VERITAXIS_GENESIS_BLOCK"` (created at init).
2. For each record:
   - Generate UUID `record_id`.
   - Compute `source_hash` = SHA-256(`source_info`).
   - Compute `content_hash` = SHA-256(`content`).
   - Get `previous_hash` from last chain entry (or genesis hash if first).
   - Compute `chain_hash` = SHA-256(`{record_id}{source_hash}{content_hash}{timestamp_iso}{previous_hash}`).
   - Append `ProvenanceRecord` to chain.

### Step 5: Chain Verification
- `verify_chain()`: Iterate all records. For each, verify `record.previous_hash == expected_previous`. If mismatch → chain integrity violation.
- Returns `bool`.

### Step 6: NLP Analysis (if models available)
- Classify text (topic/category).
- Analyze sentiment.
- Generate embeddings for vector storage.
- Store results in `nlp_analysis` field of IngestedData.

### Step 7: Output Assembly
- Create `IngestedData` container with all fields populated.
- Append to `ingested_data` list.

## OUTPUT
```json
{
  "data_id": "string — UUID",
  "content": "string — original content",
  "source": "DataSource object",
  "timestamp": "datetime UTC",
  "data_quality": "HIGH | MEDIUM | LOW | UNKNOWN",
  "confidence_score": "float 0-1",
  "extracted_entities": ["string — entity names"],
  "content_type": "string",
  "raw_data": {},
  "provenance": {
    "record_id": "string — UUID",
    "source_hash": "string — SHA-256 hex",
    "content_hash": "string — SHA-256 hex",
    "timestamp": "datetime UTC",
    "chain_hash": "string — SHA-256 hex",
    "previous_hash": "string — SHA-256 hex or genesis hash"
  },
  "nlp_analysis": {} | null
}
```

## EDGE CASES
- **NLP models fail to initialize**: Engine still works — entity extraction returns empty, NLP analysis returns null.
- **First record**: `previous_hash` is the genesis hash.
- **Empty content**: Provenance still recorded (hash of empty string). Quality assessment still runs.
- **Duplicate sources**: Re-registration overwrites existing source with same `source_id`.
- **Chain export with datetime**: Uses `asdict()` — datetime serialization must handle timezone.

## FAIL-SAFES
- **Anti-hallucination**: Quality assessment is purely rule-based (source type → quality). No guessing.
- **Provenance integrity**: SHA-256 chain can be verified at any time. Tampering is detectable.
- **Graceful import**: All NLP dependencies wrapped in try/except. Engine works in degraded mode.
- **No credential exposure**: Credentials stored in DataSource but never included in provenance records.

## SOURCE LOGIC
- **Primary file**: `core/data_ingest_engine.py`
- **Classes**: `DataIngestEngine`, `ProvenanceLedger`, `IngestedData`, `DataSource`
- **Enums**: `SourceType`, `DataQuality`
- **Provenance**: `ProvenanceLedger.add_record()`, `verify_chain()`, `export_chain()`
- **Quality logic**: `DataIngestEngine._assess_data_quality()`
- **Hashing**: `hashlib.sha256` (UTF-8 encoding)

## UNIVERSAL INGESTION ENGINE BINDING (v2.0)

### Overview
The `universal_ingestion_engine` (Layer 1) provides multi-format document ingestion
capabilities that extend DataIngestEngine beyond raw text/API feeds to handle:
- **PDF** documents (via pdfplumber)
- **DOCX** documents (via python-docx)
- **Images** with OCR (via pytesseract + Pillow)
- **Code files** with language detection
- **Any text encoding** with automatic detection (chardet)

### Integration Architecture

```
┌─────────────────────────────────────────────┐
│          DataIngestEngine (L3 Agent)         │
│  Provenance │ Quality │ NLP │ Entity Extract │
├─────────────┴─────────┴─────┴───────────────┤
│         universal_ingestion_engine (L1)      │
│  FileScanner │ TextExtractor │ TextChunker   │
│  AIEnricher  │ SafetyScanner │ Embeddings    │
└─────────────────────────────────────────────┘
```

### Delegated Operations
When `source_type` is `DOCUMENT` or `content_type` matches a file format:

| DataIngestEngine Step | Delegates To |
|----------------------|-------------|
| Raw text extraction | `UniversalIngestionEngine.ingest_file()` → `TextExtractor` |
| Chunking for embedding | `TextChunker.chunk()` with configured strategy |
| Entity extraction | `AIEnricher.enrich()` (spaCy NER) — supplements existing NER |
| PII detection | `SafetyScanner.scan()` — email, phone, SSN, credit card, IPv4 |
| Embedding generation | `EmbeddingGenerator.embed()` (SentenceTransformer) |
| File deduplication | `FileScanner.scan_directory()` — SHA-256 content dedup |

### New File Ingestion Workflow
For file-based sources (documents, images, code):

1. **Receive file path or directory** — via source config or event trigger
2. **Scan files** — `FileScanner` discovers files, computes hashes, skips duplicates
3. **Extract text** — `TextExtractor` handles format-specific extraction (PDF, DOCX, OCR, code)
4. **Chunk text** — `TextChunker` splits into overlapping chunks per configured strategy
5. **Enrich chunks** — `AIEnricher` runs NER, language detection, keyphrase extraction
6. **Safety scan** — `SafetyScanner` flags PII in each chunk
7. **Generate embeddings** — `EmbeddingGenerator` produces vectors per chunk
8. **Wrap in provenance** — each chunk gets a `ProvenanceRecord` in the ledger chain
9. **Quality assessment** — DOCUMENT source type → `HIGH` quality rating

### Configuration Extension
```python
class FileIngestionConfig:
    chunk_strategy: str = "sentence"  # sentence | paragraph | fixed
    chunk_size: int = 512
    chunk_overlap: int = 64
    enable_ocr: bool = True
    enable_embeddings: bool = True
    enable_pii_detection: bool = True
    supported_extensions: List[str] = [".pdf", ".docx", ".txt", ".md", ".py", ".js", ".ts", ".json"]
```

### Backward Compatibility
- All existing `source_type` values and workflows unchanged
- File ingestion is additive — new pathway triggered only for file-based inputs
- ProvenanceLedger chain format unchanged — file chunks get standard records
- API callers see same `IngestedData` output format with additional fields populated

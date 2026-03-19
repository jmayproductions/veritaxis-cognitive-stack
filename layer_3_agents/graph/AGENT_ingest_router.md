---
id: ingest_router
name: IngestRouter
version: 1.0.0
type: agent
layer: graph
category: routing
status: active
capability_tags:
  - ingest_routing
  - osint_pipeline_bridge
  - normalization
  - chromadb
dependencies: []
collaborators:
  - data_ingest_engine
  - document_embedder
  - osint_collectors
invocation:
  trigger: event_driven
  layer_position: null
  parallel: false
  priority: normal
---

# AGENT: Ingest Router

## PURPOSE
Receives OSINT SensorItem batches from the FeedScheduler, normalises them into DataIngestEngine-compatible payloads, records provenance, embeds content via sentence-transformers, and persists into ChromaDB vector store. Acts as the bridge between raw OSINT collection and the analytical pipeline.

## INPUT
```json
{
  "items": [
    {
      "item_id": "string — unique sensor item ID",
      "title": "string",
      "content": "string — raw text content",
      "source_name": "string — feed/collector name",
      "source_type": "rss | twitter | telegram | reddit | youtube",
      "url": "string",
      "category": "string",
      "collected_at": "datetime"
    }
  ]
}
```
Source: `SensorItem` dataclass from `core/osint_sensor_grid/rss_collector.py`.

## PROCESS

### Step 1: Initialization

**Ingest Engine** (optional):
```python
if DataIngestEngine importable:
    engine = DataIngestEngine()
```

**Vector Store** (optional):
```python
if chromadb importable:
    client = chromadb.PersistentClient(path="database/osint_vectors")
    collection = client.get_or_create_collection(
        name="osint_sensor_items",
        metadata={"description": "OSINT sensor grid items"}
    )
```

**Embedding Model** (optional):
```python
if sentence-transformers importable:
    embedder = SentenceTransformer("all-MiniLM-L6-v2")
```

All three components are independently optional — graceful degradation at each level.

### Step 2: Source Type Mapping
```
rss       → NEWS_ARTICLE
twitter   → TWITTER
telegram  → SOCIAL_MEDIA
reddit    → SOCIAL_MEDIA
youtube   → DOCUMENT
```

### Step 3: Per-Item Processing (for each SensorItem)

**3a. Provenance Recording**:
```python
if ingest_engine has provenance_ledger:
    ledger.add_record(
        source_info = f"{source_type}:{source_name}",
        content = content[:2000],   # truncated
        metadata = {
            "item_id": item_id,
            "url": url,
            "collected_at": collected_at.isoformat()
        }
    )
```
- Content cap: 2000 chars for provenance (full content stored in ChromaDB).

**3b. Embed and Store**:
```python
text = f"{title} {content}".strip()
if not text: skip

embedding = embedder.encode(text).tolist()    # 384-dim vector

collection.upsert(
    ids=[item_id],
    embeddings=[embedding],
    documents=[text[:10000]],        # 10k char cap
    metadatas=[{
        "source_name": source_name,
        "source_type": source_type,
        "url": url,
        "category": category,
        "collected_at": collected_at.isoformat(),
        "title": title[:500]
    }]
)
```
- `upsert`: Idempotent — re-routing same item_id updates rather than duplicates.
- Document cap: 10,000 characters.
- Title metadata cap: 500 characters.

### Step 4: Batch Summary
```json
{
  "batch_size": "int — items received",
  "ingested": "int — successfully processed",
  "embedded": "int — successfully embedded + stored",
  "errors": "int — failed items",
  "total_routed": "int — cumulative across all batches"
}
```

## OUTPUT
```json
{
  "batch_size": 50,
  "ingested": 48,
  "embedded": 47,
  "errors": 2,
  "total_routed": 1523,
  "stats": {
    "total_routed": 1523,
    "vector_count": 1500,
    "engine_available": true,
    "embedder_available": true,
    "chroma_available": true
  }
}
```

## EDGE CASES
- **DataIngestEngine not importable**: Provenance step skipped. Items still embedded and stored.
- **ChromaDB not installed**: Vector storage disabled. Provenance still recorded if engine available.
- **sentence-transformers not installed**: Embedding disabled. No ChromaDB writes possible.
- **All three unavailable**: Router accepts items but does nothing. Returns `ingested=N, embedded=0, errors=0`.
- **Empty title + content**: Item skipped for embedding (no text to encode). Counted as ingested but not embedded.
- **Single item failure**: Caught per-item. Other items in batch continue processing. Error counted.
- **Duplicate item_id**: ChromaDB `upsert` handles — overwrites previous entry.

## FAIL-SAFES
- **Graceful degradation**: Three independent init checks. Each component fails independently.
- **Per-item isolation**: Exception in one item doesn't abort the batch.
- **Content truncation**: 2000 chars for provenance, 10000 chars for ChromaDB document, 500 chars for title metadata.
- **Idempotent storage**: `upsert` prevents duplicate vectors.
- **Async-compatible**: `route_items()` is `async def` for non-blocking batch processing.
- **Stats introspection**: `get_stats()` exposes component availability for monitoring.

## CONFIGURATION
| Parameter | Default | Description |
|-----------|---------|-------------|
| `chroma_path` | `database/osint_vectors` | ChromaDB persistence directory |
| `collection_name` | `osint_sensor_items` | ChromaDB collection name |
| `embedding_model` | `all-MiniLM-L6-v2` | Sentence-transformer model (384-dim) |

## SOURCE LOGIC
- **Primary file**: `core/osint_sensor_grid/ingest_router.py`
- **Class**: `IngestRouter`
- **Key methods**: `route_items(List[SensorItem]) → Dict`, `get_stats() → Dict`
- **Internal**: `_record_provenance()`, `_embed_and_store()`, `_init_ingest_engine()`, `_init_vector_store()`, `_init_embedder()`
- **Dependencies**: `SensorItem` from rss_collector, `DataIngestEngine` (optional), `chromadb.PersistentClient` (optional), `SentenceTransformer` (optional)

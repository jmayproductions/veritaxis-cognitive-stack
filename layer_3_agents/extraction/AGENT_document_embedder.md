---
id: document_embedder
name: DocumentEmbedder
version: 1.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - document_embedding
  - dense_vector_generation
  - sentence_transformers
dependencies: []
collaborators:
  - data_ingest_engine
  - ingest_router
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Document Embedder

## PURPOSE
Generates dense vector embeddings for text documents using sentence-transformers. Provides the embedding foundation for downstream clustering, similarity search, and RAG retrieval. Supports batch embedding with caching and cosine similarity computation.

## INPUT
```json
{
  "documents": [
    {
      "content": "string — document text",
      "item_id": "string — document ID (optional, auto-generated via SHA-256[:16])",
      "source_name": "string — source attribution",
      "published_at": "datetime | null"
    }
  ],
  "model_name": "string — sentence-transformers model (default: 'all-MiniLM-L6-v2')"
}
```

Alternative simple mode:
```json
{
  "texts": ["string — raw text strings"],
  "model_name": "string"
}
```

## PROCESS

### Step 1: Model Initialization
- Load `SentenceTransformer(model_name)`.
- Default model: `all-MiniLM-L6-v2` (384-dim, fastest).
- Alternative: `all-mpnet-base-v2` (768-dim, highest quality).
- If sentence-transformers unavailable, log error and return empty results.

### Step 2a: Simple Batch Embedding (`embed_texts`)
- Pass list of raw strings to `model.encode(texts, show_progress_bar=False, convert_to_numpy=True)`.
- Returns `numpy.ndarray` of shape `(n, embedding_dim)`.

### Step 2b: Document Embedding (`embed_documents`)
- Extract `text` from each doc dict using specified `text_key`.
- Extract `id` using `id_key`, or auto-generate via `sha256(text.encode())[:16]`.
- Encode all texts in single batch call.
- Wrap each result in `EmbeddedDocument` with metadata preserved.

### Step 3: Similarity Computation
- `similarity(vec_a, vec_b)` computes cosine similarity:
  ```
  cos_sim = dot(a, b) / (norm(a) * norm(b))
  ```
- Returns 0.0 if either vector has zero norm.

## OUTPUT
For `embed_texts`:
```json
{
  "embeddings": "numpy.ndarray (n, dim)",
  "embedding_dim": "int — 384 or 768 depending on model"
}
```

For `embed_documents`:
```json
{
  "documents": [
    {
      "doc_id": "string",
      "text": "string",
      "embedding": [float],
      "source": "string",
      "timestamp": "datetime | null",
      "metadata": {}
    }
  ]
}
```

## EDGE CASES
- **No model loaded**: Returns empty list / null array. Logged as error.
- **Empty text strings**: Still encoded (produces valid but low-information vectors).
- **Very long texts**: sentence-transformers truncates at model's max token length (typically 256-512 tokens). No explicit truncation in agent.
- **Missing doc ID**: Auto-generated from SHA-256 hash of content.
- **Cache**: Internal `_cache` dict exists but not actively populated in current implementation.

## FAIL-SAFES
- **Anti-hallucination**: Pure mathematical transformation. No generated content.
- **Model availability**: Graceful degradation — returns empty if no model.
- **Deterministic**: Same input text → same embedding vector (given same model).
- **No progress bar**: Disabled in encoding for non-interactive use.

## SOURCE LOGIC
- **Primary file**: `core/narrative_discovery/document_embedder.py`
- **Class**: `DocumentEmbedder`
- **Key methods**: `embed_texts()`, `embed_documents()`, `similarity()`
- **Data structure**: `EmbeddedDocument` dataclass
- **Default model**: `all-MiniLM-L6-v2` (384-dim, ~33M params)
- **Property**: `embedding_dim` returns model's dimension or default 384

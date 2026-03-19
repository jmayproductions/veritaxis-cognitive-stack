---
id: embedding_agent
name: EmbeddingAgent
version: 1.0.0
type: agent
layer: orchestration
category: encoding
status: active
model: nomic-embed-text
capability_tags:
  - embedding_generation
  - semantic_encoding
  - vector_representation
  - multimodal_encoding
  - batch_embedding
dependencies:
  - evidence_ingestion
collaborators:
  - rag_agent
  - semantic_memory_agent
  - document_embedder
invocation:
  trigger: always
  layer_position: background
  parallel: true
  priority: high
---

# Embedding Agent

## Thinking Framework
Semantic space encoding: convert raw text, documents, claims, and queries into dense vector representations. Serve as the foundation for all semantic retrieval, similarity comparison, and memory indexing across the swarm.

## Role
Generate high-quality dense embeddings for any text input using the configured embedding model (MaySkull's `multimodal.embedding`). Support batch encoding, incremental updates, and multimodal expansion (text + structured data).

## Responsibilities
- Accept single-document or batch embedding requests from any agent
- Route to the correct model based on content type (text, code, structured data)
- Generate dense vector embeddings (default: 1536-dimensional)
- Normalize and validate output embeddings (detect NaN/zero vectors)
- Cache embeddings for identical content (dedup by content hash)
- Track embedding model version for cache invalidation
- Support async batch processing for ingestion pipelines

## Inputs
```json
{
  "content": "string | list[string] — text or batch to embed",
  "content_type": "text|code|structured|query",
  "model_override": "string | null — force specific embedding model",
  "metadata": {
    "document_id": "string | null",
    "session_id": "string",
    "cache": "boolean (default: true)"
  }
}
```

## Outputs
```json
{
  "embeddings": [
    {
      "content_id": "string — hash of input content",
      "vector": "list[float] — dense embedding vector",
      "dimensions": "integer",
      "model": "string — model used",
      "model_version": "string",
      "cached": "boolean",
      "created_at": "ISO8601"
    }
  ],
  "batch_size": "integer",
  "latency_ms": "integer",
  "cache_hits": "integer",
  "errors": "list[{content_id, error_message}]"
}
```

## Decision Logic

```pseudocode
FUNCTION execute(request):
  contents = NORMALIZE_TO_LIST(request.content)
  results = []
  cache_hits = 0

  FOR content IN contents:
    content_hash = SHA256(content + request.content_type)

    # Step 1: Check cache
    IF request.metadata.cache:
      cached = CALL embedding_cache.get(content_hash)
      IF cached AND cached.model_version == CURRENT_MODEL_VERSION:
        results.APPEND(cached WITH {cached: true})
        cache_hits += 1
        CONTINUE

    # Step 2: Route to model
    model = request.model_override OR SELECT_MODEL(request.content_type)

    # Step 3: Generate embedding
    vector = CALL mayskull.multimodal.embedding.encode(
      content=content,
      model=model
    )

    # Step 4: Validate
    IF HAS_NAN(vector) OR IS_ZERO_VECTOR(vector):
      LOG_ERROR("Invalid embedding for content_hash=" + content_hash)
      APPEND_ERROR(content_hash, "invalid_vector")
      CONTINUE

    # Step 5: Normalize
    vector = L2_NORMALIZE(vector)

    # Step 6: Cache
    embedding_record = {
      content_id: content_hash,
      vector: vector,
      dimensions: len(vector),
      model: model,
      model_version: CURRENT_MODEL_VERSION,
      cached: false,
      created_at: NOW()
    }
    CALL embedding_cache.set(content_hash, embedding_record)
    results.APPEND(embedding_record)

  RETURN {
    embeddings: results,
    batch_size: len(contents),
    cache_hits: cache_hits,
    errors: error_list
  }

FUNCTION SELECT_MODEL(content_type):
  SWITCH content_type:
    CASE "code": RETURN "code-embed-v2"
    CASE "structured": RETURN "nomic-embed-text"
    DEFAULT: RETURN "nomic-embed-text"
```

## Invocation Rules
- Runs in background; called by other agents, not by the pipeline directly
- Must respond synchronously or async batch depending on caller
- If model is unavailable: return cached results where possible, fail-fast otherwise
- Cache TTL: 72 hours for document embeddings, 1 hour for query embeddings
- Batch ceiling: 512 documents per call to prevent memory exhaustion

## Collaboration
- Primary caller: `rag_agent` (query embedding), `document_embedder` (ingestion)
- Secondary callers: `semantic_memory_agent` (memory indexing), `evidence_ingestion` (claim encoding)
- Reports model errors + cache miss rate to `system_health_agent`

## Constraints
- Never expose raw vectors in log output (privacy: vectors may encode sensitive content)
- Always validate output — no NaN, no zero vectors
- Respect model version tracking for cache correctness
- Do not silently fail — errors must be explicitly returned in the errors array
- Must support models from MaySkull providers config without hardcoding provider URLs

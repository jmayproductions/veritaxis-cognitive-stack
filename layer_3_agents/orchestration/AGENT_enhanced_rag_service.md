---
id: enhanced_rag_service
name: EnhancedRAGService
version: 1.0.0
type: agent
layer: orchestration
category: analysis
status: active
capability_tags:
  - enhanced_rag
  - chromadb_retrieval
  - graph_enriched_search
dependencies: []
collaborators:
  - graph_queries
  - document_embedder
  - intelligence_pipeline
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Enhanced RAG Service

## PURPOSE
Retrieval-Augmented Generation (RAG) service combining ChromaDB vector search with an in-memory knowledge graph. Stores documents with entity and relationship extraction, then answers queries by retrieving semantically similar chunks enriched with graph context. Primary user-facing intelligence query path.

## INPUT

### Document ingestion
```json
{
  "content": "string — document text",
  "metadata": {
    "source": "string",
    "url": "string",
    "date": "string",
    "...": "any additional metadata"
  }
}
```

### Query
```json
{
  "query": "string — natural language question or claim",
  "n_results": "int (default 5) — number of results to retrieve",
  "graph_expansion": "bool (default true) — enrich results with graph neighbours"
}
```

## PROCESS

### Initialization
```
1. Load embedding model:
   - If models/phase5_trained/osint-embeddings/ exists → load specialized OSINT embeddings
   - Else → load all-mpnet-base-v2 (768-dim generic)
2. Connect ChromaDB PersistentClient(path="chroma_enhanced")
   collection name: "enhanced_rag"
3. Initialize NetworkX DiGraph (in-memory knowledge graph)
```

### Document Ingestion: add_document(content, metadata)

**Step 1 — Entity extraction** (`SimpleEntityExtractor`):
- Split text into words.
- Detect title-case words (len > 2).
- Classify each by surrounding context keywords:
  ```
  person indicators:    ['mr.', 'mrs.', 'dr.', 'prof.', 'said', 'stated', 'according to']
  org indicators:       ['inc.', 'corp.', 'ltd.', 'llc.', 'company', 'organization', 'agency']
  location indicators:  ['city', 'country', 'state', 'region', 'area', 'located in']
  event indicators:     ['meeting', 'conference', 'attack', 'incident', 'operation']
  ```
- Confidence: `0.7` (fixed, pattern-based)
- Fallback type: `ENTITY`

**Step 2 — Relationship extraction** (`SimpleRelationExtractor`):
- For each entity pair, check if positions in text are < 50 chars apart.
- Match context substring against 5 relation patterns:
  ```
  WORKS_FOR:       ['works for', 'employed by', 'works at']
  LOCATED_IN:      ['located in', 'based in', 'from']
  PARTICIPATES_IN: ['participated in', 'attended', 'involved in']
  CONNECTED_TO:    ['connected to', 'linked to', 'associated with']
  MENTIONS:        ['mentioned', 'refers to', 'cites']
  ```
- No pattern match but entities within 50 chars → `RELATED_TO` (confidence 0.4)
- Confidence: `0.6` for typed relations, `0.4` for RELATED_TO

**Step 3 — Knowledge graph update**:
- Add entity nodes: `graph.add_node(entity.name, type=entity_type, confidence=0.7)`
- Add relation edges: `graph.add_edge(source, target, relation=type, confidence=conf)`

**Step 4 — Vector storage**:
```python
embedding = embedding_model.encode(content)  # 768-dim
doc_id = f"doc_{datetime.now().timestamp()}"
vector_store.add(
    ids=[doc_id],
    documents=[content],
    embeddings=[embedding.tolist()],
    metadatas=[{
        ...original_metadata,
        "entities_json": json list of {name, type},
        "relationships_json": json list of {source, target, type},
        "entity_count": int,
        "relationship_count": int
    }]
)
```

### Query: search(query, n_results=5, graph_expansion=True)

**Step 1 — Query embedding**:
```python
query_embedding = embedding_model.encode(query)
```

**Step 2 — Vector retrieval**:
```python
results = vector_store.query(
    query_embeddings=[query_embedding],
    n_results=n_results,
    include=["documents", "metadatas", "distances"]
)
```

**Step 3 — Entity/relation deserialisation**:
- For each result: parse `entities_json` and `relationships_json` from metadata.

**Step 4 — Graph context expansion** (if `graph_expansion=True`):
- For each entity in retrieved results: get 1-hop neighbours from NetworkX graph.
- Return connected entity names and edge relations.

**Step 5 — Result construction**:
```json
{
  "content": "string",
  "score": "float — cosine similarity",
  "metadata": {},
  "entities": [{"name", "entity_type", "confidence", "mentions", "context"}],
  "relationships": [{"source", "target", "relation_type", "confidence", "evidence"}],
  "graph_context": {
    "neighbours": [{"entity": "string", "relation": "string"}]
  }
}
```

## OUTPUT

### add_document
```json
{ "doc_id": "string — timestamp-based ID" }
```

### search
```json
{
  "results": [
    {
      "content": "string",
      "score": "float",
      "metadata": {},
      "entities": [{"name": "string", "entity_type": "string", "confidence": "float"}],
      "relationships": [{"source": "string", "target": "string", "relation_type": "string"}],
      "graph_context": {"neighbours": []}
    }
  ],
  "query": "string",
  "total_results": "int"
}
```

## EDGE CASES
- **Specialized OSINT model missing**: Falls back to `all-mpnet-base-v2`. No error.
- **NetworkX unavailable**: Graph features disabled. `graph_context = null` in results.
- **ChromaDB unavailable**: Ingestion no-ops. Queries return empty results.
- **No title-case words**: Entity list is empty. Relations list is empty. Document still stored.
- **Entity proximity > 50 chars**: No relation extracted between distant entity pair.
- **Duplicate doc_id** (same timestamp): ChromaDB upsert behaviour — last write wins.
- **Empty query**: Returns empty results list.

## FAIL-SAFES
- **Model fallback chain**: Specialized → generic → None (no embedding, no storage).
- **Graph-optional**: All graph operations guarded by `if GRAPH_AVAILABLE` and `if self.knowledge_graph is not None`.
- **Pattern-only extraction**: `SimpleEntityExtractor` uses no ML — deterministic, no hallucination risk.
- **No LLM in retrieval**: The service is pure retrieval + graph context. No generation step in this agent. (Generation is delegated to `ContentGenerator` or the LLM reasoning service.)
- **Metadata passthrough**: Original document metadata is preserved and extended, never replaced.

## SOURCE LOGIC
- **Primary file**: `backend/services/rag/enhanced_rag_service.py`
- **Classes**: `KnowledgeGraphRAG`, `SimpleEntityExtractor`, `SimpleRelationExtractor`
- **Data structures**: `Entity`, `Relationship`, `EnhancedSearchResult` (dataclasses)
- **Key methods**: `add_document(content, metadata)`, `search(query, n_results, graph_expansion)`
- **Secondary file**: `core/rag/rag_pipeline/enhanced_rag_pipeline.py` (extended pipeline variant)
- **Dependencies**: `sentence-transformers` (optional), `chromadb` (optional), `networkx` (optional)

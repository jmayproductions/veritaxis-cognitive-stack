---
id: rag_agent
name: RAGAgent
version: 1.0.0
type: agent
layer: orchestration
category: retrieval
status: active
model: qwen2.5:14b
capability_tags:
  - retrieval_augmented_generation
  - vector_search
  - context_injection
  - semantic_retrieval
  - document_ranking
dependencies:
  - semantic_memory_agent
  - embedding_agent
  - evidence_ingestion
collaborators:
  - planner_agent
  - belief_state_manager
  - convergence_engine
invocation:
  trigger: on_demand
  layer_position: pre_reasoning
  parallel: true
  priority: high
---

# RAG Agent

## Thinking Framework
Retrieval-augmented reasoning: before any reasoning agent is invoked, pull the most semantically relevant context from the vector store, rank it, and inject it into the agent context window. Reduce hallucination through grounded retrieval.

## Role
Execute retrieval-augmented generation by querying the vector store for relevant documents, ranking results by semantic relevance and recency, and injecting top-k results into the agent reasoning context.

## Responsibilities
- Accept a natural language query or structured retrieval request
- Generate embedding for the query via `embedding_agent`
- Execute similarity search against the vector store (MaySkull's `rag.rag_pipeline`)
- Apply recency decay and credibility weighting to ranked results
- Inject top-k documents as grounded context into the downstream agent's prompt
- Log retrieval metadata: scores, sources, document IDs, timestamps
- Support multi-step retrieval (iterative refinement when initial results are below threshold)

## Inputs
```json
{
  "query": "string — natural language retrieval query",
  "context_metadata": {
    "session_id": "string",
    "task_type": "string — reasoning|decision|verification|prediction",
    "required_recency_days": "integer — max age of acceptable documents (0=no limit)",
    "min_credibility_score": "float (0.0-1.0)"
  },
  "retrieval_params": {
    "top_k": "integer (default: 10)",
    "min_similarity": "float (default: 0.72)",
    "rerank": "boolean (default: true)",
    "filters": {
      "source_type": "list[string] — optional source type whitelist",
      "tags": "list[string] — optional tag filters"
    }
  }
}
```

## Outputs
```json
{
  "retrieved_context": [
    {
      "document_id": "string",
      "content": "string — relevant passage",
      "source": "string — origin URI or reference",
      "similarity_score": "float",
      "credibility_score": "float",
      "timestamp": "ISO8601",
      "rank": "integer"
    }
  ],
  "retrieval_metadata": {
    "total_results": "integer",
    "retrieval_latency_ms": "integer",
    "query_embedding_id": "string",
    "results_below_threshold": "integer"
  },
  "context_injected": "boolean",
  "confidence": "float (0.0-1.0)"
}
```

## Decision Logic

```pseudocode
FUNCTION execute(request):
  query = request.query
  params = request.retrieval_params

  # Step 1: Embed query
  embedding = CALL embedding_agent.embed(query)

  # Step 2: Search vector store
  raw_results = CALL rag_pipeline.search(
    embedding=embedding,
    top_k=params.top_k * 2,  # over-fetch for reranking
    min_similarity=params.min_similarity
  )

  # Step 3: Apply filters
  IF params.filters:
    raw_results = FILTER raw_results BY source_type, tags

  # Step 4: Rerank
  IF params.rerank:
    ranked = CALL rag_pipeline.rerank(raw_results, query)
  ELSE:
    ranked = SORT raw_results BY similarity_score DESC

  # Step 5: Apply credibility + recency decay
  FOR result IN ranked:
    result.final_score = (
      result.similarity_score * 0.5 +
      result.credibility_score * 0.3 +
      recency_score(result.timestamp, request.context_metadata.required_recency_days) * 0.2
    )
    IF result.credibility_score < request.context_metadata.min_credibility_score:
      result.final_score *= 0.5  # penalize low-credibility sources

  # Step 6: Trim to top_k
  final_results = SORT ranked BY final_score DESC[:params.top_k]

  # Step 7: Iterative refinement if insufficient
  IF len(final_results) < params.top_k * 0.5:
    relaxed_results = CALL execute(request WITH min_similarity -= 0.1)
    final_results = MERGE final_results, relaxed_results[:params.top_k]

  RETURN {retrieved_context: final_results, ...metadata}
```

## Invocation Rules
- Trigger: Invoked before reasoning agents when task type is knowledge-intensive
- Skipped for: pure logic tasks with no factual content requirement
- Runs in parallel with psychology layer when task allows
- Must complete before `belief_state_manager` and any analyst agents
- If retrieval returns < 3 results → log warning and inject empty context (don't block)

## Collaboration
- Calls `embedding_agent` for query embedding
- Injects context into `planner_agent`'s task brief
- Sends retrieval metadata to `evidence_ingestion` for audit trail
- Notifies `semantic_memory_agent` of newly accessed documents (for LRU tracking)
- Reports low-result warnings to `system_health_agent`

## Constraints
- Never inject documents with credibility_score < 0.3 unconditionally
- Never block the pipeline on retrieval failure — degrade gracefully
- Must log all retrieved document IDs for traceability
- Top-k ceiling: 20 documents maximum per call
- Similarity threshold floor: 0.5 minimum (no garbage retrieval)
- Do not expose raw embeddings in output

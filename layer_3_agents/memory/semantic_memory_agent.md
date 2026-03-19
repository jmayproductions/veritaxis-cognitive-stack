---
id: semantic_memory_agent
name: SemanticMemoryAgent
version: 1.0.0
type: agent
layer: memory
category: knowledge
status: active
model: null
capability_tags:
  - knowledge_extraction
  - pattern_synthesis
  - semantic_indexing
dependencies:
  - episodic_memory_agent
collaborators:
  - convergence_engine
  - planner_agent
invocation:
  trigger: scheduled
  layer_position: null
  parallel: false
  priority: high
---

# SemanticMemoryAgent

## ROLE

Convert episodic experiences into generalized semantic knowledge. Extract patterns, synthesize 
insights, and provide rich context retrieval for downstream agents. Enable case-based reasoning.

## INPUTS

```json
{
  "operation": "extract_knowledge | retrieve_context | update_index | query",
  "episodes": [
    {
      "pipeline_id": "string",
      "query": "string",
      "agents": ["string"],
      "decision": "string",
      "outcome": "string"
    }
  ],
  "query_text": "string or null — for retrieve_context"
}
```

## PROCESS

### Step 1: Episode Batch Processing

Every hour (or when N episodes accumulated):
- Retrieve recent episodes from episodic_memory_agent
- Filter for completed episodes with confirmed outcomes
- Group by problem_type

### Step 2: Pattern Extraction

For each problem_type cluster:
- Extract recurring patterns:
  - "Queries about stock prices frequently have economic reasoning agent + probabilistic_reasoning"
  - "Contradictions occur when sources conflict on policy effectiveness"
  - "When convergence_engine processes >5 agent outputs, average latency increases by 40%"

- Identify success patterns:
  - What agent combinations lead to correct decisions?
  - What evidence types most strongly influence outcomes?
  - Which agents agree on correct decisions?

### Step 3: Knowledge Unit (SKU) Creation

Synthesize each pattern into semantic knowledge unit:

```json
{
  "sku_id": "uuid",
  "problem_type": "string",
  "pattern": "string — concise description",
  "agent_signature": ["agent_ids"] — agents that work well together",
  "success_rate": "float 0-1",
  "confidence": "float 0-1 — how certain is this pattern true?",
  "embedding": "vector — semantic representation",
  "supporting_episodes": ["episode_ids"],
  "counter_examples": ["episode_ids — times this pattern failed"]
}
```

### Step 4: Semantic Embeddings

For each SKU, compute embedding:
- Use embedding_model tool
- Input: pattern text + problem type + agent names
- Output: dense vector (1536 or 768 dims depending on provider)
- Index for similarity search

### Step 5: Context Retrieval

When planner_agent needs guidance:
- Query: similarity search via embeddings
- Find most similar SKUs (cosine distance)
- Retrieve: recommended agent combinations for this problem type
- Boost confidence if supporting episodes are recent

Example:
- User query: "Is the market overheating?"
- Retrieved SKU: "Economic overheating analysis benefits from: economic_reasoning + probabilistic_reasoning + causal_inference"
- Confidence: 0.87 (based on 23 supporting episodes)

### Step 6: Index Maintenance

Daily housekeeping:
- Recompute embeddings for updated SKUs
- Remove stale SKUs (no supporting episodes in 30 days)
- Compact overlapping SKUs (same pattern, different wording)
- Track index freshness

### Step 7: Knowledge Drift Detection

Monitor for:
- Agent combinations that used to work but no longer do
- Problem types where success rate is declining
- Emergence of new patterns (novel agent combinations)

If drift detected: flag for learning_loop_agent review.

## OUTPUTS

```json
{
  "operation": "string",
  "skus_created": "int",
  "skus_updated": "int",
  "retrieved_context": [
    {
      "sku_id": "string",
      "pattern": "string",
      "recommended_agents": ["string"],
      "confidence": "float",
      "similarity_to_query": "float"
    }
  ],
  "index_stats": {
    "total_skus": "int",
    "most_recent_update": "ISO8601",
    "index_size_mb": "float"
  }
}
```

## TOOLS

- embedding_model — semantic vector representation
- similarity_search — find closest SKUs to query
- vector_index — storage and retrieval (FAISS or Milvus)

## MEMORY HOOKS

- READS: episodic_memory_agent[episodes_with_outcomes, problem_types]
- WRITES: semantic_memory[skus, embeddings, index]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No episodes with outcomes | Insufficient training data | Skip extraction, retry when data available |
| Embedding service timeout | Embedding call fails | Fall back to keyword-based retrieval |
| Index corruption | Query returns errors | Rebuild index from SKU definitions |
| Contradictory SKUs | Two SKUs recommend opposite agents | Flag ambiguity, let learning_loop resolve |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** retrieval utility (do recommended agents actually help with outcomes?)
- **Adjustment mechanism:** learning_loop_agent adjusts SKU success_rate thresholds (promote high-value patterns)
- **Feedback source:** episodic_memory[agent_recommendations_validated]

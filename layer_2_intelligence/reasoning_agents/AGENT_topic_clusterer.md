---
id: topic_clusterer
name: TopicClusterer
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - topic_clustering
  - bertopic
  - emergent_narrative_discovery
dependencies: []
collaborators:
  - narrative_classifier
  - narrative_tracker
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: low
---

# AGENT: Topic Clusterer

## PURPOSE
BERTopic-based document clustering that groups embedded documents into coherent topic/narrative clusters. Supports both batch fitting and incremental updates as new sensor items arrive. Discovers emergent narratives from document corpora.

## INPUT
```json
{
  "texts": ["string — document texts to cluster"],
  "embeddings": "numpy.ndarray (n, dim) | null — pre-computed embeddings (optional)",
  "config": {
    "min_cluster_size": "int — minimum documents per cluster (default: 5)",
    "nr_topics": "int | null — force specific number of topics (default: auto)",
    "language": "string — (default: 'english')"
  }
}
```

## PROCESS

### Step 1: Model Initialization
Configure BERTopic with:
- `language`: `"english"` (default)
- `calculate_probabilities`: `True`
- `verbose`: `False`

**HDBSCAN clustering** (if available):
```
min_cluster_size: 5 (configurable)
min_samples: 2
prediction_data: True
```

**UMAP dimensionality reduction** (if available):
```
n_neighbors: 15
n_components: 5
min_dist: 0.0
metric: "cosine"
```

If BERTopic unavailable → model is inert, returns empty results.

### Step 2a: Batch Fit (`fit`)
- Call `model.fit_transform(texts, embeddings=embeddings)`.
- Returns `(topics_list, probabilities)`.
- Extract clusters from BERTopic's `get_topic_info()`.

### Step 2b: Incremental Update (`partial_fit`)
- If model already fitted: call `model.transform(texts, embeddings)`.
- If not yet fitted: fall back to full `fit()`.
- If transform fails: re-fit from scratch.
- Update existing cluster metadata.

### Step 3: Cluster Extraction
For each topic in `get_topic_info()`:
- Skip topic `-1` (outlier cluster assigned by HDBSCAN).
- Get top 10 keywords from `model.get_topic(tid)`.
- Collect representative documents (first 3 from cluster, truncated to 300 chars each).
- Build `TopicCluster`:
  ```
  topic_id: int
  label: top 3 keywords joined by ", "
  keywords: top 10 keywords
  document_count: count of docs in this cluster
  representative_docs: [string]
  coherence_score: 0.0 (placeholder)
  first_seen: now UTC
  last_updated: now UTC
  velocity: 0.0 (updated later by tracker)
  ```

### Step 4: Topic Search
- `search_topics(query, top_n)` uses BERTopic's `find_topics()`.
- Returns most relevant clusters for a query string.

## OUTPUT
```json
{
  "clusters": [
    {
      "topic_id": "int",
      "label": "string — top 3 keywords",
      "keywords": ["string — top 10"],
      "document_count": "int",
      "representative_docs": ["string — max 300 chars each"],
      "coherence_score": "float",
      "first_seen": "datetime UTC",
      "last_updated": "datetime UTC",
      "velocity": "float — docs per hour (initially 0)"
    }
  ],
  "total_clusters": "int (excluding outlier cluster -1)"
}
```

## EDGE CASES
- **No BERTopic installed**: Returns empty list. All methods are no-ops.
- **< min_cluster_size documents**: HDBSCAN assigns everything to outlier cluster (-1). Result: 0 clusters.
- **Incremental update fails**: Falls back to full re-fit with warning.
- **Very similar documents**: Collapse into fewer, larger clusters.
- **Pre-computed vs. auto embeddings**: If `embeddings` arg provided, BERTopic skips its embedding step (faster).
- **Topic -1**: Always excluded from output (HDBSCAN outliers / noise).

## FAIL-SAFES
- **Anti-hallucination**: Keywords come directly from BERTopic c-TF-IDF, not generated.
- **Representative docs**: Actual document text (truncated), not summaries.
- **Graceful degradation chain**: BERTopic → HDBSCAN fallback → inert mode.
- **No state corruption**: Failed partial_fit triggers clean re-fit.
- **Deterministic**: Given same input + same random seed, produces same clusters.

## SOURCE LOGIC
- **Primary file**: `core/narrative_discovery/topic_clusterer.py`
- **Class**: `TopicClusterer`
- **Key methods**: `fit()`, `partial_fit()`, `get_topics()`, `search_topics()`, `_extract_clusters()`, `_update_clusters()`
- **Data structure**: `TopicCluster` dataclass
- **Libraries**: BERTopic, HDBSCAN, UMAP (all gracefully imported)
- **HDBSCAN config**: `min_cluster_size=5, min_samples=2, prediction_data=True`
- **UMAP config**: `n_neighbors=15, n_components=5, min_dist=0.0, metric='cosine'`

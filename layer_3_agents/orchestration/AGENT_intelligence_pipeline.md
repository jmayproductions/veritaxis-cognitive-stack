---
id: intelligence_pipeline
name: IntelligencePipeline
version: 1.0.0
type: orchestrator
layer: orchestration
category: routing
status: active
capability_tags:
  - intelligence_pipeline
  - full_loop_wiring
  - brain_stem
dependencies:
  - data_ingest_engine
  - orchestration_god_tier
  - analysis_store
collaborators:
  - unified_orchestrator
  - enhanced_rag_service
  - orchestration_content_generator
  - signal_weighting_agent
  - narrative_orchestrator_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: false
  priority: critical
---

# AGENT: Intelligence Pipeline

## PURPOSE
Wires all Veritaxis pipeline stages into a continuous intelligence loop. Acts as the "brain stem" connecting OSINT sensors through narrative discovery, entity extraction, knowledge graph construction, credibility scoring, event intelligence, and geopolitical analysis. Can run continuously via scheduler or process ad-hoc document batches.

## INPUT

### Continuous mode (scheduler-driven)
Automatically receives `SensorItem` batches from `FeedScheduler.on_items()` callback.

### Ad-hoc batch mode
```json
{
  "documents": [
    {
      "content": "string — text content",
      "source_name": "string — origin identifier",
      "item_id": "string — unique document ID"
    }
  ]
}
```

## PROCESS

### Architecture: Component Layers

| Layer | Components |
|-------|-----------|
| **Sensor** | RSSCollector, TwitterCollector, TelegramCollector, RedditCollector, YouTubeTranscriptCollector, FeedScheduler, IngestRouter, StreamMonitor |
| **Discovery** | DocumentEmbedder, TopicClusterer, NarrativeClassifier, NarrativeTracker, NarrativeAlerts |
| **Graph** | EntityExtractor, EntityResolver, RelationExtractor, GraphWriter, GraphQueries |
| **Credibility** | CredibilityEngine |
| **Events** | EventExtractor, TemporalParser, EventDeduplicator, EventGraphWriter |
| **Geopolitics** | GeopoliticalImpactScorer |
| **Deep Analysis** | GodTierOrchestrator (optional) |
| **Persistence** | AnalysisStore (optional) |
| **Delivery** | WebhookDispatcher (optional), ContentGenerator (optional) |
| **Journalism** | SignalWeightingAgent → NarrativeOrchestratorAgent → Output Agents (19 agents in `journalism/`) |

### Pipeline Execution: process_documents(documents)

**Stage 1: Embed**
```
embedded = DocumentEmbedder.embed_documents(documents)
embeddings = np.array([e.embedding for e in embedded])
```

**Stage 2: Cluster**
```
clusters = TopicClusterer.fit(texts, embeddings)
```

**Stage 3: Classify Narratives**
```
for cluster in clusters:
    classification = NarrativeClassifier.classify_cluster(
        representative_texts=cluster.representative_docs,
        keywords=cluster.keywords,
        topic_id=cluster.topic_id
    )
    NarrativeTracker.update(classification, source_names)
```

**Stage 4: Entity Extraction + Graph**
```
for text, doc in zip(texts, documents):
    entities_raw = EntityExtractor.extract(text, doc.item_id)
resolved = EntityResolver.resolve(all_entities_raw)
GraphWriter.write_entities(resolved)
relations = RelationExtractor.extract_batch(texts, resolved)
GraphWriter.write_relations(relations)
```

**Stage 5: Event Extraction**
```
raw_events = EventExtractor.extract_batch(texts, source_names)
for event in raw_events:
    if event.date_text:
        event.parsed_date = TemporalParser.parse(event.date_text)
canonical_events = EventDeduplicator.deduplicate(raw_events)
EventGraphWriter.write_events(canonical_events)
```

**Stage 6: Credibility Scoring**
```
unique_sources = deduplicate(source_names)
cred_scores = CredibilityEngine.score_batch(unique_sources)
```

**Stage 7: Geopolitical Assessment**
```
for classification in classifications:
    assessment = GeopoliticalImpactScorer.assess_narrative(
        label=classification.label,
        texts=[classification.evidence_snippets[0]],
        actors=classification.actors
    )
```

**Stage 8: Alert Evaluation**
```
new_alerts = NarrativeAlerts.evaluate(NarrativeTracker.get_active())
```

**Stage 9: Journalism Output Pipeline (optional)**
```
# Feed intelligence results into journalism agents for structured output
for narrative in classifications:
    weighted = SignalWeightingAgent.score(
        findings=narrative.evidence,
        entity_graph=graph_data,
        event_context=canonical_events,
        bias_scores=bias_data,
        credibility_scores=cred_scores
    )
    if weighted.priority_tier in ("high", "critical"):
        # Counter-narrative defense before publishing
        resilience = CounterNarrativeAgent.analyze(narrative, graph_data)
        if resilience.score >= 70:
            # Generate multi-format outputs
            formats = NarrativeOrchestratorAgent.route(
                investigation_summary=weighted,
                audience_type=target_audience,
                urgency_level=weighted.priority_tier
            )
            # Outputs dispatched to: tweet_thread, longform_expose,
            # carousel, video_script, social_post, infographic
            # All validated by CredibilityGuardAgent before release
            # Distribution sequenced by DistributionStrategyAgent
```

### Continuous Mode: _on_sensor_items(items)

```
1. StreamMonitor.record_items(items)
2. IngestRouter.route_items(items)           # provenance + vector store
3. Convert SensorItems → document dicts
4. process_documents(documents)              # full pipeline above
5. If GodTierOrchestrator available:
   a. For each item → run_pipeline(text, context) — offloaded to thread pool
   b. Record source publication event (source_history_db)
   c. Evaluate anomaly alerts (burst, coordination, risk-band)
   d. Persist analysis result (AnalysisStore)
   e. Fire webhook alerts if thresholds crossed
   f. Auto-enqueue high-signal items for review
```

### Auto-Enqueue Logic
```
bands = env(PIPELINE_AUTO_ENQUEUE_BANDS, default="High,Critical")
output_types = env(PIPELINE_AUTO_ENQUEUE_OUTPUT_TYPES, default="tweet_thread")

if integrity_band in bands:
    for output_type in output_types:
        generate content (tweet_thread | blog_post | executive_brief)
        enqueue_for_review(content, analysis_summary)
```

## OUTPUT

### process_documents result
```json
{
  "narratives": [
    {"label": "string", "frame": "string", "confidence": "float", "velocity": "float"}
  ],
  "entities": [
    {"id": "string", "name": "string", "type": "string"}
  ],
  "events": [
    {"id": "string", "type": "string", "description": "string (200 chars)", "location": "string", "sources": "int"}
  ],
  "credibility_scores": [
    {"source": "string", "score": "float", "state_affiliated": "bool"}
  ],
  "geopolitical_signals": [
    {"subject": "string", "impact": "float", "regions": ["string"], "coordination": "float"}
  ],
  "alerts": [
    {"type": "string", "severity": "string", "message": "string"}
  ]
}
```

### get_pipeline_status result
```json
{
  "scheduler": {},
  "monitor": {},
  "ingest": {},
  "graph": {},
  "credibility": {},
  "geopolitics": {}
}
```

## EDGE CASES
- **GodTierOrchestrator unavailable**: Deep analysis skipped. Basic pipeline still runs.
- **AnalysisStore unavailable**: Results not persisted but pipeline continues.
- **WebhookDispatcher unavailable**: No external alerts fired.
- **ContentGenerator unavailable**: Auto-enqueue disabled.
- **Empty documents list**: Returns empty result arrays. No processing.
- **No embeddings (embedding fails)**: Clustering skipped. Entities/events still extracted.
- **Neo4j unavailable**: GraphWriter falls back to NetworkX.
- **Single item GodTier failure**: Logged, other items continue independently.
- **source_history_db unavailable**: Source publication events not recorded. Pipeline continues.
- **anomaly_alerts unavailable**: Anomaly evaluation skipped.

## FAIL-SAFES
- **Graceful imports**: 7 optional components (GodTier, AnalysisStore, WebhookDispatcher, ContentGenerator, ReviewEnqueue, SourceHistoryDB, AnomalyAlerts) use try/except at module level.
- **Per-item isolation**: GodTier batch processes each item independently — one failure doesn't abort the batch.
- **Thread pool offload**: CPU-bound NLP (GodTier) runs via `run_in_executor` to avoid blocking asyncio.
- **Result truncation**: Entities capped at 50, events capped at 50, descriptions at 200 chars in output.
- **Auto-enqueue guards**: Only fires for configured bands. Each output type independently try/except wrapped.
- **Stop cleanup**: `stop()` closes graph writer connections.

## SOURCE LOGIC
- **Primary file**: `core/intelligence_pipeline.py`
- **Class**: `IntelligencePipeline`
- **Key methods**: `start()`, `stop()`, `process_documents()`, `_on_sensor_items()`, `_run_god_tier_batch()`, `get_pipeline_status()`
- **Imports**: 30+ direct imports spanning all 6 subsystem packages
- **Optional deps**: `GodTierOrchestrator`, `AnalysisStore`, `WebhookDispatcher`, `ContentGenerator`, `review_enqueue`, `source_history_db`, `anomaly_alerts`

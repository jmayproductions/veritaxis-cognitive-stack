# UTILS REPOSITORY INGESTION REPORT
# ═══════════════════════════════════
# Source: S:\MaySkull\utils\
# Target: Veritaxis Cognitive Stack (30 modules, 155 agents, 7 layers)
# Generated: 2026-03-17 | Engine: Veritaxis Cognitive Stack Upgrade Engine v1.0

---

## PHASE 1 — SYSTEM ALIGNMENT

```
Layer 0: Thinking Paradigms      → 34 paradigms (6 Python engines)
Layer 1: Reasoning Engines       → decision_os, conflict_resolution, graceful_degradation, itt_engine
Layer 2: Intelligence Engines    → assumption_translator, rag_system
Layer 3: Agents                  → 155 across 36 categories
Layer 4: MaySkull Core           → 33 production modules
Layer 5: Platforms               → parmenion, frameworks, gamedev, audio_music
Layer 6: Domains                 → yes_chef, memoir, failsafe_system, system_scaffold
```

---

## PHASE 2 — REPO TRIAGE

**Scanned:** 250+ items in S:\MaySkull\utils\
**Extracted (directory, source available):** 60+ repos
**High-value after dedup/deprecation filter:** 14 repos
**Deprecated/superseded (REJECTED):** twint (dead API), tweeds (deprecated), OSINT-Framework (link directory only)

---

## PHASE 3 — INGESTION UNITS

---

### 🔥 INGESTION UNIT: ReasoningBenchmarkEngine

**Source Repo:**
`S:\MaySkull\utils\reasoning-gym-main\`

**Maps To Layer:**
1

**System Role:**
engine

---

**EXTRACTED CAPABILITY:**
Procedural dataset generator with 105 distinct reasoning task types and algorithmic answer verification. Covers arithmetic (21 tasks), algebra (6), logic/constraint-satisfaction (8), games/puzzles (18), graphs (5), geometry (2), cognition (8), algorithmic/string (36), induction (2), code execution (2), vision/ARC (3), probability (1). Each task implements `score_answer() → float` with verification ranging from exact match to CSP solving to state-machine simulation.

Core pattern: `ProceduralDataset` base class generates infinite items by seed+index. `BaseCurriculum` drives progressive difficulty. `CompositeDataset` mixes weighted task types.

---

**CONVERSION TYPE:**

[x] New Engine

---

**MD AGENT SPEC:**

```yaml
agent_name: reasoning_benchmark_engine
role: Generate calibrated reasoning challenges and verify answers algorithmically
inputs:
  - task_type: string (105 types: knights_knaves, sudoku, propositional_logic, etc.)
  - difficulty: int (1-10, curriculum-driven)
  - seed: int (deterministic generation)
  - count: int (number of items)
outputs:
  - challenge: dict (question, metadata, oracle_answer)
  - score: float (0.0-1.0, algorithmically verified)
  - score_stats: {n, mean, std, min, max}
logic:
  1. Select ProceduralDataset by task_type
  2. Configure difficulty via BaseCurriculum attributes
  3. Generate items deterministically (seed + index)
  4. Accept answer → route to task-specific scorer
  5. Return verified score with stats
dependencies:
  - sympy (algebra verification)
  - python-constraint (CSP solving)
  - numpy (statistical scoring)
execution_mode: on_demand | batch
```

---

**INTEGRATION PATH:**

- Runs as L1 engine invoked by L3 `confidence_calibration` agent and `learning_loop_agent`
- Triggered when system needs to benchmark its own reasoning accuracy
- Feeds into: L3 `confidence_weighting_agent` (calibrates paradigm trust scores)
- Secondary use: training data generation for fine-tuning

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (self-assessment of reasoning capability)
- Autonomy: ↑ (auto-calibration of paradigm confidence)
- Revenue Potential: ↑ (sell reasoning benchmarks as API)
- Complexity: Medium

---
---

### 🔥 INGESTION UNIT: UniversalDocumentIngestionEngine

**Source Repo:**
`S:\MaySkull\utils\universal-ingestor\`

**Maps To Layer:**
2

**System Role:**
engine

---

**EXTRACTED CAPABILITY:**
Production-grade multi-format document ingestion pipeline with 9 major subsystems:
1. **File Discovery** — recursive scanning, SHA-256 dedup, MIME detection, EXIF extraction
2. **Multi-Format Loading** — PDF, DOCX, TXT, MD, RTF, HTML, images (PNG/JPG/GIF/WebP/TIFF), video (MP4/AVI/MOV), code (Python/JS/Java/C++/SQL), data (JSON/CSV/XML)
3. **Image Preprocessing** — auto-rotate (EXIF), deskew (Hough), denoise (NL-means), upscale
4. **Video Preprocessing** — keyframe extraction, frame dedup (imagehash), audio extraction (librosa)
5. **OCR** — Tesseract (GPU) + PaddleOCR + table extraction (line detection → CSV/JSON/HTML)
6. **AI Enrichment** — NER (spaCy), language detection, keyphrase extraction (TF-IDF), object detection (YOLO), image captioning (BLIP), sentiment analysis
7. **Intelligent Chunking** — sentence/paragraph/fixed-size with overlap and boundary intelligence
8. **Vector Storage** — FAISS index + SentenceTransformer embeddings + SQLite/MongoDB metadata
9. **Safety** — PII/PHI detection, NSFW filtering, toxicity detection, audit trails

Full pipeline orchestration with checkpointing, resume, and resource monitoring.

---

**CONVERSION TYPE:**

[x] New Engine
[x] Upgrade Existing Agent (`data_ingest_engine` in L3/extraction → wire to this)

---

**MD AGENT SPEC:**

```yaml
agent_name: universal_ingestion_engine
role: Ingest any document format into the cognitive stack's knowledge base
inputs:
  - source_path: string (file or directory)
  - config: UniversalIngestorConfig (format routes, OCR backend, chunk strategy, embedding model)
outputs:
  - documents: List[Document] (chunked, embedded, enriched)
  - faiss_index: FAISSVectorStore (similarity-searchable)
  - metadata_db: SQLite | MongoDB (full provenance + entity annotations)
  - stats: {files_processed, chunks_created, entities_found, duplicates_skipped}
logic:
  1. FileScanner discovers + deduplicates files
  2. LoaderManager routes by format (TextLoader/CodeLoader/ImageLoader/PDFLoader)
  3. PreprocessingPipeline corrects images/video
  4. OCR pipeline extracts text from non-native sources
  5. AI enrichment annotates (NER, keyphrases, sentiment)
  6. TextChunker splits with configurable strategy
  7. EmbeddingGenerator vectorizes chunks
  8. FAISSVectorStore persists for retrieval
  9. Safety layer flags PII/NSFW/toxicity
dependencies:
  - tesseract | paddleocr
  - spacy (NER)
  - sentence-transformers (embeddings)
  - faiss-cpu | faiss-gpu
  - ultralytics (YOLO)
execution_mode: batch | streaming
```

---

**EXISTING AGENT UPGRADE:**

```yaml
target_agent: layer_3_agents/extraction/AGENT_data_ingest_engine.md
upgrade_type: backend_engine_binding
new_capabilities:
  - Wire UniversalIngestionEngine as the execution backend
  - Add OCR pathway (currently absent)
  - Add image/video ingestion (currently text-only)
  - Add PII/safety scanning (new capability)
  - Add intelligent chunking (replace simple normalization)
```

---

**INTEGRATION PATH:**

- Replaces manual ingestion in L2. All L3 extraction agents route through this.
- Triggered by: any new data source event, user upload, scheduled crawl
- Feeds into: `rag_system` (L2), `document_embedder` (L3), `entity_extractor` (L3)

---

**SYSTEM IMPACT:**

- Intelligence: ↑↑ (any format → knowledge base)
- Autonomy: ↑↑ (fully automated ingest pipeline)
- Revenue Potential: ↑ (document processing as service)
- Complexity: High

---
---

### 🔥 INGESTION UNIT: FactVerificationEngine

**Source Repo:**
`S:\MaySkull\utils\DeFactoNLP-master\`

**Maps To Layer:**
2

**System Role:**
engine

---

**EXTRACTED CAPABILITY:**
Multi-stage automated fact-checking pipeline. Given a claim:
1. **Document Retrieval** — TF-IDF + NER entity lookup + OpenIE triple extraction → rank candidate docs
2. **Sentence Retrieval** — TF-IDF + sentence-transformer embeddings + triple-based semantic matching → extract evidence sentences
3. **Textual Entailment (RTE)** — Decomposable attention model classifies: SUPPORTS / REFUTES / NOT ENOUGH INFO
4. **Label Classification** — Random Forest on entailment probabilities → final verdict
5. **Triple/Relation Extraction** — Stanford CoreNLP OpenIE + ClausIE → subject-predicate-object triples

Achieved 5th in F1 Evidence Score on FEVER 2018. True algorithmic fact-checking, not wrapper.

---

**CONVERSION TYPE:**

[x] New Engine

---

**MD AGENT SPEC:**

```yaml
agent_name: fact_verification_engine
role: Verify claims against evidence corpus using retrieval + entailment
inputs:
  - claim: string
  - corpus: string (path to knowledge base / Wikipedia dump / FAISS index)
outputs:
  - verdict: SUPPORTS | REFUTES | NOT_ENOUGH_INFO
  - evidence: List[{doc_id, sentence, score}]
  - confidence: float (0.0-1.0)
  - triples: List[{subject, predicate, object}]
logic:
  1. Extract entities from claim (spaCy NER)
  2. TF-IDF + NER + triple retrieval → top-k documents
  3. Sentence-level retrieval → top-5 evidence sentences
  4. Run RTE model on (claim, evidence) pairs
  5. Random Forest classifier → final label
  6. Return verdict + evidence + confidence
dependencies:
  - spacy
  - sentence-transformers
  - scikit-learn (Random Forest)
  - stanford-corenlp (OpenIE)
execution_mode: on_demand
```

---

**INTEGRATION PATH:**

- Runs as L2 engine invoked by L3 `source_credibility_agent` and `biascheck_agent`
- Triggered when any agent produces a factual claim that needs verification
- Feeds into: `contradiction_resolver` (L3), `narrative_analyst_agent` (L3)

---

**SYSTEM IMPACT:**

- Intelligence: ↑↑ (automated fact-checking — currently absent)
- Autonomy: ↑ (self-verifies before outputting claims)
- Revenue Potential: ↑↑ (fact-checking API)
- Complexity: Medium

---
---

### 🔥 INGESTION UNIT: DocumentLayoutAnalysisEngine

**Source Repo:**
`S:\MaySkull\utils\deepdoctection-master\`

**Maps To Layer:**
2

**System Role:**
engine

---

**EXTRACTED CAPABILITY:**
Enterprise document layout analysis: Detectron2 object detection identifies document regions (text, title, table, list, figure), multi-backend OCR (Tesseract/DocTr/AWS Textract), table cell segmentation, reading order determination, and LayoutLM-based token classification. Converts scanned PDFs/images into structured JSON with bounding boxes, semantic labels, and reading sequence.

---

**CONVERSION TYPE:**

[x] New Engine

---

**MD AGENT SPEC:**

```yaml
agent_name: document_layout_engine
role: Detect document structure, extract text with spatial awareness and reading order
inputs:
  - document: PDF | Image (JPEG/PNG)
  - ocr_backend: tesseract | doctr | textract
outputs:
  - pages: List[{regions: [{type, bbox, text, confidence, reading_order}]}]
  - tables: List[{cells: [{row, col, text}]}]
  - metadata: {page_count, detected_language, orientation}
logic:
  1. Detectron2 layout detection → region bounding boxes
  2. Classify regions (text/title/table/list/figure)
  3. Route tables → LayoutSegmentation for cell extraction
  4. Route text regions → OCR backend
  5. ReadingOrder determines logical flow
  6. LayoutLM refines token classification
dependencies:
  - detectron2 (PyTorch)
  - pdfplumber
  - tesseract | python-doctr
  - fasttext (language detection)
execution_mode: batch | on_demand
```

---

**INTEGRATION PATH:**

- Sits between file loading and `universal_ingestion_engine` text extraction
- Triggered by: PDF/image documents entering the ingestion pipeline
- Feeds into: `universal_ingestion_engine` (chunking), `entity_extractor` (L3)

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (understands document structure, not just text)
- Autonomy: ↑ (processes scanned documents autonomously)
- Revenue Potential: ↑ (document digitization service)
- Complexity: High

---
---

### 🔥 INGESTION UNIT: MultiFormatDocumentParser

**Source Repo:**
`S:\MaySkull\utils\MegaParse-main\`

**Maps To Layer:**
2

**System Role:**
engine

---

**EXTRACTED CAPABILITY:**
Zero-information-loss document conversion. YOLOv10s-DocLayNet (ONNX) for 11-class layout detection, DocTr for OCR, strategy selector (vision vs text-based per page), optional GPT-4V/Claude 3.5 multimodal parsing for complex layouts. Outputs structured markdown with semantic blocks (Caption, Footnote, Formula, List-item, Page-header, Table, Section-header, Title, etc.). Handles PDF, DOCX, PPT, XLS/CSV.

---

**CONVERSION TYPE:**

[x] New Engine

---

**MD AGENT SPEC:**

```yaml
agent_name: megaparse_engine
role: Convert multi-format documents to structured markdown/JSON with zero information loss
inputs:
  - document: PDF | DOCX | PPT | XLS | CSV | Image
  - strategy: auto | vision | text
  - llm_backend: null | gpt-4v | claude-3.5 (for complex layouts)
outputs:
  - markdown: string (semantically structured)
  - blocks: List[{type: Caption|Table|Title|..., content, page, bbox}]
  - metadata: {pages, strategy_per_page, language, orientation}
logic:
  1. Load document, render pages
  2. Per-page strategy selection (heuristic: text density → auto-route)
  3. YOLOv10s layout detection → 11-class region map
  4. DocTr OCR for image-based pages
  5. Format blocks → structured markdown
  6. Optional LLM refinement for ambiguous layouts
dependencies:
  - onnxruntime (YOLOv10s model)
  - python-doctr
  - unstructured (fallback parser)
execution_mode: batch | on_demand
```

---

**INTEGRATION PATH:**

- Runs as frontend to `universal_ingestion_engine` for document-heavy workflows
- Triggered by: document upload, crawl output
- Feeds into: `universal_ingestion_engine` (text pipeline), `rag_system` (L2)

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (preserves structure humans see)
- Autonomy: → (requires models)
- Revenue Potential: ↑ (document conversion API)
- Complexity: Medium

---
---

### 🔥 INGESTION UNIT: AIContentAuthenticityAgent

**Source Repo:**
`S:\MaySkull\utils\TypeTruth-main\`

**Maps To Layer:**
3

**System Role:**
agent

---

**EXTRACTED CAPABILITY:**
Paragraph-level and sentence-level AI vs. human text detection. `AIDetector` class produces confidence scores per paragraph. `ContentGeneratorChecker` does sentence-level granularity. Visualization via heatmaps. Uses OpenAI API or free bearer keys for detection.

---

**CONVERSION TYPE:**

[x] New Agent

---

**MD AGENT SPEC:**

```yaml
agent_name: content_authenticity_agent
role: Detect AI-generated vs. human-written text at paragraph and sentence granularity
inputs:
  - text: string
  - granularity: paragraph | sentence
outputs:
  - verdict: AI_GENERATED | HUMAN_WRITTEN | MIXED
  - confidence: float (0.0-1.0)
  - segments: List[{text, label, confidence}]
  - overall_ai_ratio: float
logic:
  1. Split text by granularity (paragraph or sentence)
  2. Run each segment through AIDetector
  3. Score per segment (confidence threshold)
  4. Aggregate → overall verdict + AI ratio
  5. Flag mixed content with segment-level detail
dependencies:
  - openai (API for detection model)
execution_mode: on_demand | pipeline_stage
```

---

**INTEGRATION PATH:**

- Runs as L3 agent in the `validation/` category
- Triggered by: content ingestion, source verification workflows, fact-checking pipeline
- Feeds into: `source_credibility_agent` (trust score modifier), `biascheck_agent`

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (detects synthetic content — currently blind to this)
- Autonomy: → (depends on external API)
- Revenue Potential: ↑↑ (content authentication as service)
- Complexity: Low

---
---

### 🔥 INGESTION UNIT: DomainReconEngine (web-check)

**Source Repo:**
`S:\MaySkull\utils\web-check-master\`

**Maps To Layer:**
3

**System Role:**
agent (upgrade existing)

---

**EXTRACTED CAPABILITY:**
Comprehensive domain reconnaissance: DNS enumeration (all record types), SSL/TLS certificate analysis, WHOIS parsing, WAF/firewall detection (6+ providers), tech stack fingerprinting (Wappalyzer), threat intelligence (Google Safe Browsing + URLhaus), mail config analysis (SPF/DKIM/DMARC), social tags extraction, linked page enumeration, traceroute, domain ranking (Tranco). 15 independent recon modules, each a standalone API endpoint.

---

**CONVERSION TYPE:**

[x] Upgrade Existing Agent

---

**EXISTING AGENT UPGRADE:**

```yaml
target_agent: layer_3_agents/osint/web_intelligence_agent.md
upgrade_type: capability_expansion
new_capabilities:
  - dns_enumeration: All record types (A, AAAA, MX, TXT, NS, CNAME, SOA, SRV, PTR)
  - ssl_analysis: Certificate chain extraction, issuer, validity, fingerprint
  - whois_parsing: Registrant, admin email, creation/expiry dates
  - waf_detection: Cloudflare, AWS WAF, Akamai, Sucuri, Barracuda, F5
  - tech_fingerprinting: Wappalyzer-based framework/CMS detection
  - threat_intel: Google Safe Browsing + URLhaus abuse database
  - mail_config: SPF/DKIM/DMARC provider verification
  - domain_ranking: Tranco top-100M lookup
```

---

**INTEGRATION PATH:**

- Upgrades existing `web_intelligence_agent` in L3/osint
- Triggered by: domain investigation, source verification, threat assessment
- Feeds into: `source_credibility_agent`, `AGENT_credibility_engine`, `AGENT_geopolitical_impact_scorer`

---

**SYSTEM IMPACT:**

- Intelligence: ↑↑ (transforms web_intelligence from crawl-only to full recon)
- Autonomy: ↑ (automated infrastructure assessment)
- Revenue Potential: ↑ (domain audit reports)
- Complexity: Medium

---
---

### 🔥 INGESTION UNIT: UsernameEnumerationAgent (sherlock)

**Source Repo:**
`S:\MaySkull\utils\sherlock-master\`

**Maps To Layer:**
3

**System Role:**
agent (upgrade existing)

---

**EXTRACTED CAPABILITY:**
Parallel async username enumeration across 600+ social media platforms. Pattern matching: status code detection vs. message-based detection with false positive exclusion. Returns claimed/unclaimed/unknown status per platform with response times. Full site database in JSON with URL patterns and detection rules.

---

**CONVERSION TYPE:**

[x] Upgrade Existing Agent

---

**EXISTING AGENT UPGRADE:**

```yaml
target_agent: layer_3_agents/osint/social_network_agent.md
upgrade_type: capability_expansion
new_capabilities:
  - username_enumeration: 600+ platforms simultaneous scan
  - presence_detection: Status code + message pattern matching
  - false_positive_filtering: Consulted exclusion lists per site
  - platform_database: Structured JSON with URL templates, error patterns, detection rules
  - async_execution: Parallel HTTP with configurable concurrency
```

---

**INTEGRATION PATH:**

- Upgrades `social_network_agent` in L3/osint
- Triggered by: person investigation, identity correlation
- Feeds into: `entity_mapper_agent` (L3/analysts), `AGENT_entity_extractor`

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (cross-platform identity mapping)
- Autonomy: ↑ (600+ sites automated)
- Revenue Potential: ↑ (identity verification service)
- Complexity: Low

---
---

### 🔥 INGESTION UNIT: SocialMediaBehavioralProfiler

**Source Repo:**
`S:\MaySkull\utils\tweets_analyzer-master\`

**Maps To Layer:**
3

**System Role:**
agent

---

**EXTRACTED CAPABILITY:**
Behavioral profile generation from social media activity. Temporal profiling (24-hour heatmap, 7-day pattern), language distribution, device/client detection, geolocation aggregation, hashtag frequency, retweet/mention network extraction, median-based anomaly flagging (above 1.33× median = signal, below 0.66× = gap). Generates behavioral fingerprint from activity patterns.

---

**CONVERSION TYPE:**

[x] New Agent

---

**MD AGENT SPEC:**

```yaml
agent_name: behavioral_profiler_agent
role: Generate behavioral fingerprint from social media activity patterns
inputs:
  - user_timeline: List[{text, timestamp, source, location, hashtags, mentions, retweets}]
  - analysis_depth: basic | full
outputs:
  - temporal_profile: {hourly_distribution[24], weekly_distribution[7], active_hours, sleep_hours}
  - language_profile: {languages: [{lang, percentage}]}
  - device_profile: {clients: [{source, percentage}]}
  - engagement_network: {top_retweets: [{user, count}], top_mentions: [{user, count}]}
  - content_profile: {top_hashtags, top_domains, content_type_ratio}
  - anomalies: [{metric, value, threshold, flag}]
logic:
  1. Bucket tweets by hour (UTC-adjusted) and weekday
  2. Compute frequency tables (Counter) for all entity types
  3. Calculate mean/median per distribution
  4. Flag anomalies: > 1.33× median (high signal), < 0.66× median (gap)
  5. Extract engagement graph (retweet/mention networks)
  6. Aggregate → unified behavioral profile
dependencies: []
execution_mode: on_demand
```

---

**INTEGRATION PATH:**

- New agent in L3/analysts
- Triggered by: social OSINT investigation, person-of-interest profiling
- Feeds into: `entity_mapper_agent`, `source_credibility_agent`, `AGENT_anomaly_alerts`

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (behavioral fingerprinting — currently absent)
- Autonomy: → (needs timeline data)
- Revenue Potential: ↑ (social analytics API)
- Complexity: Low

---
---

### 🔥 INGESTION UNIT: IntelligenceAnalysisFramework (TSUKUYOMI)

**Source Repo:**
`S:\MaySkull\utils\TSUKUYOMI-extracted\TSUKUYOMI-main\`

**Maps To Layer:**
3

**System Role:**
agent

---

**EXTRACTED CAPABILITY:**
IC-compliant structured intelligence analysis framework. 26 modular `.tsukuyomi` prompt components covering: OSINT collection, economic/strategic analysis, infrastructure vulnerability assessment, correlation matrices, cognitive bias detection, multi-factor trend analysis, and session state management. Adaptive personality cores. Designed for LLM orchestration (Claude/GPT/Gemini).

---

**CONVERSION TYPE:**

[x] New Agent

---

**MD AGENT SPEC:**

```yaml
agent_name: structured_intelligence_analyst
role: IC-compliant structured analysis using modular intelligence components
inputs:
  - query: string (intelligence question)
  - analysis_type: osint | economic | strategic | infrastructure | correlation | trend
  - session_state: dict | null
outputs:
  - assessment: structured intelligence product (IC format)
  - confidence: float with analytic confidence level
  - sources: List[{source, reliability_rating}]
  - bias_flags: List[{bias_type, mitigation}]
logic:
  1. Classify query → select analysis modules
  2. Load personality core for domain adaptation
  3. Execute structured analysis sequence (collection → analysis → assessment)
  4. Run bias detection pass
  5. Format as IC-standard intelligence product
  6. Maintain session state for follow-up queries
dependencies:
  - llm_backend (Claude/GPT/Gemini)
execution_mode: conversational | on_demand
```

---

**INTEGRATION PATH:**

- New agent in L3/analysts or L3/geopolitics
- Triggered by: geopolitical queries, strategic analysis requests
- Feeds into: `AGENT_geopolitical_impact_scorer`, `narrative_analyst_agent`, `AGENT_credibility_engine`

---

**SYSTEM IMPACT:**

- Intelligence: ↑↑ (professional IC-grade analysis framework)
- Autonomy: ↑ (structured methodology reduces hallucination)
- Revenue Potential: ↑↑ (intelligence analysis product)
- Complexity: Medium

---
---

### 🔥 INGESTION UNIT: AudioClassificationEngine

**Source Repo:**
`S:\MaySkull\utils\cnn-audio-recognition-master\`

**Maps To Layer:**
2

**System Role:**
engine

---

**EXTRACTED CAPABILITY:**
Audio → classification via CNN on mel-spectrogram features. Librosa feature extraction pipeline: STFT, Chroma (12-note pitch distribution), MFCC (perceptual audio signature). TensorFlow/Keras CNN architectures (3-4 Conv2D blocks with max pooling, dropout, L2 regularization). Batch processing with joblib parallelism. TFRecord serialization for large datasets.

---

**CONVERSION TYPE:**

[x] New Engine (upgrade to existing `audio_music` L5 platform)

---

**MD AGENT SPEC:**

```yaml
agent_name: audio_classification_engine
role: Classify audio content by type/genre using spectrogram-based CNN
inputs:
  - audio_path: string (WAV file)
  - feature_type: stft | chroma | mfcc | all
outputs:
  - label: string (predicted class)
  - confidence: float
  - features: {stft_shape, chroma_vector, mfcc_coefficients}
logic:
  1. Load audio via librosa (resample to config SR)
  2. Extract features (STFT/Chroma/MFCC)
  3. Feed spectrogram tensor to trained CNN
  4. Softmax → top-k predictions with confidence
dependencies:
  - librosa
  - tensorflow/keras
  - joblib
execution_mode: batch | on_demand
```

---

**EXISTING AGENT UPGRADE:**

```yaml
target_agent: audio_music (L5 platform)
upgrade_type: new_engine_binding
new_capabilities:
  - Audio content classification (instrument, genre, sound type)
  - Spectrogram feature extraction pipeline
  - Batch audio processing with GPU support
```

---

**INTEGRATION PATH:**

- L2 engine consumed by `audio_music` L5 platform
- Triggered by: audio file ingestion, content moderation
- Feeds into: content classification pipelines, audio metadata enrichment

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (audio understanding — currently absent at inference level)
- Autonomy: → (needs trained model)
- Revenue Potential: → (niche)
- Complexity: Medium

---
---

### 🔥 INGESTION UNIT: SocialGraphQLCollector (twscrape)

**Source Repo:**
`S:\MaySkull\utils\twscrape-main\`

**Maps To Layer:**
3

**System Role:**
agent

---

**EXTRACTED CAPABILITY:**
Modern async Twitter/X GraphQL API client. Account pool with cookie-based auth and automatic rotation to bypass rate limits. Supports: search timelines, user tweets, followers/following lists, tweet details, retweeters, replies, user media, bookmarks. Structured dataclass models (Tweet, User, Coordinates, Place). Pagination via cursor extraction. Replaces deprecated twint.

---

**CONVERSION TYPE:**

[x] Upgrade Existing Agent

---

**EXISTING AGENT UPGRADE:**

```yaml
target_agent: layer_3_agents/extraction/AGENT_osint_collectors.md
upgrade_type: new_collector_backend
new_capabilities:
  - twitter_graphql: Modern GraphQL API client (replaces deprecated scraping)
  - account_pooling: Automatic credential rotation for rate limit bypass
  - full_entity_extraction: Tweets, users, followers, following, replies, retweets, media
  - async_pagination: Cursor-based infinite scroll with configurable limits
  - structured_output: Typed dataclass models (Tweet, User, Place, Coordinates)
```

---

**INTEGRATION PATH:**

- Backend for `AGENT_osint_collectors` in L3/extraction
- Triggered by: social OSINT investigation, timeline collection
- Feeds into: `behavioral_profiler_agent` (new), `social_network_agent`, `AGENT_entity_extractor`

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (working Twitter/X data collection — twint is dead)
- Autonomy: ↑ (automatic rate limit management)
- Revenue Potential: → (infrastructure, not direct)
- Complexity: Low

---
---

### 🔥 INGESTION UNIT: ChromaDBVectorStoreUpgrade

**Source Repo:**
`S:\MaySkull\utils\chromadb-ingestor\chromadb-ingestor-main\`

**Maps To Layer:**
2

**System Role:**
engine (upgrade)

---

**EXTRACTED CAPABILITY:**
RAG document ingestor with pluggable embedding backends (local SentenceTransformer, Ollama, OpenAI-compatible). YAML-driven configuration for batch sizing and persistence. Local/remote ChromaDB client support. LlamaIndex integration.

---

**CONVERSION TYPE:**

[x] Core Module Upgrade (RAG system)

---

**EXISTING AGENT UPGRADE:**

```yaml
target_agent: rag_system (L2)
upgrade_type: storage_backend_expansion
new_capabilities:
  - chromadb_backend: Add ChromaDB as alternative to FAISS
  - embedding_backends: Pluggable (SentenceTransformer/Ollama/OpenAI)
  - yaml_config: Declarative pipeline configuration
  - llamaindex_integration: LlamaIndex query engine support
```

---

**INTEGRATION PATH:**

- Extends `rag_system` L2 module with ChromaDB storage option
- Triggered by: existing RAG queries, ingestion pipeline output
- Feeds into: all L3 agents that use semantic retrieval

---

**SYSTEM IMPACT:**

- Intelligence: → (alternative storage, not new capability)
- Autonomy: ↑ (pluggable backends)
- Revenue Potential: → 
- Complexity: Low

---
---

### 🔥 INGESTION UNIT: InstagramOSINTCollector (Osintgram)

**Source Repo:**
`S:\MaySkull\utils\Osintgram-master\`

**Maps To Layer:**
3

**System Role:**
agent (upgrade existing)

---

**EXTRACTED CAPABILITY:**
Authenticated Instagram OSINT: profile enumeration, photo/video metadata extraction, EXIF geolocation, reverse geocoding (Nominatim), engagement analysis, follower/following intelligence, hashtag analysis, story archival. Requires Instagram credentials.

---

**CONVERSION TYPE:**

[x] Upgrade Existing Agent

---

**EXISTING AGENT UPGRADE:**

```yaml
target_agent: layer_3_agents/extraction/AGENT_osint_collectors.md
upgrade_type: new_collector_backend
new_capabilities:
  - instagram_osint: Profile, posts, stories, followers, following
  - geolocation_extraction: EXIF + Nominatim reverse geocoding
  - engagement_analysis: Like/comment metrics per post
  - media_archival: Photo/video download with metadata
```

---

**INTEGRATION PATH:**

- Backend for `AGENT_osint_collectors` alongside twscrape
- Triggered by: Instagram-specific OSINT requests
- Feeds into: `social_network_agent`, `entity_mapper_agent`, `behavioral_profiler_agent`

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (Instagram platform coverage — currently absent)
- Autonomy: → (requires credentials)
- Revenue Potential: → (infrastructure)
- Complexity: Low

---
---

### 🔥 INGESTION UNIT: MCPResearchServer (gptr-mcp)

**Source Repo:**
`S:\MaySkull\utils\gptr-mcp-master\`

**Maps To Layer:**
5

**System Role:**
platform

---

**EXTRACTED CAPABILITY:**
MCP server exposing GPT Researcher for autonomous multi-source web research. Cached research store. ~30s deep research execution with source attribution. Designed for Claude Desktop integration but applicable to any MCP-compatible client.

---

**CONVERSION TYPE:**

[x] Platform Integration

---

**MD AGENT SPEC:**

```yaml
agent_name: mcp_research_server
role: Expose autonomous web research capability via MCP protocol
inputs:
  - topic: string (research query)
  - report_type: research_report | detailed_report
outputs:
  - report: string (comprehensive research with citations)
  - sources: List[{url, title, relevance}]
logic:
  1. Accept MCP resource request
  2. Check research_store cache
  3. If miss → GPTResearcher.conduct_research()
  4. Cache result, return with source attribution
dependencies:
  - gpt-researcher
  - fastmcp
execution_mode: server (persistent)
```

---

**INTEGRATION PATH:**

- L5 platform service accessible by all L3 agents needing web research
- Triggered by: MCP resource request from any connected client
- Feeds into: `web_intelligence_agent`, `source_credibility_agent`, `fact_verification_engine`

---

**SYSTEM IMPACT:**

- Intelligence: ↑ (real-time web research with citation)
- Autonomy: ↑↑ (autonomous researcher)
- Revenue Potential: ↑ (research API)
- Complexity: Low

---

## PHASE 4 — SYSTEM MUTATION

---

## 🧠 STACK EVOLUTION REPORT

### 1. New Agents Created

| # | Agent | Layer | Category | Source Repo |
|---|---|---|---|---|
| 1 | `content_authenticity_agent` | L3 | validation | TypeTruth |
| 2 | `behavioral_profiler_agent` | L3 | analysts | tweets_analyzer |
| 3 | `structured_intelligence_analyst` | L3 | analysts | TSUKUYOMI |

### 2. Agents Upgraded

| # | Target Agent | Upgrade Source | New Capabilities |
|---|---|---|---|
| 1 | `web_intelligence_agent` | web-check | DNS, SSL, WHOIS, WAF, tech stack, threat intel, mail config |
| 2 | `social_network_agent` | sherlock | 600+ platform username enumeration |
| 3 | `AGENT_osint_collectors` | twscrape + Osintgram | Twitter GraphQL + Instagram OSINT backends |
| 4 | `AGENT_data_ingest_engine` | universal-ingestor | OCR, image/video, PII scanning, chunking |

### 3. New Engines Added

| # | Engine | Layer | Source Repo | Capability |
|---|---|---|---|---|
| 1 | `reasoning_benchmark_engine` | L1 | reasoning-gym | 105-task reasoning verification with algorithmic scoring |
| 2 | `universal_ingestion_engine` | L2 | universal-ingestor | Multi-format document ingestion (20+ formats) |
| 3 | `fact_verification_engine` | L2 | DeFactoNLP | Claim → evidence retrieval → entailment → verdict |
| 4 | `document_layout_engine` | L2 | deepdoctection | Detectron2 layout analysis + multi-OCR |
| 5 | `megaparse_engine` | L2 | MegaParse | Zero-loss document → structured markdown |
| 6 | `audio_classification_engine` | L2 | cnn-audio-recognition | Spectrogram CNN audio classification |

### 4. Core (MaySkull) Upgrades

| # | Module | Upgrade Source | Change |
|---|---|---|---|
| 1 | `rag_system` | chromadb-ingestor | Add ChromaDB backend + pluggable embeddings |

### 5. Platform Enhancements

| # | Platform | Source Repo | Change |
|---|---|---|---|
| 1 | `mcp_research_server` | gptr-mcp | MCP-compatible autonomous web research service |

---

### 6. CRITICAL GAP ANALYSIS

What the system STILL cannot do after all ingestion:

| Gap | Severity | Description |
|---|---|---|
| **Real-time streaming ingestion** | HIGH | All ingestion is batch. No Kafka/event-stream pipeline for live data. |
| **Multi-modal reasoning** | HIGH | L0 paradigms are text-only. No visual reasoning, audio reasoning, or cross-modal fusion. |
| **Agent-to-agent communication protocol** | HIGH | No standardized message bus. Agents are specs, not wired services. Need gRPC/MCP/message queue backbone. |
| **Model training/fine-tuning pipeline** | MEDIUM | reasoning-gym generates training data but no training loop exists. No MLOps. |
| **Graph database backend** | MEDIUM | Entity relationships stored flat. No Neo4j/ArangoDB for graph traversal queries. |
| **Temporal reasoning at inference** | MEDIUM | L0 has `temporal_reasoning` paradigm but no time-series analysis engine (no ARIMA, Prophet, etc.). |
| **Geospatial engine** | MEDIUM | GIS data exists (FreeGeoDB, svg-maps) but no spatial query engine (PostGIS, H3). |
| **Encryption/secure comms** | LOW | `secrets_manager_agent` exists but no E2E encryption for inter-agent data. |
| **User authentication/RBAC** | LOW | No access control layer. All agents run with full system access. |
| **Explainability layer** | LOW | No SHAP/LIME integration for model decision explanations. |

---

### 7. PRIORITY BUILD ORDER

What to implement FIRST for maximum impact, ranked by (intelligence gain × breadth of use × implementation cost):

| Priority | Item | Type | Impact | Effort | Justification |
|---|---|---|---|---|---|
| **P0** | `universal_ingestion_engine` | L2 Engine | ↑↑↑ | High | **Everything downstream depends on getting data in.** Multi-format, OCR, chunking, vector storage. Unblocks all retrieval, RAG, and analysis agents. |
| **P1** | `fact_verification_engine` | L2 Engine | ↑↑ | Medium | **Unique capability gap.** No agent can currently verify factual claims. Plugs directly into credibility and narrative analysis pipelines. |
| **P2** | `web_intelligence_agent` upgrade | L3 Agent | ↑↑ | Low | **Low-effort, high-payoff.** 15 independent recon modules bolt onto existing agent. Transforms OSINT from crawl-only to full domain intelligence. |
| **P3** | `content_authenticity_agent` | L3 Agent | ↑↑ | Low | **Single-file agent, massive capability.** AI-generated content detection is a critical 2026 need. No existing agent addresses this. |
| **P4** | `reasoning_benchmark_engine` | L1 Engine | ↑↑ | Medium | **Self-assessment capability.** 105 task types for calibrating reasoning confidence. Powers `confidence_weighting_agent` auto-calibration. |
| **P5** | `structured_intelligence_analyst` | L3 Agent | ↑↑ | Medium | **IC-grade structured analysis.** 26 modular components. Reduces hallucination via methodology enforcement. |
| **P6** | `social_network_agent` upgrade | L3 Agent | ↑ | Low | **Bolt-on.** 600+ platform database. Instant identity correlation capability. |
| **P7** | `behavioral_profiler_agent` | L3 Agent | ↑ | Low | **New analysis type.** Temporal + engagement fingerprinting from social data. |
| **P8** | `document_layout_engine` | L2 Engine | ↑ | High | **Heavy ML dependency** (Detectron2). High value but deploy cost is significant. |
| **P9** | `mcp_research_server` | L5 Platform | ↑ | Low | **Instant web research API.** Fast deploy, useful for all knowledge-seeking agents. |
| **P10** | `AGENT_osint_collectors` upgrade | L3 Agent | ↑ | Low | **Replace dead twint** with working twscrape + add Instagram backend. |
| **P11** | `megaparse_engine` | L2 Engine | → | Medium | **Overlaps with universal_ingestion_engine.** Build only if MegaParse's zero-loss approach proves superior. |
| **P12** | `audio_classification_engine` | L2 Engine | → | Medium | **Niche.** Only relevant for audio_music platform workflows. |
| **P13** | `rag_system` ChromaDB upgrade | L2 Core | → | Low | **Optional backend.** FAISS already works. Add only if ChromaDB features needed. |

---

## SYSTEM SCORECARD (POST-INGESTION)

```
BEFORE                              AFTER
───────────────────────────────────────────────────────
Modules:        30                  30 + 6 engines = 36
Agents:         155                 155 + 3 new + 4 upgraded = 162*
Thinking:       34 paradigms        34 (no change)
L1 Engines:     4                   5 (+reasoning_benchmark)
L2 Engines:     2                   7 (+universal_ingestion, fact_verification, 
                                       document_layout, megaparse, audio_classification)
L5 Platforms:   4                   5 (+mcp_research_server)
OSINT Coverage: 2 agents            2 agents + 3 backends + 600 platforms
Fact-Checking:  NONE                Full pipeline (retrieval → entailment → verdict)
AI Detection:   NONE                Paragraph/sentence-level authenticity detection
Audio Intel:    Metadata only       Spectrogram-based classification
Doc Ingestion:  Text-only           20+ formats with OCR, layout, enrichment
```

*Agent count reflects spec-level additions. Wire-in to pipeline requires bootstrap integration.

---

## REJECTED (NO VALUE / DUPLICATE / DEPRECATED)

| Repo | Reason |
|---|---|
| twint | Dead API — Twitter changed endpoints. Replaced by twscrape. |
| tweeds | Self-declared deprecated. snscrape wrapper, no unique logic. |
| OSINT-Framework | Link directory (arf.json). No executable logic. Data-only reference. |
| transformers-main | HuggingFace source dump. Not a capability — it's a dependency. Already used via pip. |
| grafana | Monitoring platform. Wrong layer — ops tooling, not cognitive capability. |
| CoexistAI | Microservice wrapper. Orchestrates existing tools (Ollama, web search). No unique algorithm. |
| langchain-master | Framework source dump. Already a dependency, not an extractable capability. |
| stable-diffusion-webui-master | Image gen UI. Belongs in pixel_synth (already identified). Not cognitive. |
| ComfyUI-master | Node-based UI for image gen. UI layer, not intelligence. |
| excalidraw-master | Diagramming tool. UI, not engine. |
| d3-extracted | Visualization library. UI layer. |
| All .zip-only repos | Not extracted. Cannot audit. 150+ zips ignored. |

---

*End of Ingestion Report. Proceed with P0 implementation when ready.*

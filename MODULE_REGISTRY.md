# MODULE REGISTRY — Veritaxis Cognitive Stack
# ══════════════════════════════════════════════
# Complete catalog of all 33 modules with entry points, dependencies, and status.
# Generated: 2026-03-17 | Schema: BOOT.md v1.0.0

---

## Registry Format

Each entry contains:
- **ID**: Machine-readable identifier
- **Path**: Relative path from repository root
- **Type**: `python_engine` | `hybrid_engine` | `md_spec` | `config` | `platform`
- **Layer**: Boot layer (0=foundation → 7=execution)
- **Entry Point**: Main file/class to import or read
- **Dependencies**: Other modules this requires
- **Tests**: Test status
- **Status**: `production` | `complete` | `partial` | `stub`

---

## ═══ LAYER 0: COGNITIVE FOUNDATION ═══

### M-001: Quantum Thinking Engine
```yaml
id: quantum_thinking
path: layer_0_thinking/quantum_thinking.py
type: python_engine
layer: 0
entry_point: "from layer_0_thinking.quantum_thinking import QuantumThinkingModule, QuantumBeliefState"
classes: [QuantumThinkingModule, QuantumBeliefState]
dependencies: []
tests: none
status: production
description: >
  Simulated quantum cognitive processing with belief superposition,
  entanglement, and quantum gate operations on belief states.
```

### M-002: Advanced Thinking Engine
```yaml
id: advanced_thinking
path: layer_0_thinking/advanced_thinking.py
type: python_engine
layer: 0
entry_point: "from layer_0_thinking.advanced_thinking import CriticalThinkingModule, LateralThinkingModule, SystemsThinkingModule, ProbabilisticThinkingModule"
classes: [CriticalThinkingModule, LateralThinkingModule, SystemsThinkingModule, ProbabilisticThinkingModule]
dependencies: []
tests: none
status: production
description: >
  Four advanced thinking paradigms covering critical analysis,
  lateral creative thinking, systems thinking, and probabilistic reasoning.
```

### M-003: Extended Thinking Engine
```yaml
id: more_thinking
path: layer_0_thinking/more_thinking.py
type: python_engine
layer: 0
entry_point: "from layer_0_thinking.more_thinking import BinaryThinkingModule, RecursiveThinkingModule, DialecticalThinkingModule, AbductiveThinkingModule, AnalogicalThinkingModule"
classes: [BinaryThinkingModule, RecursiveThinkingModule, DialecticalThinkingModule, AbductiveThinkingModule, AnalogicalThinkingModule]
dependencies: []
tests: none
status: production
description: >
  Five additional paradigms: binary decision analysis, recursive decomposition,
  dialectical synthesis, abductive inference, and analogical reasoning.
```

### M-004: Forensic Thinking Engine
```yaml
id: forensic_thinking
path: layer_0_thinking/forensic_thinking.py
type: python_engine
layer: 0
entry_point: "from layer_0_thinking.forensic_thinking import SpectrumThinkingModule, NodalThinkingModule, ..."
classes: [SpectrumThinkingModule, NodalThinkingModule, TemporalThinkingModule, EthicalThinkingModule, HiveMindThinkingModule, RelationalThinkingModule, TributaryThinkingModule, ModularThinkingModule, InterdisciplinaryThinkingModule, CausalThinkingModule, AdversarialThinkingModule, ReflexiveThinkingModule]
dependencies: []
tests: none
status: production
description: >
  12 forensic and social-focused paradigms: spectrum analysis, nodal networks,
  temporal reasoning, ethical frameworks, hive mind consensus, relational mapping,
  tributary tracing, modular decomposition, interdisciplinary synthesis,
  causal chains, adversarial game theory, and reflexive self-analysis.
```

---

## ═══ LAYER 1: DECISION & REASONING ENGINES ═══

### M-005: DecisionOS
```yaml
id: decision_os
path: layer_1_engines/decision_os/
type: python_engine
layer: 1
entry_point: "from decision_os import DecisionEngine"
docs: [layer_1_engines/decision_os/README.md, layer_1_engines/decision_os/ARCHITECTURE.md]
key_dirs: [core/, adversarial/, audit/, conflict_detection/, deadlock/, escalation/, formal/, governance/, learning/, ml_sandbox/, resolution/, types/, utils/, weighting/]
dependencies: []
tests: layer_1_engines/decision_os/tests/ (passing)
status: production
description: >
  Deterministic decision engine for SaaS, government, finance, safety-critical.
  Same inputs → same outputs guaranteed. Full audit trail, adversarial testing,
  formal verification, governance gates, machine learning sandbox.
```

### M-006: Conflict Resolution Engine
```yaml
id: conflict_resolution
path: layer_1_engines/conflict_resolution/
type: python_engine
layer: 1
entry_point: "from conflict_resolution import ConflictResolver"
docs: [layer_1_engines/conflict_resolution/README.md, layer_1_engines/conflict_resolution/REPOSITORY_STRUCTURE.md]
key_dirs: [conflict_resolution/ (8 layer modules), tests/]
dependencies: []
tests: 63/63 passing (100% coverage)
status: production
description: >
  8-layer conflict resolution: detection, weighting, deadlock breaking,
  escalation, resolution, with audit trails and human governance integration.
```

### M-007: Graceful Degradation Engine
```yaml
id: graceful_degradation_engine
path: layer_1_engines/graceful_degradation_engine/
type: python_engine
layer: 1
entry_point: "from gde import GracefulDegradationEngine"
docs: [layer_1_engines/graceful_degradation_engine/README.md]
key_dirs: [gde/, config/, examples/]
dependencies: []
tests: none
status: production
description: >
  Drop-in reliability module: automatic failover, intelligent routing,
  circuit breakers, multi-tenant safety, progressive degradation.
```

### M-008: ITT++ Engine (If-This-Then-That++)
```yaml
id: itt_engine
path: "layer_1_engines/if_this_then_that++ engine/"
type: python_engine
layer: 1
entry_point: "from itt_engine import ITTPlusPlus, Signal, Condition, Rule"
docs: ["layer_1_engines/if_this_then_that++ engine/README.md"]
key_dirs: [itt_engine/, itt-engine-ts/, schemas/, examples/]
dependencies: []
tests: none
status: production
description: >
  Deterministic, auditable, composable conditional reasoning engine.
  Signals → Conditions → Rules → Actions. Python + TypeScript implementations.
  Use for: moderation, pricing, recommendation, policy enforcement.
```

### M-009: Assumption-to-System Translator
```yaml
id: assumption_translator
path: layer_1_engines/assumption_to_system_translator/
type: hybrid_engine
layer: 1
entry_point: "python -m assumption_to_system_translator"
cli: layer_1_engines/assumption_to_system_translator/cli.py
docs: [layer_1_engines/assumption_to_system_translator/README.md, layer_1_engines/assumption_to_system_translator/INDEX.md]
key_files: [assumption.py, logic.py, failure.py, degradation.py, telemetry.py, compiler.py, classifier.py, exporter.py, contract.py]
dependencies: [claude API (for compilation)]
tests: generate_test_cases in compiler.py
status: production
description: >
  7-stage framework: Extract assumptions → Compile logic → Classify failures (9 types)
  → Design degradation → Design telemetry → Freeze contracts → CLI orchestration.
  Claude-powered logic compilation with multi-format export.
```

### M-010: RAG System
```yaml
id: rag_system
path: layer_1_engines/rag_system/
type: python_engine
layer: 1
entry_point: "python layer_1_engines/rag_system/run_production_rag.py"
api: layer_1_engines/rag_system/api_server.py
docs: [layer_1_engines/rag_system/README.md, layer_1_engines/rag_system/SETUP.md]
key_files: [production_rag_pipeline.py, api_server.py, enhanced_ingest.py]
dependencies: [faiss, ollama, langchain, huggingface]
tests: none
status: production
description: >
  Production-grade RAG: incremental PDF processing, MD5 hash verification,
  JSON logging, local HuggingFace embeddings, Ollama integration, FAISS vectorstore.
```

### M-010a: Universal Ingestion Engine
```yaml
id: universal_ingestion_engine
path: layer_1_engines/universal_ingestion_engine/
type: python_engine
layer: 1
entry_point: "from universal_ingestion_engine import UniversalIngestionEngine"
classes: [UniversalIngestionEngine, FileScanner, TextExtractor, TextChunker, AIEnricher, SafetyScanner, EmbeddingGenerator, IngestionConfig]
dependencies: [pdfplumber (optional), python-docx (optional), pytesseract (optional), spacy (optional), sentence-transformers (optional)]
tests: none
status: production
description: >
  Multi-format document ingestion pipeline: PDF, DOCX, images (OCR), code, text.
  SHA-256 file dedup, sentence/paragraph/fixed chunking with overlap, spaCy NER,
  TF-IDF keyphrase extraction, PII detection (email/phone/SSN/CC/IPv4),
  SentenceTransformer embeddings. All heavy deps gracefully degrade.
```

### M-010b: Fact Verification Engine
```yaml
id: fact_verification_engine
path: layer_1_engines/fact_verification_engine/
type: python_engine
layer: 1
entry_point: "from fact_verification_engine import FactVerificationEngine"
classes: [FactVerificationEngine, ClaimAnalyzer, DocumentRetriever, SentenceRetriever, EntailmentClassifier, TFIDFIndex]
dependencies: [spacy (optional), transformers (optional)]
tests: none
status: production
description: >
  Multi-stage claim verification: claim analysis (NER + SVO triples), document
  retrieval (TF-IDF + entity boost), sentence-level evidence extraction, NLI
  entailment classification (deberta-v3-base or lexical heuristic fallback).
  Verdicts: SUPPORTS / REFUTES / NOT_ENOUGH_INFO with evidence chains.
```

### M-010c: Reasoning Benchmark Engine
```yaml
id: reasoning_benchmark_engine
path: layer_1_engines/reasoning_benchmark_engine/
type: python_engine
layer: 1
entry_point: "from reasoning_benchmark_engine import ReasoningBenchmarkEngine"
classes: [ReasoningBenchmarkEngine, ReasoningTask, ScoreBoard, Challenge, BenchmarkResult]
dependencies: []
tests: none
status: production
description: >
  Procedural reasoning challenge generator with algorithmic answer verification.
  7 task types across 5 categories (arithmetic, logic, sequence, spatial, algorithmic).
  Deterministic generation from seed + difficulty. ScoreBoard aggregation with
  per-category and per-difficulty stats. Used for stack self-assessment.
```

---

## ═══ LAYER 2: INTELLIGENCE ENGINES ═══

### M-011: Geopolitical Intelligence Engine
```yaml
id: geo_pol
path: layer_2_intelligence/geo_pol/
type: python_engine
layer: 2
entry_point: "from geo_pol import GeopoliticalEngine, AnalysisPipeline"
docs: [layer_2_intelligence/geo_pol/README.md]
key_dirs: [core/, analyzers/, models/, integrations/, validators/, schemas/, examples/]
dependencies: []
tests: none
status: production
description: >
  40+ dimensional geopolitical entity analysis: countries, FTOs, foundations,
  influencers, corporations. Veritaxis methodology with blockchain/Web3/oracle
  integration and forensic validation.
```

### M-012: Psychological Intelligence Module
```yaml
id: psych_module
path: layer_2_intelligence/psych_module/
type: python_engine
layer: 2
entry_point: "from psych_module import PsychologicalAnalyzer"
docs: [layer_2_intelligence/psych_module/README.md]
key_dirs: [cognitive/, behavioral/, identity/, persuasion/, tradecraft/, misinformation/, diplomacy/, psychological_warfare/, identity_engineering/, social/, emotional/, surveillance/, game/, core/, integration/, examples/]
dependencies: []
tests: none
status: production
description: >
  18 submodules, 170+ classes. Cognitive biases, behavioral finance,
  identity narratives, HUMINT tradecraft, misinformation tracking, diplomacy,
  psychological warfare, radicalization analysis, personality profiling.
```

### M-013: Comparative Religious-Political Intelligence
```yaml
id: comparative_religious_political
path: layer_2_intelligence/comparative_religious_political_intelligence/
type: hybrid_engine
layer: 2
entry_point: "from comparative_religious_political_intelligence import ComparativeReligiousPoliticalEngine"
docs: []
key_dirs: [agents/, knowledge_base/, processors/]
key_files: [engine.py, schemas.py]
dependencies: []
tests: test_module.py (passing)
status: production
description: >
  Weberian comparative analysis of religious and political systems.
  8 specialized agents (Confucian, Religious Rationalization, Heresy Control, etc.)
  with RAG knowledge base and logic processors.
```

### M-014: Physics & Mathematics Intelligence
```yaml
id: physics_math
path: layer_2_intelligence/physics_math_intelligence/
type: python_engine
layer: 2
entry_point: "from physics_math_intelligence import PhysicsMathEngine"
docs: [layer_2_intelligence/physics_math_intelligence/README.md]
key_dirs: [core/, engines/]
key_files: [engine.py, core/vector_math.py, engines/kinematics.py, engines/dynamics.py, engines/collision.py]
dependencies: []
tests: none
status: production
description: >
  Real physics and math for game development: Vector2D/3D, Matrix3x3,
  interpolation, Bezier curves, kinematics, dynamics, collision detection,
  screen shake, jump arcs.
```

### M-015: Visual Design Intelligence
```yaml
id: visual_design
path: layer_2_intelligence/visual_design_intelligence/
type: python_engine
layer: 2
entry_point: "from visual_design_intelligence import VisualDesignEngine"
docs: [layer_2_intelligence/visual_design_intelligence/README.md]
key_dirs: [agents/, knowledge_base/, processors/]
key_files: [engine.py, schemas.py]
dependencies: []
tests: test_visual_design_intelligence.py (passing)
status: production
description: >
  AI-driven 1990s retro visual design: apparel merchandise, game cover art,
  typography, color palettes, motion graphics, multi-format export (CMYK, RGB, AR, SVG).
  38,750+ lines of visual design expertise in knowledge base.
```

### M-016: Narrative Intelligence Engine (ZNIE)
```yaml
id: znie
path: layer_2_intelligence/znie/
type: python_engine
layer: 2
entry_point: "from znie import ZNIEAgent"
docs: []
key_files: [znie_agent.py, znie_ptrm.py, znie_lsfm.py, znie_cem.py, znie_rtaat.py]
dependencies: []
tests: none
status: production
description: >
  Narrative integrity and public transparency tracking. Social feed monitoring,
  courtroom evidentiary modules, red team abuse testing. 30+ system files.
```

### M-017: OSINT Intelligence Platform
```yaml
id: mindforge_osint
path: layer_2_intelligence/mindforge_osint/
type: hybrid_engine
layer: 2
entry_point: "Frontend: localhost:5173 | Backend: localhost:8000"
docs: [layer_2_intelligence/mindforge_osint/QUICKSTART.md, layer_2_intelligence/mindforge_osint/README.md]
key_dirs: [frontend/, backend/]
dependencies: [react, fastapi, zustand]
tests: none
status: production
description: >
  Professional-grade visual intelligence analysis platform.
  React Flow node graphs, FastAPI backend, 20-channel forensic edge FX system.
```

---

## ═══ LAYER 3: AGENT INFRASTRUCTURE ═══

### M-018: Agent Specification Library
```yaml
id: agent_specs
path: layer_3_agents/
type: md_spec
layer: 3
entry_point: layer_3_agents/DEPLOYMENT_MANIFEST.md
schema: layer_3_agents/AGENT_SCHEMA.md
bootstrap: layer_3_agents/AGENT_BOOTSTRAP.md
config: [layer_3_agents/config/tool_bindings.yaml, layer_3_agents/config/model_routing.yaml]
total_agents: 155
categories: [analysts, autonomy, config, content, decision, evolution, execution, extraction, geopolitics, governance, graph, identity, infrastructure, intake, interface, investigators, memory, meta, monetization, orchestration, orchestrators, osint, personas, power_control, psychology, reality, reasoning, scaling, scoring, security, simulation, storage, swarm, system_health, thinking, validation]
dependencies: []
tests: none (specification only)
status: production
description: >
  155 agent specifications in 8-section unified format. Covers full L0-L7 pipeline:
  Reality Anchor → Power Control → Identity → Security → Evidence → Psychology
  → Reasoning → Decision → Execution → Memory → Health → Swarm → Interface
  → Monetization → Scaling → Autonomy → Simulation.
```

---

## ═══ LAYER 4: CORE AI OS ═══

### M-019: MaySkull Core
```yaml
id: mayskull_core
path: layer_4_core/
type: python_engine
layer: 4
entry_point: "from mayskull.core import SystemContext"
install: "cd layer_4_core && pip install -e ."
docs: [layer_4_core/README.md, layer_4_core/STRUCTURE.md]
key_dirs: [mayskull/ (33 modules), scripts/llm_stack/, tests/, k8s/]
modules: 33
memory_types: 8
dependencies: [ollama, langchain, faiss, pydantic, sqlalchemy]
tests: 1072 passing
status: production
description: >
  Enterprise-grade AI operating system. 33 production modules covering:
  agent substrate, orchestration, cognition (22 thinking types), memory
  (episodic + semantic + 6 others), providers, safety, observability,
  belief state, traceability, risk scoring, cost tracking, simulation.
  Local LLM stack via Ollama + LangChain + FAISS.
```

---

## ═══ LAYER 5: PLATFORM INTEGRATIONS ═══

### M-020: CodeSkull IDE (Parmenion)
```yaml
id: codesk_ide
path: layer_5_platforms/codesk_ide/
type: platform
layer: 5
entry_point: layer_5_platforms/codesk_ide/AGENTS.md
docs: [layer_5_platforms/codesk_ide/AGENTS.md, layer_5_platforms/codesk_ide/CLAUDE.md]
key_dirs: [CodeSkull_IDE/, Agents/]
dependencies: [next.js, react, monaco-editor, mayskull_core]
tests: in CodeSkull_IDE/
status: production
description: >
  AI-native VS Code alternative. Next.js 14 + React 19 frontend with Monaco editor.
  10-phase agent pipeline (Planner → Research → TechLead → DB → Backend
  → Frontend → Review → Security → Docs → DevOps). Zustand state management.
```

### M-021: Framework Integrations
```yaml
id: frameworks
path: layer_5_platforms/frameworks/
type: platform
layer: 5
entry_point: layer_5_platforms/frameworks/FRAMEWORK_COMPLETE_INDEX.md
key_dirs: [mayskull-edition/vscode-main/, mayskull-edition/agents/]
dependencies: [various]
tests: yes
status: production
description: >
  Enterprise framework integration suite with MaySkull Core backend,
  VS Code agent system, addon management, live sync.
```

### M-022: Game Development Suite
```yaml
id: gamedev_studio
path: layer_5_platforms/gamedev_studio/
type: platform
layer: 5
entry_point: layer_5_platforms/gamedev_studio/game_design_intelligence/
docs: [layer_5_platforms/gamedev_studio/game_design_intelligence/README.md]
key_dirs: [game_design_intelligence/, gamemaker_agent/, unity_agent/, unreal_agent/, godot_agent/, blender_agent/, sprite_sheet_parser/, content_sanitization_motion_intelligence/, visual_asset_pipeline/]
dependencies: []
tests: none
status: production
description: >
  AI-driven game development studio: Game Design Advisor, RetroConsole Authenticator
  (80+ console specs), engine-specific agents (Unity, Unreal, Godot, GameMaker, Blender),
  sprite processing, content sanitization, visual asset pipeline.
```

### M-023: Audio/Music Processing
```yaml
id: audio_music
path: layer_5_platforms/audio_music/
type: python_engine
layer: 5
entry_point: "python layer_5_platforms/audio_music/remix_kit_gui.py"
key_dirs: [remixkit/]
dependencies: [demucs, librosa, torchaudio]
tests: none
status: production
description: >
  ML-ready audio processing toolkit: stem separation, loop detection,
  transient extraction, audio-to-MIDI conversion, dataset creation.
  GUI launcher included.
```

---

## ═══ LAYER 6: DOMAIN APPLICATIONS ═══

### M-024: Culinary Intelligence (Yes Chef)
```yaml
id: culinary_ai
path: layer_6_domains/culinary_ai/
type: hybrid_engine
layer: 6
entry_point: "python layer_6_domains/culinary_ai/main.py"
api: layer_6_domains/culinary_ai/api_server.py
cli: layer_6_domains/culinary_ai/cli.py
docs: [layer_6_domains/culinary_ai/README.md, layer_6_domains/culinary_ai/yeschef.md]
key_dirs: [core/, engines/, services/, api/, data/, frontend/, tests/]
dependencies: [fastapi, rag_system]
tests: layer_6_domains/culinary_ai/tests/ (passing)
status: production
description: >
  Full culinary intelligence platform: RAG recipe engine, pastry ratio engine,
  menu compiler, decision trees, failure modes, operations engine,
  document ingestion (OCR), education mode, line cook mode, bar chef API.
```

### M-025: Memoir Tone System
```yaml
id: memoir_engine
path: layer_6_domains/memoir_engine/
type: hybrid_engine
layer: 6
entry_point: "python -m memoir_engine"
docs: [layer_6_domains/memoir_engine/README.md, layer_6_domains/memoir_engine/ARCHITECTURE.md, layer_6_domains/memoir_engine/API_REFERENCE.md]
key_dirs: [core/, tones/, exports/, examples/, tests/]
dependencies: []
tests: layer_6_domains/memoir_engine/tests/ (passing)
status: production
description: >
  Autobiographical tone system with structured exports. Multiple tone profiles,
  verification, and rendering pipeline.
```

### M-026: Failsafe System
```yaml
id: failsafe_system
path: layer_6_domains/failsafe_system/
type: config
layer: 6
entry_point: "Import JSON modules from layer_6_domains/failsafe_system/core/"
docs: [layer_6_domains/failsafe_system/README.md]
key_dirs: [core/, animation/, scene/, integration/]
dependencies: []
tests: none
status: production
description: >
  Modular self-healing logic modules in JSON format: failsafe patterns,
  conflict resolution, conditional chains, animation style locking,
  motion engine, scene composition, crowd systems, live sync, export pipeline.
```

### M-027: Universal System Scaffold
```yaml
id: system_scaffold
path: layer_6_domains/system_scaffold/
type: hybrid_engine
layer: 6
entry_point: Read layer_6_domains/system_scaffold/SYSTEM_GENERATOR_PIPELINE.md
docs: [layer_6_domains/system_scaffold/README.md, layer_6_domains/system_scaffold/ARCHITECTURE.md]
key_dirs: [core/, examples/]
dependencies: []
tests: none
status: production
description: >
  Language/framework-agnostic system architecture generator.
  7-prompt pipeline generates complete system in 13.5 hours.
  Use for: rapid prototyping, system design, architecture generation.
```

### M-028: Counterfactual Thinking Engine
```yaml
id: counterfactual_thinking
path: layer_0_thinking/counterfactual_thinking.py
type: python_engine
layer: 0
entry_point: "from layer_0_thinking.counterfactual_thinking import CounterfactualThinkingModule, CounterfactualWorld"
entry_classes: [CounterfactualThinkingModule, CounterfactualWorld]
dependencies: [layer_4_core/mayskull/thinking/base.py]
tests: smoke_passed
status: production
description: >
  Lewis possible-worlds counterfactual reasoning. Causal factor negation,
  necessity/sufficiency scoring across k sampled near-worlds, joint necessity
  pairs (combinations), counterfactual fragility -> belief update.
  Fills P0 gap: counterfactual reasoning absent from L0.
```

### M-029: Bayesian Thinking Engine
```yaml
id: bayesian_thinking
path: layer_0_thinking/bayesian_thinking.py
type: python_engine
layer: 0
entry_point: "from layer_0_thinking.bayesian_thinking import BayesianThinkingModule, BayesianHypothesis"
entry_classes: [BayesianThinkingModule, BayesianHypothesis]
dependencies: [layer_4_core/mayskull/thinking/base.py]
tests: smoke_passed
status: production
description: >
  Full Bayes theorem in log-odds form for numerical stability. Jeffreys scale
  Bayes Factor classification, prior sensitivity analysis (+/-0.25), sequential
  updating trail, normalised competing hypotheses, mutual exclusivity
  contradiction detection. Fills P0 gap: formal Bayesian updating absent from L0.
```

---

## ═══ SUPPLEMENTARY ═══

### S-001: Design Suite
```yaml
id: design_suite
path: layer_6_domains/design_suite/
type: hybrid_engine
layer: 6
entry_point: "layer_6_domains/design_suite/typography_intelligence/ and layer_6_domains/design_suite/visual_design_intelligence/"
description: >
  Typography intelligence + visual design intelligence.
  Font recommendations, responsive generation, retro 90s design systems.
```

### S-002: Asset Library
```yaml
id: assets
path: _assets/
type: config
layer: supplementary
description: >
  200+ configuration files: AI model configs, tokenizers, animation schemas,
  pixel art styles, procedural generation schemas, music/fashion data,
  OpenArt workflow exports. Reference data — not executable.
```

### S-003: Bootstrap Runner
```yaml
id: bootstrap_runner
path: _boot/bootstrap_runner.py
type: python_engine
layer: 7
entry_point: "python _boot/bootstrap_runner.py --query 'your question' --model gpt-4o"
description: >
  CLI entry point for running queries against the agent swarm.
  Supports GPT-4o, Claude, Ollama backends. 5-stage pipeline execution.
```

---

## DEPENDENCY GRAPH (Bottom-Up)

```
L0: Thinking Engines (M-001..004) — no deps, pure Python
     ↓
L1: Decision Engines (M-005..010) — no external deps
     ↓
L2: Intelligence Engines (M-011..017) — can use L0 + L1
     ↓
L3: Agent Specs (M-018) — references L0..L2
     ↓
L4: MaySkull Core (M-019) — integrates L0..L3
     ↓
L5: Platforms (M-020..023) — uses L4
     ↓
L6: Domain Apps (M-024..027) — uses L1..L4
     ↓
L7: Runners (S-003) — orchestrates everything
```

---

## QUICK LOOKUP TABLE

| ID | Name | One-Liner |
|---|---|---|
| M-001 | quantum_thinking | Belief superposition & quantum gates |
| M-002 | advanced_thinking | Critical, Lateral, Systems, Probabilistic |
| M-003 | more_thinking | Binary, Recursive, Dialectical, Abductive, Analogical |
| M-004 | forensic_thinking | 12 forensic paradigms |
| M-005 | decision_os | Deterministic decision engine |
| M-006 | conflict_resolution | 8-layer conflict resolver |
| M-007 | graceful_degradation | Auto-failover & degradation |
| M-008 | itt_engine | Composable conditional reasoning |
| M-009 | assumption_translator | Assumption → system logic pipeline |
| M-010 | rag_system | Production RAG with FAISS |
| M-011 | geo_pol | Geopolitical 40+ dimension analysis |
| M-012 | psych_module | 170+ class psychological intel |
| M-013 | comparative_religious | Religious-political analysis |
| M-014 | physics_math | Game-ready physics & math |
| M-015 | visual_design | Retro visual design system |
| M-016 | znie | Narrative intelligence |
| M-017 | mindforge_osint | Visual OSINT platform |
| M-018 | agent_specs | 155 agent specifications |
| M-019 | mayskull_core | 33-module AI operating system |
| M-020 | parmenion | AI-native IDE |
| M-021 | frameworks | Enterprise framework suite |
| M-022 | gamedev | Multi-engine game dev studio |
| M-023 | audio_music | ML audio processing |
| M-024 | yes_chef | Culinary intelligence |
| M-025 | memoir | Autobiographical tone system |
| M-026 | failsafe_system | JSON self-healing modules |
| M-027 | system_scaffold | System architecture generator |
| M-028 | counterfactual_thinking | Lewis possible-worlds counterfactual reasoning |
| M-029 | bayesian_thinking | Bayes theorem + Jeffreys scale + sequential updating |

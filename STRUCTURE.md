# REPOSITORY STRUCTURE
# ════════════════════
# Veritaxis Cognitive Stack — Complete file/folder map
# Last updated: 2026-03-18 (post-restructure)

```
thinking_types/
│
│  ┌── BOOT LAYER (read these first) ──────────────────────────────────┐
│  │                                                                    │
├── BOOT.md                    ← MASTER ENTRY — point any AI here       │
├── MODULE_REGISTRY.md         ← Full catalog of all 28 modules         │
├── STRUCTURE.md               ← THIS FILE — repository map             │
├── QUICKSTART.md              ← 5-minute setup for GPT-4o/Claude/Ollama│
├── bootstrap.py               ← Python unified loader (import & go)    │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── COGNITIVE FOUNDATION (32 thinking paradigms) ────────────────────┐
│
│  ┌── LAYER 0: COGNITIVE FOUNDATION (32 thinking paradigms) ──────────┐
│  │                                                                    │
├── layer_0_thinking/                                                    │
│   ├── README.md              ← Layer overview                          │
│   ├── __init__.py            ← Package exports for all 32 classes      │
│   ├── quantum_thinking.py    ← Quantum cognitive processing (2 classes)│
│   ├── advanced_thinking.py   ← Critical/Lateral/Systems/Probabilistic  │
│   ├── more_thinking.py       ← Binary/Recursive/Dialectical/Abductive  │
│   └── forensic_thinking.py   ← 12 forensic & social paradigms          │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── LAYER 1: DECISION & REASONING ENGINES ──────────────────────────┐
│  │                                                                    │
├── layer_1_engines/                                                     │
│   ├── README.md              ← Layer overview                          │
│   ├── decision_os/           ← Deterministic decision engine           │
│   │   ├── README.md, ARCHITECTURE.md                                   │
│   │   ├── core/              ← Engine + contracts                      │
│   │   ├── adversarial/, audit/, conflict_detection/, deadlock/         │
│   │   ├── escalation/, formal/, governance/, learning/                 │
│   │   ├── ml_sandbox/, resolution/, types/, utils/, weighting/         │
│   │   └── tests/             ← Unit tests (passing)                    │
│   │                                                                    │
│   ├── conflict_resolution/   ← 8-layer conflict resolver               │
│   │   ├── README.md, REPOSITORY_STRUCTURE.md                           │
│   │   ├── conflict_resolution/ ← 8 layer modules                      │
│   │   └── tests/             ← 63/63 passing                          │
│   │                                                                    │
│   ├── graceful_degradation_engine/ ← Auto-failover engine              │
│   │   ├── README.md, setup.py                                          │
│   │   └── gde/, config/, examples/                                     │
│   │                                                                    │
│   ├── if_this_then_that++ engine/ ← Conditional reasoning engine       │
│   │   ├── README.md                                                    │
│   │   ├── itt_engine/        ← Python implementation                   │
│   │   ├── itt-engine-ts/     ← TypeScript implementation               │
│   │   └── schemas/, examples/                                          │
│   │                                                                    │
│   ├── assumption_to_system_translator/ ← Assumption→logic pipeline     │
│   │   ├── README.md, INDEX.md, Makefile                                │
│   │   ├── assumption.py, logic.py, failure.py, degradation.py          │
│   │   └── compiler.py, classifier.py, exporter.py, contract.py, cli.py│
│   │                                                                    │
│   └── rag_system/            ← Production RAG pipeline                 │
│       ├── README.md, SETUP.md                                          │
│       ├── production_rag_pipeline.py, api_server.py                    │
│       └── enhanced_ingest.py                                           │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── LAYER 2: INTELLIGENCE ENGINES ──────────────────────────────────┐
│  │                                                                    │
├── layer_2_intelligence/                                                │
│   ├── README.md              ← Layer overview                          │
│   ├── geo_pol/               ← Geopolitical 40+ dimension analysis     │
│   │   ├── README.md                                                    │
│   │   └── core/, analyzers/, models/, integrations/, validators/       │
│   │                                                                    │
│   ├── psych_module/          ← 170+ class psychological intelligence   │
│   │   ├── README.md                                                    │
│   │   ├── cognitive/, behavioral/, identity/, persuasion/, tradecraft/ │
│   │   ├── misinformation/, diplomacy/, psychological_warfare/          │
│   │   └── core/, integration/, examples/                               │
│   │                                                                    │
│   ├── comparative_religious_political_intelligence/ ← Weberian analysis│
│   │   ├── engine.py, schemas.py, test_module.py                        │
│   │   └── agents/, knowledge_base/, processors/                        │
│   │                                                                    │
│   ├── physics_math_intelligence/ ← Game physics: vectors, dynamics     │
│   │   ├── README.md, engine.py                                         │
│   │   └── core/, engines/                                              │
│   │                                                                    │
│   ├── visual_design_intelligence/ ← Retro visual design system         │
│   │   ├── README.md, engine.py, schemas.py                             │
│   │   └── agents/, knowledge_base/, processors/                        │
│   │                                                                    │
│   ├── znie/                  ← Narrative intelligence engine            │
│   │   └── znie_agent.py, znie_ptrm.py, znie_lsfm.py, znie_cem.py, ...│
│   │                                                                    │
│   └── mindforge_osint/       ← Visual OSINT platform                   │
│       ├── QUICKSTART.md, README.md                                     │
│       └── frontend/, backend/                                          │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── LAYER 3: AGENT INFRASTRUCTURE (155 agents, 36 categories) ──────┐
│  │                                                                    │
├── layer_3_agents/                                                      │
│   ├── README.md              ← Layer overview                          │
│   ├── AGENT_SCHEMA.md        ← v2.0.0 agent format specification       │
│   ├── DEPLOYMENT_MANIFEST.md ← Full pipeline architecture              │
│   ├── AGENT_BOOTSTRAP.md     ← MaySkull Core wiring guide              │
│   ├── CROSS_INTEGRATION_MAP.md ← Inter-agent connectivity              │
│   │                                                                    │
│   ├── config/                ← System configuration                    │
│   │   ├── tool_bindings.yaml ← 26 tools × 3 providers                 │
│   │   └── model_routing.yaml ← 5 tiers: lightweight→reasoning         │
│   │                                                                    │
│   │  ── PIPELINE LAYERS ──                                             │
│   ├── reality/               ← L0: reality_anchor, ground_truth        │
│   ├── power_control/         ← L1: capability_limiter, guardrail       │
│   ├── identity/              ← L2: system_identity, context_persistence│
│   ├── security/              ← input_sanitizer                         │
│   ├── psychology/            ← Cognitive biases, emotional intel       │
│   ├── thinking/              ← 22 reasoning agents                     │
│   ├── analysts/              ← 9 specialist analysts                   │
│   ├── reasoning/             ← 5 pipeline reasoners                    │
│   ├── meta/                  ← 6 meta-reasoning agents                 │
│   ├── decision/              ← Decision engine, conflict detection      │
│   ├── execution/             ← Action + tool execution                 │
│   │                                                                    │
│   │  ── SUPPORT SYSTEMS ──                                             │
│   ├── orchestration/         ← Workflow engine, routing rules           │
│   ├── orchestrators/         ← Unified orchestrator, intel pipeline     │
│   ├── scoring/               ← Credibility, confidence, anomaly        │
│   ├── validation/            ← Safety kernel, adversarial defense       │
│   ├── extraction/            ← Entity, relation, event extractors       │
│   ├── graph/                 ← Graph writer, queries, event graph       │
│   ├── investigators/         ← Investigation agents                     │
│   ├── geopolitics/           ← Geopolitical specialist agents           │
│   ├── osint/                 ← OSINT collectors                         │
│   ├── memory/                ← Episodic + semantic memory agents        │
│   ├── evolution/             ← learning_loop, prompt_optimizer          │
│   ├── interface/             ← Visualization, storytelling              │
│   ├── content/               ← Content agents                           │
│   ├── personas/              ← Persona agents                           │
│   ├── monetization/          ← Offer engine, pricing                    │
│   ├── system_health/         ← Health monitoring, auto-debug            │
│   ├── swarm/                 ← Swarm intelligence, competition          │
│   ├── scaling/               ← Multi-tenant, marketplace                │
│   ├── autonomy/              ← Temporal orchestrator, event triggers     │
│   ├── simulation/            ← Strategy simulation, forecasting         │
│   └── storage/               ← Storage layer agents                     │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── LAYER 4: CORE AI OS ─────────────────────────────────────────────┐
│  │                                                                    │
├── layer_4_core/                                                        │
│   ├── README.md              ← Layer overview + install instructions   │
│   ├── STRUCTURE.md           ← Core package map                        │
│   ├── pyproject.toml         ← pip install -e .                        │
│   ├── mayskull/              ← Core package (33 modules)               │
│   ├── scripts/llm_stack/     ← Local LLM setup (Ollama + FAISS)       │
│   ├── tests/                 ← 1072 tests passing                      │
│   └── k8s/                   ← Kubernetes deployment                   │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── LAYER 5: PLATFORMS ──────────────────────────────────────────────┐
│  │                                                                    │
├── layer_5_platforms/                                                   │
│   ├── README.md              ← Layer overview                          │
│   ├── codesk_ide/            ← AI-native VS Code alternative           │
│   │   ├── AGENTS.md          ← Agent team manifest                     │
│   │   ├── CodeSkull_IDE/     ← Next.js 14 + React 19 frontend          │
│   │   └── Agents/            ← Agent specs                             │
│   │                                                                    │
│   ├── frameworks/            ← Enterprise framework suite               │
│   │   ├── mayskull-edition/  ← VS Code agent system                    │
│   │   └── FRAMEWORK_COMPLETE_INDEX.md                                  │
│   │                                                                    │
│   ├── gamedev_studio/        ← Multi-engine game dev studio             │
│   │   ├── game_design_intelligence/ ← Design advisor + 80+ console specs│
│   │   ├── gamemaker_agent/, unity_agent/, unreal_agent/, godot_agent/  │
│   │   └── blender_agent/, sprite_sheet_parser/                         │
│   │                                                                    │
│   └── audio_music/           ← ML audio processing                     │
│       ├── remixkit/          ← Audio toolkit                           │
│       └── remix_kit_gui.py   ← GUI launcher                           │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── LAYER 6: DOMAIN APPLICATIONS ───────────────────────────────────┐
│  │                                                                    │
├── layer_6_domains/                                                     │
│   ├── README.md              ← Layer overview                          │
│   ├── culinary_ai/           ← Full culinary intelligence platform     │
│   │   ├── README.md, yeschef.md                                        │
│   │   └── core/, engines/, services/, api/, data/, frontend/, tests/  │
│   │                                                                    │
│   ├── memoir_engine/         ← Autobiographical tone system             │
│   │   ├── README.md, ARCHITECTURE.md, API_REFERENCE.md                 │
│   │   └── core/, tones/, exports/, examples/, tests/                  │
│   │                                                                    │
│   ├── failsafe_system/       ← JSON self-healing logic modules          │
│   │   └── core/, animation/, scene/, integration/                      │
│   │                                                                    │
│   ├── design_suite/          ← Typography + visual design              │
│   │   ├── typography_intelligence/                                      │
│   │   └── visual_design_intelligence/                                  │
│   │                                                                    │
│   └── system_scaffold/       ← Language-agnostic system generator      │
│       ├── README.md, ARCHITECTURE.md, SYSTEM_GENERATOR_PIPELINE.md    │
│       └── core/, examples/                                             │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
│
│  ┌── SUPPORT DIRECTORIES ────────────────────────────────────────────┐
│  │                                                                    │
├── _assets/                   ← Asset library (200+ config files)       │
│   └── model configs, tokenizers, animation schemas, pixel art styles  │
│                                                                        │
└── _boot/                     ← Execution runners                       │
    └── bootstrap_runner.py    ← CLI: GPT-4o/Claude/Ollama              │
│  │                                                                    │
│  └────────────────────────────────────────────────────────────────────┘
```

## File Counts (Approximate)

| Category | Files | Lines |
|---|---|---|
| Boot Layer (BOOT.md, REGISTRY, STRUCTURE, bootstrap.py) | 5 | ~2,000 |
| layer_0_thinking (4 .py + __init__) | 5 | ~3,500 |
| layer_3_agents (agent specs .md) | 155+ | ~15,000 |
| layer_3_agents config (YAML) | 2 | ~400 |
| layer_1_engines (Python) | ~80 | ~12,000 |
| layer_2_intelligence (Python) | ~200 | ~25,000 |
| layer_4_core (Python) | ~100+ | ~30,000+ |
| layer_5_platforms | ~200+ | ~40,000+ |
| layer_6_domains | ~100+ | ~15,000+ |
| _assets (JSON/Configs) | 200+ | ~50,000+ |
| **Total** | **~1,000+** | **~190,000+** |

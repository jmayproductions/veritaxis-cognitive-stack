# Layer 2 Intelligence — Stack Index
> Veritaxis Cognitive Forensic Stack | v2.3.0 | 278 modules | 53,000+ files | 2026-03-23
> **Architecture**: Model-agnostic inference layer — runs on top of any LLM or inference engine

---

## Quick Start

```python
from layer_2_intelligence import get_module, list_modules, REGISTRY

# Dynamic import
gwsg = get_module("gwsg")
forensic = get_module("forensic_science")
kinematic = get_module("kinematic_intelligence")
influence = get_module("influence_ops")
rag = get_module("rag_infrastructure")
veritaxis = get_module("veritaxis_core_engine")
agents = get_module("agent_spec_library")
reasoning = get_module("reasoning_agents")
hub = get_module("cross_integration_hub")

# List all modules
print(list_modules())                      # all 157
print(list_modules("agent"))               # agent_* modules
print(f"Total: {len(REGISTRY)} modules")  # 157
```

---

## Module Catalog

### 🆕 Phase 27 New Modules — v2.1 (43 modules, 2026-03-23)

**Cross-Integration Pass — 5 source trees mined for maximum scope multiplication**

| Module | Files | Description |
|--------|------:|-------------|
| `veritaxis_core_engine` | 19 | Production Veritaxis intelligence: advanced reasoning, culturaxis, fallaxcore, ethic_router, god_tier_orchestrator, intelligence_pipeline, llm_chainmesh, unified_orchestrator, veritaxis_core_router |
| `credibility_engine` | 5 | Source credibility: citation_network, contradiction_metrics, funding_analysis, source_history_tracker |
| `event_intelligence` | 4 | Event deduplicator, event extractor, event graph writer, temporal parser |
| `graph_intelligence` | 5 | Entity extractor, entity resolver, graph_queries, graph_writer, relation_extractor |
| `narrative_discovery` | 5 | Document embedder, narrative alerts, narrative classifier, narrative tracker, topic clusterer |
| `osint_sensor_grid` | 8 | Feed scheduler, ingest router, reddit/rss/stream/telegram/twitter/youtube collectors |
| `content_generation_engine` | 1 | Content generator pipeline |
| `delivery_engine` | 3 | Delivery orchestration |
| `doe_system` | 5 | DOE (Design of Experiments) intelligence system |
| `agent_spec_library` | 58 | Full agent spec library: analysts, content, extraction, geopolitics, graph, investigators, orchestration, osint, personas, reasoning, scoring, validation |
| `assumption_translator` | 58 | Assumption-to-system translation: classifier, compiler, contract, degradation, failure, ledger, logic, telemetry, workflow |
| `conflict_resolution_os` | 47 | Decision OS: adversarial, audit, conflict_detection, core, deadlock, escalation, formal, governance, learning, ml_sandbox, resolution, types, utils, weighting |
| `graceful_degradation_engine` | 9 | Graceful degradation with fallback chains |
| `itt_engine` | 12 | ITT (Inference-Time Thinking) engine |
| `rag_system_engine` | 8 | Production RAG system with vector search |
| `reasoning_agents` | 9 | Bias check, fallacy detector, narrative classifier/tracker, topic clusterer, belief fusion, contradiction resolver, convergence engine, critical reasoning |
| `swarm_intelligence_agents` | 3 | Agent competition layer, confidence weighting, swarm evolution |
| `simulation_agents` | 3 | Decision impact, outcome forecasting, strategy simulation |
| `power_control_agents` | 3 | Capability limiter, economic guardrail, ethical override |
| `psychology_agents` | 8 | Behavioral analyst, cognitive bias, emotional intelligence, identity profiler, manipulation detector, misinformation analyst, psychological warfare analyst, social influence analyst |
| `agent_evolution_system` | 3 | Agent evolution and capability growth |
| `agent_memory_system` | 4 | Agent memory architecture |
| `agent_autonomy_system` | 3 | Autonomous agent behaviors |
| `agent_identity_system` | 3 | Agent identity and persona management |
| `agent_governance_system` | 1 | Agent governance framework |
| `agent_meta_system` | 6 | Meta-agent orchestration |
| `agent_scoring_system` | 6 | Agent performance scoring |
| `agent_validation_system` | 4 | Agent output validation |
| `agent_security_system` | 2 | Agent security constraints |
| `agent_scaling_system` | 3 | Agent fleet scaling |
| `agent_intake_system` | 1 | Agent task intake |
| `agent_execution_system` | 3 | Agent execution runtime |
| `agent_reality_system` | 3 | Reality grounding for agents |
| `agent_system_health` | 6 | Agent health monitoring |
| `agent_monetization_system` | 4 | Agent value and monetization |
| `agent_thinking_system` | 23 | Agent cognitive models |
| `neural_pixelization` | 8 | Neural pixelization: config, core, data, inference, losses, trainer, visualization |
| `audio_intelligence` | 13 | Audio analysis, emotion-based music, genre detection, MIDI engine, resonance engine |
| `animation_engine` | 8 | Animation pipeline, state machine, timing system, procedural generation |
| `game_engine_core` | 14 | Combat engine, enemy AI, quest system, inventory, pathfinding, procedural level gen, save/load |
| `reinforcement_learning_advanced` | 11 | RL core, applications, real-world domains, frontiers, ethics, PixelRL |
| `veritaxis_tools` | 4 | Contradiction engine, FEC engine, feed scanner, core router |
| `isometric_engine` | 7 | Isometric render, animation, character, lighting, scene composer |
| `pcgml_system` | 4 | Procedural content generation ML: autoencoder, core, data pipeline, LSTM |
| `cross_integration_hub` | 1 | Cross-integration hub routing all 157 modules via domain chains |

---

### 🆕 Phase 26 New Modules — v2.0 (11 modules, 2026-03-23)

| Module | Files | Description |
|--------|------:|-------------|
| `kinematic_intelligence` | 6 | Kinematic body language analysis, NPRS scoring enhancement, social engineering detection, unified kinematic intelligence hub |
| `influence_ops` | 8 | Strategic campaign correlation, strongman threat integration, ESA logic, political friction analysis, Politigon logic, NPRS, fact pipeline |
| `rag_infrastructure` | 6 | FAISS vector builder, RAG chunker, JSONL builder, inference runner, LangGraph templates |
| `social_media_intel` | 5 | TikTok recommendation engine, social systems analysis, personalization engine, growth loop modeling |
| `risk_audit_engine` | 7 | Risk scoring engine, reputation engine, audit trail, drift check, coverage QA, UX prediction engine |
| `logic_forge` | 4 | Logic forge (production-grade symbolic reasoning), symbolic logic engine, fact pipeline |
| `llm_dev_toolkit` | 3 | LLM coding toolkit, FastChat hook integration |
| `religious_media_analysis` | 2 | Religious media content analysis framework |
| `data_visualization_engine` | 14 | D3 visualization, dynamic visualizer, plot engine, seaborn plots, SVG maps, world map integration |
| `production_ops` | 16 | Production API service, SaaS backend, model inventory/quality/progress systems, deployment manager, production pipeline |
| `neural_puppet_system` | 6 | Neural puppet: core engine, animator, trainer, template creator, system integration |

---

### 🔬 Forensic Science (5 modules)

| Module | Description |
|--------|-------------|
| `forensic_science` | 214 files — ballistics, toxicology, DNA, linguistics, digital forensics, CSI OSINT, blood spatter reconstruction, Bayesian forensic statistics, fraud, fire investigation, homicide, cybercrime |
| `behavioral_forensics` | Gaslighting detection, kinematic body language analysis, social engineering vectors, unified behavioral intelligence hub |
| `deniability_scoring` | Plausible deniability scoring: `LS = 0.45E + 0.25N + 0.15S + 0.15(100-DSS)`. Domains: assassination, corporate, govt, false_flag, black_ops, espionage, proxy warfare |
| `false_flag_detection` | Shooting investigation forensics, false flag pattern recognition |
| `atrocity_prediction` | Rummel democide framework — power concentration → mass killing probability |

---

### 🕵️ Intelligence & OSINT (7 modules)

| Module | Description |
|--------|-------------|
| `humint` | 77 files — agent recruitment, handler tradecraft, covert operations, counter-intelligence, interrogation systems, surveillance analysis, polygraph, social engineering frameworks |
| `osint_archive` | 140 files — social network analysis (PageRank, Louvain), financial intelligence, diplomatic intel, political intelligence, audio intelligence, dark web, breach data, google dorking, timeline reconstruction, NER, cyber attribution |
| `cyber_warfare` | CyberWarfareAssessment (actor profiling, geopolitical impact), attack lifecycle modeling |
| `cyber_domain` | Cyber operations domain intelligence |
| `military_strategy` | 72 files — AI battle management, blockchain command, logistics optimization, deception tactics, force multipliers, terrain advantage, Sun Tzu/Lanchester strategy, UAV swarms |
| `intelligence_agencies` | Agency intelligence frameworks |
| `web_recon` | Web reconnaissance systems |

---

### 🌍 Geopolitics & Conflict (8 modules)

| Module | Description |
|--------|-------------|
| `gwsg` | **Global War Simulation Grid** — 86 files. 41/41 tests passing. 63 nation profiles, 5 simulation engines (Conflict Trigger, Escalation, Outcome, Alliance Cascade, Pressure Point), 4 agents. Live: global_stability=38.6, 5+ tick simulation |
| `geo_pol` | Full geopolitical intelligence database — government types, alliances, chokepoints, nation profiles for 190+ states |
| `geopolitics_engine` | MDP-based policy simulation, rule engine, strategic simulator + politigon ideological fingerprinting (10-axis), campaign correlation, strongman threat modeling |
| `geopolitical_prediction` | Predictive geopolitical modeling |
| `geofin` | Geopolitical finance intelligence |
| `drone_warfare` | Drone warfare tactical systems |
| `wartrad` | War traditions and historical conflict patterns |
| `wcr` | World Conflict Registry (45/45 tests) |

---

### 🧠 Narrative & Psychological Analysis (11 modules)

| Module | Description |
|--------|-------------|
| `narrative_intelligence` | 30 files — conspiracy psychology, narrative probability risk scoring (NPRS), societal manipulation detection, religious media analysis, strongman integration |
| `veritaxis_core` | Intelligence router, FEC fact-check engine, feed scanner, NPRS narrative scoring, contradiction detection, FAISS/RAG builders |
| `psych_module` | 120 files — psychological profiling, behavioral analysis, cognitive bias frameworks |
| `politigon` | Politigon™ ideological fingerprinting — 10-axis political analysis |
| `culturaxis` | Cultural drift analysis, multi-cultural intelligence |
| `blockchain_narrative` | Blockchain-based narrative tracking and authentication |
| `narrative_truth` | Narrative truth verification frameworks |
| `soft_authoritarianism` | Soft power and authoritarian drift detection |
| `actor_cognition` | Actor cognition modeling — decision-making under resource/threat/ideology constraints |
| `institutional_drift` | Institutional corruption and drift detection |
| `election_simulation` | Election dynamics simulation |

---

### 💰 Financial & Corporate Intelligence (4 modules)

| Module | Description |
|--------|-------------|
| `financial_systems` | 16 files — financial psychology, FEC engine, unified financial SE intelligence hub, Oxford financial terminology, network analysis |
| `western_finance_lineage` | Western financial lineage and power structure mapping |
| `corporate_power` | Corporate power structure intelligence |
| `elite_oversight` | Elite network oversight and accountability frameworks |

---

### 🔢 Cognitive Reasoning & Math (11 modules)

| Module | Description |
|--------|-------------|
| `llm_logic` | **1,137 files — 80+ subdirectories**: bayesian_inference, causal_reasoning, game_theory, decision_theory, knowledge_representation, temporal_reasoning, forensic_evidence, osint_collection, incident_response, multi_agent, neuro_symbolic, anomaly_detection, hypothesis_generation, statistical_inference, information_theory, measure_theory, proof_theory, topology, type_theory, stochastic_analysis, convex_optimization, homotopy_type_theory, and 60+ more |
| `decision_engines` | Decision trees, multi-armed bandits, forecasting, symbolic logic |
| `classifiers` | Auto-classification (DBSCAN, CLIP, MediaPipe) |
| `reinforcement_learning` | 33 files — Q-learning, policy optimization, reward engineering, RL ethics, real-world domains, speculative RL |
| `optimization` | General and S-tier optimization algorithms |
| `temporal_analysis` | Time series analysis engines |
| `statistical_analysis` | Hypothesis testing, probability distributions, regression |
| `math_engines` | Tensor analysis, vector calculus, differential geometry, numerical computing |
| `structured_analytic_techniques` | ACH, red teaming, key assumptions check |
| `physics_math_intelligence` | Physics-mathematics intelligence integration |
| `comparative_religious_political_intelligence` | Cross-religious/political comparative analysis |

---

### ⚖️ Governance & Ethics (7 modules)

| Module | Description |
|--------|-------------|
| `police_legitimacy` | Tyler procedural justice model, community policing, CT policing, authority legitimacy scoring, corruption risk |
| `ethics_engine` | ESA-100 entity/sentiment/authority scoring, religious entity analysis, audit trails, policy compliance, reputation scoring |
| `ethical_scoring` | Ethical scoring frameworks |
| `content_authenticity` | Content authenticity verification |
| `social_network` | Social network analysis and mapping |
| `nation_fingerprint` | Nation-level behavioral fingerprinting |
| `historical_myth_database` | Historical narrative and myth intelligence database |

---

### 🔗 Integration & Pipelines (6 modules)

| Module | Description |
|--------|-------------|
| `integration_hub` | A-grade cross-module integration orchestration |
| `pipelines` | Cross-module orchestration pipelines |
| `validation` | Drift detection, coverage QA |
| `research` | Research frameworks |
| `pdf_tools` | 23 files — PDF extraction, OCR, markdown conversion, intelligence manual scanning |
| `shared` | Shared utilities across intelligence modules |

---

### ⚙️ System Intelligence Modules (Acronym Systems)

These are specialized analytical frameworks built as discrete cognitive systems:

| Module | Full Name | Purpose |
|--------|-----------|---------|
| `aapbs` | Adaptive Agent Profile Behavioral System | Agent profiling |
| `aidds` | AI-Driven Decision Support | Decision enhancement |
| `anocs` | Adversarial Network Operations Cognitive System | Network threat detection |
| `bsews` | Bio-Social Early Warning System | Population threat indicators |
| `cdes` | Civilizational Dynamics & Evolution System | Civilizational analysis |
| `cdnas` | Cross-Domain Narrative Analysis System | Multi-domain narrative |
| `ceks` | Cognitive Epistemic Knowledge System | Knowledge state modeling |
| `cibfs` | Counter-Intelligence Belief Filtering System | Belief manipulation detection |
| `ciss` | Civilizational Intelligence & Stewardship System | Civilizational intelligence |
| `civws` | Civil Warfare Simulation | Internal conflict modeling |
| `cmes` | Cognitive Manipulation Engine System | Manipulation detection |
| `cndfis` | Counter-Narrative Detection & Filtering Intelligence | Narrative defense |
| `cnds` | Cognitive Narrative Dynamics System | Narrative dynamics |
| `csiads` | CSI Advanced Detection System | Crime scene intelligence |
| `dcds` | Deception/Counter-Deception System | Deception warfare |
| `eslins` | Elite Social Links Intelligence System | Power network mapping |
| `gecsp` | Geopolitical Conflict & Escalation Simulation Platform | Conflict sim (30/30 tests) |
| `gtrvs` | Global Threat & Risk Vector System | Threat assessment |
| `iocss` | Information Operations/Cognitive Signal System | IO detection |
| `ipmsis` | Influence/Propaganda Mapping & Scoring Intelligence System | PSYOP mapping |
| `mpcoes` | Multi-Party Conflict Operations & Effects System | Coalition conflict |
| `mpss` | Multi-Perspective Scenario Simulation | Scenario analysis |
| `mrss` | Media Reliability Scoring System | Source credibility |
| `msc` | Multi-Source Correlation | Data fusion |
| `msis` | Multi-Source Intelligence Synthesis | Intelligence fusion |
| `mtcds` | Multi-Tier Conflict Detection System | Layered conflict detection |
| `mwvps` | Mass Warfare/Violence Prediction System | Atrocity prediction |
| `ngids` | Non-Governmental Intelligence Detection System | NGO threat analysis |
| `nlds` | Narrative Logic Detection System | Logical consistency in narratives |
| `onis` | Open Network Intelligence System (30/30 tests) | Open source network intel |
| `pcpps` | Power/Control Profile & Prediction System | Power dynamics |
| `pfeme` | Political Framing & Extremism Mapping Engine | Extremism analysis |
| `rcces` | Radicalization/Counter-extremism Cognitive Engine System | Counter-radicalization |
| `rfpws` | Risk/Forecasting & Prediction Warfare System | Predictive warfare |
| `sibnd` | State/Institutional Bias Network Detection | Institutional bias |
| `slpps` | State-Level Power Profile System (30/30 tests) | National power profiles |
| `smcms` | Social Media Cognitive Mapping System | Social media intelligence |
| `smim` | Social Media Intelligence Module | Social media ops |
| `tpins` | Threat/Propaganda Intelligence & Narrative System | Threat propaganda |
| `upaccs` | Unified Propaganda/Attribution & Counter-Claim System | Attribution analysis |
| `visual_design_intelligence` | Visual design as intelligence signal | Image intelligence |
| `znie` | Zero-Noise Intelligence Engine | Clean signal extraction |

---

## Architecture

```
layer_2_intelligence/
├── __init__.py              ← Module registry (REGISTRY, get_module, list_modules)
├── STACK_INDEX.md           ← This file
├── INTEGRATION_GUIDE.md     ← Cross-module wiring guide
├── orchestrator.py          ← Unified intelligence pipeline coordinator
│
├── [forensic]   forensic_science/, behavioral_forensics/, kinematic_intelligence/,
│              deniability_scoring/, false_flag_detection/, atrocity_prediction/
├── [intel]      humint/, osint_archive/, cyber_warfare/, military_strategy/,
│              influence_ops/, social_media_intel/
├── [geo]        gwsg/, geo_pol/, geopolitics_engine/, wcr/, wartrad/
├── [narrative]  narrative_intelligence/, veritaxis_core/, psych_module/, politigon/,
│              religious_media_analysis/
├── [financial]  financial_systems/, western_finance_lineage/, geofin/
├── [math]       llm_logic/ (1,137 files), decision_engines/, math_engines/,
│              logic_forge/, statistical_analysis/
├── [gov]        police_legitimacy/, ethics_engine/, risk_audit_engine/, validation/
├── [sys]        integration_hub/, pipelines/, shared/, rag_infrastructure/,
│              llm_dev_toolkit/, data_visualization_engine/, production_ops/,
│              neural_puppet_system/
└── [acronym]    aapbs/, aidds/, ..., znie/ (43 discrete cognitive systems)
```

## Test Coverage

| System | Tests |
|--------|-------|
| GWSG (Global War Simulation Grid) | 41/41 ✅ |
| Nations Integration | 30/30 ✅ |
| WARTRAD-X | 30/30 ✅ |
| WCR-100 | 45/45 ✅ |
| GECSP | 30/30 ✅ |
| SLPPS | 30/30 ✅ |
| ONIS | 30/30 ✅ |
| SCIPS, UNPS, TPINS | 30/30 ✅ each |

**Total: 315+ tests passing across all production systems**

---

*Source: MaySkull codebase + _archive mining — March 2026 | GitHub: https://github.com/jmayproductions/veritaxis-cognitive-stack | commit: 5fe5b7f*
*v2.0.0 | 114 modules | 36,000+ files | Phase 26 complete 2026-03-23*

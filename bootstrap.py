"""
Veritaxis Cognitive Stack — Unified Bootstrap Loader
=====================================================
Single entry point for importing any module in the cognitive stack.

Usage:
    from bootstrap import CognitiveStack
    stack = CognitiveStack()

    # Access thinking paradigms
    thinker = stack.thinking.CriticalThinkingModule()

    # Access decision engine
    decision = stack.load("decision_os")

    # List all available modules
    stack.list_modules()

    # Get module info
    stack.info("geo_pol")
"""
from __future__ import annotations

import importlib
import sys
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

log = logging.getLogger("veritaxis.bootstrap")

# ─── Repository root ────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).resolve().parent

# ─── Stub dependencies (torch_geometric_temporal etc.) ──────────────────────
_stubs_dir = str(REPO_ROOT / "_stubs")
if _stubs_dir not in sys.path:
    sys.path.insert(0, _stubs_dir)

# ─── Module Registry ────────────────────────────────────────────────────────
# Maps module_id → {path, package, entry, description}

MODULE_CATALOG: Dict[str, Dict[str, Any]] = {
    # ── Layer 0: Cognitive Foundation ─────────────────────────────────────
    "quantum_thinking": {
        "path": "layer_0_thinking/quantum_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/quantum_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["QuantumThinkingModule", "QuantumBeliefState"],
        "layer": 0,
        "description": "Belief superposition & quantum gates",
    },
    "advanced_thinking": {
        "path": "layer_0_thinking/advanced_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/advanced_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": [
            "CriticalThinkingModule",
            "LateralThinkingModule",
            "SystemsThinkingModule",
            "ProbabilisticThinkingModule",
        ],
        "layer": 0,
        "description": "Critical, Lateral, Systems, Probabilistic thinking",
    },
    "more_thinking": {
        "path": "layer_0_thinking/more_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/more_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": [
            "BinaryThinkingModule",
            "RecursiveThinkingModule",
            "DialecticalThinkingModule",
            "AbductiveThinkingModule",
            "AnalogicalThinkingModule",
        ],
        "layer": 0,
        "description": "Binary, Recursive, Dialectical, Abductive, Analogical",
    },
    "forensic_thinking": {
        "path": "layer_0_thinking/forensic_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/forensic_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": [
            "SpectrumThinkingModule",
            "NodalThinkingModule",
            "TemporalThinkingModule",
            "EthicalThinkingModule",
            "HiveMindThinkingModule",
            "RelationalThinkingModule",
            "TributaryThinkingModule",
            "ModularThinkingModule",
            "InterdisciplinaryThinkingModule",
            "CausalThinkingModule",
            "AdversarialThinkingModule",
            "ReflexiveThinkingModule",
        ],
        "layer": 0,
        "description": "12 forensic & social paradigms",
    },
    "counterfactual_thinking": {
        "path": "layer_0_thinking/counterfactual_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/counterfactual_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["CounterfactualThinkingModule", "CounterfactualWorld"],
        "layer": 0,
        "description": "Counterfactual / modal world reasoning (Lewis possible worlds)",
    },
    "bayesian_thinking": {
        "path": "layer_0_thinking/bayesian_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/bayesian_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["BayesianThinkingModule", "BayesianHypothesis"],
        "layer": 0,
        "description": "Sequential Bayesian belief revision via Bayes theorem (Jeffreys scale)",
    },
    # ── Layer 1: Decision & Reasoning Engines ─────────────────────────────
    "decision_os": {
        "path": "layer_1_engines/decision_os",
        "package": "decision_os",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["DecisionEngine"],
        "layer": 1,
        "description": "Deterministic decision engine",
        "spec_only": True,  # Internal refs use old 'decisionos' package name
    },
    "conflict_resolution": {
        "path": "layer_1_engines/conflict_resolution",
        "package": "conflict_resolution",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["ConflictResolver"],
        "layer": 1,
        "description": "8-layer conflict resolution",
    },
    "graceful_degradation": {
        "path": "layer_1_engines/graceful_degradation_engine/gde",
        "package": "gde",
        "layer_dir": "layer_1_engines/graceful_degradation_engine",
        "entry_classes": ["GracefulDegradationEngine", "CircuitBreaker", "RetryPolicy", "FallbackChain"],
        "layer": 1,
        "description": "GDE: auto-failover, circuit breaker, retry policy, fallback chains — multi-provider chaos engineering",
    },
    "assumption_to_system_translator": {
        "path": "layer_1_engines/assumption_to_system_translator",
        "package": "layer_1_engines.assumption_to_system_translator",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["Assumption", "AssumptionExtractor", "AssumptionLedger", "LogicCompiler", "FailureClassifier", "WorkflowOrchestrator"],
        "layer": 1,
        "description": "AST: 7-stage assumption→system pipeline — extract, compile, classify, telemetry, contract, degrade, orchestrate (12,432 LOC)",
    },
    "itt_engine": {
        "path": "layer_1_engines/if_this_then_that++ engine",
        "package": "itt_engine",
        "layer_dir": "layer_1_engines/if_this_then_that++ engine",
        "entry_classes": ["ITTPlusPlus", "Signal", "Condition", "Rule"],
        "layer": 1,
        "description": "Composable conditional reasoning",
    },
    "rag_system": {
        "path": "layer_1_engines/rag_system",
        "package": "rag_system",
        "layer_dir": "layer_1_engines",
        "entry_classes": [],
        "layer": 1,
        "description": "Production RAG with FAISS",
    },
    "universal_ingestion_engine": {
        "path": "layer_1_engines/universal_ingestion_engine",
        "package": "universal_ingestion_engine",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["UniversalIngestionEngine", "FileScanner", "TextExtractor", "TextChunker", "AIEnricher", "SafetyScanner", "EmbeddingGenerator"],
        "layer": 1,
        "description": "Multi-format document ingestion (PDF/DOCX/OCR/code) with chunking, NER, PII detection, embeddings",
    },
    "fact_verification_engine": {
        "path": "layer_1_engines/fact_verification_engine",
        "package": "layer_1_engines.fact_verification_engine",
        "layer_dir": "layer_1_engines/fact_verification_engine",
        "entry_classes": ["FactVerificationEngine", "ClaimAnalyzer", "DocumentRetriever", "SentenceRetriever", "EntailmentClassifier", "VerificationResult"],
        "layer": 1,
        "description": "FVE: multi-stage claim verification — TF-IDF retrieval + NER triples + textual entailment → SUPPORTS/REFUTES/NOT_ENOUGH_INFO verdict",
    },
    "reasoning_benchmark_engine": {
        "path": "layer_1_engines/reasoning_benchmark_engine",
        "package": "layer_1_engines.reasoning_benchmark_engine",
        "layer_dir": "layer_1_engines/reasoning_benchmark_engine",
        "entry_classes": ["ReasoningBenchmarkEngine", "Challenge", "BenchmarkResult", "ScoreBoard"],
        "layer": 1,
        "description": "RBE: procedural reasoning benchmark — 7 task types (arithmetic, logic, sequence, spatial...), difficulty 1–10, algorithmic answer scoring",
    },
    "entropy_ideology": {
        "path": "layer_1_engines/entropy_ideology",
        "package": "layer_1_engines.entropy_ideology",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["VelocityBasedIdeologyMetrics", "ShannonEntropyBasedIdeologyMetrics", "ComplexityBasedIdeologyMetrics", "GibbsBasedIdeologyMetrics", "BoltzmannDistributionMetrics"],
        "layer": 1,
        "description": "Information-theoretic ideology metrics: velocity entropy, Shannon entropy, Kolmogorov complexity, Gibbs/Boltzmann distributions for belief cascade analysis",
    },
    "cascade_ideology": {
        "path": "layer_1_engines/cascade_ideology",
        "package": "layer_1_engines.cascade_ideology",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["LTMBasedIdeologyMetrics", "ICMBasedIdeologyMetrics"],
        "layer": 1,
        "description": "Social influence cascade models: Linear Threshold Model (LTM) and Independent Cascade Model (ICM) for ideological belief propagation in networks",
    },
    "goal_directed": {
        "path": "layer_1_engines/goal_directed",
        "package": "goal_directed",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["GoalDirectedAgent", "create_bdi_agent"],
        "layer": 1,
        "description": "BDI goal trees, subgoal decomposition, reactive→goal-directed transition (M-184)",
    },
    "meta_cognition": {
        "path": "layer_1_engines/meta_cognition",
        "package": "meta_cognition",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["MetaCognitionAuditor", "create_meta_cognition_auditor"],
        "layer": 1,
        "description": "Post-cycle metacognitive audit: blind spots, bias scanner, calibration, assumption audit (M-185)",
    },
    "ideology_metrics": {
        "path": "layer_1_engines/ideology_metrics",
        "package": "ideology_metrics",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["IdeologyMetricsEngine", "create_ideology_metrics_engine"],
        "layer": 1,
        "description": "27 probabilistic ideology quantification variants: Bayesian/MCMC/SNA/Entropy/Influence (M-174)",
    },
    # ── Layer 2: Intelligence Engines ─────────────────────────────────────
    "geo_pol": {
        "path": "layer_2_intelligence/geo_pol",
        "package": "geo_pol",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["GeopoliticalEngine", "AnalysisPipeline"],
        "layer": 2,
        "description": "40+ dimension geopolitical analysis",
    },
    "psych_module": {
        "path": "layer_2_intelligence/psych_module",
        "package": "psych_module",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["PsychologicalAnalyzer"],
        "layer": 2,
        "description": "170+ class psychological intelligence",
    },
    "comparative_religious": {
        "path": "layer_2_intelligence/comparative_religious_political_intelligence",
        "package": "layer_2_intelligence.comparative_religious_political_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["ComparativeReligiousPoliticalEngine"],
        "layer": 2,
        "description": "CRPI: 8-agent + 4-processor Weberian comparative religious-political analysis — Weber rationalization, heresy control, taxation states, moral panic cascades",
    },
    "physics_math": {
        "path": "layer_2_intelligence/physics_math_intelligence",
        "package": "physics_math_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["PhysicsMathEngine"],
        "layer": 2,
        "description": "Game-ready physics & math",
    },
    "visual_design": {
        "path": "layer_2_intelligence/visual_design_intelligence",
        "package": "layer_2_intelligence.visual_design_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["ApparelDesignRequest", "ApparelKnowledge", "ColorPalette"],
        "layer": 2,
        "description": "VDI: Visual design intelligence — apparel design, color palette generation, game cover artistry (16 modules)",
    },
    "znie": {
        "path": "layer_2_intelligence/znie",
        "package": "layer_2_intelligence.znie",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["ZNIEMasterOrchestrator", "ZNIEScoreEngine", "ZNIEACLUvsADL", "NetanyahuDecisionEngine", "PalestinianPOMDPSystem", "HasbaraForensicSystem", "ZNIEResistanceModule"],
        "layer": 2,
        "description": "Narrative intelligence engine",
    },
    "mindforge_osint": {
        "path": "layer_2_intelligence/mindforge_osint",
        "package": "layer_2_intelligence.mindforge_osint",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": [],
        "layer": 2,
        "description": "Visual OSINT platform — MindForge recon intelligence",
    },
    "actor_cognition": {
        "path": "layer_2_intelligence/actor_cognition",
        "package": "layer_2_intelligence.actor_cognition",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["AgendaInfluenceEngine", "AgendaHypothesis", "AgendaProfile", "AgencyScore", "BehaviorPattern", "AgendaEvolutionPoint"],
        "layer": 2,
        "description": "Actor cognition + agenda influence — AgendaInfluenceEngine, causal/agenda modeling, behavior pattern extraction (M-L2 actor)",
    },
    "cyber_domain": {
        "path": "layer_2_intelligence/cyber_domain",
        "package": "layer_2_intelligence.cyber_domain",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeSim", "NarrativeNode", "ThreatMatrix", "ThreatScore", "InfrastructureProfile", "PropagationResult"],
        "layer": 2,
        "description": "Cyber domain intelligence — NarrativeSim (narrative propagation), ThreatMatrix (threat scoring), InfrastructureProfile (target profiling)",
    },
    "psych_module": {
        "path": "layer_2_intelligence/psych_module",
        "package": "layer_2_intelligence.psych_module",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["PsychAnalyzer", "ComprehensiveProfile", "BiasDetector", "EmotionAnalyzer",
                          "PolarizationAnalyzer", "MegaIdentityEngine", "SocialInfluenceAnalyzer",
                          "FinancialBehaviorAnalyzer", "ReasoningAnalyzer"],
        "layer": 2,
        "description": "PSYCH_MODULE v2: 50 files, 15k LOC — bias detection, emotion analysis, polarization, identity engineering, social influence, financial behavior, narrative analysis (M-psych)",
    },
    "false_flag_detection": {
        "path": "layer_2_intelligence/false_flag_detection",
        "package": "layer_2_intelligence.false_flag_detection",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["FFPDS", "FFPEvent", "FFPClassification", "PillarScore"],
        "layer": 2,
        "description": "FFPDS: false flag / psychological operation detection — 4-pillar scoring (deception, staging, attribution, motive)",
    },
    "historical_myth_database": {
        "path": "layer_2_intelligence/historical_myth_database",
        "package": "layer_2_intelligence.historical_myth_database",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["HistoricalMythDatabase", "CulturalDriftEvent", "CulturalChannel", "DomainTag"],
        "layer": 2,
        "description": "HMD: historical myth and cultural drift database — myth propagation, channel analysis, domain tagging",
    },
    "shared": {
        "path": "layer_2_intelligence/shared",
        "package": "layer_2_intelligence.shared",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["ContradictionLogger", "ContradictionEntry"],
        "layer": 2,
        "description": "Shared L2 utilities — ContradictionLogger (M-315 cross-module aggregator): ingest_ffpds/gdf/gim, density_score, export_jsonl. Wired into IntegrationCompositeStage.",
    },
    "ceks": {
        "path": "layer_2_intelligence/ceks",
        "package": "layer_2_intelligence.ceks",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CEKSSystem", "CEKSRegistry", "ExtractionEngine", "LifecycleEngine",
                          "CEKSFullReport", "ColonialGraph", "InfluenceMapEntry"],
        "layer": 2,
        "description": "CEKS: Colonial Extraction Knowledge System — 7 empires, 8 colonies, capital flow tracing, neo-colonial detection, narrative audit, IMF-analog cases. Wired into Stack AA (CEKS stage).",
    },
    "visual_design_intelligence": {
        "path": "layer_2_intelligence/visual_design_intelligence",
        "package": "layer_2_intelligence.visual_design_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["VisualDesignEngine", "ApparelDesignRequest", "GameCoverDesignRequest",
                          "GameCoverStyle", "GameArtKnowledge", "ApparelKnowledge"],
        "layer": 2,
        "description": "VDI: Visual design intelligence — apparel design, game cover art, color palette optimization, motif configuration. Standalone creative intelligence module.",
    },
    "mpss": {
        "path": "layer_2_intelligence/mpss",
        "package": "layer_2_intelligence.mpss",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["MPSSSystem", "MPSSEngine", "ClusterAgent", "DriftDetectionAgent", "CSISScore"],
        "layer": 2,
        "description": "MPSS: Media Polarization Scoring System — 12 outlets, 4 clusters, CSIS scoring, echo chambers, drift detection. Wired into Stack AB (MPSS stage).",
    },
    "msis": {
        "path": "layer_2_intelligence/msis",
        "package": "layer_2_intelligence.msis",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["MSISSystem", "MSISEngine", "AffiliationAgent", "AuditAgent", "AuditReport"],
        "layer": 2,
        "description": "MSIS: Media Source Influence System — affiliation networks, coherent clusters, audit reports. Wired into Stack AB (MSIS stage).",
    },
    "ngids": {
        "path": "layer_2_intelligence/ngids",
        "package": "layer_2_intelligence.ngids",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NGIDSSystem", "NGIDSEngine", "AdoptionAgent", "APMGraph", "ArchetypeClassifierAgent"],
        "layer": 2,
        "description": "NGIDS: Narrative Genesis and Injection Detection System — injection analysis, first signal, archetype classification. Wired into Stack AB (NGIDS stage).",
    },
    "smim": {
        "path": "layer_2_intelligence/smim",
        "package": "layer_2_intelligence.smim",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["SMIM", "SMIMAxes", "SMIMProfile"],
        "layer": 2,
        "description": "SMIM: Societal Meta-Influence Model — axes scoring (WFI, CCHI, obfuscation, SJF). Wired into Stack AA (SMIM stage).",
    },
    "msc": {
        "path": "layer_2_intelligence/msc",
        "package": "layer_2_intelligence.msc",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["MSCSystem", "SCISEngine", "ContractAuditAgent", "DebtAnalysisAgent"],
        "layer": 2,
        "description": "MSC: Modern Systems of Control — debt traps, labor control, platform dependency. Wired into Stack AG (MSC stage).",
    },
    "geofin": {
        "path": "layer_2_intelligence/geofin",
        "package": "layer_2_intelligence.geofin",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["GEOFINSystem", "ExtractionEngine", "CapitalFlowAgent", "CapitalFlowResult"],
        "layer": 2,
        "description": "GEOFIN: Geopolitical Finance — capital flows, extraction analysis. Requires redirect_stdout. Wired into Stack AG (GEOFIN stage).",
    },
    "nation_fingerprint": {
        "path": "layer_2_intelligence/nation_fingerprint",
        "package": "layer_2_intelligence.nation_fingerprint",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["FingerprintComparator"],
        "layer": 2,
        "description": "Nation Fingerprint — cosine/euclidean similarity, ranked comparator. Wired into Stack AB (NF stage).",
    },
    "bsews": {
        "path": "layer_2_intelligence/bsews",
        "package": "layer_2_intelligence.bsews",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["BSEWSSystem", "BSLLevel", "SLMLevel", "CGILevel", "AlertStatus", "UndercoverageArchetype"],
        "layer": 2,
        "description": "BSEWS: Blind Spot Early Warning System — 85/85 smoke PASS. BSL scoring, anomaly, CGI coverage gaps, CPDS divergence, SLM suppression, archetype classification. Wired into Stack AE (BSEWS stage).",
    },
    "dcds": {
        "path": "layer_2_intelligence/dcds",
        "package": "layer_2_intelligence.dcds",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["DCDSSystem", "DCDSEngine"],
        "layer": 2,
        "description": "DCDS: Deceptive Crisis Detection System — 147/147 smoke PASS. Historical crisis/deception events, BGI, EISS, beneficiary analysis, DCL alerts. Wired into Stack AF (DCDS stage).",
    },
    "epstein_corpus": {
        "path": "layer_4_evidence/epstein_corpus",
        "package": "layer_4_evidence.epstein_corpus",
        "layer_dir": "layer_4_evidence",
        "entry_classes": ["DocumentClassifier", "CongressionalScorer", "EpsteinKnowledgeGraph",
                          "EpsteinEntityRegistry", "EpsteinEntityType", "ClassificationResult", "ScoreResult"],
        "layer": 4,
        "description": "Epstein corpus forensic toolkit — document type classifier (14 types), crime-severity scorer (REVEAL_SCORE), in-memory KG, pseudonymous entity registry. Wired into Stack AF (EFTA_CLF + EFTA_SCORE stages).",
    },
    # ── Layer 1: Advanced Orchestration Engines ───────────────────────────
    "consciousness_layer_manager": {
        "path": "layer_1_engines/consciousness_layer_manager",
        "package": "layer_1_engines.consciousness_layer_manager",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["ConsciousnessLayerManager", "CLMResult", "CLMMemory", "AutonomyMode"],
        "layer": 1,
        "description": "CLM: goal parsing, gap analysis, task generation, execution loop, state tracking, prioritization — autonomous meta-cognition layer",
    },
    "meta_intelligence_orchestrator": {
        "path": "layer_1_engines/meta_intelligence_orchestrator",
        "package": "layer_1_engines.meta_intelligence_orchestrator",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["ExecutionPlan", "ExecutionMonitor", "ContextInjector"],
        "layer": 1,
        "description": "MIO: pipeline builder, context injection, execution monitoring, output synthesis, strategy planning, resource allocation",
    },
    "adaptive_evolution_engine": {
        "path": "layer_1_engines/adaptive_evolution_engine",
        "package": "layer_1_engines.adaptive_evolution_engine",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["AdaptiveEvolutionEngine", "EvolutionResult", "EvolutionMemory", "AgentScore", "MutationEngine"],
        "layer": 1,
        "description": "AEE: mutation engine, swarm optimization, scoring, failure diagnosis, trace analysis, weight adjustment, evolution memory",
    },
    "distribution_dominance_layer": {
        "path": "layer_1_engines/distribution_dominance_layer",
        "package": "layer_1_engines.distribution_dominance_layer",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["ContentEngine", "AudienceModeler", "DDLResult", "DDLMemory"],
        "layer": 1,
        "description": "DDL: content distribution, audience modeling, scheduling, feedback loops, traffic routing, platform optimization",
    },
    "monetization_engine_layer": {
        "path": "layer_1_engines/monetization_engine_layer",
        "package": "layer_1_engines.monetization_engine_layer",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["AssetGenerator", "DistributionRouter", "DistributionChannel", "FailSafeEvent"],
        "layer": 1,
        "description": "MEL: asset generation, pricing engine, offer builder, value extractor, distribution router, revenue simulator",
    },
    "coding_knowledge_ingester": {
        "path": "layer_1_engines/coding_knowledge_ingester",
        "package": "layer_1_engines.coding_knowledge_ingester",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["CodeChunker", "CKIResult", "CKIMemory", "CKIStats", "CodeBlock"],
        "layer": 1,
        "description": "CKI: code chunking, scanning, dependency mapping, Python/generic parsing, PDF code extraction, pattern synthesis",
    },
    "agent_swarm_composer": {
        "path": "layer_1_engines/agent_swarm_composer",
        "package": "layer_1_engines.agent_swarm_composer",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["AgentSwarmComposer", "AgentSelector", "CapabilityMapper", "ContextInjector"],
        "layer": 1,
        "description": "ASC: intent decomposer, agent selector, capability mapping, semantic matching, topology builder, output synthesis, swarm memory",
    },
    "agent_mining_engine": {
        "path": "layer_1_engines/agent_mining_engine",
        "package": "layer_1_engines.agent_mining_engine",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["AgentMiningEngine", "AgentSpec", "AgentSynthesizer", "AgentPackager", "Chunker"],
        "layer": 1,
        "description": "AME: entity detection, chunking, indexing, normalization, synthesizer, ingestor, packager — mines agent specs from source documents",
    },
    "coding_os": {
        "path": "layer_1_engines/coding_os",
        "package": "layer_1_engines.coding_os",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["CodingOS", "CodingOSStats", "ChangeProposal", "ApplyResult"],
        "layer": 1,
        "description": "CodingOS: diff engine, mode controller, symbol indexer — AI-native code editing pipeline",
    },
    "agent_bridge": {
        "path": "layer_1_engines/agent_bridge",
        "package": "layer_1_engines.agent_bridge",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["AgentBridge", "UnifiedAgent", "RoutingResult", "BridgeStats"],
        "layer": 1,
        "description": "AgentBridge: CodeSkull↔Veritaxis adapter routing — unified agent source/target bridge",
    },
    # ── Layer 2: Phase 11/12 Intelligence Modules (built) ─────────────────
    "politigon": {
        "path": "layer_2_intelligence/politigon",
        "package": "layer_2_intelligence.politigon",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["IdeologyEngine", "CorruptionEngine", "PolitigonCard",
                          "FallaxCore", "ArgusEvidenceEngine"],
        "layer": 2,
        "description": "Political actor intelligence: ideology/corruption scoring, FALLAXCORE v1.1, multidimensional metrics, entity logic (M-323/325)",
    },
    "financial_systems": {
        "path": "layer_2_intelligence/financial_systems",
        "package": "layer_2_intelligence.financial_systems",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["FIBASAnalyzer", "VIASAnalyzer", "SSIASAnalyzer", "FinancialCoupDetector"],
        "layer": 2,
        "description": "FIBAS/VIAS/SSIAS financial coup detection: Isolation Forest + 7 anomaly types (M-319)",
    },
    "corporate_power": {
        "path": "layer_2_intelligence/corporate_power",
        "package": "layer_2_intelligence.corporate_power",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CorporatePowerAnalyzer", "create_corporate_power_analyzer"],
        "layer": 2,
        "description": "CPAE: 30+ entity agents (Fed, BlackRock, Amazon…) + LSTM forecasting + ESG analyzer (M-171)",
    },
    "election_simulation": {
        "path": "layer_2_intelligence/election_simulation",
        "package": "layer_2_intelligence.election_simulation",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["ElectionSimulationEngine", "ElectionSimulator"],
        "layer": 2,
        "description": "ESE: 3 election simulators + 7 societal simulation loops (M-172)",
    },
    "nation_fingerprint": {
        "path": "layer_2_intelligence/nation_fingerprint",
        "package": "layer_2_intelligence.nation_fingerprint",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NationProfiler", "NationFingerprint", "POMDPState"],
        "layer": 2,
        "description": "NFT: 37-component nation profiling + POMDP belief states for 12 nations (M-189)",
    },
    "institutional_drift": {
        "path": "layer_2_intelligence/institutional_drift",
        "package": "layer_2_intelligence.institutional_drift",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["InstitutionalDriftDetector", "LegitimacyScorer"],
        "layer": 2,
        "description": "IJD: institutional legitimacy erosion, justification drift, backsliding detection (M-188)",
    },
    "elite_oversight": {
        "path": "layer_2_intelligence/elite_oversight",
        "package": "layer_2_intelligence.elite_oversight",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["EliteOversightAnalyzer", "KDLS_KompromatsDetection"],
        "layer": 2,
        "description": "EOI: KDLS kompromats, HTO trafficking networks, LEACAP, LENC political suppression (M-177)",
    },
    "narrative_truth": {
        "path": "layer_2_intelligence/narrative_truth",
        "package": "layer_2_intelligence.narrative_truth",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeTruthSystem", "NPRSSystem", "GaslightIndex"],
        "layer": 2,
        "description": "NTS: NPRS v3.1, Gaslight Index, Politigon Drift Tracker, truth consensus scoring (M-180)",
    },
    "narrative_intelligence": {
        "path": "layer_2_intelligence/narrative_intelligence",
        "package": "layer_2_intelligence.narrative_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": [
            "MultiViewNarrativeRenderingEngine", "create_multi_view_narrative_rendering_engine",
            "CanonicalNarrativeEngine", "create_canonical_narrative_engine",
            "EquilibriumNarrativeSynthesizer", "create_equilibrium_narrative_synthesizer",
            "NarrativeIntelligenceLayer", "GashlightDetector", "WCDSEngine",
        ],
        "layer": 2,
        "description": "NIL+MVNRE+CNE+ENS+GDF+WCDS: narrative intelligence, multi-view rendering, canonical narrative, equilibrium synthesis, gaslight detection, word co-optation (M-313, M-324)",
    },
    "soft_authoritarianism": {
        "path": "layer_2_intelligence/soft_authoritarianism",
        "package": "layer_2_intelligence.soft_authoritarianism",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CreditScoreControl", "SocialCreditSystem", "CancelCultureSystem"],
        "layer": 2,
        "description": "SAS: 3-domain soft authoritarianism (credit score, social credit, cancel culture) (M-320)",
    },
    "social_network": {
        "path": "layer_2_intelligence/social_network",
        "package": "layer_2_intelligence.social_network",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["SNAMetrics", "GraphMetrics", "NetworkFlowMetrics"],
        "layer": 2,
        "description": "SNI: SNA metrics, graph metrics, network flow (M-322)",
    },
    "intelligence_agencies": {
        "path": "layer_2_intelligence/intelligence_agencies",
        "package": "layer_2_intelligence.intelligence_agencies",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["EntityLogic_CIA", "EntityLogic_FBI", "EntityLogic_NSA"],
        "layer": 2,
        "description": "IAL: 10 intelligence agency entity logic systems (M-176 / M-318)",
    },
    "geopolitical_prediction": {
        "path": "layer_2_intelligence/geopolitical_prediction",
        "package": "layer_2_intelligence.geopolitical_prediction",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["GeopoliticalPredictionEngine", "create_gpe"],
        "layer": 2,
        "description": "GPE: MDP/POMDP/Bayesian foreign policy prediction for 15 countries + BRICS + EU (M-182)",
    },
    # ── Layer 3: Agent Infrastructure ─────────────────────────────────────
    "agents": {
        "path": "layer_3_agents",
        "package": None,
        "layer_dir": "layer_3_agents",
        "entry_classes": [],
        "layer": 3,
        "description": "158 agent specs across 36 categories",
        "spec_only": True,  # MD specs, not importable Python
    },
    # ── Layer 4: Core AI OS ───────────────────────────────────────────────
    "mayskull_core": {
        "path": "layer_4_core",
        "package": "mayskull",
        "layer_dir": "layer_4_core",
        "entry_classes": ["SystemContext"],
        "layer": 4,
        "description": "33-module AI operating system",
    },
    # ── Layer 5: Platforms ────────────────────────────────────────────────
    "codesk_ide": {
        "path": "layer_5_platforms/codesk_ide",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "AI-native VS Code alternative (CodeSkull IDE)",
        "spec_only": True,
    },
    "frameworks": {
        "path": "layer_5_platforms/frameworks",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "Enterprise framework suite",
        "spec_only": True,
    },
    "gamedev_studio": {
        "path": "layer_5_platforms/gamedev_studio",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "Multi-engine game development studio",
        "spec_only": True,
    },
    "audio_music": {
        "path": "layer_5_platforms/audio_music",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "ML audio processing toolkit",
        "spec_only": True,
    },
    # ── Layer 6: Domain Applications ──────────────────────────────────────
    "culinary_ai": {
        "path": "layer_6_domains/culinary_ai",
        "package": "culinary_ai",
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "Culinary intelligence platform",
    },
    "memoir_engine": {
        "path": "layer_6_domains/memoir_engine",
        "package": "memoir_engine",
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "Autobiographical tone system",
    },
    "failsafe_system": {
        "path": "layer_6_domains/failsafe_system",
        "package": "failsafe_system",
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "JSON self-healing modules",
    },
    "system_scaffold": {
        "path": "layer_6_domains/system_scaffold",
        "package": None,
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "System architecture generator",
        "spec_only": True,
    },
    "design_suite": {
        "path": "layer_6_domains/design_suite",
        "package": None,
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "Typography + visual design intelligence",
        "spec_only": True,
    },
    # ── Layer 0 Extension: Self-Reference ─────────────────────────────────
    "godel_self_reference": {
        "path": "layer_0_thinking/godel_self_reference",
        "package": "godel_self_reference",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["StrangeLoopEngine", "GodelFrameEngine"],
        "layer": 0,
        "description": "Strange loops, Gödel incompleteness, narrative quantum states",
        "spec_only": True,
    },
    # ── Layer 1 Extensions: Reasoning Engines ─────────────────────────────
    "neuro_symbolic": {
        "path": "layer_1_engines/neuro_symbolic",
        "package": "neuro_symbolic",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["NeuroSymbolicEngine"],
        "layer": 1,
        "description": "Hybrid neural + formal logic reasoning",
        "spec_only": True,
    },
    "reasoning_strategies": {
        "path": "layer_1_engines/reasoning_strategies",
        "package": "reasoning_strategies",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["StrategyOrchestrator"],
        "layer": 1,
        "description": "7 meta-reasoning strategies (CoT, ToT, self-consistency, reflection, etc.)",
        "spec_only": True,
    },
    "bayesian_inference_engine": {
        "path": "layer_1_engines/bayesian_inference",
        "package": "bayesian_inference",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["BayesianInferenceEngine"],
        "layer": 1,
        "description": "Full probabilistic engine: conjugate priors, MCMC, variational inference",
        "spec_only": True,
    },
    "causal_reasoning_engine": {
        "path": "layer_1_engines/causal_reasoning",
        "package": "causal_reasoning",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["CausalReasoningEngine"],
        "layer": 1,
        "description": "Pearl's causal framework: DAGs, do-calculus, counterfactuals",
        "spec_only": True,
    },
    "game_theory_engine": {
        "path": "layer_1_engines/game_theory",
        "package": "game_theory",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["GameTheoryEngine"],
        "layer": 1,
        "description": "Nash equilibrium, Shapley values, mechanism design, evolutionary dynamics",
        "spec_only": True,
    },
    "pure_math_suite": {
        "path": "layer_1_engines/pure_math",
        "package": "pure_math",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["MathematicsEngine"],
        "layer": 1,
        "description": "27+ math domains: topology, category theory, HoTT, measure theory",
        "spec_only": True,
    },
    "failure_first_contracts": {
        "path": "layer_1_engines/failure_first",
        "package": "failure_first",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["FailureContractEngine"],
        "layer": 1,
        "description": "Formal failure contracts with probability/impact, multi-signal detection",
        "spec_only": True,
    },
    # ── Layer 2 Extensions: Intelligence ──────────────────────────────────
    "narrative_physics": {
        "path": "layer_2_intelligence/narrative_physics",
        "package": "narrative_physics",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativePhysicsEngine"],
        "layer": 2,
        "description": "7 engines: narrative thermodynamics, cosmology, gravity wells, phase states",
        "spec_only": True,
    },
    "volition_engine": {
        "path": "layer_2_intelligence/volition_engine",
        "package": "volition_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["VolitionEngine"],
        "layer": 2,
        "description": "9-drive model: survival, ambition, identity, shadow, volition vectors",
        "spec_only": True,
    },
    "civilizational_modeling": {
        "path": "layer_2_intelligence/civilizational_modeling",
        "package": "civilizational_modeling",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CivilizationalEngine"],
        "layer": 2,
        "description": "Epochal dynamics, macro causal webs, civilizational drift, cultural entropy",
        "spec_only": True,
    },
    # ── Layer 4 Extensions: Evidence ──────────────────────────────────────
    "evidence_fabric": {
        "path": "layer_4_evidence/evidence_fabric",
        "package": "evidence_fabric",
        "layer_dir": "layer_4_evidence",
        "entry_classes": ["EvidenceFabric"],
        "layer": 4,
        "description": "Entity/event/timeline/contradiction/bias forensic synthesis",
        "spec_only": True,
    },
    "multimodal_router": {
        "path": "layer_4_evidence/multimodal_router",
        "package": "multimodal_router",
        "layer_dir": "layer_4_evidence",
        "entry_classes": ["MultimodalRouter"],
        "layer": 4,
        "description": "Auto-detect + route text/image/audio/video/PDF/URL to specialized pipelines",
        "spec_only": True,
    },
    # ── Layer 5 Extensions: Platforms ─────────────────────────────────────
    "lobegraph_visual": {
        "path": "layer_5_platforms/lobegraph",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "ReactFlow + D3 visual compute canvas (13 node types)",
        "spec_only": True,
    },
    "vscode_mode": {
        "path": "layer_5_platforms/vscode_mode",
        "package": "vscode_mode",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["VSCodePipeline"],
        "layer": 5,
        "description": "6-agent coding copilot with human-in-the-loop",
        "spec_only": True,
    },
    # ── Layer 6 Extension: Education ──────────────────────────────────────
    "llm_education": {
        "path": "layer_6_domains/llm_education",
        "package": "llm_education",
        "layer_dir": "layer_6_domains",
        "entry_classes": ["EducationalSuite"],
        "layer": 6,
        "description": "Learn LLMs from scratch: BPE, attention, GPT, LoRA, KV-cache, MoE",
        "spec_only": True,
    },
    # ── Layer 7 Extensions: Telemetry ─────────────────────────────────────
    "telemetry_standard": {
        "path": "layer_7_telemetry/telemetry_standard",
        "package": "telemetry_standard",
        "layer_dir": "layer_7_telemetry",
        "entry_classes": ["TelemetryEmitter"],
        "layer": 7,
        "description": "50+ event types, decision path tracking, multi-backend (STS-001)",
        "spec_only": True,
    },
    "living_docs": {
        "path": "layer_7_telemetry/living_docs",
        "package": "living_docs",
        "layer_dir": "layer_7_telemetry",
        "entry_classes": ["LivingDocsEngine"],
        "layer": 7,
        "description": "Auto-generated docs from schemas/logs/ADRs with live sync",
        "spec_only": True,
    },
    # ── Layer 8: Governance ───────────────────────────────────────────────
    "ai_governance_core": {
        "path": "layer_8_governance/ai_governance_core",
        "package": "ai_governance_core",
        "layer_dir": "layer_8_governance",
        "entry_classes": ["GovernanceEngine"],
        "layer": 8,
        "description": "8 engines: legal, compliance, policy, ethics, audit, oversight",
    },
    "agent_civilization": {
        "path": "layer_8_governance/agent_civilization",
        "package": "agent_civilization",
        "layer_dir": "layer_8_governance",
        "entry_classes": ["CivilizationEngine"],
        "layer": 8,
        "description": "9 engines, 27 roles: conflict arbitration, consensus, trust scoring",
    },
    # ── Layer 9: Federation ───────────────────────────────────────────────
    "distributed_intelligence": {
        "path": "layer_9_federation/distributed_intelligence",
        "package": "distributed_intelligence",
        "layer_dir": "layer_9_federation",
        "entry_classes": ["DistributedNetwork"],
        "layer": 9,
        "description": "Cognitive mesh: Byzantine consensus, DHT, trust federation",
    },
    "identity_sovereignty": {
        "path": "layer_9_federation/identity_sovereignty",
        "package": "identity_sovereignty",
        "layer_dir": "layer_9_federation",
        "entry_classes": ["IdentityPlatform"],
        "layer": 9,
        "description": "Cryptographic self-sovereign identity for agents",
    },
    # ── Layer 10: Determinism ─────────────────────────────────────────────
    "deterministic_core": {
        "path": "layer_10_determinism/deterministic_core",
        "package": "deterministic_core",
        "layer_dir": "layer_10_determinism",
        "entry_classes": ["DeterministicEngine"],
        "layer": 10,
        "description": "State machines, execution snapshots, Merkle fingerprints, replay, rollback",
    },
    # ── Layer 11: Evolution ───────────────────────────────────────────────
    "self_evolution_core": {
        "path": "layer_11_evolution/self_evolution_core",
        "package": "self_evolution_core",
        "layer_dir": "layer_11_evolution",
        "entry_classes": ["EvolutionEngine"],
        "layer": 11,
        "description": "9-phase bounded self-improvement with governance gates",
    },
    "self_critique_learning": {
        "path": "layer_11_evolution/self_critique_learning",
        "package": "self_critique_learning",
        "layer_dir": "layer_11_evolution",
        "entry_classes": ["SCLLEngine"],
        "layer": 11,
        "description": "Confidence calibration, 8+ error categories, staged approval, drift detection",
    },
    "meta_learning": {
        "path": "layer_11_evolution/meta_learning",
        "package": "meta_learning",
        "layer_dir": "layer_11_evolution",
        "entry_classes": ["MetaLearningEngine"],
        "layer": 11,
        "description": "MAML, few-shot, transfer learning, knowledge distillation, curriculum",
    },
    # ── Layer 12: Economics ───────────────────────────────────────────────
    "economics_core": {
        "path": "layer_12_economics/economics_core",
        "package": "economics_core",
        "layer_dir": "layer_12_economics",
        "entry_classes": ["EconomicsEngine"],
        "layer": 12,
        "description": "Cost/ROI/pricing engines, token economics, budget allocation",
    },
    # ── Layer 13: Validation ──────────────────────────────────────────────
    "intelligence_testbed": {
        "path": "layer_13_validation/intelligence_testbed",
        "package": "intelligence_testbed",
        "layer_dir": "layer_13_validation",
        "entry_classes": ["IntelligenceTestbed"],
        "layer": 13,
        "description": "CI/CD for Cognition: 16 test categories, trust engine, dashboards",
    },
    "meta_framework": {
        "path": "layer_13_validation/meta_framework",
        "package": "meta_framework",
        "layer_dir": "layer_13_validation",
        "entry_classes": ["ReadinessAuditor"],
        "layer": 13,
        "description": "4-dimension readiness audit: architecture, failure, extendability, risk",
    },
    "confidence_calibration": {
        "path": "layer_13_validation/confidence_calibration",
        "package": "confidence_calibration",
        "layer_dir": "layer_13_validation",
        "entry_classes": ["CalibrationEngine"],
        "layer": 13,
        "description": "Temperature/Platt/isotonic scaling, abstention logic, time-decay",
    },
    # ── Layer 7 Extension: Agent Cognition (omnicopilot) ─────────────────
    "role_reasoning_engine": {
        "path": "layer_7_agent_cognition/role_reasoning",
        "package": "role_reasoning",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["RoleReasoningEngine", "RoleProfile", "RoleHypothesis"],
        "layer": 7,
        "description": "Infer actor roles from evidence, behavioral patterns, organizational position",
        "spec_only": True,
    },
    "intention_motivation_engine": {
        "path": "layer_7_agent_cognition/intention_motivation",
        "package": "intention_motivation",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["IntentionMotivationEngine", "IntentSignal", "MotivationProfile", "DriveVector"],
        "layer": 7,
        "description": "Extract intent signals, motivation profiles, hidden incentive mapping",
        "spec_only": True,
    },
    "deception_manipulation_engine": {
        "path": "layer_7_agent_cognition/deception_manipulation",
        "package": "deception_manipulation",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["DeceptionManipulationEngine", "DeceptionPattern", "ManipulationTactic"],
        "layer": 7,
        "description": "Detect deception patterns and manipulation tactics in actor behavior",
        "spec_only": True,
    },
    "agenda_influence_engine": {
        "path": "layer_7_agent_cognition/agenda_influence",
        "package": "agenda_influence",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["AgendaInfluenceEngine", "HiddenAgenda", "InfluenceNetwork", "PowerNode"],
        "layer": 7,
        "description": "Model hidden agendas, map influence networks, identify power nodes",
        "spec_only": True,
    },
    "multi_agent_dynamics_engine": {
        "path": "layer_7_agent_cognition/multi_agent_dynamics",
        "package": "multi_agent_dynamics",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["MultiAgentDynamicsEngine", "CoalitionModel", "InteractionMatrix"],
        "layer": 7,
        "description": "Simulate multi-actor interactions, coalition formation, defection dynamics",
        "spec_only": True,
    },
    "agent_interaction_protocols": {
        "path": "layer_7_agent_cognition/agent_interaction",
        "package": "agent_interaction",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["AgentInteractionEngine", "InteractionProtocol", "NegotiationState"],
        "layer": 7,
        "description": "Agent-to-agent communication, negotiation, trust establishment",
        "spec_only": True,
    },
    "agent_entanglement_state": {
        "path": "layer_7_agent_cognition/agent_entanglement_state",
        "package": "agent_entanglement_state",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["AgentEntanglementState", "EntanglementPair", "CorrelationMatrix"],
        "layer": 7,
        "description": "Model correlated agent behaviors, detect coordination and collusion",
        "spec_only": True,
    },
    "agent_entanglement_engine": {
        "path": "layer_7_agent_cognition/agent_entanglement_engine",
        "package": "agent_entanglement_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["AgentEntanglementEngine", "EntanglementField", "DecayModel", "CausalLink"],
        "layer": 7,
        "description": "Full entanglement lifecycle: detection → strength → decay → causal attribution",
        "spec_only": True,
    },
    "identity_reconstitution_engine": {
        "path": "layer_7_agent_cognition/identity_reconstitution",
        "package": "identity_reconstitution",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["IdentityReconstitutionEngine", "IdentityFragment", "ReconstitutedIdentity"],
        "layer": 7,
        "description": "Reconstruct agent identity from fragments: aliases, fingerprints, patterns",
        "spec_only": True,
    },
    "motivational_continuity_engine": {
        "path": "layer_7_agent_cognition/motivational_continuity",
        "package": "motivational_continuity",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["MotivationalContinuityEngine", "MotivationTimeline", "DriftDetector"],
        "layer": 7,
        "description": "Track motivation stability over time, detect drift inflection points",
        "spec_only": True,
    },
    # Layer 14 Capstone: Omnicopilot Orchestration (M-070..078)
    "intent_extraction_volition_engine": {
        "path": "layer_14_capstone/intent_extraction_volition",
        "package": "intent_extraction_volition_engine",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["IntentExtractionVolitionEngineKernel", "VolitionVector", "IntentProfile",
                          "HiddenIncentive", "IncentiveLandscape", "LongRangeVolitionArc",
                          "VolitionConflict", "GroupIntent", "CulturalIntent"],
        "layer": 14,
        "description": "System-level volition — hidden incentive landscapes, long-range volition arcs, group intent",
        "spec_only": True,
    },
    "action_realization_engine": {
        "path": "layer_14_capstone/action_realization",
        "package": "action_realization_engine",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["ActionRealizationEngineKernel", "ActionVector", "ActionProbabilityDistribution",
                          "ConstraintSpace", "OpportunityWindow", "ActionCascade", "StrategicAction"],
        "layer": 14,
        "description": "Translate intent → concrete actions with probability distributions and cascade modeling",
        "spec_only": True,
    },
    "outcome_evaluation_engine": {
        "path": "layer_14_capstone/outcome_evaluation",
        "package": "outcome_evaluation_engine",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["OutcomeEvaluationEngineKernel", "OutcomeVector", "ConsequenceMapping",
                          "CollapseRiskEstimate", "DominantFuture", "OptimalAction",
                          "EthicalOutcomeAlignment", "MultiAgentOutcome"],
        "layer": 14,
        "description": "Multi-horizon outcome evaluation — collapse risk, ethical alignment, dominant futures",
        "spec_only": True,
    },
    "integrated_decision_orchestration_engine": {
        "path": "layer_14_capstone/integrated_decision_orchestration",
        "package": "integrated_decision_orchestration_engine",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["IntegratedDecisionOrchestrationEngineKernel", "GlobalDecisionSchema",
                          "UnifiedCognitiveStack", "LayerWeights", "FrictionAlignmentMap",
                          "ActionCandidate", "HarmonizedOutcome", "InterventionDesign"],
        "layer": 14,
        "description": "Master decision orchestrator integrating all Veritaxis modules into optimal decisions",
        "spec_only": True,
    },
    "narrative_genesis_engine": {
        "path": "layer_14_capstone/narrative_genesis",
        "package": "narrative_genesis_engine",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["NarrativeGenesisEngineKernel", "NarrativeStateKernel", "EmergentCharacter",
                          "Conflict", "Faction", "NarrativeArc", "WorldState", "NarrativeGenesisOutput"],
        "layer": 14,
        "description": "Generate coherent narratives from system state with NPM physics and mythic structures",
        "spec_only": True,
    },
    "system_self_integration_layer": {
        "path": "layer_14_capstone/system_self_integration",
        "package": "system_self_integration_layer",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["SystemSelfIntegrationLayerKernel", "GlobalCognitiveMatrix", "Contradiction",
                          "FeedbackCircuit", "ResonanceField", "DriftReport", "SystemHealthIndex"],
        "layer": 14,
        "description": "Living tissue of unified cognition — global module health matrix, contradiction detection",
        "spec_only": True,
    },
    "omniscient_copilot_core": {
        "path": "layer_14_capstone/omniscient_copilot_core",
        "package": "omniscient_copilot_core",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["OmniscientCopilotCoreKernel", "PerceptionInput", "InterpretedIntent",
                          "ModuleInvocationPlan", "ReasoningTrace", "PredictionOutput",
                          "ActionPlan", "PersistentWorkingMemory"],
        "layer": 14,
        "description": "Master Cognition Loop (MCL) — apex orchestrator for the full Veritaxis query lifecycle",
        "spec_only": True,
    },
    "memory_knowledge_orchestration_layer": {
        "path": "layer_14_capstone/memory_knowledge_orchestration",
        "package": "memory_knowledge_orchestration_layer",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["MemoryKnowledgeOrchestrationLayer", "MemoryEntry", "RetrievalQuery",
                          "RetrievedMemoryBundle", "MemoryRouting", "DriftDetection", "MKOLOutput"],
        "layer": 14,
        "description": "5-type memory orchestration (SMEM/EMEM/DKM/PMEM/SCHEM) with truth-filtering",
        "spec_only": True,
    },
    "veritaxis_toolchain_orchestration_layer": {
        "path": "layer_14_capstone/toolchain_orchestration",
        "package": "veritaxis_toolchain_orchestration_layer",
        "layer_dir": "layer_14_capstone",
        "entry_classes": ["VTOLKernel", "ToolCapabilityGraph", "TaskPlanningEngine",
                          "AgentOrchestrationEngine", "SafetyAndOversightLayer",
                          "MultiToolRoutingEngine", "TaskPlan", "ToolCapability"],
        "layer": 14,
        "description": "The 'hands' of Veritaxis — tool registry, task decomposition, multi-agent coordination",
        "spec_only": True,
    },
    # Layer 2 Extension: Narrative Physics — Omnicopilot (M-079..102)
    "memory_provenance_engine": {
        "path": "layer_2_intelligence/narrative_physics/memory_provenance",
        "package": "memory_provenance_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["MemoryProvenanceEngine"],
        "layer": 2,
        "description": "Narrative lineage, source attribution, memory chain integrity. 503 LOC",
        "spec_only": True,
    },
    "narrative_drift_detector": {
        "path": "layer_2_intelligence/narrative_physics/drift_detection",
        "package": "narrative_drift_detector",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeDriftDetector"],
        "layer": 2,
        "description": "NH-NDD: 10 drift types — structural, semantic, intentional, behavioral, causal, timeline, etc.",
        "spec_only": True,
    },
    "node_pressure_calculus": {
        "path": "layer_2_intelligence/narrative_physics/node_pressure",
        "package": "node_pressure_calculus",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NodePressureCalculus"],
        "layer": 2,
        "description": "Narrative pressure at structural nodes, tension hotspots, pressure gradients. 866 LOC",
        "spec_only": True,
    },
    "narrative_tension_framework": {
        "path": "layer_2_intelligence/narrative_physics/tension_framework",
        "package": "narrative_tension_framework",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeTensionFramework"],
        "layer": 2,
        "description": "Tension coefficients, release thresholds, escalation curves, multi-actor tension fields. 568 LOC",
        "spec_only": True,
    },
    "entropic_horizon_probe": {
        "path": "layer_2_intelligence/narrative_physics/entropy",
        "package": "entropic_horizon_probe",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["EntropicHorizonProbe"],
        "layer": 2,
        "description": "Narrative entropy near collapse horizons, phase transitions, irreversible loss thresholds. 724 LOC",
        "spec_only": True,
    },
    "phase_space_analyzer": {
        "path": "layer_2_intelligence/narrative_physics/phase_space",
        "package": "phase_space_analyzer",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["PhaseSpaceAnalyzer"],
        "layer": 2,
        "description": "Attractor basins, bifurcation points, limit cycles, chaotic regimes in narrative space. 606 LOC",
        "spec_only": True,
    },
    "narrative_physics_kernel": {
        "path": "layer_2_intelligence/narrative_physics/kernel",
        "package": "narrative_physics_kernel",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativePhysicsKernel"],
        "layer": 2,
        "description": "Core kernel: force laws, conservation principles, field equations, dynamic constraints. 556 LOC",
        "spec_only": True,
    },
    "narrative_inertia_energy_laws": {
        "path": "layer_2_intelligence/narrative_physics/inertia_energy",
        "package": "narrative_inertia_energy_laws",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeInertiaEnergyLaws"],
        "layer": 2,
        "description": "Three laws: energy conservation, inertia (momentum), action-reaction force pairs. 569 LOC",
        "spec_only": True,
    },
    "catastrophe_mesh_engine": {
        "path": "layer_2_intelligence/narrative_physics/catastrophe",
        "package": "catastrophe_mesh_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CatastropheMeshEngine"],
        "layer": 2,
        "description": "8 catastrophe types: fold, cusp, swallowtail, butterfly, umbilics. Tipping point detection. 565 LOC",
        "spec_only": True,
    },
    "multi_basin_narrative_geometry": {
        "path": "layer_2_intelligence/narrative_physics/multi_basin",
        "package": "multi_basin_narrative_geometry",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["MultiBrainNarrativeGeometry"],
        "layer": 2,
        "description": "Multi-basin energy landscape, stable attractors, inter-basin transitions. 497 LOC",
        "spec_only": True,
    },
    "strange_loop_engine": {
        "path": "layer_0_thinking/godel_loops/strange_loop",
        "package": "strange_loop_engine",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["StrangeLoopEngine"],
        "layer": 0,
        "description": "Hofstadter strange loops, level-crossing feedback, tangled hierarchies. 548 LOC",
        "spec_only": True,
    },
    "narrative_godelframe_engine": {
        "path": "layer_0_thinking/godel_loops/godelframe",
        "package": "narrative_godelframe_engine",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["NarrativeGodelframeEngine"],
        "layer": 0,
        "description": "Gödel incompleteness → narrative axioms, unprovability detection, formal boundary modeling. 561 LOC",
        "spec_only": True,
    },
    "narrative_quantum_state_engine": {
        "path": "layer_2_intelligence/narrative_physics/quantum_state",
        "package": "narrative_quantum_state_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeQuantumStateEngine"],
        "layer": 2,
        "description": "Quantum-inspired: superposition of interpretations, entangled threads, collapse on observation. 920 LOC",
        "spec_only": True,
    },
    "narrative_thermodynamic_engine": {
        "path": "layer_2_intelligence/narrative_physics/thermodynamics",
        "package": "narrative_thermodynamic_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeThermodynamicEngine"],
        "layer": 2,
        "description": "Macro thermodynamics: temperature, entropy, free energy, phase transitions. 713 LOC",
        "spec_only": True,
    },
    "narrative_cosmology_engine": {
        "path": "layer_2_intelligence/narrative_physics/cosmology",
        "package": "narrative_cosmology_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeCosmologyEngine"],
        "layer": 2,
        "description": "Universe-level narrative: big bang detection, expansion dynamics, cosmic horizon. 706 LOC",
        "spec_only": True,
    },
    "narrative_inflation_theory_engine": {
        "path": "layer_2_intelligence/narrative_physics/inflation",
        "package": "narrative_inflation_theory_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeInflationTheoryEngine"],
        "layer": 2,
        "description": "Inflation field generation, rapid expansion phases, slow-roll parameters. 883 LOC",
        "spec_only": True,
    },
    "narrative_gravity_wells_engine": {
        "path": "layer_2_intelligence/narrative_physics/gravity",
        "package": "narrative_gravity_wells_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeGravityWellsEngine"],
        "layer": 2,
        "description": "Meaning mass, gravitational lensing, orbital dynamics, Schwarzschild collapse. 911 LOC",
        "spec_only": True,
    },
    "dark_narrative_matter_engine": {
        "path": "layer_2_intelligence/narrative_physics/dark_matter",
        "package": "dark_narrative_matter_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["DarkNarrativeMatterEngine"],
        "layer": 2,
        "description": "Trauma Density Field, latent ideological mass, hidden cultural memory. 1,205 LOC",
        "spec_only": True,
    },
    "epochal_dynamics_engine": {
        "path": "layer_2_intelligence/civilizational/epochal",
        "package": "epochal_dynamics_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["EpochalDynamicsEngine"],
        "layer": 2,
        "description": "Epoch detection, civilizational momentum, historical phase classification. 1,004 LOC",
        "spec_only": True,
    },
    "macro_causal_webs": {
        "path": "layer_2_intelligence/civilizational/causal_webs",
        "package": "macro_causal_webs",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["MacroCausalWebs"],
        "layer": 2,
        "description": "Large-scale causal networks, delay structures, feedback amplification, leverage points. 684 LOC",
        "spec_only": True,
    },
    "civilizational_drift_model": {
        "path": "layer_2_intelligence/civilizational/drift",
        "package": "civilizational_drift_model",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CivilizationalDriftModel"],
        "layer": 2,
        "description": "Drift vectors, cultural inertia quantification, multi-century trajectory extrapolation. 817 LOC",
        "spec_only": True,
    },
    "cultural_entropy_decay_rate": {
        "path": "layer_2_intelligence/civilizational/entropy",
        "package": "cultural_entropy_decay_rate",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CulturalEntropyDecayRate"],
        "layer": 2,
        "description": "Cultural half-life, institutional entropy rates, civilizational heat death proximity. 1,078 LOC",
        "spec_only": True,
    },
    "heat_death_rebirth_engine": {
        "path": "layer_2_intelligence/civilizational/heat_death",
        "package": "heat_death_rebirth_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["HeatDeathRebirthEngine"],
        "layer": 2,
        "description": "Max entropy detection, rebirth trigger conditions, phoenix dynamics. 735 LOC",
        "spec_only": True,
    },
    "macro_equilibria_engine": {
        "path": "layer_2_intelligence/civilizational/equilibria",
        "package": "macro_equilibria_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["MacroEquilibriaEngine"],
        "layer": 2,
        "description": "Nash equilibria at civilizational scale, stability basins, systemic resilience. 915 LOC",
        "spec_only": True,
    },
    # Layer 3 Extension: Cognitive Mechanics — Omnicopilot (M-103..122)
    "implementation_layer_overview": {
        "path": "layer_7_agent_cognition/implementation",
        "package": "implementation_layer_overview",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["ImplementationLayerOverview"],
        "layer": 7,
        "description": "Module registry, dependency tracking, runtime wiring. 567 LOC",
        "spec_only": True,
    },
    "multimodal_adapter_integration_engine": {
        "path": "layer_7_agent_cognition/multimodal_adapter",
        "package": "multimodal_adapter_integration_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["MultimodalAdapterIntegrationEngine"],
        "layer": 7,
        "description": "Lobe → Veritaxis tensor bridge, modality fusion (image/audio/video/structured). 543 LOC",
        "spec_only": True,
    },
    "embedding_normalization_engine": {
        "path": "layer_2_intelligence/embedding",
        "package": "embedding_normalization_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["EmbeddingNormalizationEngine"],
        "layer": 2,
        "description": "Cross-model embedding alignment, semantic distance calibration, drift correction. 491 LOC",
        "spec_only": True,
    },
    "identity_extraction_agent_model": {
        "path": "layer_7_agent_cognition/identity_extraction",
        "package": "identity_extraction_agent_model",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["IdentityExtractionAgentModel"],
        "layer": 7,
        "description": "Agent persona reconstruction, identity signature, continuity tracking. 497 LOC",
        "spec_only": True,
    },
    "narrative_pressure_kernel_ii": {
        "path": "layer_2_intelligence/narrative_mechanics/pressure_kernel_ii",
        "package": "narrative_pressure_kernel_ii",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativePressureKernelII"],
        "layer": 2,
        "description": "Pressure wave propagation, hotspot localization, release valve detection. 856 LOC",
        "spec_only": True,
    },
    "narrative_tension_field_ii": {
        "path": "layer_2_intelligence/narrative_mechanics/tension_field_ii",
        "package": "narrative_tension_field_ii",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeTensionFieldII"],
        "layer": 2,
        "description": "Multi-actor tension matrices, resolution trajectories, field coupling. 871 LOC",
        "spec_only": True,
    },
    "collapse_mechanics_engine_ii": {
        "path": "layer_2_intelligence/narrative_mechanics/collapse_ii",
        "package": "collapse_mechanics_engine_ii",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CollapseMechanicsEngineII"],
        "layer": 2,
        "description": "Pre-collapse signatures, cascade failure propagation, recovery trajectories. 675 LOC",
        "spec_only": True,
    },
    "phase_shift_architecture_ii": {
        "path": "layer_2_intelligence/narrative_mechanics/phase_shift_ii",
        "package": "phase_shift_architecture_ii",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["PhaseShiftArchitectureII"],
        "layer": 2,
        "description": "Phase boundary mapping, symmetry breaking detection, transition pathway optimization. 492 LOC",
        "spec_only": True,
    },
    "equilibrium_navigation_system": {
        "path": "layer_2_intelligence/narrative_mechanics/equilibrium",
        "package": "equilibrium_navigation_system",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["EquilibriumNavigationSystem"],
        "layer": 2,
        "description": "Multi-agent equilibria, Lyapunov stability, basins of attraction, perturbation recovery. 684 LOC",
        "spec_only": True,
    },
    "narrative_drift_engine": {
        "path": "layer_2_intelligence/narrative_mechanics/drift_engine",
        "package": "narrative_drift_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["NarrativeDriftEngine"],
        "layer": 2,
        "description": "Drift vector computation, semantic drift classification, temporal drift rates. 595 LOC",
        "spec_only": True,
    },
    "emotional_state_engine": {
        "path": "layer_7_agent_cognition/emotional_state",
        "package": "emotional_state_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["EmotionalStateEngine"],
        "layer": 7,
        "description": "Affect detection, emotional contagion, valence/arousal mapping, decision influence. 633 LOC",
        "spec_only": True,
    },
    "collective_behavior_engine": {
        "path": "layer_7_agent_cognition/collective_behavior",
        "package": "collective_behavior_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["CollectiveBehaviorEngine"],
        "layer": 7,
        "description": "Swarm dynamics, consensus formation, cascade effects, collective intelligence emergence. 836 LOC",
        "spec_only": True,
    },
    "cultural_evolution_engine": {
        "path": "layer_2_intelligence/cultural_evolution",
        "package": "cultural_evolution_engine",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["CulturalEvolutionEngine"],
        "layer": 2,
        "description": "Memetic selection, cultural fitness landscapes, trait transmission fidelity. 927 LOC",
        "spec_only": True,
    },
    "meaning_transmission_engine": {
        "path": "layer_7_agent_cognition/meaning_transmission",
        "package": "meaning_transmission_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["MeaningTransmissionEngine"],
        "layer": 7,
        "description": "Semantic fidelity loss, semiotic drift, cross-cultural meaning preservation. 1168 LOC",
        "spec_only": True,
    },
    "multi_agent_cognition_engine": {
        "path": "layer_7_agent_cognition/multi_agent",
        "package": "multi_agent_cognition_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["MultiAgentCognitionEngine"],
        "layer": 7,
        "description": "Theory of mind, recursive belief modeling, joint attention, coordination protocols. 957 LOC",
        "spec_only": True,
    },
    "cross_scale_inference_engine": {
        "path": "layer_13_validation/cross_scale",
        "package": "cross_scale_inference_engine",
        "layer_dir": "layer_13_validation",
        "entry_classes": ["CrossScaleInferenceEngine"],
        "layer": 13,
        "description": "Micro/meso/macro bridges, scale-invariant patterns, emergent property detection. 811 LOC",
        "spec_only": True,
    },
    "reflexive_meta_logic_engine": {
        "path": "layer_0_thinking/meta_logic",
        "package": "reflexive_meta_logic_engine",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["ReflexiveMetaLogicEngine"],
        "layer": 0,
        "description": "Higher-order logic, reflexive self-evaluation, Gödel-aware inference chains. 830 LOC",
        "spec_only": True,
    },
    "adaptive_learning_fabric": {
        "path": "layer_7_agent_cognition/adaptive_learning",
        "package": "adaptive_learning_fabric",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["AdaptiveLearningFabric"],
        "layer": 7,
        "description": "ABS updates, experience-driven parameter tuning, online model refinement. 749 LOC",
        "spec_only": True,
    },
    "temporal_logic_continuum": {
        "path": "layer_13_validation/temporal_logic",
        "package": "temporal_logic_continuum",
        "layer_dir": "layer_13_validation",
        "entry_classes": ["TemporalLogicContinuum"],
        "layer": 13,
        "description": "CTL/LTL evaluation, timeline consistency, temporal constraint propagation. 825 LOC",
        "spec_only": True,
    },
    "evidence_validation_engine": {
        "path": "layer_4_evidence/validation",
        "package": "evidence_validation_engine",
        "layer_dir": "layer_4_evidence",
        "entry_classes": ["EvidenceValidationEngine"],
        "layer": 4,
        "description": "Source credibility scoring, cross-source corroboration, evidence chain integrity. 804 LOC",
        "spec_only": True,
    },
    # ── S-Tier Enhanced Engines — Omnicopilot (M-123..143) ──────────────────
    "aee_stier": {
        "path": "stier/aee_stier",
        "package": "aee_stier",
        "layer_dir": "stier",
        "entry_classes": ["AEEStier"],
        "layer": 7,
        "enhances": "agent_entanglement_engine",
        "description": "S-Tier: 7 quantum entanglement algorithms for agent state pairing. 392 LOC",
        "spec_only": True,
        "stier": True,
    },
    "alf_stier": {
        "path": "stier/alf_stier",
        "package": "alf_stier",
        "layer_dir": "stier",
        "entry_classes": ["ALFStier"],
        "layer": 7,
        "enhances": "adaptive_learning_framework",
        "description": "S-Tier: MAML, continual learning, Bayesian belief update acceleration. 595 LOC",
        "spec_only": True,
        "stier": True,
    },
    "causality_stier": {
        "path": "stier/causality_stier",
        "package": "causality_stier",
        "layer_dir": "stier",
        "entry_classes": ["CausalityStier"],
        "layer": 1,
        "enhances": "causal_inference_engine",
        "description": "S-Tier: do-calculus, counterfactual DAG, Granger causality extensions. 648 LOC",
        "spec_only": True,
        "stier": True,
    },
    "cne_stier": {
        "path": "stier/cne_stier",
        "package": "cne_stier",
        "layer_dir": "stier",
        "entry_classes": ["CNEStier"],
        "layer": 2,
        "enhances": "canonical_narrative_encoder",
        "description": "S-Tier: transformer narrative encoding, LDA canonical forms, graph NN. 651 LOC",
        "spec_only": True,
        "stier": True,
    },
    "csie_stier": {
        "path": "stier/csie_stier",
        "package": "csie_stier",
        "layer_dir": "stier",
        "entry_classes": ["CSIEStier"],
        "layer": 13,
        "enhances": "cross_scale_inference_engine",
        "description": "S-Tier: renormalization group flow, fractal scaling, multi-scale Bayesian. 792 LOC",
        "spec_only": True,
        "stier": True,
    },
    "doe_stier": {
        "path": "stier/doe_stier",
        "package": "doe_stier",
        "layer_dir": "stier",
        "entry_classes": ["DOEStier"],
        "layer": 1,
        "enhances": "decision_operating_system",
        "description": "S-Tier: MCMC decision sampling, Thompson sampling, Dirichlet priors. 660 LOC",
        "spec_only": True,
        "stier": True,
    },
    "drift_stier": {
        "path": "stier/drift_stier",
        "package": "drift_stier",
        "layer_dir": "stier",
        "entry_classes": ["DriftStier"],
        "layer": 2,
        "enhances": "narrative_drift_tracker",
        "description": "S-Tier: LSTM drift forecasting, spectral analysis, change-point detection. 780 LOC",
        "spec_only": True,
        "stier": True,
    },
    "ens_stier": {
        "path": "stier/ens_stier",
        "package": "ens_stier",
        "layer_dir": "stier",
        "entry_classes": ["ENSStier"],
        "layer": 2,
        "enhances": "equilibrium_narrative_solver",
        "description": "S-Tier: multi-view Nash equilibria, Lyapunov exponent ensemble estimation. 614 LOC",
        "spec_only": True,
        "stier": True,
    },
    "eve_stier": {
        "path": "stier/eve_stier",
        "package": "eve_stier",
        "layer_dir": "stier",
        "entry_classes": ["EVEStier"],
        "layer": 4,
        "enhances": "evidence_validation_engine",
        "description": "S-Tier: adversarial evidence testing, Dempster-Shafer, credibility networks. 671 LOC",
        "spec_only": True,
        "stier": True,
    },
    "kg_stier": {
        "path": "stier/kg_stier",
        "package": "kg_stier",
        "layer_dir": "stier",
        "entry_classes": ["KGStier"],
        "layer": 1,
        "enhances": "knowledge_graph_engine",
        "description": "S-Tier: Louvain community detection, GCN reasoning, link prediction. 642 LOC",
        "spec_only": True,
        "stier": True,
    },
    "mace_stier": {
        "path": "stier/mace_stier",
        "package": "mace_stier",
        "layer_dir": "stier",
        "entry_classes": ["MACEStier"],
        "layer": 7,
        "enhances": "multi_agent_coordination_engine",
        "description": "S-Tier: k-order epistemic modeling, Markov game equilibria, BDI extensions. 768 LOC",
        "spec_only": True,
        "stier": True,
    },
    "mbng_stier": {
        "path": "stier/mbng_stier",
        "package": "mbng_stier",
        "layer_dir": "stier",
        "entry_classes": ["MBNGStier"],
        "layer": 2,
        "enhances": "morphological_basin_narrative_geometry",
        "description": "S-Tier: Riemannian basin curvature, geodesic trajectories, Morse theory. 336 LOC",
        "spec_only": True,
        "stier": True,
    },
    "mee_stier": {
        "path": "stier/mee_stier",
        "package": "mee_stier",
        "layer_dir": "stier",
        "entry_classes": ["MEEStier"],
        "layer": 2,
        "enhances": "meta_entropy_engine",
        "description": "S-Tier: partition functions, free energy landscape, epoch phase transitions. 324 LOC",
        "spec_only": True,
        "stier": True,
    },
    "mvnre_stier": {
        "path": "stier/mvnre_stier",
        "package": "mvnre_stier",
        "layer_dir": "stier",
        "entry_classes": ["MVNREStier"],
        "layer": 2,
        "enhances": "multi_viewpoint_narrative_rendering_engine",
        "description": "S-Tier: contrastive narrative viewpoint, cross-modal diffusion rendering. 649 LOC",
        "spec_only": True,
        "stier": True,
    },
    "narrative_tension_stier": {
        "path": "stier/narrative_tension_stier",
        "package": "narrative_tension_stier",
        "layer_dir": "stier",
        "entry_classes": ["NarrativeTensionStier"],
        "layer": 2,
        "enhances": "narrative_tension_field",
        "description": "S-Tier: PDE tension dynamics, topological knot detection, cascade simulation. 857 LOC",
        "spec_only": True,
        "stier": True,
    },
    "nce_stier": {
        "path": "stier/nce_stier",
        "package": "nce_stier",
        "layer_dir": "stier",
        "entry_classes": ["NCEStier"],
        "layer": 2,
        "enhances": "narrative_cosmology_engine",
        "description": "S-Tier: Friedmann analogues, dark energy equations, inflationary branching. 282 LOC",
        "spec_only": True,
        "stier": True,
    },
    "nqse_stier": {
        "path": "stier/nqse_stier",
        "package": "nqse_stier",
        "layer_dir": "stier",
        "entry_classes": ["NQSEStier"],
        "layer": 2,
        "enhances": "narrative_quantum_superposition_engine",
        "description": "S-Tier: density matrix narrative, quantum error correction, quantum walks. 413 LOC",
        "spec_only": True,
        "stier": True,
    },
    "nte_stier": {
        "path": "stier/nte_stier",
        "package": "nte_stier",
        "layer_dir": "stier",
        "entry_classes": ["NTEStier"],
        "layer": 2,
        "enhances": "narrative_thermodynamic_engine",
        "description": "S-Tier: Boltzmann entropy, Ising model, fluctuation theorems, non-equilibrium. 577 LOC",
        "spec_only": True,
        "stier": True,
    },
    "rmle_stier": {
        "path": "stier/rmle_stier",
        "package": "rmle_stier",
        "layer_dir": "stier",
        "entry_classes": ["RMLEStier"],
        "layer": 0,
        "enhances": "reflexive_meta_logic_engine",
        "description": "S-Tier: paraconsistent logic, intuitionistic types, fixed-point logic. 784 LOC",
        "spec_only": True,
        "stier": True,
    },
    "rre_stier": {
        "path": "stier/rre_stier",
        "package": "rre_stier",
        "layer_dir": "stier",
        "entry_classes": ["RREStier"],
        "layer": 7,
        "enhances": "role_resonance_engine",
        "description": "S-Tier: probabilistic role graphs, tensor decomposition, HMM role switching. 638 LOC",
        "spec_only": True,
        "stier": True,
    },
    "tlc_stier": {
        "path": "stier/tlc_stier",
        "package": "tlc_stier",
        "layer_dir": "stier",
        "entry_classes": ["TLCStier"],
        "layer": 13,
        "enhances": "temporal_logic_continuum",
        "description": "S-Tier: ITL evaluation, probabilistic CTL, timed automata verification. 707 LOC",
        "spec_only": True,
        "stier": True,
    },
    # ── Integration Composites & Social Physics — Omnicopilot (M-144..151) ──
    "agent_interaction_engine": {
        "path": "layer_7_agent_cognition/agent_interaction",
        "package": "agent_interaction_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["AgentInteractionEngine"],
        "layer": 7,
        "description": "Social physics: interaction graph, social force dynamics, coalition formation. 975 LOC",
        "spec_only": True,
    },
    "agent_entanglement_engine_v2": {
        "path": "layer_7_agent_cognition/agent_entanglement_v2",
        "package": "agent_entanglement_engine_v2",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["AgentEntanglementEngineV2"],
        "layer": 7,
        "description": "AEE v2: multi-party entanglement networks, decoherence modeling. 903 LOC",
        "spec_only": True,
    },
    "identity_reconstitution_engine": {
        "path": "layer_7_agent_cognition/identity_reconstitution",
        "package": "identity_reconstitution_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["IdentityReconstitutionEngine"],
        "layer": 7,
        "description": "Identity reconstitution: multi-signal triangulation, session persistence. 568 LOC",
        "spec_only": True,
    },
    "motivational_continuity_engine": {
        "path": "layer_7_agent_cognition/motivational_continuity",
        "package": "motivational_continuity_engine",
        "layer_dir": "layer_7_agent_cognition",
        "entry_classes": ["MotivationalContinuityEngine"],
        "layer": 7,
        "description": "Motivational continuity: drift detection, long-horizon goal inference. 753 LOC",
        "spec_only": True,
    },
    "actor_cognition_integration": {
        "path": "integration/actor_cognition",
        "package": "actor_cognition_integration",
        "layer_dir": "integration",
        "entry_classes": ["ActorCognitionIntegration"],
        "layer": 7,
        "description": "Integration composite: RRE→IME→DME→AIME→MADE actor cognition chain. 1,401 LOC",
        "spec_only": True,
        "composite": True,
    },
    "narrative_synthesis_integration": {
        "path": "integration/narrative_synthesis",
        "package": "narrative_synthesis_integration",
        "layer_dir": "integration",
        "entry_classes": ["NarrativeSynthesisIntegration"],
        "layer": 2,
        "description": "Integration composite: CERE→ENS→CNE→MVNRE narrative synthesis chain. 2,458 LOC",
        "spec_only": True,
        "composite": True,
    },
    "query_state_machine_integration": {
        "path": "integration/query_state_machine",
        "package": "query_state_machine_integration",
        "layer_dir": "integration",
        "entry_classes": ["QueryStateMachineIntegration"],
        "layer": 0,
        "description": "Integration composite: AQC→VSM adaptive query + state machine. 1,386 LOC",
        "spec_only": True,
        "composite": True,
    },
    "physics_pipeline_e2e": {
        "path": "integration/physics_e2e",
        "package": "physics_pipeline_e2e",
        "layer_dir": "integration",
        "entry_classes": ["PhysicsPipelineE2E"],
        "layer": 2,
        "description": "E2E composite: full physics pipeline NPC→MBNG across sections 32–60. 479 LOC",
        "spec_only": True,
        "composite": True,
    },
    # ── Runtime Layer & Completion — Omnicopilot (M-152..155) ──
    "websocket_event_bridge": {
        "path": "integration/websocket_bridge",
        "package": "websocket_event_bridge",
        "layer_dir": "integration",
        "entry_classes": ["WebSocketEventBridge"],
        "layer": 0,
        "description": "WebSocket event broadcasting integration layer. 228 LOC",
        "spec_only": True,
    },
    "nce_stier_comprehensive": {
        "path": "layer_2x_narrative_physics/nce_comprehensive",
        "package": "nce_stier_comprehensive",
        "layer_dir": "layer_2x_narrative_physics",
        "entry_classes": ["NCEComprehensiveSuite"],
        "layer": 2,
        "description": "NCE S-TIER comprehensive: all 7 cosmological dynamics algorithms. 710 LOC",
        "spec_only": True,
    },
    "macro_equilibria_epochs_extended": {
        "path": "layer_2x_narrative_physics/mee_epochs",
        "package": "macro_equilibria_epochs_extended",
        "layer_dir": "layer_2x_narrative_physics",
        "entry_classes": ["MacroEquilibriaEpochsExtended"],
        "layer": 2,
        "description": "MEE extended: epoch phase transitions, attractor landscapes, bifurcation. 820 LOC",
        "spec_only": True,
    },
    "omnicopilot_runtime_api": {
        "path": "integration/runtime_api",
        "package": "omnicopilot_runtime_api",
        "layer_dir": "integration",
        "entry_classes": ["NodeVM", "GraphExecutionEngine", "CognitiveTelemetrySystem"],
        "layer": 0,
        "description": "FastAPI runtime: full omnicopilot backend NodeVM + REST + WebSocket (10,526 LOC)",
        "spec_only": True,
    },

    # ── Phase 10: Builder Subsystem (M-156..164) ─────────────────────────
    "omnicopilot_builder": {
        "path": "builder/omnicopilot_builder.py",
        "package": "omnicopilot_builder",
        "layer_dir": "builder",
        "entry_classes": ["OmnicopilotBuilder", "CompilationContext", "ModuleManifest"],
        "layer": 0,
        "description": "Builder orchestrator: compilation, integration, manifest management (313 LOC)",
        "spec_only": True,
    },
    "integration_glue": {
        "path": "builder/integration/integration_glue.py",
        "package": "integration_glue",
        "layer_dir": "builder/integration",
        "entry_classes": ["IntegrationGlueLayer", "ServiceDiscovery", "HotSwapManager"],
        "layer": 0,
        "description": "Hot-swappable LobeGraph↔Veritaxis integration, service discovery (451 LOC)",
        "spec_only": True,
    },
    "node_family_registry": {
        "path": "builder/nodes/node_family_registry.py",
        "package": "node_family_registry",
        "layer_dir": "builder/nodes",
        "entry_classes": ["NodeFamilyRegistry", "NodeFamily", "FamilyClassifier"],
        "layer": 0,
        "description": "Node family classification for LobeGraph cognitive graph (374 LOC)",
        "spec_only": True,
    },
    "node_specifications": {
        "path": "builder/nodes/node_specifications.py",
        "package": "node_specifications",
        "layer_dir": "builder/nodes",
        "entry_classes": ["NodeSpecifications", "NodeSchema", "NodeIOContract"],
        "layer": 0,
        "description": "Complete node schemas, I/O contracts, validation rules (646 LOC)",
        "spec_only": True,
    },
    "node_compiler": {
        "path": "builder/codegen/node_compiler.py",
        "package": "node_compiler",
        "layer_dir": "builder/codegen",
        "entry_classes": ["NodeCompiler", "HandlerGenerator", "RouteCompiler"],
        "layer": 0,
        "description": "LobeGraph node → FastAPI handler compiler (461 LOC)",
        "spec_only": True,
    },
    "data_flow_orchestrator": {
        "path": "builder/codegen/data_flow_orchestrator.py",
        "package": "data_flow_orchestrator",
        "layer_dir": "builder/codegen",
        "entry_classes": ["DataFlowOrchestrator", "FlowGraph", "DataChannel"],
        "layer": 0,
        "description": "End-to-end multimodal data flow routing and sequencing (471 LOC)",
        "spec_only": True,
    },
    "multimodal_pipeline_coordinator": {
        "path": "builder/codegen/multimodal_pipeline_coordinator.py",
        "package": "multimodal_pipeline_coordinator",
        "layer_dir": "builder/codegen",
        "entry_classes": ["MultimodalPipelineCoordinator", "ModalityPipeline", "PipelineScheduler"],
        "layer": 4,
        "description": "Modality pipeline coordination: text, image, audio, video (525 LOC)",
        "spec_only": True,
    },
    "pipeline_manager_builder": {
        "path": "builder/codegen/pipeline_manager.py",
        "package": "pipeline_manager",
        "layer_dir": "builder/codegen",
        "entry_classes": ["PipelineManager", "PipelineConfig", "ExecutionContext"],
        "layer": 0,
        "description": "5-core pipeline orchestration: perception→reasoning→decision→narrative→integration (503 LOC)",
        "spec_only": True,
    },
    "subsystem_health_monitor": {
        "path": "builder/codegen/subsystem_health_monitor.py",
        "package": "subsystem_health_monitor",
        "layer_dir": "builder/codegen",
        "entry_classes": ["SubsystemHealthMonitor", "HealthProbe", "SubsystemStatus"],
        "layer": 0,
        "description": "Subsystem health probes, availability monitoring, alerting (389 LOC)",
        "spec_only": True,
    },

    # ── Phase 10: Omnicopilot Utilities (M-165..166) ─────────────────────
    "integration_test_suite": {
        "path": "tests_archive/root_tests/test_integration.py",
        "package": "test_integration",
        "layer_dir": "tests_archive/root_tests",
        "entry_classes": ["IntegrationTestSuite", "DOEPipelineTest", "CrossHypothesisTest"],
        "layer": 0,
        "description": "Comprehensive integration tests: DOE pipeline, cross-hypothesis (513 LOC)",
        "spec_only": True,
    },
    "cultural_cooption_engine": {
        "path": "integration/cultural_analysis/",
        "package": "cultural_cooption_engine",
        "layer_dir": "integration/cultural_analysis",
        "entry_classes": ["CulturalCooptionEngine", "TimelineDriftAnalyzer", "NarrativeReframer"],
        "layer": 2,
        "description": "Cultural historian: co-optation datasets, timeline drift, narrative reframing (6,346 LOC)",
        "spec_only": True,
    },

    # ── Phase 10: AME-Mined Domain Intelligence (M-167..170) ────────────
    "cyber_physical_warfare_intelligence": {
        "path": "layer_2_intelligence/cyberwar/",
        "package": "cyber_physical_warfare_intelligence",
        "layer_dir": "layer_2_intelligence/cyberwar",
        "entry_classes": ["CPSThreatDefenseMatrix", "ScadaPenetrationAnalyzer", "CyberRiskMitigationPipeline"],
        "layer": 2,
        "description": "AME-mined CPS Threat-Defense Matrix: SCADA/PLC/IoT (4 agents, 9 entities from cyberwar.md)",
        "spec_only": True,
    },
    "political_algorithm_intelligence": {
        "path": "layer_2_intelligence/political_analysis/",
        "package": "political_algorithm_intelligence",
        "layer_dir": "layer_2_intelligence/political_analysis",
        "entry_classes": ["LobbyInfluenceMapper", "DarkMoneyTracer", "LegislativeWhipPredictor", "TransparencyScorer"],
        "layer": 2,
        "description": "AME-mined: lobby, PAC, dark money, whip count, transparency (44 agents, 547 entities from polalgo.md)",
        "spec_only": True,
    },
    "political_deception_narrative_manipulation": {
        "path": "layer_2_intelligence/deception_analysis/",
        "package": "political_deception_narrative_manipulation",
        "layer_dir": "layer_2_intelligence/deception_analysis",
        "entry_classes": ["VoterManipulationMatrix", "GrassrootsFacadeScorer", "FalseFlag_PSYOPS_Detector", "GaslightIndex"],
        "layer": 2,
        "description": "AME-mined: voter manipulation, gaslight index, FallaxCore (27 agents, 159 entities from veritlogicaddon1.md)",
        "spec_only": True,
    },
    "religious_civilizational_logic_intelligence": {
        "path": "layer_2_intelligence/religious_analysis/",
        "package": "religious_civilizational_logic_intelligence",
        "layer_dir": "layer_2_intelligence/religious_analysis",
        "entry_classes": ["ConfucianLogicSystem", "FeudPrebendStateAnalyzer", "OrthodoxHeterodoxyEngine"],
        "layer": 2,
        "description": "AME-mined: Weberian religion, Confucian orthodoxy, feudal logic (9 agents, 19 entities from religion.md)",
        "spec_only": True,
    },
    # ── Phase 11: Corporate & Political Power Intelligence (M-171..182) ──
    "corporate_power_analysis_engine": {
        "path": "layer_2_intelligence/corporate_power/",
        "package": "corporate_power_analysis_engine",
        "layer_dir": "layer_2_intelligence/corporate_power",
        "entry_classes": ["FederalReserveAgent", "BlackRockAgent", "AmazonAgent", "MetaAgent", "GoogleAgent", "TeslaAgent", "CorporateDecisionEngine", "EntityGrokInterface", "LSTMCorporateForecaster", "ContractAnomalyDetector", "ESGContradictionAnalyzer"],
        "layer": 2,
        "description": "AME-mined: 30+ entity agents (Fed Reserve/BlackRock/Amazon/Meta…) LSTM forecasting, ESG contradiction, contract anomaly (polalgo.md)",
        "spec_only": True,
        "cross_hooks": ["financial_systems_intelligence", "political_algorithm_intelligence", "economics_core"],
    },
    "election_simulation_engine": {
        "path": "layer_2_intelligence/election_simulation/",
        "package": "election_simulation_engine",
        "layer_dir": "layer_2_intelligence/election_simulation",
        "entry_classes": ["ElectionSimulator", "ElectionSimulatorWithBarriers", "ElectionSimulatorWithFactors", "WealthDistributionSimulator", "UnrestProbabilitySimulator", "PolarizationIndexSimulator", "MediaTrustSimulator", "SocialConformitySimulator"],
        "layer": 2,
        "description": "AME-mined: ElectionSimulator variants + 12 societal loops (wealth/unrest/polarization/media trust) (polalgo.md)",
        "spec_only": True,
        "cross_hooks": ["ideology_metrics_engine", "geo_pol", "political_algorithm_intelligence"],
    },
    "soft_authoritarianism_suite": {
        "path": "layer_2_intelligence/soft_authoritarianism/",
        "package": "soft_authoritarianism_suite",
        "layer_dir": "layer_2_intelligence/soft_authoritarianism",
        "entry_classes": ["CancelCultureSystem", "CreditScoreSystem", "SocialCreditSystem", "WorkplaceMonitoringSystem", "HealthcareTrackingSystem", "RegulatoryComplianceSystem", "BiometricSurveillanceModel", "BehavioralScoringEngine"],
        "layer": 2,
        "description": "AME-mined: 6-domain soft authoritarianism (cancel culture/credit/social credit/workplace/biometric/regulatory) (polalgo.md)",
        "spec_only": True,
        "cross_hooks": ["psych_module", "geo_pol", "political_algorithm_intelligence"],
    },
    "ideology_metrics_engine": {
        "path": "layer_1_engines/ideology_metrics/",
        "package": "ideology_metrics_engine",
        "layer_dir": "layer_1_engines/ideology_metrics",
        "entry_classes": ["IdeologyMetrics_BeliefPropagation", "IdeologyMetrics_LoopyBP", "IdeologyMetrics_MCMC", "IdeologyMetrics_HMC", "IdeologyMetrics_ShannonEntropy", "IdeologyMetrics_SNA", "IdeologyMetrics_ICM", "IdeologyMetrics_LTM", "IdeologyMetrics_AIT"],
        "layer": 1,
        "description": "AME-mined: 27 probabilistic ideology quantification variants (BP/MCMC/SNA/Entropy/Influence cascades) (polalgo.md)",
        "spec_only": True,
        "cross_hooks": ["bayesian_inference_engine", "game_theory_engine", "psych_module"],
    },
    "drone_warfare_intelligence": {
        "path": "layer_2_intelligence/drone_warfare",
        "package": "layer_2_intelligence.drone_warfare",
        "layer_dir": "layer_2_intelligence/drone_warfare",
        "entry_classes": ["DroneWarfareSystemicAnalysisEngine", "create_drone_warfare_engine", "DW_SAE_PSE", "create_pse", "UnifiedLiveOpsIntelligenceSystem", "create_liveops_system"],
        "layer": 2,
        "description": "DW-SAE + DW-SAE-PSE + LiveOps: swarm tactics, targeting pattern extraction, countermeasure classification, Richardson escalation model",
        "cross_hooks": ["cyber_physical_warfare_intelligence", "geo_pol", "geopolitical_prediction_engine"],
    },
    "intelligence_agency_logic": {
        "path": "layer_2_intelligence/intelligence_agencies/",
        "package": "layer_2_intelligence.intelligence_agencies",
        "layer_dir": "layer_2_intelligence/intelligence_agencies",
        "entry_classes": ["AgencyDecisionEngine", "create_agency_decision_engine", "TransparencyComplianceAnalyzer", "create_transparency_analyzer", "SignalsIntelligenceClassifier", "CIAEntityLogicSystem", "MI6EntityLogicSystem", "GCHQEntityLogicSystem", "GRUEntityLogicSystem", "IRGCQudsLogicSystem", "MSSLogicSystem", "ICELogicSystem", "CISALogicSystem", "TSALogicSystem", "FEMALogicSystem"],
        "layer": 2,
        "description": "IAL v1.0: 10-agency decision engine (CIA/MI6/GCHQ/GRU/IRGC-Quds/MSS/ICE/CISA/TSA/FEMA) with transparency compliance and signals intel classification",
        "cross_hooks": ["deception_manipulation_engine", "geo_pol", "evidence_fabric", "cyber_physical_warfare_intelligence"],
    },
    "elite_oversight_intelligence": {
        "path": "layer_2_intelligence/elite_oversight/",
        "package": "elite_oversight_intelligence",
        "layer_dir": "layer_2_intelligence/elite_oversight",
        "entry_classes": ["KDLS_KompromatsDetection", "ELITE_HTO", "LEACAP", "LENC_CPS", "EliteAccountabilityScorer", "TraffickingNetworkMapper", "NarrativeSuppressAnalyzer"],
        "layer": 2,
        "description": "AME-mined: KDLS + ELITE-HTO + LEACAP + LENC-CPS elite accountability frameworks (polalgo.md)",
        "spec_only": True,
        "cross_hooks": ["evidence_fabric", "political_algorithm_intelligence", "deception_manipulation_engine"],
    },
    "financial_systems_intelligence": {
        "path": "layer_2_intelligence/financial_systems/",
        "package": "financial_systems_intelligence",
        "layer_dir": "layer_2_intelligence/financial_systems",
        "entry_classes": ["SWIFTInternationalPaymentLogic", "ESGContradictionAnalyzer", "DarkMoneyPipelineManager", "DarkMoneyAuditor", "DarkMoneyLedger", "MoneyBehaviorOrchestrator", "SocialInequalityAnalytics", "CreativeDestructionEngine"],
        "layer": 2,
        "description": "AME-mined: SWIFT + dark money + ESG + MoneyBehaviorOrchestrator + Schumpeterian CreativeDestructionEngine (polalgo.md)",
        "spec_only": True,
        "cross_hooks": ["economics_core", "corporate_power_analysis_engine", "political_algorithm_intelligence"],
    },
    "ethical_scoring_architecture": {
        "path": "layer_2_intelligence/ethical_scoring/",
        "package": "layer_2_intelligence.ethical_scoring",
        "layer_dir": "layer_2_intelligence/ethical_scoring",
        "entry_classes": ["EthicalSystemsAudit", "ESAProfile", "ESAModifier", "ESACategory", "ESA_MODIFIERS"],
        "layer": 2,
        "description": "ESA v3.4: 38-modifier ethical audit (truth/harm/financial/power/cultural/systemic axes), temporal decay, SRI weighting, -50..+50 score",
        "cross_hooks": ["confidence_calibration", "cultural_evolution_engine", "psych_module"],
    },
    "narrative_truth_scoring": {
        "path": "layer_2_intelligence/narrative_truth/",
        "package": "narrative_truth_scoring",
        "layer_dir": "layer_2_intelligence/narrative_truth",
        "entry_classes": ["NPRSSystem", "GaslightIndex", "PolitigonDriftTracker", "NarrativeRiskComposite", "MultiSourceValidator", "AlgorithmicBiasMitigator", "AdversarialResilienceEngine"],
        "layer": 2,
        "description": "AME-mined: NPRS v3.1 + Gaslight Index\u2122 reality distortion + Politigon\u2122 political drift tracker (veritlogicaddon1.md)",
        "spec_only": True,
        "cross_hooks": ["narrative_drift_detector", "dark_narrative_matter_engine", "political_deception_narrative_manipulation"],
    },
    "culturaxis_fallacy_engine": {
        "path": "layer_2_intelligence/culturaxis/",
        "package": "layer_2_intelligence.culturaxis",
        "layer_dir": "layer_2_intelligence/culturaxis",
        "entry_classes": ["CulturaxisEngine", "CulturAxisDetector", "NarrativeFallacy", "NarrativeFlag", "SanityProbe", "SeverityLevel", "RegionTag", "CULTURAXIS_FALLACIES", "FallacyDetectionResult", "CulturaxisAnalysisResult", "get_culturaxis_engine"],
        "layer": 2,
        "description": "CULTURAXIS v5.70: 587 narrative fallacies (CX001–CX580) + 24 FallaxCore classical fallacies — geopolitical forensics, media manipulation, corporate power, climate denial",
        "cross_hooks": ["deception_manipulation_engine", "geo_pol", "narrative_drift_detector", "ethical_scoring_architecture"],
    },
    "geopolitical_prediction_engine": {
        "path": "layer_2_intelligence/geopolitical_prediction/",
        "package": "geopolitical_prediction_engine",
        "layer_dir": "layer_2_intelligence/geopolitical_prediction",
        "entry_classes": ["GeopoliticalMDPEngine", "GeopoliticalPOMDPEngine", "BayesianForeignPolicyPredictor", "IsraelPolicyMDP", "USPolicyMDP", "IranPolicyMDP", "BRICSBlockMDP", "EUBlockMDP", "CountrySpecificCPT"],
        "layer": 2,
        "description": "AME-mined: MDP/POMDP/Bayesian foreign policy prediction for 15 countries + BRICS + EU blocks (veritlogicaddon1.md)",
        "spec_only": True,
        "cross_hooks": ["geo_pol", "bayesian_inference_engine", "game_theory_engine", "causal_reasoning_engine"],
    },

    # ── Phase 12: Base Dir Intelligence + OSINT (M-183 .. M-195) ──────────

    "coding_fusion_engine": {
        "path": "layer_5_platforms/coding_fusion/",
        "package": "layer_5_platforms.coding_fusion",
        "layer_dir": "layer_5_platforms/coding_fusion",
        "entry_classes": ["CodingFusionEngine", "UltraCoderPipeline", "CodeRequest", "UltraCoderResult", "CodeScopeStage", "CodeThinkingStage", "CodePlannerStage", "CodeAuthorValidationStage"],
        "layer": 5,
        "description": "M-183 CFE: UltraCoderPipeline — scope→think→plan→author→validate coding governance pipeline (source: coding_fusion.py)",
        "cross_hooks": ["pipeline", "agents", "vscode_mode", "integration_glue"],
    },
    "goal_directed_intelligence": {
        "path": "layer_1_engines/goal_directed/",
        "package": "goal_directed_intelligence",
        "layer_dir": "layer_1_engines/goal_directed",
        "entry_classes": ["GoalDirectedManager", "GoalNode", "GoalPrioritizer", "SubgoalDecomposer"],
        "layer": 1,
        "description": "Reactive-to-goal-directed behavior: BDI-inspired goal tree, subgoal decomposition, priority scheduling",
        "spec_only": True,
        "cross_hooks": ["decision_os", "self_evolution_core", "economics_core"],
    },
    "meta_cognition_auditor": {
        "path": "layer_1_engines/meta_cognition/",
        "package": "meta_cognition_auditor",
        "layer_dir": "layer_1_engines/meta_cognition",
        "entry_classes": ["MetaCognitionAuditor", "BlindSpotDetector", "ReasoningTraceAnalyzer", "PostCycleAudit"],
        "layer": 1,
        "description": "Post-cycle metacognitive audit: blind-spot detection, reasoning trace analysis, confidence recalibration",
        "spec_only": True,
        "cross_hooks": ["self_critique_learning", "confidence_calibration", "self_evolution_core"],
    },
    "persistent_state_engine": {
        "path": "layer_4_evidence/persistent_state/",
        "package": "layer_4_evidence.persistent_state",
        "layer_dir": "layer_4_evidence/persistent_state",
        "entry_classes": ["PersistentStateEngine", "StateManager", "NarrativeLifecycle", "NarrativeRecord", "UserProfile", "MemoryBlock", "SessionCache"],
        "layer": 4,
        "description": "M-186 PSE: StateManager — narrative lifecycle tracking, session cache, memory consolidation, snapshot/restore (source: state_manager.py)",
        "cross_hooks": ["memory_knowledge_orchestration_layer", "deterministic_core", "economics_core"],
    },
    "blockchain_narrative_simulation": {
        "path": "layer_2_intelligence/blockchain_narrative",
        "package": "layer_2_intelligence.blockchain_narrative",
        "layer_dir": "layer_2_intelligence/blockchain_narrative",
        "entry_classes": ["BlockchainNarrativeSimulator", "create_blockchain_narrative_simulator", "GeoNarrativeChain", "SimChain", "SimActor"],
        "layer": 2,
        "description": "GeoNarrativeChain (tamper-evident provenance) + SimChain (multi-actor narrative simulation, Shannon entropy, coalition dynamics)",
        "cross_hooks": ["narrative_physics", "civilizational_drift_model", "geo_pol", "evidence_fabric"],
    },
    "institutional_justification_drift": {
        "path": "layer_2_intelligence/institutional_drift/",
        "package": "institutional_justification_drift",
        "layer_dir": "layer_2_intelligence/institutional_drift",
        "entry_classes": ["InstitutionalDriftDetector", "JustificationErosionModel", "LegitimacyScorer", "DriftTimeline"],
        "layer": 2,
        "description": "Institutional legitimacy erosion modeling: justification drift detection, narrative laundering, authority decay",
        "spec_only": True,
        "cross_hooks": ["narrative_drift_detector", "political_deception_narrative_manipulation", "evidence_fabric"],
    },
    "nation_fingerprint_template": {
        "path": "layer_2_intelligence/nation_fingerprint/",
        "package": "nation_fingerprint_template",
        "layer_dir": "layer_2_intelligence/nation_fingerprint",
        "entry_classes": ["NationFingerprint", "NationProfiler", "ComponentMatrix", "FingerprintComparator"],
        "layer": 2,
        "description": "37-component nation entity profiling: governance, economy, military, culture, media, demographics, alliances",
        "spec_only": True,
        "cross_hooks": ["geo_pol", "political_algorithm_intelligence", "economics_core", "psych_module"],
    },
    "behavioral_profiling_engine": {
        "path": "layer_3_agent_specs/behavioral_profiling/",
        "package": "layer_3_agent_specs.behavioral_profiling",
        "layer_dir": "layer_3_agent_specs/behavioral_profiling",
        "entry_classes": ["BehavioralProfiler", "create_behavioral_profiler", "PatternMatcher", "AnomalyDetector", "BaselineModel", "ProfileTimeline", "BehavioralObservation", "BehavioralProfile", "BehaviorType", "AnomalyLevel", "RiskBand", "BEHAVIORAL_SIGNATURES"],
        "layer": 3,
        "description": "BPE v1.0: 10-signature pattern registry, Z-score anomaly detection, rolling baseline per actor, longitudinal timeline construction",
        "cross_hooks": ["psych_module", "social_network_intelligence", "mindforge_osint"],
    },
    "structured_analytic_techniques": {
        "path": "layer_2_intelligence/structured_analytic_techniques",
        "package": "layer_2_intelligence.structured_analytic_techniques",
        "layer_dir": "layer_2_intelligence/structured_analytic_techniques",
        "entry_classes": ["SATOrchestrator", "create_sat_orchestrator", "ACH", "RedTeam", "KAC", "DevilsAdvocacy", "Delphi", "HILP"],
        "layer": 2,
        "description": "26 IC Structured Analytic Techniques: ACH, Red Team, KAC, Devil's Advocacy, Delphi, HILP, Premortem, Linchpin, Scenario Planning, + 17 more",
        "cross_hooks": ["evidence_fabric", "bayesian_inference_engine", "meta_cognition", "geopolitical_prediction"],
    },
    "social_network_intelligence": {
        "path": "layer_2_intelligence/social_network/",
        "package": "layer_2_intelligence.social_network",
        "layer_dir": "layer_2_intelligence/social_network",
        "entry_classes": ["SocialNetworkAnalyzer", "create_social_network_analyzer", "NetworkTopology", "CommunityDetector", "InfluenceMapper", "ClusterEvolution", "SNIResult"],
        "layer": 2,
        "description": "SNI v1.0: label propagation community detection, PageRank influence mapping, betweenness centrality, echo chamber scoring, polarization index",
        "cross_hooks": ["mindforge_osint", "behavioral_profiling_engine", "agenda_influence_engine"],
    },
    "web_infrastructure_recon": {
        "path": "layer_2_intelligence/web_recon",
        "package": "layer_2_intelligence.web_recon",
        "layer_dir": "layer_2_intelligence/web_recon",
        "entry_classes": ["WebReconEngine", "create_web_recon_engine", "DNSEnumerator", "SSLAnalyzer", "WHOISProfiler", "TechStackDetector"],
        "layer": 2,
        "description": "Passive OSINT: DNS enumeration, SSL certificate analysis, WHOIS profiling, tech-stack fingerprinting, infrastructure exposure scoring",
        "cross_hooks": ["cyber_physical_warfare_intelligence", "mindforge_osint", "evidence_fabric"],
    },
    "content_authenticity_engine": {
        "path": "layer_2_intelligence/content_authenticity",
        "package": "layer_2_intelligence.content_authenticity",
        "layer_dir": "layer_2_intelligence/content_authenticity",
        "entry_classes": ["ContentAuthenticityEngine", "create_content_authenticity_engine", "AITextDetector", "DeepfakeScorer", "ProvenanceTracker"],
        "layer": 2,
        "description": "AI text detection (perplexity/burstiness), deepfake scoring (artifact/temporal), C2PA provenance chain, synthetic media forensics",
        "cross_hooks": ["evidence_validation_engine", "fact_verification_engine", "narrative_truth_scoring"],
    },
    "journalism_output_system": {
        "path": "layer_5_platforms/journalism_output/",
        "package": "layer_5_platforms.journalism_output",
        "layer_dir": "layer_5_platforms/journalism_output",
        "entry_classes": ["JournalismOutputSystem", "PublicationPipeline", "FormatAdapter", "NarrativeDistributor", "create_journalism_output_system", "create_publication_pipeline"],
        "layer": 5,
        "description": "Multi-format narrative distribution: article, briefing, timeline, dossier — editorial pipeline with source citation",
        "cross_hooks": ["narrative_synthesis_integration", "narrative_genesis_engine", "agenda_influence_engine"],
    },

    # ── Phase 13: ZNIE Middle East Intelligence (M-196 .. M-204) ──────────

    "agency_mindset_intelligence": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_cia_mindset_system",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["CIAMindsetAnalyzer", "FBIMindsetAnalyzer", "NSAMindsetAnalyzer", "MossadMindsetAnalyzer", "ThinkingModule", "ManipulationRisk", "MindsetScore"],
        "layer": 2,
        "description": "AMI v22: CIA/FBI/NSA/Mossad mindset forensics — operational logic, budget/personnel, historical operations, manipulation risk, ZNIE metrics",
        "cross_hooks": ["psych_module", "behavioral_profiling_engine", "geo_pol"],
    },
    "hasbara_suppression_forensics": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_hasbara_ecosystem",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["HasbaraForensicSystem", "HasbaraNode"],
        "layer": 2,
        "description": "HSF: Hasbara network budget/node modeling, COLD lexical drift analysis, suppression network density, BDS suppression forensics",
        "cross_hooks": ["narrative_drift_detector", "content_authenticity_engine", "agenda_influence_engine"],
    },
    "benign_bloodbaths_system": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_benign_bloodbaths_system",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["BenignBloodbathsSystem"],
        "layer": 2,
        "description": "BBS v19: comparative atrocity media invisibility — case analysis, comparative table, institutional response gap scoring",
        "cross_hooks": ["narrative_truth_scoring", "evidence_fabric", "structured_analytic_techniques"],
    },
    "knesset_monitoring_intelligence": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_knesset_monitoring_system",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["KnessetMonitoringSystem", "KnessetBill", "EconomicMetrics", "SecurityMetrics", "PoliticalMetrics", "MediaMetrics", "PolicyDomain", "BillStatus"],
        "layer": 2,
        "description": "M-199 KMI: Knesset bill tracking, utility scoring, economic/security/political/media metrics, v21.0 decision database",
        "cross_hooks": ["geo_pol", "political_algorithm_intelligence", "nation_fingerprint_template"],
    },
    "netanyahu_decision_engine": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_netanyahu_decision_system",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["NetanyahuDecisionEngine", "NetanyahuPredictionSystem", "NetanyahuEntity", "DecisionRule", "PoliticalMetrics", "SocialMetrics", "MilitaryMetrics"],
        "layer": 2,
        "description": "M-200 NDE: Netanyahu decision modeling — crisis state, political/social/military metrics, coalition stability, v20.0 JSON snapshot",
        "cross_hooks": ["political_algorithm_intelligence", "geopolitical_prediction_engine", "game_theory_engine"],
    },
    "israel_geopolitical_ai": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_israel_geopolitical_ai",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["IsraeliGeopoliticalAIPerfectedSystem", "IsraeliGeopoliticalAIAlgorithmicSystem", "ZNIEIsraeliGeopoliticalAIIntegration", "GNNGraphStructure", "GeopoliticalPrediction"],
        "layer": 2,
        "description": "M-201 IGA: GNN Israeli geopolitical AI — multimodal prediction, Web3 infrastructure, diplomatic/economic/military feature analysis",
        "cross_hooks": ["geo_pol", "geopolitical_prediction_engine", "social_network_intelligence"],
    },
    "israel_lobby_intelligence": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_israel_lobbying",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["IsraelLobbyingMetrics", "ProIsraelOrganization", "SwingStateInfluence", "LobbyType"],
        "layer": 2,
        "description": "M-202 ILI: AIPAC/pro-Israel org metrics, money flow, swing state electoral influence, ACLU vs ADL critique, IHRA expansion",
        "cross_hooks": ["financial_systems_intelligence", "agenda_influence_engine", "narrative_truth_scoring"],
    },
    "palestinian_resistance_pomdp": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_palestinian_pomdp_system",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["PalestinianPOMDPSystem", "StrategicState", "BeliefState", "POMDPScenario", "PolicySimulation", "TransitionProbability", "InternationalSupport", "IsraeliPosture"],
        "layer": 2,
        "description": "M-203 PRP: Palestinian strategic POMDP — resistance vectors, state transitions under partial observability, Bayesian updating",
        "cross_hooks": ["geopolitical_prediction_engine", "bayesian_inference_engine", "geo_pol"],
    },
    "icc_war_crimes_normalization": {
        "path": "layer_2_intelligence/znie/",
        "package": "layer_2_intelligence.znie.znie_icc_war_crimes_system",
        "layer_dir": "layer_2_intelligence/znie",
        "entry_classes": ["ZNIEWarCrimeNormalizationSystem", "WCAQArchetype", "WCAQMetrics", "LogicSystem"],
        "layer": 2,
        "description": "M-204 WCNI: ICC war crimes normalization detection — WCAQ archetype scoring, Khalidi Palestine historical framework, institutional complicity",
        "cross_hooks": ["evidence_fabric", "structured_analytic_techniques", "institutional_justification_drift"],
    },
    # ── Phase 14: Forensic OSINT & Document Intelligence (M-205 .. M-214) ──
    # Unified importable package — EntityRegistry, AnalysisCoordinator, ClassificationResult
    "forensic_intelligence": {
        "path": "layer_4_evidence/forensic_intelligence",
        "package": "layer_4_evidence.forensic_intelligence",
        "layer_dir": "layer_4_evidence",
        "entry_classes": ["EntityRegistry", "EntityRecord", "EntityType", "ClassificationResult", "AnalysisCoordinator", "DocumentTask", "AgentFinding", "AnalysisStatus", "Priority"],
        "layer": 4,
        "description": "Forensic Intelligence Suite (FIS) — importable wrapper over epstein_extract forensic tools: EntityRegistry (pseudonymous IDs), AnalysisCoordinator (multi-agent doc analysis), ClassificationResult (victim/perpetrator classification)",
        "cross_hooks": ["evidence_fabric", "structured_analytic_techniques", "secure_entity_registry"],
    },
    "forensic_knowledge_graph_engine": {
        "path": "epstein_extract/Epstein-research-data-main/tools/",
        "package": "forensic_knowledge_graph_engine",
        "layer_dir": "epstein_extract",
        "entry_classes": ["KGEntityNode", "KGRelationshipEdge", "KGSchemaBuilder", "EvidenceGraphUpdater"],
        "layer": 2,
        "description": "Forensic KG construction — CLI scripts: build_knowledge_graph.py + update_kg_with_ds10.py (~2610 LOC). Requires evidence.db.",
        "spec_only": True,
        "cross_hooks": ["evidence_fabric", "structured_analytic_techniques", "knowledge_graph"],
    },
    "prosecutorial_query_graph": {
        "path": "epstein_extract/Epstein-research-data-main/tools/",
        "package": "prosecutorial_query_graph",
        "layer_dir": "epstein_extract",
        "entry_classes": ["ConcordanceExtractor", "RiderDecomposer", "ReturnMatcher", "FulfillmentScorer", "PQGGraphBuilder", "PQGReporter"],
        "layer": 2,
        "description": "6-phase prosecutorial query graph — concordance extraction, rider clause decomposition, subpoena-to-return matching (4 strategies), clause fulfillment scoring, gap detection graph, MD/CSV report generation (pqg_00..05 + extract_subpoena_riders.py, ~3757 LOC)",
        "spec_only": True,
        "cross_hooks": ["structured_analytic_techniques", "forensic_knowledge_graph_engine", "evidence_fabric"],
    },
    "document_analysis_coordinator": {
        "path": "layer_4_evidence/forensic_intelligence",
        "package": "layer_4_evidence.forensic_intelligence",
        "layer_dir": "layer_4_evidence",
        "entry_classes": ["AnalysisCoordinator", "DocumentTask", "AgentFinding", "AnalysisStatus", "Priority"],
        "layer": 4,
        "description": "Multi-agent parallel document analysis coordinator — via forensic_intelligence package (agent_coordinator.py, 504 LOC)",
        "cross_hooks": ["forensic_intelligence", "structured_analytic_techniques"],
    },
    "batch_document_processor": {
        "path": "epstein_extract/Epstein-research-data-main/tools/pipeline/",
        "package": "batch_document_processor",
        "layer_dir": "epstein_extract",
        "entry_classes": ["ExtractionResult", "DocumentOutput", "PatternAnomaly", "ExtractedDocument"],
        "layer": 2,
        "description": "GPU-accelerated batch PDF processing — multiprocessing NER, redaction detection, pseudonymous victim IDs, pattern anomaly detection, extraction-only pipeline (batch_processor.py + extraction_only.py, ~983 LOC)",
        "spec_only": True,
        "cross_hooks": ["redaction_intelligence_system", "secure_entity_registry", "media_forensics_transcription"],
    },
    "redaction_intelligence_system": {
        "path": "epstein_extract/Epstein-research-data-main/tools/",
        "package": "redaction_intelligence_system",
        "layer_dir": "epstein_extract",
        "entry_classes": ["RedactionAnalyzer", "BlackRectDetector", "IncrementalScanner", "DS10BatchScanner"],
        "layer": 2,
        "description": "Multi-mode PDF redaction detection — black rectangle analysis via PyMuPDF, incremental/resumable scanning, DS10 batch mode, 503k+ document scale (redaction_detector_v2.py + _ds10 + _incremental, ~1573 LOC)",
        "spec_only": True,
        "cross_hooks": ["batch_document_processor", "forensic_evidence_ingestor", "congressional_scoring"],
    },
    "secure_entity_registry": {
        "path": "layer_4_evidence/forensic_intelligence",
        "package": "layer_4_evidence.forensic_intelligence",
        "layer_dir": "layer_4_evidence",
        "entry_classes": ["EntityType", "EntityRecord", "EntityRegistry"],
        "layer": 4,
        "description": "Pseudonymous secure entity registry — via forensic_intelligence package: salt-hashed names, doc-count tracking, plaintext-free victim ID persistence",
        "cross_hooks": ["forensic_intelligence", "evidence_fabric"],
    },
    "forensic_evidence_ingestor": {
        "path": "epstein_extract/Epstein-research-data-main/tools/",
        "package": "forensic_evidence_ingestor",
        "layer_dir": "epstein_extract",
        "entry_classes": ["FlightLogParser", "FinancialTransactionIngestor", "CommunicationsIngestor", "NativeFileCatalogBuilder"],
        "layer": 2,
        "description": "Multi-source forensic evidence ingestion — flight logs/passengers, financial transactions, communications, 6-collection document sets, XLSX/XLS/CSV ingest, native file catalog (populate_evidence_db.py + ingest_*.py + build_native_files_catalog.py, ~2625 LOC)",
        "spec_only": True,
        "cross_hooks": ["forensic_knowledge_graph_engine", "secure_entity_registry", "evidence_fabric"],
    },
    "person_intelligence_system": {
        "path": "epstein_extract/Epstein-research-data-main/tools/",
        "package": "person_intelligence_system",
        "layer_dir": "epstein_extract",
        "entry_classes": ["PersonRegistry", "FTS5PersonSearcher", "CoOccurrenceAnalyzer", "ClassificationResult"],
        "layer": 2,
        "description": "Unified person intelligence — FTS5 corpus search, alias expansion, co-occurrence analysis, victim/perpetrator classification, multi-source registry merging (person_search.py + build_person_registry.py + victim_classifier.py + name_search.py, ~1141 LOC)",
        "spec_only": True,
        "cross_hooks": ["secure_entity_registry", "government_official_profiler", "forensic_knowledge_graph_engine"],
    },
    "government_official_profiler": {
        "path": "epstein_extract/Epstein-research-data-main/tools/",
        "package": "government_official_profiler",
        "layer_dir": "epstein_extract",
        "entry_classes": ["CongressionalScorer", "JudicialSearcher", "GovernmentOfficialSearcher", "GovReportGenerator"],
        "layer": 2,
        "description": "Government official forensic profiling — congressional/judicial corpus search, Predator Name Reveal scoring, FJC judge cross-reference, executive branch search, markdown report generation (congressional_scorer.py + search_*.py + generate_gov_reports.py, ~1621 LOC)",
        "spec_only": True,
        "cross_hooks": ["person_intelligence_system", "forensic_knowledge_graph_engine", "structured_analytic_techniques"],
    },
    "media_forensics_transcription": {
        "path": "epstein_extract/Epstein-research-data-main/tools/",
        "package": "media_forensics_transcription",
        "layer_dir": "epstein_extract",
        "entry_classes": ["WhisperGPUTranscriber", "MediaPrescreener", "BulkOCRProcessor", "DocumentTypeClassifier"],
        "layer": 2,
        "description": "Forensic media processing — GPU faster-whisper transcription, ffprobe surveillance audio detection, parallel OCR into SQLite, content-based document classification (transcribe_media.py + prescreen_media.py + bulk_ocr*.py + document_classifier.py, ~1119 LOC)",
        "spec_only": True,
        "cross_hooks": ["batch_document_processor", "forensic_evidence_ingestor", "media_intelligence"],
    },
    # ── Phase 15: Agent Runtime Frameworks & Cybersecurity Intelligence (M-215..M-224) ──
    "hermes_agent_loop": {
        "path": "utils/hermes-agent-main.zip",
        "package": "hermes_agent_loop",
        "layer_dir": "utils",
        "entry_classes": ["HermesAgentLoop", "AgentResult", "ToolError", "ToolContext"],
        "layer": 2,
        "description": "Hermes multi-turn agent engine — tool-calling loop with structured message passing, ToolContext per-rollout access, Atropos RL environment integration, AgentResult structured output (agent_loop.py + tool_context.py, ~972 LOC)",
        "spec_only": True,
        "cross_hooks": ["hermes_batch_gateway", "hermes_session_engine", "autogen_multi_agent_runtime"],
    },
    "hermes_batch_gateway": {
        "path": "utils/hermes-agent-main.zip",
        "package": "hermes_batch_gateway",
        "layer_dir": "utils",
        "entry_classes": ["BatchRunner", "GatewayRunner", "BasePlatformAdapter", "SendResult", "MessageEvent"],
        "layer": 2,
        "description": "Hermes parallel BatchRunner + multi-platform GatewayRunner — Telegram/Discord/WhatsApp/CLI adapter routing, parallel agent orchestration, delivery tracking (batch_runner.py + run.py, ~4897 LOC)",
        "spec_only": True,
        "cross_hooks": ["hermes_agent_loop", "hermes_session_engine", "agent_coordination"],
    },
    "hermes_session_engine": {
        "path": "utils/hermes-agent-main.zip",
        "package": "hermes_session_engine",
        "layer_dir": "utils",
        "entry_classes": ["SessionContext", "SessionEntry", "SessionStore", "SessionSource", "HermesAgentEnvConfig", "HermesAgentBaseEnv"],
        "layer": 2,
        "description": "Hermes session lifecycle — SessionContext tracks conversation state per platform source, SessionStore persistent multi-turn history, HermesAgentBaseEnv abstract RL-ready environment for Atropos training (session.py + hermes_base_env.py, ~1473 LOC)",
        "spec_only": True,
        "cross_hooks": ["hermes_agent_loop", "hermes_batch_gateway", "memory_systems"],
    },
    "auto_research_orchestrator": {
        "path": "utils/AutoResearchClaw-main.zip",
        "package": "auto_research_orchestrator",
        "layer_dir": "utils",
        "entry_classes": ["BaseAgent", "AgentOrchestrator", "BenchmarkOrchestrator", "BenchmarkPlan", "FigureOrchestrator", "FigurePlan", "MetaClawSession"],
        "layer": 2,
        "description": "AutoResearchClaw multi-agent orchestration — BaseAgent/AgentOrchestrator base classes, BenchmarkOrchestrator Surveyor→Selector→Acquirer→Writer pipeline, FigureOrchestrator Decision→figure sub-agents, MetaClaw proxy session management (~1061 LOC)",
        "spec_only": True,
        "cross_hooks": ["autonomous_code_agent", "document_analysis_coordinator", "autogen_multi_agent_runtime"],
    },
    "autonomous_code_agent": {
        "path": "utils/AutoResearchClaw-main.zip",
        "package": "autonomous_code_agent",
        "layer_dir": "utils",
        "entry_classes": ["CodeAgentConfig", "SolutionNode", "CodeAgentResult", "ExperimentGitManager", "ExperimentResult", "ExperimentHistory"],
        "layer": 2,
        "description": "Autonomous code generation agent — Blueprint Planning→SolutionTree construction→Sandbox execution→Eval→Keep/Discard loop, git-native experiment versioning, KB-backed with markdown + vector backends (code_agent.py + git_manager.py + runner.py, ~1850 LOC)",
        "spec_only": True,
        "cross_hooks": ["auto_research_orchestrator", "autogen_multi_agent_runtime", "coding_agent"],
    },
    "autogen_multi_agent_runtime": {
        "path": "utils/autogen-main.zip",
        "package": "autogen_multi_agent_runtime",
        "layer_dir": "utils",
        "entry_classes": ["AssistantAgent", "AssistantAgentConfig", "BaseChatAgent", "CodeExecutorAgent", "CodeExecutorAgentConfig", "MessageFilterAgent", "RetryDecision", "ApprovalRequest"],
        "layer": 2,
        "description": "Microsoft AutoGen multi-agent runtime — AssistantAgent full tool-calling/planning (1703 LOC), CodeExecutorAgent sandbox execution with retry/human-approval, MessageFilterAgent per-source routing, BaseChatAgent abstract interface (417 py files)",
        "spec_only": True,
        "cross_hooks": ["hermes_agent_loop", "auto_research_orchestrator", "crewai_tool_orchestration"],
    },
    "mind_search_graph_agent": {
        "path": "utils/MindSearch-main.zip",
        "package": "mind_search_graph_agent",
        "layer_dir": "utils",
        "entry_classes": ["WebSearchGraph", "SearcherAgent", "AsyncSearcherAgent", "MindSearchAgent", "AsyncMindSearchAgent", "ExecutionAction", "AgentChatbot"],
        "layer": 2,
        "description": "MindSearch LLM-driven graph decomposition — WebSearchGraph decomposes complex queries into atomic sub-graphs, SearcherAgent parallel web retrieval per node, async variants for concurrent execution, AgentChatbot Gradio interface (~966 LOC)",
        "spec_only": True,
        "cross_hooks": ["auto_research_orchestrator", "structured_analytic_techniques", "information_retrieval"],
    },
    "anthropic_cybersecurity_skills": {
        "path": "utils/Anthropic-Cybersecurity-Skills-main.zip",
        "package": "anthropic_cybersecurity_skills",
        "layer_dir": "utils",
        "entry_classes": ["DiskForensicsAgent", "ADACLAbuseAgent", "APKMalwareAgent", "APTMitreAgent", "AzureLogAgent", "RootkitAnalysisAgent", "BrowserForensicsAgent", "HeapSprayAnalyzer"],
        "layer": 2,
        "description": "Anthropic cybersecurity skills — 100+ specialized agents: disk forensics (dd/dcfldd+hash), AD ACL abuse (ldap3), Android APK malware (androguard), APT MITRE ATT&CK, Azure log threat detection, bootkit/rootkit MBR/VBR/UEFI, browser forensics (Chromium), heap spray analysis (1014 py files)",
        "spec_only": True,
        "cross_hooks": ["government_official_profiler", "redaction_intelligence_system", "structured_analytic_techniques"],
    },
    "spiderfoot_osint_engine": {
        "path": "utils/spiderfoot-master.zip",
        "package": "spiderfoot_osint_engine",
        "layer_dir": "utils",
        "entry_classes": ["sfp_github", "sfp_cinsscore", "sfp_ipqualityscore", "sfp_keybase", "sfp_onionsearchengine", "sfp_subdomain_takeover", "sfp_tool_nmap", "sfp_tool_nuclei", "sfp_tool_dnstwist"],
        "layer": 2,
        "description": "SpiderFoot OSINT automation engine — 251 plugin modules: GitHub/org recon, CINS threat scoring, IP quality/registry, Keybase identity, onion/dark-web search, subdomain takeover detection, nmap/nuclei/dnstwist/nbtscan/cmseek/onesixtyone external tool integrations",
        "spec_only": True,
        "cross_hooks": ["person_intelligence_system", "government_official_profiler", "web_intelligence_recon"],
    },
    "crewai_tool_orchestration": {
        "path": "utils/crewAI-main.zip",
        "package": "crewai_tool_orchestration",
        "layer_dir": "utils",
        "entry_classes": ["ToolCollection", "BrowserSessionManager", "BedrockInvokeAgentTool", "ExecuteCodeInput", "BedrockKBRetrieverTool", "FileUploader"],
        "layer": 2,
        "description": "CrewAI tool orchestration layer — ToolCollection registry, BrowserSessionManager automation (navigate/click/extract-text/hyperlinks), CodeInterpreter toolkit (execute code/commands, file ops), Bedrock KB retriever + S3 reader + AWS agent invocation (745 py files, ~2027 LOC key toolkits)",
        "spec_only": True,
        "cross_hooks": ["autogen_multi_agent_runtime", "auto_research_orchestrator", "tool_sandbox"],
    },
    # ── Phase 16: Domain AI Engines & GameDev Studio (M-225..M-232) ──
    "yes_chef_culinary_engine": {
        "path": "layer_6_domains/culinary_ai/engines/",
        "package": "yes_chef_culinary_engine",
        "layer_dir": "layer_6_domains",
        "entry_classes": ["ChefIntelligenceEngine", "DessertIntelligenceEngine", "GhostKitchenEngine", "MenuScoringEngine", "RestaurantOperationsEngine", "BeveragePairingEngine"],
        "layer": 2,
        "description": "YES_CHEF culinary AI core — 5 production engines: ChefIntelligenceEngine (heat/seasoning/fat/acid strategy), DessertIntelligenceEngine (function-driven pastry, ~1082 LOC), GhostKitchenEngine (lean launch + delivery integrity, ~981 LOC), MenuScoringEngine (quantified evaluation system, ~906 LOC), RestaurantOperationsEngine (supply chain + staff + cost, ~982 LOC)",
        "spec_only": True,
        "cross_hooks": ["yes_chef_api_layer", "document_analysis_coordinator", "culinary_intelligence"],
    },
    "yes_chef_api_layer": {
        "path": "layer_6_domains/culinary_ai/api/",
        "package": "yes_chef_api_layer",
        "layer_dir": "layer_6_domains",
        "entry_classes": ["MiseEnPlaceRequest", "HeatControlRequest", "ServiceStateEnum", "FixRequest", "CocktailDesignRequest", "TasteProfileRequest", "CreateLearnerRequest", "IngestFileRequest"],
        "layer": 2,
        "description": "YES_CHEF REST API gateway — 7 route modules: chef_intelligence (mise-en-place/heat/seasoning, ~557 LOC), line_cook (service-time fault recovery, ~419 LOC), canon enforcement (canon validation + conflict resolution, ~471 LOC), beverage pairing (~401 LOC), bar_chef (cocktail/batch production, ~484 LOC), education (technique mastery, ~400 LOC), document_ingestion (file + dir ingest, ~351 LOC)",
        "spec_only": True,
        "cross_hooks": ["yes_chef_culinary_engine", "batch_ingestion_manager", "api_gateway"],
    },
    "visual_typography_studio": {
        "path": "layer_6_domains/design_suite/",
        "package": "visual_typography_studio",
        "layer_dir": "layer_6_domains",
        "entry_classes": ["VisualDesignEngine", "TypographyEngine", "TypographyAdvisor", "MotifCompositionEngine", "ColorPaletteOptimizer", "ConditionalRuleEngine", "FuzzyLogicProcessor", "CulturalCallbackLibrary"],
        "layer": 2,
        "description": "Design intelligence studio — VisualDesignEngine (1990s retro game/print design orchestration, ~292 LOC), TypographyEngine (coordinates all typography agents, ~371 LOC), TypographyAdvisor AI agent (brand→font recommendation, ~278 LOC), MotifCompositionEngine (geometric pattern generation, ~134 LOC), FuzzyLogicProcessor (±10-20% design adjustments, ~260 LOC), ConditionalRuleEngine (IF/THEN/ELSE material/design rules, ~305 LOC)",
        "spec_only": True,
        "cross_hooks": ["memoir_narrative_engine", "content_generation", "creative_intelligence"],
    },
    "memoir_narrative_engine": {
        "path": "layer_1_engines/memoir",
        "package": "layer_1_engines.memoir",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["NarrativeCompiler", "ToneEngine", "TonePreset", "MemoryProcessor", "MemoryFragment", "SessionManager", "ChapterSession", "MemoirLLMIntegration", "LLMAdapter", "get_memoir_agent"],
        "layer": 1,
        "description": "MEMOIR narrative engine — NarrativeCompiler, ToneEngine (5 presets: JOURNALIST/INVESTIGATOR/SPOOK/DIPLOMAT/AUTHENTIC), MemoryProcessor, SessionManager, MemoirLLMIntegration (OpenAI/Anthropic/Ollama/Mock adapters)",
        "cross_hooks": ["visual_typography_studio", "episodic_memory", "narrative_compiler"],
    },
    "claude_document_toolkit": {
        "path": "utils/awesome-claude-skills-master.zip",
        "package": "claude_document_toolkit",
        "layer_dir": "utils",
        "entry_classes": ["DocxXMLEditor", "Document", "XMLEditor", "ShapeWithPosition", "ParagraphData", "MCPConnection", "MCPConnectionStdio", "MCPConnectionSSE", "MCPConnectionHTTP", "ParticleSystem", "GIFBuilder"],
        "layer": 2,
        "description": "Claude document + MCP toolkit — DocxXMLEditor + Document (Word comments/tracked-changes/editing library, ~1277 LOC), PPTX inventory extractor ShapeWithPosition/ParagraphData (structured text from PowerPoint, ~1021 LOC), XMLEditor OOXML utilities (~375 LOC), MCPConnection lightweight MCP adapters (Stdio/SSE/HTTP, ~152 LOC), ParticleSystem + GIFBuilder visual effects (~494 LOC)",
        "spec_only": True,
        "cross_hooks": ["document_analysis_coordinator", "batch_document_processor", "mcp_integration"],
    },
    "game_engine_validation_agent": {
        "path": "layer_5_platforms/gamedev_studio/",
        "package": "game_engine_validation_agent",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["GameEngineValidationAgent", "AssetValidator", "RiskScoreCalculator", "ValidationRuleRegistry", "GameMakerIntegerDimensionsRule", "GameMakerPowerOfTwoRule", "UnityUnitScaleRule", "UnityHumanoidDetectRule"],
        "layer": 2,
        "description": "Multi-engine game asset validator — GameEngineValidationAgent orchestrates engine-specific rule sets (game_engine_validation_agent.py ~763 LOC), RiskScoreCalculator + AssetValidator (risk-scored validation for GameMaker/Unity/Godot), GameMaker rules (integer dims/power-of-two/origin conventions, ~511 LOC), Unity rules (unit scale/negative scale/humanoid/bone limits/triangulation, ~481 LOC), schemas and profiles (game_engine_validation_schemas.py ~653 LOC, orchestrator_schemas.py ~768 LOC)",
        "spec_only": True,
        "cross_hooks": ["gamedev_intent_orchestrator", "pixelsynth_blender_studio", "asset_pipeline"],
    },
    "gamedev_intent_orchestrator": {
        "path": "layer_5_platforms/gamedev_studio/",
        "package": "gamedev_intent_orchestrator",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["IntentPlanExecuteOrchestrator", "DAGPlanner", "DependencyResolver", "DataFlowValidator", "ModuleRegistry", "DatasetCICDPipeline", "GMLScript", "GMLGenerator"],
        "layer": 2,
        "description": "GameDev Intent→Plan→Execute orchestrator — IntentPlanExecuteOrchestrator (production-grade control plane, ~304 LOC), DAGPlanner (intent→executable DAG, DependencyResolver + DataFlowValidator, ~558 LOC), DatasetCICDPipeline (deterministic dataset CI/CD with budget control, ~515 LOC), GMLGenerator (GameMaker Language code generation for objects/scripts, ~727 LOC)",
        "spec_only": True,
        "cross_hooks": ["game_engine_validation_agent", "pixelsynth_blender_studio", "pipeline_orchestration"],
    },
    "pixelsynth_blender_studio": {
        "path": "layer_5_platforms/gamedev_studio/",
        "package": "pixelsynth_blender_studio",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["PixelSynthPipeline", "StyleEngine", "BlenderAgent", "BlenderVersionManager", "BlenderInstallation", "GIFGenerator", "ContentSanitizationEngine"],
        "layer": 2,
        "description": "PixelSynth + Blender studio pipeline — PixelSynthPipeline (ActorConfig/MotionConfig/CameraConfig/StyleConfig/ExportConfig, ~547 LOC), StyleEngine (style processing pipeline, ~599 LOC), BlenderAgent (main orchestration controller ~448 LOC), BlenderVersionManager (detection + compatibility management, ~386 LOC), GIFGenerator (sprite animation → GIF, ~221 LOC), ContentSanitizationEngine (motion intelligence integration, ~383 LOC)",
        "spec_only": True,
        "cross_hooks": ["gamedev_intent_orchestrator", "game_engine_validation_agent", "media_pipeline"],
    },
    # ── Phase 17: Cognitive Adapters + MaySkull Core + Audio Intelligence ──
    "cognitive_reasoning_adapter_suite": {
        "path": "layer_5_platforms/frameworks/integrations/",
        "package": "cognitive_reasoning_adapter_suite",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["CausalAnalysisResult", "CausalConfig", "RLMethod", "ExplorationStrategy", "GameType", "EquilibriumType", "ReasoningStrategy", "ReasoningPath", "CoordinationMethod", "AgentRole", "ReasoningMode", "KnowledgeType", "BayesianHypothesis", "CredibleInterval", "ConflictType", "ResolutionMethod"],
        "layer": 2,
        "description": "Cognitive integration adapter suite — causal_reasoning_adapter (CausalMethod/CausalAnalysisResult/CausalConfig, 41KB), reinforcement_learning_adapter (RLMethod/ExplorationStrategy/BanditAlgorithm, 37KB), game_theory_adapter (GameType/EquilibriumType/GameAnalysisResult, 35KB), reasoning_strategy_adapter (ReasoningStrategy/ReasoningPath, 28KB), multi_agent_adapter (CoordinationMethod/AgentRole/AllocationStrategy, 27KB), neuro_symbolic_adapter (ReasoningMode/KnowledgeType/LogicalRule, 26KB), bayesian_confidence_adapter (BayesianHypothesis/CredibleInterval, 23KB), conflict_adapter (ConflictType/ResolutionMethod, 21KB)",
        "spec_only": True,
        "cross_hooks": ["strategic_decision_integration", "reasoning_strategy_adapter", "multi_agent_adapter"],
    },
    "strategic_decision_integration": {
        "path": "layer_5_platforms/frameworks/integrations/",
        "package": "strategic_decision_integration",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["DecisionMethod", "RiskProfile", "DecisionCriterion", "LearningMethod", "FewShotStrategy", "TransferMode", "ProblemType", "EnsembleMode", "EnsembleConfig", "GraphMethod", "EntityType", "RelationType", "CacheBackendType", "SimilarityMetric", "FailureClass", "RecoveryType"],
        "layer": 2,
        "description": "Strategic decision integration adapters — strategic_decision_adapter (DecisionMethod/RiskProfile/DecisionCriterion, 32KB), meta_learning_adapter (LearningMethod/FewShotStrategy/TransferMode, 25KB), multi_strategy_ensemble (ProblemType/EnsembleMode/EnsembleConfig, 26KB), knowledge_graph_adapter (GraphMethod/EntityType/RelationType, 24KB), ffap_adapter (FailureClass/RecoveryType/EscalationLevel, 22KB), semantic_cache_adapter (CacheBackendType/SimilarityMetric, 17KB), ingestor_adapter (ContentType/IngestedDocument, 17KB), rag_adapter (RAGCapable/RAGContext, 14KB), plus thinking/factory/decision/learning/critique/degradation adapters",
        "spec_only": True,
        "cross_hooks": ["cognitive_reasoning_adapter_suite", "mayskull_integration_fusion", "knowledge_graph_adapter"],
    },
    "mayskull_distribution_core": {
        "path": "layer_5_platforms/frameworks/MaySkull/distribution/mayskull_distribution_core/",
        "package": "mayskull_distribution_core",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["KernelPackager", "PresetLibrary", "DistroBbuilder", "DistroRegistry", "InstallerEngine", "ProfileManager", "DeploymentTemplateGenerator", "IntegrityLevel", "VerificationResult", "SignatureAlgorithm", "SemanticVersion", "DeveloperBuilder", "EnterpriseBuilder", "SovereignBuilder"],
        "layer": 2,
        "description": "MaySkull distribution core — kernel_packager (KernelPackager, 33KB), preset_library (PresetLibrary, 29KB), distro_builder (DistroBbuilder, 26KB), distro_registry (DistroRegistry/DistroType/BuildState, 25KB), installer_engine (InstallerEngine, 21KB), profile_manager (ProfileManager, 20KB), integrity_verifier (HashAlgorithm/IntegrityLevel/VerificationResult, 14KB), signature_packager (SignatureAlgorithm/SigningKey, 12KB), version_packager (SemanticVersion/VersionedRelease, 12KB), deployment_templates (DeploymentTemplateGenerator, 15KB), developer/enterprise/sovereign/api/cloud/hybrid builders",
        "spec_only": True,
        "cross_hooks": ["mayskull_integration_fusion", "distro_registry", "kernel_packager"],
    },
    "mayskull_integration_fusion": {
        "path": "layer_5_platforms/frameworks/MaySkull/integration/mayskull_integration_core/",
        "package": "mayskull_integration_fusion",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["SystemGraphEngine", "SchemaFusionEngine", "MemoryFusionEngine", "RoutingFusionEngine", "IdentityFusionEngine", "GovernanceFusionEngine", "StepStatus", "PipelineStatus", "PipelineStep", "Pipeline", "AgentState", "AgentMessage", "AgentTask", "LearningNode", "FeedbackRecord"],
        "layer": 2,
        "description": "MaySkull integration fusion kernel — system_graph (SystemGraphEngine, 24KB), orchestration_fusion (StepStatus/PipelineStatus/PipelineStep/Pipeline, 23KB), schema_fusion (SchemaFusionEngine, 23KB), economic_fusion (CostRecord/ValueRecord/Budget/Incentive, 23KB), agent_fusion (AgentState/AgentMessage/AgentTask, 22KB), governance_fusion (PolicyViolation/ComplianceReport/GovernanceFusionEngine, 22KB), learning_fusion (LearningNode/FeedbackRecord/LearningExperiment, 22KB), memory_fusion (MemoryFusionEngine, 20KB), routing_fusion (RoutingFusionEngine/RouteCandidate, 19KB), identity_fusion (IdentityFusionEngine/IdentityToken, 18KB), compatibility_layer/deployment_fusion/diagnostics_fusion",
        "spec_only": True,
        "cross_hooks": ["mayskull_distribution_core", "cognitive_reasoning_adapter_suite", "orchestration_fusion"],
    },
    "remixkit_audio_intelligence": {
        "path": "layer_5_platforms/audio_music/remixkit/",
        "package": "remixkit_audio_intelligence",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["EnhancedLoopExport", "EnhancedOneShot", "EnhancedRemixKit", "RemixKit", "ValidationReport", "DatasetValidator", "MidiNote", "MidiTrack", "MidiExtractor", "TrackMetadata", "MetadataAnalyzer", "InstrumentFamily", "DrumComponent", "ClassificationResult", "ChordInfo", "ChordProgression"],
        "layer": 2,
        "description": "RemixKit DJ audio intelligence suite — kit_builder (EnhancedRemixKit/RemixKit/EnhancedLoopExport/EnhancedOneShot, 23KB), dataset_validator (ValidationReport/DatasetValidator, 22KB), midi_extractor (MidiNote/MidiTrack/MidiExtractor, 20KB), metadata_analyzer (TrackMetadata/MetadataAnalyzer, 18KB), one_shot_classifier (InstrumentFamily/DrumComponent/TimbralClass/ClassificationResult, 17KB), chord_detector (ChordInfo/ChordProgression/ChordDetector, 16KB), dataset_builder (DatasetSample/DatasetBuilder, 16KB), embeddings_generator (AudioEmbeddings/EmbeddingsGenerator, 14KB), feature_extractor (AudioFeatures/FeatureExtractor, 10KB), one_shot_extractor (OneShot, 8KB), audio_io/loop_detection/stem_separator",
        "spec_only": True,
        "cross_hooks": ["embeddings_generator", "one_shot_classifier", "midi_extractor"],
    },
    # ── Phase 18: ZNIE Extended + Political/Content + Visual/Combat/Game/Physics + Memoir ──
    "znie_full_intelligence_suite": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/znie/",
        "package": "znie_full_intelligence_suite",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["StrategicState", "PolicyAction", "ObservationType", "HasbaraNode", "SuppressionTactic", "PlatformCapture", "HasbaraForensicSystem", "ZNIEPalestineKhalidi", "AtrocityCategory", "PerpetratorAlignment", "MediaFraming", "ADLContentModerationPlatforms", "GeopoliticalPrediction", "GNNGraphStructure", "ZNIEIsraelAlgorithms", "ZionistNarrativeIntegrityAgent", "ZNIEMasterConsolidation", "FundingNetworkCorrelationEngine", "GenocideTermIntegrityModule", "CourtroomEvidentiaryModule"],
        "layer": 3,
        "description": "ZNIE full intelligence suite — 29 files, 752KB. znie_palestinian_pomdp_system (StrategicState/PolicyAction/ObservationType POMDP framework, 54KB), znie_hasbara_ecosystem (HasbaraNode/SuppressionTactic/PlatformCapture/HasbaraForensicSystem, 51KB), znie_palestine_khalidi (ChapterEra/ZNIEPalestineKhalidi, 50KB), znie_benign_bloodbaths_system (AtrocityCategory/PerpetratorAlignment/MediaFraming/MediaCoverage, 45KB), znie_adl_suppression_systems (ADLContentModerationPlatforms, 45KB), znie_israel_geopolitical_ai (GeopoliticalPrediction/GNNGraphStructure, 44KB), znie_knesset_monitoring_system (KnessetBill/PolicyDomain, 36KB), znie_bds_suppression_forensics (BDSMovement/STDAuditBDSSuppression, 34KB), znie_mossad_mindset_system (MindsetScore/PsychologicalDriver, 34KB), znie_netanyahu_decision_system (PoliticalState/PoliticalMetrics, 31KB), znie_resistance_module (ZNIEResistanceModule, 31KB), znie_israel_lobbying (IsraelLobbyingMetrics, 29KB), znie_zionist_shield_censorship (CensorshipArchetype, 27KB), znie_agent (ZionistNarrativeIntegrityAgent, 25KB), plus 15 specialized forensic/monitoring modules",
        "spec_only": True,
        "cross_hooks": ["znie_agent", "znie_master_consolidation", "znie_hasbara_ecosystem"],
    },
    "comparative_religious_political_engine": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/comparative_religious_political_intelligence/",
        "package": "comparative_religious_political_engine",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["ComparativeReligiousPoliticalEngine", "PolicyCascadeSimulator", "SystemType", "ReligiousOrientation", "RationalizationLevel", "ComparativeCivilizationMapper", "NarrativeFrameDetector", "CulturalCanonEngine", "MoralPanicTracker", "ReligiousRationalizationEngine", "SocioreligiousReformModeler", "HistoricalPhaseTransitioner", "TaxationStateEvolver", "ConfucianBureaucracyAnalyzer", "HeresyControlSimulator", "WeberianLogicProcessor"],
        "layer": 2,
        "description": "Comparative religious and political intelligence engine — engine (ComparativeReligiousPoliticalEngine, 17KB), policy_cascade_simulator (PolicyCascadeSimulator, 16KB), schemas (SystemType/ReligiousOrientation/RationalizationLevel/TaxSystemType, 16KB), comparative_civilization_mapper (ComparativeCivilizationMapper, 15KB), narrative_frame_detector (NarrativeFrameDetector, 14KB), cultural_canon_engine (CulturalCanonEngine, 13KB), moral_panic_tracker (MoralPanicTracker, 13KB), religious_rationalization_engine (ReligiousRationalizationEngine, 13KB), socioreligious_reform_modeler (SocioreligiousReformModeler, 13KB), historical_phase_transitioner (HistoricalPhaseTransitioner, 13KB), taxation_state_evolver (TaxationStateEvolver, 11KB), confucian_bureaucracy_analyzer (10KB), heresy_control_simulator (10KB), weberian_logic_processor (WeberianLogicProcessor, 10KB)",
        "spec_only": True,
        "cross_hooks": ["content_sanitization_motion_engine", "policy_cascade_simulator", "narrative_frame_detector"],
    },
    "content_sanitization_motion_engine": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/content_sanitization_motion_intelligence/",
        "package": "content_sanitization_motion_engine",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["ContentSanitizationEngine", "ToSComplianceValidator", "ContradictionResolver", "CulturalMotionNormalizer", "SanitizationMode", "ContentType", "RiskLevel", "MotionIntensity", "ExplicitTermSanitizer", "InfographicOptimizer", "MotionTranslator", "PromptInjectionDefense", "SpellGuardCorrector", "CinematicFramer", "RhythmicIntensityMapper"],
        "layer": 2,
        "description": "Content sanitization + motion intelligence engine — engine (ContentSanitizationEngine, 15KB), tos_compliance_validator (ToSComplianceValidator, 12KB), contradiction_resolver (ContradictionResolver, 12KB), cultural_motion_normalizer (CulturalMotionNormalizer, 12KB), schemas (SanitizationMode/ContentType/RiskLevel/MotionIntensity, 12KB), explicit_term_sanitizer (ExplicitTermSanitizer, 11KB), infographic_optimizer (InfographicOptimizer, 11KB), motion_translator (MotionTranslator, 11KB), prompt_injection_defense (PromptInjectionDefense, 11KB), spellguard_corrector (SpellGuardCorrector, 10KB), cinematic_framer (CinematicFramer, 9KB), rhythmic_intensity_mapper (RhythmicIntensityMapper, 9KB)",
        "spec_only": True,
        "cross_hooks": ["comparative_religious_political_engine", "prompt_injection_defense", "tos_compliance_validator"],
    },
    "visual_design_intelligence_suite": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/visual_design_intelligence/",
        "package": "visual_design_intelligence_suite",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["GameCoverArtistAgent", "RetroApparelDesigner", "ConditionalRuleEngine", "CulturalCallback", "CulturalCallbackLibrary", "VisualDesignEngine", "VisualDesignKnowledgeBase", "FuzzyLogicProcessor", "MaterialConstraintValidator", "MultiFormatExporter", "StyleConfidenceScorer", "ColorwayCategory", "MaterialType", "DesignEra", "ColorPaletteOptimizer", "MotifCompositionEngine", "TextureTreatmentAgent", "TypographyStylerAgent"],
        "layer": 2,
        "description": "Visual design intelligence suite — game_cover_artist (GameCoverArtistAgent, 18KB), retro_apparel_designer (RetroApparelDesigner, 12KB), conditional_rule_engine (ConditionalRuleEngine, 12KB), cultural_callback_library (CulturalCallback/CulturalCallbackLibrary, 10KB), engine (VisualDesignEngine, 9KB), knowledge_base (VisualDesignKnowledgeBase, 9KB), fuzzy_logic_processor (FuzzyLogicProcessor, 9KB), material_constraint_validator (MaterialConstraintValidator, 9KB), multi_format_exporter (MultiFormatExporter, 8KB), style_confidence_scorer (StyleConfidenceScorer, 8KB), schemas (ColorwayCategory/MaterialType/DesignEra/DropSeries, 8KB), plus color/motif/texture/typography sub-engines",
        "spec_only": True,
        "cross_hooks": ["combat_animation_intelligence", "game_design_intelligence_engine", "visual_design_intelligence_suite"],
    },
    "combat_animation_intelligence": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/combat_animation_intelligence/",
        "package": "combat_animation_intelligence",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["CombatAnimationEngine", "CombatKnowledgeBase", "Palette", "Silhouette", "MotionRules", "HitDesign", "MovesetComposer", "FormationValidator", "FrameTimingEngine", "PaletteManager", "SpriteAnimationCompiler", "AnimationSequencer", "BattleChoreographer", "CombatFormationDesigner", "FightingStyleAnalyzer", "StyleBlender"],
        "layer": 2,
        "description": "Combat animation intelligence — combat_engine (CombatAnimationEngine, 12KB), knowledge_base (CombatKnowledgeBase, 10KB), combat_schema (Palette/Silhouette/MotionRules/HitDesign, 5KB), moveset_composer (MovesetComposer, 4KB), formation_validator (FormationValidator, 3KB), frame_timing (FrameTimingEngine, 3KB), palette_manager (PaletteManager, 3KB), sprite_compiler (SpriteAnimationCompiler, 3KB), animation_sequencer (AnimationSequencer, 2KB), battle_choreographer (BattleChoreographer, 2KB), formation_designer (CombatFormationDesigner, 2KB), style_analyzer/blender (FightingStyleAnalyzer/StyleBlender, 2KB each)",
        "spec_only": True,
        "cross_hooks": ["visual_design_intelligence_suite", "game_design_intelligence_engine", "sprite_compiler"],
    },
    "game_design_intelligence_engine": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/game_design_intelligence/",
        "package": "game_design_intelligence_engine",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["GameDesignEngine", "ConsoleEra", "GameGenre", "ConsoleHardwareSpec", "ProceduralConfig", "GameDesignAdvisor", "GameDesignKnowledgeBase", "GameFeelOptimizer", "ProceduralContentGenerator", "HardwareSpecAnalyzer", "GDDCompiler"],
        "layer": 2,
        "description": "Game design intelligence engine — game_engine (GameDesignEngine, 14KB), game_schema (ConsoleEra/GameGenre/ConsoleHardwareSpec/ProceduralConfig, 11KB), design_advisor (GameDesignAdvisor, 7KB), knowledge_base (GameDesignKnowledgeBase, 7KB), feel_optimizer (GameFeelOptimizer, 5KB), procedural_generator (ProceduralContentGenerator, 4KB), hardware_analyzer (HardwareSpecAnalyzer, 2KB), gdd_compiler (GDDCompiler, 2KB)",
        "spec_only": True,
        "cross_hooks": ["combat_animation_intelligence", "physics_math_intelligence", "gdd_compiler"],
    },
    "physics_math_intelligence": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/physics_math_intelligence/",
        "package": "physics_math_intelligence",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["PhysicsMathEngine", "AABB", "Circle", "CollisionDetector", "BSPTree", "RigidBody2D", "ScreenShakeData", "DynamicsEngine", "JumpArc", "ParabolicMotion", "KinematicsEngine", "Vector2D", "Vector3D", "Matrix3x3", "Interpolation"],
        "layer": 2,
        "description": "Physics + math intelligence engine — engine (PhysicsMathEngine, 9KB), collision (AABB/Circle/CollisionDetector/BSPTree, 10KB), dynamics (RigidBody2D/ScreenShakeData/DynamicsEngine, 8KB), kinematics (JumpArc/ParabolicMotion/KinematicsEngine, 8KB), vector_math (Vector2D/Vector3D/Matrix3x3/Interpolation, 7KB). Full 2D game physics: AABB+circle collision, BSP trees, rigid bodies, screen shake, jump arc math, parabolic motion, vector/matrix ops",
        "spec_only": True,
        "cross_hooks": ["game_design_intelligence_engine", "combat_animation_intelligence", "collision"],
    },
    "memoir_session_engine": {
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/MEMOIR/",
        "package": "memoir_session_engine",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["NarrativeCompiler", "ChapterSession", "SessionManager", "TonePreset", "ToneProfile", "ToneEngine", "MemoryFragment", "MemoryProcessor", "LLMAdapter", "OpenAIAdapter", "AnthropicAdapter", "OllamaAdapter"],
        "layer": 2,
        "description": "Memoir session engine (mayskull-edition variant) — narrative_compiler (NarrativeCompiler, 10KB), session_manager (ChapterSession/SessionManager, 10KB), tone_engine (TonePreset/ToneProfile/ToneEngine, 10KB), memory_processor (MemoryFragment/MemoryProcessor, 9KB), llm_integration (LLMAdapter/OpenAIAdapter/AnthropicAdapter/OllamaAdapter, 8KB). Distinct from Phase 16 memoir_narrative_engine (layer_6_domains) — this version adds multi-LLM adapters and session lifecycle management.",
        "spec_only": True,
        "cross_hooks": ["memoir_narrative_engine", "session_manager", "tone_engine"],
    },
    # ── Phase 19: Blender Suite + GameMaker + Vintage Machine + Demo Framework + Living Docs ──
    "blender_agent_core": {
        "id": "blender_agent_core",
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/blender_agent/core/",
        "package": "blender_agent_core",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["BlenderAgent", "AgentState", "ExecutionContext", "ExecutionResult", "CacheManager", "HeadlessExecutor", "SecurePathValidator", "SafeScriptGenerator", "BoundedParameterValidator"],
        "layer": 2,
        "cross_hooks": ["blender_modules_suite", "blender_orchestrator"],
    },
    "blender_modules_suite": {
        "id": "blender_modules_suite",
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/blender_agent/modules/",
        "package": "blender_modules_suite",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["AnimationModule", "AssetImportModule", "AssetQALintModule", "CameraRigBuilder", "DatasetCaptureModule", "GroundTruthEmitter", "ExternalMeshIngestModule", "GISTerrainModule", "PixelSynthCaptureModule", "PoseLibraryModule", "RenderModule", "UnrealExportModule"],
        "layer": 2,
        "cross_hooks": ["blender_agent_core", "blender_orchestrator"],
    },
    "blender_orchestrator": {
        "id": "blender_orchestrator",
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/blender_agent/orchestrator/",
        "package": "blender_orchestrator",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["DAGExecutor", "DAGPlanner", "IntentParser", "FailureHandler", "AuditReportGenerator", "TimelineRecorder", "AssetLineageTracker", "FingerprintGenerator", "DeterminismVerifier", "ModuleExecutor", "CheckpointManager"],
        "layer": 2,
        "cross_hooks": ["blender_agent_core", "blender_modules_suite"],
    },
    "gamemaker_agent_suite": {
        "id": "gamemaker_agent_suite",
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/gamemaker_agent/",
        "package": "gamemaker_agent_suite",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["GmAiEngine", "GmCombatEngine", "GmCoreGmlEngine", "GmCoreEventsEngine", "GmCoreProjectEngine", "GmCoreRoomsEngine", "GmCoreSpritesEngine", "GmCoreObjectsEngine", "GmMovementEngine"],
        "layer": 2,
        "cross_hooks": ["blender_orchestrator", "game_design_intelligence_engine"],
    },
    "vintage_machine_marketplace": {
        "id": "vintage_machine_marketplace",
        "path": "layer_5_platforms/frameworks/mayskull-edition/agents/vintage_machine/",
        "package": "vintage_machine_marketplace",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["PlatformPolicy", "ListingPack", "CompsResult"],
        "layer": 2,
        "cross_hooks": ["gamemaker_agent_suite"],
    },
    "framework_demo_orchestration": {
        "id": "framework_demo_orchestration",
        "path": "layer_5_platforms/frameworks/demo_scripts/",
        "package": "framework_demo_orchestration",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["OrchestrationPhase", "PhaseResult", "MockLLMProvider"],
        "layer": 2,
        "cross_hooks": ["cognitive_reasoning_adapter_suite", "strategic_decision_integration"],
    },
    "living_docs_system": {
        "id": "living_docs_system",
        "path": "layer_5_platforms/frameworks/living_docs/",
        "package": "living_docs_system",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["CLI", "DecisionTracker", "Decision", "DocumentSection", "GenerateCommand", "AnalyzeCommand", "HealthCommand", "LivingDocs", "LogAnalyzer", "SchemaAnalyzer", "HealthMonitor", "NotionSync"],
        "layer": 2,
        "cross_hooks": ["framework_demo_orchestration", "decision_tracker"],
    },
    # ── Phase 20: GameDev System + VSCode Bridge + CodeSkull IDE ──
    "gamedev_engines_suite": {
        "id": "gamedev_engines_suite",
        "path": "layer_4_engines/mayskull-edition/agents/gamedev_system/engines/",
        "package": "gamedev_engines_suite",
        "layer_dir": "layer_4_engines",
        "entry_classes": [
            "GameMakerImplementationEngine", "GMLScript", "GMLGenerator", "ProjectScaffolder",
            "ObjectMapper", "GmAiEngine", "GmCombatEngine", "GmCoreGmlEngine",
            "GmCoreEventsEngine", "GmCoreProjectEngine",
        ],
        "layer": 2,
        "cross_hooks": ["gamemaker_agent_suite", "gamedev_intelligence"],
    },
    "gamedev_intelligence": {
        "id": "gamedev_intelligence",
        "path": "layer_4_engines/mayskull-edition/agents/gamedev_system/intelligence/",
        "package": "gamedev_intelligence",
        "layer_dir": "layer_4_engines",
        "entry_classes": [
            "AnimationSequencer", "BattleChoreographer", "CombatFormationDesigner",
            "HitboxCalculator", "MovesetComposer", "FightingStyleAnalyzer",
            "StyleBlender", "CombatAnimationEngine",
        ],
        "layer": 2,
        "cross_hooks": ["gamedev_engines_suite", "gamedev_integrations"],
    },
    "gamedev_integrations": {
        "id": "gamedev_integrations",
        "path": "layer_4_engines/mayskull-edition/agents/gamedev_system/integrations/",
        "package": "gamedev_integrations",
        "layer_dir": "layer_4_engines",
        "entry_classes": [
            "EngineType", "IntelligenceType", "GameConcept",
            "EngineImplementation", "GameDevIntegrationMaster",
        ],
        "layer": 2,
        "cross_hooks": ["gamedev_engines_suite", "gamedev_intelligence"],
    },
    "vscode_mayskull_bridge": {
        "id": "vscode_mayskull_bridge",
        "path": "layer_5_platforms/mayskull-edition/vscode-main/",
        "package": "vscode_mayskull_bridge",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["MayskullBridge"],
        "layer": 2,
        "cross_hooks": ["codeskull_agent_backend", "framework_demo_orchestration"],
    },
    "codeskull_agent_backend": {
        "id": "codeskull_agent_backend",
        "path": "layer_5_platforms/CodeSkull_IDE/backend/",
        "package": "codeskull_agent_backend",
        "layer_dir": "layer_5_platforms",
        "entry_classes": [
            "A11yAgent", "ApiDocAgent", "ArchitectAgent", "AuditAgent",
            "BenchmarkAgent", "CodeAnalysisAgent", "ContextAgent",
            "DebuggingAgent", "DocumentationAgent", "ExplainerAgent",
        ],
        "layer": 2,
        "cross_hooks": ["codeskull_intelligence_core", "vscode_mayskull_bridge"],
    },
    "codeskull_intelligence_core": {
        "id": "codeskull_intelligence_core",
        "path": "layer_5_platforms/CodeSkull_IDE/",
        "package": "codeskull_intelligence_core",
        "layer_dir": "layer_5_platforms",
        "entry_classes": [
            "ContextIntelligence", "IntentEngine", "ExecutionEngine",
            "MemorySystem", "IntentRouter", "ContextBuilder",
        ],
        "layer": 2,
        "cross_hooks": ["codeskull_agent_backend", "memory_system"],
    },
    # ── Phase 21: Intelligence Modules + MaySkull Core + S-Tier + Veritaxis + Old Frameworks + GameDev Extras ──
    "combat_animation_intel": {
        "id": "combat_animation_intel",
        "path": "layer_4_engines/mayskull-edition/agents/combat_animation_intelligence/",
        "package": "combat_animation_intel",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AnimationSequencer", "BattleChoreographer", "CombatFormationDesigner",
                          "HitboxCalculator", "MovesetComposer", "FightingStyleAnalyzer",
                          "StyleBlender", "CombatAnimationEngine", "HitDesign", "MoveSet"],
        "layer": 2,
        "cross_hooks": ["gamedev_intelligence", "gamedev_engines_suite"],
    },
    "religious_political_intel": {
        "id": "religious_political_intel",
        "path": "layer_4_engines/mayskull-edition/agents/comparative_religious_political_intelligence/",
        "package": "religious_political_intel",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["ComparativeCivilizationMapper", "ConfucianBureaucracyAnalyzer",
                          "CulturalCanonEngine", "HeresyControlSimulator", "MoralPanicTracker",
                          "ReligiousRationalizationEngine", "ComparativeReligiousPoliticalEngine",
                          "HistoricalPhaseTransitioner", "NarrativeFrameDetector", "PolicyCascadeSimulator",
                          "WeberianLogicProcessor"],
        "layer": 2,
        "cross_hooks": ["veritaxis_intelligence_suite", "old_frameworks_cognition"],
    },
    "content_sanitization_intel": {
        "id": "content_sanitization_intel",
        "path": "layer_4_engines/mayskull-edition/agents/content_sanitization_motion_intelligence/",
        "package": "content_sanitization_intel",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["CinematicFramer", "ExplicitTermSanitizer", "InfographicOptimizer",
                          "MotionTranslator", "SpellGuardCorrector", "ToSComplianceValidator",
                          "ContentSanitizationEngine", "PromptInjectionDefense",
                          "RhythmicIntensityMapper"],
        "layer": 2,
        "cross_hooks": ["visual_design_intel", "veritaxis_intelligence_suite"],
    },
    "game_design_intel": {
        "id": "game_design_intel",
        "path": "layer_4_engines/mayskull-edition/agents/game_design_intelligence/",
        "package": "game_design_intel",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["GameDesignAdvisor", "MMOEconomyBalancer", "GameFeelOptimizer",
                          "HardwareSpecAnalyzer", "NarrativeSpaceDesigner", "ProceduralContentGenerator",
                          "RetroConsoleAuthenticator", "VisualStyleTranslator", "GameDesignEngine"],
        "layer": 2,
        "cross_hooks": ["gamedev_intelligence", "gamemaker_agent_suite"],
    },
    "physics_math_intel": {
        "id": "physics_math_intel",
        "path": "layer_4_engines/mayskull-edition/agents/physics_math_intelligence/",
        "package": "physics_math_intel",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["Vector2D", "Vector3D", "Matrix3x3", "Interpolation", "BezierCurve",
                          "PhysicsMathEngine", "CollisionDetector", "RigidBody2D",
                          "DynamicsEngine", "JumpArc"],
        "layer": 2,
        "cross_hooks": ["gamedev_intelligence", "gamedev_engines_suite"],
    },
    "visual_design_intel": {
        "id": "visual_design_intel",
        "path": "layer_4_engines/mayskull-edition/agents/visual_design_intelligence/",
        "package": "visual_design_intel",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["ColorPaletteOptimizer", "GameCoverArtistAgent", "MotifCompositionEngine",
                          "RetroApparelDesigner", "StyleConfidenceScorer", "TextureTreatmentAgent",
                          "TypographyStylerAgent", "VisualDesignEngine", "FuzzyLogicProcessor"],
        "layer": 2,
        "cross_hooks": ["game_design_intel", "content_sanitization_intel"],
    },
    "mayskull_core_modules": {
        "id": "mayskull_core_modules",
        "path": "layer_5_platforms/MaySkull_Core/mayskull/",
        "package": "mayskull_core_modules",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["RetrievalStrategy", "AdvancedRAGAdapter", "BaseAdapter",
                          "AsyncAdapterMixin", "CachingAdapterMixin",
                          "CircuitBreaker", "TokenBucketLimiter", "ProviderGateway",
                          "MemoryRouter", "ChatRuntime", "TaskAgent", "ReActAgent",
                          "WorkspaceContext", "MultimodalOrchestrator"],
        "layer": 3,
        "cross_hooks": ["s_tier_llm_core_engine", "frameworks_integrations", "codeskull_agent_backend"],
    },
    "mayskull_scripts_tools": {
        "id": "mayskull_scripts_tools",
        "path": "layer_5_platforms/MaySkull_Core/scripts/",
        "package": "mayskull_scripts_tools",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["GenreAudioDataset", "DriftDetector", "EvalLoop",
                          "MetricsCollector", "LLMTracer"],
        "layer": 2,
        "cross_hooks": ["mayskull_core_modules"],
    },
    "s_tier_llm_core_engine": {
        "id": "s_tier_llm_core_engine",
        "path": "layer_4_engines/S_TIER_LLM_CORE/",
        "package": "s_tier_llm_core_engine",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["BaseAgent", "AgentConfig", "AgentState", "CircuitBreaker",
                          "CircuitBreakerConfig", "ContentModerator", "ConfidenceCalibrator",
                          "CognitiveFallbackSystem", "CognitiveProviderGateway",
                          "ProviderGateway", "InjectionDetector"],
        "layer": 1,
        "cross_hooks": ["mayskull_core_modules", "s_tier_agents_governance"],
    },
    "s_tier_agents_governance": {
        "id": "s_tier_agents_governance",
        "path": "layer_4_engines/S_TIER_LLM_CORE/governance/",
        "package": "s_tier_agents_governance",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AgentCollaborationSystem", "AgentGovernanceSystem",
                          "AgentLifecycleSystem", "AgentRegistry", "AgentReputationSystem",
                          "AgentCoordinator", "AgentCoordinator", "IdentityRouter",
                          "CryptographicIdentityEngine", "APIKeyManager"],
        "layer": 2,
        "cross_hooks": ["s_tier_llm_core_engine", "s_tier_memory_learning"],
    },
    "s_tier_memory_learning": {
        "id": "s_tier_memory_learning",
        "path": "layer_4_engines/S_TIER_LLM_CORE/memory/",
        "package": "s_tier_memory_learning",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AgentMemory", "ConsolidationEngine", "MemoryConfig",
                          "FailureLearningEngine", "RoutingLearningEngine",
                          "SemanticCache", "ContextualCompressor", "IntelligentGateway",
                          "ModelRegistry", "PricingEngine", "EconomicRouter",
                          "PluginManifest", "PluginHook"],
        "layer": 2,
        "cross_hooks": ["s_tier_agents_governance", "mayskull_core_modules"],
    },
    "s_tier_civilization_suite": {
        "id": "s_tier_civilization_suite",
        "path": "layer_4_engines/S_TIER_LLM_CORE/S_TIER_AGENT_CIVILIZATION/",
        "package": "s_tier_civilization_suite",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["ArbitrationRules", "ConflictPattern", "AuditArchive",
                          "ForensicsQuery", "AuditLogger", "ReportGenerator",
                          "CoordinationEngine", "DiscoveredNode", "AlignmentGuard",
                          "AlignmentConstraintEngine", "AgentTestResult"],
        "layer": 3,
        "cross_hooks": ["s_tier_agents_governance", "s_tier_llm_core_engine"],
    },
    "frameworks_integrations": {
        "id": "frameworks_integrations",
        "path": "layer_4_engines/frameworks/integrations/",
        "package": "frameworks_integrations",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["BayesianHypothesis", "BayesianStats", "BayesianConfidenceAdapter",
                          "CausalAnalysisResult", "CausalConfig"],
        "layer": 2,
        "cross_hooks": ["mayskull_core_modules", "s_tier_llm_core_engine"],
    },
    "xcoder_agent": {
        "id": "xcoder_agent",
        "path": "layer_4_engines/frameworks/xcoder/",
        "package": "xcoder_agent",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["XcoderAgent", "PortingOrchestrator", "PortingPlanner",
                          "SourceAnalyzer", "DependencyMapper", "CodePatternDetector",
                          "ComplexityEstimator"],
        "layer": 2,
        "cross_hooks": ["s_tier_agents_governance", "codeskull_agent_backend"],
    },
    "veritaxis_core_agents": {
        "id": "veritaxis_core_agents",
        "path": "layer_5_platforms/Veritaxis/core/agents/",
        "package": "veritaxis_core_agents",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["SamplingOptions", "FluxParams", "FluxLoraWrapper",
                          "AutoEncoderParams", "AttnBlock", "ResnetBlock"],
        "layer": 3,
        "cross_hooks": ["s_tier_llm_core_engine", "veritaxis_intelligence_suite"],
    },
    "veritaxis_intelligence_suite": {
        "id": "veritaxis_intelligence_suite",
        "path": "layer_5_platforms/Veritaxis/core/",
        "package": "veritaxis_intelligence_suite",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["CredibilityEngine", "CitationNetwork", "GeopoliticalImpactScorer",
                          "InfoWarPatternMatcher", "EntityExtractor", "EntityResolver",
                          "GraphWriter", "FLXDetector", "StrongmanDetector",
                          "NarrativeAlerts", "NarrativeFrame", "FeedScheduler",
                          "DOELayer", "DistributiveAgent", "OrchestrativeAgent",
                          "ExecutiveAgent"],
        "layer": 2,
        "cross_hooks": ["veritaxis_core_agents", "veritaxis_rag_pipeline"],
    },
    "veritaxis_rag_pipeline": {
        "id": "veritaxis_rag_pipeline",
        "path": "layer_5_platforms/Veritaxis/core/rag/",
        "package": "veritaxis_rag_pipeline",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["SelfPromptingAgent", "LearningExperience", "KnowledgeGap",
                          "AgentAction", "AgentRole"],
        "layer": 2,
        "cross_hooks": ["veritaxis_intelligence_suite", "mayskull_core_modules"],
    },
    "old_frameworks_decision_os": {
        "id": "old_frameworks_decision_os",
        "path": "layer_4_engines/old_frameworks/decision_operating_system/",
        "package": "old_frameworks_decision_os",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["DefenseOrchestrator", "ConflictDetector", "AuditRecorder",
                          "Assumption", "FailureClassifier", "LogicCompiler", "ASTConfig",
                          "ContractAssumption"],
        "layer": 1,
        "cross_hooks": ["s_tier_llm_core_engine", "old_frameworks_agent_stack"],
    },
    "old_frameworks_logic_ingest": {
        "id": "old_frameworks_logic_ingest",
        "path": "layer_4_engines/old_frameworks/universal_logic_system_generator/",
        "package": "old_frameworks_logic_ingest",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AdvancedIngestionEngine", "CompilationPhase", "UniversalIngestor",
                          "AIEnrichmentEngine", "NamedEntityRecognizer", "ImageCaptioner",
                          "ConsoleConfig", "SpriteDataset"],
        "layer": 1,
        "cross_hooks": ["mayskull_core_modules", "old_frameworks_cognition"],
    },
    "old_frameworks_agent_stack": {
        "id": "old_frameworks_agent_stack",
        "path": "layer_4_engines/old_frameworks/autonomous_coding_agent/",
        "package": "old_frameworks_agent_stack",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AutonomousAgent", "AdvancedKnowledgeBase", "BoundaryViolationError",
                          "EscalationRule", "DisagreementProtocol", "KnowledgeBoundary",
                          "ScopeOfAuthority", "ArchitectureDocumenter", "LicenseToken"],
        "layer": 2,
        "cross_hooks": ["s_tier_agents_governance", "old_frameworks_decision_os"],
    },
    "old_frameworks_cognition": {
        "id": "old_frameworks_cognition",
        "path": "layer_4_engines/old_frameworks/thinking_module/",
        "package": "old_frameworks_cognition",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["ThinkingModule", "CompositeThinkingModule", "ThinkingMeshOrchestrator",
                          "ThinkingAPI", "BeliefState", "ConfidenceCalibrator",
                          "AuditLogger", "ConfidenceEvaluator", "ErrorDetector",
                          "LiveDocumentationEngine", "SystemAuditor"],
        "layer": 2,
        "cross_hooks": ["old_frameworks_agent_stack", "self_reflection"],
    },
    "sprite_sheet_parser": {
        "id": "sprite_sheet_parser",
        "path": "layer_4_engines/gamedev/sprite_sheet_parser/",
        "package": "sprite_sheet_parser",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["PixelArtIdentitySystem", "PixelFXEngine", "SpriteSheetMaker",
                          "PixelArtEditor", "AnimationEditor", "BackendAPI"],
        "layer": 2,
        "cross_hooks": ["gamedev_engines_suite", "visual_design_intel"],
    },

    # ── Phase 22: GameDev Engine Agents ──────────────────────────────────────
    "blender_agent_suite": {
        "id": "blender_agent_suite",
        "path": "layer_4_engines/gamedev/blender_agent/",
        "package": "blender_agent_suite",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["EngineType", "JobStatus", "IntentRequest", "ExportRequest",
                          "SpriteRequest", "TerrainRequest", "DatasetRequest", "JobResponse"],
        "layer": 2,
        "cross_hooks": ["gamedev_intelligence", "visual_design_intel", "combat_animation_intel"],
    },
    "unity_agent_suite": {
        "id": "unity_agent_suite",
        "path": "layer_4_engines/gamedev/unity_agent/",
        "package": "unity_agent_suite",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["Unity6Engine", "UnityAdvancedMechanicsEngine", "Unity6AnimationGenerator",
                          "Unity6GraphicsGenerator", "Unity6PhysicsGenerator", "Unity6RenderingGenerator",
                          "MechanicsConfig", "MechanicsResult"],
        "layer": 2,
        "cross_hooks": ["gamedev_engines_suite", "gamedev_intelligence", "physics_math_intel"],
    },
    "unreal_godot_agent_suite": {
        "id": "unreal_godot_agent_suite",
        "path": "layer_4_engines/gamedev/unreal_agent/",
        "package": "unreal_godot_agent_suite",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["UnrealCoreInfrastructureGenerator", "UnrealGameplayAbilitySystemGenerator",
                          "AiEngine", "CombatEngine", "AudioEngine", "CameraEngine"],
        "layer": 2,
        "cross_hooks": ["gamedev_engines_suite", "unity_agent_suite", "physics_math_intel"],
    },
    "gamedev_system_core": {
        "id": "gamedev_system_core",
        "path": "layer_4_engines/gamedev/gamedev_system/",
        "package": "gamedev_system_core",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["GameMakerImplementationEngine", "GMLScript", "GMLGenerator",
                          "ProjectScaffolder", "ObjectPattern", "ObjectMapping",
                          "ObjectMapper", "GmAiEngine"],
        "layer": 2,
        "cross_hooks": ["gamedev_intelligence", "gamedev_engines_suite", "s_tier_llm_core_engine"],
    },

    # ── Phase 22 Group C: MaySkull Workspace ─────────────────────────────────
    "mayskull_coding_agents": {
        "id": "mayskull_coding_agents",
        "path": "layer_4_engines/mayskull_workspace/coding_agents/",
        "package": "mayskull_coding_agents",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["ArchitectureEnforcer", "CodeChange", "AuthoredCode", "CodeAuthor",
                          "IntegrationResult", "CodeIntegrator", "FilePlan",
                          "ExecutionPlan", "CodePlanner", "Colors"],
        "layer": 2,
        "cross_hooks": ["codeskull_agent_backend", "mayskull_core_modules", "s_tier_llm_core_engine"],
    },
    "mayskull_core_system": {
        "id": "mayskull_core_system",
        "path": "layer_4_engines/mayskull_workspace/core_system/",
        "package": "mayskull_core_system",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AccessibilityAgent", "AgentDispatcher", "AgentManager", "AgentState",
                          "AgentRegistry", "AIDecisionAgent", "APIKeyHasher",
                          "UserAuthManager", "MaySkullRequest", "MaySkullResponse"],
        "layer": 2,
        "cross_hooks": ["mayskull_coding_agents", "mayskull_core_modules", "codeskull_agent_backend"],
    },
    "mayskull_services": {
        "id": "mayskull_services",
        "path": "layer_4_engines/mayskull_workspace/services/",
        "package": "mayskull_services",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AdaptiveDocumentChunker", "AdvancedIntelligenceLayer", "ChatRequest",
                          "ChatResponse", "PromptRequest", "ControlRequest",
                          "DocumentChunk", "ChunkMetadata", "ChunkType", "ContentComplexity"],
        "layer": 2,
        "cross_hooks": ["mayskull_core_system", "mayskull_core_modules", "rag_system"],
    },
    "mayskull_pixel_synth": {
        "id": "mayskull_pixel_synth",
        "path": "layer_4_engines/mayskull_workspace/pixel_synth/",
        "package": "mayskull_pixel_synth",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AgentChainBridge", "AgentAuthorityTier", "MotionValidatorAgent",
                          "LoopQualityAgent", "MotionSelectorAgent", "AgentSpec",
                          "AgentContext", "AgentDecision", "DecisionType", "InvocationPoint"],
        "layer": 2,
        "cross_hooks": ["visual_design_intel", "blender_agent_suite", "mayskull_core_system"],
    },

    # ── Phase 22 Group B: Old Frameworks (New-Only) ──────────────────────────
    "old_frameworks_scaffold": {
        "id": "old_frameworks_scaffold",
        "path": "layer_4_engines/old_frameworks/universal_system_scafffold/",
        "package": "old_frameworks_scaffold",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["OrderRequest", "CircuitState", "CircuitBreaker"],
        "layer": 1,
        "cross_hooks": ["old_frameworks_decision_os", "old_frameworks_agent_stack", "graceful_degradation"],
    },
    "old_frameworks_llm_logic": {
        "id": "old_frameworks_llm_logic",
        "path": "layer_4_engines/old_frameworks/llm_logic/",
        "package": "old_frameworks_llm_logic",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["AlgebraicAxiom", "BinaryOperation", "AlgebraicStructure",
                          "AbstractAlgebraModule", "FieldAutomorphism", "GaloisGroup",
                          "GaloisCorrespondence", "SolvableGroup", "Identity", "Inverse"],
        "layer": 1,
        "cross_hooks": ["old_frameworks_decision_os", "old_frameworks_cognition", "s_tier_llm_core_engine"],
    },
    "old_frameworks_agent_extras": {
        "id": "old_frameworks_agent_extras",
        "path": "layer_4_engines/old_frameworks/agent_framework/",
        "package": "old_frameworks_agent_extras",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["ActionType", "EscalationLevel", "AgentCapability", "AgentRestriction",
                          "EscalationRule", "DisagreementProtocol", "BoundaryViolationError",
                          "AgentRoleBoundary", "ModelTier", "DisagreementType"],
        "layer": 2,
        "cross_hooks": ["old_frameworks_agent_stack", "old_frameworks_cognition", "old_frameworks_decision_os"],
    },
    "old_frameworks_toolchain": {
        "id": "old_frameworks_toolchain",
        "path": "layer_4_engines/old_frameworks/documentation_framework/",
        "package": "old_frameworks_toolchain",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["DecisionStatus", "ImpactArea", "Assumption", "Decision",
                          "DecisionTracker", "DocumentationSection", "SystemDocumentation",
                          "LiveDocumentationEngine", "LogLevel", "AnomalyType"],
        "layer": 2,
        "cross_hooks": ["old_frameworks_cognition", "old_frameworks_agent_stack", "living_docs"],
    },

    # ── Phase 22 Group E: Extracted Reference Libraries ──────────────────────
    "extracted_llava": {
        "id": "extracted_llava",
        "path": "layer_4_engines/extracted/LLaVA-main/",
        "package": "extracted_llava",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["SeparatorStyle", "Conversation", "EvalAIAnswerProcessor",
                          "TextVQAAccuracyEvaluator", "STVQAAccuracyEvaluator",
                          "STVQAANLSEvaluator", "LlavaConfig", "LlavaLlamaModel",
                          "LlavaLlamaForCausalLM", "CustomDataset"],
        "layer": 1,
        "cross_hooks": ["mayskull_multimodal_core", "visual_design_intel", "s_tier_llm_core_engine"],
    },
    "extracted_n8n": {
        "id": "extracted_n8n",
        "path": "layer_4_engines/extracted/n8n-master/",
        "package": "extracted_n8n",
        "layer_dir": "layer_4_engines",
        "entry_classes": ["HealthCheckConfig", "SecurityConfig", "SentryConfig",
                          "TaskRunnerConfig", "ConfigurationError", "InvalidPipeMsgContentError",
                          "SecurityViolationError", "TaskCancelledError", "TaskKilledError"],
        "layer": 2,
        "cross_hooks": ["workflow_orchestration", "old_frameworks_agent_stack", "itt_engine"],
    },
    "extracted_continue": {
        "id": "extracted_continue",
        "path": "layer_5_platforms/extracted/continue-main/",
        "package": "extracted_continue",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["Item", "RandomBody", "DefaultApi", "ApiClient",
                          "ApiResponse", "HostSettingVariable", "HostSetting",
                          "Configuration", "OpenApiException", "ApiTypeError"],
        "layer": 2,
        "cross_hooks": ["vscode_mayskull_bridge", "codeskull_agent_backend", "mayskull_core"],
    },
    "extracted_claude_code": {
        "id": "extracted_claude_code",
        "path": "layer_5_platforms/extracted/claude-code-main/",
        "package": "extracted_claude_code",
        "layer_dir": "layer_5_platforms",
        "entry_classes": ["Condition", "Rule", "RuleEngine"],
        "layer": 2,
        "cross_hooks": ["vscode_mayskull_bridge", "codeskull_agent_backend", "s_tier_agents_governance"],
    },

    "veritaxis_extraction_agents": {
        "id": "veritaxis_extraction_agents",
        "path": "layer_5_platforms/Veritaxis/agents/extraction/",
        "package": "veritaxis_extraction_agents",
        "description": "7 OSINT extraction agents (collectors, entity/event/relation extraction, document embedding)",
        "agents": ['osint_collectors', 'entity_extractor', 'event_extractor', 'relation_extractor', 'data_ingest_engine', 'temporal_parser', 'document_embedder'],
        "cross_hooks": ['veritaxis_intelligence_suite', 'veritaxis_rag_pipeline'],
    },

    "veritaxis_reasoning_agents": {
        "id": "veritaxis_reasoning_agents",
        "path": "layer_5_platforms/Veritaxis/agents/reasoning/",
        "package": "veritaxis_reasoning_agents",
        "description": "5 reasoning agents (fallacy detection, bias check, narrative classification, topic clustering)",
        "agents": ['fallacy_detector', 'bias_check', 'narrative_classifier', 'topic_clusterer', 'narrative_tracker'],
        "cross_hooks": ['veritaxis_extraction_agents', 'veritaxis_scoring_agents'],
    },

    "veritaxis_validation_agents": {
        "id": "veritaxis_validation_agents",
        "path": "layer_5_platforms/Veritaxis/agents/validation/",
        "package": "veritaxis_validation_agents",
        "description": "4 validation agents (input sanitization, safety kernel, entity/event resolution)",
        "agents": ['input_sanitizer', 'safety_kernel', 'entity_resolver', 'event_deduplicator'],
        "cross_hooks": ['veritaxis_extraction_agents', 'veritaxis_graph_agents'],
    },

    "veritaxis_scoring_agents": {
        "id": "veritaxis_scoring_agents",
        "path": "layer_5_platforms/Veritaxis/agents/scoring/",
        "package": "veritaxis_scoring_agents",
        "description": "5 scoring agents (credibility scoring, ESA audit, geopolitical impact, narrative/anomaly alerts)",
        "agents": ['credibility_engine', 'esa_audit', 'geopolitical_impact_scorer', 'narrative_alerts', 'anomaly_alerts'],
        "cross_hooks": ['veritaxis_reasoning_agents', 'veritaxis_orchestration_agents'],
    },

    "veritaxis_graph_agents": {
        "id": "veritaxis_graph_agents",
        "path": "layer_5_platforms/Veritaxis/agents/graph/",
        "package": "veritaxis_graph_agents",
        "description": "6 knowledge graph agents (graph write/query, ingest routing, feed scheduling, event graph construction)",
        "agents": ['graph_writer', 'graph_queries', 'ingest_router', 'feed_scheduler', 'stream_monitor', 'event_graph_writer'],
        "cross_hooks": ['veritaxis_validation_agents', 'veritaxis_orchestration_agents'],
    },

    "veritaxis_orchestration_agents": {
        "id": "veritaxis_orchestration_agents",
        "path": "layer_5_platforms/Veritaxis/agents/orchestration/",
        "package": "veritaxis_orchestration_agents",
        "description": "8 orchestration agents (pipeline coordination, multi-agent orchestration, tool registry, RAG, content generation)",
        "agents": ['intelligence_pipeline', 'unified_orchestrator', 'tool_registry', 'god_tier_orchestrator', 'enhanced_rag_service', 'content_generator', 'webhook_dispatcher', 'analysis_store'],
        "cross_hooks": ['veritaxis_graph_agents', 'veritaxis_scoring_agents', 'veritaxis_core_agents'],
    }
}


class CognitiveStack:
    """Unified access point for the Veritaxis Cognitive Stack.

    Provides lazy-loading of all 282 catalog modules (280 documented M-001..M-280 + 2 support entries) spanning L0-L14 + L2x Narrative Physics + L3x Cognitive Mechanics + S-Tier Enhanced Engines + Integration Composites + Runtime Layer + Builder Subsystem + AME-Mined Domain Intelligence + Phase 11 Corporate & Political Power Intelligence + Phase 12 Base Dir Intelligence & OSINT + Phase 13 ZNIE Middle East Intelligence + Phase 14 Forensic OSINT & Document Intelligence + Phase 15 Agent Runtime Frameworks & Cybersecurity Intelligence + Phase 16 Domain AI Engines & GameDev Studio + Phase 17 Cognitive Adapters & MaySkull Core & Audio Intelligence + Phase 18 ZNIE Extended + Political/Content/Visual/Combat/Game/Physics/Memoir Intelligence +
Phase 19 Blender Suite + GameMaker Agent + Vintage Machine + Demo Framework + Living Docs, with discovery,
    metadata, and Python import capabilities.
    """

    def __init__(self) -> None:
        self._repo_root = REPO_ROOT
        self._loaded: Dict[str, Any] = {}
        self._ensure_path()

    def _ensure_path(self) -> None:
        """Add repo root and parent to sys.path for package imports."""
        root_str = str(self._repo_root)
        if root_str not in sys.path:
            sys.path.insert(0, root_str)
        # Parent package (thinking_module/) needed for relative imports
        parent_str = str(self._repo_root.parent)
        if parent_str not in sys.path:
            sys.path.insert(0, parent_str)
        # Grandparent (module_bench/) for full package resolution
        grandparent_str = str(self._repo_root.parent.parent)
        if grandparent_str not in sys.path:
            sys.path.insert(0, grandparent_str)
        self._bootstrap_parent_packages()

    def _bootstrap_parent_packages(self) -> None:
        """Pre-register parent packages to enable relative imports
        without triggering broken parent __init__.py files."""
        import types
        # Register thinking_module as a namespace package (skip its __init__)
        if "thinking_module" not in sys.modules:
            pkg = types.ModuleType("thinking_module")
            pkg.__path__ = [str(self._repo_root.parent)]
            pkg.__package__ = "thinking_module"
            sys.modules["thinking_module"] = pkg
        # Register thinking_module.core
        if "thinking_module.core" not in sys.modules:
            core_path = self._repo_root.parent / "core"
            if core_path.is_dir():
                try:
                    spec = importlib.util.spec_from_file_location(
                        "thinking_module.core",
                        str(core_path / "__init__.py"),
                        submodule_search_locations=[str(core_path)],
                    )
                    if spec and spec.loader:
                        mod = importlib.util.module_from_spec(spec)
                        mod.__package__ = "thinking_module.core"
                        sys.modules["thinking_module.core"] = mod
                        spec.loader.exec_module(mod)
                except Exception:
                    pass
        # Register thinking_module.core.base
        if "thinking_module.core.base" not in sys.modules:
            base_file = self._repo_root.parent / "core" / "base.py"
            if base_file.is_file():
                try:
                    spec = importlib.util.spec_from_file_location(
                        "thinking_module.core.base",
                        str(base_file),
                    )
                    if spec and spec.loader:
                        mod = importlib.util.module_from_spec(spec)
                        mod.__package__ = "thinking_module.core"
                        sys.modules["thinking_module.core.base"] = mod
                        spec.loader.exec_module(mod)
                except Exception:
                    pass
        # Register thinking_module.thinking_types as this package
        if "thinking_module.thinking_types" not in sys.modules:
            pkg = types.ModuleType("thinking_module.thinking_types")
            pkg.__path__ = [str(self._repo_root)]
            pkg.__package__ = "thinking_module.thinking_types"
            sys.modules["thinking_module.thinking_types"] = pkg

    # ─── Module Loading ──────────────────────────────────────────────────

    def load(self, module_id: str) -> Any:
        """Import and return a module by its registry ID.

        Args:
            module_id: Key from MODULE_CATALOG (e.g., "decision_os", "geo_pol")

        Returns:
            The imported Python module, or None if import fails.
        """
        if module_id in self._loaded:
            return self._loaded[module_id]

        entry = MODULE_CATALOG.get(module_id)
        if entry is None:
            log.error("Unknown module_id: %s", module_id)
            return None

        # Spec-only modules have broken imports but valid documentation
        if entry.get("spec_only"):
            log.info("%s is spec-only (read %s/README.md)", module_id, entry["path"])
            return None

        package = entry.get("package")
        if package is None:
            # Layer 0 thinking files use relative imports (from ..core.base).
            # Register them as thinking_module.thinking_types.<stem> so that
            # '..' still resolves to thinking_module, regardless of physical location.
            module_file = entry.get("module_file", "")
            stem = Path(module_file).stem  # e.g. "quantum_thinking"
            qualified = f"thinking_module.thinking_types.{stem}"
            abs_file = self._repo_root / module_file
            try:
                spec = importlib.util.spec_from_file_location(
                    qualified,
                    str(abs_file),
                )
                if spec and spec.loader:
                    mod = importlib.util.module_from_spec(spec)
                    mod.__package__ = "thinking_module.thinking_types"
                    sys.modules[qualified] = mod
                    spec.loader.exec_module(mod)
                    self._loaded[module_id] = mod
                    return mod
            except Exception as e:
                log.warning("Could not import %s: %s", stem, e)
                return None

        # Package import: add the layer dir to sys.path so the package name
        # resolves without the layer_N_xxx prefix.
        # e.g. layer_2_intelligence/ is on path → "geo_pol" resolves directly.
        layer_dir = entry.get("layer_dir", entry["path"])
        layer_dir_abs = self._repo_root / layer_dir
        layer_dir_str = str(layer_dir_abs)
        if layer_dir_str not in sys.path:
            sys.path.insert(0, layer_dir_str)
        # Also add the specific module dir for packages that live deeper
        # (e.g. gde lives inside graceful_degradation_engine/)
        pkg_dir = self._repo_root / entry["path"]
        pkg_dir_str = str(pkg_dir)
        if pkg_dir_str not in sys.path and pkg_dir != layer_dir_abs:
            sys.path.insert(0, pkg_dir_str)

        try:
            mod = importlib.import_module(package)
            self._loaded[module_id] = mod
            return mod
        except (ImportError, TypeError, AttributeError, ValueError) as e:
            log.warning("Could not import %s: %s", package, e)
            return None

    def load_class(self, module_id: str, class_name: str) -> Optional[type]:
        """Import a specific class from a module.

        Args:
            module_id: Module registry ID
            class_name: Class name to extract

        Returns:
            The class object, or None if not found.
        """
        mod = self.load(module_id)
        if mod is None:
            return None
        return getattr(mod, class_name, None)

    # ─── Thinking Paradigms (Convenience) ────────────────────────────────

    @property
    def thinking(self) -> Any:
        """Access all 32 thinking paradigm classes via the root package."""
        if "_thinking" not in self._loaded:
            try:
                # Load all 4 thinking engines via the bootstrap loader
                # (layer_0_thinking/__init__.py exports all 32 classes)
                self.load("quantum_thinking")
                self.load("advanced_thinking")
                self.load("more_thinking")
                self.load("forensic_thinking")
                self.load("counterfactual_thinking")
                self.load("bayesian_thinking")
                # Pull classes from loaded modules
                qt = self._loaded.get("quantum_thinking")
                at = self._loaded.get("advanced_thinking")
                mt = self._loaded.get("more_thinking")
                ft = self._loaded.get("forensic_thinking")
                cft = self._loaded.get("counterfactual_thinking")
                bt = self._loaded.get("bayesian_thinking")
                CounterfactualThinkingModule = getattr(cft, "CounterfactualThinkingModule", None)
                CounterfactualWorld = getattr(cft, "CounterfactualWorld", None)
                BayesianThinkingModule = getattr(bt, "BayesianThinkingModule", None)
                BayesianHypothesis = getattr(bt, "BayesianHypothesis", None)
                QuantumThinkingModule = getattr(qt, "QuantumThinkingModule", None)
                QuantumBeliefState = getattr(qt, "QuantumBeliefState", None)
                CriticalThinkingModule = getattr(at, "CriticalThinkingModule", None)
                LateralThinkingModule = getattr(at, "LateralThinkingModule", None)
                SystemsThinkingModule = getattr(at, "SystemsThinkingModule", None)
                ProbabilisticThinkingModule = getattr(at, "ProbabilisticThinkingModule", None)
                BinaryThinkingModule = getattr(mt, "BinaryThinkingModule", None)
                RecursiveThinkingModule = getattr(mt, "RecursiveThinkingModule", None)
                DialecticalThinkingModule = getattr(mt, "DialecticalThinkingModule", None)
                AbductiveThinkingModule = getattr(mt, "AbductiveThinkingModule", None)
                AnalogicalThinkingModule = getattr(mt, "AnalogicalThinkingModule", None)
                SpectrumThinkingModule = getattr(ft, "SpectrumThinkingModule", None)
                NodalThinkingModule = getattr(ft, "NodalThinkingModule", None)
                TemporalThinkingModule = getattr(ft, "TemporalThinkingModule", None)
                EthicalThinkingModule = getattr(ft, "EthicalThinkingModule", None)
                HiveMindThinkingModule = getattr(ft, "HiveMindThinkingModule", None)
                RelationalThinkingModule = getattr(ft, "RelationalThinkingModule", None)
                TributaryThinkingModule = getattr(ft, "TributaryThinkingModule", None)
                ModularThinkingModule = getattr(ft, "ModularThinkingModule", None)
                InterdisciplinaryThinkingModule = getattr(ft, "InterdisciplinaryThinkingModule", None)
                CausalThinkingModule = getattr(ft, "CausalThinkingModule", None)
                AdversarialThinkingModule = getattr(ft, "AdversarialThinkingModule", None)
                ReflexiveThinkingModule = getattr(ft, "ReflexiveThinkingModule", None)

                class _ThinkingNamespace:
                    pass

                ns = _ThinkingNamespace()
                for name, cls in locals().items():
                    if name.endswith("Module") or name == "QuantumBeliefState":
                        setattr(ns, name, cls)
                self._loaded["_thinking"] = ns
            except ImportError as e:
                log.warning("Could not load thinking modules: %s", e)
                return None
        return self._loaded["_thinking"]

    # ─── Discovery ───────────────────────────────────────────────────────

    def list_modules(self, layer: Optional[int] = None) -> List[Dict[str, Any]]:
        """List all registered modules, optionally filtered by layer.

        Args:
            layer: If specified, only return modules at this layer (0-7).

        Returns:
            List of module metadata dicts.
        """
        results = []
        for mid, entry in MODULE_CATALOG.items():
            if layer is not None and entry.get("layer") != layer:
                continue
            results.append(
                {
                    "id": mid,
                    "layer": entry.get("layer"),
                    "path": entry.get("path"),
                    "description": entry.get("description"),
                    "entry_classes": entry.get("entry_classes", []),
                    "loaded": mid in self._loaded,
                }
            )
        return results

    def info(self, module_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed info about a module.

        Args:
            module_id: Module registry ID.

        Returns:
            Full metadata dict, or None if not found.
        """
        entry = MODULE_CATALOG.get(module_id)
        if entry is None:
            return None
        result = {"id": module_id, **entry}
        result["absolute_path"] = str(self._repo_root / entry["path"])
        result["loaded"] = module_id in self._loaded
        return result

    def layers(self) -> Dict[int, List[str]]:
        """Return modules grouped by layer."""
        grouped: Dict[int, List[str]] = {}
        for mid, entry in MODULE_CATALOG.items():
            layer = entry.get("layer", -1)
            grouped.setdefault(layer, []).append(mid)
        return dict(sorted(grouped.items()))

    # ─── Agent Spec Access ───────────────────────────────────────────────

    def agent_spec_path(self, agent_id: str) -> Optional[Path]:
        """Find the .md spec file for a given agent ID.

        Args:
            agent_id: Agent identifier (e.g., "decision_engine", "planner_agent").

        Returns:
            Path to the agent .md file, or None if not found.
        """
        agents_dir = self._repo_root / "layer_3_agents"
        for md_file in agents_dir.rglob("*.md"):
            if md_file.stem == agent_id or md_file.stem.replace("-", "_") == agent_id:
                return md_file
        return None

    def list_agent_categories(self) -> List[str]:
        """List all agent spec categories (subdirectories of layer_3_agents/)."""
        agents_dir = self._repo_root / "layer_3_agents"
        return sorted(
            d.name
            for d in agents_dir.iterdir()
            if d.is_dir() and not d.name.startswith("_")
        )

    # ─── Config Access ───────────────────────────────────────────────────

    @property
    def config_dir(self) -> Path:
        return self._repo_root / "layer_3_agents" / "config"

    @property
    def tool_bindings_path(self) -> Path:
        return self.config_dir / "tool_bindings.yaml"

    @property
    def model_routing_path(self) -> Path:
        return self.config_dir / "model_routing.yaml"

    # ─── String Representation ───────────────────────────────────────────

    def __repr__(self) -> str:
        loaded_count = len(self._loaded)
        total = len(MODULE_CATALOG)
        return (
            f"CognitiveStack("
            f"modules={total}, "
            f"loaded={loaded_count}, "
            f"root='{self._repo_root}')"
        )

    def status(self) -> str:
        """Return a human-readable status summary."""
        lines = [
            "═══ Veritaxis Cognitive Stack ═══",
            f"Root: {self._repo_root}",
            f"Modules: {len(MODULE_CATALOG)}",
            f"Loaded: {len(self._loaded)}",
            "",
        ]
        for layer_num, module_ids in self.layers().items():
            lines.append(f"Layer {layer_num}:")
            for mid in module_ids:
                entry = MODULE_CATALOG[mid]
                loaded = "●" if mid in self._loaded else "○"
                description = entry.get("description") or entry.get("path") or "No description"
                lines.append(f"  {loaded} {mid}: {description}")
            lines.append("")
        return "\n".join(lines)


# ─── CLI Entry Point ─────────────────────────────────────────────────────────

def main() -> None:
    """CLI: Print stack status or load a module."""
    import argparse

    # Ensure Unicode-safe CLI output on Windows terminals that default to cp1252.
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    parser = argparse.ArgumentParser(
        description="Veritaxis Cognitive Stack Bootstrap"
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="status",
        choices=["status", "list", "info", "layers", "agents"],
        help="Command to execute",
    )
    parser.add_argument("--module", "-m", help="Module ID for info command")
    parser.add_argument("--layer", "-l", type=int, help="Filter by layer number")
    args = parser.parse_args()

    stack = CognitiveStack()

    if args.command == "status":
        print(stack.status())
    elif args.command == "list":
        for m in stack.list_modules(layer=args.layer):
            description = m.get("description") or m.get("path") or "No description"
            print(f"  [{m['layer']}] {m['id']}: {description}")
    elif args.command == "info":
        if not args.module:
            print("Usage: bootstrap.py info --module <module_id>")
            return
        info = stack.info(args.module)
        if info:
            for k, v in info.items():
                print(f"  {k}: {v}")
        else:
            print(f"Module '{args.module}' not found")
    elif args.command == "layers":
        for layer_num, mids in stack.layers().items():
            print(f"\nLayer {layer_num}:")
            for mid in mids:
                print(f"  - {mid}")
    elif args.command == "agents":
        cats = stack.list_agent_categories()
        print(f"Agent categories ({len(cats)}):")
        for c in cats:
            print(f"  - {c}")


if __name__ == "__main__":
    main()

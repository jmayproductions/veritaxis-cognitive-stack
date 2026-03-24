"""
Layer 2 Intelligence — Cognitive Forensic Stack
================================================
278 modules spanning HUMINT, OSINT, forensic science, geopolitics,
behavioral analysis, mathematical reasoning, AI/ML pipelines,
kinematic intelligence, influence operations, RAG infrastructure,
production intelligence engines, agent systems, LLM framework tree,
MaySkull core production, archived agent systems, and creative/generative systems.

Bootstrap:
    from layer_2_intelligence import REGISTRY, get_module, list_modules

    # Dynamic import
    gwsg = get_module("gwsg")

    # List all modules in a category
    forensic_mods = list_modules("forensic")

Module Categories
-----------------
FORENSIC    — forensic_science, behavioral_forensics, kinematic_intelligence,
              deniability_scoring, false_flag_detection, atrocity_prediction
INTELLIGENCE — humint, osint_archive, osint_sensor_grid, cyber_warfare,
               military_strategy, gwsg, geo_pol, intelligence_agencies,
               influence_ops, event_intelligence, graph_intelligence
NARRATIVE   — narrative_intelligence, veritaxis_core, narrative_discovery,
              psych_module, politigon, culturaxis, blockchain_narrative
FINANCIAL   — financial_systems, geofin, western_finance_lineage
MATH/LOGIC  — llm_logic, math_engines, statistical_analysis,
              reinforcement_learning, reinforcement_learning_advanced,
              optimization, decision_engines, logic_forge,
              reasoning_benchmark_engine, assumption_translator,
              conflict_resolution_os
GOVERNANCE  — police_legitimacy, ethics_engine, risk_audit_engine,
              validation, research, power_control_agents, agent_governance_system
SOCIAL      — social_media_intel, religious_media_analysis, psychology_agents
SYSTEMS     — integration_hub, cross_integration_hub, pipelines, temporal_analysis,
              classifiers, rag_infrastructure, rag_system_engine, llm_dev_toolkit,
              data_visualization_engine, production_ops, neural_puppet_system,
              veritaxis_core_engine, graceful_degradation_engine, itt_engine
AGENTS      — agent_spec_library, reasoning_agents, swarm_intelligence_agents,
              simulation_agents, agent_evolution_system, agent_memory_system,
              agent_autonomy_system, agent_identity_system, agent_meta_system,
              agent_scoring_system, agent_validation_system, agent_security_system,
              agent_scaling_system, agent_thinking_system, agent_system_health
CREATIVE    — neural_pixelization, audio_intelligence, animation_engine,
              isometric_engine, pcgml_system, game_engine_core, visual_design_intelligence
CREDIBILITY — credibility_engine, source_credibility_engine,
              content_generation_engine, delivery_engine, doe_system, veritaxis_tools

v2.0 Phase 26 additions (2026-03-23):
    kinematic_intelligence, influence_ops, rag_infrastructure,
    social_media_intel, risk_audit_engine, logic_forge, llm_dev_toolkit,
    religious_media_analysis, data_visualization_engine, production_ops,
    neural_puppet_system

v2.1 Phase 27 additions (2026-03-23) — Cross-Integration Pass:
    veritaxis_core_engine, credibility_engine, event_intelligence, graph_intelligence,
    narrative_discovery, osint_sensor_grid, content_generation_engine, delivery_engine,
    doe_system, agent_spec_library, assumption_translator, conflict_resolution_os,
    graceful_degradation_engine, itt_engine, rag_system_engine, reasoning_agents,
    swarm_intelligence_agents, simulation_agents, power_control_agents, psychology_agents,
    agent_evolution_system, agent_memory_system, agent_autonomy_system, agent_identity_system,
    agent_governance_system, agent_meta_system, agent_scoring_system, agent_validation_system,
    agent_security_system, agent_scaling_system, agent_intake_system, agent_execution_system,
    agent_reality_system, agent_system_health, agent_monetization_system, agent_thinking_system,
    neural_pixelization, audio_intelligence, animation_engine, game_engine_core,
    reinforcement_learning_advanced, veritaxis_tools, isometric_engine, pcgml_system,
    cross_integration_hub
"""

# ── Module Registry ──────────────────────────────────────────────────────────

REGISTRY: dict[str, str] = {

    # ── Forensic Science ──────────────────────────────────────────────────
    "forensic_science":         "layer_2_intelligence.forensic_science",
    "behavioral_forensics":     "layer_2_intelligence.behavioral_forensics",
    "deniability_scoring":      "layer_2_intelligence.deniability_scoring",
    "false_flag_detection":     "layer_2_intelligence.false_flag_detection",
    "atrocity_prediction":      "layer_2_intelligence.atrocity_prediction",

    # ── Intelligence & OSINT ──────────────────────────────────────────────
    "humint":                   "layer_2_intelligence.humint",
    "osint_archive":            "layer_2_intelligence.osint_archive",
    "cyber_warfare":            "layer_2_intelligence.cyber_warfare",
    "cyber_domain":             "layer_2_intelligence.cyber_domain",
    "military_strategy":        "layer_2_intelligence.military_strategy",
    "intelligence_agencies":    "layer_2_intelligence.intelligence_agencies",
    "web_recon":                "layer_2_intelligence.web_recon",

    # ── Geopolitics & Conflict ────────────────────────────────────────────
    "gwsg":                     "layer_2_intelligence.gwsg",
    "geo_pol":                  "layer_2_intelligence.geo_pol",
    "geopolitics_engine":       "layer_2_intelligence.geopolitics_engine",
    "geopolitical_prediction":  "layer_2_intelligence.geopolitical_prediction",
    "geofin":                   "layer_2_intelligence.geofin",
    "drone_warfare":            "layer_2_intelligence.drone_warfare",
    "wartrad":                  "layer_2_intelligence.wartrad",
    "wcr":                      "layer_2_intelligence.wcr",

    # ── Narrative & Psychological Analysis ────────────────────────────────
    "narrative_intelligence":   "layer_2_intelligence.narrative_intelligence",
    "narrative_truth":          "layer_2_intelligence.narrative_truth",
    "veritaxis_core":           "layer_2_intelligence.veritaxis_core",
    "psych_module":             "layer_2_intelligence.psych_module",
    "politigon":                "layer_2_intelligence.politigon",
    "culturaxis":               "layer_2_intelligence.culturaxis",
    "blockchain_narrative":     "layer_2_intelligence.blockchain_narrative",
    "soft_authoritarianism":    "layer_2_intelligence.soft_authoritarianism",
    "actor_cognition":          "layer_2_intelligence.actor_cognition",
    "institutional_drift":      "layer_2_intelligence.institutional_drift",
    "election_simulation":      "layer_2_intelligence.election_simulation",

    # ── Financial & Corporate Intelligence ────────────────────────────────
    "financial_systems":        "layer_2_intelligence.financial_systems",
    "western_finance_lineage":  "layer_2_intelligence.western_finance_lineage",
    "corporate_power":          "layer_2_intelligence.corporate_power",
    "elite_oversight":          "layer_2_intelligence.elite_oversight",

    # ── Cognitive Reasoning (LLM Logic Library) ───────────────────────────
    "llm_logic":                "layer_2_intelligence.llm_logic",
    "decision_engines":         "layer_2_intelligence.decision_engines",
    "classifiers":              "layer_2_intelligence.classifiers",
    "reinforcement_learning":   "layer_2_intelligence.reinforcement_learning",
    "optimization":             "layer_2_intelligence.optimization",
    "temporal_analysis":        "layer_2_intelligence.temporal_analysis",
    "statistical_analysis":     "layer_2_intelligence.statistical_analysis",
    "math_engines":             "layer_2_intelligence.math_engines",
    "structured_analytic_techniques": "layer_2_intelligence.structured_analytic_techniques",
    "physics_math_intelligence":"layer_2_intelligence.physics_math_intelligence",
    "comparative_religious_political_intelligence":
        "layer_2_intelligence.comparative_religious_political_intelligence",

    # ── Governance & Ethics ───────────────────────────────────────────────
    "police_legitimacy":        "layer_2_intelligence.police_legitimacy",
    "ethics_engine":            "layer_2_intelligence.ethics_engine",
    "ethical_scoring":          "layer_2_intelligence.ethical_scoring",
    "content_authenticity":     "layer_2_intelligence.content_authenticity",
    "social_network":           "layer_2_intelligence.social_network",
    "nation_fingerprint":       "layer_2_intelligence.nation_fingerprint",
    "historical_myth_database": "layer_2_intelligence.historical_myth_database",

    # ── Integration & Pipelines ───────────────────────────────────────────
    "integration_hub":          "layer_2_intelligence.integration_hub",
    "pipelines":                "layer_2_intelligence.pipelines",
    "validation":               "layer_2_intelligence.validation",
    "research":                 "layer_2_intelligence.research",
    "pdf_tools":                "layer_2_intelligence.pdf_tools",
    "shared":                   "layer_2_intelligence.shared",

    # ── System-level Intelligence Modules (acronym systems) ───────────────
    "aapbs":  "layer_2_intelligence.aapbs",
    "aidds":  "layer_2_intelligence.aidds",
    "anocs":  "layer_2_intelligence.anocs",
    "bsews":  "layer_2_intelligence.bsews",
    "cdes":   "layer_2_intelligence.cdes",
    "cdnas":  "layer_2_intelligence.cdnas",
    "ceks":   "layer_2_intelligence.ceks",
    "cibfs":  "layer_2_intelligence.cibfs",
    "ciss":   "layer_2_intelligence.ciss",
    "civws":  "layer_2_intelligence.civws",
    "cmes":   "layer_2_intelligence.cmes",
    "cndfis": "layer_2_intelligence.cndfis",
    "cnds":   "layer_2_intelligence.cnds",
    "csiads": "layer_2_intelligence.csiads",
    "dcds":   "layer_2_intelligence.dcds",
    "eslins": "layer_2_intelligence.eslins",
    "gecsp":  "layer_2_intelligence.gecsp",
    "gtrvs":  "layer_2_intelligence.gtrvs",
    "iocss":  "layer_2_intelligence.iocss",
    "ipmsis": "layer_2_intelligence.ipmsis",
    "mpcoes": "layer_2_intelligence.mpcoes",
    "mpss":   "layer_2_intelligence.mpss",
    "mrss":   "layer_2_intelligence.mrss",
    "msc":    "layer_2_intelligence.msc",
    "msis":   "layer_2_intelligence.msis",
    "mtcds":  "layer_2_intelligence.mtcds",
    "mwvps":  "layer_2_intelligence.mwvps",
    "ngids":  "layer_2_intelligence.ngids",
    "nlds":   "layer_2_intelligence.nlds",
    "onis":   "layer_2_intelligence.onis",
    "pcpps":  "layer_2_intelligence.pcpps",
    "pfeme":  "layer_2_intelligence.pfeme",
    "rcces":  "layer_2_intelligence.rcces",
    "rfpws":  "layer_2_intelligence.rfpws",
    "sibnd":  "layer_2_intelligence.sibnd",
    "slpps":  "layer_2_intelligence.slpps",
    "smcms":  "layer_2_intelligence.smcms",
    "smim":   "layer_2_intelligence.smim",
    "tpins":  "layer_2_intelligence.tpins",
    "upaccs": "layer_2_intelligence.upaccs",
    "visual_design_intelligence": "layer_2_intelligence.visual_design_intelligence",
    "znie":   "layer_2_intelligence.znie",

    # ── Phase 26 New Modules (2026-03-23) ─────────────────────────────────
    # Codebase Mining Round 2 — MaySkull/codebase root + ai/ subdir

    # Kinematic & Behavioral Intelligence
    "kinematic_intelligence":   "layer_2_intelligence.kinematic_intelligence",

    # Influence Operations
    "influence_ops":            "layer_2_intelligence.influence_ops",

    # RAG & LLM Infrastructure
    "rag_infrastructure":       "layer_2_intelligence.rag_infrastructure",
    "llm_dev_toolkit":          "layer_2_intelligence.llm_dev_toolkit",

    # Social Media Intelligence
    "social_media_intel":       "layer_2_intelligence.social_media_intel",

    # Risk, Audit & Drift Detection
    "risk_audit_engine":        "layer_2_intelligence.risk_audit_engine",

    # Formal Logic & Reasoning
    "logic_forge":              "layer_2_intelligence.logic_forge",

    # Religious Media Analysis
    "religious_media_analysis": "layer_2_intelligence.religious_media_analysis",

    # Data Visualization Engine
    "data_visualization_engine":"layer_2_intelligence.data_visualization_engine",

    # Production Operations
    "production_ops":           "layer_2_intelligence.production_ops",

    # Neural Puppet (AI Animation System)
    "neural_puppet_system":     "layer_2_intelligence.neural_puppet_system",

    # ── Phase 27 Cross-Integration Pass (2026-03-23) ───────────────────────
    # Source: S:\dev\Veritaxis\core\ — Production Intelligence Engine

    "veritaxis_core_engine":    "layer_2_intelligence.veritaxis_core_engine",
    "credibility_engine":       "layer_2_intelligence.credibility_engine",
    "event_intelligence":       "layer_2_intelligence.event_intelligence",
    "graph_intelligence":       "layer_2_intelligence.graph_intelligence",
    "narrative_discovery":      "layer_2_intelligence.narrative_discovery",
    "osint_sensor_grid":        "layer_2_intelligence.osint_sensor_grid",
    "content_generation_engine":"layer_2_intelligence.content_generation_engine",
    "delivery_engine":          "layer_2_intelligence.delivery_engine",
    "doe_system":               "layer_2_intelligence.doe_system",

    # Source: S:\dev\Veritaxis\agents\ — Agent Spec Library
    "agent_spec_library":       "layer_2_intelligence.agent_spec_library",

    # Source: S:\MaySkull\mayskull\layer_1_engines\ — Reasoning Engines
    "assumption_translator":    "layer_2_intelligence.assumption_translator",
    "conflict_resolution_os":   "layer_2_intelligence.conflict_resolution_os",
    "graceful_degradation_engine": "layer_2_intelligence.graceful_degradation_engine",
    "itt_engine":               "layer_2_intelligence.itt_engine",
    "rag_system_engine":        "layer_2_intelligence.rag_system_engine",

    # Source: S:\MaySkull\mayskull\layer_3_agents\ — Agent Systems
    "reasoning_agents":         "layer_2_intelligence.reasoning_agents",
    "swarm_intelligence_agents":"layer_2_intelligence.swarm_intelligence_agents",
    "simulation_agents":        "layer_2_intelligence.simulation_agents",
    "power_control_agents":     "layer_2_intelligence.power_control_agents",
    "psychology_agents":        "layer_2_intelligence.psychology_agents",
    "agent_evolution_system":   "layer_2_intelligence.agent_evolution_system",
    "agent_memory_system":      "layer_2_intelligence.agent_memory_system",
    "agent_autonomy_system":    "layer_2_intelligence.agent_autonomy_system",
    "agent_identity_system":    "layer_2_intelligence.agent_identity_system",
    "agent_governance_system":  "layer_2_intelligence.agent_governance_system",
    "agent_meta_system":        "layer_2_intelligence.agent_meta_system",
    "agent_scoring_system":     "layer_2_intelligence.agent_scoring_system",
    "agent_validation_system":  "layer_2_intelligence.agent_validation_system",
    "agent_security_system":    "layer_2_intelligence.agent_security_system",
    "agent_scaling_system":     "layer_2_intelligence.agent_scaling_system",
    "agent_intake_system":      "layer_2_intelligence.agent_intake_system",
    "agent_execution_system":   "layer_2_intelligence.agent_execution_system",
    "agent_reality_system":     "layer_2_intelligence.agent_reality_system",
    "agent_system_health":      "layer_2_intelligence.agent_system_health",
    "agent_monetization_system":"layer_2_intelligence.agent_monetization_system",
    "agent_thinking_system":    "layer_2_intelligence.agent_thinking_system",

    # Source: S:\MaySkull\codebase\ — Remaining Generative Systems
    "neural_pixelization":      "layer_2_intelligence.neural_pixelization",
    "audio_intelligence":       "layer_2_intelligence.audio_intelligence",
    "animation_engine":         "layer_2_intelligence.animation_engine",
    "game_engine_core":         "layer_2_intelligence.game_engine_core",
    "reinforcement_learning_advanced": "layer_2_intelligence.reinforcement_learning_advanced",
    "veritaxis_tools":          "layer_2_intelligence.veritaxis_tools",
    "isometric_engine":         "layer_2_intelligence.isometric_engine",
    "pcgml_system":             "layer_2_intelligence.pcgml_system",

    # Cross-Integration Hub
    "cross_integration_hub":    "layer_2_intelligence.cross_integration_hub",

    # ── Phase 28 — S-Tier + Gamedev + Inference Adapters (2026-03-23) ─────────
    # Model-agnostic inference layer: sits on top of any LLM/inference engine

    # S-Tier Civilizational Systems
    "stier_agent_civilization":  "layer_2_intelligence.stier_agent_civilization",
    "stier_ai_governance":       "layer_2_intelligence.stier_ai_governance",
    "stier_deterministic_core":  "layer_2_intelligence.stier_deterministic_core",
    "stier_distributed_intel":   "layer_2_intelligence.stier_distributed_intel",
    "stier_self_evolution":      "layer_2_intelligence.stier_self_evolution",
    "stier_intelligence_testbed":"layer_2_intelligence.stier_intelligence_testbed",

    # S-Tier Core Runtime (LLM-agnostic provider/reliability layer)
    "stier_governance_os":       "layer_2_intelligence.stier_governance_os",
    "stier_orchestration":       "layer_2_intelligence.stier_orchestration",
    "stier_reliability":         "layer_2_intelligence.stier_reliability",
    "stier_safety":              "layer_2_intelligence.stier_safety",
    "stier_memory":              "layer_2_intelligence.stier_memory",
    "stier_providers":           "layer_2_intelligence.stier_providers",
    "stier_agents_runtime":      "layer_2_intelligence.stier_agents_runtime",
    "stier_confidence":          "layer_2_intelligence.stier_confidence",
    "stier_economics":           "layer_2_intelligence.stier_economics",
    "stier_security":            "layer_2_intelligence.stier_security",
    "stier_observability":       "layer_2_intelligence.stier_observability",
    "stier_metrics":             "layer_2_intelligence.stier_metrics",
    "stier_registries":          "layer_2_intelligence.stier_registries",
    "stier_rag":                 "layer_2_intelligence.stier_rag",
    "stier_tools":               "layer_2_intelligence.stier_tools",
    "stier_identity":            "layer_2_intelligence.stier_identity",
    "stier_enterprise":          "layer_2_intelligence.stier_enterprise",
    "stier_langchain_compat":    "layer_2_intelligence.stier_langchain_compat",
    "stier_adapters":            "layer_2_intelligence.stier_adapters",
    "stier_api":                 "layer_2_intelligence.stier_api",
    "stier_hardening":           "layer_2_intelligence.stier_hardening",
    "stier_plugins":             "layer_2_intelligence.stier_plugins",
    "stier_profiling":           "layer_2_intelligence.stier_profiling",

    # Inference Adapters (bayesian, causal, game_theory, neuro_symbolic, etc.)
    "inference_adapters":        "layer_2_intelligence.inference_adapters",

    # XCoder Agent System
    "xcoder_agent":              "layer_2_intelligence.xcoder_agent",

    # Telemetry Standard STS-001
    "telemetry_standard":        "layer_2_intelligence.telemetry_standard",

    # Gamedev Agent Systems (model-agnostic game intelligence)
    "blender_agent":             "layer_2_intelligence.blender_agent",
    "gamemaker_agent":           "layer_2_intelligence.gamemaker_agent",
    "godot_agent":               "layer_2_intelligence.godot_agent",
    "unity_agent":               "layer_2_intelligence.unity_agent",
    "unreal_agent":              "layer_2_intelligence.unreal_agent",
    "game_design_intelligence":  "layer_2_intelligence.game_design_intelligence",
    "sprite_sheet_parser":       "layer_2_intelligence.sprite_sheet_parser",
    "content_sanitization_mi":   "layer_2_intelligence.content_sanitization_mi",

    # ── Phase 29: old_frameworks archived agents ──────────────────────────────
    "autonomous_coding_agent_legacy":       "layer_2_intelligence.autonomous_coding_agent_legacy",
    "meta_framework_engine":                "layer_2_intelligence.meta_framework_engine",
    "learning_loop_engine":                 "layer_2_intelligence.learning_loop_engine",
    "ulsg_engine":                          "layer_2_intelligence.ulsg_engine",
    "agent_role_boundary_engine":           "layer_2_intelligence.agent_role_boundary_engine",
    "builder_handoff_engine":               "layer_2_intelligence.builder_handoff_engine",
    "decision_os_engine":                   "layer_2_intelligence.decision_os_engine",
    "doe_directive_engine":                 "layer_2_intelligence.doe_directive_engine",
    "documentation_framework_engine":       "layer_2_intelligence.documentation_framework_engine",
    "failsafe_system_engine":               "layer_2_intelligence.failsafe_system_engine",
    "failure_first_architecture":           "layer_2_intelligence.failure_first_architecture",
    "self_critique_engine":                 "layer_2_intelligence.self_critique_engine",
    "self_critique_learning_engine":        "layer_2_intelligence.self_critique_learning_engine",
    "universal_ingestor_engine":            "layer_2_intelligence.universal_ingestor_engine",
    "universal_pixel_art_engine":           "layer_2_intelligence.universal_pixel_art_engine",
    "universal_system_scaffold":            "layer_2_intelligence.universal_system_scaffold",
    "logic_system_dumps":                   "layer_2_intelligence.logic_system_dumps",
    "marketplace_licensing_engine":         "layer_2_intelligence.marketplace_licensing_engine",
    "schoenberg_logic_engine":              "layer_2_intelligence.schoenberg_logic_engine",
    "agent_framework_legacy":               "layer_2_intelligence.agent_framework_legacy",
    "thinking_module_legacy":               "layer_2_intelligence.thinking_module_legacy",

    # ── Phase 29: old_frameworks/llm_framework full tree ─────────────────────
    "llm_framework_agents":                 "layer_2_intelligence.llm_framework_agents",
    "llm_framework_api":                    "layer_2_intelligence.llm_framework_api",
    "llm_framework_applied":                "layer_2_intelligence.llm_framework_applied",
    "llm_framework_coding":                 "layer_2_intelligence.llm_framework_coding",
    "llm_framework_confidence":             "layer_2_intelligence.llm_framework_confidence",
    "llm_framework_core_mods":              "layer_2_intelligence.llm_framework_core_mods",
    "llm_framework_edge":                   "layer_2_intelligence.llm_framework_edge",
    "llm_framework_embeddings":             "layer_2_intelligence.llm_framework_embeddings",
    "llm_framework_engineering":            "layer_2_intelligence.llm_framework_engineering",
    "llm_framework_enterprise":             "layer_2_intelligence.llm_framework_enterprise",
    "llm_framework_explainability":         "layer_2_intelligence.llm_framework_explainability",
    "llm_framework_hitl":                   "layer_2_intelligence.llm_framework_hitl",
    "llm_framework_integration":            "layer_2_intelligence.llm_framework_integration",
    "llm_framework_llm":                    "layer_2_intelligence.llm_framework_llm",
    "llm_framework_logic":                  "layer_2_intelligence.llm_framework_logic",
    "llm_framework_math":                   "layer_2_intelligence.llm_framework_math",
    "llm_framework_memory":                 "layer_2_intelligence.llm_framework_memory",
    "llm_framework_models":                 "layer_2_intelligence.llm_framework_models",
    "llm_framework_modules":                "layer_2_intelligence.llm_framework_modules",
    "llm_framework_monitoring":             "layer_2_intelligence.llm_framework_monitoring",
    "llm_framework_observability":          "layer_2_intelligence.llm_framework_observability",
    "llm_framework_packs":                  "layer_2_intelligence.llm_framework_packs",
    "llm_framework_plugins":                "layer_2_intelligence.llm_framework_plugins",
    "llm_framework_rag":                    "layer_2_intelligence.llm_framework_rag",
    "llm_framework_rag_enterprise":         "layer_2_intelligence.llm_framework_rag_enterprise",
    "llm_framework_reasoning":              "layer_2_intelligence.llm_framework_reasoning",
    "llm_framework_runtime":                "layer_2_intelligence.llm_framework_runtime",
    "llm_framework_security":               "layer_2_intelligence.llm_framework_security",
    "llm_framework_specialized":            "layer_2_intelligence.llm_framework_specialized",
    "llm_framework_thinking":               "layer_2_intelligence.llm_framework_thinking",
    "llm_framework_training":               "layer_2_intelligence.llm_framework_training",
    "llm_framework_utils":                  "layer_2_intelligence.llm_framework_utils",
    "llm_framework_vertical_packs":         "layer_2_intelligence.llm_framework_vertical_packs",
    "llm_framework_adversarial":            "layer_2_intelligence.llm_framework_adversarial",

    # ── Phase 29: MaySkull_Core production ───────────────────────────────────
    "mayskull_core_production":             "layer_2_intelligence.mayskull_core_production",
    "mayskull_core_config":                 "layer_2_intelligence.mayskull_core_config",
    "mayskull_core_docs":                   "layer_2_intelligence.mayskull_core_docs",
    "mayskull_core_examples":               "layer_2_intelligence.mayskull_core_examples",
    "mayskull_core_scripts":                "layer_2_intelligence.mayskull_core_scripts",
    "mayskull_core_tests":                  "layer_2_intelligence.mayskull_core_tests",
    "mayskull_core_k8s":                    "layer_2_intelligence.mayskull_core_k8s",

    # ── Phase 29: MaySkull distribution / integration ─────────────────────────
    "mayskull_distribution":                "layer_2_intelligence.mayskull_distribution",
    "mayskull_integration_pkg":             "layer_2_intelligence.mayskull_integration_pkg",

    # ── Phase 29: xcoder, living_docs, RAG pipeline ───────────────────────────
    "xcoder_framework":                     "layer_2_intelligence.xcoder_framework",
    "living_docs_framework":                "layer_2_intelligence.living_docs_framework",
    "rag_production_pipeline":              "layer_2_intelligence.rag_production_pipeline",

    # ── Phase 29: mayskull-edition new agent types ────────────────────────────
    "combat_animation_intelligence":        "layer_2_intelligence.combat_animation_intelligence",
    "comparative_religious_political_intel":"layer_2_intelligence.comparative_religious_political_intel",
    "vintage_machine_intelligence":         "layer_2_intelligence.vintage_machine_intelligence",
    "znie_agent":                           "layer_2_intelligence.znie_agent",
    "memoir_agent":                         "layer_2_intelligence.memoir_agent",
    "mayskull_gamedev_system2":             "layer_2_intelligence.mayskull_gamedev_system2",

    # ── Phase 29: S_TIER_LLM_CORE deeper submodules ───────────────────────────
    "stier_cognition":                      "layer_2_intelligence.stier_cognition",
    "stier_intelligence":                   "layer_2_intelligence.stier_intelligence",
    "stier_interfaces":                     "layer_2_intelligence.stier_interfaces",
    "stier_learning":                       "layer_2_intelligence.stier_learning",
    "stier_langchain_full":                 "layer_2_intelligence.stier_langchain_full",
    "stier_utils_full":                     "layer_2_intelligence.stier_utils_full",

    # ── Phase 29: frameworks adapters + reasoning demos ───────────────────────
    "frameworks_adapters":                  "layer_2_intelligence.frameworks_adapters",
    "reasoning_demo_scripts":               "layer_2_intelligence.reasoning_demo_scripts",
}


def get_module(name: str):
    """Dynamically import a layer_2_intelligence module by name."""
    import importlib
    path = REGISTRY.get(name)
    if not path:
        available = ", ".join(sorted(REGISTRY.keys()))
        raise KeyError(f"Unknown module: '{name}'. Available: {available}")
    return importlib.import_module(path)


def list_modules(category: str | None = None) -> list[str]:
    """List all registered module names, optionally filtered by keyword."""
    if category:
        return [k for k in REGISTRY if category in k]
    return sorted(REGISTRY.keys())


__module_count__ = len(REGISTRY)
__version__ = "2.2.0"
__description__ = "Veritaxis Cognitive Forensic Stack — Layer 2 Intelligence (197 modules)"

__all__ = ["geo_pol", "ciss", "cdes", "orchestrator"]

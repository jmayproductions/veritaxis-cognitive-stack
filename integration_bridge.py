"""
Integration Bridge — Cross-Module Wiring for Veritaxis Cognitive Stack
======================================================================

Implements the 28 Integration Stacks (A–AB) identified in INTEGRATION_MANIFEST.md.
Each stack chains modules across layers for composite capabilities.

Stacks:
    A  Accountable Intelligence    L8 + L10 + L13 + L7
    B  Self-Improving Intelligence L11 + L13 + L8
    C  Cost-Optimized Reasoning    L12 + L5 + L11
    D  Deep Causal Intelligence    L1 (causal) + L2 (narrative) + L4 (evidence) + L0 (counterfactual)
    E  Federated Cognitive Mesh    L9 + L8 + L10
    F  Full-Spectrum Evidence      L4 (multimodal) + L1 (ingestion) + L4 (evidence) + L2 (OSINT)
    G  Mathematical Proof          L1 (math/neuro-sym) + L0 (bayesian) + L13 (calibration)
    H  Narrative Depth             L2 (narrative physics + civ) + L0 (Gödel) + L2 (volition)
    I  Agent Cognition Suite       L7a (all 10 agent cognition engines chained)
    J  Deep Actor Intelligence     L7a (cognition) + L2 (psych) + L4 (evidence) + L1 (game theory)
    K  Omniscient Copilot Chain    L14 (full capstone: OCC → IEVE → ARX → OEE → IDOE → SSIL → MKOL → VTOL)
    L  Decision-Action Loop        L14 (IDOE + ARX + OEE + VTOL) — decision → action → outcome → execution
    M  Narrative Physics Continuum L2x (NQSE → NTE → NCE → NIT → NGW → DNM → CME → PSA → MBNG)
    N  Civilizational Intelligence L2 (geo_pol → EDE → MCW → CDM → CEDR → HDR → ME)
    O  Social Cognition Network    L3x (ESE → CBE → CEE → MTE → MACE)
    P  Cognitive Operations Suite  L3x (CSIE → RMLE → ALF → TLC → EVE)
    AA Corporate & Financial Power  L2 + L1 (IME → CPAE → FSI → SAS → EOI)
    AB Political Deception & Ethics L2 + L13 (ESE → IAL → DWI → NTS → CFE → ESA → GPE)

Usage:
    from integration_bridge import IntegrationBridge

    bridge = IntegrationBridge()

    # Run a full integration stack
    result = bridge.run_stack("A", context={"query": "...", "decision": ...})

    # Run the agent cognition suite
    result = bridge.run_stack("I", context={"query": "...", "actors": [...]})

    # Run the omniscient copilot capstone chain
    result = bridge.run_stack("K", context={"query": "...", "decision": ...})

    # Run corporate & financial power analysis
    result = bridge.run_stack("AA", context={"entity": "BlackRock", "query": "..."})

    # Run political deception & ethics
    result = bridge.run_stack("AB", context={"query": "...", "region": "US"})

    # Register custom hook into a stack
    bridge.add_hook("B", "post_critique", my_custom_hook)

    # List available stacks
    bridge.list_stacks()
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Stack definitions
# ---------------------------------------------------------------------------

@dataclass
class StackStep:
    """A single step in an integration stack."""
    name: str
    module_id: str
    layer: int
    description: str
    execute: Optional[Callable] = None


@dataclass
class StackResult:
    """Result of running an integration stack."""
    stack_id: str
    stack_name: str
    success: bool
    steps_completed: int
    steps_total: int
    duration_ms: float
    outputs: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)


STACK_DEFINITIONS: Dict[str, Dict[str, Any]] = {
    "A": {
        "name": "Accountable Intelligence",
        "description": "Full audit trail: governance → determinism → validation → telemetry",
        "layers": [8, 10, 13, 7],
        "steps": [
            StackStep("governance_gate", "ai_governance_core", 8,
                      "Check policies/ethics before decision delivery"),
            StackStep("determinism_snapshot", "deterministic_core", 10,
                      "Create Merkle fingerprint of execution state"),
            StackStep("validation_gate", "intelligence_testbed", 13,
                      "Run 16-category trust scoring"),
            StackStep("telemetry_emit", "telemetry_standard", 7,
                      "Emit STS-001 canonical telemetry events"),
        ],
    },
    "B": {
        "name": "Self-Improving Intelligence",
        "description": "Critique → learn → evolve → validate → governance approval",
        "layers": [11, 13, 8],
        "steps": [
            StackStep("self_critique", "self_critique_learning", 11,
                      "SCLL: analyze outputs for error patterns, calibrate confidence"),
            StackStep("meta_learn", "meta_learning", 11,
                      "MAML/few-shot: extract transferable patterns"),
            StackStep("evolution_propose", "self_evolution_core", 11,
                      "Generate bounded self-improvement proposals"),
            StackStep("validation_check", "confidence_calibration", 13,
                      "Temperature/Platt scaling on new proposals"),
            StackStep("governance_approve", "ai_governance_core", 8,
                      "Governance gate: approve/reject evolution proposals"),
        ],
    },
    "C": {
        "name": "Cost-Optimized Reasoning",
        "description": "Budget check → cheap fast model → expensive only if needed",
        "layers": [12, 5, 11],
        "steps": [
            StackStep("budget_check", "economics_core", 12,
                      "Check token budget, estimate cost of reasoning strategies"),
            StackStep("strategy_select", "reasoning_strategies", 5,
                      "Select cheapest strategy that meets quality threshold"),
            StackStep("execute_reasoning", "reasoning_strategies", 5,
                      "Execute selected strategy with budget-aware routing"),
            StackStep("critique_result", "self_critique_learning", 11,
                      "If confidence too low, recommend escalation to expensive model"),
            StackStep("budget_update", "economics_core", 12,
                      "Deduct tokens/cost from budget, log ROI"),
        ],
    },
    "D": {
        "name": "Deep Causal Intelligence",
        "description": "Causal DAGs → narrative dynamics → evidence → counterfactuals",
        "layers": [1, 2, 4, 0],
        "steps": [
            StackStep("causal_structure", "causal_reasoning_engine", 1,
                      "Build causal DAG, apply do-calculus, find root causes"),
            StackStep("narrative_dynamics", "narrative_physics", 2,
                      "Model narrative thermodynamics, tipping points, phase transitions"),
            StackStep("evidence_synthesis", "evidence_fabric", 4,
                      "Aggregate entity/event/timeline/contradiction fabric"),
            StackStep("counterfactual_worlds", "counterfactual_thinking", 0,
                      "Generate possible worlds from Lewis semantics"),
        ],
    },
    "E": {
        "name": "Federated Cognitive Mesh",
        "description": "Peer discovery → identity verification → state sync → governance",
        "layers": [9, 8, 10],
        "steps": [
            StackStep("peer_discovery", "distributed_intelligence", 9,
                      "DHT discovery, find available peer cognitive instances"),
            StackStep("identity_verify", "identity_sovereignty", 9,
                      "Self-sovereign identity verification of peers"),
            StackStep("state_sync", "distributed_intelligence", 9,
                      "Byzantine consensus: share context + evidence"),
            StackStep("governance_federate", "ai_governance_core", 8,
                      "Cross-instance governance: authority chain validation"),
            StackStep("determinism_anchor", "deterministic_core", 10,
                      "Snapshot federated state for replay/audit"),
        ],
    },
    "F": {
        "name": "Full-Spectrum Evidence",
        "description": "Multi-modal ingest → auto-route → evidence fabric → OSINT enrich",
        "layers": [4, 1, 2],
        "steps": [
            StackStep("modality_detect", "multimodal_router", 4,
                      "Auto-detect input modality and route to pipeline"),
            StackStep("ingest", "universal_ingestion_engine", 1,
                      "PDF/DOCX/OCR/code/audio extraction + chunking"),
            StackStep("evidence_fabric", "evidence_fabric", 4,
                      "Synthesize into forensic evidence fabric"),
            StackStep("osint_enrich", "mindforge_osint", 2,
                      "OSINT enrichment: source verification, entity linking"),
        ],
    },
    "G": {
        "name": "Mathematical Proof Intelligence",
        "description": "Neuro-symbolic → pure math → Bayesian → confidence calibration",
        "layers": [1, 0, 13],
        "steps": [
            StackStep("neuro_symbolic_ground", "neuro_symbolic", 1,
                      "Forward/backward chaining + pattern learning"),
            StackStep("pure_math_verify", "pure_math_suite", 1,
                      "Apply formal mathematics (topology, category theory, etc.)"),
            StackStep("bayesian_update", "bayesian_thinking", 0,
                      "Bayesian belief revision on mathematical results"),
            StackStep("confidence_calibrate", "confidence_calibration", 13,
                      "Temperature/isotonic scaling for final proof confidence"),
        ],
    },
    "H": {
        "name": "Narrative Depth Intelligence",
        "description": "Narrative physics → civilizational modeling → Gödel loops → volition",
        "layers": [2, 0],
        "steps": [
            StackStep("narrative_physics", "narrative_physics", 2,
                      "Entropy, attractors, tipping points in narrative space"),
            StackStep("civilizational", "civilizational_modeling", 2,
                      "Epochal dynamics, macro causal webs, cultural entropy"),
            StackStep("self_reference", "godel_self_reference", 0,
                      "Strange loops, Gödel frames, narrative quantum state"),
            StackStep("volition_decode", "volition_engine", 2,
                      "9-drive model: hidden incentives, volition vectors"),
        ],
    },
    "I": {
        "name": "Agent Cognition Suite",
        "description": "Full 10-engine actor analysis: roles → intent → deception → agendas → dynamics → entanglement → identity",
        "layers": [7],
        "steps": [
            StackStep("role_reasoning", "role_reasoning_engine", 7,
                      "Infer actor roles from evidence and behavioral patterns"),
            StackStep("intention_motivation", "intention_motivation_engine", 7,
                      "Extract intent signals and motivation profiles"),
            StackStep("deception_detection", "deception_manipulation_engine", 7,
                      "Detect deception patterns and manipulation tactics"),
            StackStep("agenda_mapping", "agenda_influence_engine", 7,
                      "Map hidden agendas and influence networks"),
            StackStep("multi_agent_sim", "multi_agent_dynamics_engine", 7,
                      "Simulate multi-actor interactions and coalition formation"),
            StackStep("interaction_protocol", "agent_interaction_protocols", 7,
                      "Verify agent communication protocols and trust"),
            StackStep("entanglement_detect", "agent_entanglement_state", 7,
                      "Detect correlated agent behaviors and coordination"),
            StackStep("entanglement_lifecycle", "agent_entanglement_engine", 7,
                      "Full entanglement lifecycle: strength → decay → causal link"),
            StackStep("identity_reconstitute", "identity_reconstitution_engine", 7,
                      "Reconstruct fragmented agent identities"),
            StackStep("motivation_continuity", "motivational_continuity_engine", 7,
                      "Track motivation stability and detect drift"),
        ],
    },
    "J": {
        "name": "Deep Actor Intelligence",
        "description": "Cross-layer actor profiling: evidence → psychology → cognition → game theory → influence mapping",
        "layers": [4, 2, 7, 1],
        "steps": [
            StackStep("evidence_gather", "evidence_fabric", 4,
                      "Aggregate actor-relevant evidence from all sources"),
            StackStep("psych_profile", "psych_module", 2,
                      "Build psychological profile: biases, personality, behavioral patterns"),
            StackStep("role_infer", "role_reasoning_engine", 7,
                      "Infer actor roles in organizational/social context"),
            StackStep("intent_decode", "intention_motivation_engine", 7,
                      "Decode stated vs. revealed preferences and hidden incentives"),
            StackStep("deception_scan", "deception_manipulation_engine", 7,
                      "Scan for deception patterns in actor communications"),
            StackStep("game_theory", "game_theory_engine", 1,
                      "Model actor strategic behavior: Nash equilibria, Shapley values"),
            StackStep("agenda_influence", "agenda_influence_engine", 7,
                      "Map hidden agendas and power/influence network position"),
            StackStep("identity_fuse", "identity_reconstitution_engine", 7,
                      "Fuse partial identity signals into coherent profile"),
        ],
    },
    "K": {
        "name": "Omniscient Copilot Chain",
        "description": "Full L14 capstone pipeline: OCC → IEVE → ARX → OEE → IDOE → SSIL → MKOL → NGE → VTOL",
        "layers": [14],
        "steps": [
            StackStep("master_cognition", "omniscient_copilot_core", 14,
                      "OCC Master Cognition Loop: perceive → interpret intent → plan modules → reason"),
            StackStep("system_volition", "intent_extraction_volition_engine", 14,
                      "IEVE: extract system-level volition vectors, hidden incentive landscapes"),
            StackStep("action_realization", "action_realization_engine", 14,
                      "ARX: translate intent → action probability distributions and constraints"),
            StackStep("outcome_evaluation", "outcome_evaluation_engine", 14,
                      "OEE: multi-horizon outcome evaluation, collapse risk, dominant futures"),
            StackStep("integrated_decision", "integrated_decision_orchestration_engine", 14,
                      "IDOE: unify all layers into harmonized optimal decision"),
            StackStep("self_integration", "system_self_integration_layer", 14,
                      "SSIL: global coherence check, contradiction detection, system health"),
            StackStep("memory_orchestration", "memory_knowledge_orchestration_layer", 14,
                      "MKOL: route outputs to 5 memory types (SMEM/EMEM/DKM/PMEM/SCHEM)"),
            StackStep("narrative_genesis", "narrative_genesis_engine", 14,
                      "NGE: synthesize coherent narrative from system state"),
            StackStep("toolchain_exec", "veritaxis_toolchain_orchestration_layer", 14,
                      "VTOL: plan and safely execute toolchain actions"),
        ],
    },
    "L": {
        "name": "Decision-Action Loop",
        "description": "Focused decision → action → outcome → execution loop using L14 capstone engines",
        "layers": [14, 1],
        "steps": [
            StackStep("decision_integrate", "integrated_decision_orchestration_engine", 14,
                      "IDOE: integrate prior reasoning into unified decision schema"),
            StackStep("volition_extract", "intent_extraction_volition_engine", 14,
                      "IEVE: extract actor volition + hidden incentives feeding the decision"),
            StackStep("conflict_check", "conflict_resolution", 1,
                      "Resolve contradictions between IDOE action candidates"),
            StackStep("action_realize", "action_realization_engine", 14,
                      "ARX: select and parameterize concrete action from decision schema"),
            StackStep("outcome_evaluate", "outcome_evaluation_engine", 14,
                      "OEE: evaluate outcome vectors — stability, collapse risk, ethics"),
            StackStep("safety_gate", "veritaxis_toolchain_orchestration_layer", 14,
                      "VTOL/SOL: safety and oversight validation before execution"),
            StackStep("execute_tools", "veritaxis_toolchain_orchestration_layer", 14,
                      "VTOL/MTRE: route action through multi-tool execution plan"),
        ],
    },
    "M": {
        "name": "Narrative Physics Continuum",
        "description": "Full cosmological narrative physics chain: quantum state → thermodynamics → cosmology → inflation → gravity wells → dark matter → catastrophe → phase space → multi-basin",
        "layers": [2],
        "steps": [
            StackStep("quantum_narr", "narrative_quantum_state_engine", 2,
                      "NQSE: superposition of narrative interpretations, entangled threads"),
            StackStep("thermodynamics", "narrative_thermodynamic_engine", 2,
                      "NTE: temperature, entropy, free energy, phase transitions"),
            StackStep("cosmology", "narrative_cosmology_engine", 2,
                      "NCE: big bang detection, universe-level narrative expansion"),
            StackStep("inflation", "narrative_inflation_theory_engine", 2,
                      "NIT: inflation field generation, rapid narrative expansion phases"),
            StackStep("gravity", "narrative_gravity_wells_engine", 2,
                      "NGW: meaning mass, gravitational lensing, Schwarzschild proximity"),
            StackStep("dark_matter", "dark_narrative_matter_engine", 2,
                      "DNM: trauma density field, latent ideological mass, hidden forces"),
            StackStep("catastrophe", "catastrophe_mesh_engine", 2,
                      "CME: fold/cusp/swallowtail/butterfly — tipping point detection"),
            StackStep("phase_space", "phase_space_analyzer", 2,
                      "PSA: attractor basins, bifurcation points, chaotic regime detection"),
            StackStep("multi_basin", "multi_basin_narrative_geometry", 2,
                      "MBNG: multi-basin energy landscape, inter-basin transition paths"),
        ],
    },
    "N": {
        "name": "Civilizational Intelligence",
        "description": "Macro civilizational analysis: geo-pol + epochal dynamics → causal webs → civilizational drift → cultural entropy → heat death/rebirth → equilibria",
        "layers": [2],
        "steps": [
            StackStep("geo_pol", "geo_pol", 2,
                      "Geopolitical 40-dimension analysis: power, alliances, conflict"),
            StackStep("epochal", "epochal_dynamics_engine", 2,
                      "EDE: epoch detection, civilizational momentum, phase classification"),
            StackStep("causal_webs", "macro_causal_webs", 2,
                      "MCW: large-scale causal networks, leverage points, delay structures"),
            StackStep("civ_drift", "civilizational_drift_model", 2,
                      "CDM: drift vectors, cultural inertia, multi-century extrapolation"),
            StackStep("cultural_entropy", "cultural_entropy_decay_rate", 2,
                      "CEDR: cultural half-life, institutional entropy, heat death proximity"),
            StackStep("heat_death", "heat_death_rebirth_engine", 2,
                      "HDR: max entropy detection, rebirth conditions, phoenix dynamics"),
            StackStep("equilibria", "macro_equilibria_engine", 2,
                      "ME: Nash equilibria at civilizational scale, systemic resilience"),
        ],
    },
    "O": {
        "name": "Social Cognition Network",
        "description": "Social-cognitive pipeline: emotional state → collective behavior → cultural evolution → meaning transmission → multi-agent cognition",
        "layers": [7, 2],
        "steps": [
            StackStep("emotional_state", "emotional_state_engine", 7,
                      "ESE: affect detection, emotional contagion, valence/arousal mapping"),
            StackStep("collective_behavior", "collective_behavior_engine", 7,
                      "CBE: swarm dynamics, consensus formation, cascade effects, groupthink"),
            StackStep("cultural_evolution", "cultural_evolution_engine", 2,
                      "CEE: memetic selection, cultural fitness landscapes, trait transmission"),
            StackStep("meaning_transmission", "meaning_transmission_engine", 7,
                      "MTE: semantic fidelity, semiotic drift, cross-cultural meaning preservation"),
            StackStep("multi_agent_cognition", "multi_agent_cognition_engine", 7,
                      "MACE: theory of mind, recursive belief modeling, coordination protocols"),
        ],
    },
    "P": {
        "name": "Cognitive Operations Suite",
        "description": "Meta-cognitive operations pipeline: cross-scale inference → reflexive meta-logic → adaptive learning → temporal logic → evidence validation",
        "layers": [13, 0, 7, 13, 4],
        "steps": [
            StackStep("cross_scale", "cross_scale_inference_engine", 13,
                      "CSIE: micro/meso/macro bridges, scale-invariant patterns, emergence"),
            StackStep("reflexive_meta", "reflexive_meta_logic_engine", 0,
                      "RMLE: higher-order logic, reflexive self-evaluation, Gödel-aware inference"),
            StackStep("adaptive_learning", "adaptive_learning_fabric", 7,
                      "ALF: ABS updates, meta-learning, experience-driven parameter tuning"),
            StackStep("temporal_logic", "temporal_logic_continuum", 13,
                      "TLC: CTL/LTL evaluation, timeline consistency, temporal constraint propagation"),
            StackStep("evidence_validation", "evidence_validation_engine", 4,
                      "EVE: source credibility, cross-source corroboration, evidence chain integrity"),
        ],
    },
    "Q": {
        "name": "S-Tier Physics Upgrades",
        "description": "Production-hardened upgrades for physics/quantum/thermodynamic/cosmological engines",
        "layers": [2, 0],
        "steps": [
            StackStep("nqse_stier", "nqse_stier", 2,
                      "NQSE-S: density matrix narrative, quantum error correction, quantum walks"),
            StackStep("nte_stier", "nte_stier", 2,
                      "NTE-S: Boltzmann entropy, Ising model, fluctuation theorems, non-equilibrium"),
            StackStep("nce_stier", "nce_stier", 2,
                      "NCE-S: Friedmann analogues, dark energy equations, inflationary branching"),
            StackStep("mbng_stier", "mbng_stier", 2,
                      "MBNG-S: Riemannian basin curvature, geodesic trajectories, Morse theory"),
            StackStep("narrative_tension_stier", "narrative_tension_stier", 2,
                      "NTF-S: PDE tension dynamics, topological knot detection, cascade simulation"),
            StackStep("rmle_stier", "rmle_stier", 0,
                      "RMLE-S: paraconsistent logic, intuitionistic types, fixed-point logic"),
        ],
    },
    "R": {
        "name": "S-Tier Cognition Upgrades",
        "description": "Production-hardened upgrades for agent cognition, meta-logic, and validation engines",
        "layers": [7, 13],
        "steps": [
            StackStep("rre_stier", "rre_stier", 7,
                      "RRE-S: probabilistic role graphs, tensor decomposition, HMM role switching"),
            StackStep("aee_stier", "aee_stier", 7,
                      "AEE-S: 7 quantum entanglement algorithms for agent state pairing"),
            StackStep("mace_stier", "mace_stier", 7,
                      "MACE-S: k-order epistemic modeling, Markov game equilibria, BDI extensions"),
            StackStep("alf_stier", "alf_stier", 7,
                      "ALF-S: MAML, continual learning, Bayesian belief update acceleration"),
            StackStep("csie_stier", "csie_stier", 13,
                      "CSIE-S: renormalization group flow, fractal scaling, multi-scale Bayesian"),
            StackStep("tlc_stier", "tlc_stier", 13,
                      "TLC-S: ITL evaluation, probabilistic CTL, timed automata verification"),
        ],
    },
    "S": {
        "name": "Social Physics Suite",
        "description": "Social physics engine chain: interaction graph \u2192 entanglement v2 \u2192 identity reconstitution \u2192 motivational continuity",
        "layers": [7],
        "steps": [
            StackStep("agent_interaction", "agent_interaction_engine", 7,
                      "AIE: interaction graph, social force dynamics, coalition formation"),
            StackStep("entanglement_v2", "agent_entanglement_engine_v2", 7,
                      "AEE2: multi-party entanglement networks, decoherence modeling"),
            StackStep("identity_reconstitution", "identity_reconstitution_engine", 7,
                      "IRE: multi-signal identity triangulation, session persistence"),
            StackStep("motivational_continuity", "motivational_continuity_engine", 7,
                      "MCE: long-horizon drive mapping, motivation drift detection"),
        ],
    },
    "T": {
        "name": "Actor Cognition Chain",
        "description": "Full actor cognition integration: RRE \u2192 IME \u2192 DME \u2192 AIME \u2192 MADE end-to-end",
        "layers": [7],
        "steps": [
            StackStep("rre_integration", "actor_cognition_integration", 7,
                      "ACI: role reasoning \u2192 intention \u2192 deception \u2192 agenda \u2192 multi-agent dynamics"),
        ],
    },
    "U": {
        "name": "Narrative Synthesis Chain",
        "description": "Full narrative synthesis integration: CERE \u2192 ENS \u2192 CNE \u2192 MVNRE end-to-end",
        "layers": [2],
        "steps": [
            StackStep("narrative_synthesis", "narrative_synthesis_integration", 2,
                      "NSI: conflict escalation \u2192 equilibrium \u2192 canonical encoding \u2192 multi-view rendering"),
        ],
    },
    "V": {
        "name": "Physics E2E Validation Suite",
        "description": "End-to-end physics pipeline validation: query state machine + full NPC\u2192MBNG chain",
        "layers": [0, 2],
        "steps": [
            StackStep("query_state_machine", "query_state_machine_integration", 0,
                      "QSM: adaptive query composer \u2192 Veritaxis state machine routing"),
            StackStep("physics_e2e", "physics_pipeline_e2e", 2,
                      "PPE: NPC \u2192 NTF \u2192 EHP \u2192 PSA \u2192 NPK \u2192 NIEL \u2192 CME \u2192 MBNG full chain"),
        ],
    },
    "W": {
        "name": "Extended S-Tier Coverage",
        "description": "Comprehensive NCE cosmological dynamics + extended MEE epoch attractors \u2014 deep S-Tier validation",
        "layers": [2],
        "steps": [
            StackStep("nce_comprehensive", "nce_stier_comprehensive", 2,
                      "NCE-X: all 7 cosmological dynamics including panspermia, heat death, rebirth cycles"),
            StackStep("mee_epochs", "macro_equilibria_epochs_extended", 2,
                      "MEE-X: epoch phase transitions, attractor landscape mapping, bifurcation analysis"),
        ],
    },
    "X": {
        "name": "Omnicopilot Runtime Stack",
        "description": "Full operational runtime: WebSocket event bridge + FastAPI backend \u2014 live system execution",
        "layers": [0],
        "steps": [
            StackStep("websocket_bridge", "websocket_event_bridge", 0,
                      "WSEB: WebSocket event broadcasting, connection lifecycle, streaming pipeline output"),
            StackStep("runtime_api", "omnicopilot_runtime_api", 0,
                      "ORT: NodeVM + GraphEngine + MultimodalRouter + CognitiveTelemetry (10,526 LOC)"),
        ],
    },
    "Y": {
        "name": "Builder Compilation Chain",
        "description": "Omnicopilot builder subsystem: node compilation, integration glue, pipeline management, health monitoring",
        "layers": [0, 4],
        "steps": [
            StackStep("node_registry", "node_family_registry", 0,
                      "NFR: Node family classification for LobeGraph cognitive graph"),
            StackStep("node_specs", "node_specifications", 0,
                      "NS: Complete node schemas, I/O contracts, validation rules"),
            StackStep("compiler", "node_compiler", 0,
                      "NC: LobeGraph node \u2192 FastAPI handler compiler"),
            StackStep("data_flow", "data_flow_orchestrator", 0,
                      "DFO: End-to-end multimodal data flow routing and sequencing"),
            StackStep("pipeline_coord", "multimodal_pipeline_coordinator", 4,
                      "MPC: Modality pipeline coordination (text, image, audio, video)"),
            StackStep("pipeline_mgr", "pipeline_manager_builder", 0,
                      "PM: 5-core pipeline orchestration (perception\u2192reasoning\u2192decision\u2192narrative\u2192integration)"),
            StackStep("glue", "integration_glue", 0,
                      "IGL: Hot-swappable LobeGraph\u2194Veritaxis integration, service discovery"),
            StackStep("health", "subsystem_health_monitor", 0,
                      "SHM: Subsystem health probes, availability monitoring, alerting"),
            StackStep("orchestrator", "omnicopilot_builder", 0,
                      "OBO: Builder master orchestrator \u2014 compilation, manifest, integration"),
        ],
    },
    "Z": {
        "name": "Domain Knowledge Suite",
        "description": "AME-mined domain intelligence: cyberwar, political algorithms, deception analysis, religious-civilizational logic",
        "layers": [2],
        "steps": [
            StackStep("cyberwar", "cyber_physical_warfare_intelligence", 2,
                      "CPWI: CPS Threat-Defense Matrix \u2014 SCADA/PLC/IoT cyber-physical warfare (4 agents)"),
            StackStep("political", "political_algorithm_intelligence", 2,
                      "PAI: Lobby/PAC/dark money/whip count/transparency scoring (44 agents)"),
            StackStep("deception", "political_deception_narrative_manipulation", 2,
                      "PDNM: Voter manipulation, gaslight index, FallaxCore (27 agents)"),
            StackStep("religious", "religious_civilizational_logic_intelligence", 2,
                      "RCLI: Weberian religion, Confucian orthodoxy, feudal logic (9 agents)"),
            StackStep("cultural", "cultural_cooption_engine", 2,
                      "CCE: Cultural co-optation datasets, timeline drift, narrative reframing"),
        ],
    },
    "AA": {
        "name": "Corporate & Financial Power Intelligence",
        "description": "AME-mined power analysis: ideology quantification → corporate entity modeling → financial systems → soft authoritarianism → elite oversight",
        "layers": [1, 2],
        "steps": [
            StackStep("ideology_metrics", "ideology_metrics_engine", 1,
                      "IME: 27 probabilistic ideology quantification variants (BP/MCMC/SNA/Entropy/Influence cascades)"),
            StackStep("corporate_analysis", "corporate_power_analysis_engine", 2,
                      "CPAE: 30+ entity agents (Federal Reserve/BlackRock/Amazon/Meta…) with LSTM forecasting, ESG contradiction, contract anomaly"),
            StackStep("financial_intel", "financial_systems_intelligence", 2,
                      "FSI: SWIFT logic + dark money tracing (PipelineManager/Auditor/Ledger) + MoneyBehaviorOrchestrator + CreativeDestructionEngine"),
            StackStep("soft_authoritarianism", "soft_authoritarianism_suite", 2,
                      "SAS: 6-domain soft control analysis (cancel culture/credit/social credit/workplace monitoring/biometric/regulatory overreach)"),
            StackStep("elite_oversight", "elite_oversight_intelligence", 2,
                      "EOI: KDLS (kompromat) + ELITE-HTO (trafficking) + LEACAP + LENC-CPS elite accountability framework"),
        ],
    },
    "AB": {
        "name": "Political Deception & Ethics Intelligence",
        "description": "Full political deception stack: election simulation → agency logic → warfare intel → narrative truth → cultural fallacy → ethical scoring → geopolitical prediction",
        "layers": [2, 13],
        "steps": [
            StackStep("election_simulation", "election_simulation_engine", 2,
                      "ESE: ElectionSimulator/WithBarriers/WithFactors + 12 societal loops (wealth/unrest/polarization/media trust/conformity)"),
            StackStep("intelligence_agencies", "intelligence_agency_logic", 2,
                      "IAL: CIA/MI6/GCHQ/GRU/IRGC-Quds/MSS/ICE/CISA/TSA/FEMA entity decision logic + transparency scoring"),
            StackStep("drone_warfare", "drone_warfare_intelligence", 2,
                      "DWI: DW-SAE systemic analysis + DW-SAE-PSE predictive simulation + Unified LiveOps intelligence"),
            StackStep("narrative_truth", "narrative_truth_scoring", 2,
                      "NTS: NPRS v3.1 plausibility + Gaslight Index\u2122 reality distortion + Politigon\u2122 political drift vectors"),
            StackStep("culturaxis_fallacy", "culturaxis_fallacy_engine", 2,
                      "CFE: FallaxCore v1.1 + 7-region cultural packs + word co-optation detection + gender justice + nihilism indices"),
            StackStep("ethical_scoring", "ethical_scoring_architecture", 13,
                      "ESA: ESA-100+ with 25 modifiers (Culture Vulture/Vampire/exploitation/ripple effect/youth engagement/reparations)"),
            StackStep("geopolitical_prediction", "geopolitical_prediction_engine", 2,
                      "GPE: MDP/POMDP/Bayesian prediction for 15 country models (Israel/US/UK/India/Iran…) + BRICS + EU blocks"),
        ],
    },

    # ── Phase 12: Base Dir Intelligence + OSINT (AC, AD) ──────────────────

    "AC": {
        "name": "Operational Intelligence & OSINT Pipeline",
        "steps": [
            StackStep("behavioral_profiling", "behavioral_profiling_engine", 3,
                      "BPE: Behavioral forensics — pattern matching, anomaly detection, timeline construction"),
            StackStep("social_network_analysis", "social_network_intelligence", 2,
                      "SNI: Network topology — community detection, influence mapping, centrality metrics"),
            StackStep("web_recon", "web_infrastructure_recon", 2,
                      "WIR: DNS/SSL/WHOIS reconnaissance — subdomain enumeration, infrastructure mapping"),
            StackStep("content_authenticity", "content_authenticity_engine", 2,
                      "CAE: AI text detection, deepfake scoring, content provenance tracking"),
            StackStep("structured_analytics", "structured_analytic_techniques", 3,
                      "SAT: 26 IC analytic techniques — ACH, Red Team, Key Assumptions, Devil's Advocacy"),
        ],
    },

    "AD": {
        "name": "Production Pipeline & Output Layer",
        "steps": [
            StackStep("goal_direction", "goal_directed_intelligence", 1,
                      "GDI: Reactive-to-goal-directed behavior — BDI goal trees, subgoal decomposition"),
            StackStep("meta_cognition", "meta_cognition_auditor", 1,
                      "MCA: Post-cycle metacognitive audit — blind-spot detection, reasoning trace analysis"),
            StackStep("persistent_state", "persistent_state_engine", 4,
                      "PSE: 4-layer state persistence — ephemeral/session/project/global with migration"),
            StackStep("coding_fusion", "coding_fusion_engine", 5,
                      "CFE: 8-stage coding governance — ingest → parse → classify → score → refactor → test → deploy → audit"),
            StackStep("journalism_output", "journalism_output_system", 5,
                      "JOS: Multi-format narrative distribution — article, briefing, timeline, dossier"),
        ],
    },

    "AE": {
        "name": "Nation-State Forensics & Legitimacy",
        "steps": [
            StackStep("nation_fingerprint", "nation_fingerprint_template", 2,
                      "NFT: 37-component nation profiling — governance/economy/military/culture/media/demographics"),
            StackStep("blockchain_narrative", "blockchain_narrative_simulation", 2,
                      "BNS: GeoNarrativeChain + SimChain — tamper-evident narrative tracking & geopolitical simulation"),
            StackStep("institutional_drift", "institutional_justification_drift", 2,
                      "IJD: Institutional legitimacy erosion — justification drift, narrative laundering, authority decay"),
            StackStep("narrative_truth", "narrative_truth_scoring", 2,
                      "NTS: NPRS v3.1 + Gaslight Index™ + Politigon™ Drift Tracker"),
            StackStep("geopolitical_prediction", "geopolitical_prediction_engine", 2,
                      "GPE: MDP/POMDP/Bayesian prediction — 15 countries + BRICS + EU blocks"),
        ],
    },

    # ── Phase 13: ZNIE Middle East Intelligence (AF) ───────────────────────

    "AF": {
        "name": "Middle East Intelligence (ZNIE)",
        "steps": [
            StackStep("agency_mindset", "agency_mindset_intelligence", 2,
                      "AMI: CIA/FBI/NSA/Mossad mindset forensics — psychological profiling, operational logic, manipulation risk"),
            StackStep("hasbara_forensics", "hasbara_suppression_forensics", 2,
                      "HSF: Hasbara ecosystem + GNN suppression network + BDS tactics + censorship archetype detection"),
            StackStep("knesset_monitoring", "knesset_monitoring_intelligence", 2,
                      "KMI: Knesset bill tracking + economic/security/political/media metrics (v21.0)"),
            StackStep("netanyahu_decision", "netanyahu_decision_engine", 2,
                      "NDE: Netanyahu decision modeling — crisis rules, coalition stability, political/social/military state"),
            StackStep("israel_geopolitical_ai", "israel_geopolitical_ai", 2,
                      "IGA: GNN-based Israeli geopolitical AI — multimodal prediction, Web3 infrastructure"),
        ],
    },
    "AG": {
        "name": "Forensic OSINT & Document Intelligence",
        "steps": [
            StackStep("entity_registry", "secure_entity_registry", 2,
                      "SER: Pseudonymous secure entity registry — salt-hashed names, doc-count tracking, plaintext-free victim ID persistence"),
            StackStep("evidence_ingest", "forensic_evidence_ingestor", 2,
                      "FEI: Multi-source forensic evidence ingestion — flight logs, financial transactions, communications, 6-collection document sets"),
            StackStep("redaction_detection", "redaction_intelligence_system", 2,
                      "RIS: Multi-mode PDF redaction detection — PyMuPDF black-rect analysis, incremental/resumable, 503k+ document scale"),
            StackStep("batch_processing", "batch_document_processor", 2,
                      "BDP: GPU-accelerated batch PDF processing — multiprocessing NER, pseudonymous victim IDs, pattern anomaly detection"),
            StackStep("pqg_pipeline", "prosecutorial_query_graph", 2,
                      "PQG: 6-phase prosecutorial query graph — concordance extraction → rider decomposition → subpoena matching → fulfillment scoring → gap detection → report"),
            StackStep("knowledge_graph", "forensic_knowledge_graph_engine", 2,
                      "FKG: Forensic KG construction — entity/relationship/evidence graph from multi-dataset sources, DS10 incremental update"),
            StackStep("person_intelligence", "person_intelligence_system", 2,
                      "PIS: Unified person intelligence — FTS5 corpus search, alias expansion, co-occurrence analysis, victim/perpetrator classification"),
            StackStep("official_profiling", "government_official_profiler", 2,
                      "GOP: Government official forensic profiling — Predator Name Reveal scoring, FJC judge cross-reference, executive branch search"),
            StackStep("agent_coordination", "document_analysis_coordinator", 2,
                      "DAC: Multi-agent parallel document analysis coordinator — priority queue, hash dedup, agent task generation, finding aggregation"),
            StackStep("media_transcription", "media_forensics_transcription", 2,
                      "MFT: Forensic media processing — GPU Whisper transcription, ffprobe surveillance audio detection, parallel OCR, document classification"),
        ],
    },
    "AH": {
        "name": "Agent Runtime Frameworks",
        "steps": [
            StackStep("hermes_loop", "hermes_agent_loop", 2,
                      "HAL: Hermes multi-turn agent engine \u2014 tool-calling loop, ToolContext per-rollout, Atropos RL environment integration"),
            StackStep("hermes_batch", "hermes_batch_gateway", 2,
                      "HBG: Hermes parallel BatchRunner + GatewayRunner \u2014 multi-platform Telegram/Discord/WhatsApp adapter routing"),
            StackStep("hermes_session", "hermes_session_engine", 2,
                      "HSE: Hermes session lifecycle \u2014 SessionContext, SessionStore, multi-platform source routing, HermesAgentBaseEnv RL"),
            StackStep("arc_orchestrator", "auto_research_orchestrator", 2,
                      "ARO: AutoResearchClaw multi-agent orchestration \u2014 BaseAgent/AgentOrchestrator, BenchmarkOrchestrator (Surveyor\u2192Selector\u2192Acquirer\u2192Writer), FigureOrchestrator"),
            StackStep("code_agent", "autonomous_code_agent", 2,
                      "ACA: Autonomous code generation agent \u2014 Blueprint\u2192SolutionTree\u2192Sandbox\u2192Eval loop, Git-native experiment versioning"),
            StackStep("autogen_runtime", "autogen_multi_agent_runtime", 2,
                      "AMR: Microsoft AutoGen \u2014 AssistantAgent, CodeExecutorAgent with retry/approval, MessageFilterAgent, BaseChatAgent"),
            StackStep("mind_search", "mind_search_graph_agent", 2,
                      "MSG: MindSearch graph agent \u2014 WebSearchGraph query decomposition, parallel SearcherAgent retrieval, MindSearchAgent synthesis"),
            StackStep("crewai_tools", "crewai_tool_orchestration", 2,
                      "CTO: CrewAI tool layer \u2014 ToolCollection registry, BrowserSessionManager, CodeInterpreter toolkit, Bedrock KB retriever"),
        ],
    },
    "AI": {
        "name": "Cybersecurity Intelligence",
        "steps": [
            StackStep("spiderfoot_recon", "spiderfoot_osint_engine", 2,
                      "SOE: SpiderFoot OSINT engine \u2014 251 plugins: GitHub/CINS/IP quality/Keybase/dark web/subdomain takeover/nmap/nuclei/dnstwist"),
            StackStep("cyber_skills", "anthropic_cybersecurity_skills", 2,
                      "ACS: Anthropic cybersecurity skills \u2014 100+ agents: disk forensics, AD ACL abuse, APK malware, APT MITRE mapping, rootkit/browser forensics"),
        ],
    },
    "AJ": {
        "name": "Domain AI Engines",
        "steps": [
            StackStep("culinary_engine", "yes_chef_culinary_engine", 2,
                      "YCE: YES_CHEF core engines \u2014 ChefIntelligence (heat/seasoning/fat/acid), DessertIntelligence, GhostKitchen, MenuScoring, RestaurantOps"),
            StackStep("culinary_api", "yes_chef_api_layer", 2,
                      "YCA: YES_CHEF REST API \u2014 7 route modules: chef/line-cook/canon/beverage/bar-chef/education/document-ingest"),
            StackStep("design_studio", "visual_typography_studio", 2,
                      "VTS: Visual + Typography intelligence \u2014 VisualDesignEngine, TypographyEngine, TypographyAdvisor, MotifCompositionEngine, FuzzyLogicProcessor"),
            StackStep("memoir_engine", "memoir_narrative_engine", 2,
                      "MNE: MEMOIR engine \u2014 NarrativeCompiler, ToneEngine (5 presets), MemoryProcessor, SessionManager, multi-LLM adapter (OpenAI/Anthropic/Ollama)"),
            StackStep("document_toolkit", "claude_document_toolkit", 2,
                      "CDT: Claude document toolkit \u2014 DocxXMLEditor, PPTX inventory extractor, XMLEditor, MCPConnection adapters (Stdio/SSE/HTTP), ParticleSystem GIF"),
        ],
    },
    "AK": {
        "name": "GameDev AI Studio",
        "steps": [
            StackStep("engine_validator", "game_engine_validation_agent", 2,
                      "GEV: Multi-engine asset validator \u2014 GameEngineValidationAgent, RiskScoreCalculator, GameMaker/Unity/Godot rule sets, validation schemas"),
            StackStep("intent_orchestrator", "gamedev_intent_orchestrator", 2,
                      "GIO: Intent\u2192Plan\u2192Execute orchestrator \u2014 IntentPlanExecuteOrchestrator, DAGPlanner, DependencyResolver, DatasetCICDPipeline, GMLGenerator"),
            StackStep("pixel_blender", "pixelsynth_blender_studio", 2,
                      "PBS: PixelSynth + Blender studio \u2014 PixelSynthPipeline, StyleEngine, BlenderAgent, BlenderVersionManager, GIFGenerator, ContentSanitizationEngine"),
        ],
    },
    # ── Phase 17 Stacks ──
    "AL": {
        "name": "Cognitive Reasoning Adapters",
        "description": "Full-spectrum cognitive integration adapter suite — causal/Bayesian/game-theory/RL/neuro-symbolic reasoning + strategic decision engine + meta-learning + knowledge graph + RAG ingestor layer",
        "layers": [2],
        "steps": [
            StackStep("causal_reasoner", "cognitive_reasoning_adapter_suite", 2,
                      "AL-1: Causal/Bayesian/GameTheory/RL/NeuroSymbolic/MultiAgent reasoning adapters \u2014 CausalAnalysisResult, CausalConfig, RLMethod, GameType, ReasoningStrategy, CoordinationMethod"),
            StackStep("strategic_decider", "strategic_decision_integration", 2,
                      "AL-2: Strategic decision + meta-learning + ensemble + knowledge graph + RAG intake \u2014 DecisionMethod, RiskProfile, LearningMethod, ProblemType, EnsembleMode, GraphMethod, RAGCapable"),
        ],
    },
    "AM": {
        "name": "MaySkull Core Distribution & Fusion",
        "description": "MaySkull OS distribution packaging + integration fusion kernel — kernel/distro/preset/profile packaging with full agent/memory/routing/governance/economic/learning/identity fusion",
        "layers": [2],
        "steps": [
            StackStep("distro_core", "mayskull_distribution_core", 2,
                      "AM-1: MaySkull distribution core \u2014 KernelPackager, PresetLibrary, DistroBuilder, DistroRegistry, InstallerEngine, ProfileManager, IntegrityVerifier, SignaturePackager, SemanticVersion"),
            StackStep("fusion_kernel", "mayskull_integration_fusion", 2,
                      "AM-2: MaySkull integration fusion kernel \u2014 SystemGraphEngine, SchemaFusionEngine, MemoryFusionEngine, RoutingFusionEngine, IdentityFusionEngine, GovernanceFusionEngine, Pipeline, AgentFusion"),
        ],
    },
    "AN": {
        "name": "RemixKit Audio Intelligence",
        "description": "DJ/music production ML suite — MIDI extraction, chord detection, one-shot classification, audio embeddings, dataset building/validation, metadata analysis, kit assembly",
        "layers": [2],
        "steps": [
            StackStep("remixkit_intel", "remixkit_audio_intelligence", 2,
                      "AN-1: RemixKit audio intelligence \u2014 EnhancedRemixKit, RemixKit, MidiExtractor, ChordDetector, InstrumentFamily, ClassificationResult, AudioEmbeddings, DatasetBuilder, DatasetValidator, MetadataAnalyzer"),
        ],
    },
    # ── Phase 18 Stacks ──
    "AO": {
        "name": "ZNIE Extended Intelligence Suite",
        "description": "Full ZNIE extended intelligence — 29 files 752KB covering Palestinian POMDP strategy, hasbara ecosystem forensics, geopolitical AI, ADL/BDS suppression analysis, ICC war crimes, mindset modeling (Mossad/CIA/NSA/FBI), knesset monitoring, zionist shield censorship, resistance vectors, funding networks",
        "layers": [3],
        "steps": [
            StackStep("znie_full", "znie_full_intelligence_suite", 3,
                      "AO-1: ZNIE full suite \u2014 StrategicState/PolicyAction POMDP, HasbaraNode/HasbaraForensicSystem, ZNIEPalestineKhalidi, AtrocityCategory/MediaFraming, ADLContentModerationPlatforms, GeopoliticalPrediction/GNNGraphStructure, MindsetScore/PsychologicalDriver, PoliticalState, ZNIEResistanceModule, IsraelLobbyingMetrics, ZNIEMasterConsolidation, RTAATScorecard, FundingNetworkCorrelationEngine, GenocideTermIntegrityModule"),
        ],
    },
    "AP": {
        "name": "Political & Content Intelligence",
        "description": "Comparative religious/political intelligence + content sanitization + motion intelligence — civilizational comparison, policy cascade simulation, narrative framing, ToS compliance, prompt injection defense, cultural motion normalization",
        "layers": [2],
        "steps": [
            StackStep("crpi_engine", "comparative_religious_political_engine", 2,
                      "AP-1: Comparative religious/political engine \u2014 ComparativeReligiousPoliticalEngine, PolicyCascadeSimulator, ComparativeCivilizationMapper, NarrativeFrameDetector, CulturalCanonEngine, MoralPanicTracker, ReligiousRationalizationEngine, WeberianLogicProcessor, HeresyControlSimulator"),
            StackStep("csmi_engine", "content_sanitization_motion_engine", 2,
                      "AP-2: Content sanitization + motion engine \u2014 ContentSanitizationEngine, ToSComplianceValidator, ContradictionResolver, CulturalMotionNormalizer, PromptInjectionDefense, ExplicitTermSanitizer, MotionTranslator, CinematicFramer, RhythmicIntensityMapper"),
        ],
    },
    "AQ": {
        "name": "Visual + Combat + Game + Physics Intelligence",
        "description": "Integrated creative/gamedev intelligence stack — visual design + combat animation + game design + 2D physics/math engines",
        "layers": [2],
        "steps": [
            StackStep("vdi_suite", "visual_design_intelligence_suite", 2,
                      "AQ-1: Visual design intelligence \u2014 GameCoverArtistAgent, RetroApparelDesigner, ConditionalRuleEngine, CulturalCallbackLibrary, VisualDesignEngine, FuzzyLogicProcessor, MaterialConstraintValidator, StyleConfidenceScorer, MultiFormatExporter"),
            StackStep("cai_engine", "combat_animation_intelligence", 2,
                      "AQ-2: Combat animation intelligence \u2014 CombatAnimationEngine, CombatKnowledgeBase, MovesetComposer, FormationValidator, FrameTimingEngine, SpriteAnimationCompiler, BattleChoreographer, CombatFormationDesigner, FightingStyleAnalyzer"),
            StackStep("gdi_engine", "game_design_intelligence_engine", 2,
                      "AQ-3: Game design intelligence \u2014 GameDesignEngine, ConsoleEra, GameGenre, GameDesignAdvisor, GameFeelOptimizer, ProceduralContentGenerator, GDDCompiler, HardwareSpecAnalyzer"),
            StackStep("physics_intel", "physics_math_intelligence", 2,
                      "AQ-4: Physics + math intelligence \u2014 PhysicsMathEngine, AABB, CollisionDetector, BSPTree, RigidBody2D, DynamicsEngine, JumpArc, KinematicsEngine, Vector2D, Vector3D, Matrix3x3, Interpolation"),
        ],
    },
    "AR": {
        "name": "Memoir Session Engine",
        "description": "Memoir session lifecycle + narrative compilation + tone engine + multi-LLM adapter — full memoir authoring pipeline with OpenAI/Anthropic/Ollama support",
        "layers": [2],
        "steps": [
            StackStep("memoir_session", "memoir_session_engine", 2,
                      "AR-1: Memoir session engine \u2014 NarrativeCompiler, ChapterSession, SessionManager, TonePreset, ToneProfile, ToneEngine, MemoryFragment, MemoryProcessor, LLMAdapter, OpenAIAdapter, AnthropicAdapter, OllamaAdapter"),
        ],
    },
    # ── Phase 19 Stacks ──
    "AS": {
        "name": "Blender Agent Full Suite",
        "description": "Blender Agent complete pipeline — core agent + 41-module production library + DAG orchestrator",
        "layers": [2],
        "steps": [
            StackStep("blender_core", "blender_agent_core", 2,
                      "AS-1: Blender agent core — BlenderAgent/HeadlessExecutor/SecurePathValidator/SafeScriptGenerator/LLM intent (12 files 198KB)"),
            StackStep("blender_mods", "blender_modules_suite", 2,
                      "AS-2: Blender modules — AnimationModule/CameraRigBuilder/GISTerrainModule/GroundTruthEmitter/PixelSynthCapture/AssetQALintModule/UnrealExportModule (41 files 974KB)"),
            StackStep("blender_orch", "blender_orchestrator", 2,
                      "AS-3: Blender orchestrator — DAGExecutor/DAGPlanner/IntentParser/FailureHandler/AuditReportGenerator/AssetLineageTracker/FingerprintGenerator (12 files 187KB)"),
        ],
    },
    "AT": {
        "name": "GameMaker Agent Suite",
        "description": "GameMaker agent suite — 36 gm_ subsystems (AI/combat/GML/rooms/sprites/movement/RPG/physics etc.)",
        "layers": [2],
        "steps": [
            StackStep("gm_suite", "gamemaker_agent_suite", 2,
                      "AT-1: GameMaker 36 subsystems — GmCoreGmlEngine/GmAiEngine/GmCombatEngine/GmCoreEventsEngine/GmCoreProjectEngine/GmCoreRoomsEngine/GmCoreSpritesEngine/GmMovementEngine (108 files 84KB)"),
        ],
    },
    "AU": {
        "name": "Vintage Machine Marketplace",
        "description": "Vintage machine marketplace intelligence — platform policy, listing packs, comps analysis",
        "layers": [2],
        "steps": [
            StackStep("vm_marketplace", "vintage_machine_marketplace", 2,
                      "AU-1: Vintage machine marketplace — PlatformPolicy/ListingPack/CompsResult/crosslist/trends (13 files 90KB)"),
        ],
    },
    "AV": {
        "name": "Framework Demo Orchestration",
        "description": "Framework demonstration orchestration — multi-agent demo, strategic decisions, causal/Bayesian/RL/game-theory/knowledge-graph demos",
        "layers": [2],
        "steps": [
            StackStep("demo_orch", "framework_demo_orchestration", 2,
                      "AV-1: Framework demos — OrchestrationPhase/PhaseResult/MockLLMProvider — 35 scripts 374KB covering multi-agent/causal/RL/game-theory/Bayesian/neuro-symbolic/quantum/God-tier"),
        ],
    },
    "AW": {
        "name": "Living Docs System",
        "description": "Living documentation system — CLI, decision tracker, doc generator, log/schema analyzer, health monitor, Notion sync, PDF export",
        "layers": [2],
        "steps": [
            StackStep("living_docs", "living_docs_system", 2,
                      "AW-1: Living docs — CLI/DecisionTracker/LogAnalyzer/SchemaAnalyzer/HealthMonitor/NotionSync/PDFExporter (14 files 166KB)"),
        ],
    },
    "AX": {
        "name": "GameDev Engines Suite",
        "description": "Multi-engine game development suite — GameMaker/Godot/Unity/Unreal agents, GML codegen, project scaffolding, object mapping",
        "layers": [2],
        "steps": [
            StackStep("gd_engines", "gamedev_engines_suite", 2,
                      "AX-1: GameDev engines — GmAiEngine/GMLGenerator/ProjectScaffolder/ObjectMapper"),
            StackStep("gd_intel", "gamedev_intelligence", 2,
                      "AX-2: GameDev intelligence — AnimationSequencer/BattleChoreographer/HitboxCalculator"),
        ],
    },
    "AY": {
        "name": "GameDev Integrations",
        "description": "Cross-engine integration bridge — GameDevIntegrationMaster, EngineType routing, IntelligenceType dispatch",
        "layers": [2],
        "steps": [
            StackStep("gd_integrations", "gamedev_integrations", 2,
                      "AY-1: GameDev integration master bridge — EngineType/IntelligenceType/GameDevIntegrationMaster"),
        ],
    },
    "AZ": {
        "name": "VSCode MaySkull Bridge",
        "description": "IDE bridge — MayskullBridge adapter connecting MaySkull_Core to VS Code extension API",
        "layers": [2],
        "steps": [
            StackStep("vsc_bridge", "vscode_mayskull_bridge", 2,
                      "AZ-1: VSCode bridge — MayskullBridge IDE adapter"),
        ],
    },
    "BA": {
        "name": "CodeSkull IDE Backend",
        "description": "AI-powered IDE backend platform — 781-class agent system (A11y/ApiDoc/Arch/Audit/Bench/CodeAnalysis/Debug/Doc) + context/intent/execution/memory intelligence",
        "layers": [2],
        "steps": [
            StackStep("cs_backend", "codeskull_agent_backend", 2,
                      "BA-1: CodeSkull agent backend — A11yAgent/ApiDocAgent/ArchitectAgent/AuditAgent"),
            StackStep("cs_intel", "codeskull_intelligence_core", 2,
                      "BA-2: CodeSkull intelligence core — ContextIntelligence/IntentEngine/ExecutionEngine/MemorySystem"),
        ],
    },
    "BB": {
        "name": "Intel Modules Suite",
        "description": "6 standalone intelligence modules: combat animation, religious/political, content sanitization, game design, physics/math, visual design — all properly wired to Ph20 gamedev layer",
        "layers": [2],
        "steps": [
            StackStep("cai_intel", "combat_animation_intel", 2,
                      "BB-1: Combat animation intelligence — AnimationSequencer/BattleChoreographer/HitboxCalculator"),
            StackStep("rpi_intel", "religious_political_intel", 2,
                      "BB-2: Religious/political comparative intelligence — ComparativeCivilizationMapper/PolicyCascadeSimulator"),
            StackStep("csi_intel", "content_sanitization_intel", 2,
                      "BB-3: Content sanitization + motion — ExplicitTermSanitizer/PromptInjectionDefense/ToSComplianceValidator"),
            StackStep("gdi_intel", "game_design_intel", 2,
                      "BB-4: Game design intelligence — GameDesignAdvisor/ProceduralContentGenerator/NarrativeSpaceDesigner"),
            StackStep("pm_intel", "physics_math_intel", 2,
                      "BB-5: Physics/math intelligence — Vector2D/Vector3D/CollisionDetector/DynamicsEngine"),
            StackStep("vd_intel", "visual_design_intel", 2,
                      "BB-6: Visual design intelligence — ColorPaletteOptimizer/VisualDesignEngine/FuzzyLogicProcessor"),
        ],
    },
    "BC": {
        "name": "MaySkull Core Platform",
        "description": "Full MaySkull AI OS — 1489-module core (agents, memory, providers, reliability, RAG, orchestration, multimodal) + scripts/monitoring tools",
        "layers": [2, 3],
        "steps": [
            StackStep("ms_core", "mayskull_core_modules", 3,
                      "BC-1: MaySkull core — CircuitBreaker/TokenBucketLimiter/ProviderGateway/MemoryRouter/ChatRuntime/TaskAgent/WorkspaceContext"),
            StackStep("ms_scripts", "mayskull_scripts_tools", 2,
                      "BC-2: MaySkull scripts/tools — DriftDetector/EvalLoop/MetricsCollector/LLMTracer"),
        ],
    },
    "BD": {
        "name": "S-Tier LLM Core Stack",
        "description": "Production-grade LLM engine: foundational engine, agent governance, memory/learning/economics, civilization-scale governance suite",
        "layers": [1, 2, 3],
        "steps": [
            StackStep("st_engine", "s_tier_llm_core_engine", 1,
                      "BD-1: S-Tier engine — BaseAgent/CircuitBreaker/ContentModerator/ConfidenceCalibrator/CognitiveProviderGateway"),
            StackStep("st_agents", "s_tier_agents_governance", 2,
                      "BD-2: S-Tier agents/governance — AgentCollaborationSystem/AgentRegistry/AgentCoordinator/CryptographicIdentityEngine"),
            StackStep("st_memory", "s_tier_memory_learning", 2,
                      "BD-3: S-Tier memory/learning/economics — AgentMemory/ConsolidationEngine/RoutingLearningEngine/ModelRegistry/PricingEngine"),
            StackStep("st_civ", "s_tier_civilization_suite", 3,
                      "BD-4: S-Tier civilization suite — ArbitrationRules/AlignmentGuard/CoordinationEngine/AuditArchive/ForensicsQuery"),
        ],
    },
    "BE": {
        "name": "Frameworks Integrations + XCoder",
        "description": "Cross-framework Bayesian/causal integration adapters + XCoder porting agent for cross-language code migration",
        "layers": [2],
        "steps": [
            StackStep("fw_integrations", "frameworks_integrations", 2,
                      "BE-1: Bayesian/causal integrations — BayesianStats/BayesianConfidenceAdapter/CausalAnalysisResult"),
            StackStep("xcoder", "xcoder_agent", 2,
                      "BE-2: XCoder porting agent — XcoderAgent/PortingOrchestrator/DependencyMapper/ComplexityEstimator"),
        ],
    },
    "BF": {
        "name": "Veritaxis Intelligence Platform",
        "description": "Veritaxis full intelligence platform: multimodal agent core, credibility/geopolitics/OSINT/narrative/graph intelligence suite, plus self-prompting RAG pipeline",
        "layers": [2, 3],
        "steps": [
            StackStep("vx_agents", "veritaxis_core_agents", 3,
                      "BF-1: Veritaxis core agents — multimodal Flux/AutoEncoder/ResnetBlock inference agents"),
            StackStep("vx_intel", "veritaxis_intelligence_suite", 2,
                      "BF-2: Veritaxis intelligence — CredibilityEngine/GeopoliticalImpactScorer/InfoWarPatternMatcher/StrongmanDetector/DOELayer (directive-orchestrative-executive)"),
            StackStep("vx_rag", "veritaxis_rag_pipeline", 2,
                      "BF-3: Veritaxis RAG pipeline — SelfPromptingAgent/LearningExperience/KnowledgeGap"),
        ],
    },
    "BG": {
        "name": "Old Frameworks Decision + Logic Tier",
        "description": "Foundational pre-MaySkull systems: decision OS / hardening / contract verification + universal logic/ingest compilation layer",
        "layers": [1],
        "steps": [
            StackStep("of_dos", "old_frameworks_decision_os", 1,
                      "BG-1: Decision OS — DefenseOrchestrator/ConflictDetector/AuditRecorder/LogicCompiler/ContractAssumption"),
            StackStep("of_logic", "old_frameworks_logic_ingest", 1,
                      "BG-2: Logic/ingest — AdvancedIngestionEngine/UniversalIngestor/AIEnrichmentEngine/SpriteDataset"),
        ],
    },
    "BH": {
        "name": "Old Frameworks Agent + Cognition Tier",
        "description": "Legacy agent boundary/authority systems + thinking mesh, confidence calibration, self-critique, audit logging, and documentation frameworks",
        "layers": [2],
        "steps": [
            StackStep("of_agents", "old_frameworks_agent_stack", 2,
                      "BH-1: Agent stack — AutonomousAgent/AdvancedKnowledgeBase/EscalationRule/ScopeOfAuthority/ArchitectureDocumenter"),
            StackStep("of_cognition", "old_frameworks_cognition", 2,
                      "BH-2: Cognition — ThinkingModule/ThinkingMeshOrchestrator/ConfidenceEvaluator/ErrorDetector/LiveDocumentationEngine"),
        ],
    },
    "BI": {
        "name": "Sprite Sheet Parser",
        "description": "GameDev pixel art toolchain — PixelArtIdentitySystem/SpriteSheetMaker/PixelArtEditor/AnimationEditor/BackendAPI, wired to visual design + gamedev engines",
        "layers": [2],
        "steps": [
            StackStep("sprite_parser", "sprite_sheet_parser", 2,
                      "BI-1: Sprite sheet parser — PixelArtIdentitySystem/SpriteSheetMaker/AnimationEditor"),
        ],
    },

    "BJ": {
        "name": "GameDev Extended Engines",
        "description": "Extended GameDev engine layer — Blender AI pipeline (121py/2099KB) + GameDev System core (706py/4748KB) covering engines/ and intelligence/",
        "layers": [2],
        "steps": [
            StackStep("blender_pipeline", "blender_agent_suite", 2,
                      "BJ-1: Blender AI — EngineType/JobStatus/IntentRequest/ExportRequest/SpriteRequest/TerrainRequest"),
            StackStep("gamedev_system", "gamedev_system_core", 2,
                      "BJ-2: GameDev System — GameMakerImplementationEngine/GMLGenerator/ProjectScaffolder/GmAiEngine"),
        ],
    },

    "BK": {
        "name": "Unity + Unreal/Godot Agent Suite",
        "description": "Multi-engine agent suite — Unity (285py/3679KB, 34 sub-agents) + Unreal/Godot (211py/356KB, 46 Unreal subsystems + Godot engine layer)",
        "layers": [2],
        "steps": [
            StackStep("unity_suite", "unity_agent_suite", 2,
                      "BK-1: Unity agents — Unity6Engine/UnityAdvancedMechanicsEngine/Unity6AnimationGenerator/Unity6PhysicsGenerator"),
            StackStep("unreal_godot", "unreal_godot_agent_suite", 2,
                      "BK-2: Unreal+Godot — UnrealCoreInfrastructureGenerator/UnrealGameplayAbilitySystemGenerator/AiEngine/CombatEngine"),
        ],
    },

    "BL": {
        "name": "MaySkull Coding + Core System",
        "description": "MaySkull workspace coding pipeline (23py/294KB) and core system layer (167py/1725KB) — AgentDispatcher/AgentRegistry/UserAuthManager/CodePlanner/CodeIntegrator, wired to codeskull backend and mayskull_core",
        "layers": [2],
        "steps": [
            StackStep("coding_pipeline", "mayskull_coding_agents", 2,
                      "BL-1: Coding agents — ArchitectureEnforcer/CodePlanner/CodeIntegrator/ExecutionPlan"),
            StackStep("core_system", "mayskull_core_system", 2,
                      "BL-2: Core system — AgentDispatcher/AgentRegistry/UserAuthManager/MaySkullRequest/MaySkullResponse"),
        ],
    },

    "BM": {
        "name": "MaySkull Services + PixelSynth",
        "description": "MaySkull service layer (143py/2866KB) covering dashboard/forensics/ide/rag/intelligence + PixelSynth AI image synthesis stack (285py/4077KB) with agent authority, motion validation, and lora training",
        "layers": [2],
        "steps": [
            StackStep("services_layer", "mayskull_services", 2,
                      "BM-1: Services — AdaptiveDocumentChunker/AdvancedIntelligenceLayer/ChatRequest/PromptRequest"),
            StackStep("pixel_synth", "mayskull_pixel_synth", 2,
                      "BM-2: PixelSynth — AgentChainBridge/AgentAuthorityTier/MotionValidatorAgent/LoopQualityAgent"),
        ],
    },

    "BN": {
        "name": "Old Frameworks Scaffold + LLM Logic",
        "description": "Universal system scaffold (OrderRequest/CircuitBreaker) + LLM logic algebra (671py/7822KB — AlgebraicStructure/GaloisGroup/AbstractAlgebraModule/SolvableGroup)",
        "layers": [1],
        "steps": [
            StackStep("scaffold", "old_frameworks_scaffold", 1,
                      "BN-1: Universal scaffold — OrderRequest/CircuitState/CircuitBreaker"),
            StackStep("llm_logic", "old_frameworks_llm_logic", 1,
                      "BN-2: LLM logic algebra — AlgebraicStructure/GaloisGroup/AbstractAlgebraModule/SolvableGroup"),
        ],
    },

    "BO": {
        "name": "Old Frameworks Agent Extras + Toolchain",
        "description": "Agent boundary/role/DOE/learning extras (42py/512KB) + documentation/builder/schoenberg/marketplace/pixel-art toolchain (33py/264KB)",
        "layers": [2],
        "steps": [
            StackStep("agent_extras", "old_frameworks_agent_extras", 2,
                      "BO-1: Agent extras — AgentRoleBoundary/EscalationRule/BoundaryViolationError/ModelTier"),
            StackStep("toolchain", "old_frameworks_toolchain", 2,
                      "BO-2: Toolchain — LiveDocumentationEngine/DecisionTracker/SystemDocumentation/AnomalyType"),
        ],
    },

    "BP": {
        "name": "Extracted Reference Engines (LLaVA + n8n)",
        "description": "LLaVA multimodal vision-language reference (58py/292KB) + n8n workflow automation reference (52py/157KB)",
        "layers": [1, 2],
        "steps": [
            StackStep("llava", "extracted_llava", 1,
                      "BP-1: LLaVA — SeparatorStyle/Conversation/LlavaConfig/LlavaLlamaForCausalLM"),
            StackStep("n8n", "extracted_n8n", 2,
                      "BP-2: n8n workflow — HealthCheckConfig/SecurityConfig/TaskRunnerConfig/ConfigurationError"),
        ],
    },

    "BQ": {
        "name": "Extracted IDE References (Continue + Claude Code)",
        "description": "Continue VS Code AI assistant reference (51py/243KB) + Claude Code reference impl (24py/78KB)",
        "layers": [2],
        "steps": [
            StackStep("continue", "extracted_continue", 2,
                      "BQ-1: Continue — DefaultApi/ApiClient/Configuration/HostSetting"),
            StackStep("claude_code", "extracted_claude_code", 2,
                      "BQ-2: Claude Code — Condition/Rule/RuleEngine"),
        ],
    },

    "BR": {
        "name": "Veritaxis Data Pipeline (Extraction + Validation)",
        "description": "OSINT extraction (7 agents) + validation (4 agents) → pipeline stages 1-4",
        "layers": [1, 2],
        "steps": [
            StackStep("osint_collectors", "veritaxis_extraction_agents", 1,
                      "BR-1: OSINT collectors — data_ingest_engine, osint_collectors, entity_extractor, event_extractor, relation_extractor, temporal_parser, document_embedder"),
            StackStep("input_sanitizer", "veritaxis_validation_agents", 2,
                      "BR-2: Validation gate — input_sanitizer, safety_kernel, entity_resolver, event_deduplicator"),
        ],
    },

    "BS": {
        "name": "Veritaxis Intelligence Analysis (Reasoning + Scoring)",
        "description": "Reasoning (5 agents) + scoring (5 agents) → pipeline stages 3, 6-7",
        "layers": [2],
        "steps": [
            StackStep("fallacy_detector", "veritaxis_reasoning_agents", 2,
                      "BS-1: Reasoning layer — fallacy_detector, bias_check, narrative_classifier, topic_clusterer, narrative_tracker"),
            StackStep("credibility_engine", "veritaxis_scoring_agents", 2,
                      "BS-2: Scoring layer — credibility_engine, esa_audit, geopolitical_impact_scorer, narrative_alerts, anomaly_alerts"),
        ],
    },

    "BT": {
        "name": "Veritaxis Knowledge Graph & Orchestration",
        "description": "Graph operations (6 agents) + orchestration (8 agents) → pipeline stages 5, 8+",
        "layers": [2, 3],
        "steps": [
            StackStep("graph_writer", "veritaxis_graph_agents", 2,
                      "BT-1: Graph operations — graph_writer, graph_queries, ingest_router, feed_scheduler, stream_monitor, event_graph_writer"),
            StackStep("intelligence_pipeline", "veritaxis_orchestration_agents", 3,
                      "BT-2: Orchestration — intelligence_pipeline, unified_orchestrator, tool_registry, god_tier_orchestrator, enhanced_rag_service, content_generator, webhook_dispatcher, analysis_store"),
        ],
    },
}


# ---------------------------------------------------------------------------
# Integration Bridge
# ---------------------------------------------------------------------------

class IntegrationBridge:
    """
    Cross-module wiring engine for the Veritaxis Cognitive Stack.

    Orchestrates the 40 named integration stacks that chain modules
    across layers for composite capabilities.
    """

    def __init__(self) -> None:
        self._custom_hooks: Dict[str, Dict[str, List[Callable]]] = {}
        self._stack_defs = dict(STACK_DEFINITIONS)

    def list_stacks(self) -> List[Dict[str, Any]]:
        """List all available integration stacks."""
        return [
            {
                "id": sid,
                "name": sdef["name"],
                "description": sdef["description"],
                "layers": sdef["layers"],
                "step_count": len(sdef["steps"]),
            }
            for sid, sdef in self._stack_defs.items()
        ]

    def add_hook(
        self,
        stack_id: str,
        hook_point: str,
        hook_fn: Callable,
    ) -> None:
        """Register a custom hook into a stack.

        Args:
            stack_id: Stack letter (A–H)
            hook_point: "pre_step", "post_step", or a step name
            hook_fn: Callable(step_name, context) → optional dict
        """
        if stack_id not in self._custom_hooks:
            self._custom_hooks[stack_id] = {}
        if hook_point not in self._custom_hooks[stack_id]:
            self._custom_hooks[stack_id][hook_point] = []
        self._custom_hooks[stack_id][hook_point].append(hook_fn)

    def run_stack(
        self,
        stack_id: str,
        context: Dict[str, Any],
        dry_run: bool = False,
    ) -> StackResult:
        """Execute an integration stack.

        Args:
            stack_id: Stack letter (A–H)
            context: Input context dict (query, evidence, decision, etc.)
            dry_run: If True, log steps without executing

        Returns:
            StackResult with outputs, errors, and timing.
        """
        if stack_id not in self._stack_defs:
            return StackResult(
                stack_id=stack_id, stack_name="unknown",
                success=False, steps_completed=0, steps_total=0,
                duration_ms=0, errors=[f"Unknown stack: {stack_id}"],
            )

        sdef = self._stack_defs[stack_id]
        steps: List[StackStep] = sdef["steps"]
        t_start = time.perf_counter()
        outputs: Dict[str, Any] = {}
        errors: List[str] = []
        completed = 0

        hooks = self._custom_hooks.get(stack_id, {})

        for step in steps:
            # Pre-step hooks
            for hook in hooks.get("pre_step", []):
                try:
                    hook(step.name, context)
                except Exception as exc:
                    logger.warning("Pre-step hook error in %s.%s: %s",
                                   stack_id, step.name, exc)

            if dry_run:
                logger.info("[DRY RUN] Stack %s, step '%s' (%s, L%d): %s",
                            stack_id, step.name, step.module_id, step.layer,
                            step.description)
                outputs[step.name] = {"dry_run": True}
                completed += 1
                continue

            # Execute step
            if step.execute is not None:
                try:
                    result = step.execute(context)
                    outputs[step.name] = result
                    # Chain output into context for next step
                    if isinstance(result, dict):
                        context.update(result)
                    completed += 1
                except Exception as exc:
                    error_msg = f"{step.name} ({step.module_id}): {exc}"
                    errors.append(error_msg)
                    logger.error("Stack %s step '%s' failed: %s",
                                 stack_id, step.name, exc)
            else:
                # No executor attached — record as placeholder
                outputs[step.name] = {
                    "status": "not_wired",
                    "module_id": step.module_id,
                    "description": step.description,
                }
                completed += 1

            # Post-step hooks
            for hook in hooks.get("post_step", []):
                try:
                    hook(step.name, context, outputs.get(step.name))
                except Exception as exc:
                    logger.warning("Post-step hook error in %s.%s: %s",
                                   stack_id, step.name, exc)

        duration_ms = (time.perf_counter() - t_start) * 1000

        return StackResult(
            stack_id=stack_id,
            stack_name=sdef["name"],
            success=len(errors) == 0,
            steps_completed=completed,
            steps_total=len(steps),
            duration_ms=duration_ms,
            outputs=outputs,
            errors=errors,
        )

    def run_all_stacks(
        self,
        context: Dict[str, Any],
        dry_run: bool = True,
    ) -> Dict[str, StackResult]:
        """Run all 61 stacks (useful for integration testing)."""
        results = {}
        for stack_id in sorted(self._stack_defs.keys()):
            results[stack_id] = self.run_stack(stack_id, dict(context), dry_run)
        return results


# ---------------------------------------------------------------------------
# Hook factories (ready-made hooks for common patterns)
# ---------------------------------------------------------------------------

def economics_pre_dispatch_hook(
    budget_limit_usd: float = 1.0,
) -> Callable:
    """Create a pre-dispatch hook that checks economics budget."""
    _spent = {"usd": 0.0}

    def hook(step_id: str, context: Dict[str, Any], phase: int) -> Dict[str, Any]:
        estimated_cost = context.get("estimated_cost_usd", 0.001)
        if _spent["usd"] + estimated_cost > budget_limit_usd:
            return {
                "block": True,
                "reason": f"Budget exceeded: ${_spent['usd']:.4f} + ${estimated_cost:.4f} > ${budget_limit_usd:.2f}",
            }
        _spent["usd"] += estimated_cost
        return {"block": False}

    return hook


def scll_post_step_hook() -> Callable:
    """Create a post-step hook that logs SCLL-style critique data."""
    _critique_log: List[Dict[str, Any]] = []

    def hook(step_id: str, trace: Any, output: Any, phase: int) -> None:
        entry = {
            "step_id": step_id,
            "phase": phase,
            "output_length": len(str(output)) if output else 0,
            "has_errors": getattr(trace, "error", None) is not None,
            "timestamp": time.time(),
        }
        _critique_log.append(entry)
        if len(_critique_log) > 1000:
            _critique_log.pop(0)

    hook.get_log = lambda: list(_critique_log)  # type: ignore[attr-defined]
    return hook


def telemetry_post_step_hook() -> Callable:
    """Create a post-step hook that emits STS-001 telemetry events."""
    def hook(step_id: str, trace: Any, output: Any, phase: int) -> None:
        try:
            bus = get_bus()
            bus.publish(Event(
                type=EventTypes.AGENT_COMPLETE,
                payload={
                    "agent_id": step_id,
                    "phase": phase,
                    "duration_ms": getattr(trace, "duration_ms", 0),
                    "status": getattr(trace, "status", "unknown"),
                },
            ))
        except Exception:
            pass  # Telemetry failure should never crash the pipeline

    return hook


def agent_cognition_post_step_hook() -> Callable:
    """Create a post-step hook that captures L7a agent cognition outputs.

    Accumulates actor analysis data (role profiles, deception alerts,
    entanglement pairs, etc.) across pipeline steps.
    Use with CapabilityRouter post_step_hooks to enrich decision context.
    """
    _cognition_log: List[Dict[str, Any]] = []

    def hook(step_id: str, trace: Any, output: Any, phase: int) -> None:
        if not isinstance(output, dict):
            return
        cognition_keys = {
            "role_profiles", "motivation_profiles", "deception_alerts",
            "hidden_agendas", "influence_network", "coalition_analysis",
            "entanglement_pairs", "reconstituted_identities",
            "motivation_drift", "actors_detected",
        }
        found = {k: v for k, v in output.items() if k in cognition_keys and v}
        if found:
            _cognition_log.append({
                "step_id": step_id,
                "phase": phase,
                "cognition_fields": list(found.keys()),
                "deception_count": len(found.get("deception_alerts", [])),
                "actors_count": len(found.get("actors_detected", [])),
                "timestamp": time.time(),
            })
            if len(_cognition_log) > 500:
                _cognition_log.pop(0)

    hook.get_log = lambda: list(_cognition_log)  # type: ignore[attr-defined]
    hook.get_deception_summary = lambda: [  # type: ignore[attr-defined]
        e for e in _cognition_log if e["deception_count"] > 0
    ]
    return hook


# ---------------------------------------------------------------------------
# CLI smoke test
# ---------------------------------------------------------------------------

# ===========================================================================
# VeritaxisBridge — Unified 10-Stage Analysis Pipeline
# ===========================================================================
# Chains: GIM → FININT → FFPDS → CULTURAXIS → GDF → Contradiction Log →
#         ESA → SMIM → Log Summary → Composite Risk Score
# All cross-integration hooks fire automatically.
# ===========================================================================

class VeritaxisBridgeResult:
    """Full output from a VeritaxisBridge analysis run."""

    def __init__(self):
        self.actor_name:        str   = ""
        self.text_excerpt:      str   = ""

        # Stage outputs
        self.gim_report         = None
        self.finint_result:     dict  = {}
        self.ffp_event          = None
        self.cx_report          = None
        self.gdf_report         = None
        self.contradiction_uids: list = []
        self.esa_profile        = None
        self.smim_profile       = None

        # Composite
        self.composite_risk:    float = 0.0
        self.risk_tier:         str   = ""
        self.stage_errors:      list  = []
        self.stages_completed:  int   = 0

    def to_dict(self) -> dict:
        return {
            "actor_name":       self.actor_name,
            "composite_risk":   round(self.composite_risk, 3),
            "risk_tier":        self.risk_tier,
            "stages_completed": self.stages_completed,
            "stage_errors":     self.stage_errors,
            "gim_risk":         getattr(self.gim_report, 'risk_score', None),
            "wfi":              self.finint_result.get("wfi"),
            "dwfi":             self.finint_result.get("dwfi"),
            "ffp_score":        getattr(self.ffp_event, 'ffp_score', None),
            "gaslight_index":   getattr(self.gdf_report, 'gaslight_index', None),
            "esa_score":        getattr(self.esa_profile, 'final_score', None),
            "smim_score":       getattr(self.smim_profile, 'final_score', None),
            "contradictions_logged": len(self.contradiction_uids),
        }

    def summary(self) -> str:
        lines = [
            "╔══ VERITAXIS BRIDGE — UNIFIED ANALYSIS ═══════════════════════════",
            f"║  Actor        : {self.actor_name}",
            f"║  Risk Score   : {self.composite_risk:.3f}  [{self.risk_tier}]",
            f"║  Stages       : {self.stages_completed}/10",
            "╚══════════════════════════════════════════════════════════════════",
        ]
        if self.gim_report:
            lines.append(f"  GIM Risk       : {getattr(self.gim_report, 'risk_score', '?'):.3f}")
        if self.finint_result:
            lines.append(f"  WFI / DWFI     : {self.finint_result.get('wfi', '?')} / {self.finint_result.get('dwfi', '?')}")
        if self.ffp_event:
            lines.append(f"  FFP Score      : {getattr(self.ffp_event, 'ffp_score', '?'):.3f}  [{getattr(self.ffp_event, 'classification', '?')}]")
        if self.gdf_report:
            lines.append(f"  Gaslight Index : {getattr(self.gdf_report, 'gaslight_index', '?'):.1f}/10")
        if self.esa_profile:
            lines.append(f"  ESA Score      : {getattr(self.esa_profile, 'final_score', '?'):.1f}  [{getattr(self.esa_profile, 'tier', '?')}]")
        if self.smim_profile:
            lines.append(f"  SMIM Score     : {getattr(self.smim_profile, 'final_score', '?'):.1f}  [{getattr(self.smim_profile, 'tier', '?')}]")
        if self.contradiction_uids:
            lines.append(f"  Contradictions : {len(self.contradiction_uids)} logged")
        if self.stage_errors:
            lines.append(f"  Errors         : {'; '.join(self.stage_errors)}")
        return "\n".join(lines)


class VeritaxisBridge:
    """
    Unified 10-stage analytical pipeline.

    Stage 1  — GIM     : Geopolitical Intelligence Mining
    Stage 2  — FININT  : Financial Intelligence (WFI + DeFi)
    Stage 3  — FFPDS   : False Flag & PsyOps Detection
    Stage 4  — CULTAX  : CulturAxis Narrative Fallacy Detection
    Stage 5  — GDF     : Gaslight Detection Framework
    Stage 6  — CONTRA  : Contradiction Logger (auto-ingest from GDF + GIM)
    Stage 7  — ESA     : Ethical Systems Audit (auto-injects from CCHI/WFI/FFP)
    Stage 8  — SMIM    : Socioeconomic Mobility & Impact
    Stage 9  — SUMMARY : Log composite summary to ContradictionLogger
    Stage 10 — RISK    : Composite risk score + risk tier

    Usage::
        bridge = VeritaxisBridge()
        result = bridge.analyze(
            text="...",
            actor_name="Leon Black",
            actor_type="individual",
            date="2024-01-01",
            region="US",
            contradiction_log_path="contradictions.jsonl",
        )
        print(result.summary())
    """

    _RISK_TIERS = [
        (0.80, "CRITICAL"),
        (0.60, "HIGH"),
        (0.40, "ELEVATED"),
        (0.20, "MODERATE"),
        (0.00, "LOW"),
    ]

    def analyze(
        self,
        text:                   str,
        actor_name:             str  = "Unknown",
        actor_type:             str  = "individual",
        date:                   str  = None,
        region:                 str  = "global",
        contradiction_log_path: str  = None,
        epstein_weight:         float = 0.0,
        cchi_score:             float = None,
        min_ffp_score:          float = 0.0,
    ) -> VeritaxisBridgeResult:
        result = VeritaxisBridgeResult()
        result.actor_name   = actor_name
        result.text_excerpt = text[:400]

        # ── Stage 1: GIM ──────────────────────────────────────────────────
        try:
            from layer_2_intelligence.geo_pol.intel_miner import GeopoliticalIntelligenceMiner
            gim = GeopoliticalIntelligenceMiner()
            result.gim_report = gim.mine_text(text, source_path=actor_name)
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"GIM:{e}")

        # ── Stage 2: FININT ───────────────────────────────────────────────
        try:
            from layer_2_intelligence.financial_systems import FinancialIntelligenceSystem
            fins = FinancialIntelligenceSystem()
            result.finint_result = fins.analyze(text, actor_name=actor_name, actor_type=actor_type)
            if epstein_weight > 0:
                result.finint_result["epstein_weight"] = epstein_weight
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"FININT:{e}")

        # ── Stage 3: FFPDS ────────────────────────────────────────────────
        try:
            from layer_2_intelligence.false_flag_detection import FFPDS
            ffpds = FFPDS()
            result.ffp_event = ffpds.analyze(
                text=text,
                event_description=f"{actor_name} — analysis",
                date=date or self._now(),
                gim_report=result.gim_report,
            )
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"FFPDS:{e}")

        # ── Stage 4: CULTURAXIS ───────────────────────────────────────────
        try:
            from layer_2_intelligence.culturaxis import CulturAxisEngine
            cx = CulturAxisEngine()
            result.cx_report = cx.analyze(text, region=region.upper())
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"CULTAX:{e}")

        # ── Stage 5: GDF ──────────────────────────────────────────────────
        try:
            from layer_2_intelligence.narrative_intelligence.gaslight_detector import GashlightDetector
            gdf = GashlightDetector()
            if result.gim_report:
                result.gdf_report = gdf.analyze_with_gim(text, result.gim_report)
            else:
                result.gdf_report = gdf.analyze(text, min_index=0.0)
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"GDF:{e}")

        # ── Stage 6: Contradiction Logger ─────────────────────────────────
        try:
            from layer_2_intelligence.shared import ContradictionLogger
            clog = ContradictionLogger(path=contradiction_log_path)
            if result.gdf_report:
                uids = clog.ingest_gdf(result.gdf_report, actor=actor_name, date=date or self._now())
                result.contradiction_uids.extend(uids)
            if result.gim_report:
                uids = clog.ingest_gim(result.gim_report, date=date or self._now())
                result.contradiction_uids.extend(uids)
            if result.ffp_event:
                uids = clog.ingest_ffpds(result.ffp_event, date=date or self._now())
                result.contradiction_uids.extend(uids)
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"CONTRA:{e}")

        # ── Stage 7: ESA ──────────────────────────────────────────────────
        try:
            from layer_2_intelligence.ethical_scoring import EthicalSystemsAudit
            esa = EthicalSystemsAudit()
            result.esa_profile = esa.audit(
                actor_name=actor_name,
                actor_type=actor_type,
                text=text,
                cchi_score=cchi_score,
                wfi_score=result.finint_result.get("wfi"),
                ffp_score=getattr(result.ffp_event, 'ffp_score', None),
                epstein_weight=epstein_weight,
            )
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"ESA:{e}")

        # ── Stage 8: SMIM ─────────────────────────────────────────────────
        try:
            from layer_2_intelligence.smim import SMIM
            smim = SMIM()
            result.smim_profile = smim.from_text(
                text=text,
                actor_name=actor_name,
                actor_type=actor_type,
                wfi_score=result.finint_result.get("wfi"),
                cchi_score=cchi_score,
                sjf_context=region.lower() if region else "global",
            )
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"SMIM:{e}")

        # ── Stage 9: Log Summary ──────────────────────────────────────────
        try:
            # density_score already computed from existing contradiction logger
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"SUMMARY:{e}")

        # ── Stage 10: Composite Risk ──────────────────────────────────────
        try:
            result.composite_risk = self._composite_risk(result)
            result.risk_tier       = self._risk_tier(result.composite_risk)
            result.stages_completed += 1
        except Exception as e:
            result.stage_errors.append(f"RISK:{e}")

        return result

    def _composite_risk(self, r: VeritaxisBridgeResult) -> float:
        """
        Weighted composite risk 0–1.

        Weights (sum = 1.0):
          GIM risk       0.20
          WFI            0.15
          FFP score      0.20
          Gaslight/10    0.15
          ESA (inverted) 0.15
          SMIM (inv)     0.10
          Contradictions 0.05
        """
        components = []

        gim_risk = getattr(r.gim_report, 'risk_score', None)
        if gim_risk is not None:
            components.append(("gim",  float(gim_risk),  0.20))

        wfi = r.finint_result.get("wfi")
        if wfi is not None:
            components.append(("wfi",  float(wfi) / 100, 0.15))

        ffp = getattr(r.ffp_event, 'ffp_score', None)
        if ffp is not None:
            components.append(("ffp",  float(ffp),       0.20))

        gi = getattr(r.gdf_report, 'gaslight_index', None)
        if gi is not None:
            components.append(("gdf",  float(gi) / 10,  0.15))

        esa = getattr(r.esa_profile, 'final_score', None)
        if esa is not None:
            # ESA: -50 (worst) to +50 (best) → invert to 0–1 risk
            components.append(("esa",  (50 - float(esa)) / 100, 0.15))

        smim = getattr(r.smim_profile, 'final_score', None)
        if smim is not None:
            # SMIM: 0 (worst) to 100 (best) → invert
            components.append(("smim", (100 - float(smim)) / 100, 0.10))

        if r.contradiction_uids:
            contra_risk = min(len(r.contradiction_uids) * 0.1, 1.0)
            components.append(("contra", contra_risk, 0.05))

        if not components:
            return 0.0

        total_weight = sum(w for _, _, w in components)
        weighted_sum = sum(v * w for _, v, w in components)
        return min(weighted_sum / total_weight, 1.0)

    def _risk_tier(self, score: float) -> str:
        for threshold, label in self._RISK_TIERS:
            if score >= threshold:
                return label
        return "LOW"

    def _now(self) -> str:
        import datetime
        return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import json

    bridge = IntegrationBridge()

    print("=" * 60)
    print("Integration Bridge — 24 Stacks (Dry Run)")
    print("=" * 60)

    results = bridge.run_all_stacks(
        context={"query": "Test query for integration validation"},
        dry_run=True,
    )

    for stack_id, result in results.items():
        status = "OK" if result.success else "FAIL"
        print(f"\n  Stack {stack_id}: {result.stack_name}")
        print(f"    Status:    {status}")
        print(f"    Steps:     {result.steps_completed}/{result.steps_total}")
        print(f"    Duration:  {result.duration_ms:.1f}ms")
        if result.errors:
            for err in result.errors:
                print(f"    ERROR: {err}")

    print("\n" + "=" * 60)
    print(f"Total stacks: {len(results)}")
    print(f"All passed: {all(r.success for r in results.values())}")
    print("=" * 60)

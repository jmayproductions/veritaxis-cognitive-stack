# Veritaxis Agent Swarm — Deployment Manifest
# Generated: 2026-03-17 | Updated: 2026-03-18 | Schema: AGENT_SCHEMA v1.0.0
# Total Agents: 192 unique | Layers: 29 | Formats: 3 | MaySkull Gap Modules: 5 (Phase 2 COMPLETE)


---

## Deployment Summary

| Metric | Count |
|--------|-------|
| Total agent specifications | 182 |
| Infrastructure (root-level) | 9 |
| Psychology layer | 8 |
| Reasoning layer (thinking) | 22 |
| Reasoning layer (analysts) | 9 |
| Reasoning layer (reasoning/) | 5 |
| Meta-reasoning layer | 6 |
| Decision layer | 5 |
| Extraction layer | 7 |
| Graph layer | 6 |
| Orchestration layer | 8 |
| Orchestrator tier | 2 |
| Scoring layer | 5 |
| Validation layer | 4 |
| Investigation layer | 6 |
| Geopolitics layer | 3 |
| OSINT layer | 2 |
| Content layer | 1 |
| **Journalism output layer** | **35** |
| Persona layer | 2 |
| **Memory + Learning layer** | **4** |
| **Execution layer** | **3** |
| **Monetization layer** | **4** |
| **System Health layer** | **4** |
| **Interface / Output layer** | **3** |
| **Swarm Intelligence layer** | **3** |
| **Reality Anchor layer (Layer 0)** | **3** |
| **Power Control layer (Layer 1)** | **3** |
| **Identity + Continuity layer (Layer 2)** | **3** |
| **Scaling + Distribution layer (Layer 5)** | **3** |
| **Time + Autonomy layer (Layer 6)** | **3** |
| **Simulation + Strategy layer (Layer 7)** | **3** |
| **Orchestration additions (RAG, Embedding, API, Events, Plugins)** | **5** |
| **Security layer** | **1** |
| **Storage layer** | **1** |
| **System Health additions (Profiling)** | **1** |
| **Duplicate pairs** | **2** |

---

## Pipeline Architecture

```
        ┌─────────────────────────────────────────────────────┐
        │     LAYER 0: REALITY ANCHOR (always-on, pre-all)    │
        │  reality_anchor_agent (source traceability)          │
        │  ground_truth_verification_agent (cross-check)       │
        │  uncertainty_enforcement_agent (calibration)          │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │    LAYER 1: POWER CONTROL (always-on, governance)    │
        │  capability_limiter_agent (action restriction)       │
        │  economic_guardrail_agent (financial safety)          │
        │  ethical_override_agent (kill switch)                 │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │   LAYER 2: IDENTITY + CONTINUITY (always-on, soul)   │
        │  system_identity_agent (tone/philosophy/brand)        │
        │  context_persistence_agent (session continuity)       │
        │  mission_director_agent (strategic alignment)         │
        └──────────────────────────┬──────────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │    VALIDATION / SECURITY     │
                    │  input_sanitizer             │
                    │  safety_kernel               │
                    │  adversarial_defense         │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │   LAYER 1: EVIDENCE INTAKE   │
                    │  evidence_ingestion          │
                    │  data_ingest_engine          │
                    └──────────────┬──────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │              LAYER 1: PSYCHOLOGY (parallel)          │
        │  cognitive_bias_agent    emotional_intelligence       │
        │  manipulation_detector   misinformation_analyst       │
        │  identity_profiler       behavioral_analyst           │
        │  social_influence_analyst                             │
        │  psychological_warfare_analyst (conditional)          │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │         LAYER 2: REASONING (router-selected)         │
        │                                                      │
        │  THINKING:  22 reasoning agents (parallel eligible)  │
        │  META:      6 meta-reasoning agents                  │
        │  ANALYSTS:  9 specialist analysts                    │
        │  REASONING: 5 pipeline reasoning agents              │
        │                                                      │
        │  INFRASTRUCTURE:                                     │
        │  confidence_calibration → contradiction_resolver      │
        │  → belief_state_manager → convergence_engine          │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │            LAYER 3: DECISION (sequential)            │
        │  conflict_detector → decision_engine → audit_agent   │
        │  governance_gate (conditional escalation)            │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │              SUPPORT SYSTEMS (always-on)             │
        │                                                      │
        │  ORCHESTRATION: agent_registry, capability_router,   │
        │    planner_agent, swarm_evaluator, tool_registry,    │
        │    unified_orchestrator, intelligence_pipeline        │
        │                                                      │
        │  GRAPH: graph_writer, graph_queries, event_graph,    │
        │    ingest_router, feed_scheduler, stream_monitor     │
        │                                                      │
        │  SCORING: credibility_engine, esa_audit, anomaly,    │
        │    geopolitical_impact, narrative_alerts              │
        │                                                      │
        │  EXTRACTION: entity_extractor, relation_extractor,   │
        │    event_extractor, temporal_parser, osint_collectors,│
        │    document_embedder                                 │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │         LAYER 4: EXECUTION (post-decision)           │
        │  action_execution_agent → tool_execution_agent       │
        │  workflow_builder_agent (DAG construction @ Layer 0) │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │          MEMORY + LEARNING (always-on)               │
        │  episodic_memory_agent   semantic_memory_agent       │
        │  learning_loop_agent     experience_replay_agent     │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │          SYSTEM HEALTH (continuous)                   │
        │  system_health_agent (monitoring)                    │
        │  auto_debug_agent (self-healing)                     │
        │  deployment_verification_agent (post-deploy check)   │
        │  rollback_agent (failure recovery)                   │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │         SWARM INTELLIGENCE (meta-layer)              │
        │  agent_competition_layer (multi-solve)               │
        │  confidence_weighting_agent (dynamic trust)          │
        │  swarm_evolution_agent (lifecycle management)        │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │       INTERFACE + OUTPUT (on-demand)                 │
        │  visualization_agent     storytelling_agent          │
        │  asset_renderer_agent                                │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │         MONETIZATION (on-demand)                     │
        │  offer_engine_agent      pricing_strategy_agent      │
        │  customer_profile_agent  growth_loop_agent           │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │   LAYER 5: SCALING + DISTRIBUTION (on-demand)        │
        │  multi_tenant_orchestrator (isolation/billing)        │
        │  agent_marketplace_agent (agent economy)             │
        │  api_productization_agent (SDK/endpoint gen)          │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │   LAYER 6: TIME + AUTONOMY (always-on)               │
        │  temporal_orchestrator_agent (scheduling)             │
        │  event_trigger_agent (reactive triggers)             │
        │  autonomy_supervisor_agent (human-in-loop dial)      │
        └──────────────────────────┬──────────────────────────┘
                                   │
        ┌──────────────────────────▼──────────────────────────┐
        │   LAYER 7: SIMULATION + STRATEGY (on-demand)         │
        │  strategy_simulation_agent (what-if modeling)         │
        │  outcome_forecasting_agent (probability prediction)   │
        │  decision_impact_agent (consequence tracing)          │
        └─────────────────────────────────────────────────────┘
```

---

## Full Agent Registry

### Infrastructure (Critical Path)

| ID | Name | Type | Priority | Trigger |
|----|------|------|----------|---------|
| `agent_registry` | AgentRegistry | agent | critical | startup |
| `planner_agent` | PlannerAgent | orchestrator | critical | always |
| `capability_router_agent` | CapabilityRouterAgent | orchestrator | critical | pipeline_stage |
| `state_manager_agent` | StateManagerAgent | orchestrator | critical | pre_and_post_execution |
| `belief_state_manager` | BeliefStateManager | agent | critical | pipeline_stage |
| `confidence_calibration` | ConfidenceCalibrationAgent | agent | high | pipeline_stage |
| `contradiction_resolver` | ContradictionResolver | agent | high | pipeline_stage |
| `convergence_engine` | ConvergenceEngineAgent | agent | critical | pipeline_stage |
| `evidence_ingestion` | EvidenceIngestionAgent | agent | critical | always |
| `swarm_evaluator` | SwarmEvaluator | agent | high | pipeline_stage |

### Psychology Layer (Layer 1)

| ID | Name | Parallel | Priority |
|----|------|----------|----------|
| `cognitive_bias_agent` | CognitiveBiasAgent | yes | high |
| `emotional_intelligence` | EmotionalIntelligenceAgent | yes | high |
| `manipulation_detector` | ManipulationDetectorAgent | yes | high |
| `misinformation_analyst` | MisinformationAnalystAgent | no | high |
| `identity_profiler` | IdentityProfilerAgent | yes | normal |
| `behavioral_analyst` | BehavioralAnalystAgent | yes | normal |
| `social_influence_analyst` | SocialInfluenceAnalystAgent | yes | normal |
| `psychological_warfare_analyst` | PsychologicalWarfareAnalystAgent | yes | normal |

### Thinking Agents (Layer 2 — 22 agents)

| ID | Capability Tags | Priority |
|----|----------------|----------|
| `abductive_reasoning` | hypothesis_generation, occams_razor | normal |
| `adversarial_reasoning` | red_team_simulation, resilience_testing | high |
| `analogical_reasoning` | cross_domain_transfer, pattern_matching | normal |
| `binary_reasoning` | boolean_logic, contradiction_detection | normal |
| `causal_reasoning` | causal_chain_analysis, circular_detection | normal |
| `critical_reasoning` | evidence_evaluation, quality_assessment | high |
| `dialectical_reasoning` | thesis_antithesis_synthesis | normal |
| `ethical_reasoning` | moral_evaluation, harm_analysis | high |
| `hivemind_reasoning` | collective_opinion, consensus_authenticity | normal |
| `interdisciplinary_reasoning` | cross_domain_integration | normal |
| `lateral_reasoning` | creative_exploration, provocation_generation | normal |
| `modular_reasoning` | cross_module_interop | normal |
| `nodal_reasoning` | network_centrality, hub_detection | normal |
| `probabilistic_reasoning` | bayesian_inference, uncertainty_quantification | high |
| `quantum_reasoning` | superposition_analysis, decoherence_modeling | normal |
| `recursive_reasoning` | self_referential_analysis, nested_depth | normal |
| `reflexive_reasoning` | discrepancy_detection, self_correction | high |
| `relational_reasoning` | trust_network_analysis, influence_propagation | normal |
| `spectrum_reasoning` | continuous_confidence, uncertainty_ranges | normal |
| `systems_reasoning` | feedback_loop_detection, leverage_point_analysis | normal |
| `temporal_reasoning` | trend_detection, momentum_projection | normal |
| `tributary_reasoning` | multi_stream_convergence | normal |

### Meta-Reasoning (Layer 2)

| ID | Framework | Priority |
|----|-----------|----------|
| `constraint_reasoning` | Hard/soft constraint enforcement | normal |
| `decision_theory` | Expected utility maximization | normal |
| `deductive_reasoning` | Syllogistic logic | normal |
| `inductive_reasoning` | Pattern generalization | normal |
| `optimization_reasoning` | Solution quality improvement | normal |
| `scenario_simulation` | Monte Carlo risk modeling | normal |

### Analyst Agents (Layer 2)

| ID | Specialization | Model | Priority |
|----|---------------|-------|----------|
| `arc_reasoning_agent` | Universal deductive/forensic hub | qwen2.5:14b | high |
| `biascheck_agent` | Framing bias analysis | qwen2.5:14b | high |
| `culturaxis_agent` | Cultural/historical distortion | qwen2.5:14b | normal |
| `entity_mapper_agent` | Entity→KG persistence | qwen2.5:14b | normal |
| `ethics_auditor_agent` | ESA-100+ ethical scoring | qwen2.5:14b | high |
| `fallaxcore_agent` | Logical fallacy detection | qwen2.5:14b | high |
| `narrative_analyst_agent` | NPRS disinformation detection | qwen2.5:14b | high |
| `shared_reality_agent` | Consensus manipulation | qwen2.5:14b | normal |
| `source_credibility_agent` | Multi-dim source scoring | qwen2.5:14b | high |

### Decision Layer (Layer 3)

| ID | Name | Priority | Sequential Order |
|----|------|----------|-----------------|
| `adversarial_defense` | AdversarialDefenseAgent | critical | 0 (pre-pipeline) |
| `conflict_detector` | ConflictDetectorAgent | high | 1 |
| `decision_engine` | DecisionEngineAgent | critical | 2 |
| `audit_agent` | AuditAgent | critical | 3 |
| `governance_gate` | GovernanceGateAgent | critical | conditional |

### Extraction Layer

| ID | Name | Priority |
|----|------|----------|
| `data_ingest_engine` | DataIngestEngine | high |
| `document_embedder` | DocumentEmbedder | normal |
| `entity_extractor` | EntityExtractor | high |
| `event_extractor` | EventExtractor | normal |
| `osint_collectors` | OSINTCollectors | normal |
| `relation_extractor` | RelationExtractor | normal |
| `temporal_parser` | TemporalParser | normal |

### Graph Layer

| ID | Name | Priority |
|----|------|----------|
| `graph_writer` | GraphWriter | high |
| `graph_queries` | GraphQueries | normal |
| `event_graph_writer` | EventGraphWriter | normal |
| `ingest_router` | IngestRouter | normal |
| `feed_scheduler` | FeedScheduler | normal |
| `stream_monitor` | StreamMonitor | low |

### Orchestration Layer

| ID | Name | Type | Priority |
|----|------|------|----------|
| `intelligence_pipeline` | IntelligencePipeline | orchestrator | critical |
| `unified_orchestrator` | UnifiedOrchestrator | orchestrator | high |
| `orchestration_god_tier` | OrchestrationGodTier | orchestrator | high |
| `orchestration_content_generator` | OrchestrationContentGenerator | agent | low |
| `enhanced_rag_service` | EnhancedRAGService | agent | normal |
| `analysis_store` | AnalysisStore | agent | normal |
| `tool_registry` | ToolRegistry | agent | high |
| `webhook_dispatcher` | WebhookDispatcher | agent | normal |
| `rag_agent` | RAGAgent | agent | high |
| `embedding_agent` | EmbeddingAgent | agent | high |
| `api_gateway_agent` | APIGatewayAgent | agent | high |
| `event_bus_agent` | EventBusAgent | agent | high |
| `plugin_broker_agent` | PluginBrokerAgent | agent | normal |
| `adaptive_swarm_controller` | AdaptiveSwarmController | orchestrator | critical |

### Orchestrator Tier

| ID | Name | Model | Priority |
|----|------|-------|----------|
| `big_seven_orchestrator` | BigSevenOrchestrator | qwen2.5:14b | high |
| `god_tier_orchestrator` | GodTierOrchestrator | — | high |

### Scoring Layer

| ID | Name | Priority |
|----|------|----------|
| `credibility_engine` | CredibilityEngine | high |
| `esa_audit` | ESAAudit | normal |
| `anomaly_alerts` | AnomalyAlerts | high |
| `geopolitical_impact_scorer` | GeopoliticalImpactScorer | normal |
| `narrative_alerts` | NarrativeAlerts | high |

### Validation Layer

| ID | Name | Priority |
|----|------|----------|
| `input_sanitizer` | InputSanitizer | critical |
| `safety_kernel` | SafetyKernel | critical |
| `entity_resolver` | EntityResolver | normal |
| `event_deduplicator` | EventDeduplicator | normal |

### Investigation Layer

| ID | Name | Specialization |
|----|------|---------------|
| `forensic_investigator` | ForensicInvestigatorAgent | Digital evidence, AML, fraud |
| `cybercrime_investigator` | CybercrimeInvestigatorAgent | Phishing, malware, intrusions |
| `homicide_investigator` | HomicideInvestigatorAgent | Victim ID, timeline, suspects |
| `fire_investigator` | FireInvestigatorAgent | NFPA 921, arson detection |
| `intelligence_analyst` | IntelligenceAnalystAgent | Multi-source fusion |
| `osint_investigator` | OSINTInvestigatorAgent | Full OSINT lifecycle |

### Geopolitics Layer

| ID | Name | Priority |
|----|------|----------|
| `conflict_signal_agent` | ConflictSignalAgent | high |
| `geopolitics_analyst_agent` | GeopoliticsAnalystAgent | normal |
| `influence_mapper_agent` | InfluenceMapperAgent | normal |

### OSINT Layer

| ID | Name | Priority |
|----|------|----------|
| `social_network_agent` | SocialNetworkAgent | normal |
| `web_intelligence_agent` | WebIntelligenceAgent | normal |

### Content Layer

| ID | Name | Priority |
|----|------|----------|
| `content_generator_agent` | ContentGeneratorAgent | low |

### Journalism Output Layer (35 agents)

#### Orchestration & Routing

| ID | Name | Type | Priority |
|----|------|------|----------|
| `narrative_orchestrator_agent` | NarrativeOrchestratorAgent | orchestrator | critical |
| `distribution_strategy_agent` | DistributionStrategyAgent | agent | high |
| `priority_scheduler_agent` | PrioritySchedulerAgent | agent | critical |
| `account_orchestrator_agent` | AccountOrchestratorAgent | orchestrator | critical |
| `cross_platform_orchestrator_agent` | CrossPlatformOrchestratorAgent | orchestrator | high |

#### Content Generation

| ID | Name | Format | Priority |
|----|------|--------|----------|
| `tweet_thread_agent` | TweetThreadAgent | X/Twitter threads | high |
| `longform_expose_agent` | LongformExposeAgent | Investigative articles | high |
| `social_post_agent` | SocialPostAgent | IG/LinkedIn/TikTok | normal |
| `carousel_prompt_agent` | CarouselPromptAgent | Image carousels | normal |
| `infographic_agent` | InfographicAgent | Data visualizations | normal |
| `video_script_agent` | VideoScriptAgent | Video scripts | normal |
| `headline_variation_agent` | HeadlineVariationAgent | A/B headlines | normal |

#### Scoring & Signal

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `signal_weighting_agent` | SignalWeightingAgent | scoring | critical |
| `feedback_loop_agent` | FeedbackLoopAgent | scoring | high |

#### Defense & Adaptation

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `counter_narrative_agent` | CounterNarrativeAgent | reasoning | high |
| `persona_targeting_agent` | PersonaTargetingAgent | content | high |

#### Validation

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `credibility_guard_agent` | CredibilityGuardAgent | validation | critical |
| `narrative_style_agent` | NarrativeStyleAgent | content | normal |

#### Real-Time Interaction

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `engagement_decision_agent` | EngagementDecisionAgent | reasoning | critical |
| `opponent_model_agent` | OpponentModelAgent | reasoning | high |
| `thread_memory_agent` | ThreadMemoryAgent | memory | high |
| `conversation_agent` | ConversationAgent | content | high |

#### Governance & Safety

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `publish_gatekeeper_agent` | PublishGatekeeperAgent | validation | critical |

#### Memory

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `user_memory_agent` | UserMemoryAgent | memory | high |
| `memory_compaction_agent` | MemoryCompactionAgent | memory | high |

#### Strategy & Awareness

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `campaign_strategy_agent` | CampaignStrategyAgent | content | critical |
| `trend_detection_agent` | TrendDetectionAgent | osint | high |
| `engagement_tactics_agent` | EngagementTacticsAgent | reasoning | high |

#### Infrastructure

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `model_router_agent` | ModelRouterAgent | meta | critical |
| `observability_agent` | ObservabilityAgent | system_health | normal |
| `simulation_agent` | SimulationAgent | simulation | normal |
| `battle_simulation_agent` | BattleSimulationAgent | simulation | high |
| `world_state_agent` | WorldStateAgent | memory | critical |

### Persona Layer

| ID | Name | Mode | Model |
|----|------|------|-------|
| `vera_agent` | VeraAgent | WRITE | qwen2.5:14b |
| `vera_ask` | VeraASK | READ-ONLY | qwen2.5:14b |

### Pipeline Reasoning

| ID | Name | Priority |
|----|------|----------|
| `reasoning_bias_check` | ReasoningBiasCheck | high |
| `fallacy_detector` | FallacyDetector | high |
| `narrative_classifier` | NarrativeClassifier | normal |
| `narrative_tracker` | NarrativeTracker | normal |
| `topic_clusterer` | TopicClusterer | low |

### Memory + Learning Layer

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `episodic_memory_agent` | EpisodicMemoryAgent | persistence | critical | pipeline_stage |
| `semantic_memory_agent` | SemanticMemoryAgent | persistence | high | scheduled |
| `learning_loop_agent` | LearningLoopAgent | adaptation | critical | scheduled |
| `experience_replay_agent` | ExperienceReplayAgent | simulation | high | scheduled |

### Execution Layer (Layer 4)

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `action_execution_agent` | ActionExecutionAgent | action | critical | pipeline_stage |
| `tool_execution_agent` | ToolExecutionAgent | action | high | delegated |
| `workflow_builder_agent` | WorkflowBuilderAgent | orchestration | critical | on_demand |

### Monetization Layer

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `offer_engine_agent` | OfferEngineAgent | revenue | high | on_demand |
| `pricing_strategy_agent` | PricingStrategyAgent | revenue | high | on_demand |
| `customer_profile_agent` | CustomerProfileAgent | intelligence | normal | on_demand |
| `growth_loop_agent` | GrowthLoopAgent | growth | high | scheduled |

### System Health Layer

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `system_health_agent` | SystemHealthAgent | monitoring | critical | continuous |
| `auto_debug_agent` | AutoDebugAgent | repair | critical | alert |
| `deployment_verification_agent` | DeploymentVerificationAgent | verification | critical | event |
| `rollback_agent` | RollbackAgent | recovery | emergency | alert |
| `profiling_monitor_agent` | ProfilingMonitorAgent | performance | normal | continuous |

### Security Layer

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `secrets_manager_agent` | SecretsManagerAgent | secret_management | high | startup |

### Storage Layer

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `storage_agent` | StorageAgent | persistence | high | always |

### Interface / Output Layer

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `visualization_agent` | VisualizationAgent | output | normal | on_demand |
| `asset_renderer_agent` | AssetRendererAgent | output | high | on_demand |
| `storytelling_agent` | StorytellingAgent | output | normal | on_demand |

### Swarm Intelligence Layer

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `agent_competition_layer` | AgentCompetitionLayer | optimization | high | pipeline_stage |
| `confidence_weighting_agent` | ConfidenceWeightingAgent | optimization | high | scheduled |
| `swarm_evolution_agent` | SwarmEvolutionAgent | evolution | high | scheduled |

### Reality Anchor Layer (Layer 0)

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `reality_anchor_agent` | RealityAnchorAgent | grounding | critical | always |
| `ground_truth_verification_agent` | GroundTruthVerificationAgent | verification | critical | pipeline_stage |
| `uncertainty_enforcement_agent` | UncertaintyEnforcementAgent | calibration | critical | always |

### Power Control Layer (Layer 1)

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `capability_limiter_agent` | CapabilityLimiterAgent | restriction | critical | always |
| `economic_guardrail_agent` | EconomicGuardrailAgent | financial_safety | critical | pipeline_stage |
| `ethical_override_agent` | EthicalOverrideAgent | safety | critical | always |

### Identity + Continuity Layer (Layer 2)

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `system_identity_agent` | SystemIdentityAgent | governance | high | always |
| `context_persistence_agent` | ContextPersistenceAgent | persistence | high | always |
| `mission_director_agent` | MissionDirectorAgent | alignment | critical | always |

### Scaling + Distribution Layer (Layer 5)

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `multi_tenant_orchestrator` | MultiTenantOrchestrator | isolation | critical | startup |
| `agent_marketplace_agent` | AgentMarketplaceAgent | distribution | high | on_demand |
| `api_productization_agent` | APIProductizationAgent | distribution | high | on_demand |

### Time + Autonomy Layer (Layer 6)

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `temporal_orchestrator_agent` | TemporalOrchestratorAgent | scheduling | high | startup |
| `event_trigger_agent` | EventTriggerAgent | reactive | high | always |
| `autonomy_supervisor_agent` | AutonomySupervisorAgent | governance | critical | always |

### Simulation + Strategy Layer (Layer 7)

| ID | Name | Category | Priority | Trigger |
|----|------|----------|----------|---------|
| `strategy_simulation_agent` | StrategySimulationAgent | modeling | high | on_demand |
| `outcome_forecasting_agent` | OutcomeForecastingAgent | prediction | high | on_demand |
| `decision_impact_agent` | DecisionImpactAgent | analysis | high | pipeline_stage |

---

## Duplicate Resolution

| Pair | Canonical | Variant | Resolution |
|------|-----------|---------|------------|
| Content Generator | `content_generator_agent` (content/) | `orchestration_content_generator` (orchestration/) | Both active — content/ is standalone, orchestration/ is pipeline-integrated |
| God-Tier Orchestrator | `god_tier_orchestrator` (orchestrators/) | `orchestration_god_tier` (orchestration/) | Both active — orchestrators/ is the spec, orchestration/ is the pipeline wrapper |

---

## Dependency Graph (Critical Path)

```
reality_anchor_agent ──► uncertainty_enforcement_agent ────────┐
ground_truth_verification_agent ──────────────────────────────┤
                                                              │
capability_limiter_agent ─────────────────────────────────────┤
economic_guardrail_agent ─────────────────────────────────────┤
ethical_override_agent ───────────────────────────────────────┤
                                                              │
system_identity_agent ──► mission_director_agent ─────────────┤
context_persistence_agent ────────────────────────────────────┤
                                                              ▼
input_sanitizer ─────────────────────────────────────────────┐
adversarial_defense ─────────────────────────────────────────┤
                                                             ▼
evidence_ingestion ──► planner_agent ──► capability_router ──┤
                           │                                 │
                           ▼                                 ▼
                   [psychology layer] ──► [reasoning layer] ─┤
                                              │              │
                              agent_competition_layer ───────┤
                              (parallel multi-solve)         │
                                                             ▼
                   confidence_calibration ──► contradiction_resolver
                              │                              │
                              ▼                              ▼
                   confidence_weighting_agent   convergence_engine
                              │                              │
                              ▼                              ▼
                   conflict_detector ──► decision_engine ──► audit_agent
                                                              │
                                                              ▼
                                                    governance_gate
                                                    (conditional)
                                                              │
                                                              ▼
                                              action_execution_agent
                                              ──► tool_execution_agent
                                                              │
                                                              ▼
                                            deployment_verification_agent
                                                      │             │
                                                      ▼             ▼
                                              auto_debug_agent  rollback_agent
                                                              │
                                                              ▼
                                              episodic_memory_agent
                                              ──► semantic_memory_agent
                                              ──► learning_loop_agent
                                              ──► experience_replay_agent
                                                              │
                                                              ▼
                                              swarm_evolution_agent
                                                              │
                                                              ▼
                                     ┌─────── SCALING + DISTRIBUTION ──────┐
                                     │  multi_tenant_orchestrator          │
                                     │  agent_marketplace_agent            │
                                     │  api_productization_agent           │
                                     └────────────────┬───────────────────┘
                                                      │
                                                      ▼
                                     ┌──────── TIME + AUTONOMY ───────────┐
                                     │  temporal_orchestrator_agent        │
                                     │  ──► event_trigger_agent           │
                                     │  ──► autonomy_supervisor_agent     │
                                     └────────────────┬───────────────────┘
                                                      │
                                                      ▼
                                     ┌───── SIMULATION + STRATEGY ────────┐
                                     │  strategy_simulation_agent          │
                                     │  outcome_forecasting_agent          │
                                     │  decision_impact_agent              │
                                     └────────────────────────────────────┘
```

### Output Pipeline (On-Demand)

```
decision_output ──► offer_engine_agent ──► pricing_strategy_agent
                         │                        │
                         ▼                        ▼
                    storytelling_agent    customer_profile_agent
                         │                        │
                         ▼                        ▼
                  visualization_agent     growth_loop_agent
                         │
                         ▼
                  asset_renderer_agent
                  (PDF/HTML/cards/email/slides)
```

### Continuous Systems (Always-On)

```
system_health_agent ──► [all agents: telemetry collection]
         │
         ├──► auto_debug_agent (on alert)
         │         │
         │         ▼
         │    rollback_agent (on fix failure)
         │
         └──► deployment_verification_agent (on change)

workflow_builder_agent ──► capability_router (DAG pre-build)
                              │
                              ▼
                       semantic_memory_agent (context recall)
```

---

## Modular Deployment Checklist

- [x] All 148 agents have YAML frontmatter with unique IDs
- [x] All agents have explicit capability_tags for router matching
- [x] All agents have explicit dependency and collaborator declarations
- [x] All agents have invocation rules (trigger, layer_position, parallel, priority)
- [x] All agents have version tracking (semver)
- [x] All agents have status field (active/deprecated/draft)
- [x] Registry supports all three format families (Standard/Modern/Pipeline)
- [x] Duplicate agents documented with canonical resolution
- [x] Pipeline architecture documented with layer sequencing
- [x] Dependency graph documented for critical path analysis
- [x] Agent Schema (AGENT_SCHEMA.md) defines the canonical format
- [x] Memory + Learning layer: episodic, semantic, learning loop, experience replay
- [x] Execution layer: action execution, tool execution, workflow builder
- [x] Monetization layer: offer engine, pricing, customer profiles, growth loops
- [x] System Health layer: monitoring, auto-debug, deployment verification, rollback
- [x] Interface/Output layer: visualization, asset rendering, storytelling
- [x] Swarm Intelligence layer: competition, confidence weighting, evolution
- [x] Full-stack pipeline: validation → intake → reasoning → decision → execution → memory → output
- [x] Reality Anchor layer: reality anchor, ground truth verification, uncertainty enforcement
- [x] Power Control layer: capability limiter, economic guardrail, ethical override
- [x] Identity + Continuity layer: system identity, context persistence, mission director
- [x] Scaling + Distribution layer: multi-tenant orchestrator, agent marketplace, API productization
- [x] Time + Autonomy layer: temporal orchestrator, event trigger, autonomy supervisor
- [x] Simulation + Strategy layer: strategy simulation, outcome forecasting, decision impact
- [x] 8-layer superstructure: L0 Reality → L1 Control → L2 Identity → L3 Brain → L4 Execution → L5 Scale → L6 Autonomy → L7 Simulation
- [x] Orchestration additions: RAG agent, embedding agent, API gateway, event bus, plugin broker
- [x] Security layer: secrets manager agent (AES-256, rotation, audit, multi-tenant isolation)
- [x] Storage layer: storage agent (tiered routing, checksum validation, quota enforcement)
- [x] System Health addition: profiling monitor agent (CPU/memory/latency regression detection)
- [x] All 8 new agents spec'd with YAML frontmatter, decision logic, I/O schemas, constraints

### Phase 2: MaySkull Gap Modules (COMPLETE)

- [x] `mayskull.belief_state` — BeliefStore (10k journal, 168h decay), ConsensusEngine (weighted vote, threshold=0.65), ConflictDetector (DIRECT/PROBABILISTIC/SOURCE)
- [x] `mayskull.traceability` — TraceabilityChain (provenance DAG, DFS circular-ref detection, cascade invalidation, max_depth=20)
- [x] `mayskull.risk_scoring` — RiskScorer (5 dimensions: financial/reputational/operational/legal/ethical), TierPolicy (5-tier × 5-risk matrix, AUTONOMOUS→BLOCKED verdicts)
- [x] `mayskull.cost_tracking` — CostTracker (per-call/session/user/tenant budgets, warning 80%/critical 95%), ModelCostTable (10 models including claude-sonnet-4-6, o3, qwen2.5)
- [x] `mayskull.simulation` — SimulationEngine dispatcher: MonteCarloRunner (P5–P95, sensitivity), AgentBasedRunner (Bass diffusion, convergence), GameTheoryRunner (minimax + Nash)
- [x] All 5 modules validated: clean import confirmed (`mayskull.belief_state`, `mayskull.traceability`, `mayskull.risk_scoring`, `mayskull.cost_tracking`, `mayskull.simulation`)
- [x] AGENT_BOOTSTRAP.md updated: Architecture Correspondence table extended, Phase 2 wiring examples added for all 5 modules
- [x] Module integration wired: belief_state_manager↔BeliefStore, reality_anchor_agent↔TraceabilityChain, capability_limiter_agent↔TierPolicy, economic_guardrail_agent↔CostTracker, strategy_simulation_agent↔SimulationEngine

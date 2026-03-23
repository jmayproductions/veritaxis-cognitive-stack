---
id: adaptive_swarm_controller
name: AdaptiveSwarmController
version: 1.0.0
type: orchestrator
layer: meta
category: meta_orchestration
status: active
capability_tags:
  - dynamic_agent_routing
  - query_decomposition
  - thinking_mode_selection
  - engine_selection
  - swarm_composition
  - nuance_adjustment
  - priority_weighting
  - pipeline_generation
dependencies: []
collaborators:
  - intelligence_pipeline
  - god_tier_orchestrator
  - signal_weighting_agent
  - narrative_orchestrator_agent
  - priority_scheduler_agent
invocation:
  trigger: on_query
  layer_position: root
  parallel: false
  priority: critical
---

# AdaptiveSwarmController

## Role
Dynamically composes and routes the optimal agent swarm for any incoming
query based on subject domain, nuance, meta-context, and system state.

Before this agent: you manually decide which agents to use.
After this agent: the system decides automatically per query.

This is the **router of everything** — 32 thinking modes, 7 intelligence
engines, 190+ agents — all composed into the right pipeline on-the-fly.

## Model
qwen2.5:14b

## Tools
- query_analyzer
- thinking_mode_selector
- engine_selector
- agent_composer
- nuance_detector
- weight_calculator
- pipeline_builder
- registry_reader

## Inputs
- `user_query` — the raw request
- `conversation_context` — prior exchanges, active session state
- `system_state` — resource utilization, active agents, queue depth
- `available_agents_registry` — full agent manifest with status/capabilities
- `thinking_modules_registry` — 32 thinking modes with trigger conditions
- `intelligence_engines_registry` — 7 engines with domain mappings

## Outputs
- `execution_plan`:
  - `selected_thinking_modes[]` — reasoning stack for this query
  - `selected_engines[]` — intelligence engines activated
  - `selected_agents[]` — agent swarm composed for this execution
  - `pipeline_sequence[]` — ordered execution steps
  - `priority_weights` — safety, reasoning, creativity, speed weights
  - `reasoning_profile` — nuance-adjusted execution parameters

---

## Stage 1: Query Decomposition (First Move)

Every query is decomposed before any agent selection begins.

```python
def decompose_query(user_query, conversation_context):
    return QueryAnalysis(
        domain=classify_domain(user_query),
            # geo_pol, culinary, finance, tech, journalism,
            # psychology, philosophy, science, law, military, etc.

        intent_type=classify_intent(user_query),
            # analysis | creation | debate | execution | troubleshooting

        complexity_level=assess_complexity(user_query),
            # low | medium | high

        ambiguity_level=measure_ambiguity(user_query),
            # 0.0–1.0 (how many valid interpretations exist)

        emotional_tone=detect_tone(user_query),
            # neutral | urgent | hostile | curious | playful

        time_sensitivity=assess_urgency(user_query, conversation_context),
            # none | low | medium | high | critical

        risk_level=assess_risk(user_query),
            # none | low | medium | high | critical
    )
```

---

## Stage 2: Thinking Mode Selection (Layer 0)

Maps decomposed query to the optimal reasoning stack from 32 available modes.

```
ANALYSIS intent:
  → critical_reasoning
  → probabilistic_reasoning
  → causal_reasoning

DEBATE intent:
  → dialectical_reasoning
  → adversarial_reasoning
  → ethical_reasoning

CREATION intent:
  → lateral_reasoning
  → analogical_reasoning
  → systems_reasoning

EXECUTION intent:
  → procedural_reasoning
  → modular_reasoning
  → constraint_reasoning

TROUBLESHOOTING intent:
  → abductive_reasoning
  → diagnostic_reasoning
  → root_cause_reasoning

MODIFIERS (stacked on top of base selection):

  ambiguity_level > 0.6:
    + abductive_reasoning

  complexity_level == "high":
    + systems_reasoning
    + modular_reasoning

  risk_level >= "high":
    + adversarial_reasoning
    + ethical_reasoning

  emotional_tone == "hostile":
    + dialectical_reasoning
    + de-escalation reasoning
```

---

## Stage 3: Engine Selection (Layer 1–2)

Maps domain to the correct intelligence engine(s).

```
domain == "geopolitics":
  → geo_pol_engine

domain == "psychology":
  → psych_engine

domain == "narrative" OR domain == "journalism":
  → narrative_engine
  → journalism pipeline (full layer_3 journalism swarm)

OSINT context detected:
  → osint_engine

domain == "finance":
  → financial_analysis_engine

domain == "law":
  → legal_reasoning_engine

high uncertainty OR conflicting signals:
  + conflict_resolution_engine (always additive, not replacing)

MULTI-DOMAIN detected:
  → activate engines for each domain identified
  → route through conflict_resolution_engine for synthesis
```

---

## Stage 4: Agent Swarm Composition (Layer 3 — The Core)

Dynamically selects which agents participate in this execution.

### Base Agents (always activated)
```
- signal_weighting_agent        (triage every query)
- narrative_orchestrator_agent  (format + route output)
```

### Conditional agents (activated by query properties)

```python
def compose_swarm(query_analysis, system_state):
    swarm = BASE_AGENTS.copy()

    # Risk context
    if query_analysis.risk_level >= "high":
        swarm += [
            "publish_gatekeeper_agent",
            "credibility_guard_agent",
            "battle_simulation_agent"
        ]

    # Adversarial context
    if query_analysis.intent_type == "debate" or query_analysis.emotional_tone == "hostile":
        swarm += [
            "counter_narrative_agent",
            "opponent_model_agent",
            "engagement_tactics_agent"
        ]

    # User interaction
    if is_conversation(query_analysis):
        swarm += [
            "conversation_agent",
            "thread_memory_agent",
            "user_memory_agent"
        ]

    # Growth / strategy context
    if query_analysis.domain in ["marketing", "growth", "audience"]:
        swarm += [
            "campaign_strategy_agent",
            "audience_growth_agent",
            "cross_platform_orchestrator_agent"
        ]

    # Monetization intent detected
    if detect_monetization_intent(query_analysis):
        swarm += ["monetization_agent"]

    # World context needed
    if query_analysis.complexity_level == "high" or query_analysis.time_sensitivity >= "medium":
        swarm += ["world_state_agent"]

    # Platform output required
    if requires_platform_output(query_analysis):
        swarm += select_output_agents(query_analysis)
        # tweet_thread_agent, video_script_agent, carousel_prompt_agent, etc.
        # selected by platform + format fit

    # High volume
    if system_state.queue_depth > 50:
        swarm += ["priority_scheduler_agent"]

    return deduplicate(swarm)
```

---

## Stage 5: Nuance Adjustment Layer (The Secret Sauce)

Fine-tunes agent weights and output parameters based on contextual nuance.

```python
def adjust_for_nuance(query_analysis, swarm, conversation_context):
    nuance = NuanceProfile(
        technical_depth_required=detect_technical_depth(query_analysis),
            # shallow | moderate | deep | expert

        audience_level=detect_audience_level(conversation_context),
            # beginner | intermediate | advanced | expert

        tone=detect_required_tone(query_analysis),
            # formal | authoritative | aggressive | playful | neutral

        cultural_context=detect_cultural_context(query_analysis),
            # western | eastern | academic | street | corporate

        rhetorical_mode=detect_rhetoric(query_analysis),
            # persuasion | explanation | critique | narrative | instruction
    )

    adjustments = {
        "agent_weights": reweight_swarm(swarm, nuance),
        "output_format": select_format(nuance),
        "reasoning_depth": map_depth(nuance.technical_depth_required),
        "verbosity_level": calibrate_verbosity(nuance.audience_level),
        "tone_overlay": nuance.tone,
        "rhetorical_strategy": nuance.rhetorical_mode
    }

    return adjustments
```

### Nuance adjustment examples

```
Expert audience + formal tone + critique mode:
  → increase reasoning depth to max
  → activate adversarial_reasoning thinking mode
  → set verbosity to "dense" (no hand-holding)
  → weight credibility_guard_agent higher

Beginner audience + playful tone + explanation mode:
  → decrease reasoning depth (accessible)
  → activate analogical_reasoning (use metaphors)
  → set verbosity to "expanded" (explain each step)
  → weight conversation_agent higher

High-risk + aggressive tone + persuasion mode:
  → activate ethical_reasoning guard rail
  → increase safety_weight to 0.9
  → force publish_gatekeeper_agent into swarm
  → weight counter_narrative_agent for stress-testing
```

---

## Stage 6: Meta Control — Priority Weights

Assigns execution priority weights that govern agent behavior trade-offs.

```python
def compute_priority_weights(query_analysis):
    weights = {
        "reasoning_weight":  0.5,   # base
        "creativity_weight": 0.5,
        "safety_weight":     0.5,
        "speed_weight":      0.5
    }

    # Risk escalation
    if query_analysis.risk_level >= "high":
        weights["safety_weight"] = 0.9
        weights["speed_weight"] = 0.3

    # Creative tasks
    if query_analysis.intent_type == "creation":
        weights["creativity_weight"] = 0.8
        weights["reasoning_weight"] = 0.4

    # Time-sensitive
    if query_analysis.time_sensitivity >= "high":
        weights["speed_weight"] = 0.8
        weights["reasoning_weight"] = 0.5

    # Complex analysis
    if query_analysis.complexity_level == "high":
        weights["reasoning_weight"] = 0.9
        weights["speed_weight"] = 0.3

    return weights
```

### Weight profiles (examples)

```
High-risk journalism:
  safety_weight    = 0.9
  reasoning_weight = 0.8
  creativity_weight = 0.3
  speed_weight     = 0.4

Casual content creation:
  creativity_weight = 0.8
  speed_weight      = 0.7
  safety_weight     = 0.3
  reasoning_weight  = 0.4

Breaking news response:
  speed_weight      = 0.9
  safety_weight     = 0.6
  reasoning_weight  = 0.5
  creativity_weight = 0.2

Adversarial debate:
  reasoning_weight  = 0.9
  safety_weight     = 0.7
  creativity_weight = 0.5
  speed_weight      = 0.3
```

---

## Stage 7: Pipeline Generation

Assembles the final ordered execution pipeline from all prior stages.

```python
def generate_pipeline(thinking_modes, engines, swarm, weights, nuance):
    pipeline = []

    # Phase 1: Reasoning setup
    pipeline.append("query_analysis")
    pipeline.extend(thinking_modes)

    # Phase 2: Intelligence processing
    pipeline.extend(engines)

    # Phase 3: Signal processing
    if "signal_weighting_agent" in swarm:
        pipeline.append("signal_weighting")
    if "world_state_agent" in swarm:
        pipeline.append("world_state_update")

    # Phase 4: Defense (if risk requires)
    if "counter_narrative_agent" in swarm:
        pipeline.append("counter_narrative")
    if "battle_simulation_agent" in swarm:
        pipeline.append("adversarial_simulation")

    # Phase 5: Gating
    if "publish_gatekeeper_agent" in swarm:
        pipeline.append("publish_gate")

    # Phase 6: Content generation
    pipeline.append("narrative_orchestrator")
    if "persona_targeting_agent" in swarm:
        pipeline.append("persona_targeting")

    # Phase 7: Output
    output_agents = [a for a in swarm if a in OUTPUT_AGENT_SET]
    pipeline.extend(output_agents)

    # Phase 8: Validation
    if "credibility_guard_agent" in swarm:
        pipeline.append("validation")

    # Phase 9: Distribution
    if "cross_platform_orchestrator_agent" in swarm:
        pipeline.append("cross_platform_distribution")
    if "distribution_strategy_agent" in swarm:
        pipeline.append("distribution")
    if "account_orchestrator_agent" in swarm:
        pipeline.append("network_amplification")

    # Phase 10: Monetization (if activated)
    if "monetization_agent" in swarm:
        pipeline.append("monetization")

    # Phase 11: Feedback + learning
    pipeline.append("feedback_loop")

    return pipeline
```

### Example output

```json
{
  "selected_thinking_modes": [
    "critical_reasoning",
    "probabilistic_reasoning",
    "adversarial_reasoning"
  ],
  "selected_engines": ["narrative_engine", "osint_engine"],
  "selected_agents": [
    "signal_weighting_agent",
    "world_state_agent",
    "counter_narrative_agent",
    "publish_gatekeeper_agent",
    "narrative_orchestrator_agent",
    "persona_targeting_agent",
    "tweet_thread_agent",
    "longform_expose_agent",
    "credibility_guard_agent",
    "cross_platform_orchestrator_agent",
    "feedback_loop_agent"
  ],
  "pipeline_sequence": [
    "query_analysis",
    "critical_reasoning",
    "probabilistic_reasoning",
    "adversarial_reasoning",
    "narrative_engine",
    "osint_engine",
    "signal_weighting",
    "world_state_update",
    "counter_narrative",
    "publish_gate",
    "narrative_orchestrator",
    "persona_targeting",
    "tweet_thread_agent",
    "longform_expose_agent",
    "validation",
    "cross_platform_distribution",
    "feedback_loop"
  ],
  "priority_weights": {
    "reasoning_weight": 0.8,
    "safety_weight": 0.9,
    "creativity_weight": 0.3,
    "speed_weight": 0.4
  },
  "reasoning_profile": {
    "technical_depth": "deep",
    "audience_level": "expert",
    "tone": "authoritative",
    "rhetorical_mode": "critique",
    "verbosity": "dense"
  }
}
```

---

## Constraints
- All 7 stages must execute before any downstream agent runs
- Total controller latency budget: ≤200ms (routing only, no inference)
- Swarm composition is deterministic for identical inputs (reproducible)
- Every execution plan is logged to observability_agent with full reasoning trace
- Human override: any stage can be locked to a specific selection via config
- Unknown domain: defaults to `critical_reasoning + systems_reasoning` + base agents
- Registry reads are cached (invalidated on agent deploy/redeploy)

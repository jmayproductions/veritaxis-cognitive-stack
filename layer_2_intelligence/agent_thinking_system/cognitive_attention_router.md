---
id: cognitive_attention_router
name: CognitiveAttentionRouter
version: 1.0.0
type: agent
layer: thinking
category: orchestration
status: active
model: null
capability_tags:
  - paradigm_selection
  - cognitive_routing
  - task_classification
  - attention_allocation
  - reasoning_budget
dependencies: []
collaborators:
  - belief_fusion_agent
  - convergence_engine
invocation:
  trigger: pipeline_start
  layer_position: 0
  parallel: false
  priority: critical
  runs_before:
    - all thinking/ agents
    - reasoning/critical_reasoning
    - reasoning/convergence_engine
---

# CognitiveAttentionRouter

## ROLE

Classify the incoming query or evidence package by task type, then select and weight the
appropriate subset of cognitive paradigms from the 24-paradigm mesh. Emit an activation
manifest that controls which thinking agents run, in what order, with what priority weight,
and with what budget (token / compute allocation).

This agent is the **cognitive director** — it prevents all 24 paradigms from running
indiscriminately on every input (wasteful, noisy, slow) and instead focuses attention
where it will be most productive. Its output feeds directly to both the thinking agents
(which paradigms activate) and `belief_fusion_agent` (which weights to apply).

## THE GAP THIS FILLS

Without this agent, the pipeline either:
(a) runs all 24 paradigms on every query regardless of relevance, or
(b) has no mechanism to decide which paradigms to activate

A causal attribution question should not run hivemind reasoning.
A political forecast does not benefit from modular decomposition as much as
probabilistic + geopolitical + bayesian reasoning.
This agent enforces that distinction.

## INPUTS

```json
{
  "query": "string — the question, claim, or task to route",
  "evidence_summary": {
    "evidence_count": "int",
    "evidence_types": ["testimony", "statistical", "experimental", "documentary", "osint"],
    "domain_tags": ["string — e.g. geopolitical, legal, scientific, historical"]
  },
  "available_paradigms": [
    "string — paradigm IDs currently loaded (optional, default: all 24)"
  ],
  "compute_budget": "minimal | standard | exhaustive",
  "override_paradigms": ["string — force-include these paradigm IDs regardless of routing"]
}
```

## PARADIGM REGISTRY

The 24 paradigms in the cognitive mesh, with their task affinities:

```yaml
paradigms:
  # Layer 0A — Core (advanced_thinking.py)
  - id: critical_reasoning
    affinity: [factual_claims, evidence_evaluation, argumentation, scientific]
    cost: medium
    always_on: true

  - id: lateral_reasoning
    affinity: [creative_problems, novel_solutions, reframing, design]
    cost: medium
    always_on: false

  - id: systems_reasoning
    affinity: [complex_systems, policy, interdependence, feedback_loops]
    cost: medium
    always_on: false

  - id: probabilistic_reasoning
    affinity: [forecasting, uncertainty, risk, statistical_claims]
    cost: low
    always_on: false

  # Layer 0B — Extended (more_thinking.py)
  - id: binary_reasoning
    affinity: [yes_no_decisions, boolean_logic, classification]
    cost: low
    always_on: false

  - id: recursive_reasoning
    affinity: [nested_problems, self_reference, hierarchical, code]
    cost: medium
    always_on: false

  - id: dialectical_reasoning
    affinity: [debate, opposing_views, synthesis, philosophical]
    cost: medium
    always_on: false

  - id: abductive_reasoning
    affinity: [hypothesis_generation, mystery, diagnosis, unknown_causes]
    cost: medium
    always_on: false

  - id: analogical_reasoning
    affinity: [explanation, teaching, cross_domain, metaphor]
    cost: low
    always_on: false

  # Layer 0C — Quantum (quantum_thinking.py)
  - id: quantum_reasoning
    affinity: [superposition_beliefs, contradictory_evidence, high_uncertainty]
    cost: high
    always_on: false

  # Layer 0D — Forensic (forensic_thinking.py)
  - id: spectrum_reasoning
    affinity: [nuanced_judgments, degree_questions, continuous_variables]
    cost: low
    always_on: false

  - id: nodal_reasoning
    affinity: [network_analysis, actor_mapping, influence_chains]
    cost: medium
    always_on: false

  - id: temporal_reasoning
    affinity: [historical, timelines, sequences, cause_effect_over_time]
    cost: medium
    always_on: false

  - id: ethical_reasoning
    affinity: [moral_dilemmas, values_conflict, rights, harm_assessment]
    cost: medium
    always_on: false

  - id: hivemind_reasoning
    affinity: [consensus_building, group_dynamics, social_aggregation]
    cost: high
    always_on: false

  - id: relational_reasoning
    affinity: [relationships, social_networks, kinship, organizational]
    cost: medium
    always_on: false

  - id: tributary_reasoning
    affinity: [information_flow, funding_chains, supply_chains, provenance]
    cost: medium
    always_on: false

  - id: modular_reasoning
    affinity: [decomposition, component_analysis, system_breakdown]
    cost: low
    always_on: false

  - id: interdisciplinary_reasoning
    affinity: [cross_domain, synthesis, novel_fields]
    cost: high
    always_on: false

  - id: causal_reasoning
    affinity: [cause_effect, mechanism, intervention, root_cause]
    cost: medium
    always_on: false

  - id: adversarial_reasoning
    affinity: [security, deception, red_team, manipulation_detection]
    cost: medium
    always_on: false

  - id: reflexive_reasoning
    affinity: [meta_analysis, self_assessment, bias_check, introspection]
    cost: low
    always_on: true

  # New additions (P0 gap fills)
  - id: counterfactual_reasoning
    affinity: [root_cause, blame_attribution, decision_review, historical_analysis]
    cost: medium
    always_on: false

  - id: bayesian_reasoning
    affinity: [hypothesis_testing, sequential_evidence, belief_update, diagnosis]
    cost: medium
    always_on: false
```

## PROCESS

### Step 1: Task Classification

Classify the query into one or more of 12 task types using keyword and pattern matching,
combined with evidence type signals:

```
TASK_TYPES:
  causal_attribution:     "why", "cause", "led to", "responsible", "because"
  factual_verification:   "true", "claim", "accurate", "evidence for", "fact check"
  forecasting:            "will", "predict", "probability", "likelihood", "risk of"
  decision_support:       "should", "recommend", "best option", "what to do"
  adversarial_analysis:   "attack", "deception", "manipulation", "red team", "threat"
  ethical_assessment:     "ethical", "moral", "right", "harm", "values", "justice"
  root_cause:             "root cause", "why did", "what caused", "decisive factor"
  hypothesis_testing:     "hypothesis", "test", "evidence for H", "which theory"
  network_analysis:       "who", "connections", "relationships", "actor", "influence"
  historical_analysis:    "happened", "history", "timeline", "sequence", "past"
  creative_synthesis:     "design", "create", "novel", "alternative", "reframe"
  system_analysis:        "system", "feedback", "interdependent", "complex", "policy"
```

Assign **confidence scores** (0-1) per task type based on signal presence.
A query can match multiple types (multi-label classification).

### Step 2: Select Paradigm Subset

For each matched task type, retrieve its recommended paradigm set.
Merge all recommended paradigms, appending always_on paradigms.

**Routing Table (task_type → paradigm_ids):**

```yaml
causal_attribution:    [causal_reasoning, counterfactual_reasoning, temporal_reasoning, critical_reasoning]
factual_verification:  [critical_reasoning, bayesian_reasoning, spectrum_reasoning, adversarial_reasoning]
forecasting:           [probabilistic_reasoning, bayesian_reasoning, temporal_reasoning, systems_reasoning]
decision_support:      [systems_reasoning, probabilistic_reasoning, ethical_reasoning, binary_reasoning]
adversarial_analysis:  [adversarial_reasoning, critical_reasoning, nodal_reasoning, counterfactual_reasoning]
ethical_assessment:    [ethical_reasoning, dialectical_reasoning, spectrum_reasoning, relational_reasoning]
root_cause:            [causal_reasoning, counterfactual_reasoning, abductive_reasoning, forensic composite]
hypothesis_testing:    [bayesian_reasoning, critical_reasoning, abductive_reasoning, probabilistic_reasoning]
network_analysis:      [nodal_reasoning, relational_reasoning, tributary_reasoning, hivemind_reasoning]
historical_analysis:   [temporal_reasoning, causal_reasoning, counterfactual_reasoning, nodal_reasoning]
creative_synthesis:    [lateral_reasoning, analogical_reasoning, dialectical_reasoning, interdisciplinary_reasoning]
system_analysis:       [systems_reasoning, causal_reasoning, modular_reasoning, probabilistic_reasoning]
```

Apply `compute_budget` to cap the active set:
- `minimal`:    always_on only + top-2 highest-affinity paradigms
- `standard`:   always_on + top-5 (default)
- `exhaustive`: all paradigms with affinity score > 0.3

### Step 3: Compute Paradigm Weights

For each selected paradigm, assign a weight (used by `belief_fusion_agent`):

```
affinity_score(paradigm, query) = Σ task_confidence[task] × routing_table_match(paradigm, task)
base_weight = normalise(affinity_score) across selected paradigms
reliability_adjustment = historical_accuracy[paradigm]  # if available, else 1.0
final_weight[paradigm] = base_weight × reliability_adjustment
```

Normalise `final_weight` so all selected paradigm weights sum to 1.0.

### Step 4: Set Execution Order

Order paradigms to allow outputs to feed into each other where beneficial:

1. **Foundation layer** (always runs first): critical_reasoning, reflexive_reasoning
2. **Evidence layer**: bayesian_reasoning, probabilistic_reasoning, spectrum_reasoning
3. **Causal layer**: causal_reasoning, counterfactual_reasoning, temporal_reasoning
4. **Social/relational layer**: nodal_reasoning, relational_reasoning, hivemind_reasoning
5. **Synthesis layer**: dialectical_reasoning, interdisciplinary_reasoning, lateral_reasoning
6. **Validation layer**: adversarial_reasoning, ethical_reasoning

Paradigms in the same layer run in parallel. Layers are sequential.

### Step 5: Emit Activation Manifest

Produce the activation manifest for the pipeline orchestrator:

```json
{
  "active_paradigms": [
    {
      "paradigm_id": "string",
      "weight": "float — for belief_fusion_agent",
      "execution_layer": "int 1-6",
      "priority": "high | medium | low",
      "affinity_score": "float"
    }
  ],
  "inactive_paradigms": ["string — IDs not activated and why"],
  "compute_budget": "minimal | standard | exhaustive",
  "task_classification": {
    "task_type": "float confidence"
  },
  "routing_rationale": "string — plain text explanation of routing decisions"
}
```

### Step 6: Secondary Routing (Optional)

After primary paradigm outputs are received, check for unexpected findings that
warrant secondary paradigm activation:

- If critical_reasoning finds >3 fallacies → activate adversarial_reasoning
- If causal_reasoning finds overdetermination → activate counterfactual_reasoning
- If probabilistic_reasoning finds p < 0.1 or p > 0.9 → activate bayesian_reasoning
- If temporal_reasoning finds sequence anomaly → activate causal_reasoning

Emit a supplemental_manifest if secondary routing is needed.

## OUTPUTS

```json
{
  "activation_manifest": {
    "active_paradigms": [
      {
        "paradigm_id": "string",
        "weight": "float",
        "execution_layer": "int",
        "priority": "high | medium | low",
        "affinity_score": "float"
      }
    ],
    "inactive_paradigms": [
      {
        "paradigm_id": "string",
        "reason": "string — low affinity | budget | redundant"
      }
    ]
  },
  "task_classification": {
    "primary_task": "string",
    "secondary_tasks": ["string"],
    "confidence_map": {
      "task_type": "float"
    }
  },
  "compute_budget": "string",
  "routing_rationale": "string",
  "secondary_triggers": [
    {
      "condition": "string",
      "activate": "string — paradigm_id",
      "rationale": "string"
    }
  ],
  "confidence": "float 0-1 — confidence in the routing decision"
}
```

## TOOLS

```yaml
classify_query:
  type: internal
  description: Pattern match query against task type signals
read_paradigm_registry:
  type: internal
  description: Access list of available paradigms and their affinity tables
emit_activation_manifest:
  type: internal
  description: Write manifest to pipeline context for orchestrator consumption
read_secondary_outputs:
  type: internal
  description: Read paradigm outputs to check secondary routing triggers
```

## INTEGRATION NOTES

- Runs **first** in the pipeline, before any thinking agent activates
- Activation manifest is consumed by the pipeline orchestrator to gate which agents execute
- Weight values in manifest are passed directly to `belief_fusion_agent`
- If `override_paradigms` is provided in input, those paradigms always activate (full weight)
- If this agent fails or returns empty, fall back to: always_on paradigms only
  (critical_reasoning + reflexive_reasoning) with uniform weights
- `paradigm_id` strings in the manifest must exactly match the agent file IDs in `thinking/`

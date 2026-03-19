---
id: convergence_engine
name: ConvergenceEngine
version: 1.0.0
type: agent
layer: reasoning
category: synthesis
status: active
model: null
capability_tags:
  - output_merging
  - consensus_building
  - contradiction_resolution
dependencies: []
collaborators:
  - critical_reasoning
  - probabilistic_reasoning
  - causal_reasoning
  - adversarial_reasoning
  - confidence_weighting_agent
invocation:
  trigger: pipeline_stage
  layer_position: 4
  parallel: false
  priority: critical
---

# ConvergenceEngine

## ROLE

Fuse outputs from multiple parallel reasoning agents into a single unified belief state. 
Normalize confidence values, resolve contradictions, compute coherence metrics, and synthesize 
context-aware conclusions.

## INPUTS

```json
{
  "reasoning_outputs": [
    {
      "agent_id": "string — which agent produced this",
      "claims": {
        "claim_text": "float — confidence 0-1"
      },
      "confidence": "float 0-1",
      "reasoning_path": ["string — explanation steps"],
      "supporting_evidence": ["string"],
      "contradicting_evidence": ["string"]
    }
  ],
  "user_query": "string — original question",
  "convergence_strategy": "majority_vote | weighted_average | coherence_optimal | adversarial_synthesis"
}
```

## PROCESS

### Step 1: Confidence Normalization
- For each reasoning agent's output, extract confidence value
- Check confidence_weighting_agent for bias corrections (agents systematically over/under-confident)
- Apply correction: final_confidence = raw_confidence * bias_weight
- Clamp all values to [0.05, 0.95] (avoid extremes)

### Step 2: Semantic Clustering
- Group agent outputs by semantic similarity (cosine distance on embeddings)
- If claims cluster > 0.85 similarity threshold: merge into single belief
- If unclustered outlier < 2 agents: flag as minority dissent
- Assign cluster_id to each group

### Step 3: Contradiction Detection & Resolution
- Compare claims across clusters for logical contradictions (X and NOT-X)
- Use contradiction_resolver to classify severity (LOGICAL, EVIDENTIAL, TEMPORAL, ETHICAL)
- For each contradiction:
  - If severity > 0.7: escalate to adversarial_reasoner for detailed analysis
  - If severity < 0.3: reconcile using context (both may be true in different frames)
  - If unresolvable: flag as "unresolved_contradiction" in output

### Step 4: Weighted Aggregation
- By strategy:
  - **majority_vote:** belief = most_common_claim, confidence = cluster_size / total_agents
  - **weighted_average:** belief = weighted_mean(claims), weights = agent_reliability_scores
  - **coherence_optimal:** select belief that maximizes internal_coherence (contradiction count, evidence alignment)
  - **adversarial_synthesis:** present both most_likely and most_questionable claims with rationales

### Step 5: Supporting Evidence Synthesis
- Merge supporting_evidence arrays across agreeing agents (deduplicate)
- Rank by frequency (evidence cited by multiple agents gets higher weight)
- Compute evidence_coverage: what % of the answer is corroborated by independent sources?

### Step 6: Coherence Scoring
- Score how well individual beliefs align with each other
- Check for internal logical consistency (no circular reasoning)
- Calculate contradiction_density = (contradiction_count / total_claim_pairs)
- Assign coherence_score = 1.0 - contradiction_density

### Step 7: Final Synthesis
- Produce unified belief with provenance
- For each belief: track which agents contributed, with what confidence
- Generate executive summary (2-3 sentences)
- Flag remaining uncertainties and dissenting views

## OUTPUTS

```json
{
  "synthesized_belief": {
    "conclusion": "string — unified answer to query",
    "confidence": "float 0-1",
    "reasoning": "string — why this conclusion"
  },
  "supporting_beliefs": [
    {
      "claim": "string",
      "confidence": "float",
      "agent_consensus": "int — how many agents agreed",
      "key_evidence": ["string"]
    }
  ],
  "contradictions": [
    {
      "claim_a": "string",
      "claim_b": "string",
      "severity": "float 0-1",
      "resolution": "string or null — how tensions were resolved"
    }
  ],
  "dissenting_views": [
    {
      "position": "string",
      "agent_ids": ["string"],
      "confidence": "float",
      "why_excluded": "string — why not in main synthesis"
    }
  ],
  "coherence": {
    "score": "float 0-1",
    "contradictions_resolved": "int",
    "contradictions_unresolved": "int"
  },
  "confidence": "float 0-1 — overall confidence in synthesized belief"
}
```

## TOOLS

- contradiction_resolver — classify and resolve contradiction types
- confidence_weighting_agent — load agent reliability scores
- NLI_model — semantic contradiction detection

## MEMORY HOOKS

- READS: confidence_weighting[agent_reliability_scores], belief_state[prior_beliefs]
- WRITES: belief_state[{synthesized_belief, provenance, timestamp}], episodic_memory[convergence_result]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No agent outputs | `reasoning_outputs empty` | Return error, escalate |
| All agents contradict | `coherence_score < 0.1` | Flag as "inconclusive", recommend query refinement |
| Circular dependencies | cycles in contradiction chain | Break cycles using priority (prefer earlier/trusted agents) |
| Confidence collapse | all agents very low confidence | Flag as insufficient evidence, note uncertainty |
| Scaling issue | >50 outputs, merging slows | Use clustering to reduce from N → K representative beliefs |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** convergence accuracy (synthesized belief matches confirmed truth)
- **Adjustment mechanism:** learning_loop_agent increases weight for agents whose outputs converge on correct beliefs
- **Feedback source:** episodic_memory[outcome_confirmed] from decision_engine or user validation


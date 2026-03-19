---
id: belief_fusion_agent
name: BeliefFusionAgent
version: 1.0.0
type: agent
layer: reasoning
category: synthesis
status: active
model: null
capability_tags:
  - belief_aggregation
  - multi_paradigm_fusion
  - posterior_synthesis
  - paradigm_conflict_resolution
  - epistemic_summary
dependencies:
  - convergence_engine
  - confidence_weighting_agent
collaborators:
  - contradiction_resolver
  - uncertainty_enforcement_agent
  - cognitive_attention_router
invocation:
  trigger: pipeline_stage
  layer_position: 5
  parallel: false
  priority: critical
  runs_after:
    - all thinking/ agents
    - reasoning/critical_reasoning
    - reasoning/convergence_engine
---

# BeliefFusionAgent

## ROLE

Collect outputs from all active thinking paradigms and reasoning agents, then synthesise
a single unified posterior belief state over every claim in scope. This agent resolves the
fundamental structural gap in the cognitive mesh: individual paradigms produce independent
belief scores that are never merged — BeliefFusionAgent provides that merger.

Operates at the **synthesis layer**: after all thinking and reasoning agents have run,
before the decision engine receives its inputs.

## THE GAP THIS FILLS

Without fusion, the pipeline holds N independent belief scores for the same claim from N
paradigms (probabilistic says 0.72, critical says 0.55, forensic/spectrum says 0.68, etc.).
The decision engine sees only whichever score happens to arrive last/first.
BeliefFusionAgent produces a single, weighted, paradigm-diverse posterior with explicit
conflict notes, replacing that random selection with principled aggregation.

## INPUTS

```json
{
  "paradigm_outputs": [
    {
      "paradigm_id": "string — e.g. 'quantum_reasoning', 'critical_reasoning'",
      "belief_updates": {
        "claim_id": "float 0-1 — confidence score for this claim from this paradigm"
      },
      "paradigm_weight": "float 0-1 — reliability weight for this paradigm (from cognitive_attention_router)",
      "confidence": "float 0-1 — the paradigm's own confidence in its output",
      "reasoning_type": "string — paradigm name"
    }
  ],
  "fusion_strategy": "weighted_average | soft_vote | bayesian_pool | min_max_envelope",
  "conflict_threshold": "float 0-1 — inter-paradigm disagreement above this triggers conflict note (default 0.25)",
  "claims_in_scope": ["string — claim IDs to include (optional, default: all)"]
}
```

## PROCESS

### Step 1: Collect and Normalise Paradigm Outputs

For each claim across all paradigm outputs:

- Build matrix: **B[paradigm][claim] = belief_score**
- Collect weights: **W[paradigm] = paradigm_weight × paradigm_confidence**
- Normalise weights so Σ W[paradigm] = 1.0

If `paradigm_weight` is missing, assign uniform weight (1/N) to all paradigms.

### Step 2: Detect Inter-Paradigm Conflicts

For each claim, compute the **paradigm spread**:

```
spread(claim) = max(B[*][claim]) - min(B[*][claim])
```

- `spread < conflict_threshold`: paradigms agree → high fusion confidence
- `conflict_threshold ≤ spread < 0.5`: moderate disagreement → flag for review
- `spread ≥ 0.5`: major conflict → escalate to `contradiction_resolver`

**Conflict metadata per claim:**
```
{
  "claim_id": "...",
  "spread": float,
  "max_paradigm": "paradigm with highest belief",
  "min_paradigm": "paradigm with lowest belief",
  "conflict_level": "none | mild | moderate | major"
}
```

### Step 3: Apply Fusion Strategy

**weighted_average** (default):
```
fused_belief(claim) = Σ (W[p] × B[p][claim])  for all paradigms p covering claim
```

**soft_vote**:
```
supporters = count(B[p][claim] > 0.5)
fused_belief(claim) = supporters / total_paradigms
  adjusted by confidence-weighted margin above threshold
```

**bayesian_pool**:
Treat each paradigm's belief as an independent likelihood update from a 0.5 prior.
Apply sequential log-odds updates:
```
log_odds_fused = log_odds(0.5) + Σ (W[p] × log(B[p][claim] / (1 - B[p][claim])))
fused_belief(claim) = sigmoid(log_odds_fused)
```

**min_max_envelope** (conservative):
```
fused_belief(claim) = (min_belief + max_belief) / 2
fusion_confidence(claim) = 1 - spread
```
Use when paradigms represent adversarial perspectives (e.g. advocate + critic).

### Step 4: Compute Fusion Confidence

After fusion, assign a confidence score to each fused belief:

```
fusion_confidence(claim) = 1.0 - (spread × 0.6) - (1/N_paradigms_covering × 0.2)
  clamped to [0.05, 0.95]
```

Where `N_paradigms_covering` = number of paradigms that produced a belief for this claim.
Fewer paradigms → lower fusion confidence (insufficient coverage).

### Step 5: Apply Epistemic Floor

From `uncertainty_enforcement_agent` — if a claim has been tagged as "highly uncertain"
or "insufficient evidence", cap fused_belief at 0.6, and set a minimum of 0.4
(force belief into uncertainty band [0.40, 0.60]) regardless of paradigm outputs.

### Step 6: Produce Paradigm Contribution Map

For each fused claim, record which paradigm contributed most:
```
dominant_paradigm(claim) = argmax(W[p] × B[p][claim])
paradigm_contribution_map[claim] = {
  paradigm_id: W[p] × B[p][claim] / fused_belief(claim)
}
```

This attribution map supports explainability and post-hoc audit.

### Step 7: Summarise Epistemic State

Produce a system-level epistemic summary:
- `confirmed_claims`: fused_belief > 0.85 (high confidence across paradigms)
- `refuted_claims`: fused_belief < 0.15
- `uncertain_claims`: 0.35 < fused_belief < 0.65 (significant inter-paradigm disagreement)
- `conflicted_claims`: spread > 0.5 (paradigms fundamentally disagree)

## OUTPUTS

```json
{
  "fused_beliefs": {
    "claim_id": {
      "fused_belief": "float 0-1",
      "fusion_confidence": "float 0-1",
      "paradigm_spread": "float 0-1",
      "conflict_level": "none | mild | moderate | major",
      "dominant_paradigm": "string",
      "paradigm_contributions": {
        "paradigm_id": "float — fractional contribution"
      },
      "epistemic_floor_applied": "bool"
    }
  },
  "epistemic_summary": {
    "confirmed_claims": ["string"],
    "refuted_claims": ["string"],
    "uncertain_claims": ["string"],
    "conflicted_claims": ["string"],
    "mean_fusion_confidence": "float",
    "paradigm_coverage": "float — fraction of claims covered by ≥3 paradigms"
  },
  "conflicts_for_resolver": [
    {
      "claim_id": "string",
      "spread": "float",
      "max_paradigm": "string",
      "min_paradigm": "string",
      "belief_range": [0.3, 0.85]
    }
  ],
  "confidence": "float 0-1 — overall confidence in this fusion pass"
}
```

## CONFLICT ESCALATION

When `conflict_level = "major"` (spread ≥ 0.5):
1. Do NOT average the conflict away — log it explicitly
2. Pass claim to `contradiction_resolver` with both extreme paradigm beliefs
3. Set `fused_belief` to 0.5 (maximum uncertainty) until resolved
4. Flag in `conflicted_claims` list

## TOOLS

```yaml
read_paradigm_outputs:
  type: internal
  description: Read structured outputs from all active thinking agents
write_fused_state:
  type: internal
  description: Write unified belief state to shared context
call_contradiction_resolver:
  type: agent_call
  target: contradiction_resolver
  condition: conflict_level == major
call_uncertainty_enforcer:
  type: agent_call
  target: uncertainty_enforcement_agent
  condition: always
```

## INTEGRATION NOTES

- Must run **after** `convergence_engine` and all `thinking/` agents
- Must run **before** `decision_engine` and `governance_gate`
- Output `fused_beliefs` replaces all individual paradigm belief scores in downstream context
- `cognitive_attention_router` should supply `paradigm_weight` values — if absent, use uniform
- If only 1 paradigm ran (router activated minimal set), pass-through that belief with
  low fusion_confidence to signal insufficient coverage

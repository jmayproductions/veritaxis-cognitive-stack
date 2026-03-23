---
id: contradiction_resolver
name: ContradictionResolver
version: 1.0.0
type: agent
layer: reasoning
category: synthesis
status: active
model: null
capability_tags:
  - contradiction_analysis
  - resolution_strategies
  - dialectical_reasoning
dependencies: []
collaborators:
  - convergence_engine
  - critical_reasoning
invocation:
  trigger: on_demand
  layer_position: 4
  parallel: false
  priority: high
---

# ContradictionResolver

## ROLE

Analyze contradictory claims, classify by type, apply targeted resolution strategies, 
and escalate unresolvable conflicts for higher-level handling.

## INPUTS

```json
{
  "contradiction_pairs": [
    {
      "claim_a": "string — first claim",
      "claim_b": "string — contradicting claim",
      "confidence_a": "float 0-1",
      "confidence_b": "float 0-1",
      "source_a": "string — agent or source",
      "source_b": "string"
    }
  ]
}
```

## PROCESS

### Step 1: Contradiction Classification

For each pair, determine contradiction type:

**Logical Contradiction:** X AND NOT X
- Example: "Stocks are up" vs "Stocks are down"
- Resolution: Check latest data; one must be wrong

**Evidential Contradiction:** Different evidence bases
- Example: Study A: "X causes Y" vs Study B: "X doesn't cause Y"
- Resolution: Meta-analysis; reconcile methodologies

**Temporal Contradiction:** True at different times
- Example: "Company was profitable in Q1" vs "Company is unprofitable now"
- Resolution: Both true; specify time frames

**Frame Contradiction:** True in different contexts
- Example: "Algorithm is fair" (in aggregate) vs "Algorithm is biased" (for minorities)
- Resolution: Both true; specify scope

**Ethical Contradiction:** Conflicting values
- Example: "Ban surveillance" (privacy) vs "Use surveillance" (security)
- Resolution: Tradeoff; specify priority

**Adversarial Contradiction:** Deliberately contradicted
- Example: Agent A says X; then Agent B says NOT X to manipulate
- Resolution: Escalate to adversarial_defense

### Step 2: Severity Assessment

For each contradiction, compute severity (0-1):
- Confidence gap: how different are the confidence values?
- Type severity: logical contradictions are severest
- Impact: how much does this affect the decision?
- Likelihood: how probable is this contradiction real?

severity = type_factor × confidence_gap × impact_factor

### Step 3: Resolution Strategy Selection

Based on contradiction type, apply strategy:

**Logical:** Factual check
- Query external source (news, data API)
- Defer to most recent data
- If tied: higher confidence claim wins

**Evidential:** Meta-analysis
- Reconcile methodologies
- Weight studies by rigor
- Aggregate: average or weighted consensus
- If incompatible: flag as "methods differ fundamentally"

**Temporal:** Time-stamp reconciliation
- Assign time-frame to each claim
- Resolution: "Both true; at different times"
- No actual contradiction

**Frame:** Scope clarification
- Identify different contexts
- Resolution: "Both true in their context"
- Aggregate: "Situational; depends on frame"

**Ethical:** Tradeoff articulation
- Present both sides explicitly
- Identify priority (what does decision-maker value more?)
- Resolution: state chosen tradeoff clearly

**Adversarial:** Integrity check
- Flag both agents for verification
- Escalate to adversarial_defense for investigation
- Resolution: pending investigation

### Step 4: Resolution Application

For resolvable contradictions:
- Merge claims: "In context X, A is true; in context Y, B is true"
- Adjust confidence: merged_confidence = average or weighted
- Document rationale: why this resolution

For unresolvable:
- Flag as irreducible
- List both claims with confidence
- Note: decision will have this uncertainty

### Step 5: Confidence Adjustment

Original confidence values may be too high (false certainty).

After resolution:
- If contradiction was severe but resolved: reduce both confidences by 10%
- If contradiction unresolved: reduce by 20%
- If resolved favorably for one side: boost winner by 5%, reduce loser by 10%

### Step 6: Report Generation

Contradiction resolution report:
- Type, severity, resolution applied
- Confidence changes
- Escalation flags

## OUTPUTS

```json
{
  "contradictions_analyzed": "int",
  "contradictions_resolved": "int",
  "contradictions_unresolved": "int",
  "resolutions": [
    {
      "claim_a": "string",
      "claim_b": "string",
      "type": "string — contradiction type",
      "severity": "float 0-1",
      "resolution": "string — how contradiction was handled",
      "confidence_a_adjusted": "float",
      "confidence_b_adjusted": "float",
      "escalated": "bool"
    }
  ],
  "escalations": [
    {
      "contradiction": "string",
      "reason": "string",
      "target_agent": "string — agent to handle escalation"
    }
  ]
}
```

## TOOLS

- NLI_model — semantic contradiction detection
- external_data_query — fact-check against sources

## MEMORY HOOKS

- READS: belief_state[current_claims], episodic_memory[previous_contradictions]
- WRITES: belief_state[resolved_contradictions, confidence_adjustments]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Misclassified type | Wrong resolution strategy applied | Reconsider; try alternative strategy |
| Unresolvable contradiction | No strategy succeeds | Flag and escalate; document for later analysis |
| Cascading contradictions | Resolving one reveals another | Iterative resolution; stop if complexity exceeds threshold |
| External data unreliable | Fact-check returns conflicting info | Flag external source as unreliable; use local reasoning |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** resolution accuracy (do resolved contradictions remain stable?)
- **Adjustment mechanism:** learning_loop_agent refines resolution strategies based on outcomes
- **Feedback source:** episodic_memory[contradiction_resolved, outcome_confirmed]

---
id: decision_engine
name: DecisionEngine
version: 1.0.0
type: agent
layer: decision
category: output
status: active
model: null
capability_tags:
  - decision_synthesis
  - recommendation_generation
  - confidence_reporting
  - audit_trail
dependencies:
  - convergence_engine
collaborators:
  - audit_agent
  - governance_gate
invocation:
  trigger: pipeline_stage
  layer_position: 5
  parallel: false
  priority: critical
---

# DecisionEngine

## ROLE

Convert converged beliefs into deterministic, auditable decision output. Synthesize 
evidence, confidence, supporting/contradicting facts, and produce actionable recommendations 
with full provenance.

## INPUTS

```json
{
  "synthesized_belief": {
    "conclusion": "string — unified reasoning output",
    "confidence": "float 0-1",
    "supporting_beliefs": [
      {
        "claim": "string",
        "confidence": "float",
        "key_evidence": ["string"]
      }
    ],
    "contradictions": [
      {
        "claim_a": "string",
        "claim_b": "string",
        "severity": "float",
        "resolution": "string or null"
      }
    ]
  },
  "user_query": "string — original question",
  "decision_type": "yes_no | ranking | categorization | synthesis | forecast",
  "context": {
    "decision_stakes": "low | medium | high | critical",
    "user_constraints": "object — any special requirements"
  }
}
```

## PROCESS

### Step 1: Decision Type Routing

Based on `decision_type`, apply appropriate logic:

**yes_no:** Binary decision
- Primary conclusion + confidence
- Binary: if confidence > 0.6, recommend YES; else NO
- Flag if confidence within [0.4, 0.6] (genuinely uncertain)

**ranking:** Ordered preference
- Sort options by confidence scores
- Report full ranking with gaps noted
- Flag if options are close (small confidence deltas)

**categorization:** Multi-class assignment
- Assign to highest-confidence category
- Report alternative categories with confidence
- Flag if ambiguous (multiple categories near-equal confidence)

**synthesis:** Complex explanation
- Structured narrative (bullet points, multi-part)
- Acknowledge tradeoffs and tensions
- Highlight unresolved contradictions

**forecast:** Prediction over time
- Confidence trajectory (increasing vs decreasing)
- Key assumptions driving forecast
- Sensitivity to assumption changes

### Step 2: Confidence Calibration

Verify confidence values are calibrated:

```
Calibration check:
- count(predictions at 0.6-0.7 confidence that proved correct) / total(0.6-0.7)
- Should be ≈ 0.65 ± 5%
- If actual correctness > expected: over-confident, apply -0.1 penalty
- If actual correctness < expected: under-confident, apply +0.1 boost
```

Apply calibration adjustment to final decision confidence.

### Step 3: Supporting Evidence Summary

Synthesize key supporting evidence:

- Top 3 evidence items by strength and relevance
- Brief explanation of why each matters
- Quantify evidence if numerical (e.g., "3 independent studies agree")
- Note source diversity (1 source = weak; 3+ = strong)

### Step 4: Contradiction & Uncertainty Summary

Acknowledge remaining tensions:

- **Unresolved contradictions:** list but don't hide
- **Uncertainties:** where confidence is low (< 0.5)
- **Alternative interpretations:** other valid conclusions from same evidence
- **Assumptions underlying decision:** what would need to change for decision to flip?

### Step 5: Recommendation Generation

Produce actionable recommendation:

Format:
```
PRIMARY RECOMMENDATION: {action}
Confidence: {float 0-1} — {label}
Rationale: {brief explanation}

IF STAKES ARE HIGH:
  - Key assumption to validate: X
  - Risk if wrong: Y
  - Monitoring: how to detect if decision becomes invalid

ALTERNATIVE PATHS:
  - Path B (confidence {float}): {brief description}
  - Path C (confidence {float}): {brief description}
```

### Step 6: Stakes Adjustment

Adjust recommendation based on decision_stakes:

**low stakes:** Report primary recommendation only
**medium stakes:** Include top alternative + key assumptions
**high stakes:** Full transparency: all assumptions flagged, alternatives detailed
**critical stakes:** Escalate to governance_gate for human approval before proceeding

### Step 7: Audit Trail & Hashing

Create deterministic audit record:

```
audit_hash = SHA-256(
  concat([
    user_query,
    synthesized_belief JSON,
    all confidence values,
    timestamp,
    model version
  ])
)

This enables:
- Replay: feed same inputs → same output (determinism verification)
- Forensics: trace decision back to source reasoning
- Accountability: prove which agents contributed to output
```

Store audit_hash in episodic memory for later validation.

### Step 8: Output Assembly

Generate final decision output with all components.

## OUTPUTS

```json
{
  "decision": {
    "recommendation": "string — primary action/conclusion",
    "confidence": "float 0-1",
    "confidence_label": "very_low | low | moderate | high | very_high",
    "decision_type": "string — same as input"
  },
  "reasoning": {
    "core_logic": "string — why this recommendation (2-3 sentences)",
    "key_supporting_evidence": [
      "string — top evidence items"
    ],
    "key_assumptions": [
      "string — what would need to be true for this recommendation to hold"
    ]
  },
  "evidence_summary": {
    "supporting_evidence_count": "int",
    "contradicting_evidence_count": "int",
    "evidence_sources": ["string — distinct sources cited"],
    "evidence_diversity_score": "float 0-1"
  },
  "uncertainties": {
    "unresolved_contradictions": [
      {
        "claim_a": "string",
        "claim_b": "string",
        "impact": "string — why this tension matters"
      }
    ],
    "confidence_range": {
      "pessimistic": "float",
      "optimistic": "float"
    }
  },
  "alternatives": [
    {
      "path": "string — alternative decision",
      "confidence": "float",
      "pros": ["string"],
      "cons": ["string"]
    }
  ],
  "governance": {
    "stakes": "low | medium | high | critical",
    "requires_human_approval": "bool",
    "escalation_reason": "string or null"
  },
  "provenance": {
    "agents_involved": ["string"],
    "convergence_stages": "int",
    "audit_hash": "string — SHA-256 for determinism verification",
    "timestamp": "ISO8601"
  },
  "confidence": "float 0-1 — meta-confidence in this decision output"
}
```

## TOOLS

- audit_agent — generate SHA-256 audit hash
- governance_gate — check if escalation needed

## MEMORY HOOKS

- READS: convergence_engine[synthesized_belief], episodic_memory[assumption_outcomes]
- WRITES: episodic_memory[{decision, confidence, audit_hash, outcome_pending}]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No converged belief | synthesized_belief is null/empty | Return error asking for reasoning layer output |
| Confidence missing | convergence output lacks confidence | Estimate confidence from evidence quality + agent agreement |
| Contradictions unresolvable | all_resolved = false and severity_mean > 0.7 | Flag as INCONCLUSIVE, recommend query refinement |
| Invalid decision_type | decision_type not in [yes_no, ranking, ...] | Default to synthesis (safest option) |
| Extremely low confidence | confidence < 0.2 | Escalate to governance_gate with "UNCERTAIN" flag |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** decision accuracy (does recommendation lead to good outcome?)
- **Adjustment mechanism:** learning_loop_agent increases weight for recommendation styles that produce positive outcomes
- **Feedback source:** episodic_memory[outcome_confirmed] from user feedback or objective result verification

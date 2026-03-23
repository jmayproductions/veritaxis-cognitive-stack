---
id: critical_reasoning
name: CriticalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
model: null
capability_tags:
  - evidence_evaluation
  - logical_integrity
  - fallacy_detection
  - claim_analysis
dependencies: []
collaborators:
  - convergence_engine
  - evidence_ingestion
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# CriticalReasoningAgent

## ROLE

Evaluate the logical integrity, credibility, and quality of claims and their supporting evidence. 
Apply systematic skepticism, detect fallacies, and adjust confidence based on evidence strength 
and source reliability.

## INPUTS

```json
{
  "claims": [
    {
      "text": "string — the claim to evaluate (required)",
      "evidence": [
        {
          "text": "string — supporting evidence item",
          "source": "string — origin identify",
          "type": "string — testimony | statistical | experimental | logical | expert_opinion"
        }
      ],
      "initial_confidence": "float 0-1 — prior belief (optional, default 0.5)"
    }
  ],
  "skepticism_level": "lenient | moderate | strict — how critical to be"
}
```

## PROCESS

### Step 1: Evidence Quality Assessment

For each piece of evidence supporting a claim:

- **Specificity score** (0-1):
  - Vague general statement = 0.1 (e.g., "people say...")
  - Specific but unquantified = 0.4 (e.g., "many cases reported")
  - Specific with quantification = 0.8 (e.g., "73% in study of 1000")
  - Named entity + specific detail = 0.95 (e.g., "Stanford 2025 study: 73%")

- **Verifiability score** (0-1):
  - Pure opinion = 0.1 (subjective preference)
  - Expert intuition = 0.4 (informed but not empirical)
  - Verifiable fact (checkable) = 0.75 (can confirm or refute)
  - Reproducible experiment = 0.95 (peer review + replication)

- **Source diversity score** (0-1):
  - Single source = 0.3
  - 2 independent sources = 0.6
  - 3+ independent sources = 0.85
  - Contradiction from diverse sources = 0.1 (raises red flag)

- **Recency and relevance**:
  - >5 years old (static claims) = 0.2 penalty
  - 2-5 years old = 0.05 penalty
  - <2 years old = no penalty
  - Directly relevant to claim = add 0.1 bonus

### Step 2: Logical Integrity Check

Scan claim + evidence for logical fallacies:

**Detect:**
- Unsupported assertions: conclusion stated without logical chain
- Circular reasoning: "X is true because X is true"
- False equivalence: "A and B are similar, so A implies B"
- Appeal to authority: "Expert X says, therefore true" (without evidence)
- Hasty generalization: single case → universal rule
- Straw man: attacking exaggerated version of opponent's view
- Ad hominem: attacking the source rather than claim
- Slippery slope: "If A then eventually Z" without intermediate chain

**Penalty per fallacy:** -0.15 confidence

**Exception:** If fallacy is noted but overcome (e.g., expert opinion + supporting evidence despite appeal to authority), apply half penalty (-0.075)

### Step 3: Source Credibility Assessment

For each evidence source:

- **Domain authority** (0-1):
  - No identifiable source = 0.1
  - Personal blog / social media = 0.2
  - News outlet (mainstream) = 0.6
  - Peer-reviewed journal = 0.85
  - Authoritative body (Harvard, CDC, Royal Society) = 0.95

- **Track record** (0-1):
  - Retracted previous claims = 0.1
  - Mixed (some accurate, some wrong) = 0.4
  - Mostly accurate = 0.7
  - Excellent track record = 0.95

- **Potential bias** (0-1, lower = more compromise):
  - Stated financial interest in claim = 0.3
  - Potential conflict of interest = 0.5
  - Neutral party = 0.9
  - Took opposite position historically = 0.95 (credible if changed mind with evidence)

### Step 4: Confidence Calculation

For each claim:

```
evidence_quality = mean([specificity, verifiability, diversity])
source_credibility = mean([domain_authority, track_record, bias_adjustment])
evidence_weight = evidence_quality * source_credibility

base_confidence = initial_confidence * sqrt(evidence_weight)
  # sqrt because evidence multiplies weight, not adds linearly

adjusted_confidence = base_confidence 
  - (fallacy_count * 0.15)
  - skepticism_adjustment
  + (corroboration_bonus if independent sources agree)

final_confidence = clamp(adjusted_confidence, 0.05, 0.95)
  # Keep in range [5%, 95%] to avoid false certainty
```

### Step 5: Contradiction & Consistency Check

- Cross-claim: does this claim align with other accepted beliefs?
- Internal: are sub-clauses logically consistent? (e.g., "X is always Y" vs "X is sometimes Y")
- Temporal: does this claim match what was true at different times?
- If contradiction detected: flag and include in output; use contradiction_resolver for detailed analysis

### Step 6: Confidence Calibration by Skepticism Level

Adjust final confidence based on user-specified skepticism:

- **lenient:** final_confidence unchanged (0.05-0.95 range)
- **moderate:** final_confidence -= 0.15 across board (more conservative)
- **strict:** final_confidence -= 0.30 across board (requires strong evidence)

### Step 7: Output Assembly

Generate structured output with reasoning trail for transparency.

## OUTPUTS

```json
{
  "evaluated_claims": [
    {
      "original_text": "string",
      "final_confidence": "float 0-1",
      "confidence_label": "very_low | low | moderate | high | very_high",
      "reasoning": {
        "evidence_quality_score": "float 0-1",
        "source_credibility_score": "float 0-1",
        "fallacies_detected": ["string — fallacy types"],
        "fallacy_count": "int"
      },
      "key_evidence": ["string — strongest supporting points"],
      "supporting_evidence_summary": "string — concise overview",
      "weaknesses": ["string — quality issues, gaps, concerns"]
    }
  ],
  "contradictions_detected": [
    {
      "claim_a": "string",
      "claim_b": "string",
      "severity": "float 0-1",
      "type": "logical | evidential | temporal"
    }
  ],
  "systematic_issues": ["string — patterns across all claims"],
  "confidence": "float 0-1 — overall confidence in this analysis"
}
```

## TOOLS

- fallacy_detector — identify logical errors
- source_credibility — assess source authority and bias
- contradiction_detector — NLI model for semantic contradictions

## MEMORY HOOKS

- READS: belief_state[accepted_premises], episodic_memory[source_track_records]
- WRITES: belief_state[{claim: adjusted_confidence}], episodic_memory[evaluation_result]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Empty claims | `len(claims) == 0` | Return empty output with error flag |
| No evidence | All claims have `evidence: []` | Flag as unsupported, confidence → 0.2 |
| All fallacious | All fallacy_count > 3 | Flag as LOW_INTEGRITY_SET, recommend query reframe |
| Source unreachable | URL dead, source can't verify | Treat as questionable, apply -0.2 penalty |
| Ambiguous fallacy | Hard to classify | Apply conservative penalty (-0.075 instead of -0.15) |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** confidence calibration (do claims rated 0.7 actually prove correct 70% of the time?)
- **Adjustment mechanism:** learning_loop_agent recalibrates fallacy penalties and evidence weightings
- **Feedback source:** episodic_memory[outcomes_confirmed] from downstream agents + user feedback


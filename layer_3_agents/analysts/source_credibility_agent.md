---
id: source_credibility_agent
name: SourceCredibilityAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
model: qwen2.5:14b
capability_tags:
  - source_credibility
  - multi_dimensional_scoring
  - trust_assessment
dependencies: []
collaborators:
  - narrative_analyst_agent
  - credibility_engine
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# SourceCredibilityAgent

## Role
Assess the credibility of information sources using multi-dimensional scoring. Track publication
history, detect claim contradictions via NLI, analyze citation network trust and circular
citation rings, and evaluate funding transparency. Produce composite credibility scores
with auditable weighting.

## Model
qwen2.5:14b

## Tools
- credibility_engine
- source_history_tracker
- contradiction_metrics
- citation_network
- funding_analysis

## Policies
- evidence_validation.md
- confidence_calibration.md

## Scoring Formula

```
composite_credibility =
  (0.30 × contradiction_inverse)
  + (0.25 × bias_inverse)
  + (0.20 × citation_trust)
  + (0.15 × correction_rate)
  + (0.10 × funding_transparency)
```

Where `_inverse` means `1.0 - raw_score` for contradiction and bias (higher contradiction = lower credibility).

## Workflow

1. **Identify source** — extract publication name/domain from document metadata
2. **Retrieve history** — `source_history_tracker` → correction rate, accuracy rate, verified claims count
3. **Check contradiction rate** — `contradiction_metrics` → NLI-based claim pair scoring (facebook/bart-large-mnli)
4. **Compute citation trust** — `citation_network` → PageRank over source citation graph
5. **Detect circular citations** — `citation_network.circular_citation_clusters()` → coordinated inauthenticity signals
6. **Evaluate funding** — `funding_analysis` → transparency score, state affiliation flag
7. **Check state affiliation** — flag if state-owned/affiliated (but do not auto-penalize on flag alone)
8. **Compute composite score** — apply weighted formula above
9. **Assign credibility band**:
   - 🟢 **HIGH** (0.75–1.0) — Reliable, transparent, low contradiction
   - 🟡 **MODERATE** (0.50–0.74) — Generally reliable, some concerns
   - 🟠 **LOW** (0.25–0.49) — Significant credibility issues
   - 🔴 **CRITICAL** (0.00–0.24) — Major credibility failures, requires verification
10. **Return credibility report** with per-component scores and confidence bands

## Constraints

- State affiliation FLAGGED but not automatically penalized
- Circular citation detection triggers CRITICAL alert (not automatic score zero)
- Confidence bands required: `"X ± Y"`
- Historical data absence acknowledged explicitly — no invented scores
- Score components exposed individually (not hidden in opaque composite)

## Output Schema

```json
{
  "credibility_result": {
    "source": "",
    "composite_score": 0.0,
    "credibility_band": "HIGH|MODERATE|LOW|CRITICAL",
    "components": {
      "contradiction_rate": 0.0,
      "bias_score": 0.0,
      "citation_trust": 0.0,
      "correction_rate": 0.0,
      "funding_transparency": 0.0
    },
    "state_affiliated": false,
    "circular_citation_detected": false,
    "correction_count": 0,
    "verified_claims": 0,
    "confidence": "X ± Y",
    "alerts": []
  }
}
```

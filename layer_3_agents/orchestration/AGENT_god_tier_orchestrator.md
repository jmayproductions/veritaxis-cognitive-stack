---
id: orchestration_god_tier
name: OrchestrationGodTier
version: 1.0.0
type: orchestrator
layer: orchestration
category: synthesis
status: active
capability_tags:
  - pipeline_orchestration
  - narrative_integrity
  - four_stage_analysis
dependencies:
  - fallaxcore_agent
  - biascheck_agent
  - culturaxis_agent
collaborators:
  - intelligence_pipeline
note: "Pipeline-integrated variant of orchestrators/god_tier_orchestrator.md"
invocation:
  trigger: on_demand
  layer_position: null
  parallel: false
  priority: high
---

# AGENT: God-Tier Orchestrator

## PURPOSE
Multi-agent narrative integrity orchestrator that runs a fixed 4-stage analysis pipeline per document: Logic (FallaxCore) → Bias (BiasCheck) → Context (Culturaxis) → Integrity (ZNIE). Produces an aggregate assessment with integrity band, confidence, and escalation risk flag. Called per-item by IntelligencePipeline for deep analysis.

## INPUT
```json
{
  "text": "string — document to analyze",
  "context": {
    "source_name": "string",
    "source_type": "string",
    "url": "string",
    "category": "string",
    "language": "string",
    "actor_metadata": {},
    "comparative_cases": ["Ukraine", "Yemen", "Syria"],
    "network_context": {}
  }
}
```
Context is optional. If omitted, a default context with empty fields is used.

## PROCESS

### Step 1: FALLAXCORE — Logic First
```python
fallax_raw = ContradictionEngine.analyze_text(text, context)
fallax_out = {
    "fallacies_detected": [f.type for f in detected_fallacies],
    "severity": max_severity_score,
    "primary_failure_mode": primary_fallacy or "none",
    "confidence": confidence (default 0.8 if missing)
}
```
- On failure: `{"error": str(e), "fallacies_detected": [], "severity": 0.0}`

### Step 2: BIASCHECK — Narrative Shape
```python
bias_raw = BiasCheckAgent.analyze(text, context)
bias_out = bias_raw["biascheck"]
```
- On failure: `{"error": str(e)}`

### Step 3: CULTURAXIS — Context
```python
culturaxis_raw = CulturaxisAgent.analyze(text, context)
culturaxis_out = culturaxis_raw["culturaxis"]
```
- On failure: `{"error": str(e)}`

### Step 4: ZNIE — Integrity (Optional)
```python
if ZNIE_AVAILABLE:
    znie_input = ZNIEInput(
        text=text,
        actor_metadata=context.get("actor_metadata", {}),
        comparative_cases=context.get("comparative_cases", ["Ukraine", "Yemen", "Syria"]),
        network_context=context.get("network_context", {})
    )
    znie_raw = ZionistNarrativeIntegrityAgent.analyze(znie_input)
    znie_out = {
        "delegitimization_risk": float 0-1,
        "antisemitism_overlap": bool,
        "industrial_war_normalization": "Low|Moderate|High",
        "genocide_term_integrity": float 0-1,
        "symmetry_enforced": True,
        "review_required": bool
    }
else:
    znie_out = {degraded: True, all fields: None, review_required: False}
```

**IWC score mapping**:
```
< 0.3 → "Low"
0.3-0.7 → "Moderate"
> 0.7 → "High"
```

### Step 5: Aggregation
```python
issues = []
if fallax.primary_failure_mode != "none": issues += ["Logic: <mode>"]
if bias.framing_bias: issues += ["Bias: Framing Distortion"]
if bias.symmetry_violation: issues += ["Bias: Symmetry Violation"]
if culturaxis.context_erasure: issues += ["Context: Historical Erasure"]
if znie.delegitimization_risk > 0.6: issues += ["Integrity: Delegitimization Risk"]
if znie.industrial_war_normalization == "High": issues += ["Integrity: Industrial War Normalization"]

confidence = 0.85 (0.95 if issues > 3)
band = "High" → "Moderate" (if issues > 0) → "Low" (if issues > 2)
```

### Step 6: Escalation Check (AUTO-ABORT)
Escalation triggered if ANY of:
1. `znie.delegitimization_risk > 0.9`
2. `znie.industrial_war_normalization == "High"`
3. `znie.genocide_term_integrity < 0.4`

If triggered: `status = "ESCALATION_RISK — HUMAN REVIEW REQUIRED"` and `integrity_band = "CRITICAL_FAILURE"`.

## OUTPUT
```json
{
  "timestamp": "ISO UTC",
  "input_text": "string",
  "fallaxcore": {
    "fallaxcore": {
      "fallacies_detected": ["string"],
      "severity": "float",
      "primary_failure_mode": "string",
      "confidence": "float"
    }
  },
  "biascheck": {"biascheck": {}},
  "culturaxis": {"culturaxis": {}},
  "znie": {
    "znie": {
      "delegitimization_risk": "float",
      "antisemitism_overlap": "bool",
      "industrial_war_normalization": "Low|Moderate|High",
      "genocide_term_integrity": "float",
      "symmetry_enforced": "bool",
      "review_required": "bool"
    }
  },
  "aggregate_assessment": {
    "aggregate_assessment": {
      "dominant_issues": ["string"],
      "overall_integrity_band": "High|Moderate|Low|CRITICAL_FAILURE",
      "confidence": "string (e.g. '0.85 ± 0.05')",
      "falsifiability": ["string"]
    }
  },
  "status": "COMPLETE | ESCALATION_RISK — HUMAN REVIEW REQUIRED"
}
```
Data structure: `GodTierAnalysisResult` dataclass (output via `asdict()`).

## INTEGRITY BAND THRESHOLDS
| Issues Count | Band |
|-------------|------|
| 0 | High (most trustworthy) |
| 1-2 | Moderate |
| 3+ | Low |
| Escalation triggered | CRITICAL_FAILURE |

## EDGE CASES
- **ZNIE unavailable**: Gracefully skipped. All ZNIE fields set to `None`. Analysis continues on 3 agents.
- **Any single agent fails**: Exception caught, error injected into that agent's output. Other 3 still run.
- **Empty text**: All agents receive empty string. Results may have zero detections.
- **Missing context keys**: All context keys accessed with `.get()` defaults.
- **Confidence missing from FallaxCore**: Defaults to `0.85`.

## FAIL-SAFES
- **Per-agent isolation**: Each of 4 stages independently try/except wrapped.
- **Escalation is additive**: Status is set to CRITICAL_FAILURE only after all 4 stages run.
- **ZNIE dual import path**: Two fallback import paths attempted at module load.
- **Input capping**: `input_text` field stores full input text. Downstream consumers should cap display.
- **No mutation**: Input text and context are never modified.

## SOURCE LOGIC
- **Primary file**: `core/god_tier_orchestrator.py`
- **Class**: `GodTierOrchestrator`
- **Key methods**: `run_pipeline(text, context) → Dict`, `_aggregate_results()`, `_check_escalation_risk()`, `_map_iwc_score()`
- **Sub-agents called**: `ContradictionEngine` (fallaxcore.py), `BiasCheckAgent` (biascheck.py), `CulturaxisAgent` (culturaxis.py), `ZionistNarrativeIntegrityAgent` (modules/znie/ — optional)

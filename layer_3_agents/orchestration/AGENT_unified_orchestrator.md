---
id: unified_orchestrator
name: UnifiedOrchestrator
version: 1.0.0
type: orchestrator
layer: orchestration
category: routing
status: active
capability_tags:
  - unified_orchestration
  - multi_module_routing
  - single_endpoint
dependencies: []
collaborators:
  - intelligence_pipeline
  - planner_agent
  - tool_registry
invocation:
  trigger: on_demand
  layer_position: null
  parallel: false
  priority: high
---

# AGENT: Unified Orchestrator

## PURPOSE
Master orchestrator coordinating all Veritaxis analysis modules into a comprehensive multi-spectrum political/narrative evaluation. Provides a single `analyze()` endpoint that fans out to up to 11 independent analysis modules, collects their results, and synthesizes an overall risk assessment with flags and recommendations.

## INPUT
```json
{
  "target_type": "person | claim | movement | organization",
  "entity_name": "string — subject of analysis",
  "text": "string | null — primary text to analyze",
  "context": {
    "role": "string (optional)",
    "lifecycle_phase": "string (optional)",
    "...": "any additional context"
  },
  "modules": ["string | null — specific module names, or null for all available"],
  "threshold": "float (default 0.6)"
}
```
Data structure: `UnifiedAnalysisRequest` dataclass.

## PROCESS

### Step 1: Module Initialization (constructor)
11 modules loaded via independent try/except blocks:

| Module Key | Source | Class |
|-----------|--------|-------|
| `esa` | `logic.esa_orchestrator` | `ESAOrchestrator` |
| `politigon` | `logic.politigon_orchestrator` | `PolitigonOrchestrator` |
| `nprs` | `logic.nprs_nlp_integration` | `get_nprs_nlp_integrator()` |
| `narrative` | `narrative.overton_drift_engine` + `narrative.power_friction_map` | `OvertonDriftEngine` + `PowerFrictionEngine` |
| `corruption` | `corruption.fusion_corruption_engine` | `CorruptionFusionEngine` |
| `religion` | `religion_logic` | `ReligiousEthicsEngine` |
| `psychology` | `psych_logic` | `PsychologicalBehaviorEngine` |
| `gaslighting` | `veritaxis_gaslight` | `GaslightFusion` |
| `reasoning` | `reasoning` | `ARCOrchestrator` |
| `fingerprint` | `politigon_fingerprint_service` | `get_fingerprint_service()` |
| `feed` | `social_feed_scanner` | `get_feed_scanner()` |

Each module tracked in `available_modules: Dict[str, bool]` and `module_instances: Dict[str, Any]`.

### Step 2: Module Selection
```python
modules_to_run = request.modules if request.modules else list(available_modules.keys())
```
Honors explicit module selection. Defaults to all available.

### Step 3: Sequential Execution
For each module in `modules_to_run`:
```python
if not available_modules.get(module_name):
    result.warnings.append(f"Module '{module_name}' not available")
    continue

try:
    _execute_module(module_name, request, result)
    result.modules_executed.append(module_name)
except Exception:
    result.warnings.append(f"Module '{module_name}' failed")
```

### Step 4: Module-Specific Dispatch

| Module | Method Called | Input |
|--------|-------------|-------|
| `esa` | `analyze_complete(ESADataPackage)` | text + entity_id + context |
| `politigon` | `analyze(PolitigonDataPackage)` | text + entity_id + context |
| `nprs` | `integrated_analysis(text, entity_id)` | text + entity_name |
| `narrative` | `overton.track_statement(Statement)` + `power.map_entity()` | text + entity_name + timestamp |
| `corruption` | `analyze_entity(entity_name, statements, context)` | entity_name + [text] |
| `religion` | `evaluate_theology(text, entity_name)` | text + entity_name |
| `psychology` | `analyze_behavior(text, entity_name)` | text + entity_name |
| `gaslighting` | `evaluate({text_id, features, metadata})` | features built from other module results |
| `reasoning` | `evaluate_claim(claim, evidence, entity_id)` | text + [] + entity_name |
| `fingerprint` | `get_fingerprint(FingerprintRequest)` | entity_name + role + axes |
| `feed` | `scan_posts([SocialPost])` + `get_claim_history()` | text + entity_name |

### Step 5: Gaslighting Feature Building
Cross-module feature extraction for gaslighting detection:
```python
features = {
    "factuality_score": esa_analysis.overall_score (default 0.5),
    "propaganda_score": politigon_analysis.propaganda_score (default 0.0),
    "contradiction_score": nprs_analysis.contradictions count * 0.2 (default 0.0),
    "emotional_similarity": psychological_analysis.manipulation_score (default 0.0),
    "deflection_score": 0.0,
    "fallacy_count": 0,
    "ad_hominem_detected": False,
    "whataboutism_detected": False
}
```

### Step 6: Synthesis (_synthesize_results)

**Score Collection**:
- ESA `overall_score` → append to scores
- Politigon `consistency_score` → append to scores
- Overall = mean(scores) (if any scores available)

**Flag Generation**:
| Condition | Flag |
|-----------|------|
| ESA score < 0.3 | "Low ESA score - ethical concerns" |
| Politigon consistency < 0.4 | "Low political consistency" |
| Corruption CEI > 2.5 | "High corruption indicators" |
| Gaslighting index > 0.6 | "Gaslighting patterns detected" |
| Religion exploitation > 0.7 | "Faith exploitation detected" |

**Risk Classification**:
```
if overall_score < 0.3 OR flags >= 3: risk = "high"
elif overall_score < 0.5 OR flags >= 2: risk = "moderate"
elif overall_score < 0.7 OR flags >= 1: risk = "low"
else: risk = "minimal"
```

## OUTPUT
```json
{
  "entity_name": "string",
  "target_type": "string",
  "timestamp": "ISO datetime",
  "esa_analysis": {},
  "politigon_analysis": {},
  "nprs_analysis": {},
  "narrative_analysis": {
    "overton_drift": {},
    "power_friction": {}
  },
  "corruption_analysis": {},
  "religious_analysis": {},
  "psychological_analysis": {},
  "gaslighting_analysis": {},
  "reasoning_analysis": {},
  "fingerprint_analysis": {},
  "feed_analysis": {
    "total_claims": "int",
    "claims": [{"content": "string", "timestamp": "ISO datetime"}]
  },
  "overall_score": "float 0-1",
  "risk_level": "minimal | low | moderate | high",
  "flags": ["string"],
  "recommendations": ["string"],
  "modules_executed": ["string"],
  "execution_time_ms": "float",
  "warnings": ["string"]
}
```
Data structure: `UnifiedAnalysisResult` dataclass.

## EDGE CASES
- **No modules available**: Returns empty result with all analysis fields null, `risk_level: "unknown"`.
- **Module fails at runtime**: Caught per-module. Warning appended. Other modules continue.
- **No text provided**: Text-dependent modules (ESA, politigon, nprs, narrative, religion, psychology, gaslighting, reasoning) skip. Non-text modules (corruption, fingerprint, feed) may still run.
- **Module import fails**: Logged at init. `available_modules[name] = False`. Never attempted.
- **Feed analysis with no prior claims**: Returns `total_claims: 0`, empty claims list.
- **Gaslighting without upstream modules**: Uses all-default features (factuality 0.5, everything else 0).

## FAIL-SAFES
- **Per-module isolation**: Every module init and execution is independently try/except wrapped.
- **No cascading failures**: One module crash does not prevent others from executing.
- **Synthesis defaults**: Missing scores don't affect average. Missing flags don't inflate risk.
- **Object/dict normalization**: All module results converted via `.__dict__` if not already dicts.
- **Execution timer**: Precise ms-level timing for performance monitoring.
- **Introspection**: `get_available_modules()` exposes which modules loaded successfully.

## SOURCE LOGIC
- **Primary file**: `core/unified_orchestrator.py`
- **Class**: `UnifiedOrchestrator`
- **Data structures**: `UnifiedAnalysisRequest`, `UnifiedAnalysisResult` (dataclasses)
- **Key methods**: `analyze(request) → UnifiedAnalysisResult`, `_execute_module()`, `_build_gaslighting_features()`, `_synthesize_results()`, `get_available_modules()`
- **Module count**: 11 (ESA, Politigon, NPRS, Narrative, Corruption, Religion, Psychology, Gaslighting, Reasoning, Fingerprint, Feed)

---
id: geopolitical_impact_scorer
name: GeopoliticalImpactScorer
version: 1.0.0
type: agent
layer: scoring
category: analysis
status: active
capability_tags:
  - geopolitical_scoring
  - conflict_impact
  - infowar_scoring
  - influence_scoring
dependencies: []
collaborators:
  - geopolitics_analyst_agent
  - conflict_signal_agent
  - influence_mapper_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Geopolitical Impact Scorer

## PURPOSE
Produces composite geopolitical impact assessments for narratives and events. Combines conflict signal detection, information warfare pattern matching, regional influence mapping, and coordination probability estimation into a single impact score (0-1) with escalation index.

## INPUT
```json
{
  "narrative_label": "string — narrative or event description",
  "texts": ["string — up to 10 source texts (max 5000 chars combined)"],
  "actors": ["string — involved actors (optional)"],
  "regions": ["string — affected regions (optional, auto-inferred if missing)"]
}
```

Event shortcut:
```json
{
  "event_description": "string",
  "actors": ["string"],
  "location": "string"
}
```

## PROCESS

### Step 1: Text Preparation
- Join first 10 texts.
- Truncate to 5000 chars.

### Step 2: Conflict Signal Analysis
- Delegate to `ConflictSignalDetector.analyse_text(text, region, actors)`.
- Returns list of conflict signals with `signal_type`, `intensity`, `description`.

### Step 3: Escalation Index
- Query `ConflictSignalDetector.get_escalation_index(region)`.
- Returns float -1 to +1 (negative = de-escalation, positive = escalation).

### Step 4: Info-War Pattern Detection
- Query `InfoWarPatternMatcher.get_all_patterns()`.
- Returns recent detected patterns with `pattern_type`, `confidence`, `description`.
- Uses last 5 patterns for assessment.

### Step 5: Region Inference (if not provided)
Keyword → Region mapping:
```
ukraine, russia     → Eastern Europe
baltic, estonia, latvia, lithuania → Baltic states
china, taiwan       → East Asia
iran, syria, iraq, israel → Middle East
africa              → Sub-Saharan Africa
sahel               → Sahel
```
- Match keywords in combined text (case-insensitive).
- Deduplicate regions.
- Default: `["Unknown"]` if no matches.

### Step 6: Coordination Probability Estimation
```
if actors >= 3 AND conflict_signals >= 2:
    prob = min(0.3 + 0.1 * len(actors), 0.9)
else:
    prob = 0.1
```
- Threshold: ≥3 actors and ≥2 signals suggests coordination.
- Each additional actor adds 0.1 probability.
- Capped at 0.9.

### Step 7: Impact Score Calculation
```
signal_factor = min(len(signals) * 0.15, 0.4)
esc_factor = abs(escalation_index) * 0.3
coord_factor = coordination_prob * 0.2
spread_factor = min(region_count * 0.05, 0.1)
impact = min(signal_factor + esc_factor + coord_factor + spread_factor, 1.0)
```

**Weight breakdown**:
| Factor | Max Contribution |
|--------|-----------------|
| Conflict signals (count-based) | 0.40 |
| Escalation index (magnitude) | 0.30 |
| Coordination probability | 0.20 |
| Geographic spread | 0.10 |

### Step 8: Event Assessment Shortcut
- `assess_event(description, actors, location)`:
  - Infer region from location string.
  - Delegate to `assess_narrative()` with single text.

## OUTPUT
```json
{
  "subject": "string",
  "impact_score": "float 0-1 (3 decimals)",
  "escalation_index": "float -1 to +1 (3 decimals)",
  "affected_regions": ["string"],
  "coordination_probability": "float 0-1 (3 decimals)",
  "conflict_signals": [
    {
      "type": "string",
      "intensity": "float",
      "description": "string"
    }
  ],
  "infowar_patterns": [
    {
      "type": "string",
      "confidence": "float",
      "description": "string"
    }
  ],
  "timestamp": "datetime UTC",
  "detail": {}
}
```

## EDGE CASES
- **No conflict signals detected**: `signal_factor = 0`. Impact score relies on other factors.
- **No actors provided**: `coordination_probability = 0.1`. Cannot assess coordination without actors.
- **Location not in mapping**: Region = `""`. Spread factor = 0.
- **De-escalation**: Negative escalation index. `abs()` used in impact — de-escalation still produces measurable impact.
- **Single region**: `spread_factor = 0.05`.
- **Very many signals (>3)**: Capped at `signal_factor = 0.40`.

## FAIL-SAFES
- **Anti-hallucination**: Region inference is pure keyword matching. No generative geopolitical analysis.
- **Score cap**: Impact capped at 1.0.
- **Coordination threshold**: Requires both multiple actors AND multiple signals. Resistant to single-actor false positives.
- **Rounding**: All output scores to 3 decimal places.
- **Timestamp**: Always UTC.

## SOURCE LOGIC
- **Primary file**: `core/geopolitics_engine/geopolitical_impact_scorer.py`
- **Class**: `GeopoliticalImpactScorer`
- **Key methods**: `assess_narrative()`, `assess_event()`, `_compute_impact()`, `_estimate_coordination()`, `_infer_regions()`, `_location_to_region()`
- **Sub-components**:
  - `core/geopolitics_engine/conflict_signal_detector.py` — `ConflictSignalDetector`
  - `core/geopolitics_engine/infowar_pattern_matcher.py` — `InfoWarPatternMatcher`
  - `core/geopolitics_engine/regional_influence_mapper.py` — `RegionalInfluenceMapper`
- **Data structure**: `GeopoliticalAssessment` dataclass

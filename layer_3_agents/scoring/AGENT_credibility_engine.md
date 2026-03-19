---
id: credibility_engine
name: CredibilityEngine
version: 1.0.0
type: agent
layer: scoring
category: analysis
status: active
capability_tags:
  - credibility_scoring
  - composite_trust_score
  - pagerank_citation
  - funding_transparency
dependencies: []
collaborators:
  - source_credibility_agent
  - narrative_analyst_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: high
---

# AGENT: Credibility Engine

## PURPOSE
Composite credibility scoring system that aggregates five sub-scores into a single trust score per source. Combines contradiction rate analysis, bias history, citation network trust (PageRank), correction history, and funding transparency into a weighted composite.

## INPUT
```json
{
  "source_name": "string — name of source to score"
}
```

Batch mode:
```json
{
  "source_names": ["string"]
}
```

## PROCESS

### Step 1: Contradiction Rate Inverse (Weight: 0.30)
- Query `ContradictionMetrics.get_contradiction_rate(source_name)`.
  - This returns the fraction of claims by this source that contradicted the broader corpus.
  - Uses NLI model (`facebook/bart-large-mnli`) for pairwise claim comparison.
  - Contradiction detected when `nli_score > 0.5`.
- Compute: `contradiction_inv = 1.0 - min(contradiction_rate, 1.0)`
- Higher = fewer contradictions = better.

### Step 2: Bias History Inverse (Weight: 0.25)
- Query `SourceHistoryTracker.get_profile(source_name)`.
- If profile exists: `bias_inv = profile.accuracy_rate` (0-1, higher = less biased).
  - `accuracy_rate = verified_claims / (verified_claims + false_claims)` or 0.5 if no claims.
- If no profile: `bias_inv = 0.5` (neutral default).

### Step 3: Citation Trust — PageRank (Weight: 0.20)
- Query `CitationNetwork.citation_trust_scores()`.
  - Builds directed graph of source-to-source citations.
  - Computes PageRank with `alpha=0.85`.
  - Normalizes to 0-1 range (max PR score = 1.0).
- `citation_trust = scores.get(source_name, 0.3)` (default 0.3 if not in graph).

### Step 4: Correction History (Weight: 0.15)
- From SourceProfile:
  - `correction_rate = (corrections + retractions) / total_publications`
  - `correction_score = 1.0 - min(correction_rate, 1.0)`
- If no profile: `correction_score = 0.5`.
- Lower correction rate = higher score.

### Step 5: Funding Transparency (Weight: 0.10)
- Query `FundingAnalysis.get_score(source_name)`.
- Scores from transparency level:
  ```
  TRANSPARENT       = 1.0  (e.g., BBC, Reuters, AP)
  PARTIALLY_TRANSPARENT = 0.6  (e.g., CNN)
  UNKNOWN           = 0.3
  OPAQUE            = 0.2
  STATE_FUNDED      = 0.1  (e.g., RT, TASS, Xinhua, Al Jazeera)
  ```
- Also tracks `state_affiliated` boolean.
- Known profiles (hardcoded fallback):
  ```
  RT:            0.1 (state_funded, Russian government)
  BBC:           0.9 (transparent, UK licence fee)
  CNN:           0.6 (partial, Warner Bros. Discovery)
  Al Jazeera:    0.15 (state_funded, Qatar government)
  TASS:          0.1 (state_funded, Russian government)
  Xinhua:        0.1 (state_funded, PRC government)
  Global Times:  0.1 (state_funded, PRC government)
  Reuters:       0.9 (transparent, Thomson Reuters)
  AP:            0.9 (transparent, non-profit cooperative)
  ```
- Extended profiles from `media_ownership` SQLite DB when available (MBFC bias, Ad Fontes reliability).

### Step 6: Composite Score Calculation
```
overall = (0.30 * contradiction_inv)
        + (0.25 * bias_inv)
        + (0.20 * citation_trust)
        + (0.15 * correction_score)
        + (0.10 * funding_score)
```
All sub-scores rounded to 3 decimal places.

### Step 7: Batch & All-Known
- `score_batch(source_names)` scores multiple sources.
- `score_all_known()` scores every source seen in history + funding DB.

## OUTPUT
```json
{
  "source_name": "string",
  "overall_score": "float 0-1 (3 decimal places)",
  "contradiction_rate_inverse": "float 0-1",
  "bias_history_inverse": "float 0-1",
  "citation_trust": "float 0-1",
  "correction_history_score": "float 0-1",
  "funding_transparency": "float 0-1",
  "state_affiliated": "bool",
  "detail": {
    "contradiction_rate": "float",
    "correction_rate": "float",
    "total_publications": "int"
  }
}
```

## EDGE CASES
- **Unknown source (no history)**: Defaults to `bias_inv=0.5`, `correction_score=0.5`, `citation_trust=0.3`. Mid-range trust.
- **Source with zero publications**: `correction_rate = 0.0`, `accuracy_rate = 0.5`.
- **No citations at all**: Empty graph → `citation_trust = 0.3` for all.
- **State-funded but accurate**: Funding score drags down overall despite high accuracy. Working as intended — structural bias.
- **Circular citation networks**: Detected by `CitationNetwork.circular_citation_clusters()` but not directly penalized in scoring (used for separate alerting).

## FAIL-SAFES
- **Anti-hallucination**: All scores computed from data. No LLM judgment.
- **Neutral defaults**: Unknown sources get middle-of-road scores, not extremes.
- **Weight transparency**: Formula is explicit and auditable.
- **Rounding**: 3 decimal places to prevent floating point display issues.
- **Independence**: Each sub-score can run independently if a component is unavailable.

## SOURCE LOGIC
- **Primary file**: `core/credibility_engine/credibility_engine.py`
- **Class**: `CredibilityEngine`
- **Key methods**: `score_source()`, `score_batch()`, `score_all_known()`
- **Sub-components**:
  - `core/credibility_engine/contradiction_metrics.py` — `ContradictionMetrics`
  - `core/credibility_engine/source_history_tracker.py` — `SourceHistoryTracker`
  - `core/credibility_engine/citation_network.py` — `CitationNetwork`
  - `core/credibility_engine/funding_analysis.py` — `FundingAnalysis`
- **Data structures**: `CredibilityScore`, `SourceProfile`, `ContradictionPair`, `Citation`, `FundingProfile`
- **Weight constants**: `W_CONTRADICTION=0.30`, `W_BIAS=0.25`, `W_CITATION=0.20`, `W_CORRECTION=0.15`, `W_FUNDING=0.10`

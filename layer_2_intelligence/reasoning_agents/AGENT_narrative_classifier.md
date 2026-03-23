---
id: narrative_classifier
name: NarrativeClassifier
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - narrative_classification
  - zero_shot_nli
  - escalation_detection
  - propaganda_classification
dependencies: []
collaborators:
  - narrative_tracker
  - reasoning_bias_check
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# AGENT: Narrative Classifier

## PURPOSE
Classifies topic clusters into named narrative frames using zero-shot NLI (Natural Language Inference) with heuristic fallback. Identifies whether content represents escalation, blame attribution, victimhood framing, whataboutism, conspiracy, propaganda, or other geopolitical narrative archetypes.

## INPUT
```json
{
  "representative_texts": ["string — up to 5 representative documents from a topic cluster"],
  "keywords": ["string — topic keywords from clustering"],
  "topic_id": "int — cluster topic ID (default: -1)"
}
```

Batch mode:
```json
{
  "clusters": [
    {
      "representative_docs": ["string"],
      "keywords": ["string"],
      "topic_id": "int"
    }
  ]
}
```

## PROCESS

### Step 1: Text Combination
- Concatenate first 5 representative texts.
- Truncate to 2000 characters max.

### Step 2a: NLI-Based Classification (primary)
Uses `facebook/bart-large-mnli` zero-shot classification model.

**Candidate labels** (12 categories):
```
1. military escalation or threat of war
2. peace negotiation or de-escalation
3. blame attribution against a specific country or leader
4. victimhood or suffering narrative
5. whataboutism or deflection
6. conspiracy theory
7. challenge to political legitimacy
8. historical revisionism
9. economic sanctions or coercion
10. humanitarian crisis
11. state propaganda or disinformation
12. neutral factual reporting
```

Classification:
- Multi-label mode enabled (`multi_label=True`).
- Returns scores for ALL 12 labels.
- Top-scoring label determines `primary_frame`.
- Top score = `confidence`.

Label → NarrativeFrame mapping:
```
"military escalation..."  → ESCALATION
"peace negotiation..."    → DE_ESCALATION
"blame attribution..."    → BLAME_ATTRIBUTION
"victimhood..."           → VICTIMHOOD
"whataboutism..."         → WHATABOUTISM
"conspiracy theory"       → CONSPIRACY
"challenge to political..." → LEGITIMACY_CHALLENGE
"historical revisionism"  → HISTORICAL_REVISIONISM
"economic sanctions..."   → ECONOMIC_COERCION
"humanitarian crisis"     → HUMANITARIAN
"state propaganda..."     → PROPAGANDA
"neutral factual..."      → NEUTRAL_REPORTING
```

### Step 2b: Heuristic Fallback (when NLI unavailable)
Keyword pattern matching against combined text + keywords:

| NarrativeFrame | Trigger Keywords |
|----------------|-----------------|
| ESCALATION | escalat, war, missile, attack, troops, invasion, strike |
| DE_ESCALATION | ceasefire, negotiat, peace, diplomacy, talks, treaty |
| BLAME_ATTRIBUTION | responsible, fault, caused by, blame, accused |
| VICTIMHOOD | victim, suffer, civilian casualt, humanitarian |
| WHATABOUTISM | what about, hypocris, double standard |
| CONSPIRACY | conspir, false flag, cover-up, secret, cabal |
| PROPAGANDA | propaganda, disinform, fake news, state media |

Score per frame = `min(hit_count / total_patterns_for_frame, 1.0)`

Best frame = highest scoring. Confidence = that score.

### Step 3: Output Assembly
Return `NarrativeClassification` with:
- `primary_frame`
- `frame_scores` dict (all frames with scores)
- `confidence`
- `keywords`
- `evidence_snippets` (first 500 chars of combined text)

## OUTPUT
```json
{
  "cluster_topic_id": "int",
  "primary_frame": "escalation | de_escalation | blame_attribution | victimhood | whataboutism | conspiracy | legitimacy_challenge | historical_revisionism | economic_coercion | humanitarian | propaganda | neutral_reporting | unknown",
  "frame_scores": {
    "escalation": 0.85,
    "de_escalation": 0.12,
    "...": "float"
  },
  "confidence": "float — top score",
  "label": "string — full label text from NLI",
  "actors": ["string — empty in current implementation"],
  "keywords": ["string"],
  "evidence_snippets": ["string — max 500 chars"]
}
```

## EDGE CASES
- **No transformers installed**: Falls to heuristic mode. Accuracy reduced but still functional.
- **Empty representative texts**: Combined text is empty; heuristic scores will all be 0; frame = UNKNOWN.
- **All frames score 0.0**: Returns `UNKNOWN` frame with confidence 0.0.
- **Single very short text**: May not contain enough signal for accurate classification.
- **Heuristic ties**: Python's `max()` on dict picks first key in case of equality.

## FAIL-SAFES
- **Anti-hallucination**: NLI model only scores against predefined 12 labels. No free-text generation.
- **Confidence score**: Directly from model output (not inflated).
- **Evidence**: Always includes source text snippets — classification is traceable.
- **Fallback guaranteed**: If NLI model fails to load, heuristic always available.
- **Text cap**: 2000 chars max prevents model overload.

## SOURCE LOGIC
- **Primary file**: `core/narrative_discovery/narrative_classifier.py`
- **Class**: `NarrativeClassifier`
- **Key methods**: `classify_cluster()`, `classify_batch()`, `_classify_nli()`, `_classify_heuristic()`
- **Enum**: `NarrativeFrame` (12 frames + UNKNOWN)
- **Model**: `facebook/bart-large-mnli` (zero-shot classification pipeline, CPU)
- **Candidate labels**: `_ZS_LABELS` list
- **Label mapping**: `_LABEL_TO_FRAME` dict
- **Heuristic patterns**: `_KEYWORD_PATTERNS` dict
- **Data structure**: `NarrativeClassification` dataclass

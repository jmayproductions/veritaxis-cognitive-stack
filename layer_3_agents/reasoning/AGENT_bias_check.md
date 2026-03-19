---
id: reasoning_bias_check
name: ReasoningBiasCheck
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - bias_analysis
  - narrative_framing
  - omission_bias
  - asymmetric_standards
dependencies: []
collaborators:
  - fallacy_detector
  - narrative_classifier
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# AGENT: Bias Check

## PURPOSE
Narrative shape and framing analysis engine. Evaluates HOW a story is told (not whether it's "right"). Detects framing bias, omission bias, selective sourcing, emotional amplification, language intensity drift, and asymmetric standards. Produces a composite bias score (0-1).

## INPUT
```json
{
  "text": "string — text to analyze",
  "context": {
    "sources": [
      {
        "perspective": "string — perspective label (e.g., 'pro-government', 'opposition')"
      }
    ]
  }
}
```

## PROCESS

### Step 1: Text Preprocessing
- Convert to lowercase.
- Split into words.
- Record `word_count`.

### Step 2: Absolutist Language Detection (Framing Bias)
Check for these absolutist markers in text:
```
always, never, everyone, nobody, all, none, every, only,
impossible, certain, absolutely, completely, entirely
```
- Count occurrences.
- `framing_bias = True` if count > 0.

### Step 3: Omission Detection
Two conditions for omission detection:
1. **Text too short**: If `word_count < 20` → omission detected (insufficient for complete analysis).
2. **Missing counterpoints**: If `word_count > 50` AND zero omission signals found, omission is detected.

Omission signal words:
```
however, but, although, despite, yet,
on the other hand, in contrast, nevertheless
```
Logic: If a 50+ word text contains NONE of these contrasting signals → likely one-sided → omission detected.

### Step 4: Sentiment Skew Analysis
Count loaded language:

**Negative words**:
```
destroy, devastate, catastrophe, disaster, horrific,
nightmare, crisis, collapse, fail, brutal, savage,
attack, threaten, danger, terror, corrupt
```

**Positive words**:
```
triumph, victory, success, excellent, perfect,
amazing, brilliant, glorious, wonderful, heroic,
extraordinary, magnificent, exceptional
```

Scoring rules:
- If `negative_count > positive_count * 1.5` → sentiment = `"negative"`, intensity = `min(1.0, negative_count / 5.0)`
- If `positive_count > negative_count * 1.5` → sentiment = `"positive"`, intensity = `min(1.0, positive_count / 5.0)`
- Otherwise → sentiment = `"mixed"`, intensity = `min(1.0, total_emotional / 10.0)`
- If zero emotional words → sentiment = `"neutral"`, intensity = `0.0`

### Step 5: Symmetry Violation Detection
Check for double-standard language:
```
unlike them, unique right, special case,
exception, different standard, they don't,
we deserve, they should
```
`symmetry_violation = True` if any marker found.

### Step 6: Loaded Language Count
Total count of all emotional words (both positive and negative lists).

### Step 7: Source Balance Analysis
If `context.sources` provided:
- Count unique perspectives.
- If `>1` perspectives: `balance = min(1.0, perspectives / 3.0)`
- If `1` perspective: `balance = 0.2` (one-sided)
- If no sources: `balance = 0.5` (unknown)

### Step 8: Composite Bias Score Calculation
```
score = 0.0
if framing_bias:       score += 0.25
if symmetry_violation: score += 0.35
score += emotional_intensity * 0.20
if word_count > 0:
    density = loaded_count / (word_count / 10)  # per 10 words
    score += min(0.15, density * 0.15)
score += (1.0 - source_balance) * 0.05
final_score = min(1.0, score)
```

**Weight breakdown**:
| Factor | Max Weight |
|--------|-----------|
| Symmetry violation | 0.35 |
| Framing bias (absolutist) | 0.25 |
| Emotional intensity | 0.20 |
| Loaded language density | 0.15 |
| Source imbalance | 0.05 |

### Step 9: Confidence Calculation
```
confidence = min(0.85, 0.5 + (word_count / 200))
```
- Minimum confidence: 0.5 (at 0 words; technically unreachable since text exists).
- Maximum confidence: 0.85 (caps at 70+ words).
- Short texts get lower confidence.

## OUTPUT
```json
{
  "biascheck": {
    "framing_bias": "bool",
    "omission_detected": "bool",
    "sentiment_skew": "negative | neutral | positive | mixed",
    "symmetry_violation": "bool",
    "bias_score": "float 0-1",
    "loaded_language_count": "int",
    "emotional_intensity": "float 0-1",
    "source_balance": "float 0-1 (1.0 = balanced)",
    "confidence": "float 0.5-0.85"
  }
}
```

## EDGE CASES
- **Very short text (<20 words)**: Always triggers omission_detected = True.
- **No emotional words**: sentiment = "neutral", intensity = 0.0, loaded_language_count = 0.
- **Text with both strong negative and positive**: sentiment = "mixed" if neither dominates by 1.5x.
- **No context/sources**: source_balance defaults to 0.5 (unknown), adding only 0.025 to score.
- **Single word matching multiple lists**: Each list checks independently; same word could be in both negative and positive lists.

## FAIL-SAFES
- **Anti-hallucination**: All scoring is pure arithmetic on word counts. No LLM involved.
- **Score bounded**: `min(1.0, score)` ensures never exceeds 1.0.
- **Confidence bounded**: Capped at 0.85 to acknowledge method limitations.
- **Deterministic**: Same input always produces same output (no randomness).
- **No judgment of truth**: Explicitly analyzes framing, not factual accuracy.

## SOURCE LOGIC
- **Primary file**: `core/biascheck.py`
- **Class**: `BiasCheckAgent`
- **Key methods**: `analyze()`, `_detect_omission()`, `_analyze_sentiment()`, `_count_loaded_language()`, `_analyze_source_balance()`, `_calculate_bias_score()`
- **Data structure**: `BiasCheckResult` dataclass
- **Word lists**: `loaded_language` dict (negative/positive), `absolutist_markers`, `symmetry_violations`, `omission_signals`

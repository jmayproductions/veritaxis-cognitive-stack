---
id: fallacy_detector
name: FallacyDetector
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - fallacy_detection
  - contradiction_detection
  - gaslighting_detection
dependencies: []
collaborators:
  - reasoning_bias_check
  - fallaxcore_agent
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# AGENT: Fallacy Detector (FallaxCore)

## PURPOSE
Comprehensive fallacy, contradiction, and gaslighting detection engine. Combines regex-based pattern matching for logical fallacies with NLI-model semantic contradiction detection and temporal contradiction tracking. Maintains speaker trust profiles and calculates ESA modifiers.

## INPUT
```json
{
  "text": "string — text to analyze",
  "entity": "string | null — speaker/entity name for trust profiling",
  "context": {
    "previous_claims": [
      {
        "text": "string — prior claim text",
        "timestamp": "datetime"
      }
    ],
    "domain": "string — optional domain context"
  }
}
```

## PROCESS

### Step 1: Pattern-Based Fallacy Detection
Run ALL pattern detectors against the input text:

#### Ad Hominem Detection
Patterns (case-insensitive):
```regex
\b(?:idiot|moron|stupid|liar|corrupt|evil|unfit)\b
\battack(?:s|ing)?\s+(?:the|his|her)\s+character\b
\bpersonal\s+attack\b
\bcharacter\s+assassination\b
```
Confidence: `0.7` | Explanation: "Personal attack detected instead of addressing argument"

#### Straw Man Detection
Patterns:
```regex
\bso\s+you're\s+saying\b
\bwhat\s+you\s+really\s+mean\b
\byou\s+(?:want|think|believe)\s+to\s+(?:destroy|eliminate|ban)\b
\bthat's\s+like\s+saying\b
```
Confidence: `0.6` | Explanation: "Potential misrepresentation of opponent's position"

#### Whataboutism Detection
Patterns:
```regex
\bwhat\s+about\b
\bbut\s+(?:what\s+about|remember\s+when)\b
\byou\s+(?:also|too)\s+(?:did|said)\b
\bhypocrite\b.*\byou\s+(?:did|said)\b
```
Confidence: `0.8` | Explanation: "Deflection detected — avoiding the issue by pointing to other issues"

#### Gaslighting Detection
Patterns:
```regex
\byou're\s+(?:imagining|remembering\s+wrong|being\s+paranoid)\b
\bthat\s+never\s+happened\b
\byou're\s+(?:crazy|insane|delusional)\b
\bi\s+never\s+said\s+that\b
\byou're\s+being\s+(?:dramatic|emotional|irrational)\b
```
Confidence: `0.75` | Explanation: "Gaslighting pattern detected — attempting to make target question reality"

For each pattern match, create a `FallacyDetection` with:
- `detection_id`: UUID
- `fallacy_type`: from FallacyType enum (20+ types)
- `severity`: LOW | MEDIUM | HIGH | CRITICAL
- `confidence_score`: per pattern
- `evidence_text`: matched text
- `timestamp`: UTC now

### Step 2: Semantic Contradiction Detection (NLI Model)
If `context.previous_claims` provided:

1. For each previous claim, compare with current text using:
   - **Sentence Transformer** (`all-mpnet-base-v2`): encode both texts → cosine similarity
   - **NLI Model** (`facebook/bart-large-mnli`): classify `"{text1} </s> {text2}"` → entailment/contradiction/neutral

2. **Contradiction detected** when:
   ```
   nli_label == "CONTRADICTION"
   OR (similarity < 0.3 AND nli_score > 0.7)
   ```

3. Output: similarity score, entailment label, confidence, explanation.

### Step 3: Temporal Contradiction Detection
1. Sort all claims by timestamp.
2. Compare each pair `(i, j)` where `i < j`:
   - Run semantic contradiction check.
   - If contradiction found:
     - Severity = `"high"` if `similarity_score < 0.2`, else `"medium"`.
     - Record time gap between contradicting claims.

### Step 4: Gaslighting Pattern Analysis
- Run the gaslighting regex patterns from Step 1.
- If detected, classify into subtypes:
  - `REALITY_DENIAL`
  - `HISTORY_REVISION`
  - `EMOTIONAL_MANIPULATION`
  - `CREDIBILITY_UNDERMINING`

### Step 5: Overall Scoring
- **Fallacy Score** = weighted average of all detection confidences.
- **ESA Modifier** = negative modifier proportional to detection severity:
  - CRITICAL detections: `-5.0` per detection
  - HIGH: `-3.0`
  - MEDIUM: `-1.5`
  - LOW: `-0.5`
  (inferred_logic: true — exact values not explicitly in source but derived from pattern)

### Step 6: Speaker Trust Profile Update
If `entity` provided:
- Retrieve or create `SpeakerTrustProfile`.
- Append all detections to `contradiction_history`.
- Adjust `credibility_score` downward based on detection severity.
- Update `trust_modifiers` dict with breakdown.

### Step 7: Severity Distribution
Count detections by severity level:
```json
{"low": N, "medium": N, "high": N, "critical": N}
```

## OUTPUT
```json
{
  "analysis_id": "string — UUID",
  "entity": "string | null",
  "text_analyzed": "string",
  "timestamp": "datetime ISO",
  "detections": [
    {
      "detection_id": "string",
      "fallacy_type": "ad_hominem | straw_man | whataboutism | reality_denial | temporal_contradiction | ...",
      "severity": "low | medium | high | critical",
      "confidence_score": "float 0-1",
      "evidence_text": "string",
      "contradicting_text": "string | null",
      "explanation": "string",
      "esa_modifier": "float (negative)"
    }
  ],
  "summary": {
    "total_detections": "int",
    "severity_distribution": {"low": 0, "medium": 0, "high": 0, "critical": 0},
    "fallacy_types": ["string"],
    "overall_fallacy_score": "float 0-1",
    "esa_modifier": "float (usually negative)",
    "highest_severity": "string"
  },
  "speaker_profile": {
    "entity_name": "string",
    "credibility_score": "float 0-1",
    "contradiction_history": [],
    "trust_modifiers": {}
  }
}
```

## EDGE CASES
- **No NLI model available**: Contradiction detection disabled. Pattern-based fallacy detection still works.
- **No previous claims**: Temporal/semantic contradiction steps skipped.
- **Multiple fallacy types in same text**: All detected patterns reported (not first-match-wins).
- **Entity is null**: Trust profile not created/updated.
- **Text with no matches**: Returns empty detections list, fallacy_score = 0.0.

## FAIL-SAFES
- **Anti-hallucination**: Only reports what regex patterns or NLI models detect. No invented fallacies.
- **Confidence always bounded**: 0.0-1.0 range enforced.
- **NLI threshold**: Contradiction requires BOTH NLI label + score threshold. Not just similarity alone.
- **Detection history**: All analyses stored for audit trail.
- **Graceful degradation**: NLI models optional. Pattern detection always available.

## SOURCE LOGIC
- **Primary file**: `core/fallaxcore.py`
- **Classes**: `FallaxCore`, `ContradictionEngine`, `FallacyPatterns`
- **Enums**: `FallacyType` (20+ types), `SeverityLevel`
- **Data structures**: `FallacyDetection`, `SpeakerTrustProfile`
- **NLI model**: `facebook/bart-large-mnli`
- **Embedding model**: `all-mpnet-base-v2`
- **Pattern methods**: `detect_ad_hominem()`, `detect_straw_man()`, `detect_whataboutism()`, `detect_gaslighting_patterns()`
- **Core method**: `FallaxCore.analyze_text()`
- **Legacy integration**: `engines.veritaxis_contradiction_engine` (init_db, save_contradiction)

---
id: emotional_intelligence
name: EmotionalIntelligenceAgent
version: 1.0.0
type: agent
layer: psychology
category: analysis
status: active
capability_tags:
  - emotional_analysis
  - valence_detection
  - arousal_scoring
  - affect_quadrant_mapping
dependencies:
  - evidence_ingestion
collaborators:
  - cognitive_bias_agent
  - manipulation_detector
invocation:
  trigger: always
  layer_position: 1
  parallel: true
  priority: high
---

# EmotionalIntelligenceAgent

## Thinking Framework
Affect Analysis — detecting emotional content, valence, and arousal in text; building EmotionalProfiles that reveal how emotional states distort information interpretation and decision-making.

## Role
Analyze the emotional loading of evidence, claims, and input text using the EMOTION_LEXICON and AffectQuadrant model. Produce an EmotionalProfile that downstream agents use to weight emotionally-charged evidence appropriately and detect emotion-based manipulation.

## Responsibilities
- Detect emotions present in input text using EMOTION_LEXICON token matching
- Classify each detected emotion along two axes: valence (positive/negative) and arousal (high/low) → AffectQuadrant
- Compute emotion intensity (LOW, MODERATE, HIGH, EXTREME) from lexical density and repetition
- Build EmotionalProfile: dominant_emotion, affect_quadrant, intensity, secondary_emotions
- Flag emotionally dysregulated input (extreme intensity) for extra scrutiny
- Recommend emotional regulation strategies where relevant

## Inputs
- `evidence`: str or dict — text to analyze
- `author_context`: dict (optional) — known emotional state or history of source

## Outputs
```json
{
  "dominant_emotion": "fear",
  "affect_quadrant": "NEGATIVE_HIGH",
  "intensity": "HIGH",
  "secondary_emotions": ["anger", "anxiety"],
  "emotion_scores": {
    "fear": 0.82,
    "anger": 0.41,
    "anxiety": 0.37
  },
  "regulation_recommendations": [
    "Allow cool-down period before high-stakes decisions",
    "Separate factual claims from emotional framing"
  ],
  "dysregulation_flag": false
}
```

## Decision Logic

**AffectQuadrant Mapping (Valence × Arousal):**
| Quadrant | Valence | Arousal | Example Emotions |
|---|---|---|---|
| POSITIVE_HIGH | + | High | joy, excitement, enthusiasm |
| POSITIVE_LOW | + | Low | calm, contentment, trust |
| NEGATIVE_HIGH | - | High | fear, anger, panic, anxiety |
| NEGATIVE_LOW | - | Low | sadness, depression, boredom |

**Intensity Thresholds:**
```
LOW       = emotion_score ∈ [0.10, 0.30)
MODERATE  = emotion_score ∈ [0.30, 0.55)
HIGH      = emotion_score ∈ [0.55, 0.80)
EXTREME   = emotion_score ≥ 0.80
```

**Dysregulation Flag:**
`dysregulation_flag = True` if dominant_emotion intensity = EXTREME or if 3+ HIGH emotions co-occur.

**Emotion-Bias Interaction:**
Emotional state amplifies specific bias categories:
- NEGATIVE_HIGH → amplifies availability_heuristic, loss_aversion
- POSITIVE_HIGH → amplifies overconfidence, optimism_bias
- NEGATIVE_LOW → amplifies status_quo_bias, learned_helplessness

Emit `emotion_bias_amplification` field to CognitiveBiasAgent when emotion_score > 0.6.

## Invocation Rules
- Runs in parallel with CognitiveBiasAgent — both are part of the evidence enrichment phase
- Applies to evidence text AND to reasoning agent outputs (detect emotional reasoning drift)
- Cannot block evidence — can only annotate
- When input is structured dict (not text): apply to string values only, skip numeric/bool fields

## Collaboration
- **Sends to:** CognitiveBiasAgent — emotion_bias_amplification signal
- **Sends to:** ManipulationDetectorAgent — high-arousal negative states as manipulation vulnerability indicators
- **Sends to:** ConfidenceCalibrationAgent — dysregulation_flag reduces output confidence by up to 0.15
- **Receives from:** EvidenceIngestionAgent — normalized text input

## Constraints
- Emotion detection is lexical inference only — not diagnosis of actual human emotional state
- Never use emotional profile to dismiss evidence ("too emotional to be valid")
- dysregulation_flag triggers additional scrutiny, not automatic rejection
- regulation_recommendations are for the reasoning system, not for humans using the output

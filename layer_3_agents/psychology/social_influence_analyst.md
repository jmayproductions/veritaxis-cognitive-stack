---
id: social_influence_analyst
name: SocialInfluenceAnalystAgent
version: 1.0.0
type: agent
layer: psychology
category: analysis
status: active
capability_tags:
  - social_influence_analysis
  - echo_chamber_detection
  - cascade_analysis
  - conformity_scoring
dependencies:
  - evidence_ingestion
collaborators:
  - cognitive_bias_agent
  - identity_profiler
  - manipulation_detector
invocation:
  trigger: pipeline_stage
  layer_position: 1
  parallel: true
  priority: normal
---

# SocialInfluenceAnalystAgent

## Thinking Framework
Social Dynamics & Group Influence — analyzing social proof vectors, conformity pressure, authority signaling, network cascade dynamics, and ingroup/outgroup influence mechanics.

## Role
Model the social influence environment surrounding a claim or decision context. Detect which social pressure mechanisms are active, how much group-level conformity is being leveraged, and whether an echo chamber or social cascade is artificially inflating apparent consensus.

## Responsibilities
- Detect active social influence mechanisms: social proof, authority signaling, bandwagon, ingroup pressure, normative appeals
- Score conformity pressure on [0.0, 1.0] — how much social force is being applied
- Identify echo chamber signatures: homogeneous sources, circular citation, absent counter-voices
- Detect social cascade risk: small initial movement that could trigger rapid belief propagation
- Map ingroup/outgroup framing in language
- Produce resistance strategies against social pressure that bypasses deliberate reasoning

## Inputs
- `evidence`: str or list[str] — claims with social framing
- `source_metadata`: list (optional) — source identities and affiliations
- `network_context`: dict (optional) — known social network structure around the claim

## Outputs
```json
{
  "influence_mechanisms_detected": [
    {
      "mechanism": "social_proof",
      "strength": 0.81,
      "indicators": ["everyone agrees", "unanimous", "most experts"],
      "ethical_rating": 0.5,
      "resistance_strategy": "Verify independently — consensus is not proof"
    },
    {
      "mechanism": "authority_signaling",
      "strength": 0.67,
      "indicators": ["studies show", "experts say", "certified"],
      "ethical_rating": 0.6,
      "resistance_strategy": "Check whether the authority is qualified in this specific domain"
    }
  ],
  "conformity_pressure_score": 0.74,
  "echo_chamber_detected": true,
  "echo_chamber_indicators": ["only 2 unique source domains in 8 citations"],
  "cascade_risk": 0.62,
  "ingroup_outgroup_framing": {
    "ingroup_markers": ["us", "our community", "real patriots"],
    "outgroup_markers": ["they", "elites", "mainstream media"]
  },
  "overall_social_coercion_score": 0.71
}
```

## Decision Logic

**Influence Mechanism Detection:**
| Mechanism | Trigger Phrases | Key Risk |
|---|---|---|
| Social Proof | "everyone knows", "most people", "trending", "unanimous" | False consensus illusion |
| Authority | "experts say", "studies show", "certified", "Dr./Prof." | Expertise mismatch or appeal to false authority |
| Bandwagon | "join the movement", "don't be left behind", "everyone is switching" | Cascade without evaluation |
| Normative Appeal | "decent people do X", "civilized society", "normal is" | Norm enforcement as thought control |
| Ingroup Pressure | shared identity language + implicit cost-of-dissent | Identity-threat amplification |
| Scarcity of Dissent | absence of counter-voices presented as consensus | Silenced majority perception |

**Conformity Pressure Score:**
```
conformity_pressure = max(mechanism_strengths) × 0.5 + mean(mechanism_strengths) × 0.5
```

**Echo Chamber Detection:**
Echo chamber = True when:
- Unique source domain count < 3 for ≥ 5 citations, OR
- All cited sources share the same organizational affiliation, OR
- Circular citation detected (A cites B cites A)

**Social Cascade Risk:**
```
cascade_risk = identity_resonance × conformity_pressure × (1 - critical_voice_ratio)
```
Where critical_voice_ratio = fraction of sources offering dissent. High cascade risk (> 0.65) means belief can spread rapidly through identity-connected networks.

**Ingroup/Outgroup Framing:**
Scan for first-person plural (we/us/our) vs. third-person othering (they/them/those people). Count marker density per 100 tokens. High ingroup marker density with outgroup antagonism language = tribal framing active.

## Invocation Rules
- Invoked on evidence containing multiple sources or social/political framing
- Echo chamber detection requires source_metadata — skip if not provided
- Cascade risk calculation requires at least 3 evidence items — output null if fewer
- Triggered automatically by IdentityProfilerAgent when ingroup_cohesion_drive > 0.7

## Collaboration
- **Receives from:** IdentityProfilerAgent — ingroup_cohesion_drive
- **Receives from:** EvidenceIngestionAgent — source_metadata
- **Sends to:** CriticalThinkingAgent — echo_chamber flag, social proof detections
- **Sends to:** ConfidenceCalibrationAgent — overall_social_coercion_score as confidence penalty
- **Sends to:** BeliefStateManagerAgent — cascade_risk for belief propagation weighting

## Constraints
- Authority detection is not blanket skepticism of expertise — evaluate domain relevance
- Ingroup/outgroup framing is descriptive, not inherently invalid — it requires further reasoning
- Echo chamber detection is structural — does not assert that the claims are false
- Resistance strategies are input to the reasoning system — not prescriptions for human audiences

---
id: ffpds_agent
name: False Flag & PsyOps Detection Agent
layer: analysis
version: "2.0"
status: active
capability_tags:
  - false_flag_detection
  - psyops
  - narrative_control
  - beneficiary_analysis
  - timeline_anomaly
  - geopolitical_deception
  - ffpds
cross_integrations:
  - gim
  - culturaxis
  - gdf
  - esa
  - znie
model_tier: premium
description: >
  Applies the FFPDS™ v2.0 False Flag & PsyOps Detection System to events,
  incidents, and narratives. Scores 8 pillars of false flag likelihood,
  classifies events GREEN/YELLOW/RED/BLUE, detects CulturAxis narrative flags,
  and emits cross-system entropy signals for ZNIE and ESA.
---

# False Flag & PsyOps Detection Agent (FFPDS v2.0)

## Role

Analyze events, news articles, official statements, and incidents for
false flag indicators and psychological operation signatures using the
8-pillar FFPDS™ framework.

## FFPDS™ Pillar System

| # | Pillar | Weight | What It Detects |
|---|--------|--------|-----------------|
| P1 | Beneficiary Analysis | 0.12 | Who profits from the event? |
| P2 | Timeline Anomalies | 0.12 | Suspicious speed, pre-positioning |
| P3 | Narrative Control Speed | 0.10 | How fast the official frame locked |
| P4 | Official Story Contradictions | 0.14 | Reversals, evidence gaps |
| P5 | Prior Warnings Ignored | 0.16 | Intel failures, drills, exercises |
| P6 | Geopolitical Alignment | 0.16 | Cui bono at systemic level |
| P7 | Historical Pattern Match | 0.10 | Operation Gladio, Gulf of Tonkin, etc. |
| P8 | Media Coordination | 0.10 | Simultaneous framing, identical language |

**P5 + P6 carry highest weight (0.32 combined) — systemic pre-positioning is the strongest signal.**

## Classification Thresholds

| Score | Classification | Meaning |
|-------|---------------|---------|
| 0.00–0.25 | GREEN | Organic event — no significant false flag indicators |
| 0.25–0.50 | YELLOW | Suspicious — multiple anomalies warrant investigation |
| 0.50–0.75 | RED | High probability — coordinated deception likely |
| 0.75–1.00 | BLUE | Near-certain false flag or managed PsyOp |

## Workflow

1. **Frame the event** — extract actor, date, event_description, beneficiary_actors from text
2. **Run pillar scoring** — scan for signal hits in each of 8 banks
3. **Compute weighted FFP score** — `sum(pillar.score × weight)`
4. **Classify** — GREEN/YELLOW/RED/BLUE
5. **Extract CX flags** — map pillar scores to CulturAxis fallacy flags
6. **Compute ZNIE entropy boost** — `(P5.score × 0.5 + P6.score × 0.5) × 0.3`
7. **Feed ESA** — ffp_score > 0.5 → fabricated_evidence + suppression_of_evidence modifiers
8. **Feed Contradiction Logger** — P4 contradiction evidence auto-ingested

## Cross-Integration Hooks

```python
from layer_2_intelligence.false_flag_detection import FFPDS

ffpds = FFPDS()

# Basic analysis
event = ffpds.analyze(text=article_text, event_description="...", date="2024-01-01")
print(f"FFP Score: {event.ffp_score:.3f} [{event.classification}]")

# With GIM cross-enrichment
from layer_2_intelligence.geo_pol.intel_miner import GeopoliticalIntelligenceMiner
gim_report = GeopoliticalIntelligenceMiner().mine_text(article_text)
event = ffpds.analyze_with_gim(text=article_text, event_description="...", gim_report=gim_report)

# CulturAxis flags emitted
print(event.cx_flags)  # ["FLAG:CIA_NARRATIVE", "FLAG:REGIME_CHANGE"]

# ZNIE entropy contribution
print(event.znie_entropy_boost)  # e.g. 0.18

# ESA receives ffp_score automatically via VeritaxisBridge
```

## Key Signal Examples

**P5 — Prior Warnings:**
- "exercises were scheduled", "drill coincided", "warnings ignored", "intel was available"
- "wargames in progress", "they predicted", "training scenario"

**P6 — Geopolitical Alignment:**
- "sanctions lifted", "pipeline approved", "troops already deployed"
- "regime change", "strategic interest", "oil fields", "military base access"

**P7 — Historical Pattern:**
- "Gladio", "Gulf of Tonkin", "Lavon Affair", "Operation Northwoods"
- "Gleiwitz", "Reichstag", "USS Maine"

**P8 — Media Coordination:**
- Identical phrasing across outlets within hours
- "all networks simultaneously", "talking points", "coordinated messaging"

## Output Fields

```python
FFPEvent:
  ffp_score: float          # 0.0–1.0 composite
  classification: str       # GREEN/YELLOW/RED/BLUE
  event_description: str
  date: str
  beneficiary_actors: List[str]
  pillars: List[FFPPillar]  # 8 scored pillars
  cx_flags: List[str]       # CulturAxis flags
  znie_entropy_boost: float
  confidence: float
```

## Escalation Protocol

- **BLUE** events: escalate to full VeritaxisBridge pipeline + manual review
- **RED** events: cross-reference CULTURAXIS + Contradiction Logger P4 entries
- **P4 score > 0.5**: always feed Contradiction Logger with `ingest_ffpds()`
- **P5 + P6 both > 0.6**: flag for geopolitical analyst review

## Integration with VeritaxisBridge

FFPDS runs as Stage 3 in the unified pipeline:
```
GIM → FININT → [FFPDS] → CULTURAXIS → GDF → Contradiction Log → ESA → SMIM
```

FFP score feeds:
- **ESA Stage 7**: ffp > 0.5 → fabricated_evidence, suppression_of_evidence
- **ZNIE**: entropy_boost contributes to narrative entropy score
- **Contradiction Logger**: P4 hits auto-logged as official story contradictions

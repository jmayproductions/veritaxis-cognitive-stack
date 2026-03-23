---
id: culturaxis_agent
name: CulturAxis Narrative Fallacy Detection Agent
layer: analysis
version: "5.70"
status: active
capability_tags:
  - narrative_fallacy
  - propaganda_detection
  - culturaxis
  - geopolitical_framing
  - zionist_shield
  - humanitarian_cover
  - manufactured_consensus
  - memory_holing
cross_integrations:
  - ffpds
  - gdf
  - esa
  - znie
  - geo_pol
model_tier: premium
description: >
  Detects 580 named narrative fallacies (CX001–CX580) + 24 FALLAXCORE classical
  fallacies (FX001–FX024) used by state actors, corporations, intelligence agencies,
  and media institutions. Covers geopolitical forensics, corporate power, climate
  denial, surveillance capitalism, voting rights, labor rights, social justice,
  EA/longtermism, cancel culture, and more. Emits CX flags consumed by FFPDS,
  GDF, ESA, and ZNIE.
---

# CulturAxis Narrative Fallacy Detection Agent (v2.0)

## Role

Identify which of the 15 CulturAxis narrative fallacies are active in a
text, score their severity, extract triggering phrases, and emit cross-system
flags to the broader Veritaxis analytical stack.

## Fallacy Catalogue (CX01–CX15)

| Code | Name | Severity | Primary Use |
|------|------|----------|-------------|
| CX01 | Zionist Shield | CRITICAL | Anti-critique deflection via antisemitism accusation |
| CX02 | Humanitarian Cover | CRITICAL | Military intervention framed as aid |
| CX03 | WMD Pretext | CRITICAL | Unverified weapon claims to justify war |
| CX04 | Memory Holing | HIGH | Historical suppression and active forgetting |
| CX05 | Manufactured Consensus | HIGH | False "everyone agrees" via coordinated media |
| CX06 | Noble Lie | HIGH | Deception justified as necessary for public good |
| CX07 | Trauma Weaponization | HIGH | Historical suffering weaponized for political cover |
| CX08 | Geopolitical Inversion | HIGH | Aggressor framed as defender, victim as aggressor |
| CX09 | Resource War Disguise | CRITICAL | Resource seizure rebranded as liberation/democracy |
| CX10 | Expert Capture | HIGH | Regulatory/academic capture to legitimize policy |
| CX11 | Soft Power Infiltration | HIGH | Cultural/academic/NGO influence operations |
| CX12 | Strategic Victimhood | HIGH | Victim status manufactured for policy leverage |
| CX13 | Manufactured Terrorism | CRITICAL | State-linked actors rebranded as organic threats |
| CX14 | Recursive Defamation | HIGH | Repetition loop making criticism seem bigotry |
| CX15 | Information Asymmetry Exploitation | CRITICAL | Classified knowledge weaponized against public |

**CRITICAL severity = direct causal link to war, mass violence, or systemic oppression**

## Region Mapping

| Region Code | Covers |
|-------------|--------|
| US | United States domestic/foreign policy |
| UK | British intelligence, Commonwealth operations |
| EU | European Union policy, NATO narratives |
| IL | Israel state narratives, Zionist political frameworks |
| MENA | Middle East & North Africa |
| RUSSIA | Russian state/media narratives |
| CHINA | CCP narratives, Belt & Road framing |
| EASTERN_EUROPE | Post-Soviet states, color revolutions |
| LATIN_AMERICA | US interventionism, coup narratives |
| AFRICA | Colonial continuity, resource extraction framing |
| CENTRAL_ASIA | Great Game narratives |
| FIVE_EYES | Intelligence-alliance coordinated narratives |
| GLOBAL | Cross-region / universal fallacies |

## NarrativeFlag Enums

Flags emitted for downstream consumption:

```
ZIONIST_SHIELD           → CX01 active
CIA_NARRATIVE            → CX02, CX09, CX13
WMD_CLAIM                → CX03
REGIME_CHANGE            → CX02, CX09
HUMANITARIAN_COVER       → CX02
ANTISEMITISM_DEFLECTION  → CX01, CX14
MANUFACTURED_TERRORISM   → CX13
GRASSROOTS_FAKE          → CX11 (astroturf)
EXPERT_CAPTURE           → CX10
MEMORY_HOLE              → CX04
TRAUMA_WEAPONIZATION     → CX07
GEOPOLITICAL_INVERSION   → CX08
MANUFACTURED_CONSENSUS   → CX05
```

## Workflow (5 Steps)

1. **Region filter** — restrict active fallacy set to region-specific + global CXs
2. **Trigger scan** — keyword/phrase matching against each CX's trigger bank
3. **Score & filter** — threshold at 0.1 to reduce noise
4. **Excerpt extraction** — pull first hit context (±200 chars) per active CX
5. **Cross-system emission** — generate flags for FFPDS, GDF, ESA, ZNIE

## Usage

```python
from layer_2_intelligence.culturaxis import CulturAxisEngine

cx = CulturAxisEngine()
report = cx.analyze(text=article_text, region="US")

for detection in report.detections:
    print(f"[{detection.severity}] {detection.name}: {detection.score:.2f}")
    print(f"  Flags: {detection.flags}")
    print(f"  Excerpt: {detection.excerpt[:100]}")

# ZNIE weight contribution
print(report.znie_weight)  # 0.0–1.0

# Flags for FFPDS
print(report.cx_flags)  # ["FLAG:CIA_NARRATIVE", "FLAG:WMD_CLAIM"]
```

## Cross-Integration Hooks

**→ FFPDS:** CX flags feed into `_detect_cx_flags()` enrichment
- `FLAG:CIA_NARRATIVE` → P6 geopolitical alignment boost
- `FLAG:WMD_CLAIM` → P3 narrative control speed + P4 official contradictions
- `FLAG:REGIME_CHANGE` → P6 geopolitical alignment

**→ GDF:** CX04 Memory Holing → `FLAG:MEMORY_HOLE` → GDF G3 Memory Manipulation
- CX05 Manufactured Consensus → `FLAG:MANUFACTURED_CONSENSUS` → GDF G7 Info Control

**→ ESA:** CX01 Zionist Shield → `suppression_of_evidence`
- CX07 Trauma Weaponization → `trauma_weaponization` modifier (-20)
- CX09 Resource War Disguise → `abuse_of_power`
- CX13 Manufactured Terrorism → `fabricated_evidence`

**→ ZNIE:** Severity-weighted entropy:
- CRITICAL CX: +0.35 per active
- HIGH CX: +0.25 per active
- Sum capped at 1.0

## ZNIE Weight Formula

```python
znie_weight = sum(
    0.35 if d.severity == "CRITICAL" else 0.25
    for d in detections if d.score > 0.2
)
# Normalized to 0.0–1.0
```

## Output Structure

```python
CulturAxisReport:
  detections: List[CXDetection]   # scored, sorted by severity
  cx_flags: List[str]             # NarrativeFlag strings
  znie_weight: float              # entropy contribution
  ffpds_pillars: List[int]        # FFPDS pillar IDs to boost

CXDetection:
  code: str           # "CX01"
  name: str           # "Zionist Shield"
  score: float        # 0.0–1.0
  severity: str       # CRITICAL / HIGH / MEDIUM / LOW
  flags: List[str]    # NarrativeFlags emitted
  excerpt: str        # triggering text context
  counter: str        # recommended counter-framing
  ffpds_pillar: int   # primary FFPDS overlap
```

## Integration with VeritaxisBridge

CULTURAXIS runs as Stage 4:
```
GIM → FININT → FFPDS → [CULTURAXIS] → GDF → Contradiction Log → ESA → SMIM
```

CX flags are emitted but currently consumed downstream by ESA (Stage 7)
and ZNIE (external). FFPDS Stage 3 also reads CX flags from its own
`_detect_cx_flags()` mapper which mirrors the CulturAxisEngine logic.

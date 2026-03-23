---
id: gdf_agent
name: Gaslight Detection Framework Agent
layer: analysis
version: "2.0"
status: active
capability_tags:
  - gaslight_detection
  - institutional_manipulation
  - narrative_control
  - memory_manipulation
  - reality_distortion
  - information_suppression
  - gdf
cross_integrations:
  - gim
  - ffpds
  - culturaxis
  - esa
  - znie
  - contradiction_logger
model_tier: standard
description: >
  Applies the 7-pillar Gaslight Detection Framework to identify institutional
  gaslighting — systematic manipulation of public reality through contradictions,
  reality distortion, memory manipulation, projection, victim blaming, emotional
  grooming, and information control. Feeds the Contradiction Logger, ESA, and
  ZNIE entropy.
---

# Gaslight Detection Framework Agent (GDF v2.0)

## Role

Detect and score institutional gaslighting in text produced by governments,
intelligence agencies, media organizations, and public figures. Differentiate
low-level spin from high-confidence active reality manipulation.

## 7-Pillar System

| Pillar | Code | What It Detects |
|--------|------|-----------------|
| G1 — Contradiction Index | contradiction | Old claim vs new claim reversals, walked-back statements |
| G2 — Reality Distortion | distortion | "Alternative facts", baseless claim labeling, debunking |
| G3 — Memory Manipulation | memory | "Move on", "ancient history", "already investigated" |
| G4 — Projection | projection | Accusing opponents of your own actions |
| G5 — Victim Blaming | victim_blaming | "Brought it on themselves", compliance framing |
| G6 — Emotional Grooming | grooming | Fear, dependency, existential threat manufacturing |
| G7 — Information Control | info_control | Deplatforming, shadow banning, fact-check weaponization |

## Gaslight Index Formula

```
Gaslight Index = ((G1 + G3 + G6) / 3 × 10) + (secondary_contribution)
```

**Primary triad: G1 + G3 + G6** — contradiction, memory burial, and fear
manufacturing are the strongest combined signal of active gaslighting.

Secondary pillars (G2, G4, G5, G7) add up to 3 additional points.

## Thresholds

| Index | Tier | Interpretation |
|-------|------|----------------|
| 0.0–3.0 | LOW | Normal institutional communication |
| 3.1–6.0 | MODERATE | Spin, selective framing, limited manipulation |
| 6.1–10.0 | HIGH/ACTIVE | Active gaslighting campaign — institutional deception |

## ESA Modifier Mapping

| Pillar Score | ESA Modifier Emitted |
|-------------|---------------------|
| G1 > 0.3 | `suppression_of_evidence` |
| G2 > 0.3 | `fabricated_evidence` |
| G6 > 0.3 | `community_exploitation` (fear grooming) |
| Index > 6.0 | `abuse_of_power` |

## CulturAxis Flag Mapping

| Pillar Score | CX Flag |
|-------------|---------|
| G3 > 0.4 | `FLAG:MEMORY_HOLE` → CX04 |
| G7 > 0.4 | `FLAG:MANUFACTURED_CONSENSUS` → CX05 |
| G4 > 0.4 | `FLAG:GEOPOLITICAL_INVERSION` → CX08 |

## FFPDS Overlap

| GDF Pillar | Maps to FFPDS Pillar |
|-----------|---------------------|
| G1 Contradiction | P4 Official Story Contradictions |
| G3 Memory | P4 Official Story Contradictions |
| G7 Info Control | P3 Narrative Control Speed |
| G6 Emotional | P6 Geopolitical Alignment (fear-based) |

## Usage

```python
from layer_2_intelligence.narrative_intelligence.gaslight_detector import GashlightDetector

gdf = GashlightDetector()

# Basic analysis
report = gdf.analyze(text=article_text)
if report:
    print(f"Gaslight Index: {report.gaslight_index:.1f} [{report.tier.value}]")
    print(gdf.format_report(report))

# Enhanced with GIM cross-enrichment
from layer_2_intelligence.geo_pol.intel_miner import GeopoliticalIntelligenceMiner
gim_report = GeopoliticalIntelligenceMiner().mine_text(text)
report = gdf.analyze_with_gim(text, gim_report)

# Contradiction logger auto-ingest
from layer_2_intelligence.shared import ContradictionLogger
clog = ContradictionLogger(path="contradictions.jsonl")
clog.ingest_gdf(report, actor="Institution Name", date="2024-01-01")

# ZNIE entropy contribution
print(report.znie_entropy_contribution)  # up to 0.25
```

## GIM Cross-Enrichment

When GIM narratives contain suppression signals, GDF gaslight_index
is boosted +0.5 per suppression narrative (capped at 10.0):

```python
for narrative in gim_report.narratives:
    if "suppression" in narrative.suppression_method:
        report.gaslight_index = min(report.gaslight_index + 0.5, 10.0)
        report.esa_modifiers.append("suppression_of_evidence")
```

## Key Signal Examples

**G1 — Contradiction Index:**
- "now admits", "previously denied", "walked back", "revised statement"
- "declassified shows", "documents reveal", "secret recording"

**G3 — Memory Manipulation:**
- "don't relitigate", "move forward", "already investigated"
- "old story", "everyone has moved on", "page has turned"

**G6 — Emotional Grooming:**
- "existential danger", "they want to destroy us", "unprecedented threat"
- "trust us", "we will keep you safe", "only solution"

**G7 — Information Control:**
- "account suspended", "shadow banned", "demonetized", "prebunked"
- "trusted news initiative", "coordinated inauthentic behavior"

## Output Structure

```python
GDFReport:
  gaslight_index:             float        # 0.0–10.0
  tier:                       GDFTier      # LOW / MODERATE / HIGH
  pillars:                    List[GDFPillarScore]  # 7 scored pillars
  confidence:                 float        # 0.4–1.0
  contradictions:             List[Dict]   # G1 contradiction pairs
  znie_entropy_contribution:  float        # up to 0.25
  esa_modifiers:              List[str]    # auto-generated
  cx_flags:                   List[str]    # CulturAxis flags
  ffpds_overlap:              List[int]    # FFPDS pillar IDs
  source_excerpt:             str          # first 400 chars analyzed
```

## Integration with VeritaxisBridge

GDF runs as Stage 5:
```
GIM → FININT → FFPDS → CULTURAXIS → [GDF] → Contradiction Log → ESA → SMIM
```

GDF outputs feed:
- **Stage 6 Contradiction Logger**: `ingest_gdf()` auto-logs G1 hits
- **Stage 7 ESA**: esa_modifiers injected automatically
- **ZNIE**: `znie_entropy_contribution` (up to 0.25 per analysis)
- **FFPDS Stage 3**: `ffpds_overlap` cross-references pillar scores

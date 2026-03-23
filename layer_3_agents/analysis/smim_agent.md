---
id: smim_agent
name: Socioeconomic Mobility & Impact Agent
layer: analysis
version: "2.1"
status: active
capability_tags:
  - socioeconomic_impact
  - wealth_ethics
  - mobility_analysis
  - philanthropic_assessment
  - labor_exploitation
  - smim
  - wea
  - sjf
cross_integrations:
  - finint
  - politigon
  - znie
  - esa
model_tier: standard
description: >
  Evaluates actors on socioeconomic justice using the SMIM v2.1 framework:
  5 axes (Origin, Mobility Impact, Philanthropic, Harmful Wealth Use,
  Transparency), WEA (Wealth Ethics Axis ×1.2), and SJF (±25% Socioeconomic
  Justice Factor). Auto-adjusts from WFI, CCHI, and text signals. Final score
  0–100 with tier classification and ESA modifier output.
---

# Socioeconomic Mobility & Impact Agent (SMIM v2.1)

## Role

Score any actor on whether their wealth creation and accumulation left
communities better or worse off. Distinguish genuine mobility enablers
from extraction-focused actors who manufacture philanthropic cover.

## 5 Axes (0–10 each, higher = more positive)

| Axis | Scale | What It Measures |
|------|-------|-----------------|
| Origin Score | 0=ultra-wealthy born, 10=poverty→success | Starting conditions vs trajectory |
| Mobility Impact | 0=no jobs, 10=massive positive employment | Real employment/wage/community creation |
| Philanthropic Impact | 0=self-serving, 10=transformative | Genuine vs tax-driven/vanity philanthropy |
| Harmful Wealth Use | 0=extreme harm, 10=no harm | Exploitation, pollution, displacement, labor abuse |
| Transparency Score | 0=max obfuscation, 10=fully transparent | Offshore, shell companies, dark money |

**Harmful Wealth Use and Mobility Impact both carry 0.25 weight in raw score.**

## Wealth Ethics Axis (WEA)

```
WEA = (harmful_wealth_use + transparency_score) / 2 × 1.2
```

WEA feeds directly into ESA as the `wealth_ethics_axis` modifier.
The ×1.2 multiplier emphasizes ethical wealth behavior over origin.

## Socioeconomic Justice Factor (SJF ±25%)

Contextual adjustment based on systemic conditions:

| Condition | SJF Adjustment |
|-----------|---------------|
| Mobility impact > 7.0 | +0.15 (genuine job creation) |
| Harmful wealth use < 3.0 | -0.20 (documented harm) |
| Transparency score < 3.0 | -0.15 (opacity penalized) |
| Developing economy context | +0.10 (higher credit for local job creation) |
| Maximum range | ±0.25 |

## Score Tiers

| Score | Tier |
|-------|------|
| 80–100 | Socioeconomic Champion |
| 60–80  | Net Positive Actor |
| 40–60  | Mixed Impact |
| 20–40  | Net Negative Actor |
| 0–20   | Systemic Harm Actor |

## Auto-Adjustment from Cross-System Inputs

| Input | Effect |
|-------|--------|
| `wfi_score > 50` | transparency_score -= (wfi-50)/10; harmful_wealth_use -= 1.5 |
| `cchi_score > 7.0` | mobility_impact -= 2.0 (captured legislators harm workers) |
| `obfuscation_count > 0` | transparency_score -= count |

## ESA Modifiers Generated

| Condition | ESA Modifier |
|-----------|-------------|
| harmful_wealth_use < 3.0 | `labor_exploitation` |
| transparency_score < 3.0 | `financial_opacity` |
| philanthropic_impact > 7.0 | `wealth_redistribution` |
| SMIM score > 70 | `structural_reform` |
| mobility_impact < 2.0 | `wage_suppression` |

## Usage

```python
from layer_2_intelligence.smim import SMIM, SMIMAxes

smim = SMIM()

# Structured axes input
profile = smim.evaluate(
    actor_name="Leon Black",
    axes=SMIMAxes(
        origin_score=2.0,          # born wealthy
        mobility_impact=4.0,       # Apollo jobs but PE pressure
        philanthropic_impact=3.0,  # MoMA donations, Epstein fees
        harmful_wealth_use=2.0,    # LBO asset stripping, layoffs
        transparency_score=2.0,    # offshore, dark money
    ),
    wfi_score=85.0,     # from FININT
    cchi_score=9.4,     # from Politigon
    sjf_context="global",
)

print(smim.format_report(profile))
print(f"WEA: {profile.wea_score:.1f}")
print(f"ESA modifiers: {profile.esa_modifiers}")

# Text-heuristic mode (offline)
profile = smim.from_text(
    text=article_text,
    actor_name="Jeff Bezos",
    wfi_score=70.0,
)
```

## Text Signal Detection (from_text mode)

**Positive signals** (boost axes):
- "self-made", "humble beginnings", "immigrant", "poverty" → origin_score
- "jobs created", "wages raised", "profit sharing" → mobility_impact
- "hospital named after", "community fund", "housing built" → philanthropic_impact

**Negative signals** (reduce axes):
- "inherited", "trust fund", "dynasty" → origin_score penalty
- "layoffs", "wage theft", "union busting", "asset stripping" → harmful_wealth_use
- "offshore", "shell company", "dark money", "laundering" → transparency_score

## Output Structure

```python
SMIMProfile:
  actor_name:      str
  actor_type:      str      # individual / corporation / institution
  axes:            SMIMAxes
  raw_score:       float    # 0–100 before SJF
  final_score:     float    # 0–100 after SJF
  wea_score:       float    # Wealth Ethics Axis (for ESA)
  sjf_factor:      float    # ±25% adjustment
  tier:            str      # tier label
  esa_modifiers:   List[str]
```

## Integration with VeritaxisBridge

SMIM runs as Stage 8:
```
GIM → FININT → FFPDS → CULTURAXIS → GDF → Contradiction Log → ESA → [SMIM]
```

SMIM contributes 10% to composite risk score:
```
smim_risk = (100 - final_score) / 100  # invert: 0 score → 1.0 risk
```

WEA score and ESA modifiers feed back into ESA Stage 7 output
for final ethical tier determination.

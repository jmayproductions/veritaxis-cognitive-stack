---
id: esa_agent
name: Ethical Systems Audit Agent
layer: analysis
version: "3.4"
status: active
capability_tags:
  - ethical_audit
  - esa
  - actor_scoring
  - modifier_injection
  - temporal_decay
  - sri_weighting
  - donor_capture
  - financial_opacity
cross_integrations:
  - finint
  - politigon
  - ffpds
  - culturaxis
  - smim
  - znie
model_tier: premium
description: >
  Runs the Ethical Systems Audit v3.4 on any actor (individual, corporation,
  institution, or state). Applies 36 modifiers across 6 ethical categories,
  temporal decay (0.8^cycles), SRI source weighting, and auto-injection from
  CCHI, WFI, FFP, and CULTURAXIS outputs. Outputs -50 to +50 ethical score
  with uncertainty index and tier classification.
---

# Ethical Systems Audit Agent (ESA v3.4)

## Role

Produce a rigorous, multi-dimensional ethical score for any actor by
applying the 36-modifier ESA framework. All cross-system inputs
(political capture, financial opacity, false flag involvement, trauma
weaponization) are automatically injected. Score decays over time to
reflect learning and behavioral change.

## 6 Ethical Categories

| Category | Code | Scope |
|----------|------|-------|
| Truth & Transparency | TRUTH_TRANSPARENCY | Honesty, disclosure, whistleblowing |
| Harm Reduction | HARM_REDUCTION | Direct/indirect harm to people/communities |
| Financial Ethics | FINANCIAL_ETHICS | Wealth creation methods, obfuscation |
| Power Accountability | POWER_ACCOUNTABILITY | Abuse of authority, institutional capture |
| Cultural Respect | CULTURAL_RESPECT | Exploitation of communities/identities |
| Systemic Justice | SYSTEMIC_JUSTICE | Structural impact on equality and rights |

## Modifier System (36 Modifiers)

### High-Impact Negative Modifiers (v3.4 additions marked †)

| Modifier | Value | Trigger |
|----------|-------|---------|
| `fabricated_evidence` | -25 | Deliberate deception |
| `suppression_of_evidence` | -20 | Evidence destruction/concealment |
| `abuse_of_power` | -20 | Authority weaponized against subjects |
| `tragedy_exploitation` | -25 † | Profiting from mass trauma events |
| `trauma_weaponization` | -20 † | Historical suffering used as political shield |
| `community_exploitation` | -20 † | Extracting value from vulnerable communities |
| `culture_vampire` | -18 † | Sustained cultural appropriation for profit |
| `labor_exploitation` | -15 | Documented wage theft / union busting |
| `financial_opacity` | -12 | Offshore/shell/dark money structures |
| `conflict_of_interest` | -10 | Undisclosed competing interests |
| `donor_vote_alignment` | -12 | Legislative votes matching donor interests |

### Positive Modifiers

| Modifier | Value | Trigger |
|----------|-------|---------|
| `structural_reform` | +20 | Systemic change enabling rights/equality |
| `whistleblowing` | +18 | Risk-taking disclosure in public interest |
| `wealth_redistribution` | +15 | Substantive community investment |
| `restorative_justice` | +15 | Meaningful repair of past harms |
| `intent_vs_destiny` | +10 | Genuine learning from past errors (decaying) |

## Temporal Decay Formula

```
effective_value = value × context_weight × (0.8 ^ cycles) × sri
```

- `cycles` = number of audit cycles since modifier was first active
- `sri` = Source Reliability Index for the data source (0.0–1.0)
- `context_weight` = 1.0 baseline, adjusted per severity category
- **`intent_vs_destiny`** decays fastest — past good intent counts less over time

## Auto-Injection from Cross-System Inputs

| Input | Threshold | Injected Modifier |
|-------|-----------|------------------|
| `cchi_score > 7.0` | Captured legislator | `donor_vote_alignment` + `conflict_of_interest` |
| `wfi_score > 50` | High financial risk | `financial_opacity` |
| `ffp_score > 0.5` | False flag likely | `fabricated_evidence` + `suppression_of_evidence` |
| `epstein_weight > 100` | Epstein network | `community_exploitation` + `financial_opacity` |
| Text has trauma signals | CX07 active | `trauma_weaponization` |

## Score Range & Tiers

| Score | Tier |
|-------|------|
| ≥ 30 | Ethical Exemplar |
| ≥ 15 | Generally Ethical |
| ≥ 0  | Neutral / Ambiguous |
| ≥ -15 | Questionable Ethics |
| ≥ -30 | Significantly Unethical |
| < -30 | Systemic Bad Actor |

## Uncertainty Index

```
uncertainty = 1.0 - (sri × confidence × data_completeness)
```

High uncertainty = score should be qualified, not presented as definitive.

## Usage

```python
from layer_2_intelligence.ethical_scoring import EthicalSystemsAudit

esa = EthicalSystemsAudit()
profile = esa.audit(
    actor_name="Leon Black",
    actor_type="individual",
    text=article_text,
    cchi_score=9.4,       # captured legislator
    wfi_score=85.0,       # high WFI
    ffp_score=0.62,       # RED false flag
    epstein_weight=816,   # high Epstein network weight
    sri=0.85,
    data_completeness=0.7,
    cycles=2,
)

print(f"ESA Score: {profile.final_score:.1f} [{profile.tier}]")
print(f"Uncertainty: {profile.uncertainty:.2f}")
print(f"Active modifiers: {[m for m in profile.modifiers]}")
```

## Output Structure

```python
ESAProfile:
  actor_name:      str
  actor_type:      str
  final_score:     float      # -50 to +50 (clamped)
  tier:            str        # "Systemic Bad Actor" etc.
  uncertainty:     float      # 0.0–1.0
  modifiers:       List[ESAModifier]
  category_scores: Dict[str, float]  # per-category breakdown
  auto_injected:   List[str]  # which modifiers were auto-injected
```

## ESA in the VeritaxisBridge Composite Risk

ESA contributes 15% to composite risk:
```
esa_risk = (50 - final_score) / 100  # invert: -50 → 1.0, +50 → 0.0
```

Combined with GIM (20%), WFI (15%), FFP (20%), GDF (15%), SMIM (10%),
Contradictions (5%) = composite risk 0.0–1.0.

## Integration

ESA runs as Stage 7 in VeritaxisBridge:
```
GIM → FININT → FFPDS → CULTURAXIS → GDF → Contradiction Log → [ESA] → SMIM
```

ESA receives:
- `wfi_score` from Stage 2 (FININT)
- `ffp_score` from Stage 3 (FFPDS)
- `cchi_score` from Politigon (external or passed in)
- `epstein_weight` from GIM Stage 1 Epstein bridge

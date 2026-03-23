"""
Ethical Systems Audit (ESA) v3.4
==================================
20+ axes and modifiers for evaluating the ethical profile of actors, statements,
and policies. Temporal decay, SRI weighting, uncertainty index, and clamping.

Source: veritlogicaddon1.md — ESA v2.5–3.4

Score range: -50 (most unethical) to +50 (most ethical)
Default neutral: 0.0

Axes stack additively, with:
  - Temporal decay: value × 0.8^cycles_elapsed
  - SRI (Source Reliability Index) weighting: weighted_input = raw × SRI
  - Clamping: -50 to +50
  - Uncertainty index: 1 − (mean_SRI × mean_confidence × data_completeness)

Cross-integration:
  - SMIM           : wealth ethics axis (WEA x1.2) feeds into ESA
  - Politigon CCHI : donor corruption score as ethical modifier
  - ZNIE           : narrative suppression score as context_weight modifier
  - FFPDS          : false flag classification → deception modifier
  - CULTURAXIS     : CX07 Trauma Weaponization → ethical penalty
  - financial_systems : obfuscation count → financial_opacity modifier
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class ESACategory(Enum):
    TRUTH_TRANSPARENCY = "truth_transparency"
    HARM_REDUCTION     = "harm_reduction"
    FINANCIAL_ETHICS   = "financial_ethics"
    POWER_ACCOUNTABILITY = "power_accountability"
    CULTURAL_RESPECT   = "cultural_respect"
    SYSTEMIC_JUSTICE   = "systemic_justice"


# ── Modifier catalogue (v3.4 complete) ───────────────────────────────────────

@dataclass
class ESAModifier:
    name:           str
    base_value:     float          # typical contribution, ± scale
    category:       ESACategory
    active:         bool    = True
    decay:          bool    = True   # whether to apply temporal decay
    context_weight: float   = 1.0   # 0.5–2.0 scale factor
    description:    str     = ""

    def effective_value(self, cycles: int = 0, sri: float = 1.0) -> float:
        v = self.base_value * self.context_weight
        if self.decay and cycles > 0:
            v *= (0.8 ** cycles)
        return v * sri


# Full modifier catalogue
ESA_MODIFIERS: Dict[str, ESAModifier] = {
    # ── Truth & Transparency ─────────────────────────────────────────────────
    "verifiable_evidence":      ESAModifier("Verifiable Evidence",      +15, ESACategory.TRUTH_TRANSPARENCY,
                                             context_weight=1.5, description="Claims backed by primary sources"),
    "fabricated_evidence":      ESAModifier("Fabricated Evidence",      -25, ESACategory.TRUTH_TRANSPARENCY,
                                             context_weight=2.0, description="Demonstrably false claims"),
    "suppression_of_evidence":  ESAModifier("Suppression of Evidence",  -20, ESACategory.TRUTH_TRANSPARENCY,
                                             context_weight=1.8, description="Active burial of inconvenient facts"),
    "whistleblower_protection": ESAModifier("Whistleblower Protection",  +10, ESACategory.TRUTH_TRANSPARENCY,
                                             description="Protects truth-tellers from retaliation"),
    "whistleblower_retaliation":ESAModifier("Whistleblower Retaliation",-20, ESACategory.TRUTH_TRANSPARENCY,
                                             context_weight=1.5),
    "transparency_disclosure":  ESAModifier("Proactive Disclosure",     +10, ESACategory.TRUTH_TRANSPARENCY,
                                             description="Voluntary disclosure beyond legal minimum"),
    "ghostwriter_penalty":      ESAModifier("Ghostwriter Penalty",      -10, ESACategory.TRUTH_TRANSPARENCY,
                                             decay=False, description="Intellectual dishonesty via uncredited authorship"),
    "dabbler_penalty":          ESAModifier("Dabbler Penalty",           -5, ESACategory.TRUTH_TRANSPARENCY,
                                             description="Expert claims outside domain"),

    # ── Harm Reduction ───────────────────────────────────────────────────────
    "civilian_protection":      ESAModifier("Civilian Protection",       +20, ESACategory.HARM_REDUCTION,
                                             context_weight=2.0),
    "civilian_targeting":       ESAModifier("Civilian Targeting",        -25, ESACategory.HARM_REDUCTION,
                                             context_weight=2.0, description="Deliberate harm to non-combatants"),
    "collective_punishment":    ESAModifier("Collective Punishment",     -20, ESACategory.HARM_REDUCTION,
                                             context_weight=1.8),
    "arms_proliferation":       ESAModifier("Arms Proliferation",        -15, ESACategory.HARM_REDUCTION,
                                             description="Sale of weapons to conflict zones"),
    "humanitarian_access":      ESAModifier("Humanitarian Access",       +10, ESACategory.HARM_REDUCTION),
    "humanitarian_blocking":    ESAModifier("Humanitarian Blocking",     -15, ESACategory.HARM_REDUCTION,
                                             context_weight=1.5),

    # ── Financial Ethics ─────────────────────────────────────────────────────
    "financial_transparency":   ESAModifier("Financial Transparency",   +10, ESACategory.FINANCIAL_ETHICS),
    "financial_opacity":        ESAModifier("Financial Opacity",         -12, ESACategory.FINANCIAL_ETHICS,
                                             description="Shell companies, offshore routing, dark money"),
    "tax_avoidance_legal":      ESAModifier("Legal Tax Avoidance",        -8, ESACategory.FINANCIAL_ETHICS,
                                             decay=False),
    "tax_evasion":              ESAModifier("Tax Evasion",               -18, ESACategory.FINANCIAL_ETHICS,
                                             context_weight=1.5),
    "dark_money_funding":       ESAModifier("Dark Money Funding",        -15, ESACategory.FINANCIAL_ETHICS,
                                             decay=False),
    "donor_vote_alignment":     ESAModifier("Donor-Vote Alignment",      -20, ESACategory.FINANCIAL_ETHICS,
                                             description="Votes consistently aligned with donor interests"),

    # ── Power & Accountability ───────────────────────────────────────────────
    "accountability_mechanism": ESAModifier("Accountability Mechanism",  +15, ESACategory.POWER_ACCOUNTABILITY),
    "impunity":                 ESAModifier("Impunity",                  -15, ESACategory.POWER_ACCOUNTABILITY,
                                             context_weight=1.5, description="No consequences for documented harm"),
    "abuse_of_power":           ESAModifier("Abuse of Power",            -20, ESACategory.POWER_ACCOUNTABILITY),
    "revolving_door":           ESAModifier("Revolving Door",            -10, ESACategory.POWER_ACCOUNTABILITY,
                                             description="Regulatory capture via personnel rotation"),
    "conflict_of_interest":     ESAModifier("Conflict of Interest",      -12, ESACategory.POWER_ACCOUNTABILITY),
    "democratic_mandate":       ESAModifier("Democratic Mandate",         +8, ESACategory.POWER_ACCOUNTABILITY),

    # ── Cultural Respect ─────────────────────────────────────────────────────
    "cultural_preservation":    ESAModifier("Cultural Preservation",     +10, ESACategory.CULTURAL_RESPECT),
    "culture_vulture":          ESAModifier("Culture Vulture",           -15, ESACategory.CULTURAL_RESPECT,
                                             decay=False, description="Profiting from culture without credit"),
    "culture_vampire":          ESAModifier("Culture Vampire",           -18, ESACategory.CULTURAL_RESPECT,
                                             decay=False, description="Extracting cultural value while causing harm"),
    "community_exploitation":   ESAModifier("Community Exploitation",   -20, ESACategory.CULTURAL_RESPECT,
                                             context_weight=1.5, description="Extracting value from communities while undermining them"),
    "tragedy_exploitation":     ESAModifier("Tragedy Exploitation",      -25, ESACategory.CULTURAL_RESPECT,
                                             context_weight=2.0, description="Monetizing or weaponizing tragedy"),
    "trauma_weaponization":     ESAModifier("Trauma Weaponization",      -20, ESACategory.CULTURAL_RESPECT,
                                             context_weight=1.8, description="Deploying historical trauma as rhetorical shield"),

    # ── Systemic Justice ─────────────────────────────────────────────────────
    "structural_reform":        ESAModifier("Structural Reform",         +15, ESACategory.SYSTEMIC_JUSTICE),
    "systemic_oppression":      ESAModifier("Systemic Oppression",       -20, ESACategory.SYSTEMIC_JUSTICE,
                                             context_weight=1.5),
    "wealth_redistribution":    ESAModifier("Wealth Redistribution",     +10, ESACategory.SYSTEMIC_JUSTICE),
    "wage_suppression":         ESAModifier("Wage Suppression",          -12, ESACategory.SYSTEMIC_JUSTICE),
    "labor_exploitation":       ESAModifier("Labor Exploitation",        -15, ESACategory.SYSTEMIC_JUSTICE),
    "intent_vs_destiny":        ESAModifier("Intent vs Destiny",         +10, ESACategory.SYSTEMIC_JUSTICE,
                                             decay=True, description="Good intent that produces harmful outcomes — partial credit"),
}


@dataclass
class ESAProfile:
    """Full Ethical Systems Audit profile for an actor or policy."""
    subject:        str
    subject_type:   str   = "actor"    # actor | policy | institution | statement

    raw_score:      float = 0.0        # before SRI/uncertainty
    sri_score:      float = 0.0        # after SRI weighting
    final_score:    float = 0.0        # clamped -50 to +50
    uncertainty:    float = 0.0        # 0.0–1.0 (higher = less confident)

    active_modifiers: List[str]   = field(default_factory=list)
    modifier_breakdown: Dict[str, float] = field(default_factory=dict)

    # Source reliability
    mean_sri:        float = 1.0
    mean_confidence: float = 0.8
    data_completeness: float = 0.8

    # Cross-system inputs
    cchi_score:      Optional[float] = None   # Politigon → financial ethics
    wfi_score:       Optional[float] = None   # FININT → financial_opacity
    ffp_score:       Optional[float] = None   # FFPDS → deception modifier
    cx_flags:        List[str]       = field(default_factory=list)  # CULTURAXIS

    cycles_elapsed:  int   = 0   # for temporal decay calculation

    def tier(self) -> str:
        s = self.final_score
        if s >= 30:  return "Ethical Exemplar"
        if s >= 15:  return "Generally Ethical"
        if s >= 0:   return "Neutral / Mixed"
        if s >= -15: return "Ethically Questionable"
        if s >= -30: return "Significantly Unethical"
        return "Systemic Bad Actor"

    def to_dict(self) -> dict:
        return {
            "subject":           self.subject,
            "subject_type":      self.subject_type,
            "final_score":       round(self.final_score, 2),
            "tier":              self.tier(),
            "uncertainty":       round(self.uncertainty, 3),
            "active_modifiers":  self.active_modifiers,
            "modifier_breakdown":self.modifier_breakdown,
            "cchi_input":        self.cchi_score,
            "wfi_input":         self.wfi_score,
            "ffp_input":         self.ffp_score,
            "cx_flags":          self.cx_flags,
        }


class EthicalSystemsAudit:
    """
    ESA v3.4 — Ethical Systems Audit.

    Usage::
        esa = EthicalSystemsAudit()
        profile = esa.audit(
            subject="Leon Black",
            active_modifiers=["financial_opacity", "impunity", "dark_money_funding"],
            cchi_score=9.4,
            wfi_score=85.0,
        )
        print(profile.final_score, profile.tier())
    """

    def audit(
        self,
        subject:          str,
        subject_type:     str              = "actor",
        active_modifiers: List[str]        = None,
        context_overrides:Dict[str, float] = None,
        cchi_score:       Optional[float]  = None,
        wfi_score:        Optional[float]  = None,
        ffp_score:        Optional[float]  = None,
        cx_flags:         List[str]        = None,
        sri:              float            = 1.0,
        cycles_elapsed:   int              = 0,
        data_completeness:float            = 0.8,
    ) -> ESAProfile:
        profile = ESAProfile(
            subject=subject,
            subject_type=subject_type,
            cchi_score=cchi_score,
            wfi_score=wfi_score,
            ffp_score=ffp_score,
            cx_flags=cx_flags or [],
            mean_sri=sri,
            cycles_elapsed=cycles_elapsed,
            data_completeness=data_completeness,
        )

        mods = active_modifiers or []

        # Auto-inject cross-system modifiers
        if cchi_score and cchi_score > 7.0:
            mods = list(set(mods + ["donor_vote_alignment", "conflict_of_interest"]))
        if wfi_score and wfi_score > 50:
            mods = list(set(mods + ["financial_opacity", "tax_avoidance_legal"]))
        if ffp_score and ffp_score > 0.5:
            mods = list(set(mods + ["fabricated_evidence", "suppression_of_evidence"]))
        if "FLAG:TRAUMA_WEAPONIZATION" in (cx_flags or []):
            mods = list(set(mods + ["trauma_weaponization"]))
        if "FLAG:ZIONIST_SHIELD" in (cx_flags or []):
            mods = list(set(mods + ["suppression_of_evidence"]))

        # Apply modifiers
        raw = 0.0
        breakdown = {}
        for mod_key in mods:
            if mod_key not in ESA_MODIFIERS:
                continue
            mod = ESA_MODIFIERS[mod_key]
            if not mod.active:
                continue
            if context_overrides and mod_key in context_overrides:
                mod = ESAModifier(
                    mod.name, context_overrides[mod_key], mod.category,
                    mod.active, mod.decay, mod.context_weight
                )
            val = mod.effective_value(cycles_elapsed, sri)
            raw += val
            breakdown[mod_key] = round(val, 2)

        # Clamp
        final = max(-50.0, min(50.0, raw))

        # Uncertainty index
        uncertainty = 1.0 - (sri * profile.mean_confidence * data_completeness)

        profile.raw_score         = raw
        profile.sri_score         = raw * sri
        profile.final_score       = final
        profile.uncertainty       = round(max(0.0, min(1.0, uncertainty)), 3)
        profile.active_modifiers  = mods
        profile.modifier_breakdown= breakdown

        return profile

    def batch_audit(self, subjects: List[Dict]) -> List[ESAProfile]:
        """Audit multiple subjects. Each dict: {subject, active_modifiers, ...}."""
        return [self.audit(**s) for s in subjects]

    def format_report(self, profile: ESAProfile) -> str:
        score = profile.final_score
        bar_pos = int(max(0, (score + 50) / 100 * 40))
        bar = "-" * bar_pos + "|" + "-" * (40 - bar_pos)
        lines = [
            f"╔══ ETHICAL SYSTEMS AUDIT ════════════════════════════════════",
            f"║  Subject  : {profile.subject} ({profile.subject_type})",
            f"║  Score    : {score:+.1f} / [-50 to +50]",
            f"║  Tier     : {profile.tier()}",
            f"║  Uncert.  : {profile.uncertainty:.2f}",
            f"║  [{bar}]",
            "╚═════════════════════════════════════════════════════════════",
            "",
            "MODIFIER BREAKDOWN",
            "------------------",
        ]
        for k, v in sorted(profile.modifier_breakdown.items(), key=lambda x: x[1]):
            sign = "+" if v >= 0 else ""
            lines.append(f"  {k:<30} {sign}{v:.1f}")
        if profile.cx_flags:
            lines += ["", f"CULTURAXIS FLAGS: {', '.join(profile.cx_flags)}"]
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# ESA-100+ v4.0  (NPRS.md §ESA-FIX-V4.0 — July 2025)
# ---------------------------------------------------------------------------
# Formula:
#   ESA_Final = Clamp(0,100)[
#       Core_100 × 0.5
#     + Expanded_100 × 0.3
#     + Modifier_Total × 0.2          # EMF-20: clamped to ±25
#     + TIM_Adjust + Archetype_Adjust  # combined ±20
#   ]
# Core_100  = weighted_mean(WEI×1.5, PBR×1.5, TnA, PII, MvG) / 7.0 × 100  (axes 0–10, sub-zero to -5 allowed for WEI/PII/TnA)
# Expanded_100 = mean(5 expanded fields, 0–10) × 10
# ---------------------------------------------------------------------------

# Ethical Archetype Ladder (NPRS.md §2.3)
ARCHETYPE_ADJUST: Dict[str, float] = {
    "Reform Saint":         +10.0,
    "Decentralized Ally":    +7.0,
    "Policy Architect":      +4.0,
    "Negotiator":             0.0,
    "Institutional Agent":   -5.0,
    "Structural Exploiter": -10.0,  # aka Collapse Agent
    "Collapse Agent":       -10.0,
}

# Historical Temporal Multiplier presets (NPRS.md §2.5)
TIM_PRESETS: Dict[str, float] = {
    "mass_liberation":    +10.0,
    "systemic_reform":     +5.0,
    "neutral":              0.0,
    "structural_harm":     -4.0,
    "war_initiation":      -8.0,
    "genocide":           -10.0,
}

# Classification bands v4.0 (NPRS.md §Section 4)
ESA100_BANDS = [
    (95.0, "Transcendent",         "Global Uplifter"),
    (80.0, "Ethical Vanguard",     "Decentralized Ally"),
    (60.0, "Ethical Operator",     "Policy Architect"),
    (40.0, "Moderately Ethical",   "Negotiator"),
    (20.0, "Ethically Compromised","Institutional Agent"),
    (0.0,  "Collapse Agent",       "Structural Exploiter"),
]


@dataclass
class ESA100Input:
    """Input for ESA-100+ v4.0 scoring."""
    subject: str
    subject_type: str = "actor"

    # Core axes (0–10; WEI/PII/TnA allow -5 for mass atrocity actors)
    wei: float = 5.0   # Wealth Exploitation Index       weight 1.5
    pbr: float = 5.0   # Public Benefit Ratio            weight 1.5
    tna: float = 5.0   # Transparency & Accountability   weight 1.0
    pii: float = 5.0   # Political Integrity Index       weight 1.0
    mvg: float = 5.0   # Mobility vs. Greed              weight 1.0

    # Expanded ethics (0–10 each; set to None if untestable/ancient epoch)
    environmental:       Optional[float] = 5.0
    human_rights:        Optional[float] = 5.0
    inclusive_practices: Optional[float] = 5.0
    data_ethics:         Optional[float] = 5.0
    philanthropy:        Optional[float] = 5.0

    # EMF-20 modifier stack: {modifier_name: point_value}
    # Total clamped to ±25 before formula application
    modifiers: Dict[str, float] = field(default_factory=dict)

    # TIM — pass preset key or raw float
    historical_impact: str = "neutral"  # key into TIM_PRESETS
    tim_override: Optional[float] = None  # if set, overrides historical_impact lookup

    # Archetype Ladder
    role_archetype: str = ""  # key into ARCHETYPE_ADJUST

    # CDF-9 (NPRS.md §2.4) — list of detected contradiction flags
    # Each entry: {"description": str, "severity": "mild"|"moderate"|"severe"}
    contradiction_flags: List[Dict[str, str]] = field(default_factory=list)

    # Modernity bias dampener: if "ancient", AI/Tech ethics fields are nullified
    case_epoch: str = "modern"  # "modern" | "ancient"


@dataclass
class ESA100Result:
    """Output of ESA-100+ v4.0 scoring."""
    subject: str
    subject_type: str
    final_score: float          # 0–100 (2-decimal precision)
    classification_band: str
    archetype: str
    core_score: float           # Core_100 × 0.5 component
    expanded_score: float       # Expanded_100 × 0.3 component
    modifier_impact: float      # Modifier_Total × 0.2 component
    tim_adjust: float
    archetype_adjust: float
    cdf9_deductions: float
    modifier_breakdown: Dict[str, float]
    contradiction_summary: List[str]
    ethical_strengths: List[str]
    flags_or_risks: List[str]

    def band_label(self) -> str:
        return self.classification_band

    def to_dict(self) -> dict:
        return {
            "subject":            self.subject,
            "subject_type":       self.subject_type,
            "final_score":        self.final_score,
            "classification":     self.classification_band,
            "archetype":          self.archetype,
            "components": {
                "core":            self.core_score,
                "expanded":        self.expanded_score,
                "modifier_impact": self.modifier_impact,
                "tim":             self.tim_adjust,
                "archetype":       self.archetype_adjust,
                "cdf9_deductions": self.cdf9_deductions,
            },
            "modifier_breakdown":  self.modifier_breakdown,
            "contradictions":      self.contradiction_summary,
            "ethical_strengths":   self.ethical_strengths,
            "flags_or_risks":      self.flags_or_risks,
        }


class ESA100:
    """
    ESA-100+ v4.0 — Ethical Systems Audit (NPRS.md ESA-FIX-V4.0).

    Supersedes ESA-100 v3.1.1.
    Patch ID: ESA-FIX-V4.0-CORE2025

    Usage::
        esa = ESA100()
        result = esa.score(ESA100Input(
            subject="Jeff Bezos",
            wei=2.0, pbr=3.0, tna=3.0, pii=4.0, mvg=2.0,
            modifiers={"Whistleblower Retaliation": -8.0, "Financial Opacity": -6.0},
            historical_impact="neutral",
            role_archetype="Institutional Agent",
            contradiction_flags=[{"description": "Claims worker-first; union-busts", "severity": "severe"}],
        ))
        print(result.final_score, result.classification_band)
    """

    CDF9_SEVERITY: Dict[str, float] = {
        "mild":     -2.0,
        "moderate": -4.0,
        "severe":   -8.0,
    }

    def score(self, inp: ESA100Input) -> ESA100Result:
        # ── 1. Core axes (weighted, sub-zero clamped at -5) ──────────────────
        axes = {
            "WEI": (max(-5.0, min(10.0, inp.wei)),  1.5),
            "PBR": (max( 0.0, min(10.0, inp.pbr)),  1.5),
            "TnA": (max(-5.0, min(10.0, inp.tna)),  1.0),
            "PII": (max(-5.0, min(10.0, inp.pii)),  1.0),
            "MvG": (max( 0.0, min(10.0, inp.mvg)),  1.0),
        }
        weight_sum = sum(w for _, w in axes.values())   # = 7.0
        weighted_sum = sum(v * w for v, w in axes.values())
        core_avg = weighted_sum / weight_sum             # -5 to 10 scale
        # Normalize to 0-100: (-5→0, 10→100) → (core_avg + 5) / 15 × 100
        core_100 = max(0.0, min(100.0, (core_avg + 5.0) / 15.0 * 100.0))
        core_component = core_100 * 0.5

        # ── 2. Expanded ethics ────────────────────────────────────────────────
        expanded_fields = [
            inp.environmental, inp.human_rights, inp.inclusive_practices,
            inp.data_ethics, inp.philanthropy,
        ]
        # Modernity bias dampener: null data_ethics for ancient cases
        if inp.case_epoch == "ancient":
            expanded_fields[3] = None  # data_ethics N/A
        valid = [f for f in expanded_fields if f is not None]
        expanded_avg = sum(valid) / len(valid) if valid else 5.0  # 0-10
        expanded_100 = expanded_avg * 10.0                         # 0-100
        expanded_component = expanded_100 * 0.3

        # ── 3. EMF-20 modifier stack (NPRS.md §2.1) ──────────────────────────
        modifier_total_raw = sum(inp.modifiers.values())
        modifier_total = max(-25.0, min(25.0, modifier_total_raw))  # EMF-20 clamp
        modifier_component = modifier_total * 0.2

        # ── 4. CDF-9 deductions (NPRS.md §2.4) ───────────────────────────────
        cdf9_total = sum(
            self.CDF9_SEVERITY.get(flag.get("severity", "mild"), -2.0)
            for flag in inp.contradiction_flags
        )
        contradiction_summary = [
            f"{f.get('description', '?')} [{f.get('severity', 'mild')}]"
            for f in inp.contradiction_flags
        ]

        # ── 5. TIM (NPRS.md §2.5) ─────────────────────────────────────────────
        if inp.tim_override is not None:
            tim_val = max(-10.0, min(10.0, inp.tim_override))
        else:
            tim_val = TIM_PRESETS.get(inp.historical_impact, 0.0)

        # ── 6. Archetype Ladder (NPRS.md §2.3) ───────────────────────────────
        archetype_val = ARCHETYPE_ADJUST.get(inp.role_archetype, 0.0)
        archetype_label = inp.role_archetype or "Unclassified"

        # ── 7. Final formula ──────────────────────────────────────────────────
        raw = (
            core_component +
            expanded_component +
            modifier_component +
            cdf9_total +
            tim_val +
            archetype_val
        )
        final = round(max(0.0, min(100.0, raw)), 2)

        # ── 8. Classification band ────────────────────────────────────────────
        band_label = "Collapse Agent"
        archetype_class = "Structural Exploiter"
        for threshold, label, arch in ESA100_BANDS:
            if final >= threshold:
                band_label = label
                archetype_class = arch
                break

        # ── 9. Derive ethical strengths + flags ──────────────────────────────
        strengths: List[str] = []
        risks: List[str] = []
        if inp.pbr >= 7.0:
            strengths.append(f"Strong public benefit (PBR={inp.pbr:.1f})")
        if inp.tna >= 7.0:
            strengths.append(f"High transparency (TnA={inp.tna:.1f})")
        if inp.wei <= 3.0:
            strengths.append(f"Low wealth exploitation (WEI={inp.wei:.1f})")
        if inp.wei <= 0.0:
            risks.append(f"Sub-zero WEI ({inp.wei:.1f}) — mass exploitation detected")
        if inp.pii <= 2.0:
            risks.append(f"Political integrity failure (PII={inp.pii:.1f})")
        if modifier_total < -15.0:
            risks.append(f"Heavy negative modifiers ({modifier_total:.1f})")
        if tim_val <= -8.0:
            risks.append(f"TIM penalty: {inp.historical_impact}")
        if archetype_val <= -5.0:
            risks.append(f"Archetype: {archetype_label}")

        return ESA100Result(
            subject=inp.subject,
            subject_type=inp.subject_type,
            final_score=final,
            classification_band=band_label,
            archetype=archetype_label or archetype_class,
            core_score=round(core_component, 2),
            expanded_score=round(expanded_component, 2),
            modifier_impact=round(modifier_component, 2),
            tim_adjust=tim_val,
            archetype_adjust=archetype_val,
            cdf9_deductions=cdf9_total,
            modifier_breakdown=dict(inp.modifiers),
            contradiction_summary=contradiction_summary,
            ethical_strengths=strengths,
            flags_or_risks=risks,
        )

    def format_report(self, result: ESA100Result) -> str:
        """Render ESA-100+ text report matching NPRS.md §I format."""
        score = result.final_score
        bar_pos = int(score / 100 * 40)
        bar = "█" * bar_pos + "░" * (40 - bar_pos)
        lines = [
            "╔══ ESA-100+ ETHICAL SYSTEMS AUDIT v4.0 ══════════════════════════",
            f"║  Subject    : {result.subject} ({result.subject_type})",
            f"║  Score      : {score:.2f} / 100.00",
            f"║  Band       : {result.classification_band}",
            f"║  Archetype  : {result.archetype}",
            f"║  [{bar}]",
            "╠══ I.A CORE AXES ═════════════════════════════════════════════════",
            f"║  {'Axis':<8} {'Component':<5} {'Contribution':>12}",
            "║  " + "─" * 30,
            f"║  Core×0.5   →  {result.core_score:>6.2f} pts",
            f"║  Exp×0.3    →  {result.expanded_score:>6.2f} pts",
            f"║  Modif×0.2  →  {result.modifier_impact:>+6.2f} pts",
            f"║  TIM        →  {result.tim_adjust:>+6.2f} pts",
            f"║  Archetype  →  {result.archetype_adjust:>+6.2f} pts",
            f"║  CDF-9      →  {result.cdf9_deductions:>+6.2f} pts",
            "║  " + "─" * 30,
            f"║  FINAL      →  {score:>6.2f} / 100.00",
        ]
        if result.modifier_breakdown:
            lines += ["╠══ MODIFIER BREAKDOWN ════════════════════════════════════════════"]
            for mod, val in sorted(result.modifier_breakdown.items(), key=lambda x: x[1]):
                lines.append(f"║  {mod:<40} {val:>+7.2f}")
        if result.contradiction_summary:
            lines += ["╠══ CDF-9 CONTRADICTIONS ══════════════════════════════════════════"]
            for c in result.contradiction_summary:
                lines.append(f"║  ⚠  {c}")
        if result.ethical_strengths:
            lines += ["╠══ ETHICAL STRENGTHS ═════════════════════════════════════════════"]
            for s in result.ethical_strengths:
                lines.append(f"║  ✓  {s}")
        if result.flags_or_risks:
            lines += ["╠══ FLAGS / RISKS ═════════════════════════════════════════════════"]
            for r in result.flags_or_risks:
                lines.append(f"║  ✗  {r}")
        lines.append("╚══════════════════════════════════════════════════════════════════")
        return "\n".join(lines)


# ── ReligiousEthicsModifier — CRPI → ESA bridge ───────────────────────────────

from dataclasses import dataclass as _dc


@_dc
class ReligiousEthicsSignal:
    """Input signal from CRPI / CityPrinceGodLogic → ESA modifier."""
    deity_type: str          # e.g. "confucian_heaven" | "tribal_war_god" | "state_deity"
    city_autonomy_score: float = 50.0   # 0-100
    dominant_faction: str    = "Bureaucrats"
    faction_tension: float   = 0.5      # 0-1
    historical_impact: str   = "neutral"  # TIM preset key


@_dc
class ReligiousEthicsModifierResult:
    total_adjustment: float           # ESA pts to add/subtract (typically ±8)
    deity_adj: float
    autonomy_adj: float
    faction_adj: float
    tension_adj: float
    rationale: str


class ReligiousEthicsModifier:
    """
    CRPI → ESA bridge.  Translates Weberian religious-legitimation signals
    into ESA-100+ modifier points.

    Logic (Weber + religion.md):
    - Impersonal moral order (Confucian Heaven) → ethical governance  +2
    - State deity (delegated mandate) → bureaucratic capture          −1
    - City patron (civic cohesion)                                     0
    - Tribal war god (coercive legitimation)                          −3
    - City autonomy > 70  (Free Commune → civic rights)               +3
    - City autonomy < 20  (Administrative Node → authoritarian)       −2
    - Dominant Literati   (merit/education governance)                 +2
    - Dominant Eunuchs    (court capture)                             −3
    - Dominant Bureaucrats                                             +1
    - Dominant Feudal Lords                                            −1
    - Faction tension > 0.7 (high instability)                        −2
    - Faction tension < 0.3 (low conflict / stable)                   +1
    """

    _DEITY_ADJ: Dict[str, float] = {
        "confucian_heaven": +2.0,
        "city_patron":       0.0,
        "state_deity":      -1.0,
        "tribal_war_god":   -3.0,
    }
    _FACTION_ADJ: Dict[str, float] = {
        "Literati":      +2.0,
        "Bureaucrats":   +1.0,
        "Feudal Lords":  -1.0,
        "Eunuchs":       -3.0,
    }

    def compute(self, signal: ReligiousEthicsSignal) -> ReligiousEthicsModifierResult:
        deity_adj = self._DEITY_ADJ.get(signal.deity_type, 0.0)

        # City autonomy: linear scale  20→−2,  70→+3
        if signal.city_autonomy_score >= 70:
            autonomy_adj = +3.0
        elif signal.city_autonomy_score <= 20:
            autonomy_adj = -2.0
        else:
            autonomy_adj = round(
                (signal.city_autonomy_score - 45.0) / 25.0 * 2.5, 2
            )

        faction_adj  = self._FACTION_ADJ.get(signal.dominant_faction, 0.0)

        if signal.faction_tension > 0.7:
            tension_adj = -2.0
        elif signal.faction_tension < 0.3:
            tension_adj = +1.0
        else:
            tension_adj = 0.0

        total = round(
            max(-8.0, min(8.0, deity_adj + autonomy_adj + faction_adj + tension_adj)),
            2
        )

        rationale = (
            f"deity={signal.deity_type}({deity_adj:+.1f}), "
            f"autonomy={signal.city_autonomy_score:.0f}({autonomy_adj:+.2f}), "
            f"faction={signal.dominant_faction}({faction_adj:+.1f}), "
            f"tension={signal.faction_tension:.2f}({tension_adj:+.1f})"
        )

        return ReligiousEthicsModifierResult(
            total_adjustment=total,
            deity_adj=deity_adj,
            autonomy_adj=autonomy_adj,
            faction_adj=faction_adj,
            tension_adj=tension_adj,
            rationale=rationale,
        )


"""
Socioeconomic Mobility & Impact Module (SMIM) v2.1
====================================================
Evaluates actors on socioeconomic justice — who they lifted, who they exploited,
and whether their wealth creation left communities better or worse off.

Source: veritlogicaddon1.md — SMIM v2.1

Axes:
  - Origin Score           : Birth conditions → current wealth trajectory
  - Mobility Impact        : Employment created, wages, communities built
  - Philanthropic Impact   : Real vs self-serving/tax-driven philanthropy
  - Harmful Wealth Use     : Exploitation, pollution, labor abuse, displacement
  - Obfuscation Tactics    : Offshore/shell use deducted from transparency

WEA (Wealth Ethics Axis): x1.2 weight — primary ethical axis in ESA integration
SJF (Socioeconomic Justice Factor): ±25% final adjustment based on systemic context

Final SMIM Score: 0–100 (higher = more positive socioeconomic impact)

Cross-integration:
  - ESA                : feeds wealth_ethics_axis (WEA), structural_reform,
                         wealth_redistribution, labor_exploitation modifiers
  - financial_systems  : WFI and obfuscation_tactics feed harmful_wealth_use
  - Politigon CCHI     : donor capture as negative mobility impact modifier
  - ZNIE               : community exploitation weight → SMIM harmful axis
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class SMIMAxes:
    """Raw axis inputs (0–10 each, higher = more positive)."""
    origin_score:         float = 5.0   # 0=born ultra-wealthy, 10=truly self-made from poverty
    mobility_impact:      float = 5.0   # 0=no jobs/communities, 10=massive positive employment
    philanthropic_impact: float = 5.0   # 0=all self-serving, 10=genuinely transformative
    harmful_wealth_use:   float = 5.0   # 0=extreme harm, 10=no documented harm
    transparency_score:   float = 5.0   # 0=max obfuscation, 10=fully transparent

    def to_dict(self) -> dict:
        return {
            "origin_score":         self.origin_score,
            "mobility_impact":      self.mobility_impact,
            "philanthropic_impact": self.philanthropic_impact,
            "harmful_wealth_use":   self.harmful_wealth_use,
            "transparency_score":   self.transparency_score,
        }


@dataclass
class SMIMProfile:
    """Full SMIM analysis profile."""
    actor_name:    str
    actor_type:    str   = "individual"  # individual | corporation | institution

    axes:          SMIMAxes = field(default_factory=SMIMAxes)

    raw_score:     float = 0.0    # 0–100 before SJF
    final_score:   float = 0.0    # 0–100 after SJF adjustment
    wea_score:     float = 0.0    # Wealth Ethics Axis (for ESA)
    sjf_factor:    float = 0.0    # ±25% Socioeconomic Justice Factor

    tier:          str   = ""
    esa_modifiers: List[str]      = field(default_factory=list)

    # Cross-system inputs
    wfi_score:     Optional[float] = None   # FININT → obfuscation penalty
    cchi_score:    Optional[float] = None   # Politigon → captured legislator penalty
    obfuscation_count: int         = 0      # from WealthTracker

    def to_dict(self) -> dict:
        return {
            "actor_name":    self.actor_name,
            "actor_type":    self.actor_type,
            "final_score":   round(self.final_score, 2),
            "wea_score":     round(self.wea_score, 2),
            "tier":          self.tier,
            "axes":          self.axes.to_dict(),
            "sjf_factor":    round(self.sjf_factor, 3),
            "esa_modifiers": self.esa_modifiers,
        }


class SMIM:
    """
    Socioeconomic Mobility & Impact Module v2.1.

    Usage::
        smim = SMIM()
        profile = smim.evaluate(
            actor_name="Leon Black",
            axes=SMIMAxes(
                origin_score=2.0,          # born wealthy
                mobility_impact=4.0,       # Apollo creates jobs but under PE pressure
                philanthropic_impact=3.0,  # MoMA donations but Epstein fees
                harmful_wealth_use=2.0,    # LBO asset stripping, layoffs
                transparency_score=2.0,    # offshore, dark money
            ),
            wfi_score=85.0,
            cchi_score=9.4,
        )
        print(profile.final_score, profile.tier)
    """

    _TIERS = [
        (80, 100, "Socioeconomic Champion"),
        (60,  80, "Net Positive Actor"),
        (40,  60, "Mixed Impact"),
        (20,  40, "Net Negative Actor"),
        (0,   20, "Systemic Harm Actor"),
    ]

    def evaluate(
        self,
        actor_name:         str,
        actor_type:         str        = "individual",
        axes:               SMIMAxes   = None,
        wfi_score:          Optional[float] = None,
        cchi_score:         Optional[float] = None,
        obfuscation_count:  int        = 0,
        sjf_context:        str        = "global",  # "western", "developing", "global"
    ) -> SMIMProfile:
        axes = axes or SMIMAxes()
        profile = SMIMProfile(
            actor_name=actor_name,
            actor_type=actor_type,
            axes=axes,
            wfi_score=wfi_score,
            cchi_score=cchi_score,
            obfuscation_count=obfuscation_count,
        )

        # Auto-adjust from cross-system inputs
        if wfi_score and wfi_score > 50:
            axes.transparency_score = max(0, axes.transparency_score - (wfi_score - 50) / 10)
            axes.harmful_wealth_use = max(0, axes.harmful_wealth_use - 1.5)
        if cchi_score and cchi_score > 7.0:
            axes.mobility_impact = max(0, axes.mobility_impact - 2.0)  # captured legislature = bad for mobility
        if obfuscation_count > 0:
            axes.transparency_score = max(0, axes.transparency_score - obfuscation_count)

        # WEA = Wealth Ethics Axis (x1.2 weight)
        wea = (axes.harmful_wealth_use + axes.transparency_score) / 2
        profile.wea_score = wea * 1.2

        # Raw score: weighted composite
        weights = {
            "origin":         0.15,
            "mobility":       0.25,
            "philanthropic":  0.20,
            "harmful":        0.25,   # inverted — high = good (no harm)
            "transparency":   0.15,
        }
        raw = (
            axes.origin_score         * weights["origin"]
            + axes.mobility_impact    * weights["mobility"]
            + axes.philanthropic_impact * weights["philanthropic"]
            + axes.harmful_wealth_use * weights["harmful"]
            + axes.transparency_score * weights["transparency"]
        ) * 10   # scale to 0–100

        # SJF — Socioeconomic Justice Factor (±25%)
        sjf = self._sjf(axes, sjf_context)
        profile.sjf_factor = sjf
        final = max(0, min(100, raw * (1 + sjf)))

        profile.raw_score   = raw
        profile.final_score = final
        profile.tier        = self._tier(final)
        profile.esa_modifiers = self._esa_modifiers(axes, final)

        return profile

    def from_text(self, text: str, actor_name: str, **kwargs) -> SMIMProfile:
        """Heuristic SMIM from text signals (offline mode)."""
        text_lower = text.lower()
        axes = SMIMAxes(
            origin_score         = self._signal_score(text_lower, [
                "self-made", "humble beginnings", "immigrant", "poverty", "scholarship",
            ], invert=False) + self._signal_score(text_lower, [
                "inherited", "family wealth", "trust fund", "dynasty",
            ], invert=True),
            mobility_impact      = self._signal_score(text_lower, [
                "jobs created", "employment", "wages raised", "community investment",
                "workers benefit", "profit sharing",
            ], invert=False),
            philanthropic_impact = self._signal_score(text_lower, [
                "hospital named after", "university donation", "community fund",
                "genuine philanthropy", "housing built",
            ], invert=False) - self._signal_score(text_lower, [
                "tax write-off", "naming rights", "epstein", "vanity project",
            ], invert=False),
            harmful_wealth_use   = 10 - self._signal_score(text_lower, [
                "layoffs", "pollution", "wage theft", "union busting", "exploitation",
                "asset stripping", "displacement", "child labor",
            ], invert=False),
            transparency_score   = 10 - self._signal_score(text_lower, [
                "offshore", "shell company", "dark money", "nominee", "hidden",
                "undisclosed", "secret", "laundering",
            ], invert=False),
        )
        return self.evaluate(actor_name, axes=axes, **kwargs)

    def _signal_score(self, text: str, signals: List[str], invert: bool) -> float:
        hits = sum(1 for s in signals if s in text)
        score = min(hits * 1.5, 10.0)
        return (10 - score) if invert else score

    def _sjf(self, axes: SMIMAxes, context: str) -> float:
        """
        Socioeconomic Justice Factor: ±25% based on systemic context.
        Developing world actors get SJF bonus for mobility impact.
        """
        sjf = 0.0
        if axes.mobility_impact > 7.0:
            sjf += 0.15
        if axes.harmful_wealth_use < 3.0:
            sjf -= 0.20
        if axes.transparency_score < 3.0:
            sjf -= 0.15
        if context == "developing":
            sjf += 0.10   # higher credit for job creation in developing economies
        return max(-0.25, min(0.25, sjf))

    def _tier(self, score: float) -> str:
        for lo, hi, label in self._TIERS:
            if lo <= score <= hi:
                return label
        return "Unknown"

    def _esa_modifiers(self, axes: SMIMAxes, score: float) -> List[str]:
        mods = []
        if axes.harmful_wealth_use < 3.0:
            mods.append("labor_exploitation")
        if axes.transparency_score < 3.0:
            mods.append("financial_opacity")
        if axes.philanthropic_impact > 7.0:
            mods.append("wealth_redistribution")
        if score > 70:
            mods.append("structural_reform")
        if axes.mobility_impact < 2.0:
            mods.append("wage_suppression")
        return mods

    def format_report(self, profile: SMIMProfile) -> str:
        lines = [
            "╔══ SOCIOECONOMIC MOBILITY & IMPACT MODULE ═════════════════════",
            f"║  Actor  : {profile.actor_name} ({profile.actor_type})",
            f"║  Score  : {profile.final_score:.1f}/100  [{profile.tier}]",
            f"║  WEA    : {profile.wea_score:.1f}  (Wealth Ethics Axis)",
            f"║  SJF    : {profile.sjf_factor:+.2f}  (Justice Factor)",
            "╚═══════════════════════════════════════════════════════════════",
            "",
            "AXIS BREAKDOWN (0–10)",
            "─────────────────────",
            f"  Origin Score         : {profile.axes.origin_score:.1f}",
            f"  Mobility Impact      : {profile.axes.mobility_impact:.1f}",
            f"  Philanthropic Impact : {profile.axes.philanthropic_impact:.1f}",
            f"  Harmful Wealth Use   : {profile.axes.harmful_wealth_use:.1f}",
            f"  Transparency         : {profile.axes.transparency_score:.1f}",
        ]
        if profile.esa_modifiers:
            lines += ["", f"ESA MODIFIERS: {', '.join(profile.esa_modifiers)}"]
        return "\n".join(lines)

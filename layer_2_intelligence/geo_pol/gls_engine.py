"""
Geopolitical Logic Score (GLS) Engine — Nation Module.md implementation.

Computes 8 domain scores + composite GLS from a GeopoliticalEntity profile,
using only pure-Python / NumPy (no ZKP / blockchain / TensorFlow deps).

Domains:
  political, economic, military, cultural, technological,
  financial, environmental, social_media

Composite: GLS = weighted mean of 8 domain scores (0–100 each).

Usage::
    from layer_2_intelligence.geo_pol.gls_engine import GLSEngine
    from layer_2_intelligence.geo_pol.nations_registry import UNITED_STATES

    engine = GLSEngine()
    report = engine.score(UNITED_STATES)
    print(report)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .models.entity import GeopoliticalEntity


# ---------------------------------------------------------------------------
# Reference normalisation constants (global maxima used for scaling 0–1)
# ---------------------------------------------------------------------------

_GDP_MAX          = 30_000_000_000_000.0   # $30T
_GDP_CAP_MAX      = 200_000.0              # $200k per capita
_MIL_EXP_MAX      = 1_000_000_000_000.0   # $1T
_PERSONNEL_MAX    = 3_000_000.0            # 3M troops
_CYBER_RANK_MAX   = 100.0
_LIFE_EXP_MAX     = 90.0
_INFLATION_REF    = 5.0                    # >5% = high risk
_UNEMPLOYMENT_REF = 10.0                   # >10% = high risk

# Domain weights for composite GLS
_DOMAIN_WEIGHTS: Dict[str, float] = {
    "political":     0.18,
    "economic":      0.18,
    "military":      0.14,
    "cultural":      0.12,
    "technological": 0.13,
    "financial":     0.11,
    "environmental": 0.08,
    "social":        0.06,
}

_WATER_STRESS_MAP = {"Low": 0.9, "Low-Medium": 0.75, "Medium": 0.55,
                     "Medium-High": 0.35, "High": 0.15, "Extremely High": 0.05}


# ---------------------------------------------------------------------------
# Result dataclasses
# ---------------------------------------------------------------------------

@dataclass
class GLSDomainScore:
    domain: str
    score: float          # 0–100
    components: Dict[str, float] = field(default_factory=dict)
    notes: List[str]      = field(default_factory=list)


@dataclass
class ScenarioPrediction:
    label: str
    probability: float    # 0–1
    confidence_band: float  # ± value


@dataclass
class GLSReport:
    entity_name: str
    gls_score: float                          # 0–100 composite
    gls_band: str                             # Superpower / Major Power / ...
    domains: Dict[str, GLSDomainScore]
    scenario_predictions: List[ScenarioPrediction]
    strengths: List[str]
    vulnerabilities: List[str]

    def __str__(self) -> str:
        lines = [
            f"=== GLS Report: {self.entity_name} ===",
            f"Composite GLS Score : {self.gls_score:.1f} / 100  [{self.gls_band}]",
            "",
            "Domain Scores:",
        ]
        for domain, ds in self.domains.items():
            lines.append(f"  {domain:<16}: {ds.score:>5.1f}/100")
        lines += ["", "Scenario Predictions:"]
        for sp in self.scenario_predictions:
            pct = sp.probability * 100
            lines.append(f"  {sp.label}: {pct:.0f}% (±{sp.confidence_band*100:.0f}%)")
        lines += ["", "Strengths:"]
        for s in self.strengths:
            lines.append(f"  + {s}")
        lines += ["Vulnerabilities:"]
        for v in self.vulnerabilities:
            lines.append(f"  ! {v}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class GLSEngine:
    """
    Geopolitical Logic Score Engine.

    Computes 8-domain scores from GeopoliticalEntity profile data using
    heuristic formula chains derived from Nation Module.md §Feature Engineering.
    """

    def score(self, entity: GeopoliticalEntity) -> GLSReport:
        domains: Dict[str, GLSDomainScore] = {
            "political":     self._political(entity),
            "economic":      self._economic(entity),
            "military":      self._military(entity),
            "cultural":      self._cultural(entity),
            "technological": self._technological(entity),
            "financial":     self._financial(entity),
            "environmental": self._environmental(entity),
            "social":        self._social(entity),
        }

        gls = sum(
            _DOMAIN_WEIGHTS[d] * ds.score
            for d, ds in domains.items()
        )
        gls = round(max(0.0, min(100.0, gls)), 2)

        band = self._band(gls)
        strengths, vulnerabilities = self._narrative(domains)
        scenarios = self._scenarios(entity, domains)

        return GLSReport(
            entity_name=entity.name,
            gls_score=gls,
            gls_band=band,
            domains=domains,
            scenario_predictions=scenarios,
            strengths=strengths,
            vulnerabilities=vulnerabilities,
        )

    # ------------------------------------------------------------------ #
    # Domain scorers                                                       #
    # ------------------------------------------------------------------ #

    def _political(self, e: GeopoliticalEntity) -> GLSDomainScore:
        psi   = _norm(e.political_stability_index or 50.0, 0.0, 100.0)
        n_al  = _norm(len(e.major_alliances or []), 0, 10)
        # Proxy corruption via Gini (high inequality → lower governance quality)
        gini  = e.gini_coefficient or 40.0
        gov   = 1.0 - _norm(gini, 20.0, 70.0)

        score = (psi * 0.45 + n_al * 0.30 + gov * 0.25) * 100
        return GLSDomainScore(
            domain="political",
            score=round(score, 2),
            components={"psi": psi, "alliance_count": n_al, "governance": gov},
        )

    def _economic(self, e: GeopoliticalEntity) -> GLSDomainScore:
        gdp_p = _norm(e.gdp or 0, 0, _GDP_MAX)
        grow  = _norm(max(0.0, (e.gdp_growth_rate or 2.0)), 0, 8.0)
        unemp = 1.0 - _norm(e.unemployment_rate or 5.0, 0, _UNEMPLOYMENT_REF)
        eq    = 1.0 - _norm(e.gini_coefficient or 40.0, 20.0, 70.0)

        score = (gdp_p * 0.40 + grow * 0.20 + unemp * 0.20 + eq * 0.20) * 100
        return GLSDomainScore(
            domain="economic",
            score=round(score, 2),
            components={"gdp_power": gdp_p, "growth": grow, "employment": unemp, "equity": eq},
        )

    def _military(self, e: GeopoliticalEntity) -> GLSDomainScore:
        mil_exp   = _norm(e.military_expenditure or 0, 0, _MIL_EXP_MAX)
        personnel = _norm(e.active_military_personnel or 0, 0, _PERSONNEL_MAX)
        nuke      = 0.15 if e.nuclear_capability else 0.0
        cyber_r   = e.cyber_defense_ranking or 50
        cyber     = 1.0 - _norm(cyber_r, 1, _CYBER_RANK_MAX)   # rank 1 = best

        score = (mil_exp * 0.40 + personnel * 0.20 + nuke + cyber * 0.25) * 100
        return GLSDomainScore(
            domain="military",
            score=round(score, 2),
            components={"mil_expenditure": mil_exp, "personnel": personnel,
                        "nuclear": nuke, "cyber_defense": cyber},
        )

    def _cultural(self, e: GeopoliticalEntity) -> GLSDomainScore:
        # gini again as a friction proxy (higher inequality → more cultural friction)
        gini    = e.gini_coefficient or 40.0
        low_fric = 1.0 - _norm(gini, 20.0, 70.0)
        internet = e.internet_penetration or 0.5
        lit      = e.literacy_rate or 0.8
        div      = len(e.major_religions or []) / 5.0    # diversity proxy, cap at 1

        score = (div * 0.25 + low_fric * 0.30 + internet * 0.25 + lit * 0.20) * 100
        return GLSDomainScore(
            domain="cultural",
            score=round(score, 2),
            components={"diversity": div, "low_friction": low_fric,
                        "internet": internet, "literacy": lit},
        )

    def _technological(self, e: GeopoliticalEntity) -> GLSDomainScore:
        internet = e.internet_penetration or 0.5
        hdi      = e.human_development_index or 0.7
        cyber_r  = e.cyber_defense_ranking or 50
        cyber    = 1.0 - _norm(cyber_r, 1, _CYBER_RANK_MAX)

        score = (internet * 0.30 + hdi * 0.30 + cyber * 0.40) * 100
        return GLSDomainScore(
            domain="technological",
            score=round(score, 2),
            components={"internet": internet, "hdi": hdi, "cyber_rank": cyber},
        )

    def _financial(self, e: GeopoliticalEntity) -> GLSDomainScore:
        gdp_cap = _norm(e.gdp_per_capita or 10000, 0, _GDP_CAP_MAX)
        infl    = 1.0 - _norm(e.inflation_rate or 3.0, 0, _INFLATION_REF)
        crypto  = e.crypto_adoption_index or 0.3

        score = (gdp_cap * 0.45 + infl * 0.35 + crypto * 0.20) * 100
        return GLSDomainScore(
            domain="financial",
            score=round(score, 2),
            components={"gdp_per_capita": gdp_cap, "low_inflation": infl, "crypto": crypto},
        )

    def _environmental(self, e: GeopoliticalEntity) -> GLSDomainScore:
        water_str = e.water_stress_level or "Medium"
        water_s   = _WATER_STRESS_MAP.get(water_str, 0.5)
        hdi       = e.human_development_index or 0.7
        renew_pct = e.energy_sources.get("Renewables", 10) / 100.0

        score = (water_s * 0.35 + hdi * 0.35 + renew_pct * 0.30) * 100
        return GLSDomainScore(
            domain="environmental",
            score=round(score, 2),
            components={"water_security": water_s, "hdi": hdi, "renewables": renew_pct},
        )

    def _social(self, e: GeopoliticalEntity) -> GLSDomainScore:
        internet = e.internet_penetration or 0.5
        lit      = e.literacy_rate or 0.8
        life_exp = _norm(e.life_expectancy or 72.0, 40.0, _LIFE_EXP_MAX)

        score = (internet * 0.30 + lit * 0.30 + life_exp * 0.40) * 100
        return GLSDomainScore(
            domain="social",
            score=round(score, 2),
            components={"internet": internet, "literacy": lit, "life_expectancy": life_exp},
        )

    # ------------------------------------------------------------------ #
    # Scenario predictions (heuristic)                                    #
    # ------------------------------------------------------------------ #

    def _scenarios(
        self, e: GeopoliticalEntity, domains: Dict[str, GLSDomainScore]
    ) -> List[ScenarioPrediction]:
        eco  = domains["economic"].score / 100
        mil  = domains["military"].score / 100
        tech = domains["technological"].score / 100
        pol  = domains["political"].score / 100

        n_rivals = sum(1 for p in (e.trade_partners or [])
                       if p in {"China", "Russia", "Iran", "North Korea"})

        trade_war   = max(0.1, min(0.9, 0.3 + 0.1 * n_rivals + (1 - eco) * 0.3))
        cyber_esc   = max(0.1, min(0.9, 0.3 + (1 - tech) * 0.3 + (e.cyber_attack_frequency or 0) / 2000))
        climate_mig = max(0.1, min(0.9, 0.5 - (domains["environmental"].score / 200)))
        coup_risk   = max(0.02, min(0.5, (1 - pol) * 0.5 * (1 - mil * 0.3)))

        return [
            ScenarioPrediction("Trade War Escalation",        round(trade_war, 3),   0.04),
            ScenarioPrediction("Cyberattack Escalation",      round(cyber_esc, 3),   0.05),
            ScenarioPrediction("Climate Migration Surge",     round(climate_mig, 3), 0.05),
            ScenarioPrediction("Internal Stability Crisis",   round(coup_risk, 3),   0.03),
        ]

    # ------------------------------------------------------------------ #
    # Narrative helpers                                                   #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _band(gls: float) -> str:
        if gls >= 80: return "Superpower"
        if gls >= 65: return "Major Power"
        if gls >= 50: return "Regional Power"
        if gls >= 35: return "Minor Power"
        return "Fragile State"

    @staticmethod
    def _narrative(
        domains: Dict[str, GLSDomainScore]
    ) -> tuple:
        strengths = []
        vulns     = []
        for domain, ds in sorted(domains.items(), key=lambda x: -x[1].score):
            if ds.score >= 70:
                strengths.append(f"{domain.title()} ({ds.score:.0f}/100)")
            elif ds.score < 45:
                vulns.append(f"{domain.title()} ({ds.score:.0f}/100) — below threshold")
        return strengths, vulns


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _norm(val: float, lo: float, hi: float) -> float:
    """Normalise val into [0, 1] against [lo, hi]."""
    if hi <= lo:
        return 0.5
    return max(0.0, min(1.0, (val - lo) / (hi - lo)))

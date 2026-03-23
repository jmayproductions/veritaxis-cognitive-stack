"""
Nation Fingerprint Template (NFT) v1.0
Layer 2 Intelligence — M-189

Spec source: MODULE_REGISTRY.md M-189, nations.md, Nation Module.md

37-component nation profiling system:
  Governance (8) · Economy (7) · Military (5) · Culture (5) · Media (4) ·
  Demographics (4) · Alliances (4)

Also includes POMDP / Bayesian country models for 12+ nations,
consumed by geo_pol (M-011) and GPE (M-182) in Stack AB.

Cross-hooks: M-011 geo_pol, M-168 PAI, M-010 economics_core, M-012 psych_module
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 37 Component definitions
# ---------------------------------------------------------------------------

GOVERNANCE_COMPONENTS = [
    "democracy_index",          # 0-10 (EIU scale)
    "rule_of_law",              # 0-10
    "corruption_perception",    # 0-100 (CPI, inverted — higher = less corrupt)
    "press_freedom",            # 0-100 (RSF index)
    "judicial_independence",    # 0-10
    "electoral_integrity",      # 0-10
    "state_capacity",           # 0-10
    "civil_liberties",          # 0-10
]

ECONOMY_COMPONENTS = [
    "gdp_per_capita_usd",       # raw USD
    "gini_coefficient",         # 0-1
    "gdp_growth_rate",          # % YoY
    "debt_to_gdp",              # 0-1 (fraction)
    "trade_openness",           # 0-1
    "economic_complexity",      # ECI: -2 to +2 mapped to 0-10
    "inflation_rate",           # % YoY
]

MILITARY_COMPONENTS = [
    "military_expenditure_pct_gdp",  # %
    "nuclear_capability",            # 0 = none, 1 = confirmed
    "force_projection",              # 0-10 (global reach)
    "cyber_capability",              # 0-10
    "alliance_strength",             # 0-10 (NATO/SCO/AU membership weight)
]

CULTURE_COMPONENTS = [
    "collectivism_index",       # 0-10 (Hofstede individualism inverted)
    "religiosity_index",        # 0-10
    "ethnic_fractionalization", # 0-1 (Fearon & Laitin)
    "soft_power_index",         # 0-10
    "innovation_index",         # 0-100 (GII)
]

MEDIA_COMPONENTS = [
    "state_media_control",      # 0-10 (0=free, 10=total control)
    "internet_freedom",         # 0-100 (Freedom House)
    "disinformation_risk",      # 0-10
    "foreign_media_penetration",# 0-10
]

DEMOGRAPHICS_COMPONENTS = [
    "population_mn",            # millions
    "median_age",               # years
    "urbanization_rate",        # 0-1
    "youth_bulge",              # 0-1 (fraction under 25)
]

ALLIANCE_COMPONENTS = [
    "nato_membership",          # bool → 0/1
    "brics_membership",         # bool → 0/1
    "us_alliance_score",        # 0-10
    "china_alignment_score",    # 0-10
]

# --- Wave 27 additions (nations.md) ---

ENERGY_COMPONENTS = [
    "energy_self_sufficiency",  # 0-1 (net exporter=1, fully import-dependent=0)
    "critical_material_risk",   # 0-10 (rare earth / mineral vulnerability)
    "fossil_fuel_dependence",   # 0-1 (share of primary energy from fossils)
]

ENVIRONMENT_COMPONENTS = [
    "nd_gain_score",            # 0-100 (Notre Dame Global Adaptation Index)
    "carbon_emissions_per_cap", # tCO2/capita (raw; normalised to 20t)
    "water_stress",             # 0-1 (1 = extreme water stress; Aqueduct)
]

HEALTH_COMPONENTS = [
    "healthcare_index",         # 0-100 (WHO / Legatum Health Pillar)
    "pandemic_preparedness",    # 0-100 (GHS Index)
    "life_expectancy_norm",     # 0-1 (life_expectancy_years / 90)
]

FINANCIAL_INTEL_COMPONENTS = [
    "capital_flight_rate",      # 0-1 (fraction of GDP leaving illicitly p.a.)
    "tax_haven_usage",          # 0-10 (0=transparent, 10=heavy offshore use)
    "illicit_flow_index",       # 0-10 (GFI estimates; money laundering / hawala)
    "lobbying_transparency",    # 0-1 (1=fully disclosed; OECD/openFEC basis)
]

INFORMATION_WARFARE_COMPONENTS = [
    "iw_capability",            # 0-10 (offensive information warfare capability)
    "disinformation_export",    # 0-10 (volume of state-linked disinfo exported)
    "narrative_control_score",  # 0-10 (domestic narrative monopoly)
]

DIASPORA_COMPONENTS = [
    "diaspora_network_size",    # 0-1 (diaspora_mn / population_mn; capped at 1)
    "remittance_dependence",    # 0-1 (remittances / GDP)
]

ALL_COMPONENTS = (
    GOVERNANCE_COMPONENTS +
    ECONOMY_COMPONENTS +
    MILITARY_COMPONENTS +
    CULTURE_COMPONENTS +
    MEDIA_COMPONENTS +
    DEMOGRAPHICS_COMPONENTS +
    ALLIANCE_COMPONENTS +
    ENERGY_COMPONENTS +
    ENVIRONMENT_COMPONENTS +
    HEALTH_COMPONENTS +
    FINANCIAL_INTEL_COMPONENTS +
    INFORMATION_WARFARE_COMPONENTS +
    DIASPORA_COMPONENTS
)
assert len(ALL_COMPONENTS) == 55, f"Expected 55 components, got {len(ALL_COMPONENTS)}"


# ---------------------------------------------------------------------------
# Nation Fingerprint
# ---------------------------------------------------------------------------

@dataclass
class NationFingerprint:
    """
    55-component normalized nation profile (Wave 27 — nations.md).
    Components: Governance(8) · Economy(7) · Military(5) · Culture(5) ·
    Media(4) · Demographics(4) · Alliances(4) · Energy(3) · Environment(3) ·
    Health(3) · FinancialIntel(4) · InfoWarfare(3) · Diaspora(2)
    All values normalised to [0, 1] for comparison.
    """
    nation_id: str
    name: str
    region: str

    # Raw component values (37 entries in ALL_COMPONENTS order)
    components: Dict[str, float] = field(default_factory=dict)

    # POMDP / Bayesian state (optional — populated by NationProfiler)
    stability_probability: float = 0.5    # P(stable) from POMDP belief state
    aggression_probability: float = 0.2   # P(aggressive) from POMDP
    alignment_vector: Dict[str, float] = field(default_factory=dict)  # ally_id → 0-1

    def __post_init__(self):
        missing = [c for c in ALL_COMPONENTS if c not in self.components]
        for m in missing:
            self.components[m] = 0.0

    @property
    def normalized_vector(self) -> List[float]:
        """Return components in canonical order, each 0-1."""
        return [self._normalize(k, self.components.get(k, 0.0)) for k in ALL_COMPONENTS]

    @staticmethod
    def _normalize(key: str, value: float) -> float:
        scales = {
            "democracy_index": 10.0,
            "rule_of_law": 10.0,
            "corruption_perception": 100.0,
            "press_freedom": 100.0,
            "judicial_independence": 10.0,
            "electoral_integrity": 10.0,
            "state_capacity": 10.0,
            "civil_liberties": 10.0,
            "gdp_per_capita_usd": 80_000.0,
            "gini_coefficient": 1.0,
            "gdp_growth_rate": 15.0,
            "debt_to_gdp": 3.0,
            "trade_openness": 1.0,
            "economic_complexity": 10.0,
            "inflation_rate": 50.0,
            "military_expenditure_pct_gdp": 10.0,
            "nuclear_capability": 1.0,
            "force_projection": 10.0,
            "cyber_capability": 10.0,
            "alliance_strength": 10.0,
            "collectivism_index": 10.0,
            "religiosity_index": 10.0,
            "ethnic_fractionalization": 1.0,
            "soft_power_index": 10.0,
            "innovation_index": 100.0,
            "state_media_control": 10.0,
            "internet_freedom": 100.0,
            "disinformation_risk": 10.0,
            "foreign_media_penetration": 10.0,
            "population_mn": 1_500.0,
            "median_age": 60.0,
            "urbanization_rate": 1.0,
            "youth_bulge": 1.0,
            "nato_membership": 1.0,
            "brics_membership": 1.0,
            "us_alliance_score": 10.0,
            "china_alignment_score": 10.0,
            # Energy
            "energy_self_sufficiency": 1.0,
            "critical_material_risk": 10.0,
            "fossil_fuel_dependence": 1.0,
            # Environment
            "nd_gain_score": 100.0,
            "carbon_emissions_per_cap": 20.0,
            "water_stress": 1.0,
            # Health
            "healthcare_index": 100.0,
            "pandemic_preparedness": 100.0,
            "life_expectancy_norm": 1.0,
            # Financial intelligence
            "capital_flight_rate": 1.0,
            "tax_haven_usage": 10.0,
            "illicit_flow_index": 10.0,
            "lobbying_transparency": 1.0,
            # Information warfare
            "iw_capability": 10.0,
            "disinformation_export": 10.0,
            "narrative_control_score": 10.0,
            # Diaspora
            "diaspora_network_size": 1.0,
            "remittance_dependence": 1.0,
        }
        scale = scales.get(key, 10.0)
        return max(0.0, min(1.0, value / scale))

    @property
    def governance_score(self) -> float:
        return statistics.mean(
            self._normalize(k, self.components.get(k, 0.0))
            for k in GOVERNANCE_COMPONENTS
        )

    @property
    def fragility_index(self) -> float:
        """Higher = more fragile. Combines low governance + high gini + low state capacity."""
        g = 1.0 - self.governance_score
        gini = self.components.get("gini_coefficient", 0.4)
        cap  = 1.0 - self._normalize("state_capacity", self.components.get("state_capacity", 5.0))
        return min(1.0, g * 0.50 + gini * 0.30 + cap * 0.20)

    @property
    def energy_security_score(self) -> float:
        """0-1: higher = more energy secure (self-sufficient, low fossil dependence, low material risk)."""
        ess  = self._normalize("energy_self_sufficiency", self.components.get("energy_self_sufficiency", 0.5))
        cmr  = 1.0 - self._normalize("critical_material_risk", self.components.get("critical_material_risk", 5.0))
        ffd  = 1.0 - self._normalize("fossil_fuel_dependence", self.components.get("fossil_fuel_dependence", 0.7))
        return (ess * 0.45 + cmr * 0.30 + ffd * 0.25)

    @property
    def environmental_risk_score(self) -> float:
        """0-1: higher = greater climate/environmental vulnerability."""
        nd   = 1.0 - self._normalize("nd_gain_score", self.components.get("nd_gain_score", 50.0))
        co2  = self._normalize("carbon_emissions_per_cap", self.components.get("carbon_emissions_per_cap", 5.0))
        ws   = self._normalize("water_stress", self.components.get("water_stress", 0.3))
        return (nd * 0.45 + co2 * 0.25 + ws * 0.30)

    @property
    def health_security_score(self) -> float:
        """0-1: higher = stronger health/biosecurity posture."""
        hi  = self._normalize("healthcare_index", self.components.get("healthcare_index", 60.0))
        pp  = self._normalize("pandemic_preparedness", self.components.get("pandemic_preparedness", 50.0))
        le  = self._normalize("life_expectancy_norm", self.components.get("life_expectancy_norm", 0.8))
        return (hi * 0.40 + pp * 0.35 + le * 0.25)

    @property
    def financial_opacity_score(self) -> float:
        """0-1: higher = more opaque/illicit financial behaviour."""
        cf  = self._normalize("capital_flight_rate", self.components.get("capital_flight_rate", 0.05))
        th  = self._normalize("tax_haven_usage", self.components.get("tax_haven_usage", 3.0))
        il  = self._normalize("illicit_flow_index", self.components.get("illicit_flow_index", 3.0))
        lt  = 1.0 - self._normalize("lobbying_transparency", self.components.get("lobbying_transparency", 0.5))
        return (cf * 0.25 + th * 0.30 + il * 0.30 + lt * 0.15)

    @property
    def iw_threat_score(self) -> float:
        """0-1: higher = greater information warfare threat projection."""
        iw  = self._normalize("iw_capability", self.components.get("iw_capability", 3.0))
        de  = self._normalize("disinformation_export", self.components.get("disinformation_export", 3.0))
        nc  = self._normalize("narrative_control_score", self.components.get("narrative_control_score", 5.0))
        return (iw * 0.40 + de * 0.35 + nc * 0.25)


# ---------------------------------------------------------------------------
# POMDP Belief State (per nation)
# ---------------------------------------------------------------------------

@dataclass
class POMDPState:
    """
    Hidden state for a nation: (Stable, Unstable, Aggressive, Collapsing)
    Transition probabilities updated via Bayesian sequential updating.
    """
    STATES = ("Stable", "Unstable", "Aggressive", "Collapsing")

    belief: Dict[str, float] = field(default_factory=lambda: {
        "Stable": 0.60, "Unstable": 0.25, "Aggressive": 0.10, "Collapsing": 0.05
    })

    # Transition matrix T[s][s'] = P(s'|s)
    transition: Dict[str, Dict[str, float]] = field(default_factory=lambda: {
        "Stable":     {"Stable": 0.85, "Unstable": 0.10, "Aggressive": 0.04, "Collapsing": 0.01},
        "Unstable":   {"Stable": 0.20, "Unstable": 0.50, "Aggressive": 0.20, "Collapsing": 0.10},
        "Aggressive": {"Stable": 0.10, "Unstable": 0.20, "Aggressive": 0.60, "Collapsing": 0.10},
        "Collapsing": {"Stable": 0.05, "Unstable": 0.15, "Aggressive": 0.10, "Collapsing": 0.70},
    })

    def predict(self) -> Dict[str, float]:
        """One-step belief prediction via T."""
        new_belief: Dict[str, float] = {s: 0.0 for s in self.STATES}
        for s, p_s in self.belief.items():
            for s_prime, p_t in self.transition[s].items():
                new_belief[s_prime] += p_s * p_t
        return new_belief

    def update(self, observation: str, observation_model: Dict[str, float]) -> None:
        """
        Bayesian update: b'(s) ∝ O(o|s) × Σ T(s|s') × b(s')
        observation_model: {state → P(observation | state)}
        """
        predicted = self.predict()
        unnorm = {s: observation_model.get(s, 0.1) * predicted[s] for s in self.STATES}
        total = sum(unnorm.values()) or 1.0
        self.belief = {s: v / total for s, v in unnorm.items()}

    @property
    def most_likely_state(self) -> str:
        return max(self.belief, key=self.belief.__getitem__)

    @property
    def stability_prob(self) -> float:
        return self.belief.get("Stable", 0.0)

    @property
    def aggression_prob(self) -> float:
        return self.belief.get("Aggressive", 0.0) + self.belief.get("Collapsing", 0.0) * 0.5


# ---------------------------------------------------------------------------
# Pre-built POMDP models for 12 nations
# ---------------------------------------------------------------------------

_DEFAULT_BELIEFS: Dict[str, Dict[str, float]] = {
    "USA": {"Stable": 0.65, "Unstable": 0.25, "Aggressive": 0.08, "Collapsing": 0.02},
    "CHINA": {"Stable": 0.70, "Unstable": 0.18, "Aggressive": 0.10, "Collapsing": 0.02},
    "RUSSIA": {"Stable": 0.35, "Unstable": 0.25, "Aggressive": 0.35, "Collapsing": 0.05},
    "ISRAEL": {"Stable": 0.50, "Unstable": 0.25, "Aggressive": 0.22, "Collapsing": 0.03},
    "UK": {"Stable": 0.60, "Unstable": 0.30, "Aggressive": 0.07, "Collapsing": 0.03},
    "FRANCE": {"Stable": 0.60, "Unstable": 0.28, "Aggressive": 0.10, "Collapsing": 0.02},
    "INDIA": {"Stable": 0.55, "Unstable": 0.28, "Aggressive": 0.14, "Collapsing": 0.03},
    "BRAZIL": {"Stable": 0.45, "Unstable": 0.35, "Aggressive": 0.12, "Collapsing": 0.08},
    "EGYPT": {"Stable": 0.40, "Unstable": 0.35, "Aggressive": 0.18, "Collapsing": 0.07},
    "ETHIOPIA": {"Stable": 0.30, "Unstable": 0.40, "Aggressive": 0.20, "Collapsing": 0.10},
    "IRAN": {"Stable": 0.35, "Unstable": 0.30, "Aggressive": 0.28, "Collapsing": 0.07},
    "SAUDI": {"Stable": 0.55, "Unstable": 0.25, "Aggressive": 0.15, "Collapsing": 0.05},
}


def build_nation_pomdp(nation_id: str) -> POMDPState:
    """Return a pre-calibrated POMDP belief state for a known nation."""
    belief = _DEFAULT_BELIEFS.get(nation_id.upper())
    if belief is None:
        return POMDPState()
    return POMDPState(belief=dict(belief))


# ---------------------------------------------------------------------------
# Pre-built NationFingerprints for 12 nations
# ---------------------------------------------------------------------------

def _fp(nation_id: str, name: str, region: str, **comps) -> NationFingerprint:
    return NationFingerprint(nation_id=nation_id, name=name, region=region, components=comps)


NATION_PROFILES: Dict[str, NationFingerprint] = {
    "USA": _fp("USA", "United States", "North America",
        democracy_index=7.9, rule_of_law=7.5, corruption_perception=67,
        press_freedom=73, judicial_independence=7.0, electoral_integrity=6.5,
        state_capacity=8.5, civil_liberties=8.0,
        gdp_per_capita_usd=76_000, gini_coefficient=0.41, gdp_growth_rate=2.5,
        debt_to_gdp=1.23, trade_openness=0.27, economic_complexity=8.5, inflation_rate=3.2,
        military_expenditure_pct_gdp=3.5, nuclear_capability=1, force_projection=10,
        cyber_capability=10, alliance_strength=10,
        collectivism_index=3.0, religiosity_index=5.0, ethnic_fractionalization=0.49,
        soft_power_index=8.5, innovation_index=61,
        state_media_control=2.0, internet_freedom=76, disinformation_risk=6.5,
        foreign_media_penetration=4.0,
        population_mn=335, median_age=38.5, urbanization_rate=0.83, youth_bulge=0.33,
        nato_membership=1, brics_membership=0, us_alliance_score=10, china_alignment_score=2,
        # Wave 27
        energy_self_sufficiency=0.95, critical_material_risk=6.0, fossil_fuel_dependence=0.80,
        nd_gain_score=60, carbon_emissions_per_cap=15.5, water_stress=0.35,
        healthcare_index=72, pandemic_preparedness=83, life_expectancy_norm=0.86,
        capital_flight_rate=0.02, tax_haven_usage=4.0, illicit_flow_index=3.5, lobbying_transparency=0.7,
        iw_capability=9.5, disinformation_export=5.0, narrative_control_score=5.5,
        diaspora_network_size=0.13, remittance_dependence=0.01,
    ),
    "CHINA": _fp("CHINA", "China", "East Asia",
        democracy_index=1.9, rule_of_law=4.5, corruption_perception=42,
        press_freedom=23, judicial_independence=2.0, electoral_integrity=1.5,
        state_capacity=8.0, civil_liberties=2.0,
        gdp_per_capita_usd=13_700, gini_coefficient=0.47, gdp_growth_rate=4.5,
        debt_to_gdp=0.77, trade_openness=0.37, economic_complexity=7.5, inflation_rate=0.5,
        military_expenditure_pct_gdp=1.6, nuclear_capability=1, force_projection=8,
        cyber_capability=9, alliance_strength=7,
        collectivism_index=8.0, religiosity_index=2.0, ethnic_fractionalization=0.17,
        soft_power_index=5.5, innovation_index=57,
        state_media_control=9.5, internet_freedom=10, disinformation_risk=9.0,
        foreign_media_penetration=1.0,
        population_mn=1_410, median_age=39.0, urbanization_rate=0.65, youth_bulge=0.25,
        nato_membership=0, brics_membership=1, us_alliance_score=1, china_alignment_score=10,
        # Wave 27
        energy_self_sufficiency=0.70, critical_material_risk=3.0, fossil_fuel_dependence=0.85,
        nd_gain_score=50, carbon_emissions_per_cap=8.0, water_stress=0.60,
        healthcare_index=65, pandemic_preparedness=52, life_expectancy_norm=0.84,
        capital_flight_rate=0.06, tax_haven_usage=6.0, illicit_flow_index=6.5, lobbying_transparency=0.2,
        iw_capability=9.0, disinformation_export=9.5, narrative_control_score=9.5,
        diaspora_network_size=0.04, remittance_dependence=0.00,
    ),
    "RUSSIA": _fp("RUSSIA", "Russia", "Eastern Europe / Central Asia",
        democracy_index=2.2, rule_of_law=3.0, corruption_perception=26,
        press_freedom=22, judicial_independence=2.0, electoral_integrity=1.5,
        state_capacity=6.5, civil_liberties=2.5,
        gdp_per_capita_usd=12_000, gini_coefficient=0.36, gdp_growth_rate=2.2,
        debt_to_gdp=0.20, trade_openness=0.45, economic_complexity=5.5, inflation_rate=7.0,
        military_expenditure_pct_gdp=4.1, nuclear_capability=1, force_projection=9,
        cyber_capability=9, alliance_strength=6,
        collectivism_index=7.0, religiosity_index=5.5, ethnic_fractionalization=0.25,
        soft_power_index=4.5, innovation_index=46,
        state_media_control=9.0, internet_freedom=21, disinformation_risk=9.5,
        foreign_media_penetration=2.0,
        population_mn=145, median_age=40.5, urbanization_rate=0.75, youth_bulge=0.22,
        nato_membership=0, brics_membership=1, us_alliance_score=1, china_alignment_score=7,
        # Wave 27
        energy_self_sufficiency=1.0, critical_material_risk=2.0, fossil_fuel_dependence=0.90,
        nd_gain_score=44, carbon_emissions_per_cap=11.0, water_stress=0.15,
        healthcare_index=55, pandemic_preparedness=44, life_expectancy_norm=0.78,
        capital_flight_rate=0.10, tax_haven_usage=7.5, illicit_flow_index=8.0, lobbying_transparency=0.1,
        iw_capability=9.5, disinformation_export=10.0, narrative_control_score=9.0,
        diaspora_network_size=0.06, remittance_dependence=0.02,
    ),
    "ISRAEL": _fp("ISRAEL", "Israel", "Middle East",
        democracy_index=7.8, rule_of_law=7.0, corruption_perception=64,
        press_freedom=62, judicial_independence=6.5, electoral_integrity=7.0,
        state_capacity=8.0, civil_liberties=7.5,
        gdp_per_capita_usd=54_000, gini_coefficient=0.39, gdp_growth_rate=2.0,
        debt_to_gdp=0.62, trade_openness=0.58, economic_complexity=8.0, inflation_rate=3.5,
        military_expenditure_pct_gdp=5.3, nuclear_capability=1, force_projection=6,
        cyber_capability=9, alliance_strength=8,
        collectivism_index=5.0, religiosity_index=6.5, ethnic_fractionalization=0.36,
        soft_power_index=5.5, innovation_index=62,
        state_media_control=3.5, internet_freedom=72, disinformation_risk=6.0,
        foreign_media_penetration=5.5,
        population_mn=9.5, median_age=30.0, urbanization_rate=0.93, youth_bulge=0.36,
        nato_membership=0, brics_membership=0, us_alliance_score=9.5, china_alignment_score=3,
        # Wave 27
        energy_self_sufficiency=0.55, critical_material_risk=7.0, fossil_fuel_dependence=0.65,
        nd_gain_score=58, carbon_emissions_per_cap=7.5, water_stress=0.80,
        healthcare_index=77, pandemic_preparedness=68, life_expectancy_norm=0.91,
        capital_flight_rate=0.03, tax_haven_usage=4.5, illicit_flow_index=3.0, lobbying_transparency=0.6,
        iw_capability=8.5, disinformation_export=6.5, narrative_control_score=7.0,
        diaspora_network_size=0.80, remittance_dependence=0.02,
    ),
    "UK": _fp("UK", "United Kingdom", "Western Europe",
        democracy_index=8.3, rule_of_law=8.0, corruption_perception=73,
        press_freedom=82, judicial_independence=8.0, electoral_integrity=8.0,
        state_capacity=8.0, civil_liberties=8.5,
        gdp_per_capita_usd=46_000, gini_coefficient=0.35, gdp_growth_rate=0.8,
        debt_to_gdp=1.01, trade_openness=0.62, economic_complexity=8.0, inflation_rate=4.0,
        military_expenditure_pct_gdp=2.3, nuclear_capability=1, force_projection=7,
        cyber_capability=8, alliance_strength=9,
        collectivism_index=3.5, religiosity_index=4.0, ethnic_fractionalization=0.27,
        soft_power_index=8.0, innovation_index=60,
        state_media_control=2.5, internet_freedom=79, disinformation_risk=5.5,
        foreign_media_penetration=5.0,
        population_mn=68, median_age=40.5, urbanization_rate=0.84, youth_bulge=0.30,
        nato_membership=1, brics_membership=0, us_alliance_score=9.5, china_alignment_score=3,
        # Wave 27
        energy_self_sufficiency=0.60, critical_material_risk=5.0, fossil_fuel_dependence=0.75,
        nd_gain_score=63, carbon_emissions_per_cap=5.0, water_stress=0.25,
        healthcare_index=80, pandemic_preparedness=77, life_expectancy_norm=0.89,
        capital_flight_rate=0.04, tax_haven_usage=5.5, illicit_flow_index=4.0, lobbying_transparency=0.75,
        iw_capability=8.0, disinformation_export=4.0, narrative_control_score=5.0,
        diaspora_network_size=0.10, remittance_dependence=0.01,
    ),
    "FRANCE": _fp("FRANCE", "France", "Western Europe",
        democracy_index=8.1, rule_of_law=7.5, corruption_perception=71,
        press_freedom=79, judicial_independence=7.5, electoral_integrity=7.5,
        state_capacity=8.0, civil_liberties=8.0,
        gdp_per_capita_usd=42_000, gini_coefficient=0.32, gdp_growth_rate=0.9,
        debt_to_gdp=1.12, trade_openness=0.60, economic_complexity=8.0, inflation_rate=3.5,
        military_expenditure_pct_gdp=2.1, nuclear_capability=1, force_projection=7,
        cyber_capability=7, alliance_strength=9,
        collectivism_index=4.0, religiosity_index=3.5, ethnic_fractionalization=0.10,
        soft_power_index=8.0, innovation_index=56,
        state_media_control=2.0, internet_freedom=78, disinformation_risk=5.0,
        foreign_media_penetration=4.5,
        population_mn=68, median_age=42.0, urbanization_rate=0.82, youth_bulge=0.28,
        nato_membership=1, brics_membership=0, us_alliance_score=8.0, china_alignment_score=4,
        # Wave 27
        energy_self_sufficiency=0.50, critical_material_risk=5.0, fossil_fuel_dependence=0.50,
        nd_gain_score=62, carbon_emissions_per_cap=4.5, water_stress=0.20,
        healthcare_index=83, pandemic_preparedness=68, life_expectancy_norm=0.91,
        capital_flight_rate=0.03, tax_haven_usage=5.0, illicit_flow_index=3.5, lobbying_transparency=0.70,
        iw_capability=7.5, disinformation_export=3.5, narrative_control_score=4.5,
        diaspora_network_size=0.08, remittance_dependence=0.01,
    ),
    "INDIA": _fp("INDIA", "India", "South Asia",
        democracy_index=7.2, rule_of_law=5.5, corruption_perception=40,
        press_freedom=36, judicial_independence=5.0, electoral_integrity=6.5,
        state_capacity=6.5, civil_liberties=6.0,
        gdp_per_capita_usd=2_600, gini_coefficient=0.35, gdp_growth_rate=6.5,
        debt_to_gdp=0.83, trade_openness=0.43, economic_complexity=6.0, inflation_rate=5.5,
        military_expenditure_pct_gdp=2.4, nuclear_capability=1, force_projection=5,
        cyber_capability=7, alliance_strength=5,
        collectivism_index=7.5, religiosity_index=8.5, ethnic_fractionalization=0.62,
        soft_power_index=5.0, innovation_index=40,
        state_media_control=5.0, internet_freedom=51, disinformation_risk=7.0,
        foreign_media_penetration=3.5,
        population_mn=1_420, median_age=28.5, urbanization_rate=0.37, youth_bulge=0.42,
        nato_membership=0, brics_membership=1, us_alliance_score=6, china_alignment_score=3,
        # Wave 27
        energy_self_sufficiency=0.40, critical_material_risk=6.0, fossil_fuel_dependence=0.80,
        nd_gain_score=51, carbon_emissions_per_cap=2.0, water_stress=0.75,
        healthcare_index=55, pandemic_preparedness=42, life_expectancy_norm=0.77,
        capital_flight_rate=0.05, tax_haven_usage=5.5, illicit_flow_index=5.5, lobbying_transparency=0.35,
        iw_capability=6.5, disinformation_export=5.0, narrative_control_score=6.5,
        diaspora_network_size=0.02, remittance_dependence=0.03,
    ),
    "BRAZIL": _fp("BRAZIL", "Brazil", "Latin America",
        democracy_index=6.7, rule_of_law=5.0, corruption_perception=36,
        press_freedom=62, judicial_independence=5.5, electoral_integrity=6.0,
        state_capacity=5.5, civil_liberties=6.5,
        gdp_per_capita_usd=9_700, gini_coefficient=0.53, gdp_growth_rate=2.0,
        debt_to_gdp=0.89, trade_openness=0.34, economic_complexity=5.5, inflation_rate=4.5,
        military_expenditure_pct_gdp=1.2, nuclear_capability=0, force_projection=4,
        cyber_capability=5, alliance_strength=4,
        collectivism_index=6.5, religiosity_index=8.0, ethnic_fractionalization=0.54,
        soft_power_index=5.0, innovation_index=36,
        state_media_control=3.5, internet_freedom=65, disinformation_risk=7.5,
        foreign_media_penetration=3.0,
        population_mn=215, median_age=34.0, urbanization_rate=0.88, youth_bulge=0.36,
        nato_membership=0, brics_membership=1, us_alliance_score=5, china_alignment_score=5,
        # Wave 27
        energy_self_sufficiency=0.85, critical_material_risk=4.0, fossil_fuel_dependence=0.55,
        nd_gain_score=48, carbon_emissions_per_cap=2.5, water_stress=0.20,
        healthcare_index=62, pandemic_preparedness=38, life_expectancy_norm=0.82,
        capital_flight_rate=0.06, tax_haven_usage=6.0, illicit_flow_index=6.0, lobbying_transparency=0.40,
        iw_capability=4.5, disinformation_export=4.5, narrative_control_score=5.0,
        diaspora_network_size=0.02, remittance_dependence=0.01,
    ),
    "EGYPT": _fp("EGYPT", "Egypt", "North Africa / Middle East",
        democracy_index=2.5, rule_of_law=3.5, corruption_perception=32,
        press_freedom=25, judicial_independence=3.0, electoral_integrity=2.5,
        state_capacity=5.5, civil_liberties=2.5,
        gdp_per_capita_usd=4_100, gini_coefficient=0.32, gdp_growth_rate=3.5,
        debt_to_gdp=0.93, trade_openness=0.40, economic_complexity=4.5, inflation_rate=26.0,
        military_expenditure_pct_gdp=1.3, nuclear_capability=0, force_projection=4,
        cyber_capability=4, alliance_strength=4,
        collectivism_index=8.0, religiosity_index=9.0, ethnic_fractionalization=0.18,
        soft_power_index=3.5, innovation_index=27,
        state_media_control=8.5, internet_freedom=26, disinformation_risk=8.0,
        foreign_media_penetration=2.5,
        population_mn=108, median_age=25.0, urbanization_rate=0.43, youth_bulge=0.49,
        nato_membership=0, brics_membership=1, us_alliance_score=5, china_alignment_score=5,
        # Wave 27
        energy_self_sufficiency=0.45, critical_material_risk=6.5, fossil_fuel_dependence=0.92,
        nd_gain_score=42, carbon_emissions_per_cap=2.2, water_stress=0.90,
        healthcare_index=50, pandemic_preparedness=28, life_expectancy_norm=0.77,
        capital_flight_rate=0.07, tax_haven_usage=5.5, illicit_flow_index=6.0, lobbying_transparency=0.15,
        iw_capability=4.0, disinformation_export=5.5, narrative_control_score=8.0,
        diaspora_network_size=0.09, remittance_dependence=0.08,
    ),
    "ETHIOPIA": _fp("ETHIOPIA", "Ethiopia", "Sub-Saharan Africa",
        democracy_index=3.0, rule_of_law=3.0, corruption_perception=38,
        press_freedom=30, judicial_independence=3.0, electoral_integrity=3.5,
        state_capacity=4.5, civil_liberties=3.0,
        gdp_per_capita_usd=1_050, gini_coefficient=0.35, gdp_growth_rate=6.0,
        debt_to_gdp=0.55, trade_openness=0.30, economic_complexity=2.5, inflation_rate=28.0,
        military_expenditure_pct_gdp=0.8, nuclear_capability=0, force_projection=2,
        cyber_capability=2, alliance_strength=3,
        collectivism_index=8.5, religiosity_index=9.0, ethnic_fractionalization=0.72,
        soft_power_index=2.0, innovation_index=18,
        state_media_control=7.5, internet_freedom=30, disinformation_risk=7.0,
        foreign_media_penetration=2.0,
        population_mn=128, median_age=19.5, urbanization_rate=0.23, youth_bulge=0.57,
        nato_membership=0, brics_membership=0, us_alliance_score=3, china_alignment_score=6,
        # Wave 27
        energy_self_sufficiency=0.30, critical_material_risk=5.0, fossil_fuel_dependence=0.60,
        nd_gain_score=35, carbon_emissions_per_cap=0.2, water_stress=0.55,
        healthcare_index=28, pandemic_preparedness=15, life_expectancy_norm=0.67,
        capital_flight_rate=0.08, tax_haven_usage=3.5, illicit_flow_index=5.0, lobbying_transparency=0.10,
        iw_capability=1.5, disinformation_export=2.0, narrative_control_score=6.5,
        diaspora_network_size=0.02, remittance_dependence=0.05,
    ),
    "IRAN": _fp("IRAN", "Iran", "Middle East",
        democracy_index=2.2, rule_of_law=3.0, corruption_perception=25,
        press_freedom=17, judicial_independence=1.5, electoral_integrity=1.5,
        state_capacity=6.0, civil_liberties=2.0,
        gdp_per_capita_usd=4_800, gini_coefficient=0.40, gdp_growth_rate=3.0,
        debt_to_gdp=0.40, trade_openness=0.25, economic_complexity=5.0, inflation_rate=40.0,
        military_expenditure_pct_gdp=2.3, nuclear_capability=0, force_projection=5,
        cyber_capability=7, alliance_strength=4,
        collectivism_index=8.0, religiosity_index=9.5, ethnic_fractionalization=0.67,
        soft_power_index=3.5, innovation_index=34,
        state_media_control=9.5, internet_freedom=16, disinformation_risk=9.0,
        foreign_media_penetration=1.5,
        population_mn=90, median_age=32.0, urbanization_rate=0.77, youth_bulge=0.35,
        nato_membership=0, brics_membership=1, us_alliance_score=0, china_alignment_score=7,
        # Wave 27
        energy_self_sufficiency=1.0, critical_material_risk=3.5, fossil_fuel_dependence=0.95,
        nd_gain_score=40, carbon_emissions_per_cap=8.5, water_stress=0.80,
        healthcare_index=53, pandemic_preparedness=32, life_expectancy_norm=0.82,
        capital_flight_rate=0.09, tax_haven_usage=6.5, illicit_flow_index=7.5, lobbying_transparency=0.05,
        iw_capability=7.5, disinformation_export=7.0, narrative_control_score=8.5,
        diaspora_network_size=0.06, remittance_dependence=0.01,
    ),
    "SAUDI": _fp("SAUDI", "Saudi Arabia", "Middle East",
        democracy_index=1.1, rule_of_law=4.5, corruption_perception=52,
        press_freedom=20, judicial_independence=2.0, electoral_integrity=1.0,
        state_capacity=7.5, civil_liberties=1.5,
        gdp_per_capita_usd=29_000, gini_coefficient=0.37, gdp_growth_rate=1.5,
        debt_to_gdp=0.24, trade_openness=0.60, economic_complexity=4.5, inflation_rate=2.0,
        military_expenditure_pct_gdp=6.0, nuclear_capability=0, force_projection=5,
        cyber_capability=5, alliance_strength=6,
        collectivism_index=8.5, religiosity_index=9.5, ethnic_fractionalization=0.18,
        soft_power_index=4.5, innovation_index=38,
        state_media_control=9.0, internet_freedom=27, disinformation_risk=7.5,
        foreign_media_penetration=2.0,
        population_mn=36, median_age=31.0, urbanization_rate=0.85, youth_bulge=0.37,
        nato_membership=0, brics_membership=0, us_alliance_score=7, china_alignment_score=5,
        # Wave 27
        energy_self_sufficiency=1.0, critical_material_risk=4.0, fossil_fuel_dependence=1.0,
        nd_gain_score=42, carbon_emissions_per_cap=17.0, water_stress=0.95,
        healthcare_index=65, pandemic_preparedness=40, life_expectancy_norm=0.83,
        capital_flight_rate=0.05, tax_haven_usage=7.0, illicit_flow_index=5.5, lobbying_transparency=0.15,
        iw_capability=5.5, disinformation_export=6.0, narrative_control_score=9.0,
        diaspora_network_size=0.01, remittance_dependence=0.00,
    ),
}


# ---------------------------------------------------------------------------
# Fingerprint Comparator
# ---------------------------------------------------------------------------

class FingerprintComparator:
    """
    Cosine similarity + Euclidean distance between NationFingerprint vectors.
    """

    def cosine_similarity(self, a: NationFingerprint, b: NationFingerprint) -> float:
        va = a.normalized_vector
        vb = b.normalized_vector
        dot = sum(x * y for x, y in zip(va, vb))
        mag_a = math.sqrt(sum(x**2 for x in va)) or 1e-9
        mag_b = math.sqrt(sum(x**2 for x in vb)) or 1e-9
        return dot / (mag_a * mag_b)

    def euclidean_distance(self, a: NationFingerprint, b: NationFingerprint) -> float:
        va = a.normalized_vector
        vb = b.normalized_vector
        return math.sqrt(sum((x - y)**2 for x, y in zip(va, vb)))

    def rank_similar(
        self,
        target: NationFingerprint,
        candidates: List[NationFingerprint],
    ) -> List[Tuple[str, float]]:
        """Returns list of (nation_id, cosine_similarity) sorted descending."""
        sims = [
            (c.nation_id, self.cosine_similarity(target, c))
            for c in candidates if c.nation_id != target.nation_id
        ]
        return sorted(sims, key=lambda x: x[1], reverse=True)


# ---------------------------------------------------------------------------
# Nation Profiler — main entry point
# ---------------------------------------------------------------------------

class NationProfiler:
    """
    Master profiler. Combines NationFingerprint + POMDP + comparator.
    Feeds geo_pol, GPE, and PAI.
    """

    def __init__(self) -> None:
        self._profiles = dict(NATION_PROFILES)
        self._pomdps: Dict[str, POMDPState] = {}
        self._comparator = FingerprintComparator()

    def profile(self, nation_id: str) -> NationFingerprint:
        nid = nation_id.upper()
        if nid not in self._profiles:
            raise ValueError(f"Unknown nation: {nid!r}. Known: {list(self._profiles)}")
        fp = self._profiles[nid]
        pomdp = self._get_pomdp(nid)
        fp.stability_probability = pomdp.stability_prob
        fp.aggression_probability = pomdp.aggression_prob
        return fp

    def update_belief(
        self,
        nation_id: str,
        observation: str,
        observation_model: Dict[str, float],
    ) -> POMDPState:
        """Bayesian update on POMDP belief for a nation."""
        nid = nation_id.upper()
        pomdp = self._get_pomdp(nid)
        pomdp.update(observation, observation_model)
        return pomdp

    def compare(self, nation_a: str, nation_b: str) -> float:
        """Cosine similarity between two nation fingerprints."""
        a = self.profile(nation_a)
        b = self.profile(nation_b)
        return self._comparator.cosine_similarity(a, b)

    def rank_by_fragility(self) -> List[Tuple[str, float]]:
        """All nations ranked by fragility index descending."""
        ranked = [(nid, fp.fragility_index) for nid, fp in self._profiles.items()]
        return sorted(ranked, key=lambda x: x[1], reverse=True)

    def cluster_by_governance(self, threshold: float = 0.7) -> List[List[str]]:
        """Greedy clustering by governance score similarity."""
        profiles = list(self._profiles.values())
        visited: set = set()
        clusters: List[List[str]] = []
        for fp in profiles:
            if fp.nation_id in visited:
                continue
            cluster = [fp.nation_id]
            visited.add(fp.nation_id)
            for other in profiles:
                if other.nation_id in visited:
                    continue
                sim = self._comparator.cosine_similarity(fp, other)
                if sim >= threshold:
                    cluster.append(other.nation_id)
                    visited.add(other.nation_id)
            clusters.append(cluster)
        return clusters

    def _get_pomdp(self, nation_id: str) -> POMDPState:
        if nation_id not in self._pomdps:
            self._pomdps[nation_id] = build_nation_pomdp(nation_id)
        return self._pomdps[nation_id]

    @property
    def known_nations(self) -> List[str]:
        return list(self._profiles.keys())


# ---------------------------------------------------------------------------
# Convenience factory
# ---------------------------------------------------------------------------

def create_nation_profiler() -> NationProfiler:
    return NationProfiler()


def get_nation_fingerprint(nation_id: str) -> NationFingerprint:
    return NATION_PROFILES.get(nation_id.upper())  # type: ignore

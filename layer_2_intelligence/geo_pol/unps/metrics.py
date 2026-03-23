"""
UNPS Metrics
============
Extended scoring functions for UNPS v1.0: one function per domain score,
plus the ``compute_master_metrics`` aggregator that produces the 6 top-level
Master Metrics used for instant nation ranking.

All individual functions are:
  • Stateless — accept layer objects, return a float.
  • Side-effect-safe — they write computed values BACK to the source layer
    so callers see the updated derived fields after the call.
  • 0-100 — every return value is clamped to [0, 100].

Domain scores produced (22 total):
  Historical:        historical_stability, conflict_frequency
  Power Structure:   shadow_power, institutional_integrity
  Economic extended: dependency_risk, strategic_resource
  Population:        social_stability, inequality_index, demographic_pressure
  Media:             narrative_control, information_openness, propaganda_intensity
  Military extended: asymmetric_capability, defense_readiness
  Foreign Relations: global_influence, alliance_stability, geopolitical_risk
  Real-time:         narrative_volatility, crisis_probability
  Fracture:          internal_fracture_index, belief_divergence, information_isolation
  Instability:       iai, collapse_risk

Master Metrics (6 aggregates):
  stability_score, power_score, influence_score,
  risk_score, trajectory_score, fracture_score
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..scips.layers import (
        PoliticalLayer, EconomicLayer, IdeologicalLayer,
        MilitaryLayer, MediaLayer, PopulationLayer,
        ForeignRelationsLayer, CurrentStateLayer, TrajectoryLayer,
    )
    from ..scips.dio import SCIPSScores
    from .layers import (
        HistoricalTimelineLayer, PowerStructureLayer,
        PerceptionFractureLayer, InstabilityPressureLayer,
    )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, float(v)))


def _n01(v: float) -> float:
    """Clamp to [0, 1]."""
    return max(0.0, min(1.0, float(v)))


# ---------------------------------------------------------------------------
# Master Metrics dataclass
# ---------------------------------------------------------------------------

@dataclass
class MasterMetrics:
    """
    Six top-level intelligence aggregates for instant nation-level ranking.

    Each score is 0-100.  The ``composite`` property averages all six,
    inverting risk and fracture (lower = better for those two).
    """

    stability_score: float = 0.0
    """Overall state stability — CSS, social cohesion, crisis absence."""

    power_score: float = 0.0
    """Hard + soft power capacity — military, economic, reach."""

    influence_score: float = 0.0
    """Global reach — alliances, diplomacy, cultural projection."""

    risk_score: float = 0.0
    """Aggregate system risk — IAI, Collapse Risk, Fracture, Geopolitical."""

    trajectory_score: float = 0.0
    """Forward momentum — Δ(economy + trust + cohesion + power)."""

    fracture_score: float = 0.0
    """Internal division — perception fracture, IFS, polarization."""

    computed_at: datetime = field(default_factory=datetime.now)

    @property
    def composite(self) -> float:
        """
        Headline composite (0-100).

        High stability, power, influence, and trajectory are good.
        High risk and fracture are bad (inverted).
        """
        return _clamp(
            (self.stability_score
             + self.power_score
             + self.influence_score
             + (100.0 - self.risk_score)
             + self.trajectory_score
             + (100.0 - self.fracture_score)) / 6.0
        )

    def to_dict(self) -> dict:
        return {
            "stability_score":  round(self.stability_score, 2),
            "power_score":      round(self.power_score, 2),
            "influence_score":  round(self.influence_score, 2),
            "risk_score":       round(self.risk_score, 2),
            "trajectory_score": round(self.trajectory_score, 2),
            "fracture_score":   round(self.fracture_score, 2),
            "composite":        round(self.composite, 2),
            "computed_at":      self.computed_at.isoformat(),
        }


# ---------------------------------------------------------------------------
# UNPSMetrics — flat bag of all extended domain scores
# ---------------------------------------------------------------------------

@dataclass
class UNPSMetrics:
    """All extended domain metric scores for a NationProfile."""

    # Historical
    historical_stability_score: float = 50.0
    conflict_frequency_index: float = 50.0

    # Power structure
    shadow_power_score: float = 0.0
    institutional_integrity_score: float = 50.0

    # Economic extended
    dependency_risk_index: float = 0.0
    strategic_resource_score: float = 0.0

    # Population
    social_stability_score: float = 50.0
    inequality_index: float = 0.0
    demographic_pressure_score: float = 0.0

    # Media
    narrative_control_index: float = 0.0
    information_openness_score: float = 50.0
    propaganda_intensity_score: float = 0.0

    # Military extended
    asymmetric_capability_index: float = 0.0
    defense_readiness_score: float = 0.0

    # Foreign relations extended
    global_influence_score: float = 0.0
    alliance_stability_index: float = 50.0
    geopolitical_risk_score: float = 0.0

    # Real-time
    narrative_volatility_score: float = 0.0
    crisis_probability: float = 0.0

    # Fracture
    internal_fracture_index: float = 0.0
    belief_divergence_score: float = 0.0
    information_isolation_score: float = 0.0

    # Instability
    iai_score: float = 0.0
    collapse_risk_score: float = 0.0

    computed_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        d = {k: round(v, 2) if isinstance(v, float) else v
             for k, v in self.__dict__.items()}
        d["computed_at"] = self.computed_at.isoformat()
        return d


# ---------------------------------------------------------------------------
# Historical Timeline scores
# ---------------------------------------------------------------------------

def compute_historical_stability(tl: "HistoricalTimelineLayer") -> float:
    """
    Historical Stability Score (0-100).
    Higher = more stable, continuous statehood across history.
    """
    penalty = 0.0
    penalty += min(tl.regime_change_count * 5.0, 25.0)
    penalty += min(tl.revolution_count * 8.0, 24.0)
    penalty += min(tl.territorial_change_count * 4.0, 16.0)
    penalty += min(tl.colonial_duration_years / 200.0 * 15.0, 15.0)
    penalty += _n01(tl.formative_trauma_score) * 20.0
    total_severity = sum(e.severity_index for e in tl.timeline_events)
    penalty += min(total_severity * 2.5, 15.0)
    tl.historical_stability_score = _clamp(100.0 - penalty)
    return tl.historical_stability_score


def compute_conflict_frequency(tl: "HistoricalTimelineLayer") -> float:
    """
    Conflict Frequency Index (0-100).
    Higher = more conflict-prone history.
    """
    CONFLICT_TYPES = {"war", "civil_war", "coup", "revolution",
                      "insurgency", "genocide"}
    conflict_events = [e for e in tl.timeline_events
                       if e.event_type in CONFLICT_TYPES]
    base = min(len(conflict_events) * 8.0, 60.0)
    severity_sum = sum(e.severity_index for e in conflict_events)
    severity_bonus = min(severity_sum * 12.0, 40.0)
    tl.conflict_frequency_index = _clamp(base + severity_bonus)
    return tl.conflict_frequency_index


# ---------------------------------------------------------------------------
# Power Structure scores
# ---------------------------------------------------------------------------

def compute_shadow_power(ps: "PowerStructureLayer") -> float:
    """
    Shadow Power Score (0-100).
    Higher = more real power residing outside formal constitutional structures.
    """
    components = [
        _n01(ps.corporate_capture_index),
        _n01(ps.military_in_politics),
        _n01(ps.religious_authority_score),
        _n01(ps.foreign_influence_index),
        _n01(ps.corruption_index),
        1.0 - _n01(ps.judiciary_independence),
    ]
    raw = sum(components) / len(components) * 100.0
    network_bonus = min(
        (len(ps.informal_power_networks) + len(ps.elite_families_or_blocs)) * 2.5,
        20.0,
    )
    ps.shadow_power_score = _clamp(raw + network_bonus)
    return ps.shadow_power_score


def compute_institutional_integrity(
    ps: "PowerStructureLayer",
    pol: Optional["PoliticalLayer"] = None,
) -> float:
    """
    Institutional Integrity Score (0-100).
    Higher = formal institutions hold real governing authority.
    """
    jud   = _n01(ps.judiciary_independence)
    coh   = _n01(ps.elite_cohesion)
    cor   = 1.0 - _n01(ps.corruption_index)
    pol_jud  = _n01(getattr(pol, "judicial_independence", jud)) if pol else jud
    pol_elec = _n01(getattr(pol, "electoral_integrity", 0.5)) if pol else 0.5
    base = (jud * 20.0 + pol_jud * 15.0 + cor * 25.0
            + pol_elec * 20.0 + coh * 20.0)
    shadow_drag = ps.shadow_power_score * 0.25
    ps.institutional_integrity_score = _clamp(base - shadow_drag)
    return ps.institutional_integrity_score


# ---------------------------------------------------------------------------
# Economic extended scores
# ---------------------------------------------------------------------------

def compute_dependency_risk(ec: "EconomicLayer") -> float:
    """
    Dependency Risk Index (0-100).
    Higher = more vulnerable to external economic coercion.
    """
    components = [
        _n01(ec.resource_dependency),
        _n01(ec.sanction_exposure),
        _n01(ec.dollarization_index),
        min(_n01(ec.debt_to_gdp / 1.5), 1.0),  # cap at 150% GDP
    ]
    return _clamp(sum(components) / len(components) * 100.0)


def compute_strategic_resource(ec: "EconomicLayer") -> float:
    """
    Strategic Resource Score (0-100).
    Higher = holds or controls more critical strategic resources.
    """
    RESOURCE_KEYWORDS = {
        "oil", "gas", "energy", "mining", "rare earth", "lithium",
        "uranium", "cobalt", "water", "grain", "semiconductor",
    }
    sector_hit = sum(
        1 for s in ec.major_sectors
        if any(k in s.lower() for k in RESOURCE_KEYWORDS)
    )
    base          = min(sector_hit * 20.0, 60.0)
    gdp_bonus     = min(ec.gdp_usd / 5e12 * 20.0, 20.0)
    reserve_bonus = min(ec.foreign_reserves_bn / 1000.0 * 20.0, 20.0)
    return _clamp(base + gdp_bonus + reserve_bonus)


# ---------------------------------------------------------------------------
# Population scores
# ---------------------------------------------------------------------------

def compute_social_stability(
    pop: "PopulationLayer",
    ec: Optional["EconomicLayer"] = None,
) -> float:
    """
    Social Stability Score (0-100).
    Higher = cohesive, satisfied, low-conflict population.
    """
    base = (
        _n01(pop.social_cohesion_score)   * 30.0
        + _n01(pop.literacy_rate)          * 10.0
        + _n01(pop.human_development_index) * 20.0
        + (1.0 - _n01(pop.protest_propensity)) * 15.0
        + (1.0 - _n01(pop.ethnic_fragmentation_index)) * 15.0
        + (1.0 - _n01(pop.religious_diversity_index)) * 10.0
    )
    if ec is not None:
        unemployment_drag = min(ec.unemployment_rate / 30.0 * 10.0, 10.0)
        base -= unemployment_drag
    return _clamp(base)


def compute_inequality_index(
    ec: "EconomicLayer",
    pop: Optional["PopulationLayer"] = None,
) -> float:
    """
    Inequality Index (0-100).
    Higher = greater inequality / more destabilising wealth gap.
    """
    gini_score = _n01(ec.gini_coefficient) * 100.0
    brain_drain_bonus = _n01(getattr(pop, "brain_drain_risk", 0.0)) * 15.0 if pop else 0.0
    return _clamp(gini_score * 0.7 + brain_drain_bonus)


def compute_demographic_pressure(pop: "PopulationLayer") -> float:
    """
    Demographic Pressure Score (0-100).
    Higher = more structural stress from demographic composition.
    """
    youth_pressure       = _n01(pop.youth_bulge_ratio) * 25.0
    displacement_pressure = _n01(pop.refugee_displacement_pct) * 25.0
    growth_pressure      = min(abs(pop.population_growth_rate) / 3.0 * 15.0, 15.0)
    brain_drain          = _n01(pop.brain_drain_risk) * 15.0
    aging_pressure       = max(0.0, (pop.median_age - 40.0) / 20.0 * 20.0)
    return _clamp(youth_pressure + displacement_pressure + growth_pressure
                  + brain_drain + aging_pressure)


# ---------------------------------------------------------------------------
# Media scores
# ---------------------------------------------------------------------------

def compute_narrative_control(med: "MediaLayer") -> float:
    """
    Narrative Control Index (0-100).
    Higher = state has stronger grip over the information environment.
    """
    components = [
        _n01(med.state_media_control_score),
        _n01(med.censorship_index),
        _n01(med.elite_media_capture),
        1.0 - _n01(med.press_freedom_index),
        _n01(med.disinformation_activity_score),
    ]
    return _clamp(sum(components) / len(components) * 100.0)


def compute_information_openness(med: "MediaLayer") -> float:
    """
    Information Openness Score (0-100).
    Higher = more open, free, competitive information environment.
    """
    return _clamp(
        _n01(med.press_freedom_index)         * 40.0
        + _n01(med.foreign_media_access)       * 30.0
        + _n01(med.social_media_penetration)   * 15.0
        + _n01(med.counter_narrative_capacity) * 15.0
    )


def compute_propaganda_intensity(
    med: "MediaLayer",
    ideo: Optional["IdeologicalLayer"] = None,
) -> float:
    """
    Propaganda Intensity Score (0-100).
    Higher = more aggressive state propaganda and information operations apparatus.
    """
    base = (
        _n01(med.disinformation_activity_score)    * 30.0
        + _n01(med.narrative_export_score)         * 20.0
        + _n01(med.information_warfare_capability) * 25.0
        + min(med.bot_network_estimated_size / 500_000.0 * 20.0, 20.0)
    )
    if ideo is not None:
        base += _n01(ideo.nationalism_index) * 10.0
    return _clamp(base)


# ---------------------------------------------------------------------------
# Military extended scores
# ---------------------------------------------------------------------------

def compute_asymmetric_capability(mil: "MilitaryLayer") -> float:
    """
    Asymmetric Capability Index (0-100).
    Higher = stronger capacity for non-conventional and hybrid warfare.
    """
    cyber        = (_n01(mil.cyber_offense_score) + _n01(mil.cyber_defense_score)) / 2.0 * 30.0
    nuclear_bonus = 30.0 if mil.nuclear_capability else 0.0
    bio_chem_bonus = 8.0 if mil.bio_chem_capability else 0.0
    drone_map    = {"none": 0, "limited": 5, "advanced": 12, "leading": 18}
    drone_bonus  = float(drone_map.get(str(mil.drone_capability), 0))
    space_bonus  = _n01(mil.space_capability) * 14.0
    return _clamp(cyber + nuclear_bonus + bio_chem_bonus + drone_bonus + space_bonus)


def compute_defense_readiness(mil: "MilitaryLayer") -> float:
    """
    Defense Readiness Score (0-100).
    Higher = better prepared to respond to and sustain external military pressure.
    """
    budget_score    = min(mil.military_budget_usd / 1e12 * 40.0, 40.0)
    personnel_score = min(mil.active_personnel / 3_000_000 * 20.0, 20.0)
    industry_score  = _n01(mil.defence_industrial_base) * 20.0
    alliance_score  = _n01(mil.alliance_military_strength) * 20.0
    return _clamp(budget_score + personnel_score + industry_score + alliance_score)


# ---------------------------------------------------------------------------
# Foreign Relations extended scores
# ---------------------------------------------------------------------------

def compute_global_influence(
    fr: "ForeignRelationsLayer",
    mil: Optional["MilitaryLayer"] = None,
) -> float:
    """
    Global Influence Score (0-100).
    Higher = broader and deeper global reach across all domains.
    """
    p5_bonus = 30.0 if fr.un_security_council_permanent else 0.0
    base = (
        _n01(fr.diplomatic_reach_score)    * 25.0
        + _n01(fr.treaty_obligation_score) * 15.0
        + p5_bonus
        + _n01(fr.proxy_network_strength)  * 15.0
        + min(fr.soft_power_reach_countries / 100.0 * 15.0, 15.0)
    )
    if mil is not None:
        base += _n01(mil.power_projection_capability) * 15.0
    return _clamp(base)


def compute_alliance_stability(fr: "ForeignRelationsLayer") -> float:
    """
    Alliance Stability Index (0-100).
    Higher = more secure, reliable, and expansive alliance network.
    """
    n_allies = len(fr.alliances)
    n_blocs  = len(fr.regional_bloc_memberships)
    p5_bonus    = 20.0 if fr.un_security_council_permanent else 0.0
    treaty_score = _n01(fr.treaty_obligation_score) * 40.0
    network_bonus = min((n_allies + n_blocs) * 3.0, 30.0)
    adherence_bonus = _n01(fr.international_court_deference) * 10.0
    return _clamp(treaty_score + network_bonus + p5_bonus + adherence_bonus)


def compute_geopolitical_risk(
    fr: "ForeignRelationsLayer",
    cs: Optional["CurrentStateLayer"] = None,
) -> float:
    """
    Geopolitical Risk Score (0-100).
    Higher = more exposed to interstate conflict or isolation.
    """
    base = (
        min(len(fr.adversaries) * 8.0, 40.0)
        + min(len(fr.sanctions_under) * 5.0, 20.0)
    )
    if cs is not None:
        if cs.military_conflict_active:
            base += 25.0
        base += _n01(cs.international_isolation_score) * 25.0
        base += _n01(cs.coup_risk_12m) * 5.0
    return _clamp(base)


# ---------------------------------------------------------------------------
# Real-time state extended scores
# ---------------------------------------------------------------------------

def compute_narrative_volatility(
    med: "MediaLayer",
    cs: Optional["CurrentStateLayer"] = None,
) -> float:
    """
    Narrative Volatility Score (0-100).
    Higher = information environment is unstable and rapidly shifting.
    """
    base = (
        _n01(med.disinformation_activity_score)    * 30.0
        + (1.0 - _n01(med.press_freedom_index))    * 20.0
        + _n01(med.information_warfare_capability) * 25.0
    )
    if cs is not None:
        if cs.political_crisis_flag:
            base += 15.0
        base += _n01(cs.mass_mobilization_risk_12m) * 10.0
    return _clamp(base)


def compute_crisis_probability(
    cs: "CurrentStateLayer",
    inst: Optional["InstabilityPressureLayer"] = None,
) -> float:
    """
    Crisis Probability (0-100).
    Higher = more likely an acute crisis event occurs in the next 12 months.
    """
    base = 0.0
    if cs.political_crisis_flag:
        base += 20.0
    if cs.economic_crisis_flag:
        base += 20.0
    if cs.military_conflict_active:
        base += 20.0
    base += cs.humanitarian_crisis_level * 4.0     # 0-5 scale → 0-20
    base += _n01(cs.coup_risk_12m) * 15.0
    base += _n01(cs.mass_mobilization_risk_12m) * 10.0
    base += _n01(cs.elite_defection_risk) * 10.0
    if inst is not None:
        base += inst.iai_score * 0.15
    return _clamp(base)


# ---------------------------------------------------------------------------
# Perception Fracture scores
# ---------------------------------------------------------------------------

def compute_internal_fracture_index(pf: "PerceptionFractureLayer") -> float:
    """
    Internal Fracture Index (0-100) — RFPWS composite.
    Higher = more internal fragmentation / separatist / sectarian risk.
    """
    components = [
        _n01(pf.ethnic_fracture_index),
        _n01(pf.religious_fracture_index),
        _n01(pf.regional_fracture_index),
        _n01(pf.class_fracture_index),
        _n01(pf.political_polarization),
    ]
    score = sum(components) / len(components) * 100.0
    pf.internal_fracture_index = _clamp(score)
    pf.rfpws_score = pf.internal_fracture_index
    return pf.internal_fracture_index


def compute_belief_divergence(pf: "PerceptionFractureLayer") -> float:
    """
    Belief Divergence Score (0-100) — CIVWS.
    Higher = population holds more incompatible belief systems.
    """
    score = (
        _n01(pf.media_echo_chambers)   * 40.0
        + _n01(pf.political_polarization) * 30.0
        + _n01(pf.disinformation_saturation) * 30.0
    )
    pf.belief_divergence_score = _clamp(score)
    pf.civws_score = pf.belief_divergence_score
    return pf.belief_divergence_score


def compute_information_isolation(pf: "PerceptionFractureLayer") -> float:
    """
    Information Isolation Score (0-100).
    Higher = sub-populations locked in epistemically isolated information worlds.
    """
    score = (
        _n01(pf.media_echo_chambers)                 * 35.0
        + _n01(pf.official_vs_street_narrative_gap)  * 35.0
        + _n01(pf.disinformation_saturation)         * 30.0
    )
    pf.information_isolation_score = _clamp(score)
    return pf.information_isolation_score


# ---------------------------------------------------------------------------
# Instability & Pressure scores
# ---------------------------------------------------------------------------

def compute_iai(inst: "InstabilityPressureLayer") -> float:
    """
    Instability Accumulation Index (0-100) — IAI.
    Higher = more accumulated systemic pressure across all domains.

    Trigger thresholds (domain-specific tipping points):
      Economic  > 0.65
      Political > 0.60
      Narrative > 0.55
      External  > 0.70
    """
    raw = (
        _n01(inst.economic_stress_index)       * 0.25
        + _n01(inst.political_instability_index) * 0.25
        + _n01(inst.narrative_collapse_risk)     * 0.15
        + _n01(inst.external_pressure_index)     * 0.15
        + _n01(inst.humanitarian_stress)         * 0.10
        + _n01(inst.state_capacity_erosion)      * 0.05
        + _n01(inst.legitimacy_deficit)          * 0.05
    )

    # Set trigger flags
    inst.economic_trigger_breached  = inst.economic_stress_index       > 0.65
    inst.political_trigger_breached = inst.political_instability_index  > 0.60
    inst.narrative_trigger_breached = inst.narrative_collapse_risk      > 0.55
    inst.external_trigger_breached  = inst.external_pressure_index      > 0.70

    inst.iai_score = _clamp(raw * 100.0)

    # Derive short-term stability forecast
    if inst.iai_score >= 80:
        inst.short_term_stability_forecast = "imminent_collapse"
    elif inst.iai_score >= 60:
        inst.short_term_stability_forecast = "critical"
    elif inst.iai_score >= 35:
        inst.short_term_stability_forecast = "declining"
    else:
        inst.short_term_stability_forecast = "stable"

    return inst.iai_score


def compute_collapse_risk(
    inst: "InstabilityPressureLayer",
    pol: Optional["PoliticalLayer"] = None,
    ec: Optional["EconomicLayer"] = None,
) -> float:
    """
    Collapse Risk Score (0-100).
    Estimated probability of state collapse/fragmentation in <12m (×100).

    Structural vulnerability amplifiers:
      • Active triggers multiply the base IAI signal.
      • Security apparatus defection is a collapse accelerant.
      • Leadership succession uncertainty compounds instability.
      • Hyperinflation (>30%) structurally fractures legitimacy.
    """
    triggers_active = sum([
        inst.economic_trigger_breached,
        inst.political_trigger_breached,
        inst.narrative_trigger_breached,
        inst.external_trigger_breached,
    ])
    base          = inst.iai_score * 0.55
    trigger_bonus = triggers_active * 8.0

    loyalty_factor = 0.0
    if inst.security_apparatus_loyalty < 0.3:
        loyalty_factor = 15.0  # security switching sides = collapse accelerant

    pol_factor = 0.0
    if pol is not None:
        pol_factor = (1.0 - _n01(pol.succession_certainty)) * 10.0

    ec_factor = 0.0
    if ec is not None and ec.inflation_rate > 30.0:
        ec_factor = 10.0  # hyperinflation doubles structural fragility

    inst.collapse_risk_score = _clamp(
        base + trigger_bonus + loyalty_factor + pol_factor + ec_factor
    )
    return inst.collapse_risk_score


# ---------------------------------------------------------------------------
# Master Metrics computation
# ---------------------------------------------------------------------------

def compute_master_metrics(
    *,
    # SCIPS scores
    css: float = 0.0,
    pci: float = 0.0,
    irs: float = 0.0,
    ifs: float = 0.0,
    sis: float = 0.0,
    # Extended UNPS domain scores
    shadow_power: float = 0.0,
    institutional_integrity: float = 50.0,
    global_influence: float = 0.0,
    alliance_stability: float = 0.0,
    geopolitical_risk: float = 0.0,
    iai: float = 0.0,
    collapse_risk: float = 0.0,
    internal_fracture: float = 0.0,
    belief_divergence: float = 0.0,
    information_isolation: float = 0.0,
    defense_readiness: float = 0.0,
    asymmetric_capability: float = 0.0,
    social_stability: float = 50.0,
    narrative_control: float = 0.0,
    propaganda_intensity: float = 0.0,
    # Trajectory signals
    trajectory_confidence: float = 0.5,
    collapse_probability_5yr: float = 0.05,
    ascent_probability_5yr: float = 0.1,
    stability_trend: str = "stable",
    economic_trend: str = "stable",
    power_trend: str = "stable",
) -> MasterMetrics:
    """
    Aggregate all domain scores into the 6 top-level Master Metrics.

    Design weights reflect analytical priority:
      Stability  — current state dominates; IAI and CSS carry most weight.
      Power      — SIS + defense readiness; shadow power as hidden reserve.
      Influence  — geopolitical reach; P5 / alliance network critical.
      Risk       — IAI + Collapse Risk as anchors; fracture + geo risk add.
      Trajectory — probability-weighted 5yr forecast + trend signals.
      Fracture   — internal division across all fracture dimensions.
    """

    _trend_map  = {"rising": 5.0, "ascending": 5.0, "stable": 0.0,
                   "declining": -10.0, "collapsing": -25.0, "fragmenting": -15.0}
    _etrend_map = {"rising": 8.0, "stable": 3.0, "declining": -8.0, "crisis": -18.0}

    stability_score = _clamp(
        css * 0.30
        + (100.0 - iai) * 0.25
        + institutional_integrity * 0.20
        + (100.0 - collapse_risk) * 0.15
        + social_stability * 0.10
        + _trend_map.get(stability_trend, 0.0)
    )

    power_score = _clamp(
        sis * 0.28
        + defense_readiness * 0.25
        + asymmetric_capability * 0.22
        + (100.0 - pci) * 0.15  # less centralised = more robust power base
        + shadow_power * 0.10   # hidden power reserves add to actual capacity
    )

    influence_score = _clamp(
        irs * 0.30
        + global_influence * 0.30
        + alliance_stability * 0.25
        + (100.0 - geopolitical_risk) * 0.15
    )

    risk_score = _clamp(
        iai * 0.28
        + collapse_risk * 0.25
        + geopolitical_risk * 0.20
        + ifs * 0.15
        + collapse_probability_5yr * 100.0 * 0.12
    )

    trajectory_score = _clamp(
        ascent_probability_5yr * 100.0 * 0.28
        + (1.0 - collapse_probability_5yr) * 100.0 * 0.28
        + trajectory_confidence * 100.0 * 0.20
        + 50.0 * 0.14                                   # neutral base
        + _trend_map.get(stability_trend, 0.0) * 0.5
        + _etrend_map.get(economic_trend, 0.0) * 0.5
    )

    fracture_score = _clamp(
        internal_fracture * 0.30
        + belief_divergence * 0.25
        + information_isolation * 0.20
        + ifs * 0.15
        + narrative_control * 0.10   # high state control masks but doesn't resolve fractures
    )

    return MasterMetrics(
        stability_score=stability_score,
        power_score=power_score,
        influence_score=influence_score,
        risk_score=risk_score,
        trajectory_score=trajectory_score,
        fracture_score=fracture_score,
    )

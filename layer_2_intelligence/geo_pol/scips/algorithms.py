"""
SCIPS Core Algorithms
=====================
Five pure scoring functions that convert layer state into actionable intelligence scores.

All functions are stateless — they accept a DIOLayers bundle (or individual layers as
keyword arguments) and return a float in 0-100.  They are designed to be recomputed
whenever a layer is updated, so they must remain cheap to execute.

Algorithms
----------
  CSS  —  Country Stability Score
          "How stable is this state right now?"
          Composite of economic health, institutional trust, narrative coherence,
          and absence of active instability factors.

  PCI  —  Power Centralization Index
          "How concentrated is power in a single actor?"
          Higher = more autocratic/centralised.  Feeds AIDDS signal.

  IRS  —  Influence Reach Score
          "How far does this country's power project beyond its borders?"
          Military + economic + soft power + alliance network.

  IFS  —  Internal Fracture Score
          "How close is the state to internal fragmentation?"
          Ethnic + economic inequality + protest history + coup risk + elite defection.
          Implements the RFPWS signal.

  SIS  —  Strategic Importance Score
          "How important is this state to global order and great-power competition?"
          GDP scale + military weight + resource criticality + chokepoint geography
          + alliance value.

Design principle: every formula is documented with weight rationale so domain experts
can audit and tune without re-reading the code.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .layers import (
        OriginLayer,
        PoliticalLayer,
        EconomicLayer,
        IdeologicalLayer,
        MilitaryLayer,
        MediaLayer,
        PopulationLayer,
        ForeignRelationsLayer,
        CurrentStateLayer,
        TrajectoryLayer,
    )

# ---------------------------------------------------------------------------
# Reference normalisation constants
# ---------------------------------------------------------------------------

_GDP_MAX          = 30_000_000_000_000.0  # $30T — US/China level
_GDP_CAP_MAX      = 130_000.0             # Luxembourg / Liechtenstein extreme
_MIL_BUDGET_MAX   = 1_000_000_000_000.0  # $1T
_PERSONNEL_MAX    = 3_000_000            # PLA active-duty upper bound
_WARHEAD_MAX      = 6_000               # Russia strategic stockpile
_BOT_NETWORK_MAX  = 2_000_000           # estimated IRA/GRU network upper bound

# CSS penalty weights for active crises
_CRISIS_PENALTY_POLITICAL    = 15.0
_CRISIS_PENALTY_ECONOMIC     = 20.0
_CRISIS_PENALTY_MILITARY     = 18.0
_CRISIS_PENALTY_HUMANITARIAN = 5.0   # per level (0-5)

# SIS geography bonus — not derivable from registry data alone; agent should set this
# in ForeignRelationsLayer.proxy_network_strength or via a custom attribute.
_SIS_CHOKEPOINT_BONUS_DEFAULT = 0.0  # agents may override via layer.notes parsing


def _clamp(value: float, lo: float = 0.0, hi: float = 100.0) -> float:
    """Clamp a float to [lo, hi]."""
    return max(lo, min(hi, value))


def _norm(value: float, maximum: float, invert: bool = False) -> float:
    """
    Normalise *value* against *maximum* to a 0-1 ratio.
    If *invert* is True, return (1 - ratio) — used for metrics where lower = better.
    """
    if maximum == 0:
        return 0.0
    ratio = min(value / maximum, 1.0)
    return (1.0 - ratio) if invert else ratio


# ---------------------------------------------------------------------------
# Algorithm 1 — CSS: Country Stability Score
# ---------------------------------------------------------------------------

def compute_css(
    political:     "PoliticalLayer",
    economic:      "EconomicLayer",
    ideological:   "IdeologicalLayer",
    population:    "PopulationLayer",
    current_state: "CurrentStateLayer",
) -> float:
    """
    Country Stability Score  (0–100, higher = more stable).

    Formula
    -------
    CSS = 0.30 * InstitutionalTrust
        + 0.25 * EconomicStability
        + 0.20 * NarrativeCohesion
        + 0.15 * SocialCohesion
        + 0.10 * AbsenceOfCrises
        − ActiveCrisisPenalties

    Component definitions
    ---------------------
    InstitutionalTrust  = mean(regime_stability, electoral_integrity,
                               judicial_independence, CPI/100)
    EconomicStability   = 100 * (1 − abs(gdp_growth − 2.5)/10) clamped,
                          penalised by inflation and unemployment
    NarrativeCohesion   = internal_narrative_coherence * 100
    SocialCohesion      = social_cohesion_score * 100
    AbsenceOfCrises     = 100 * (1 − max(coup_risk_12m, mass_mob_risk_12m))
    """

    # --- InstitutionalTrust (0-100) ------------------------------------------
    institution_trust = (
        political.regime_stability_index
        + political.electoral_integrity
        + political.judicial_independence
        + (political.corruption_perception_index / 100.0)
    ) / 4.0 * 100.0

    # --- EconomicStability (0-100) -------------------------------------------
    # Reward growth near 2.5%, penalise excessive inflation and unemployment
    growth_score = max(0.0, 1.0 - abs(economic.gdp_growth_rate - 2.5) / 10.0) * 100.0
    inflation_penalty = min(economic.inflation_rate / 2.0, 30.0)   # ≤ 30pt penalty
    unemp_penalty    = min(economic.unemployment_rate / 1.5, 20.0)  # ≤ 20pt penalty
    econ_stability = _clamp(growth_score - inflation_penalty - unemp_penalty)

    # --- NarrativeCohesion (0-100) -------------------------------------------
    narrative_cohesion = ideological.internal_narrative_coherence * 100.0

    # --- SocialCohesion (0-100) ----------------------------------------------
    social_cohesion = population.social_cohesion_score * 100.0

    # --- AbsenceOfCrises (0-100) ---------------------------------------------
    worst_risk = max(current_state.coup_risk_12m, current_state.mass_mobilization_risk_12m)
    absence_of_crises = (1.0 - worst_risk) * 100.0

    # --- Weighted composite --------------------------------------------------
    css = (
        0.30 * institution_trust
        + 0.25 * econ_stability
        + 0.20 * narrative_cohesion
        + 0.15 * social_cohesion
        + 0.10 * absence_of_crises
    )

    # --- Active crisis penalties ---------------------------------------------
    if current_state.political_crisis_flag:
        css -= _CRISIS_PENALTY_POLITICAL
    if current_state.economic_crisis_flag:
        css -= _CRISIS_PENALTY_ECONOMIC
    if current_state.military_conflict_active:
        css -= _CRISIS_PENALTY_MILITARY
    css -= _CRISIS_PENALTY_HUMANITARIAN * current_state.humanitarian_crisis_level
    if current_state.sanctions_pressure_rising:
        css -= 5.0

    return round(_clamp(css), 2)


# ---------------------------------------------------------------------------
# Algorithm 2 — PCI: Power Centralization Index
# ---------------------------------------------------------------------------

def compute_pci(
    political:   "PoliticalLayer",
    media:       "MediaLayer",
) -> float:
    """
    Power Centralization Index  (0–100, higher = more centralised / autocratic).

    Implements AIDDS (Authoritarian Indicator & Democratic Deficit Signal).

    Formula
    -------
    PCI = mean(
        power_concentration *100,
        media_control * 100,
        censorship * 100,
        (1 - judicial_independence) * 100,
        (1 - opposition_strength) * 100,
        (1 - civil_society_strength) * 100,
        (1 - electoral_integrity) * 100,
    )

    Military-in-politics adds a bonus proportional to its value scaled to 10-point max.
    """

    components = [
        political.power_concentration_score * 100.0,
        media.state_media_control_score * 100.0,
        media.censorship_index * 100.0,
        (1.0 - political.judicial_independence) * 100.0,
        (1.0 - political.opposition_strength) * 100.0,
        (1.0 - political.civil_society_strength) * 100.0,
        (1.0 - political.electoral_integrity) * 100.0,
    ]

    pci = sum(components) / len(components)

    # Military-in-politics bonus (up to +10)
    pci += political.military_in_politics * 10.0

    # Nations that have violated term limits get a 5-point bonus
    if political.term_limit_respected is False:
        pci += 5.0

    return round(_clamp(pci), 2)


# ---------------------------------------------------------------------------
# Algorithm 3 — IRS: Influence Reach Score
# ---------------------------------------------------------------------------

def compute_irs(
    military:          "MilitaryLayer",
    economic:          "EconomicLayer",
    ideological:       "IdeologicalLayer",
    foreign_relations: "ForeignRelationsLayer",
) -> float:
    """
    Influence Reach Score  (0–100, higher = larger global footprint).

    Implements IAI (Influence Asymmetry Indicator).

    Formula
    -------
    IRS = 0.25 * MilitaryReach
        + 0.25 * EconomicReach
        + 0.25 * SoftPowerReach
        + 0.25 * AllianceNetwork

    MilitaryReach  = 50 * proj_capability + 30 * alliances_score + 20 * nuclear_bonus
    EconomicReach  = 60 * gdp_scale + 40 * (1 - dollarization) [self-sufficient exporters score higher]
    SoftPowerReach = mean(soft_power_score, cultural_export, diaspora_influence,
                         foreign_relations.diplomatic_reach) * 100
    AllianceNetwork= mean(alliance_mil_strength, treaty_obligations,
                          proxy_network) * 100
    """

    # --- MilitaryReach (0-100) -----------------------------------------------
    nuclear_bonus = 20.0 if military.nuclear_capability else 0.0
    military_reach = _clamp(
        50.0 * military.power_projection_capability
        + 30.0 * military.alliance_military_strength
        + nuclear_bonus * min(military.nuclear_warheads / 500.0, 1.0)
    )

    # --- EconomicReach (0-100) -----------------------------------------------
    gdp_scale = _norm(economic.gdp_usd, _GDP_MAX)
    # Self-sufficient exporters: positive trade balance boosts reach
    trade_bonus = min(max(economic.trade_balance_bn, 0.0) / 500.0, 0.15) * 100.0
    econ_reach = _clamp(60.0 * gdp_scale + 40.0 * (1.0 - economic.dollarization_index) + trade_bonus)

    # --- SoftPowerReach (0-100) ----------------------------------------------
    soft_reach = (
        ideological.soft_power_score
        + ideological.cultural_export_strength
        + ideological.diaspora_influence
        + foreign_relations.diplomatic_reach_score
    ) / 4.0 * 100.0

    # Bonus for nations with wide cultural footprint
    footprint_bonus = min(foreign_relations.soft_power_reach_countries / 100.0, 0.2) * 100.0
    soft_reach = _clamp(soft_reach + footprint_bonus)

    # --- AllianceNetwork (0-100) ---------------------------------------------
    alliance_net = (
        military.alliance_military_strength
        + foreign_relations.treaty_obligation_score
        + foreign_relations.proxy_network_strength
    ) / 3.0 * 100.0

    # P5 UNSC bonus (ability to shape global governance)
    if foreign_relations.un_security_council_permanent:
        alliance_net = _clamp(alliance_net + 15.0)

    # --- Composite -----------------------------------------------------------
    irs = (
        0.25 * military_reach
        + 0.25 * econ_reach
        + 0.25 * soft_reach
        + 0.25 * alliance_net
    )

    return round(_clamp(irs), 2)


# ---------------------------------------------------------------------------
# Algorithm 4 — IFS: Internal Fracture Score
# ---------------------------------------------------------------------------

def compute_ifs(
    political:     "PoliticalLayer",
    economic:      "EconomicLayer",
    population:    "PopulationLayer",
    current_state: "CurrentStateLayer",
) -> float:
    """
    Internal Fracture Score  (0–100, higher = more fractured / fragile).

    Implements RFPWS (Regional Fragmentation & Political Weakness Signal).

    Formula
    -------
    IFS = 0.20 * EthnoReligiousTension
        + 0.20 * EconomicInequality
        + 0.20 * PopularMobilization
        + 0.20 * EliteFraction
        + 0.20 * ActiveFractureMarkers

    EthnoReligiousTension     = mean(ethnic_fragmentation, religious_diversity,
                                     protest_propensity) * 100
    EconomicInequality        = gini * 100 + unemployment_penalty
    PopularMobilization       = mean(protest_propensity, mass_mob_risk_12m) * 100
    EliteFraction             = mean(elite_defection_risk, 1-regime_stability, coup_risk_12m) * 100
    ActiveFractureMarkers     = len(internal_fracture_hotspots) * 10
                                + crisis_flags * 15
    """

    # --- EthnoReligiousTension (0-100) ----------------------------------------
    ethno = (
        population.ethnic_fragmentation_index
        + population.religious_diversity_index
        + population.protest_propensity
    ) / 3.0 * 100.0

    # --- EconomicInequality (0-100) ------------------------------------------
    unemp_penalty = min(economic.unemployment_rate * 2.0, 20.0)
    econ_inequality = _clamp(economic.gini_coefficient * 100.0 + unemp_penalty)

    # --- PopularMobilization (0-100) -----------------------------------------
    pop_mob = (
        population.protest_propensity
        + current_state.mass_mobilization_risk_12m
    ) / 2.0 * 100.0

    # Youth bulge amplifier (high youth-bulge + high unemployment = flash point)
    youth_amplifier = population.youth_bulge_ratio * economic.unemployment_rate * 2.0
    pop_mob = _clamp(pop_mob + youth_amplifier)

    # --- EliteFraction (0-100) -----------------------------------------------
    elite_frac = (
        current_state.elite_defection_risk
        + (1.0 - political.regime_stability_index)
        + current_state.coup_risk_12m
    ) / 3.0 * 100.0

    # --- ActiveFractureMarkers (0-100, capped) --------------------------------
    hotspot_score = min(len(current_state.internal_fracture_hotspots) * 10.0, 50.0)
    crisis_score  = (
        (15.0 if current_state.political_crisis_flag else 0.0)
        + (15.0 if current_state.economic_crisis_flag else 0.0)
        + (20.0 if current_state.military_conflict_active else 0.0)
    )
    active_markers = _clamp(hotspot_score + crisis_score)

    # --- Composite -----------------------------------------------------------
    ifs = (
        0.20 * ethno
        + 0.20 * econ_inequality
        + 0.20 * pop_mob
        + 0.20 * elite_frac
        + 0.20 * active_markers
    )

    return round(_clamp(ifs), 2)


# ---------------------------------------------------------------------------
# Algorithm 5 — SIS: Strategic Importance Score
# ---------------------------------------------------------------------------

def compute_sis(
    economic:          "EconomicLayer",
    military:          "MilitaryLayer",
    foreign_relations: "ForeignRelationsLayer",
    ideological:       "IdeologicalLayer",
    gls_score:         Optional[float] = None,
) -> float:
    """
    Strategic Importance Score  (0–100, higher = more geopolitically critical).

    Answers: "If this state collapsed or flipped allegiance, how much would great-power
    competition be affected?"

    Formula
    -------
    SIS = 0.25 * EconomicWeight
        + 0.25 * MilitaryWeight
        + 0.20 * AllianceValue
        + 0.15 * ResourceCriticality
        + 0.15 * NarrativeChokepoint
        [+ GLS anchor bonus if available]

    EconomicWeight      = 70*gdp_scale + 30*gdp_cap_scale (large AND rich = doubly important)
    MilitaryWeight      = 50*power_projection + 30*nuclear_flag + 20*cyber_offense
    AllianceValue       = 60*treaty_score + 40*p5_or_nato_bonus
    ResourceCriticality = resource_dependency (inverse: self-sufficiency = less critical;
                          but key exporters ARE critical — use raw dependency score here
                          because the *world* depends on them)
    NarrativeChokepoint = soft_power + ideological influence (shapes discourse globally)
    """

    # --- EconomicWeight (0-100) ----------------------------------------------
    gdp_scale     = _norm(economic.gdp_usd, _GDP_MAX)
    gdp_cap_scale = _norm(economic.gdp_per_capita, _GDP_CAP_MAX)
    econ_weight   = _clamp(70.0 * gdp_scale + 30.0 * gdp_cap_scale)

    # --- MilitaryWeight (0-100) ----------------------------------------------
    nuclear_bonus = 30.0 * min(military.nuclear_warheads / _WARHEAD_MAX, 1.0) if military.nuclear_capability else 0.0
    mil_weight = _clamp(
        50.0 * military.power_projection_capability
        + nuclear_bonus
        + 20.0 * military.cyber_offense_score
    )

    # --- AllianceValue (0-100) -----------------------------------------------
    p5_nato_bonus = 0.0
    if foreign_relations.un_security_council_permanent:
        p5_nato_bonus += 20.0
    # NATO membership check — look for NATO in alliances list
    if any("nato" in a.lower() for a in foreign_relations.alliances):
        p5_nato_bonus += 10.0
    alliance_value = _clamp(
        60.0 * foreign_relations.treaty_obligation_score
        + 40.0 * (p5_nato_bonus / 30.0)  # scale bonus back to 0-40
    )

    # --- ResourceCriticality (0-100) -----------------------------------------
    # Nations that are the world's marginal supplier of a critical resource score high
    resource_crit = economic.resource_dependency * 100.0
    # Key exporters with positive trade balances are more critical
    if economic.trade_balance_bn > 50.0:
        resource_crit = _clamp(resource_crit + 15.0)

    # --- NarrativeChokepoint (0-100) -----------------------------------------
    narrative_choke = (
        ideological.soft_power_score
        + ideological.cultural_export_strength
        + ideological.diaspora_influence
        + foreign_relations.diplomatic_reach_score
    ) / 4.0 * 100.0

    # --- Composite -----------------------------------------------------------
    sis = (
        0.25 * econ_weight
        + 0.25 * mil_weight
        + 0.20 * alliance_value
        + 0.15 * resource_crit
        + 0.15 * narrative_choke
    )

    # Anchor bonus: if we have a GLS score, it serves as a sanity anchor (small weight)
    if gls_score is not None:
        sis = 0.90 * sis + 0.10 * gls_score

    return round(_clamp(sis), 2)


# ---------------------------------------------------------------------------
# Convenience bundle
# ---------------------------------------------------------------------------

def compute_all_scores(
    political:          "PoliticalLayer",
    economic:           "EconomicLayer",
    ideological:        "IdeologicalLayer",
    military:           "MilitaryLayer",
    media:              "MediaLayer",
    population:         "PopulationLayer",
    foreign_relations:  "ForeignRelationsLayer",
    current_state:      "CurrentStateLayer",
    gls_score:          Optional[float] = None,
) -> dict:
    """
    Compute all five SCIPS scores in one call.

    Returns a dict with keys: 'css', 'pci', 'irs', 'ifs', 'sis'.
    """
    return {
        "css": compute_css(political, economic, ideological, population, current_state),
        "pci": compute_pci(political, media),
        "irs": compute_irs(military, economic, ideological, foreign_relations),
        "ifs": compute_ifs(political, economic, population, current_state),
        "sis": compute_sis(economic, military, foreign_relations, ideological, gls_score),
    }

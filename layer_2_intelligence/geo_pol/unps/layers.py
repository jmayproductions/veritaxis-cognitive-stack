"""
UNPS Extended Layers
====================
Five additional intelligence layers that expand SCIPS's 10 into the full
15-layer Ultimate Nation Profile Schema (UNPS v1.0).

New layers:
  11. IdentityLayer            – civilizational DNA + constitutional identity
  12. HistoricalTimelineLayer  – causal history engine with TimelineEvent log
  13. PowerStructureLayer      – formal + informal + shadow power topology
  14. PerceptionFractureLayer  – internal belief/reality fractures (RFPWS + CIVWS)
  15. InstabilityPressureLayer – accumulating breaking-point signals (IAI + Collapse Risk)

These layers sit alongside the existing SCIPS 10:
  1.  OriginLayer            6.  MediaLayer
  2.  PoliticalLayer         7.  PopulationLayer
  3.  EconomicLayer          8.  ForeignRelationsLayer
  4.  IdeologicalLayer       9.  CurrentStateLayer
  5.  MilitaryLayer         10.  TrajectoryLayer

System signal references:
  RFPWS  – Regional Fragmentation & Political Weakness Signal  (PerceptionFractureLayer)
  CIVWS  – Civil Volatility & Worldview Signal                 (PerceptionFractureLayer)
  IAI    – Instability Accumulation Index                      (InstabilityPressureLayer)
  MRSS   – Model Recalibration Stability Signal                (InstabilityPressureLayer → MRSS hook)
  SEIS   – Self-Evolving Intelligence Signal                   (all layers, learning trigger)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Supporting type – TimelineEvent
# ---------------------------------------------------------------------------

@dataclass
class TimelineEvent:
    """
    A single causal node in the nation's historical record.

    ``causal_chain_ids`` links to other event_ids caused by or causing this
    event, enabling graph traversal of historical causality chains.
    """

    event_id: str = ""
    date_range: str = ""
    """e.g. '1939-1945', '2003', '1789-07-14'."""

    event_type: str = ""
    """
    Taxonomy:
      war / civil_war / coup / revolution / regime_change /
      economic_shock / colonial_occupation / independence / treaty /
      natural_disaster / genocide / insurgency / election / other
    """

    actors: List[str] = field(default_factory=list)
    """Primary actors (states, factions, leaders)."""

    outcome: str = ""
    """One-sentence factual outcome."""

    long_term_effect: str = ""
    """One-sentence lasting systemic effect."""

    severity_index: float = 0.0
    """0-1: objective severity (casualties, territorial loss, institutional damage)."""

    causal_chain_ids: List[str] = field(default_factory=list)
    """event_ids causally linked to this event."""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self.event_id,
            "date_range": self.date_range,
            "event_type": self.event_type,
            "actors": self.actors,
            "outcome": self.outcome,
            "long_term_effect": self.long_term_effect,
            "severity_index": self.severity_index,
            "causal_chain_ids": self.causal_chain_ids,
        }


# ---------------------------------------------------------------------------
# Layer 11 — Identity
# ---------------------------------------------------------------------------

@dataclass
class IdentityLayer:
    """
    Foundational identity — what the country fundamentally IS.

    Frames every other layer with the civilizational and constitutional
    context that explains why the state behaves as it does.

    UNPS Layer 11.
    """

    country_name: str = ""
    iso_alpha2: str = ""
    iso_alpha3: str = ""
    iso_numeric: str = ""

    founding_date: Optional[str] = None
    """ISO 8601-style date or partial year, e.g. '1776-07-04' or '1947'."""

    origin_type: str = ""
    """
    How the modern state formed:
      'empire_successor' / 'colonial_independence' / 'revolution' /
      'merger' / 'mandate' / 'partition' / 'secession' / 'other'
    """

    civilizational_cluster: str = ""
    """
    Huntingtonian-style civilizational bloc:
      'western' / 'sinic' / 'islamic' / 'slavic-orthodox' /
      'indic' / 'sub-saharan' / 'latin-american' / 'japanese' / 'hybrid'
    """

    governing_model: str = ""
    """
    Regime type:
      'liberal_democracy' / 'electoral_democracy' / 'hybrid' /
      'authoritarian' / 'theocracy' / 'constitutional_monarchy' /
      'military_junta' / 'one-party_state' / 'failed_state'
    """

    official_languages: List[str] = field(default_factory=list)

    recognized_by_un: bool = True
    un_seat_date: Optional[str] = None
    """Year admitted to the United Nations."""

    legal_system_type: str = ""
    """'common_law' / 'civil_law' / 'sharia' / 'mixed' / 'customary' / 'socialist'."""

    state_ideology: str = ""
    """Core declared or de-facto guiding ideology."""

    national_identity_strength: float = 0.5
    """0-1: cohesion of a shared sense of nationhood across the population."""

    diaspora_size_millions: float = 0.0
    """Approximate diaspora size in millions."""

    soft_power_brand_score: float = 50.0
    """0-100: global brand perception (analogue: Portland/Monocle soft power index)."""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "country_name": self.country_name,
            "iso_alpha2": self.iso_alpha2,
            "iso_alpha3": self.iso_alpha3,
            "iso_numeric": self.iso_numeric,
            "founding_date": self.founding_date,
            "origin_type": self.origin_type,
            "civilizational_cluster": self.civilizational_cluster,
            "governing_model": self.governing_model,
            "official_languages": self.official_languages,
            "recognized_by_un": self.recognized_by_un,
            "un_seat_date": self.un_seat_date,
            "legal_system_type": self.legal_system_type,
            "state_ideology": self.state_ideology,
            "national_identity_strength": self.national_identity_strength,
            "diaspora_size_millions": self.diaspora_size_millions,
            "soft_power_brand_score": self.soft_power_brand_score,
        }


# ---------------------------------------------------------------------------
# Layer 12 — Historical Timeline
# ---------------------------------------------------------------------------

@dataclass
class HistoricalTimelineLayer:
    """
    Causal history engine — why is the state organised as it is?

    ``timeline_events`` is a chronological list of TimelineEvent records.
    Derived scores are recomputed by ``metrics.compute_historical_stability``
    and ``metrics.compute_conflict_frequency``.

    UNPS Layer 12.
    """

    timeline_events: List[TimelineEvent] = field(default_factory=list)

    historical_stability_score: float = 50.0
    """0-100: higher = more stable, continuous statehood (computed)."""

    conflict_frequency_index: float = 50.0
    """0-100: higher = more conflict-prone history (computed)."""

    regime_change_count: int = 0
    """Number of fundamental regime changes since founding."""

    revolution_count: int = 0
    """Major revolutions or state-transforming upheavals."""

    colonial_duration_years: int = 0
    """Total years under colonial rule or foreign occupation."""

    independence_year: Optional[int] = None
    """Year of modern independence (if applicable)."""

    formative_trauma_score: float = 0.0
    """0-1: depth of collective historical trauma (genocide, mass starvation, occupation)."""

    civilizational_continuity_score: float = 0.5
    """0-1: degree pre-modern cultural identity persists in current institutions."""

    territorial_change_count: int = 0
    """Number of significant border or sovereignty changes since founding."""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timeline_events": [e.to_dict() for e in self.timeline_events],
            "historical_stability_score": self.historical_stability_score,
            "conflict_frequency_index": self.conflict_frequency_index,
            "regime_change_count": self.regime_change_count,
            "revolution_count": self.revolution_count,
            "colonial_duration_years": self.colonial_duration_years,
            "independence_year": self.independence_year,
            "formative_trauma_score": self.formative_trauma_score,
            "civilizational_continuity_score": self.civilizational_continuity_score,
            "territorial_change_count": self.territorial_change_count,
        }


# ---------------------------------------------------------------------------
# Layer 13 — Power Structure
# ---------------------------------------------------------------------------

@dataclass
class PowerStructureLayer:
    """
    Formal + informal + shadow power topology — who actually runs things.

    Maps both the constitutional chain of command and the real network of
    interests: oligarchs, intelligence organs, clergy, foreign handlers,
    military factions.

    Feeds: shadow_power_score, institutional_integrity_score.
    UNPS Layer 13.
    """

    # Formal government
    head_of_state: str = ""
    head_of_government: str = ""
    ruling_party_or_faction: str = ""

    legislature_type: str = ""
    """'unicameral' / 'bicameral' / 'consultative' / 'none'."""

    judiciary_independence: float = 0.5
    """0-1: courts free from executive pressure."""

    # Informal networks
    informal_power_networks: List[str] = field(default_factory=list)
    """Named actors/networks outside formal government (e.g. 'Kremlin siloviki')."""

    intelligence_agencies: List[str] = field(default_factory=list)
    """Significant intelligence and security apparatus organs."""

    elite_families_or_blocs: List[str] = field(default_factory=list)
    """Oligarchic families, conglomerates, or dynastic blocs with political power."""

    corporate_capture_index: float = 0.0
    """0-1: degree corporate interests capture policy-making."""

    military_in_politics: float = 0.0
    """0-1: degree military directly shapes or constrains civilian government."""

    religious_authority_score: float = 0.0
    """0-1: clerical / theocratic influence on governance."""

    # Foreign influence
    foreign_influence_nodes: List[str] = field(default_factory=list)
    """External actors with documented domestic influence."""

    foreign_influence_index: float = 0.0
    """0-1: degree foreign actors shape domestic political outcomes."""

    # Corruption + succession
    corruption_index: float = 0.5
    """0-1: 1 = maximally corrupt (inverted CPI normalised to 0-1)."""

    succession_crisis_risk: float = 0.0
    """0-1: likelihood of violent / chaotic succession in next 12m."""

    elite_cohesion: float = 0.5
    """0-1: how unified are the ruling elites (low = coup terrain)."""

    # Derived scores (set by metrics module)
    shadow_power_score: float = 0.0
    """0-100: power concentrated outside formal structures."""

    institutional_integrity_score: float = 50.0
    """0-100: degree formal institutions hold real governing authority."""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "head_of_state": self.head_of_state,
            "head_of_government": self.head_of_government,
            "ruling_party_or_faction": self.ruling_party_or_faction,
            "legislature_type": self.legislature_type,
            "judiciary_independence": self.judiciary_independence,
            "informal_power_networks": self.informal_power_networks,
            "intelligence_agencies": self.intelligence_agencies,
            "elite_families_or_blocs": self.elite_families_or_blocs,
            "corporate_capture_index": self.corporate_capture_index,
            "military_in_politics": self.military_in_politics,
            "religious_authority_score": self.religious_authority_score,
            "foreign_influence_nodes": self.foreign_influence_nodes,
            "foreign_influence_index": self.foreign_influence_index,
            "corruption_index": self.corruption_index,
            "succession_crisis_risk": self.succession_crisis_risk,
            "elite_cohesion": self.elite_cohesion,
            "shadow_power_score": self.shadow_power_score,
            "institutional_integrity_score": self.institutional_integrity_score,
        }


# ---------------------------------------------------------------------------
# Layer 14 — Perception & Reality Fracture
# ---------------------------------------------------------------------------

@dataclass
class PerceptionFractureLayer:
    """
    How divided the country is internally across perception, belief, and
    information — where official narrative diverges from lived reality.

    Built from RFPWS (Regional Fragmentation & Political Weakness Signal)
    and CIVWS (Civil Volatility & Worldview Signal).

    UNPS Layer 14.
    """

    # Structural fractures
    ethnic_fracture_index: float = 0.0
    """0-1: ethnic / linguistic fractionalization (ELF measure)."""

    religious_fracture_index: float = 0.0
    """0-1: inter-religious tension and competing legitimacy claims."""

    regional_fracture_index: float = 0.0
    """0-1: centre–periphery tensions and separatist pressure."""

    class_fracture_index: float = 0.0
    """0-1: wealth-class conflict and economic resentment mobilisation."""

    political_polarization: float = 0.0
    """0-1: affective polarization between political blocs."""

    # Information / narrative fractures
    media_echo_chambers: float = 0.0
    """0-1: fragmentation of shared information reality into isolated bubbles."""

    official_vs_street_narrative_gap: float = 0.0
    """0-1: divergence between state narrative and lived public experience."""

    disinformation_saturation: float = 0.0
    """0-1: share of information environment contaminated by fabricated content."""

    # Derived fracture scores (computed by metrics module)
    internal_fracture_index: float = 0.0
    """0-100: RFPWS composite — overall internal fragmentation risk."""

    belief_divergence_score: float = 0.0
    """0-100: CIVWS — spread of incompatible belief clusters within the population."""

    information_isolation_score: float = 0.0
    """0-100: epistemic isolation — sub-populations unable to share common information base."""

    civws_score: float = 0.0
    """0-100: raw CIVWS pipeline output."""

    rfpws_score: float = 0.0
    """0-100: raw RFPWS pipeline output."""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ethnic_fracture_index": self.ethnic_fracture_index,
            "religious_fracture_index": self.religious_fracture_index,
            "regional_fracture_index": self.regional_fracture_index,
            "class_fracture_index": self.class_fracture_index,
            "political_polarization": self.political_polarization,
            "media_echo_chambers": self.media_echo_chambers,
            "official_vs_street_narrative_gap": self.official_vs_street_narrative_gap,
            "disinformation_saturation": self.disinformation_saturation,
            "internal_fracture_index": self.internal_fracture_index,
            "belief_divergence_score": self.belief_divergence_score,
            "information_isolation_score": self.information_isolation_score,
            "civws_score": self.civws_score,
            "rfpws_score": self.rfpws_score,
        }


# ---------------------------------------------------------------------------
# Layer 15 — Instability & Pressure
# ---------------------------------------------------------------------------

@dataclass
class InstabilityPressureLayer:
    """
    Accumulating breaking-point detection — pressure signals that precede
    state failure or acute crisis.

    Implements the Instability Accumulation Index (IAI) and Collapse Risk
    Score.  Feeds MRSS directly as a simulation input layer.

    UNPS Layer 15.
    """

    # Pressure inputs (0-1)
    economic_stress_index: float = 0.0
    """0-1: unemployment surge, inflation spiral, debt default proximity."""

    political_instability_index: float = 0.0
    """0-1: protest intensity, coup risk, election violence, leadership vacuum."""

    narrative_collapse_risk: float = 0.0
    """0-1: state narrative losing coherence in the face of counter-evidence."""

    external_pressure_index: float = 0.0
    """0-1: military encirclement, sanctions, proxy war, coercive diplomacy."""

    humanitarian_stress: float = 0.0
    """0-1: food insecurity, health system collapse, mass displacement."""

    # Structural vulnerability
    state_capacity_erosion: float = 0.0
    """0-1: degree the state can no longer deliver governance, security, services."""

    legitimacy_deficit: float = 0.0
    """0-1: public doubt in the state's right or ability to govern."""

    security_apparatus_loyalty: float = 0.5
    """0-1: armed forces' loyalty to current government (low = coup terrain)."""

    # Breaking-point trigger flags (set by compute_iai)
    economic_trigger_breached: bool = False
    political_trigger_breached: bool = False
    narrative_trigger_breached: bool = False
    external_trigger_breached: bool = False

    # Computed outputs (set by metrics module)
    iai_score: float = 0.0
    """0-100: Instability Accumulation Index — compound systemic pressure gauge."""

    collapse_risk_score: float = 0.0
    """0-100: probability of state collapse / fragmentation in <12m, ×100."""

    short_term_stability_forecast: str = "stable"
    """'stable' / 'declining' / 'critical' / 'imminent_collapse'."""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "economic_stress_index": self.economic_stress_index,
            "political_instability_index": self.political_instability_index,
            "narrative_collapse_risk": self.narrative_collapse_risk,
            "external_pressure_index": self.external_pressure_index,
            "humanitarian_stress": self.humanitarian_stress,
            "state_capacity_erosion": self.state_capacity_erosion,
            "legitimacy_deficit": self.legitimacy_deficit,
            "security_apparatus_loyalty": self.security_apparatus_loyalty,
            "economic_trigger_breached": self.economic_trigger_breached,
            "political_trigger_breached": self.political_trigger_breached,
            "narrative_trigger_breached": self.narrative_trigger_breached,
            "external_trigger_breached": self.external_trigger_breached,
            "iai_score": self.iai_score,
            "collapse_risk_score": self.collapse_risk_score,
            "short_term_stability_forecast": self.short_term_stability_forecast,
        }


# ---------------------------------------------------------------------------
# Module-level convenience registers
# ---------------------------------------------------------------------------

UNPS_LAYER_NAMES = (
    "identity",
    "historical_timeline",
    "power_structure",
    "perception_fracture",
    "instability_pressure",
)

UNPS_LAYER_MAP: Dict[str, type] = {
    "identity":              IdentityLayer,
    "historical_timeline":   HistoricalTimelineLayer,
    "power_structure":       PowerStructureLayer,
    "perception_fracture":   PerceptionFractureLayer,
    "instability_pressure":  InstabilityPressureLayer,
}

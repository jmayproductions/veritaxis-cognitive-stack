"""
SCIPS Layer Definitions
=======================
Ten intelligence layers that form the spine of every DynamicIntelligenceObject (DIO).

Each layer is a dataclass organised around a single analytical dimension of a country
profile.  Layers are *populated by agents* (see agents.py) and *updated by the
learning loop* (see learning_loop.py).  They are intentionally lightweight — raw
data containers with validated defaults, not computation.

Layer map
---------
1.  OriginLayer           – historical foundation & civilizational legacy
2.  PoliticalLayer        – governance & power-structure
3.  EconomicLayer         – size, structure, vulnerability, opportunity
4.  IdeologicalLayer      – values, soft power, narrative identity
5.  MilitaryLayer         – hard power & security capability
6.  MediaLayer            – information environment & narrative control
7.  PopulationLayer       – human geography & social forces
8.  ForeignRelationsLayer – alliances, rivalries, dependencies
9.  CurrentStateLayer     – present-moment active crises & risk flags
10. TrajectoryLayer       – forward projection, trends, probabilities

System module references (used by downstream SCIPS components):
  CDES   – Conflict & Domestic Event Signal (OriginLayer, MilitaryLayer)
  MRSS   – Model Recalibration Stability Signal (all layers via learning loop)
  CNDFIS – Cross-National Dependency & Flow Intelligence Signal (EconomicLayer, ForeignRelationsLayer)
  MPCOES – Media-Political Congruence & Opinion Effect Signal (MediaLayer, IdeologicalLayer)
  DCDS   – Domestic Cohesion & Demographic Signal (PopulationLayer)
  FMGS   – Foreign Manoeuvre & Geopolitical Signal (ForeignRelationsLayer, MilitaryLayer)
  CIBFS  – Crisis Indicator & Black Flag Signal (CurrentStateLayer)
  RFPWS  – Regional Fragmentation & Political Weakness Signal (CurrentStateLayer, IFS algorithm)
  AIDDS  – Authoritarian Indicator & Democratic Deficit Signal (PoliticalLayer)
  MSIS   – Military Strength & Intelligence Signal (MilitaryLayer)
  SMCMS  – Social Media & Counter-Narrative Mapping Signal (MediaLayer)
  CSIADS – Cyber-Security & Information-Attack Detection Signal (MilitaryLayer, MediaLayer)
  CTV    – Civilizational Tension Vector (IdeologicalLayer, OriginLayer)
  IAI    – Influence Asymmetry Indicator (ForeignRelationsLayer, IdeologicalLayer)
  SEIS   – Self-Evolving Intelligence Signal (TrajectoryLayer, learning loop)
  GTRVS  – Ground Truth Reliability Validation Score (learning loop)
  UPACCS – Uncertainty-Propagation & Confidence Ceiling Score (all layers, confidence)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Layer 1 — Origin
# ---------------------------------------------------------------------------

@dataclass
class OriginLayer:
    """
    Historical foundation — how the nation came to be and what shaped it.

    Feeds: CDES, CTV, SEIS
    """

    founding_year: Optional[int] = None
    """Year of modern statehood / independence."""

    colonial_history: List[str] = field(default_factory=list)
    """Colonial powers that controlled territory (e.g. ['British', 'French'])."""

    independence_events: List[str] = field(default_factory=list)
    """Defining independence events (e.g. ['1776 Declaration', 'Partition 1947'])."""

    historical_trauma_index: float = 0.0
    """0-1: depth of collective historical trauma (genocide, occupation, famine)."""

    civilizational_legacy: str = ""
    """Civilizational heritage (e.g. 'Ottoman', 'Persian', 'Confucian', 'Western Liberal')."""

    formative_conflicts: List[str] = field(default_factory=list)
    """Wars / revolutions that shaped the modern state identity."""

    ideological_origins: str = ""
    """Foundational ideology at time of modern state formation."""

    constitutional_basis: str = ""
    """Type of constitutional order (e.g. 'Written Federal', 'Unwritten Parliamentary')."""

    territorial_dispute_history: List[str] = field(default_factory=list)
    """Historic and ongoing territorial disputes that shape foreign policy."""

    cultural_continuity_score: float = 0.5
    """0-1: degree to which pre-modern cultural identity is preserved in state institutions."""

    state_age_years: Optional[int] = None
    """Age of the current political entity in years (computed from founding_year if not set)."""


# ---------------------------------------------------------------------------
# Layer 2 — Political
# ---------------------------------------------------------------------------

@dataclass
class PoliticalLayer:
    """
    Political power structure — who holds power, how they got it, how stable it is.

    Feeds: AIDDS, RFPWS, MRSS
    """

    government_type: str = ""
    """e.g. 'Federal Presidential Republic', 'Constitutional Monarchy', 'Single-Party State'."""

    regime_stability_index: float = 0.5
    """0-1: probability the current regime survives the next 12 months without upheaval."""

    power_concentration_score: float = 0.5
    """0-1: degree to which political power is concentrated in a single actor/faction."""

    electoral_integrity: float = 0.5
    """0-1: V-Dem style scoring of free, fair, competitive elections."""

    corruption_perception_index: float = 50.0
    """0-100: CPI scale (100 = clean, 0 = deeply corrupt)."""

    legislative_effectiveness: float = 0.5
    """0-1: capacity of the legislature to pass stable, enforceable law."""

    judicial_independence: float = 0.5
    """0-1: degree courts operate free from executive/political pressure."""

    succession_certainty: float = 0.5
    """0-1: clarity and stability of leadership succession mechanism."""

    opposition_strength: float = 0.3
    """0-1: capacity of opposition parties / movements to challenge the government."""

    civil_society_strength: float = 0.4
    """0-1: vibrancy and independence of NGOs, unions, and non-state actors."""

    head_of_state: str = ""
    """Name and title of the current head of state."""

    head_of_government: str = ""
    """Name and title of the current head of government (may equal head_of_state)."""

    key_factions: List[str] = field(default_factory=list)
    """Major political factions / parties shaping governance (up to 5)."""

    term_limit_respected: Optional[bool] = None
    """Whether constitutional term limits are currently respected (None = N/A)."""

    military_in_politics: float = 0.0
    """0-1: degree to which military directly shapes or constrains civilian government."""


# ---------------------------------------------------------------------------
# Layer 3 — Economic
# ---------------------------------------------------------------------------

@dataclass
class EconomicLayer:
    """
    Economic profile — size, structure, vulnerabilities, and strategic leverage.

    Feeds: CNDFIS, MRSS
    """

    gdp_usd: float = 0.0
    """Nominal GDP in USD."""

    gdp_per_capita: float = 0.0
    """Nominal GDP per capita in USD."""

    gdp_growth_rate: float = 0.0
    """Annual real GDP growth rate (%)."""

    gini_coefficient: float = 0.35
    """Income inequality (0 = perfect equality, 1 = maximum inequality)."""

    inflation_rate: float = 0.0
    """Annual CPI inflation rate (%)."""

    unemployment_rate: float = 0.0
    """Headline unemployment rate (%)."""

    debt_to_gdp: float = 0.5
    """Government debt as a ratio of GDP (0.5 = 50%)."""

    trade_balance_bn: float = 0.0
    """Current account trade balance in USD billions (positive = surplus)."""

    foreign_reserves_bn: float = 0.0
    """Foreign exchange reserves in USD billions."""

    sanction_exposure: float = 0.0
    """0-1: degree of exposure to existing international sanctions."""

    dollarization_index: float = 0.0
    """0-1: reliance on USD for domestic trade and reserve holdings."""

    resource_dependency: float = 0.0
    """0-1: degree to which the economy depends on a single commodity export."""

    major_sectors: List[str] = field(default_factory=list)
    """Top economic sectors by GDP share (e.g. ['Services', 'Manufacturing', 'Energy'])."""

    key_exports: List[str] = field(default_factory=list)
    """Top export products or categories."""

    key_imports: List[str] = field(default_factory=list)
    """Top import products or categories."""

    cbdc_status: str = "none"
    """Central bank digital currency status: 'none', 'researching', 'piloting', 'launched'."""

    crypto_adoption_index: float = 0.0
    """0-1: population crypto adoption and regulatory openness."""


# ---------------------------------------------------------------------------
# Layer 4 — Ideological
# ---------------------------------------------------------------------------

@dataclass
class IdeologicalLayer:
    """
    Ideological/cultural identity — values, narrative, and projection of soft power.

    Feeds: MPCOES, CTV, IAI
    """

    dominant_ideology: str = ""
    """State's dominant political/social ideology (e.g. 'Liberal Democracy', 'Nationalist Islamism')."""

    religious_influence_score: float = 0.3
    """0-1: degree religion formally shapes law, governance, and public life."""

    nationalism_index: float = 0.5
    """0-1: strength of nationalist identity as a political mobilisation force."""

    soft_power_score: float = 0.3
    """0-1: overall soft power capacity (Monocle/Portland composite analogue)."""

    cultural_export_strength: float = 0.3
    """0-1: global reach of cultural exports (film, music, cuisine, language)."""

    diaspora_influence: float = 0.2
    """0-1: political and economic influence exercised through diaspora communities."""

    value_alignment_with_west: float = 0.5
    """0-1: alignment with liberal democratic norms (press freedom, rule of law, rights)."""

    internal_narrative_coherence: float = 0.5
    """0-1: how unified and consistent the state's self-narrative is domestically."""

    anti_westernism_index: float = 0.2
    """0-1: degree to which state ideology is built on opposition to Western order."""

    religious_tension_score: float = 0.2
    """0-1: internal religious tensions that could affect governance or stability."""

    primary_languages: List[str] = field(default_factory=list)
    """Official and dominant spoken languages."""

    major_religions: List[str] = field(default_factory=list)
    """Major religious traditions and approximate share of population."""

    ideological_export_vectors: List[str] = field(default_factory=list)
    """Mechanisms used to export ideology abroad (e.g. 'Confucius Institutes', 'Al-Arabiya')."""


# ---------------------------------------------------------------------------
# Layer 5 — Military
# ---------------------------------------------------------------------------

@dataclass
class MilitaryLayer:
    """
    Military and security capability — hard power projection and internal security.

    Feeds: MSIS, CDES, CSIADS, FMGS
    """

    active_personnel: int = 0
    """Active duty military personnel."""

    reserve_personnel: int = 0
    """Reserve / paramilitary personnel."""

    military_budget_usd: float = 0.0
    """Annual military expenditure in USD."""

    military_budget_pct_gdp: float = 0.0
    """Military expenditure as % of GDP."""

    nuclear_capability: bool = False
    """Whether the nation possesses declared or widely acknowledged nuclear weapons."""

    nuclear_warheads: int = 0
    """Estimated warhead stockpile (0 if non-nuclear)."""

    cyber_offense_score: float = 0.0
    """0-1: capability to conduct offensive cyber operations (NCSI / Belfer style)."""

    cyber_defense_score: float = 0.0
    """0-1: resilience and capability of national cyber defence infrastructure."""

    power_projection_capability: float = 0.0
    """0-1: ability to project military force beyond national borders."""

    domestic_insurgency_risk: float = 0.0
    """0-1: probability of active domestic insurgency / terrorism impacting stability."""

    alliance_military_strength: float = 0.0
    """0-1: force-multiplier value of formal military alliances (e.g. NATO mutual defence)."""

    space_capability: float = 0.0
    """0-1: military-relevant space capability (ISR, GPS, ASAT)."""

    drone_capability: str = "none"
    """Combat drone capability: 'none', 'limited', 'advanced', 'leading'."""

    bio_chem_capability: bool = False
    """Suspected or known biological / chemical weapons capability."""

    key_weapons_systems: List[str] = field(default_factory=list)
    """Signature weapons systems (e.g. ['F-35', 'S-400', 'DF-41'])."""

    defence_industrial_base: float = 0.3
    """0-1: sophistication and self-sufficiency of domestic defence industry."""


# ---------------------------------------------------------------------------
# Layer 6 — Media
# ---------------------------------------------------------------------------

@dataclass
class MediaLayer:
    """
    Media and narrative control — information environment and information warfare posture.

    Feeds: MPCOES, SMCMS, CSIADS
    """

    state_media_control_score: float = 0.3
    """0-1: proportion of media ecosystem under direct state ownership or editorial control."""

    disinformation_activity_score: float = 0.2
    """0-1: attributed state-sponsored disinformation campaigns (EU DisinfoLab, DFRLab)."""

    press_freedom_index: float = 0.5
    """0-1: press freedom (RSF style, 1 = fully free, 0 = fully restricted)."""

    social_media_penetration: float = 0.5
    """0-1: share of population on major social media platforms."""

    narrative_export_score: float = 0.3
    """0-1: reach of state-aligned international media (e.g. RT, CCTV, Al-Jazeera)."""

    information_warfare_capability: float = 0.2
    """0-1: assessed offensive information operations capability."""

    bot_network_estimated_size: int = 0
    """Estimated number of coordinated inauthentic accounts attributable to this state."""

    censorship_index: float = 0.2
    """0-1: degree of domestic internet and media censorship (Freedom House Net style)."""

    foreign_media_access: float = 0.7
    """0-1: degree to which foreign media is accessible to the domestic population."""

    elite_media_capture: float = 0.3
    """0-1: degree to which oligarch or state proxies control nominally independent outlets."""

    primary_narrative_themes: List[str] = field(default_factory=list)
    """Dominant state-promoted narrative themes (e.g. ['Sovereignty threat', 'Economic miracle'])."""

    counter_narrative_capacity: float = 0.3
    """0-1: capacity to counter foreign information operations targeting this state."""


# ---------------------------------------------------------------------------
# Layer 7 — Population
# ---------------------------------------------------------------------------

@dataclass
class PopulationLayer:
    """
    Population and social dynamics — human geography and social forces.

    Feeds: DCDS, RFPWS
    """

    total_population: int = 0
    """Total population."""

    population_growth_rate: float = 0.0
    """Annual growth rate (%)."""

    youth_bulge_ratio: float = 0.0
    """Share of population aged 15-29 (0-1). Higher = more demographic pressure."""

    urban_ratio: float = 0.5
    """Share of population living in urban areas (0-1)."""

    literacy_rate: float = 0.9
    """Adult literacy rate (0-1)."""

    human_development_index: float = 0.7
    """UNDP HDI composite (0-1)."""

    social_cohesion_score: float = 0.5
    """0-1: trust in institutions and inter-group solidarity."""

    protest_propensity: float = 0.2
    """0-1: historical frequency and scale of mass protests (ACLED calibrated)."""

    religious_diversity_index: float = 0.3
    """0-1: ELF-style religious fractionalization score."""

    ethnic_fragmentation_index: float = 0.3
    """0-1: Fearon-Laitin ethnic fractionalization score."""

    life_expectancy: float = 70.0
    """Average life expectancy in years."""

    median_age: float = 30.0
    """Median population age in years."""

    refugee_displacement_pct: float = 0.0
    """Share of population that is displaced (refugees + IDPs) (0-1)."""

    brain_drain_risk: float = 0.2
    """0-1: risk of skilled emigration undermining human capital base."""

    key_ethnic_groups: List[str] = field(default_factory=list)
    """Major ethnic communities and approximate share (e.g. ['Pashtun 42%', 'Tajik 27%'])."""


# ---------------------------------------------------------------------------
# Layer 8 — Foreign Relations
# ---------------------------------------------------------------------------

@dataclass
class ForeignRelationsLayer:
    """
    External relations — alliances, rivalries, dependencies, and multilateral position.

    Feeds: FMGS, CNDFIS, IAI
    """

    alliances: List[str] = field(default_factory=list)
    """Formal defence/security alliances and significant pacts."""

    adversaries: List[str] = field(default_factory=list)
    """Declared or de-facto strategic rivals / adversaries."""

    contested_relationships: List[str] = field(default_factory=list)
    """Relationships that are neither allied nor adversarial (ambiguous / transactional)."""

    un_security_council_permanent: bool = False
    """Whether this nation is a P5 UN Security Council member."""

    un_security_council_elected: bool = False
    """Whether this nation currently holds an elected UNSC seat."""

    regional_bloc_memberships: List[str] = field(default_factory=list)
    """Membership in regional / economic blocs (e.g. ['EU', 'ASEAN', 'AU', 'Mercosur'])."""

    bilateral_trade_dependencies: Dict[str, float] = field(default_factory=dict)
    """Top trading partners mapped to share of total trade (e.g. {'China': 0.22, 'US': 0.18})."""

    sanctions_imposing_on: List[str] = field(default_factory=list)
    """Countries on which this nation has imposed sanctions."""

    sanctions_under: List[str] = field(default_factory=list)
    """Sanction regimes currently applied to this nation."""

    diplomatic_reach_score: float = 0.5
    """0-1: breadth and quality of diplomatic network (embassy count / UN engagement)."""

    soft_power_reach_countries: int = 0
    """Number of countries with a measurable cultural/narrative footprint from this state."""

    treaty_obligation_score: float = 0.5
    """0-1: breadth and adherence quality of multilateral treaty commitments."""

    international_court_deference: float = 0.5
    """0-1: degree of compliance with ICJ, ICC, and international arbitration rulings."""

    proxy_network_strength: float = 0.0
    """0-1: strength of non-state proxy networks used to extend influence abroad."""


# ---------------------------------------------------------------------------
# Layer 9 — Current State
# ---------------------------------------------------------------------------

@dataclass
class CurrentStateLayer:
    """
    Present-moment active crises, risk flags, and emerging opportunities.

    Feeds: CIBFS, RFPWS, CDES
    """

    political_crisis_flag: bool = False
    """Active constitutional crisis, executive power struggle, or coup attempt."""

    economic_crisis_flag: bool = False
    """Active sovereign debt, currency, or financial system crisis."""

    military_conflict_active: bool = False
    """Active interstate or intrastate armed conflict involving this nation."""

    active_conflict_zones: List[str] = field(default_factory=list)
    """Regions / provinces with active armed conflict."""

    humanitarian_crisis_level: int = 0
    """0-5 scale (UN OCHA INFORM analogue: 0=none, 5=catastrophic)."""

    elite_defection_risk: float = 0.1
    """0-1: probability of significant inner-circle defection in next 6 months."""

    international_isolation_score: float = 0.1
    """0-1: degree of diplomatic / economic isolation from the international community."""

    internal_fracture_hotspots: List[str] = field(default_factory=list)
    """Sub-national regions or communities at elevated fracture risk."""

    coup_risk_12m: float = 0.0
    """0-1: model probability of coup attempt in next 12 months."""

    mass_mobilization_risk_12m: float = 0.1
    """0-1: probability of mass protest / uprising affecting governance in next 12 months."""

    economic_shock_in_progress: bool = False
    """Flag for an active macro shock (hyperinflation, bank run, supply chain collapse)."""

    leadership_succession_imminent: bool = False
    """Credible succession event expected within 12 months."""

    sanctions_pressure_rising: bool = False
    """New or escalating sanction pressure from major blocs."""

    notes: str = ""
    """Free-text analyst note for context not captured by structured fields."""


# ---------------------------------------------------------------------------
# Layer 10 — Trajectory
# ---------------------------------------------------------------------------

@dataclass
class TrajectoryLayer:
    """
    Forward projection — trends, probabilities, wildcards, and model confidence.

    Feeds: SEIS, IAI, MRSS
    """

    stability_trend: str = "stable"
    """Directional trend: 'rising', 'stable', 'declining', 'collapsing'."""

    economic_trend: str = "stable"
    """Directional economic trend: 'rising', 'stable', 'declining', 'crisis'."""

    power_trend: str = "stable"
    """Hard + soft power trend: 'ascending', 'stable', 'declining', 'fragmenting'."""

    influence_trend: str = "stable"
    """Global influence trend: 'expanding', 'stable', 'contracting', 'isolated'."""

    collapse_probability_5yr: float = 0.05
    """0-1: model probability of state collapse / fragmentation in 5 years."""

    ascent_probability_5yr: float = 0.1
    """0-1: model probability of significant power ascent / bloc leadership in 5 years."""

    risk_horizon_years: int = 5
    """Projection horizon used for probability estimates."""

    probable_futures: List[str] = field(default_factory=list)
    """2-4 most likely scenarios (e.g. 'Gradual reform', 'Authoritarian consolidation')."""

    wildcard_scenarios: List[str] = field(default_factory=list)
    """Low-probability, high-impact scenarios (e.g. 'Nuclear incident', 'Sudden democratization')."""

    intervention_probability_5yr: float = 0.05
    """0-1: probability of significant external military intervention in 5 years."""

    regime_change_probability_5yr: float = 0.05
    """0-1: probability of regime change (any mechanism) in 5 years."""

    trajectory_confidence: float = 0.5
    """0-1: model confidence in these projections (lower for data-sparse nations)."""

    key_leading_indicators: List[str] = field(default_factory=list)
    """Observable indicators that would signal trajectory inflection (early warning)."""


# ---------------------------------------------------------------------------
# Utility — all layer classes for introspection
# ---------------------------------------------------------------------------

ALL_LAYERS = (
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

LAYER_NAMES = (
    "origin",
    "political",
    "economic",
    "ideological",
    "military",
    "media",
    "population",
    "foreign_relations",
    "current_state",
    "trajectory",
)

LAYER_MAP = dict(zip(LAYER_NAMES, ALL_LAYERS))

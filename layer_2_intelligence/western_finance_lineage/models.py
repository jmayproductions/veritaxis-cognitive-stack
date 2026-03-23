"""
Western Financial Power Lineage — Core Models
===============================================
Structured data models for tracing wealth lineage from medieval Europe
to modern financial power structures, covering banking dynasties,
institutional evolution, and cross-domain influence networks.

WFLS Architecture:
  WFLS-001 → Medieval Financial Genesis (1200–1500)
  WFLS-002 → Medici Banking System (1400–1600)
  WFLS-003 → Habsburg Financial-Military Complex (1500–1800)
  WFLS-004 → Rise of Central Banking & Rothschild Network (1700–1900)
  WFLS-005 → 20th Century Financial Consolidation
  WFLS-006 → Financial-Media-Political Nexus (2000–Present)
  WFLS-007 → Bank Cohesion Index (scoring metric)
  WFLS-008 → Follow-the-Money Agent Swarm (Veritaxis integration)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Tuple


# ─────────────────────────────────────────────────────────
# ENUMERATIONS
# ─────────────────────────────────────────────────────────

class FinancialEra(Enum):
    """Historical epochs in western financial power evolution."""
    MEDIEVAL        = "medieval"         # 1200–1500  (Church, Templars)
    RENAISSANCE     = "renaissance"      # 1400–1600  (Medici)
    IMPERIAL        = "imperial"         # 1500–1800  (Habsburgs, Fuggers)
    EARLY_MODERN    = "early_modern"     # 1700–1900  (Rothschilds, BoE)
    INDUSTRIAL      = "industrial"       # 1850–1950  (Morgan, Rockefeller)
    BRETTON_WOODS   = "bretton_woods"    # 1944–1971  (IMF, World Bank, USD hegemony)
    NEOLIBERAL      = "neoliberal"       # 1971–2000  (Financialization, deregulation)
    CONTEMPORARY    = "contemporary"     # 2000–Present (BlackRock, digital finance)


class EntityType(Enum):
    """Classification of financial power entities."""
    RELIGIOUS_INSTITUTION = "religious_institution"   # Church, Vatican
    MILITARY_ORDER        = "military_order"          # Knights Templar
    MERCHANT_FAMILY       = "merchant_family"         # Medici, Fuggers
    DYNASTY               = "dynasty"                 # Habsburg, Rothschild
    STATE_ACTOR           = "state_actor"             # Florence, Holy Roman Empire
    PROTO_BANK            = "proto_bank"              # Early merchant banks
    CENTRAL_BANK          = "central_bank"            # Bank of England, Federal Reserve
    INVESTMENT_BANK       = "investment_bank"         # Goldman Sachs, JPMorgan
    ASSET_MANAGER         = "asset_manager"           # BlackRock, Vanguard, State Street
    HEDGE_FUND            = "hedge_fund"              # Bridgewater, Citadel
    SOVEREIGN_FUND        = "sovereign_fund"          # GPIF, Saudi PIF
    MEDIA_CONGLOMERATE    = "media_conglomerate"      # News Corp, Comcast
    POLITICAL_NETWORK     = "political_network"       # PAC, donor network
    SUPRANATIONAL         = "supranational"           # IMF, World Bank, BIS
    INTELLIGENCE_NETWORK  = "intelligence_network"    # Rothschild intelligence, modern equivalents


class MechanismType(Enum):
    """Power mechanisms used across financial history."""
    TITHING              = "tithing"                # Church tax collection
    INDULGENCE           = "indulgence"             # Church financial instrument
    CRUSADE_FUNDING      = "crusade_funding"        # Temple/Church war financing
    CREDIT_LETTER        = "credit_letter"          # Proto-banking instruments
    DOUBLE_ENTRY_LEDGER  = "double_entry_ledger"    # Medici accounting innovation
    DEBT_ISSUANCE        = "debt_issuance"          # Sovereign/corporate debt
    WAR_FINANCING        = "war_financing"          # Military-financial complex
    RESOURCE_MONOPOLY    = "resource_monopoly"      # Silver, copper, oil control
    INFORMATION_ARBITRAGE= "information_arbitrage"  # First-mover intelligence (Rothschilds)
    BOND_MARKET          = "bond_market"            # Government bond markets
    CENTRAL_BANK_CHARTER = "central_bank_charter"  # Control of central banking
    CURRENCY_CONTROL     = "currency_control"       # Monetary policy leverage
    ASSET_MANAGEMENT     = "asset_management"       # AUM-based control
    BOARD_INTERLOCK      = "board_interlock"        # Cross-board memberships
    MEDIA_OWNERSHIP      = "media_ownership"        # Narrative control
    LOBBYING             = "lobbying"               # Policy capture
    CAMPAIGN_FINANCE     = "campaign_finance"       # Political donor networks
    REVOLVING_DOOR       = "revolving_door"         # Finance-government personnel flow
    EQUITY_OVERLAP       = "equity_overlap"         # Cross-institutional shareholding
    DARK_MONEY           = "dark_money"             # 501(c)(4) anonymous political spending


class InfluenceType(Enum):
    """Types of influence edges in the network graph."""
    FINANCIAL_CONTROL   = "financial_control"     # Direct ownership/control
    POLITICAL_LEVERAGE  = "political_leverage"    # Policy influence via debt/donation
    DYNASTIC_SUCCESSION = "dynastic_succession"   # Family inheritance of power
    INSTITUTIONAL_HEIR  = "institutional_heir"    # Organization inheriting function
    NARRATIVE_CONTROL   = "narrative_control"     # Media influence over discourse
    INTELLIGENCE_SHARE  = "intelligence_share"    # Information advantage sharing
    BOARD_MEMBERSHIP    = "board_membership"      # Shared executive/director
    EQUITY_STAKE        = "equity_stake"          # Ownership position
    LENDING_RELATIONSHIP= "lending_relationship"  # Creditor-debtor dynamic
    PARTNERSHIP         = "partnership"           # Formal alliance


class BCIInterpretation(Enum):
    """Bank Cohesion Index interpretation bands (WFLS-007)."""
    LOW_COHESION     = "low_cohesion"      # 0–20
    MODERATE         = "moderate"           # 21–50
    HIGH_COHESION    = "high_cohesion"     # 51–80
    SYSTEMIC_UNITY   = "systemic_unity"    # 81–100


# ─────────────────────────────────────────────────────────
# CORE ENTITY MODELS
# ─────────────────────────────────────────────────────────

@dataclass
class FinancialEntity:
    """
    A node in the western financial lineage graph.
    Represents families, institutions, orders, or organizations
    that have held significant financial power.
    """
    id: str                                          # Unique entity ID (slug)
    name: str                                        # Display name
    entity_type: EntityType
    era: FinancialEra
    active_period: Tuple[int, int]                   # (start_year, end_year) — use 9999 for present

    # Geographic anchoring
    origin_region: str                               # "Florence, Italy"
    peak_influence_region: str                       # "Pan-European"

    # Power profile
    mechanisms: List[MechanismType]                  # How they exercised power
    power_model: str                                 # One-line power model description
    peak_assets_usd: Optional[float] = None          # Inflation-adjusted estimate
    aum_usd: Optional[float] = None                  # Modern AUM (asset managers)

    # Lineage
    predecessor_ids: List[str] = field(default_factory=list)  # What they evolved from
    successor_ids:   List[str] = field(default_factory=list)  # What they became
    allied_entity_ids: List[str] = field(default_factory=list)

    # Intelligence
    key_figures: List[str] = field(default_factory=list)      # Named individuals
    key_events: List[str] = field(default_factory=list)        # Pivotal moments
    data_sources: List[str] = field(default_factory=list)     # Where evidence comes from

    # Analysis metadata
    wfls_id: Optional[str] = None                   # WFLS-00X reference
    analyst_notes: str = ""
    confidence: float = 0.8                          # Evidence confidence (0–1)

    @property
    def era_span_years(self) -> int:
        end = 2026 if self.active_period[1] == 9999 else self.active_period[1]
        return end - self.active_period[0]

    @property
    def is_active(self) -> bool:
        return self.active_period[1] == 9999

    def power_density_score(self) -> float:
        """
        Crude proxy for how concentrated the power model is:
        fewer mechanisms + higher confidence + longer era = higher density.
        """
        mech_factor = min(len(self.mechanisms) / 5, 1.0)
        era_factor   = min(self.era_span_years / 300, 1.0)
        return round((mech_factor * 0.4 + era_factor * 0.3 + self.confidence * 0.3), 3)


@dataclass
class PowerTransition:
    """
    A documented historical shift in the locus of financial power.
    The key_transition field from each WFLS item maps here.
    """
    id: str
    title: str
    era_from: FinancialEra
    era_to: FinancialEra
    approximate_year: int
    from_entity_id: str
    to_entity_id: str
    description: str
    key_mechanism_shift: str                          # What mechanism changed
    trigger_events: List[str] = field(default_factory=list)
    significance_score: float = 0.7                   # 0–1


@dataclass
class InfluenceEdge:
    """
    A directed edge in the influence graph between two entities.
    Captures direction, type, weight, and temporal validity.
    """
    source_id: str
    target_id: str
    influence_type: InfluenceType
    weight: float                                     # 0–1 (strength)
    era: FinancialEra
    active_years: Optional[Tuple[int, int]] = None   # (start, end)
    description: str = ""
    evidence: List[str] = field(default_factory=list)
    bidirectional: bool = False

    def is_dominant(self) -> bool:
        """Edge represents control (weight > 0.7) not just relationship."""
        return self.weight >= 0.7


# ─────────────────────────────────────────────────────────
# LINEAGE & NETWORK CONTAINERS
# ─────────────────────────────────────────────────────────

@dataclass
class DynasticChain:
    """
    A vertical lineage chain tracking how power transferred
    (Church → Knights Templar → Medici → Rothschilds → Fed → BlackRock).
    """
    chain_id: str
    name: str                                         # "Western Banking Mainline"
    description: str
    entity_ids: List[str]                             # In chronological order
    transition_ids: List[str]                         # PowerTransitions connecting them
    dominant_mechanism: MechanismType
    total_span_years: int
    power_continuity_score: float = 0.0               # How continuous was the power (0–1)

    def add_link(self, entity_id: str, transition_id: Optional[str] = None) -> None:
        self.entity_ids.append(entity_id)
        if transition_id:
            self.transition_ids.append(transition_id)


@dataclass
class InfluenceNetwork:
    """
    A complete bipartite influence network for a given era or topic.
    Used by OwnershipGraphAgent and InfluenceCorrelationAgent.
    """
    network_id: str
    name: str
    era: FinancialEra
    entities: Dict[str, FinancialEntity] = field(default_factory=dict)
    edges: List[InfluenceEdge] = field(default_factory=list)
    metadata: Dict[str, str] = field(default_factory=dict)

    def add_entity(self, entity: FinancialEntity) -> None:
        self.entities[entity.id] = entity

    def add_edge(self, edge: InfluenceEdge) -> None:
        self.edges.append(edge)

    def get_successors(self, entity_id: str) -> List[str]:
        return [e.target_id for e in self.edges if e.source_id == entity_id]

    def get_predecessors(self, entity_id: str) -> List[str]:
        return [e.source_id for e in self.edges if e.target_id == entity_id]

    def get_dominant_edges(self) -> List[InfluenceEdge]:
        return [e for e in self.edges if e.is_dominant()]

    def top_n_entities_by_out_degree(self, n: int = 5) -> List[Tuple[str, int]]:
        """Return top-N entities by number of outgoing influence edges."""
        counts: Dict[str, int] = {}
        for e in self.edges:
            counts[e.source_id] = counts.get(e.source_id, 0) + 1
        return sorted(counts.items(), key=lambda x: x[1], reverse=True)[:n]


# ─────────────────────────────────────────────────────────
# BANK COHESION INDEX (WFLS-007)
# ─────────────────────────────────────────────────────────

@dataclass
class BCIComponent:
    """One of five components in the Bank Cohesion Index."""
    name: str                                          # e.g. "EquityOverlap"
    raw_score: float                                   # 0–100
    weight: float = 0.2                                # Equal weighting default
    evidence: List[str] = field(default_factory=list)
    data_source: str = ""
    analyst_notes: str = ""

    @property
    def weighted_score(self) -> float:
        return self.raw_score * self.weight


@dataclass
class BCIScore:
    """
    Bank Cohesion Index result for a pair of institutions or a network cluster.

    Formula (WFLS-007):
        BCI = (EquityOverlap + BoardInterlocks + CapitalFlows
               + NarrativeAlignment + PoliticalDonations) / 5

    Output range: 0–100
    """
    entity_a: str                                      # First entity ID
    entity_b: str                                      # Second entity ID ("network" for cluster)
    equity_overlap: BCIComponent
    board_interlocks: BCIComponent
    capital_flows: BCIComponent
    narrative_alignment: BCIComponent
    political_donations: BCIComponent
    computed_year: int = 2024

    @property
    def bci(self) -> float:
        """Final BCI score (0–100)."""
        return round(
            (self.equity_overlap.raw_score
             + self.board_interlocks.raw_score
             + self.capital_flows.raw_score
             + self.narrative_alignment.raw_score
             + self.political_donations.raw_score) / 5,
            2
        )

    @property
    def interpretation(self) -> BCIInterpretation:
        score = self.bci
        if score <= 20:
            return BCIInterpretation.LOW_COHESION
        elif score <= 50:
            return BCIInterpretation.MODERATE
        elif score <= 80:
            return BCIInterpretation.HIGH_COHESION
        else:
            return BCIInterpretation.SYSTEMIC_UNITY

    @property
    def highest_component(self) -> str:
        """Which component drives the cohesion most?"""
        components = {
            "EquityOverlap":        self.equity_overlap.raw_score,
            "BoardInterlocks":      self.board_interlocks.raw_score,
            "CapitalFlows":         self.capital_flows.raw_score,
            "NarrativeAlignment":   self.narrative_alignment.raw_score,
            "PoliticalDonations":   self.political_donations.raw_score,
        }
        return max(components, key=lambda k: components[k])

    def to_dict(self) -> Dict:
        return {
            "entity_a": self.entity_a,
            "entity_b": self.entity_b,
            "bci_score": self.bci,
            "interpretation": self.interpretation.value,
            "highest_driver": self.highest_component,
            "components": {
                "equity_overlap":      self.equity_overlap.raw_score,
                "board_interlocks":    self.board_interlocks.raw_score,
                "capital_flows":       self.capital_flows.raw_score,
                "narrative_alignment": self.narrative_alignment.raw_score,
                "political_donations": self.political_donations.raw_score,
            },
            "year": self.computed_year,
        }


# ─────────────────────────────────────────────────────────
# MODERN INSTITUTIONAL PROFILES
# ─────────────────────────────────────────────────────────

@dataclass
class BoardMember:
    """An executive or director with cross-institutional presence."""
    name: str
    primary_institution: str
    board_seats: List[str]        # All institutions they sit on
    government_roles: List[str]   # Revolving door history
    media_affiliations: List[str]
    notes: str = ""

    @property
    def interlock_count(self) -> int:
        return len(self.board_seats)


@dataclass
class InstitutionProfile:
    """
    Rich profile of a modern financial institution (WFLS-005/006).
    Tracks current power footprint for BCI calculation.
    """
    id: str
    name: str
    entity_type: EntityType
    aum_usd: Optional[float] = None                # Assets under management
    market_cap_usd: Optional[float] = None
    founded_year: Optional[int] = None
    hq_country: str = "USA"

    # Ownership / Equity
    major_shareholders: List[str] = field(default_factory=list)
    significant_holdings: List[Tuple[str, float]] = field(default_factory=list)
    # ^ [(company_name, ownership_%)]

    # Board / Personnel
    board_members: List[BoardMember] = field(default_factory=list)
    ceo_history: List[str] = field(default_factory=list)
    revolving_door_exits: List[str] = field(default_factory=list)  # Gov positions held by alumni

    # Political
    annual_lobbying_usd: Optional[float] = None
    pac_contributions_usd: Optional[float] = None
    political_affiliation_lean: str = ""           # e.g. "bipartisan", "center-right"

    # Media / Narrative
    media_investments: List[str] = field(default_factory=list)
    pr_firms: List[str] = field(default_factory=list)
    think_tank_funding: List[str] = field(default_factory=list)

    # Intelligence
    data_sources: List[str] = field(default_factory=list)
    wfls_id: Optional[str] = None
    analyst_notes: str = ""
    confidence: float = 0.85

    @property
    def systemic_footprint_score(self) -> float:
        """
        Quick proxy for how entrenched this institution is across sectors.
        Score: holdings_count * 0.3 + board_interlocks * 0.3 + lobbying_proxy * 0.2 + media * 0.2
        """
        holdings = min(len(self.significant_holdings) / 100, 1.0)
        boards   = min(sum(m.interlock_count for m in self.board_members) / 50, 1.0)
        lobbying = min((self.annual_lobbying_usd or 0) / 50_000_000, 1.0)
        media    = min(len(self.media_investments) / 10, 1.0)
        return round(holdings * 0.3 + boards * 0.3 + lobbying * 0.2 + media * 0.2, 3)


# ─────────────────────────────────────────────────────────
# LINEAGE REGISTRY
# ─────────────────────────────────────────────────────────

class WFLSRegistry:
    """
    Central registry holding all entities, transitions, chains,
    networks, and institutions for the WFLS system.

    Mirrors RelationshipRegistry pattern from geo_pol/simulation/models.py.
    """

    def __init__(self) -> None:
        self.entities:          Dict[str, FinancialEntity]    = {}
        self.transitions:       Dict[str, PowerTransition]    = {}
        self.chains:            Dict[str, DynasticChain]      = {}
        self.networks:          Dict[str, InfluenceNetwork]   = {}
        self.institutions:      Dict[str, InstitutionProfile] = {}
        self.bci_scores:        List[BCIScore]                = []
        self._wfls_index:       Dict[str, str]               = {}  # wfls_id → entity_id

    # -- Entity CRUD -------------------------------------------------------

    def add_entity(self, entity: FinancialEntity) -> None:
        self.entities[entity.id] = entity
        if entity.wfls_id:
            self._wfls_index[entity.wfls_id] = entity.id

    def get_entity(self, entity_id: str) -> Optional[FinancialEntity]:
        return self.entities.get(entity_id)

    def get_entities_by_era(self, era: FinancialEra) -> List[FinancialEntity]:
        return [e for e in self.entities.values() if e.era == era]

    def get_entities_by_type(self, entity_type: EntityType) -> List[FinancialEntity]:
        return [e for e in self.entities.values() if e.entity_type == entity_type]

    # -- Transition CRUD ---------------------------------------------------

    def add_transition(self, t: PowerTransition) -> None:
        self.transitions[t.id] = t

    def get_transition(self, t_id: str) -> Optional[PowerTransition]:
        return self.transitions.get(t_id)

    def get_transitions_by_era(self, era: FinancialEra) -> List[PowerTransition]:
        return [t for t in self.transitions.values() if t.era_from == era or t.era_to == era]

    # -- Chain CRUD --------------------------------------------------------

    def add_chain(self, chain: DynasticChain) -> None:
        self.chains[chain.chain_id] = chain

    def get_chain(self, chain_id: str) -> Optional[DynasticChain]:
        return self.chains.get(chain_id)

    # -- Network CRUD ------------------------------------------------------

    def add_network(self, network: InfluenceNetwork) -> None:
        self.networks[network.network_id] = network

    def get_network(self, network_id: str) -> Optional[InfluenceNetwork]:
        return self.networks.get(network_id)

    # -- Institution CRUD --------------------------------------------------

    def add_institution(self, institution: InstitutionProfile) -> None:
        self.institutions[institution.id] = institution

    def get_institution(self, inst_id: str) -> Optional[InstitutionProfile]:
        return self.institutions.get(inst_id)

    def get_institutions_by_type(self, entity_type: EntityType) -> List[InstitutionProfile]:
        return [i for i in self.institutions.values() if i.entity_type == entity_type]

    # -- BCI ---------------------------------------------------------------

    def add_bci_score(self, score: BCIScore) -> None:
        self.bci_scores.append(score)

    def get_bci_for_pair(self, entity_a: str, entity_b: str) -> Optional[BCIScore]:
        for s in self.bci_scores:
            if ({s.entity_a, s.entity_b} == {entity_a, entity_b}):
                return s
        return None

    def get_top_bci_scores(self, n: int = 10) -> List[BCIScore]:
        return sorted(self.bci_scores, key=lambda s: s.bci, reverse=True)[:n]

    # -- Summary -----------------------------------------------------------

    def summary(self) -> Dict:
        entity_by_type: Dict[str, int] = {}
        for e in self.entities.values():
            k = e.entity_type.value
            entity_by_type[k] = entity_by_type.get(k, 0) + 1

        return {
            "total_entities":     len(self.entities),
            "total_transitions":  len(self.transitions),
            "total_chains":       len(self.chains),
            "total_networks":     len(self.networks),
            "total_institutions": len(self.institutions),
            "total_bci_scores":   len(self.bci_scores),
            "entities_by_type":   entity_by_type,
            "wfls_indexed":       len(self._wfls_index),
        }

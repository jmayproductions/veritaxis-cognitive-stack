"""
Intelligence Agency Logic Systems (IAL) v1.0
Layer 2 Intelligence — M-176 / Stack AB

Entity logic systems for 10 intelligence and security agencies.
Models historically-grounded behavioral patterns, decision logic, and
transparency/compliance scoring from open-source research.

Purely analytical and research-oriented. All behavior models are derived
from public reporting, academic research, and declassified documents.

Agencies:
  Foreign Intelligence:  CIA, MI6, GCHQ, GRU, IRGC-Quds, MSS
  Domestic/Security:     ICE, CISA, TSA, FEMA

Cross-hooks: M-062 DME, M-011 geo_pol, M-047 evidence_fabric, M-167 CPWI, M-175 DWI
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class AgencyTier(str, Enum):
    FOREIGN_INTELLIGENCE = "Foreign Intelligence"
    SIGNALS_INTELLIGENCE = "Signals Intelligence"
    MILITARY_INTELLIGENCE = "Military Intelligence"
    PARAMILITARY_PROXY   = "Paramilitary/Proxy"
    DOMESTIC_ENFORCEMENT = "Domestic Enforcement"
    CRITICAL_INFRA       = "Critical Infrastructure"
    TRANSPORT_SECURITY   = "Transport Security"
    EMERGENCY_MGMT       = "Emergency Management"


class OperationalDoctrine(str, Enum):
    COVERT_ACTION       = "Covert Action"
    HUMINT              = "HUMINT"
    SIGINT_MASS         = "SIGINT Mass Collection"
    ACTIVE_MEASURES     = "Active Measures / Deception"
    PROXY_NETWORK       = "Proxy Network Management"
    CYBER_ESPIONAGE     = "Cyber-Economic Espionage"
    ENFORCEMENT         = "Enforcement / Detention"
    DEFENSE             = "Defense / Protection"
    SCREENING           = "Screening / Behavioral"
    DISASTER_RESPONSE   = "Disaster Response"


class TransparencyLevel(str, Enum):
    OPAQUE      = "Opaque"      # minimal accountability
    LOW         = "Low"
    MODERATE    = "Moderate"
    HIGH        = "High"
    OPEN        = "Open"        # full public reporting


# ---------------------------------------------------------------------------
# Core data types
# ---------------------------------------------------------------------------

@dataclass
class AgencyDecision:
    """Modeled output of an agency's decision logic for a given scenario."""
    agency_id: str
    scenario: str
    primary_doctrine: OperationalDoctrine
    likely_action: str
    escalation_probability: float     # 0-1
    deniability_index: float          # 0-1 (1 = maximum deniability)
    transparency_score: float         # 0-10 (higher = more accountable)
    oversight_avoidance: float        # 0-1 (historical pattern)
    confidence: float                 # 0-1 (model confidence)
    reasoning: List[str]


@dataclass
class AgencyProfile:
    """Static profile of an intelligence/security agency."""
    agency_id: str
    full_name: str
    country: str
    tier: AgencyTier
    primary_doctrines: List[OperationalDoctrine]
    oversight_body: str
    transparency_level: TransparencyLevel
    known_programs: List[str]         # publicly documented programs
    typical_deniability: float        # 0-1 baseline deniability
    accountability_score: float       # 0-10 based on public record
    cross_hooks: List[str]            # other agencies/modules it interfaces with


@dataclass
class TransparencyReport:
    """Transparency and compliance scoring for an agency."""
    agency_id: str
    budget_transparency: float        # 0-1 (is budget public?)
    oversight_compliance: float       # 0-1 (complies with oversight body?)
    whistleblower_protection: float   # 0-1 (protects internal dissent?)
    public_reporting: float           # 0-1 (publishes activity reports?)
    legal_authority_clarity: float    # 0-1 (clear legal mandate?)
    overall_transparency_score: float # 0-10
    compliance_gaps: List[str]


@dataclass
class SignalsIntelProfile:
    """SIGINT classification for agencies with bulk collection programs."""
    agency_id: str
    collection_scope: str             # "targeted", "bulk", "mass-collection"
    metadata_retention_days: int
    content_retention_days: int
    ally_sharing_programs: List[str]  # Five Eyes, Nine Eyes, etc.
    legal_framework: str              # FISA, RIPA, etc.
    known_bulk_programs: List[str]


@dataclass
class IALResult:
    """Full IAL analysis output for a scenario."""
    scenario: str
    agencies_assessed: List[str]
    agency_decisions: List[AgencyDecision]
    most_likely_actor: str
    combined_threat_score: float      # 0-10
    znie_entropy_boost: float = 0.0
    esa_deception_modifier: float = 1.0


# ---------------------------------------------------------------------------
# Base Agency Logic System
# ---------------------------------------------------------------------------

class AgencyEntityLogicBase:
    """Base class for all agency entity logic systems."""

    profile: AgencyProfile

    # Scenario keyword → doctrine weights
    _DOCTRINE_KEYWORDS: Dict[str, List[Tuple[OperationalDoctrine, float]]] = {}

    def assess(self, scenario: str) -> AgencyDecision:
        raise NotImplementedError

    def _keyword_match(self, scenario: str) -> Optional[OperationalDoctrine]:
        """Select most relevant doctrine from scenario keywords."""
        s = scenario.lower()
        best_doctrine = self.profile.primary_doctrines[0]
        best_score = 0.0

        for keyword, doctrine_weights in self._DOCTRINE_KEYWORDS.items():
            if keyword in s:
                for doctrine, weight in doctrine_weights:
                    if weight > best_score and doctrine in self.profile.primary_doctrines:
                        best_score = weight
                        best_doctrine = doctrine
        return best_doctrine

    def transparency_report(self) -> TransparencyReport:
        """Generate transparency assessment based on profile."""
        p = self.profile
        tl = p.transparency_level

        scores = {
            TransparencyLevel.OPAQUE:   (0.05, 0.10, 0.10, 0.05, 0.20),
            TransparencyLevel.LOW:      (0.15, 0.25, 0.20, 0.15, 0.40),
            TransparencyLevel.MODERATE: (0.40, 0.55, 0.45, 0.40, 0.65),
            TransparencyLevel.HIGH:     (0.70, 0.75, 0.70, 0.70, 0.80),
            TransparencyLevel.OPEN:     (0.90, 0.90, 0.90, 0.85, 0.95),
        }
        budget_t, oversight_c, whistleblower_p, public_r, legal_a = scores[tl]

        overall = (budget_t + oversight_c + whistleblower_p + public_r + legal_a) / 5 * 10

        gaps: List[str] = []
        if budget_t < 0.5:
            gaps.append("Budget not publicly disclosed")
        if whistleblower_p < 0.4:
            gaps.append("Weak whistleblower protections")
        if public_r < 0.3:
            gaps.append("No public activity reporting")

        return TransparencyReport(
            agency_id=p.agency_id,
            budget_transparency=budget_t,
            oversight_compliance=oversight_c,
            whistleblower_protection=whistleblower_p,
            public_reporting=public_r,
            legal_authority_clarity=legal_a,
            overall_transparency_score=round(overall, 2),
            compliance_gaps=gaps,
        )


# ---------------------------------------------------------------------------
# 1. CIA — Central Intelligence Agency
# ---------------------------------------------------------------------------

class CIAEntityLogicSystem(AgencyEntityLogicBase):
    """
    CIA: Covert action doctrine, asset management, oversight navigation.
    Historical patterns: plausible deniability, congressional notification gaps,
    Enhanced Interrogation program, drone strike authority.
    """

    profile = AgencyProfile(
        agency_id="CIA",
        full_name="Central Intelligence Agency",
        country="USA",
        tier=AgencyTier.FOREIGN_INTELLIGENCE,
        primary_doctrines=[OperationalDoctrine.COVERT_ACTION, OperationalDoctrine.HUMINT],
        oversight_body="Senate/House Intelligence Committees",
        transparency_level=TransparencyLevel.LOW,
        known_programs=["PRISM", "MKULTRA", "CHAOS", "COINTELPRO (liaison)", "Extraordinary Rendition", "EIT Program"],
        typical_deniability=0.75,
        accountability_score=3.5,
        cross_hooks=["NSA", "FBI", "DIA"],
    )

    _DOCTRINE_KEYWORDS = {
        "terror":     [(OperationalDoctrine.COVERT_ACTION, 0.9)],
        "regime":     [(OperationalDoctrine.COVERT_ACTION, 0.85)],
        "asset":      [(OperationalDoctrine.HUMINT, 0.90)],
        "drone":      [(OperationalDoctrine.COVERT_ACTION, 0.80)],
        "rendition":  [(OperationalDoctrine.COVERT_ACTION, 0.95)],
        "election":   [(OperationalDoctrine.COVERT_ACTION, 0.70)],
        "propaganda": [(OperationalDoctrine.COVERT_ACTION, 0.75)],
    }

    def assess(self, scenario: str) -> AgencyDecision:
        doctrine = self._keyword_match(scenario)
        s = scenario.lower()

        if "election" in s or "regime" in s:
            action = "Deploy covert influence operation; plausible deniability maintained"
            escalation = 0.55
        elif "terror" in s or "rendition" in s:
            action = "Activate rendition/interrogation program; notify oversight selectively"
            escalation = 0.70
        else:
            action = "Initiate HUMINT collection; develop asset network"
            escalation = 0.40

        reasoning = [
            "CIA doctrine: covert action authority under EO 12333",
            f"Deniability index: {self.profile.typical_deniability:.0%}",
            "Congressional notification: Gang of Eight minimum",
            "Risk calculus: operational success vs. exposure",
        ]

        return AgencyDecision(
            agency_id="CIA",
            scenario=scenario,
            primary_doctrine=doctrine,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=self.profile.typical_deniability,
            transparency_score=self.profile.accountability_score,
            oversight_avoidance=0.60,
            confidence=0.72,
            reasoning=reasoning,
        )


# ---------------------------------------------------------------------------
# 2. MI6 — Secret Intelligence Service
# ---------------------------------------------------------------------------

class MI6EntityLogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="MI6",
        full_name="Secret Intelligence Service (MI6/SIS)",
        country="UK",
        tier=AgencyTier.FOREIGN_INTELLIGENCE,
        primary_doctrines=[OperationalDoctrine.HUMINT, OperationalDoctrine.COVERT_ACTION],
        oversight_body="Intelligence and Security Committee of Parliament",
        transparency_level=TransparencyLevel.LOW,
        known_programs=["Five Eyes", "Tempora (GCHQ liaison)", "Operation Foxley"],
        typical_deniability=0.80,
        accountability_score=4.0,
        cross_hooks=["GCHQ", "CIA", "ASIS"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        doctrine = self._keyword_match(scenario)
        s = scenario.lower()

        action = "Deploy HUMINT asset; maintain cover and deniability chain"
        escalation = 0.35 if "diplomatic" in s else 0.55

        return AgencyDecision(
            agency_id="MI6",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.HUMINT,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=0.80,
            transparency_score=4.0,
            oversight_avoidance=0.45,
            confidence=0.68,
            reasoning=[
                "MI6 HUMINT tradecraft: long-term asset cultivation",
                "Deniability engineering via cutouts",
                "ISC parliamentary oversight: limited operational disclosure",
            ],
        )


# ---------------------------------------------------------------------------
# 3. GCHQ — Government Communications Headquarters
# ---------------------------------------------------------------------------

class GCHQEntityLogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="GCHQ",
        full_name="Government Communications Headquarters",
        country="UK",
        tier=AgencyTier.SIGNALS_INTELLIGENCE,
        primary_doctrines=[OperationalDoctrine.SIGINT_MASS],
        oversight_body="Investigatory Powers Tribunal",
        transparency_level=TransparencyLevel.LOW,
        known_programs=["Tempora", "PRISM (liaison)", "Muscular", "Five Eyes", "Nine Eyes"],
        typical_deniability=0.65,
        accountability_score=3.8,
        cross_hooks=["NSA", "MI6", "CSEC", "ASD", "GCSB"],
    )

    _SIGINT_PROFILE = SignalsIntelProfile(
        agency_id="GCHQ",
        collection_scope="mass-collection",
        metadata_retention_days=30,
        content_retention_days=3,
        ally_sharing_programs=["UKUSA Agreement", "Five Eyes", "Nine Eyes", "Fourteen Eyes"],
        legal_framework="Investigatory Powers Act 2016 (IPA)",
        known_bulk_programs=["Tempora", "Muscular", "CNE operations"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()
        action = "Initiate bulk metadata collection; share selectively with Five Eyes partners"
        escalation = 0.30 if "domestic" not in s else 0.50

        return AgencyDecision(
            agency_id="GCHQ",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.SIGINT_MASS,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=0.65,
            transparency_score=3.8,
            oversight_avoidance=0.40,
            confidence=0.75,
            reasoning=[
                "GCHQ operates under IPA 2016 bulk powers",
                f"Metadata retention: {self._SIGINT_PROFILE.metadata_retention_days} days",
                "Five Eyes sharing: UKUSA agreement",
                "Tempora program: upstream fiber tap architecture",
            ],
        )

    @property
    def sigint_profile(self) -> SignalsIntelProfile:
        return self._SIGINT_PROFILE


# ---------------------------------------------------------------------------
# 4. GRU — Russian Military Intelligence
# ---------------------------------------------------------------------------

class GRUEntityLogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="GRU",
        full_name="Glavnoye Razvedyvatel'noye Upravleniye (GRU)",
        country="Russia",
        tier=AgencyTier.MILITARY_INTELLIGENCE,
        primary_doctrines=[OperationalDoctrine.ACTIVE_MEASURES, OperationalDoctrine.HUMINT],
        oversight_body="Russian Defense Ministry (limited oversight)",
        transparency_level=TransparencyLevel.OPAQUE,
        known_programs=["NotPetya", "APT28/Fancy Bear", "Unit 29155", "Skripal operation"],
        typical_deniability=0.70,
        accountability_score=1.5,
        cross_hooks=["FSB", "SVR"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()

        if "ukraine" in s or "nato" in s or "election" in s:
            action = "Deploy active measures: disinformation campaign + cyber component"
            escalation = 0.80
            deniability = 0.65
        elif "assassination" in s or "poisoning" in s:
            action = "Unit 29155 deployment: plausibly deniable kinetic action"
            escalation = 0.85
            deniability = 0.70
        else:
            action = "HUMINT collection via GRU residencies; active measures baseline"
            escalation = 0.40
            deniability = 0.75

        return AgencyDecision(
            agency_id="GRU",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.ACTIVE_MEASURES,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=deniability,
            transparency_score=1.5,
            oversight_avoidance=0.90,
            confidence=0.65,
            reasoning=[
                "GRU active measures doctrine: maskirovka + reflexive control",
                "APT28/Fancy Bear: cyber-enabled influence operations",
                "Unit 29155: kinetic operations with diplomatic cover",
                "SVR parallel: compartmented intelligence sharing",
            ],
        )


# ---------------------------------------------------------------------------
# 5. IRGC-Quds Force
# ---------------------------------------------------------------------------

class IRGCQudsLogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="IRGC-Quds",
        full_name="IRGC Quds Force (Iran)",
        country="Iran",
        tier=AgencyTier.PARAMILITARY_PROXY,
        primary_doctrines=[OperationalDoctrine.PROXY_NETWORK],
        oversight_body="Supreme Leader Office",
        transparency_level=TransparencyLevel.OPAQUE,
        known_programs=["Axis of Resistance", "Hezbollah supply chain", "PMU coordination", "Houthi arms transfers"],
        typical_deniability=0.65,
        accountability_score=1.0,
        cross_hooks=["Hezbollah", "Hamas", "PIJ", "Houthis", "PMU"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()

        if "hezbollah" in s or "proxy" in s or "lebanon" in s:
            action = "Activate Hezbollah proxy; supply precision munitions; maintain deniability"
            escalation = 0.70
        elif "israel" in s or "sanctions" in s:
            action = "Asymmetric pressure via proxy network; avoid direct confrontation"
            escalation = 0.60
        elif "iraq" in s or "syria" in s:
            action = "PMU coordination; territorial consolidation; IRGC advisory presence"
            escalation = 0.55
        else:
            action = "Proxy network maintenance; arms transfer logistics; training operations"
            escalation = 0.35

        return AgencyDecision(
            agency_id="IRGC-Quds",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.PROXY_NETWORK,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=self.profile.typical_deniability,
            transparency_score=1.0,
            oversight_avoidance=0.95,
            confidence=0.60,
            reasoning=[
                "Quds Force doctrine: strategic depth via proxy network",
                "Axis of Resistance: Hezbollah/Hamas/PIJ/Houthis/PMU",
                "Deniability through cut-outs and proxy command structures",
                "Asymmetric deterrence: avoid direct conventional conflict",
            ],
        )


# ---------------------------------------------------------------------------
# 6. MSS — Chinese Ministry of State Security
# ---------------------------------------------------------------------------

class MSSLogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="MSS",
        full_name="Ministry of State Security (MSS/Guoanbu)",
        country="China",
        tier=AgencyTier.FOREIGN_INTELLIGENCE,
        primary_doctrines=[OperationalDoctrine.CYBER_ESPIONAGE, OperationalDoctrine.HUMINT],
        oversight_body="State Council (CCP controlled)",
        transparency_level=TransparencyLevel.OPAQUE,
        known_programs=["APT10/Stone Panda", "APT41", "Operation Cloud Hopper", "talent recruitment"],
        typical_deniability=0.72,
        accountability_score=1.2,
        cross_hooks=["PLA Unit 61398", "PLA SSF"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()

        if "technology" in s or "ip" in s or "trade secret" in s:
            action = "Cyber-enabled IP theft: APT10 contractor infiltration pattern"
            escalation = 0.65
        elif "taiwan" in s or "xinjiang" in s or "dissident" in s:
            action = "Surveillance and influence operation; overseas network activation"
            escalation = 0.70
        elif "economic" in s or "supply chain" in s:
            action = "Long-term talent recruitment; supply chain intelligence collection"
            escalation = 0.40
        else:
            action = "Human intelligence collection via diplomatic and academic covers"
            escalation = 0.35

        return AgencyDecision(
            agency_id="MSS",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.CYBER_ESPIONAGE,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=0.72,
            transparency_score=1.2,
            oversight_avoidance=0.85,
            confidence=0.68,
            reasoning=[
                "MSS doctrine: economic-strategic intelligence fusion",
                "Cyber operations: APT10/APT41 contractor ecosystem",
                "Talent recruitment: 'Thousand Talents' style programs",
                "Whole-of-society intelligence: diaspora/academic vectors",
            ],
        )


# ---------------------------------------------------------------------------
# 7. ICE — Immigration and Customs Enforcement
# ---------------------------------------------------------------------------

class ICELogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="ICE",
        full_name="Immigration and Customs Enforcement",
        country="USA",
        tier=AgencyTier.DOMESTIC_ENFORCEMENT,
        primary_doctrines=[OperationalDoctrine.ENFORCEMENT],
        oversight_body="DHS / Congress",
        transparency_level=TransparencyLevel.MODERATE,
        known_programs=["287(g) program", "Secure Communities", "ERO operations", "DACA enforcement"],
        typical_deniability=0.30,
        accountability_score=5.0,
        cross_hooks=["CBP", "FBI", "DEA"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()
        escalation = 0.60 if "sanctuary" in s or "enforcement" in s else 0.35

        return AgencyDecision(
            agency_id="ICE",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.ENFORCEMENT,
            likely_action="Enforcement operation: prioritize removal orders; coordinate with local LE via 287(g)",
            escalation_probability=escalation,
            deniability_index=0.30,
            transparency_score=5.0,
            oversight_avoidance=0.25,
            confidence=0.80,
            reasoning=[
                "ICE ERO: enforcement and removal operations",
                "287(g) partnerships with local law enforcement",
                "Detention capacity: contracted facilities",
                "DHS oversight chain: legal authority under INA",
            ],
        )


# ---------------------------------------------------------------------------
# 8. CISA — Cybersecurity and Infrastructure Security Agency
# ---------------------------------------------------------------------------

class CISALogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="CISA",
        full_name="Cybersecurity and Infrastructure Security Agency",
        country="USA",
        tier=AgencyTier.CRITICAL_INFRA,
        primary_doctrines=[OperationalDoctrine.DEFENSE],
        oversight_body="DHS / Congress",
        transparency_level=TransparencyLevel.HIGH,
        known_programs=["Shields Up", "Albert network", "#StopRansomware", "ICS-CERT"],
        typical_deniability=0.10,
        accountability_score=7.5,
        cross_hooks=["NSA", "FBI", "sector-specific agencies"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()

        if "ransomware" in s or "critical infrastructure" in s:
            action = "Issue Shields Up advisory; coordinate sector response; share IOCs"
            escalation = 0.20
        elif "election" in s:
            action = "Election security coordination; distribute hardening guidance"
            escalation = 0.15
        else:
            action = "Issue security advisory; coordinate with sector ISACs"
            escalation = 0.10

        return AgencyDecision(
            agency_id="CISA",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.DEFENSE,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=0.10,
            transparency_score=7.5,
            oversight_avoidance=0.05,
            confidence=0.85,
            reasoning=[
                "CISA mandate: defensive only, no offensive operations",
                "Shields Up framework: voluntary sector coordination",
                "Information sharing: ISACs + private sector",
                "High transparency: public advisories and reports",
            ],
        )


# ---------------------------------------------------------------------------
# 9. TSA — Transportation Security Administration
# ---------------------------------------------------------------------------

class TSALogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="TSA",
        full_name="Transportation Security Administration",
        country="USA",
        tier=AgencyTier.TRANSPORT_SECURITY,
        primary_doctrines=[OperationalDoctrine.SCREENING],
        oversight_body="DHS / GAO / Congress",
        transparency_level=TransparencyLevel.MODERATE,
        known_programs=["PreCheck", "SPOT (Screening of Passengers by Observation)", "Quiet Skies", "VIPR teams"],
        typical_deniability=0.20,
        accountability_score=5.5,
        cross_hooks=["CBP", "FBI", "airport security"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()
        action = "Behavioral screening deployment; random enhanced screening; VIPR coordination"
        escalation = 0.25 if "threat" in s else 0.10

        return AgencyDecision(
            agency_id="TSA",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.SCREENING,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=0.20,
            transparency_score=5.5,
            oversight_avoidance=0.15,
            confidence=0.75,
            reasoning=[
                "TSA screening: risk-based security layered model",
                "SPOT program: behavioral detection (GAO-criticized efficacy)",
                "PreCheck: trusted traveler reduces friction",
                "Quiet Skies: covert surveillance of domestic travelers",
            ],
        )


# ---------------------------------------------------------------------------
# 10. FEMA — Federal Emergency Management Agency
# ---------------------------------------------------------------------------

class FEMALogicSystem(AgencyEntityLogicBase):

    profile = AgencyProfile(
        agency_id="FEMA",
        full_name="Federal Emergency Management Agency",
        country="USA",
        tier=AgencyTier.EMERGENCY_MGMT,
        primary_doctrines=[OperationalDoctrine.DISASTER_RESPONSE],
        oversight_body="DHS / Congress / GAO",
        transparency_level=TransparencyLevel.MODERATE,
        known_programs=["Stafford Act declarations", "NFIP", "HazMat", "Continuity of Government"],
        typical_deniability=0.15,
        accountability_score=5.0,
        cross_hooks=["DHS", "HHS", "DoD", "state EMAs"],
    )

    def assess(self, scenario: str) -> AgencyDecision:
        s = scenario.lower()

        if "hurricane" in s or "flood" in s or "disaster" in s:
            action = "Presidential disaster declaration; surge pre-positioned assets; open DRCs"
            escalation = 0.05
        elif "continuity" in s or "government" in s:
            action = "Activate COOP protocols; classified continuity framework"
            escalation = 0.30
        else:
            action = "Preparedness coordination; mitigation planning; resource pre-staging"
            escalation = 0.05

        return AgencyDecision(
            agency_id="FEMA",
            scenario=scenario,
            primary_doctrine=OperationalDoctrine.DISASTER_RESPONSE,
            likely_action=action,
            escalation_probability=escalation,
            deniability_index=0.15,
            transparency_score=5.0,
            oversight_avoidance=0.15,
            confidence=0.78,
            reasoning=[
                "FEMA Stafford Act authority: federal disaster response",
                "Resource allocation: historically influenced by political factors",
                "COOP: classified continuity protocols",
                "NFIP: flood insurance program management",
            ],
        )


# ---------------------------------------------------------------------------
# Agency Decision Engine (Orchestrator)
# ---------------------------------------------------------------------------

class AgencyDecisionEngine:
    """
    IAL master orchestrator — M-176 Stack AB entry point.
    Coordinates all 10 agency logic systems for multi-agency scenario analysis.
    """

    _AGENCY_CLASSES = {
        "CIA":          CIAEntityLogicSystem,
        "MI6":          MI6EntityLogicSystem,
        "GCHQ":         GCHQEntityLogicSystem,
        "GRU":          GRUEntityLogicSystem,
        "IRGC-Quds":    IRGCQudsLogicSystem,
        "MSS":          MSSLogicSystem,
        "ICE":          ICELogicSystem,
        "CISA":         CISALogicSystem,
        "TSA":          TSALogicSystem,
        "FEMA":         FEMALogicSystem,
    }

    def __init__(self) -> None:
        self._agents: Dict[str, AgencyEntityLogicBase] = {
            aid: cls() for aid, cls in self._AGENCY_CLASSES.items()
        }

    @property
    def agency_ids(self) -> List[str]:
        return list(self._agents.keys())

    def assess_single(self, agency_id: str, scenario: str) -> AgencyDecision:
        agent = self._agents.get(agency_id)
        if not agent:
            raise ValueError(f"Unknown agency: {agency_id}. Available: {self.agency_ids}")
        return agent.assess(scenario)

    def assess_relevant(self, scenario: str) -> IALResult:
        """
        Assess all agencies whose profile is relevant to the scenario,
        based on keyword-doctrine matching.
        """
        s = scenario.lower()

        # Relevance scoring per agency
        relevance: Dict[str, float] = {}
        for aid, agent in self._agents.items():
            score = 0.0
            for kw in [aid.lower(), agent.profile.country.lower()] + [
                d.value.lower() for d in agent.profile.primary_doctrines
            ]:
                if any(word in s for word in kw.split()):
                    score += 0.3
            relevance[aid] = min(1.0, score)

        # Select agencies with any relevance, or top 3 if none match
        relevant = [aid for aid, sc in relevance.items() if sc > 0.1]
        if not relevant:
            relevant = sorted(relevance, key=lambda k: relevance[k], reverse=True)[:3]

        decisions: List[AgencyDecision] = []
        for aid in relevant:
            decisions.append(self._agents[aid].assess(scenario))

        if not decisions:
            return IALResult(scenario=scenario, agencies_assessed=[], agency_decisions=[],
                             most_likely_actor="unknown", combined_threat_score=0.0)

        # Most likely actor: highest escalation × deniability composite
        def actor_score(d: AgencyDecision) -> float:
            return d.escalation_probability * 0.6 + (1 - d.oversight_avoidance) * 0.4

        best = max(decisions, key=actor_score)
        threat_score = min(10.0, statistics.mean(
            d.escalation_probability * 10 for d in decisions
        ))

        znie_boost = min(0.4, threat_score / 10.0 * 0.4)
        esa_mod = 0.85 if threat_score > 7.0 else 1.0

        return IALResult(
            scenario=scenario,
            agencies_assessed=relevant,
            agency_decisions=decisions,
            most_likely_actor=best.agency_id,
            combined_threat_score=round(threat_score, 2),
            znie_entropy_boost=round(znie_boost, 3),
            esa_deception_modifier=esa_mod,
        )

    def transparency_rankings(self) -> List[Tuple[str, float]]:
        """Rank all agencies by transparency score, descending."""
        rankings = [
            (aid, agent.transparency_report().overall_transparency_score)
            for aid, agent in self._agents.items()
        ]
        return sorted(rankings, key=lambda x: x[1], reverse=True)


# ---------------------------------------------------------------------------
# Transparency Compliance Analyzer
# ---------------------------------------------------------------------------

class TransparencyComplianceAnalyzer:
    """Cross-agency transparency and compliance benchmarking."""

    def __init__(self) -> None:
        self._engine = AgencyDecisionEngine()

    def compare(self, agency_ids: Optional[List[str]] = None) -> List[TransparencyReport]:
        """Generate transparency reports for specified (or all) agencies."""
        ids = agency_ids or self._engine.agency_ids
        reports: List[TransparencyReport] = []
        for aid in ids:
            agent = self._engine._agents.get(aid)
            if agent:
                reports.append(agent.transparency_report())
        reports.sort(key=lambda r: r.overall_transparency_score, reverse=True)
        return reports

    def accountability_gap(self, agency_id_a: str, agency_id_b: str) -> float:
        """Score gap between two agencies (positive = A more accountable)."""
        reports = {r.agency_id: r for r in self.compare([agency_id_a, agency_id_b])}
        a = reports.get(agency_id_a)
        b = reports.get(agency_id_b)
        if not a or not b:
            return 0.0
        return round(a.overall_transparency_score - b.overall_transparency_score, 2)


# ---------------------------------------------------------------------------
# Signals Intelligence Classifier
# ---------------------------------------------------------------------------

class SignalsIntelligenceClassifier:
    """Classifies SIGINT programs and mass-collection reach across agencies."""

    _SIGINT_AGENCIES = {
        "GCHQ": GCHQEntityLogicSystem,
        "NSA":  None,   # external — placeholder
    }

    def classify(self, agency_id: str) -> Optional[SignalsIntelProfile]:
        """Return SIGINT profile for agencies with bulk collection programs."""
        if agency_id == "GCHQ":
            return GCHQEntityLogicSystem().sigint_profile
        return None

    def five_eyes_reach(self) -> Dict[str, List[str]]:
        """Map Five Eyes alliance sharing programs."""
        return {
            "UKUSA": ["USA", "UK", "Canada", "Australia", "New Zealand"],
            "Nine Eyes": ["USA", "UK", "Canada", "Australia", "NZ", "Denmark", "France", "Netherlands", "Norway"],
        }


# ---------------------------------------------------------------------------
# Factories
# ---------------------------------------------------------------------------

def create_agency_decision_engine() -> AgencyDecisionEngine:
    return AgencyDecisionEngine()


def create_transparency_analyzer() -> TransparencyComplianceAnalyzer:
    return TransparencyComplianceAnalyzer()

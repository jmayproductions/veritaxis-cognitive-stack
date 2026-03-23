"""
Elite Oversight Intelligence (EOI) v1.0
Layer 2 Intelligence — Stack AA: IME → CPAE → FSI → SAS → EOI

Spec source: MODULE_REGISTRY.md M-177, polalgo.md

Four forensic frameworks:
  KDLS  — Kompromats Detection and Leverage System
  HTO   — Elite Human Trafficking Operations analysis
  LEACAP— Law Enforcement Agency Capture scoring
  LENC  — Law Enforcement Narrative Control & Political Suppression

Cross-hooks: M-178 FSI, M-171 CPAE, M-047 evidence_fabric, M-062 DME
ZNIE: leverage_score > 0.7 → NPRS boost +0.25
ESA: institutional_enablement → Deception modifier
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Shared types
# ---------------------------------------------------------------------------

class EliteTier(str, Enum):
    POLITICAL   = "Political Elite"
    FINANCIAL   = "Financial Elite"
    MEDIA       = "Media Elite"
    JUDICIAL    = "Judicial Elite"
    INTELLIGENCE = "Intelligence Elite"
    CORPORATE   = "Corporate Elite"
    RELIGIOUS   = "Religious Elite"


class LeverageType(str, Enum):
    FINANCIAL    = "Financial Leverage"
    REPUTATIONAL = "Reputational Leverage"
    LEGAL        = "Legal/Criminal Leverage"
    SEXUAL       = "Sexual Exploitation Leverage"
    IDEOLOGICAL  = "Ideological Capture"
    FAMILIAL     = "Family/Social Leverage"


class CaptureDepth(str, Enum):
    NONE        = "No Capture"
    SHALLOW     = "Shallow — personnel influence"
    MODERATE    = "Moderate — policy influence"
    DEEP        = "Deep — institutional capture"
    SYSTEMIC    = "Systemic — architecture override"


# ---------------------------------------------------------------------------
# KDLS — Kompromats Detection and Leverage System
# ---------------------------------------------------------------------------

@dataclass
class KDLSProfile:
    """Profile of a single elite actor for kompromats analysis."""
    actor_id: str
    name: str
    tier: EliteTier
    known_associations: List[str]       # IDs of known associates
    financial_opacity_score: float      # 0-10 (offshore accounts, unexplained wealth)
    foreign_travel_to_risk_zones: int   # # trips to known trafficking/kompromats hubs
    media_vulnerability_score: float    # 0-10 (how much reputation can be weaponised)
    legal_exposure: float               # 0-10 (known legal jeopardy)
    unexplained_policy_shifts: int      # # of public 180° reversals


@dataclass
class KDLSResult:
    actor_id: str
    leverage_score: float           # 0-1 (0=no leverage, 1=fully compromised)
    probable_leverage_types: List[LeverageType]
    network_centrality: float       # 0-1 (how central in elite kompromats network)
    flags: List[str]
    znie_nprs_boost: float          # NPRS manipulation cues delta


class KDLS_KompromatsDetection:
    """
    Detects elite leverage / kompromats patterns.
    leverage_score = 0.30*financial_opacity + 0.25*travel_risk + 0.20*media_vuln
                   + 0.15*legal_exposure + 0.10*policy_flip (all normalized)
    """

    def analyze(self, profile: KDLSProfile) -> KDLSResult:
        fin   = profile.financial_opacity_score / 10.0
        trav  = min(1.0, profile.foreign_travel_to_risk_zones / 20.0)
        media = profile.media_vulnerability_score / 10.0
        legal = profile.legal_exposure / 10.0
        flip  = min(1.0, profile.unexplained_policy_shifts / 10.0)

        score = (
            fin   * 0.30 +
            trav  * 0.25 +
            media * 0.20 +
            legal * 0.15 +
            flip  * 0.10
        )

        leverage_types: List[LeverageType] = []
        if fin > 0.5:
            leverage_types.append(LeverageType.FINANCIAL)
        if media > 0.5:
            leverage_types.append(LeverageType.REPUTATIONAL)
        if legal > 0.5:
            leverage_types.append(LeverageType.LEGAL)
        if trav > 0.4:
            leverage_types.append(LeverageType.SEXUAL)

        # Network centrality proxy: number of associations / 50
        centrality = min(1.0, len(profile.known_associations) / 50.0)

        flags: List[str] = []
        if score > 0.7:
            flags.append("HIGH_KOMPROMATS_RISK")
        if fin > 0.7:
            flags.append("OFFSHORE_WEALTH_OPACITY")
        if trav > 0.5:
            flags.append("RISK_ZONE_TRAVEL")
        if flip > 0.4:
            flags.append("UNEXPLAINED_POLICY_REVERSAL")

        return KDLSResult(
            actor_id=profile.actor_id,
            leverage_score=score,
            probable_leverage_types=leverage_types,
            network_centrality=centrality,
            flags=flags,
            znie_nprs_boost=0.25 if score > 0.7 else 0.10 if score > 0.5 else 0.0,
        )

    def network_analysis(
        self, profiles: List[KDLSProfile]
    ) -> List[Tuple[str, float]]:
        """Return (actor_id, leverage_score) sorted descending."""
        results = [self.analyze(p) for p in profiles]
        return sorted(
            [(r.actor_id, r.leverage_score) for r in results],
            key=lambda x: x[1], reverse=True
        )


# ---------------------------------------------------------------------------
# ELITE-HTO — Elite Human Trafficking Operations Analysis
# ---------------------------------------------------------------------------

@dataclass
class HTONetwork:
    """Descriptor of a suspected elite trafficking network."""
    network_id: str
    hub_locations: List[str]        # city/country
    known_participants: List[str]   # actor IDs
    documented_incidents: int
    financial_flow_mn: float        # USD millions
    institutional_cover: List[str]  # institutions providing cover
    media_suppression_count: int    # # of stories suppressed


@dataclass
class HTOResult:
    network_id: str
    severity_score: float       # 0-10
    enablement_level: str       # "Low" / "Moderate" / "High" / "Systemic"
    institutional_involvement: float  # 0-1
    suppression_intensity: float      # 0-1
    flags: List[str]
    esa_deception_modifier: float     # TnA multiplier penalty


class ELITE_HTO:
    """
    Analyzes elite-connected human trafficking operation networks.
    Severity = (0.30*incident_density + 0.25*financial_flow + 0.20*institutional_cover
               + 0.25*suppression) / 10.0
    """

    def analyze(self, network: HTONetwork) -> HTOResult:
        inc_density = min(10.0, network.documented_incidents * 0.5)
        fin_flow    = min(10.0, math.log1p(network.financial_flow_mn) * 1.5)
        inst_cover  = min(10.0, len(network.institutional_cover) * 2.0)
        suppression = min(10.0, network.media_suppression_count * 1.2)

        severity = (
            inc_density * 0.30 +
            fin_flow    * 0.25 +
            inst_cover  * 0.20 +
            suppression * 0.25
        )

        if severity < 3.0:
            level = "Low"
        elif severity < 5.5:
            level = "Moderate"
        elif severity < 7.5:
            level = "High"
        else:
            level = "Systemic"

        inst_involvement = min(1.0, len(network.institutional_cover) / 10.0)
        supp_intensity   = min(1.0, network.media_suppression_count / 20.0)

        flags: List[str] = []
        if severity >= 7.5:
            flags.append("SYSTEMIC_ELITE_TRAFFICKING")
        if inst_involvement >= 0.5:
            flags.append("INSTITUTIONAL_ENABLEMENT")
        if supp_intensity >= 0.4:
            flags.append("ACTIVE_SUPPRESSION")

        esa_mod = 1.0 - (severity / 10.0) * 0.4  # up to -40% TnA

        return HTOResult(
            network_id=network.network_id,
            severity_score=severity,
            enablement_level=level,
            institutional_involvement=inst_involvement,
            suppression_intensity=supp_intensity,
            flags=flags,
            esa_deception_modifier=esa_mod,
        )


# ---------------------------------------------------------------------------
# LEACAP — Law Enforcement Agency Capture
# ---------------------------------------------------------------------------

@dataclass
class LEAProfile:
    """Law enforcement agency profile for capture analysis."""
    agency_id: str
    name: str
    jurisdiction: str
    leadership_political_appointments: int  # # of politically appointed leaders
    prosecution_bias_score: float   # 0-10 (selective prosecution patterns)
    whistleblower_retaliation_count: int
    civil_asset_forfeiture_rate: float  # 0-1 (fraction of seizures unchallenged)
    immunity_grant_rate: float      # 0-1 (fraction of elite cases with immunity)
    budget_dependency_on_politics: float  # 0-1


@dataclass
class LEACAPResult:
    agency_id: str
    capture_score: float            # 0-1
    capture_depth: CaptureDepth
    accountability_deficit: float   # 0-1
    flags: List[str]


class LEACAP:
    """
    Measures law enforcement agency capture.
    capture = 0.25*political_appointments + 0.20*prosecution_bias
            + 0.20*whistleblower_retaliation + 0.15*immunity_rate
            + 0.20*budget_dependency
    """

    def analyze(self, profile: LEAProfile) -> LEACAPResult:
        polit = min(1.0, profile.leadership_political_appointments / 10.0)
        bias  = profile.prosecution_bias_score / 10.0
        wblwr = min(1.0, profile.whistleblower_retaliation_count / 20.0)
        immun = profile.immunity_grant_rate
        budg  = profile.budget_dependency_on_politics

        capture = (
            polit * 0.25 +
            bias  * 0.20 +
            wblwr * 0.20 +
            immun * 0.15 +
            budg  * 0.20
        )

        if capture < 0.20:
            depth = CaptureDepth.NONE
        elif capture < 0.40:
            depth = CaptureDepth.SHALLOW
        elif capture < 0.60:
            depth = CaptureDepth.MODERATE
        elif capture < 0.80:
            depth = CaptureDepth.DEEP
        else:
            depth = CaptureDepth.SYSTEMIC

        accountability_deficit = min(1.0, (1 - bias) * 0.5 + immun * 0.5)

        flags: List[str] = []
        if capture >= 0.60:
            flags.append("AGENCY_CAPTURED")
        if immun > 0.50:
            flags.append("ELITE_IMMUNITY_PATTERN")
        if wblwr > 0.30:
            flags.append("WHISTLEBLOWER_SUPPRESSION")

        return LEACAPResult(
            agency_id=profile.agency_id,
            capture_score=capture,
            capture_depth=depth,
            accountability_deficit=accountability_deficit,
            flags=flags,
        )


# ---------------------------------------------------------------------------
# LENC-CPS — Law Enforcement Narrative Control & Political Suppression
# ---------------------------------------------------------------------------

@dataclass
class LENCSuppression:
    """A recorded suppression event."""
    event_id: str
    target_type: str          # "journalist" / "activist" / "whistleblower" / "protest"
    method: str               # "arrest" / "surveillance" / "intimidation" / "prosecution"
    political_motivation_score: float   # 0-10
    chilling_effect_estimate: int       # estimated # of people chilled
    media_coverage_suppressed: bool


@dataclass
class LENCResult:
    agency_id: str
    suppression_score: float        # 0-10
    political_weaponization: float  # 0-1
    chilling_effect_total: int
    narrative_control_index: float  # 0-1
    flags: List[str]
    znie_entropy_boost: float


class LENC_CPS:
    """
    Measures law enforcement narrative control and political suppression.
    suppression_score = mean(motivation × chilling_weight) across events
    narrative_control = suppression_score / 10
    """

    def analyze(
        self,
        agency_id: str,
        events: List[LENCSuppression],
    ) -> LENCResult:
        if not events:
            return LENCResult(
                agency_id=agency_id, suppression_score=0.0,
                political_weaponization=0.0, chilling_effect_total=0,
                narrative_control_index=0.0, flags=[], znie_entropy_boost=0.0,
            )

        scores = [e.political_motivation_score for e in events]
        suppression = sum(scores) / len(scores)
        weaponization = min(1.0, suppression / 10.0)
        chilling_total = sum(e.chilling_effect_estimate for e in events)
        nci = weaponization * min(1.0, chilling_total / 100_000)

        flags: List[str] = []
        if weaponization > 0.6:
            flags.append("POLITICAL_WEAPONIZATION")
        media_supp = sum(1 for e in events if e.media_coverage_suppressed)
        if media_supp / len(events) > 0.3:
            flags.append("MEDIA_SUPPRESSION")
        journalist_count = sum(1 for e in events if e.target_type == "journalist")
        if journalist_count >= 3:
            flags.append("JOURNALIST_TARGETING")

        return LENCResult(
            agency_id=agency_id,
            suppression_score=suppression,
            political_weaponization=weaponization,
            chilling_effect_total=chilling_total,
            narrative_control_index=nci,
            flags=flags,
            znie_entropy_boost=min(0.2, nci * 0.2),
        )


# ---------------------------------------------------------------------------
# Aggregate scorers
# ---------------------------------------------------------------------------

@dataclass
class EliteAccountabilityScore:
    entity_id: str
    accountability_score: float      # 0-10 (higher = more accountable)
    oversight_gap: float             # 0-1
    power_concentration: float       # 0-1
    systemic_risk: str               # "Low" / "Moderate" / "High" / "Critical"
    cross_module_flags: List[str]


class EliteAccountabilityScorer:
    """
    Combines KDLS + LEACAP + HTO + LENC outputs into a single accountability score.
    accountability = 10 - (leverage*0.30 + capture*0.30 + hto_sev*0.20 + supp*0.20) * 10
    """

    def score(
        self,
        entity_id: str,
        kdls_result: Optional[KDLSResult] = None,
        leacap_result: Optional[LEACAPResult] = None,
        hto_result: Optional[HTOResult] = None,
        lenc_result: Optional[LENCResult] = None,
    ) -> EliteAccountabilityScore:
        leverage = kdls_result.leverage_score if kdls_result else 0.0
        capture  = leacap_result.capture_score if leacap_result else 0.0
        hto_sev  = (hto_result.severity_score / 10.0) if hto_result else 0.0
        lenc_nci = lenc_result.narrative_control_index if lenc_result else 0.0

        bad_score = (
            leverage * 0.30 +
            capture  * 0.30 +
            hto_sev  * 0.20 +
            lenc_nci * 0.20
        )
        accountability = max(0.0, 10.0 - bad_score * 10.0)
        oversight_gap  = min(1.0, bad_score)
        power_conc     = min(1.0, (leverage + capture) / 2.0)

        if bad_score < 0.2:
            risk = "Low"
        elif bad_score < 0.4:
            risk = "Moderate"
        elif bad_score < 0.7:
            risk = "High"
        else:
            risk = "Critical"

        flags: List[str] = []
        if kdls_result:
            flags.extend(kdls_result.flags)
        if leacap_result:
            flags.extend(leacap_result.flags)
        if hto_result:
            flags.extend(hto_result.flags)
        if lenc_result:
            flags.extend(lenc_result.flags)
        # Deduplicate
        flags = list(dict.fromkeys(flags))

        return EliteAccountabilityScore(
            entity_id=entity_id,
            accountability_score=accountability,
            oversight_gap=oversight_gap,
            power_concentration=power_conc,
            systemic_risk=risk,
            cross_module_flags=flags,
        )


# ---------------------------------------------------------------------------
# Master orchestrator
# ---------------------------------------------------------------------------

class EliteOversightAnalyzer:
    """
    EOI master — orchestrates KDLS + HTO + LEACAP + LENC.
    Entry point for Stack AA pipeline.
    """

    def __init__(self) -> None:
        self.kdls  = KDLS_KompromatsDetection()
        self.hto   = ELITE_HTO()
        self.leacap = LEACAP()
        self.lenc  = LENC_CPS()
        self.scorer = EliteAccountabilityScorer()

    def analyze_actor(
        self,
        profile: KDLSProfile,
        lea_profile: Optional[LEAProfile] = None,
        hto_network: Optional[HTONetwork] = None,
        suppression_events: Optional[List[LENCSuppression]] = None,
    ) -> EliteAccountabilityScore:
        kdls_r  = self.kdls.analyze(profile)
        leacap_r = self.leacap.analyze(lea_profile) if lea_profile else None
        hto_r   = self.hto.analyze(hto_network) if hto_network else None
        lenc_r  = self.lenc.analyze(profile.actor_id, suppression_events or [])

        return self.scorer.score(
            profile.actor_id, kdls_r, leacap_r, hto_r, lenc_r
        )


def create_elite_oversight_analyzer() -> EliteOversightAnalyzer:
    return EliteOversightAnalyzer()

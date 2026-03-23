"""dcds/scoring_engine.py — DCDS scoring engines.

Engines: EISSEngine, BGIEngine, PEPSEngine, DCLEngine,
         ArchetypeEngine, PatternAuditEngine + DCDSEngine (unified facade).

Archetype classification priority:
  DEBT_EXPANSION_SHOCK > ASSET_FIRE_SALE > WAR_PROFIT_CYCLE
  > SECURITY_EXPANSION_LOOP > REGULATORY_RESET > NARRATIVE_CONSOLIDATION
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from .models import (
    DCDSRegistry, EISSRecord, BGIRecord, PEPSRecord, DCLRecord,
    ArchetypeRecord, PatternAuditRecord,
    EventType, DisasterCapitalismArchetype,
    DCLLevel, BGILevel, PEPSLevel, EISSLevel,
)


# ── Level helpers ─────────────────────────────────────────────────────────────

def _eiss_level(s: float) -> EISSLevel:
    if s <= 20: return EISSLevel.LOW
    if s <= 50: return EISSLevel.MODERATE
    if s <= 80: return EISSLevel.ELEVATED
    return EISSLevel.SYSTEMIC


def _bgi_level(s: float) -> BGILevel:
    if s <= 20: return BGILevel.MINIMAL
    if s <= 50: return BGILevel.MODERATE
    if s <= 80: return BGILevel.SIGNIFICANT
    return BGILevel.EXTREME


def _peps_level(s: float) -> PEPSLevel:
    if s <= 20: return PEPSLevel.LOW
    if s <= 50: return PEPSLevel.MODERATE
    if s <= 80: return PEPSLevel.HIGH
    return PEPSLevel.CRITICAL


def _dcl_level(s: float) -> DCLLevel:
    if s <= 20: return DCLLevel.LOW
    if s <= 50: return DCLLevel.MODERATE
    if s <= 80: return DCLLevel.ELEVATED
    return DCLLevel.SYSTEMIC


# ── Engines ───────────────────────────────────────────────────────────────────

class EISSEngine:
    """Event Impact & Shock Score engine."""

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry

    def compute_eiss(self, event_id: str) -> EISSRecord:
        r = self._reg.eiss_records[event_id]
        raw = (r.human_impact + r.economic_impact
               + r.political_impact + r.system_disruption) / 4
        r.raw_eiss = round(raw, 2)
        r.eiss_level = _eiss_level(raw)
        return r

    def rank_by_eiss(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.eiss_score) for eid, r in self._reg.eiss_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def high_impact(self, threshold: float = 80.0) -> List[str]:
        return [eid for eid, r in self._reg.eiss_records.items()
                if r.eiss_score >= threshold]


class BGIEngine:
    """Beneficiary Gain Index engine."""

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry

    def compute_bgi(self, event_id: str) -> BGIRecord:
        r = self._reg.bgi_records[event_id]
        raw = (r.asset_gain + r.policy_advantage + r.market_position
               + r.capital_flows + r.narrative_influence) / 5
        r.raw_bgi = round(raw, 2)
        r.bgi_level = _bgi_level(raw)
        return r

    def rank_by_bgi(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.bgi_score) for eid, r in self._reg.bgi_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def extreme_beneficiaries(self, threshold: float = 70.0) -> List[str]:
        return [eid for eid, r in self._reg.bgi_records.items()
                if r.bgi_score >= threshold]


class PEPSEngine:
    """Pre-Event Positioning Score engine."""

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry

    def compute_peps(self, event_id: str) -> PEPSRecord:
        r = self._reg.peps_records[event_id]
        raw = (r.asset_positioning + r.financial_exposure
               + r.information_advantage + r.strategic_alignment) / 4
        r.raw_peps = round(raw, 2)
        r.peps_level = _peps_level(raw)
        return r

    def rank_by_peps(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.peps_score) for eid, r in self._reg.peps_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def high_positioning(self, threshold: float = 60.0) -> List[str]:
        return [eid for eid, r in self._reg.peps_records.items()
                if r.peps_score >= threshold]


class DCLEngine:
    """Disaster Capitalism Likelihood engine."""

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry

    def compute_dcl(self, event_id: str) -> DCLRecord:
        r = self._reg.dcl_records[event_id]
        raw = (r.eiss_input + r.bgi_input + r.peps_input
               + r.bsl_input + r.slm_input) / 5
        r.raw_dcl = round(raw, 2)
        r.dcl_level = _dcl_level(raw)
        return r

    def rank_by_dcl(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.dcl_score) for eid, r in self._reg.dcl_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def systemic_events(self) -> List[str]:
        return [eid for eid, r in self._reg.dcl_records.items()
                if r.dcl_level == DCLLevel.SYSTEMIC]

    def elevated_events(self) -> List[str]:
        return [eid for eid, r in self._reg.dcl_records.items()
                if r.dcl_level in (DCLLevel.ELEVATED, DCLLevel.SYSTEMIC)]

    def get_dcl_alerts(self) -> Dict[str, List[str]]:
        alerts: Dict[str, List[str]] = {"systemic": [], "elevated": [], "moderate": []}
        for eid, r in self._reg.dcl_records.items():
            if r.dcl_level == DCLLevel.SYSTEMIC:
                alerts["systemic"].append(eid)
            elif r.dcl_level == DCLLevel.ELEVATED:
                alerts["elevated"].append(eid)
            elif r.dcl_level == DCLLevel.MODERATE:
                alerts["moderate"].append(eid)
        return alerts


class ArchetypeEngine:
    """Disaster Capitalism Archetype classifier."""

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry

    @staticmethod
    def _classify(
        event_type: EventType,
        asset_gain: float,
        policy_advantage: float,
        market_position: float,
        capital_flows: float,
        narrative_influence: float,
        financial_exposure: float,
        eiss: float,
    ) -> DisasterCapitalismArchetype:
        # Priority order (first match wins)
        if capital_flows >= 80 and financial_exposure >= 70:
            return DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK
        if asset_gain >= 80 and eiss >= 70:
            return DisasterCapitalismArchetype.ASSET_FIRE_SALE
        if event_type == EventType.WAR and market_position >= 70 and capital_flows >= 70:
            return DisasterCapitalismArchetype.WAR_PROFIT_CYCLE
        if (event_type in (EventType.TERROR_ATTACK, EventType.ASSASSINATION)
                and policy_advantage >= 70):
            return DisasterCapitalismArchetype.SECURITY_EXPANSION_LOOP
        if policy_advantage >= 75:
            return DisasterCapitalismArchetype.REGULATORY_RESET
        return DisasterCapitalismArchetype.NARRATIVE_CONSOLIDATION

    def classify(self, event_id: str) -> ArchetypeRecord:
        r = self._reg.archetype_records[event_id]
        ev = self._reg.events[event_id]
        bgi = self._reg.bgi_records[event_id]
        peps = self._reg.peps_records[event_id]
        eiss = self._reg.eiss_records[event_id]
        r.archetype = self._classify(
            event_type=ev.event_type,
            asset_gain=bgi.asset_gain,
            policy_advantage=bgi.policy_advantage,
            market_position=bgi.market_position,
            capital_flows=bgi.capital_flows,
            narrative_influence=bgi.narrative_influence,
            financial_exposure=peps.financial_exposure,
            eiss=eiss.eiss_score,
        )
        return r

    def by_archetype(self, archetype: DisasterCapitalismArchetype) -> List[str]:
        return [eid for eid, r in self._reg.archetype_records.items()
                if r.archetype == archetype]


class PatternAuditEngine:
    """Pattern corroboration and audit engine."""

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry

    def audit(self, event_id: str) -> PatternAuditRecord:
        return self._reg.audit_records[event_id]

    def all_audits(self) -> Dict[str, PatternAuditRecord]:
        return dict(self._reg.audit_records)

    def failed_audits(self) -> List[str]:
        return [eid for eid, r in self._reg.audit_records.items()
                if not r.audit_passed]

    def corroboration_check(self, event_id: str, min_corroboration: int = 2) -> bool:
        r = self._reg.audit_records.get(event_id)
        return r is not None and r.corroboration_count >= min_corroboration


# ── Unified Facade ────────────────────────────────────────────────────────────

class DCDSEngine:
    """Unified DCDS engine. All sub-engines share the same registry reference."""

    def __init__(self, registry: DCDSRegistry) -> None:
        self.registry = registry
        self.eiss = EISSEngine(registry)
        self.bgi = BGIEngine(registry)
        self.peps = PEPSEngine(registry)
        self.dcl = DCLEngine(registry)
        self.archetype = ArchetypeEngine(registry)
        self.audit = PatternAuditEngine(registry)

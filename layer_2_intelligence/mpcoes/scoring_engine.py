"""mpcoes/scoring_engine.py — MPCOES scoring engines.

Engines: PCIEngine, OWDEngine, ICSEngine, NLISEngine,
         ArchetypeEngine, MPSEngine + MPCOESEngine (unified facade).

Archetype classification priority:
  FINANCIALIZATION_EXPANSION    (capital_concentration ≥ 80 AND network_expansion ≥ 80)
  > SECURITY_STATE_EXPANSION    (regulatory_shift ≥ 80 AND (opposition_suppression ≥ 70 OR policy_alignment ≥ 85))
  > CORPORATE_CONSOLIDATION_WAVE (market_share_gain ≥ 75 AND capital_concentration ≥ 70 AND policy_alignment < 65)
  > REGULATORY_CAPTURE_LOOP     (regulatory_shift ≥ 60 AND policy_alignment ≥ 70)
  > TECHNOLOGICAL_CONTROL_LAYER (media_repetition ≥ 88 AND narrative_dominance ≥ 82)
  > NARRATIVE_NORMALIZATION      (default)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from .models import (
    MPCOESRegistry, PCIRecord, OWDRecord, ICSRecord, NLISRecord, MPSRecord,
    PCILevel, ICSLevel, NLISLevel, MPSLevel, OWDClassification,
    MetaPowerArchetype,
)


# ── Level helpers ─────────────────────────────────────────────────────────────

def _pci_level(s: float) -> PCILevel:
    if s <= 20: return PCILevel.LOW
    if s <= 50: return PCILevel.MODERATE
    if s <= 80: return PCILevel.HIGH
    return PCILevel.DOMINANT


def _ics_level(s: float) -> ICSLevel:
    if s <= 20: return ICSLevel.LOW
    if s <= 50: return ICSLevel.MODERATE
    if s <= 80: return ICSLevel.HIGH
    return ICSLevel.DOMINANT


def _nlis_level(s: float) -> NLISLevel:
    if s <= 20: return NLISLevel.MINIMAL
    if s <= 50: return NLISLevel.EMBEDDED
    if s <= 80: return NLISLevel.ENTRENCHED
    return NLISLevel.PERMANENT


def _mps_level(s: float) -> MPSLevel:
    if s <= 20: return MPSLevel.TEMPORARY
    if s <= 50: return MPSLevel.MODERATE_SHIFT
    if s <= 80: return MPSLevel.STRONG_CONSOLIDATION
    return MPSLevel.SYSTEMIC_TRANSFORM


def _owd_weight(clf: OWDClassification) -> float:
    return {
        OWDClassification.FLASH: 0.25,
        OWDClassification.SHORT: 0.50,
        OWDClassification.MEDIUM: 0.75,
        OWDClassification.LONG: 1.00,
    }[clf]


# ── Engines ───────────────────────────────────────────────────────────────────

class PCIEngine:
    """Power Consolidation Index engine."""

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._reg = registry

    def compute_pci(self, event_id: str) -> PCIRecord:
        r = self._reg.pci_records[event_id]
        raw = (r.market_share_gain + r.policy_control + r.capital_concentration
               + r.network_expansion + r.narrative_dominance) / 5
        level = _pci_level(raw)
        return PCIRecord(
            event_id=event_id,
            market_share_gain=r.market_share_gain,
            policy_control=r.policy_control,
            capital_concentration=r.capital_concentration,
            network_expansion=r.network_expansion,
            narrative_dominance=r.narrative_dominance,
            raw_pci=round(raw, 2),
            pci_level=level,
        )

    def rank_by_pci(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.pci_score) for eid, r in self._reg.pci_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def dominant_actors(self) -> List[str]:
        return [eid for eid, r in self._reg.pci_records.items()
                if r.pci_level == PCILevel.DOMINANT]


class OWDEngine:
    """Opportunity Window Duration engine."""

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._reg = registry

    def compute_owd(self, event_id: str) -> OWDRecord:
        r = self._reg.owd_records[event_id]
        weight = _owd_weight(r.owd_classification)
        weighted = round(r.raw_owd_score * weight, 2)
        return OWDRecord(
            event_id=event_id,
            owd_days=r.owd_days,
            owd_classification=r.owd_classification,
            raw_owd_score=r.raw_owd_score,
            owd_weight=weight,
            owd_weighted=weighted,
        )

    def rank_by_owd_days(self) -> List[Tuple[str, int]]:
        return sorted(
            [(eid, r.owd_days) for eid, r in self._reg.owd_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def long_windows(self) -> List[str]:
        return [eid for eid, r in self._reg.owd_records.items()
                if r.owd_classification == OWDClassification.LONG]


class ICSEngine:
    """Institutional Capture Score engine."""

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._reg = registry

    def compute_ics(self, event_id: str) -> ICSRecord:
        r = self._reg.ics_records[event_id]
        raw = (r.regulatory_shift + r.leadership_change
               + r.funding_shift + r.policy_alignment) / 4
        level = _ics_level(raw)
        return ICSRecord(
            event_id=event_id,
            regulatory_shift=r.regulatory_shift,
            leadership_change=r.leadership_change,
            funding_shift=r.funding_shift,
            policy_alignment=r.policy_alignment,
            raw_ics=round(raw, 2),
            ics_level=level,
        )

    def rank_by_ics(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.ics_score) for eid, r in self._reg.ics_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def dominant_institutions(self) -> List[str]:
        return [eid for eid, r in self._reg.ics_records.items()
                if r.ics_level == ICSLevel.DOMINANT]


class NLISEngine:
    """Narrative Lock-In Score engine."""

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._reg = registry

    def compute_nlis(self, event_id: str) -> NLISRecord:
        r = self._reg.nlis_records[event_id]
        raw = (r.media_repetition + r.policy_embedding
               + r.cultural_adoption + r.opposition_suppression) / 4
        level = _nlis_level(raw)
        return NLISRecord(
            event_id=event_id,
            media_repetition=r.media_repetition,
            policy_embedding=r.policy_embedding,
            cultural_adoption=r.cultural_adoption,
            opposition_suppression=r.opposition_suppression,
            raw_nlis=round(raw, 2),
            nlis_level=level,
        )

    def rank_by_nlis(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.nlis_score) for eid, r in self._reg.nlis_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def permanent_narratives(self) -> List[str]:
        return [eid for eid, r in self._reg.nlis_records.items()
                if r.nlis_level == NLISLevel.PERMANENT]


class ArchetypeEngine:
    """Classifies MetaPowerArchetype from PCI + ICS + NLIS signals."""

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._reg = registry

    def classify(self, event_id: str) -> MetaPowerArchetype:
        pci = self._reg.pci_records[event_id]
        ics = self._reg.ics_records[event_id]
        nlis = self._reg.nlis_records[event_id]

        cc = pci.capital_concentration
        ne = pci.network_expansion
        msg = pci.market_share_gain
        rs = ics.regulatory_shift
        pa = ics.policy_alignment
        os_ = nlis.opposition_suppression
        mr = nlis.media_repetition
        nd = pci.narrative_dominance

        # Priority 1: FINANCIALIZATION_EXPANSION
        if cc >= 80 and ne >= 80:
            return MetaPowerArchetype.FINANCIALIZATION_EXPANSION
        # Priority 2: SECURITY_STATE_EXPANSION
        if rs >= 80 and (os_ >= 70 or pa >= 85):
            return MetaPowerArchetype.SECURITY_STATE_EXPANSION
        # Priority 3: CORPORATE_CONSOLIDATION_WAVE
        if msg >= 75 and cc >= 70 and pa < 65:
            return MetaPowerArchetype.CORPORATE_CONSOLIDATION_WAVE
        # Priority 4: REGULATORY_CAPTURE_LOOP
        if rs >= 60 and pa >= 70:
            return MetaPowerArchetype.REGULATORY_CAPTURE_LOOP
        # Priority 5: TECHNOLOGICAL_CONTROL_LAYER
        if mr >= 88 and nd >= 82:
            return MetaPowerArchetype.TECHNOLOGICAL_CONTROL_LAYER
        # Default
        return MetaPowerArchetype.NARRATIVE_NORMALIZATION

    def group_by_archetype(self) -> Dict[MetaPowerArchetype, List[str]]:
        groups: Dict[MetaPowerArchetype, List[str]] = {a: [] for a in MetaPowerArchetype}
        for eid in self._reg.pci_records:
            groups[self.classify(eid)].append(eid)
        return groups


class MPSEngine:
    """Meta Power Score engine — final composite."""

    _INTERPRETATIONS = {
        MPSLevel.TEMPORARY: (
            "Temporary disruption with no measurable long-term structural power shift."
        ),
        MPSLevel.MODERATE_SHIFT: (
            "Moderate consolidation — identifiable beneficiaries but limited institutional lock-in."
        ),
        MPSLevel.STRONG_CONSOLIDATION: (
            "Strong power consolidation — structural advantages persist across policy cycles."
        ),
        MPSLevel.SYSTEMIC_TRANSFORM: (
            "Systemic transformation — event permanently altered the structural balance of power "
            "(probabilistic pattern, not causal claim)."
        ),
    }

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._reg = registry

    def compute_mps(self, event_id: str) -> MPSRecord:
        r = self._reg.mps_records[event_id]
        raw = (r.pci_input + r.ics_input + r.nlis_input + r.owd_input) / 4
        level = _mps_level(raw)
        return MPSRecord(
            event_id=event_id,
            pci_input=r.pci_input,
            ics_input=r.ics_input,
            nlis_input=r.nlis_input,
            owd_input=r.owd_input,
            raw_mps=round(raw, 2),
            mps_level=level,
        )

    def rank_by_mps(self) -> List[Tuple[str, float]]:
        return sorted(
            [(eid, r.mps_score) for eid, r in self._reg.mps_records.items()],
            key=lambda x: x[1], reverse=True,
        )

    def interpret(self, event_id: str) -> str:
        r = self._reg.mps_records[event_id]
        return self._INTERPRETATIONS[r.mps_level]

    def systemic_transform_events(self) -> List[str]:
        return [eid for eid, r in self._reg.mps_records.items()
                if r.mps_level == MPSLevel.SYSTEMIC_TRANSFORM]

    def strong_consolidation_events(self) -> List[str]:
        return [eid for eid, r in self._reg.mps_records.items()
                if r.mps_level == MPSLevel.STRONG_CONSOLIDATION]


# ── Unified Facade ────────────────────────────────────────────────────────────

class MPCOESEngine:
    """Unified facade over all MPCOES scoring engines."""

    def __init__(self, registry: MPCOESRegistry) -> None:
        self.pci = PCIEngine(registry)
        self.owd = OWDEngine(registry)
        self.ics = ICSEngine(registry)
        self.nlis = NLISEngine(registry)
        self.archetype = ArchetypeEngine(registry)
        self.mps = MPSEngine(registry)
        self._reg = registry

    def rank_by_mps(self) -> List[Tuple[str, float]]:
        return self.mps.rank_by_mps()

    def rank_by_pci(self) -> List[Tuple[str, float]]:
        return self.pci.rank_by_pci()

    def rank_by_ics(self) -> List[Tuple[str, float]]:
        return self.ics.rank_by_ics()

    def rank_by_nlis(self) -> List[Tuple[str, float]]:
        return self.nlis.rank_by_nlis()

    def systemic_transform_events(self) -> List[str]:
        return self.mps.systemic_transform_events()

    def strong_consolidation_events(self) -> List[str]:
        return self.mps.strong_consolidation_events()

    def group_by_archetype(self) -> Dict[MetaPowerArchetype, List[str]]:
        return self.archetype.group_by_archetype()

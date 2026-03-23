"""pcpps/scoring_engine.py — Six scoring engines + archetype classifier + PCPPSEngine facade.

Engines re-derive scores from stored components for validation. The ArchetypeEngine
classifies pre-event scenarios into 5 convergence archetypes via priority-ordered rules.

PESS  → Pre-Event Signal Score          (policy, capital, narrative, supply, military, regulatory)
SCI   → Signal Convergence Index        (policy, financial, narrative, strategic)
PPDS  → Pre-Positioning Detection Score (trades, reallocation, announcements, network)
EPF   → Event Probability Forecast      (SCI, PPDS, early_narrative, historical_pattern)
BFI   → Beneficiary Forecast Index      (PPDS, historical_bgi, network_centrality, capital_exposure)
SSI   → System Stress Index             (economic, political, social, resource)
"""
from __future__ import annotations

from typing import Dict, List

from .models import (
    PCPPSRegistry,
    PESSRecord, PESSLevel,
    SCIRecord, SCILevel,
    PPDSRecord, PPDSLevel,
    EPFRecord, EPFLevel,
    BFIRecord, BFILevel,
    SSIRecord, SSILevel,
    PreEventArchetype,
)


# ── Band helpers ──────────────────────────────────────────────────────────────

def _pess_level(s: float) -> PESSLevel:
    if s <= 20:  return PESSLevel.LOW
    if s <= 50:  return PESSLevel.MODERATE
    if s <= 80:  return PESSLevel.STRONG
    return PESSLevel.CRITICAL


def _sci_level(s: float) -> SCILevel:
    if s <= 20:  return SCILevel.NOISE
    if s <= 50:  return SCILevel.WEAK_CONVERGENCE
    if s <= 80:  return SCILevel.STRONG_CONVERGENCE
    return SCILevel.PRE_EVENT_ALIGNMENT


def _ppds_level(s: float) -> PPDSLevel:
    if s <= 20:  return PPDSLevel.LOW
    if s <= 50:  return PPDSLevel.MODERATE
    if s <= 80:  return PPDSLevel.HIGH
    return PPDSLevel.CRITICAL


def _epf_level(s: float) -> EPFLevel:
    if s <= 20:  return EPFLevel.LOW
    if s <= 50:  return EPFLevel.WATCH
    if s <= 80:  return EPFLevel.ELEVATED
    return EPFLevel.HIGH


def _bfi_level(s: float) -> BFILevel:
    if s <= 20:  return BFILevel.LOW
    if s <= 50:  return BFILevel.MODERATE
    if s <= 80:  return BFILevel.ELEVATED
    return BFILevel.HIGH


def _ssi_level(s: float) -> SSILevel:
    if s <= 20:  return SSILevel.LOW
    if s <= 50:  return SSILevel.MODERATE
    if s <= 80:  return SSILevel.ELEVATED
    return SSILevel.CRITICAL


# ── Individual engines ─────────────────────────────────────────────────────────

class PESSEngine:
    """Validates and derives PESS from stored component inputs."""

    def score(self, record: PESSRecord) -> float:
        raw = (
            record.policy_shifts +
            record.unusual_capital_movements +
            record.narrative_seeding +
            record.supply_chain_disruptions +
            record.military_movement +
            record.regulatory_changes
        ) / 6.0
        return round(raw, 2)

    def level(self, score: float) -> PESSLevel:
        return _pess_level(score)

    def run_all(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return {eid: self.score(r) for eid, r in registry.pess_records.items()}


class SCIEngine:
    """Derives SCI from stored component inputs."""

    def score(self, record: SCIRecord) -> float:
        raw = (
            record.policy_signals +
            record.financial_signals +
            record.narrative_signals +
            record.strategic_signals
        ) / 4.0
        return round(raw, 2)

    def level(self, score: float) -> SCILevel:
        return _sci_level(score)

    def run_all(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return {eid: self.score(r) for eid, r in registry.sci_records.items()}


class PPDSEngine:
    """Derives PPDS from stored component inputs."""

    def score(self, record: PPDSRecord) -> float:
        raw = (
            record.unusual_trades +
            record.capital_reallocation +
            record.strategic_announcements +
            record.network_movements
        ) / 4.0
        return round(raw, 2)

    def level(self, score: float) -> PPDSLevel:
        return _ppds_level(score)

    def run_all(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return {eid: self.score(r) for eid, r in registry.ppds_records.items()}


class EPFEngine:
    """Derives EPF = (SCI + PPDS + ENS + HPM) / 4."""

    def score(self, record: EPFRecord) -> float:
        raw = (
            record.sci_input +
            record.ppds_input +
            record.early_narrative_shift +
            record.historical_pattern_match
        ) / 4.0
        return round(raw, 2)

    def level(self, score: float) -> EPFLevel:
        return _epf_level(score)

    def run_all(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return {eid: self.score(r) for eid, r in registry.epf_records.items()}


class BFIEngine:
    """Derives BFI = (PPDS + HBGI + NC + CE) / 4."""

    def score(self, record: BFIRecord) -> float:
        raw = (
            record.ppds_input +
            record.historical_bgi +
            record.network_centrality +
            record.capital_exposure
        ) / 4.0
        return round(raw, 2)

    def level(self, score: float) -> BFILevel:
        return _bfi_level(score)

    def run_all(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return {eid: self.score(r) for eid, r in registry.bfi_records.items()}


class SSIEngine:
    """Derives SSI = (ES + PT + SI + RP) / 4."""

    def score(self, record: SSIRecord) -> float:
        raw = (
            record.economic_stress +
            record.political_tension +
            record.social_instability +
            record.resource_pressure
        ) / 4.0
        return round(raw, 2)

    def level(self, score: float) -> SSILevel:
        return _ssi_level(score)

    def run_all(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return {eid: self.score(r) for eid, r in registry.ssi_records.items()}


# ── Archetype Classifier ──────────────────────────────────────────────────────

class ArchetypeEngine:
    """Classifies a pre-event scenario into one of 5 convergence archetypes.

    Priority (highest → lowest):
      1. QUIET_CAPITAL_SHIFT      unusual_trades ≥ 82 AND capital_reallocation ≥ 80
      2. NARRATIVE_SOFT_LAUNCH    narrative_seeding ≥ 80 AND financial_signals ≥ 78
      3. STRATEGIC_WITHDRAWAL/ENTRY  military_movement ≥ 85
      4. POLICY_PREPARATION_PHASE policy_signals ≥ 80 AND regulatory_changes ≥ 70
      5. MARKET_SIGNAL_DIVERGENCE (default)
    """

    def classify(
        self,
        pess: PESSRecord,
        sci: SCIRecord,
        ppds: PPDSRecord,
    ) -> PreEventArchetype:
        ut  = ppds.unusual_trades
        cr  = ppds.capital_reallocation
        ns  = pess.narrative_seeding
        fs  = sci.financial_signals
        mil = pess.military_movement
        ps  = sci.policy_signals
        rc  = pess.regulatory_changes

        if ut >= 82 and cr >= 80:
            return PreEventArchetype.QUIET_CAPITAL_SHIFT
        if ns >= 80 and fs >= 78:
            return PreEventArchetype.NARRATIVE_SOFT_LAUNCH
        if mil >= 85:
            return PreEventArchetype.STRATEGIC_WITHDRAWAL_ENTRY
        if ps >= 80 and rc >= 70:
            return PreEventArchetype.POLICY_PREPARATION_PHASE
        return PreEventArchetype.MARKET_SIGNAL_DIVERGENCE

    def classify_all(self, registry: PCPPSRegistry) -> Dict[str, PreEventArchetype]:
        return {
            eid: self.classify(
                registry.pess_records[eid],
                registry.sci_records[eid],
                registry.ppds_records[eid],
            )
            for eid in registry.events
        }


# ── Unified engine facade ─────────────────────────────────────────────────────

class PCPPSEngine:
    """Facade that runs all six sub-engines and the archetype classifier."""

    def __init__(self) -> None:
        self.pess_engine      = PESSEngine()
        self.sci_engine       = SCIEngine()
        self.ppds_engine      = PPDSEngine()
        self.epf_engine       = EPFEngine()
        self.bfi_engine       = BFIEngine()
        self.ssi_engine       = SSIEngine()
        self.archetype_engine = ArchetypeEngine()

    def run(self, registry: PCPPSRegistry) -> Dict:
        """Run all engines and return a diagnostic report."""
        pess_scores = self.pess_engine.run_all(registry)
        sci_scores  = self.sci_engine.run_all(registry)
        ppds_scores = self.ppds_engine.run_all(registry)
        epf_scores  = self.epf_engine.run_all(registry)
        bfi_scores  = self.bfi_engine.run_all(registry)
        ssi_scores  = self.ssi_engine.run_all(registry)
        archetypes  = self.archetype_engine.classify_all(registry)

        return {
            "pess":      pess_scores,
            "sci":       sci_scores,
            "ppds":      ppds_scores,
            "epf":       epf_scores,
            "bfi":       bfi_scores,
            "ssi":       ssi_scores,
            "archetypes": {k: v.value for k, v in archetypes.items()},
            "events_processed": len(registry.events),
        }

    # ── Ranking helpers ────────────────────────────────────────────────────────

    def rank_by_epf(self, registry: PCPPSRegistry) -> List[str]:
        """Return event IDs sorted by EPF score descending."""
        return sorted(
            registry.epf_records,
            key=lambda eid: registry.epf_records[eid].raw_epf,
            reverse=True,
        )

    def rank_by_sci(self, registry: PCPPSRegistry) -> List[str]:
        return sorted(
            registry.sci_records,
            key=lambda eid: registry.sci_records[eid].raw_sci,
            reverse=True,
        )

    def rank_by_bfi(self, registry: PCPPSRegistry) -> List[str]:
        return sorted(
            registry.bfi_records,
            key=lambda eid: registry.bfi_records[eid].raw_bfi,
            reverse=True,
        )

    def rank_by_ssi(self, registry: PCPPSRegistry) -> List[str]:
        return sorted(
            registry.ssi_records,
            key=lambda eid: registry.ssi_records[eid].raw_ssi,
            reverse=True,
        )

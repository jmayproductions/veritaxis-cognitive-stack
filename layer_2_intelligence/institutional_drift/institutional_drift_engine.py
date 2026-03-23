"""
Institutional Justification Drift (IJD) v1.0
Layer 2 Intelligence — M-188

Spec source: MODULE_REGISTRY.md M-188, geopol_drift.md

Tracks how institutional justifications shift over time:
  Genuine Mandate → Rationalization → Narrative Laundering → Authority Decay → Backsliding

Core classes:
  - DriftTimeline           : records justification snapshots over time
  - JustificationErosionModel : quantifies erosion step by step
  - LegitimacyScorer        : 0-10 institutional legitimacy index
  - InstitutionalDriftDetector : master orchestrator

Cross-hooks: M-117 narrative_drift_detector, M-169 political_deception, M-047 evidence_fabric
ZNIE: authority_decay > 0.6 → Entropy boost +0.15
ESA: narrative_laundering score → Deception modifier
Politigon: DriftTimeline feeds Politigon Drift Tracker
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class DriftPhase(str, Enum):
    GENUINE       = "Genuine Mandate"
    RATIONALIZE   = "Rationalization"
    LAUNDERING    = "Narrative Laundering"
    DECAY         = "Authority Decay"
    BACKSLIDING   = "Democratic Backsliding"


class InstitutionType(str, Enum):
    LEGISLATURE   = "Legislature"
    JUDICIARY     = "Judiciary"
    EXECUTIVE     = "Executive"
    MEDIA         = "Media Institution"
    REGULATORY    = "Regulatory Body"
    MILITARY      = "Military"
    POLICE        = "Police / Law Enforcement"
    ELECTORAL     = "Electoral Body"
    INTERNATIONAL = "International Organization"


class DriftSignal(str, Enum):
    SCOPE_CREEP            = "Scope Creep"
    EXCEPTION_NORMALIZATION = "Exception Normalization"
    ACCOUNTABILITY_GAP     = "Accountability Gap"
    MANDATE_EXTENSION      = "Mandate Extension"
    NARRATIVE_SHIFT        = "Narrative Shift"
    LOYALTY_RESTRUCTURING  = "Loyalty Restructuring"
    LEGAL_BOUNDARY_PUSH    = "Legal Boundary Push"
    CAPTURED_OVERSIGHT     = "Captured Oversight"


# ---------------------------------------------------------------------------
# Drift Snapshot
# ---------------------------------------------------------------------------

@dataclass
class JustificationSnapshot:
    """Single-point-in-time record of an institution's justification state."""
    period: str                        # e.g. "2010-Q1" or "Year 3"
    stated_mandate: str                # What the institution says it is doing
    actual_behavior_score: float       # 0-10: how closely behavior matches mandate
    public_trust: float                # 0-10
    accountability_score: float        # 0-10 (external oversight effectiveness)
    transparency_score: float          # 0-10
    mission_creep_count: int           # # of scope expansions logged
    exception_count: int               # # of "exceptional" justifications logged
    signals: List[DriftSignal] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Drift Timeline
# ---------------------------------------------------------------------------

class DriftTimeline:
    """
    Ordered sequence of JustificationSnapshots for a single institution.
    Computes drift velocity = rate of phase worsening per period.
    """

    def __init__(self, institution_id: str, institution_type: InstitutionType) -> None:
        self.institution_id   = institution_id
        self.institution_type = institution_type
        self._snapshots: List[JustificationSnapshot] = []

    def add_snapshot(self, snapshot: JustificationSnapshot) -> None:
        self._snapshots.append(snapshot)

    @property
    def snapshots(self) -> List[JustificationSnapshot]:
        return list(self._snapshots)

    @property
    def drift_velocity(self) -> float:
        """
        Mean rate of legitimacy score decline across consecutive periods.
        Positive = erosion accelerating, negative = recovery.
        """
        scores = [self._legitimacy_score(s) for s in self._snapshots]
        if len(scores) < 2:
            return 0.0
        deltas = [scores[i] - scores[i - 1] for i in range(1, len(scores))]
        return -sum(deltas) / len(deltas)   # positive = worsening

    @property
    def current_phase(self) -> DriftPhase:
        if not self._snapshots:
            return DriftPhase.GENUINE
        return JustificationErosionModel.classify_phase(
            self._legitimacy_score(self._snapshots[-1])
        )

    @staticmethod
    def _legitimacy_score(s: JustificationSnapshot) -> float:
        return (
            s.actual_behavior_score * 0.35 +
            s.public_trust * 0.25 +
            s.accountability_score * 0.25 +
            s.transparency_score * 0.15
        )

    def narrative_laundering_index(self) -> float:
        """
        NLI = mean(exception_count) / (mean(accountability) + 1e-9)
        Higher = more narrative laundering.
        """
        if not self._snapshots:
            return 0.0
        exc_mean = sum(s.exception_count for s in self._snapshots) / len(self._snapshots)
        acc_mean = sum(s.accountability_score for s in self._snapshots) / len(self._snapshots)
        return min(10.0, exc_mean / (acc_mean + 1e-9))


# ---------------------------------------------------------------------------
# Justification Erosion Model
# ---------------------------------------------------------------------------

class JustificationErosionModel:
    """
    Computes erosion step-by-step from consecutive snapshots.
    Erosion formula:
      E = (scope_creep * 0.25 + exception_normalization * 0.25 +
           accountability_gap * 0.25 + narrative_shift * 0.25)
    Clamped to [0, 1]. Accumulated across periods gives cumulative_erosion.
    """

    @staticmethod
    def classify_phase(legitimacy_score: float) -> DriftPhase:
        if legitimacy_score >= 8.0:
            return DriftPhase.GENUINE
        if legitimacy_score >= 6.0:
            return DriftPhase.RATIONALIZE
        if legitimacy_score >= 4.0:
            return DriftPhase.LAUNDERING
        if legitimacy_score >= 2.0:
            return DriftPhase.DECAY
        return DriftPhase.BACKSLIDING

    def step_erosion(
        self,
        prev: JustificationSnapshot,
        curr: JustificationSnapshot,
    ) -> float:
        """Single-period erosion: 0 (no erosion) → 1 (maximum erosion)."""
        scope_creep = min(1.0, (curr.mission_creep_count - prev.mission_creep_count) / 5.0)
        exception_norm = min(1.0, (curr.exception_count - prev.exception_count) / 10.0)
        accountability_gap = max(0.0, (prev.accountability_score - curr.accountability_score) / 10.0)
        narrative_shift = max(0.0, (prev.actual_behavior_score - curr.actual_behavior_score) / 10.0)

        erosion = (
            max(0.0, scope_creep) * 0.25 +
            max(0.0, exception_norm) * 0.25 +
            accountability_gap * 0.25 +
            narrative_shift * 0.25
        )
        return min(1.0, max(0.0, erosion))

    def cumulative_erosion(self, timeline: DriftTimeline) -> float:
        snaps = timeline.snapshots
        if len(snaps) < 2:
            return 0.0
        total = sum(
            self.step_erosion(snaps[i - 1], snaps[i])
            for i in range(1, len(snaps))
        )
        return min(1.0, total / (len(snaps) - 1))


# ---------------------------------------------------------------------------
# Legitimacy Scorer
# ---------------------------------------------------------------------------

@dataclass
class LegitimacyReport:
    institution_id: str
    institution_type: InstitutionType
    legitimacy_score: float      # 0-10
    phase: DriftPhase
    cumulative_erosion: float    # 0-1
    drift_velocity: float        # positive = worsening
    nli: float                   # Narrative Laundering Index 0-10
    active_signals: List[DriftSignal]
    authority_decay: float       # 0-1 (for ZNIE boost)
    backsliding_risk: float      # 0-1 (probability of entering BACKSLIDING phase next period)

    # Cross-module outputs
    znie_entropy_boost: float
    esa_deception_modifier: float   # TnA multiplier
    politigon_drift_score: float    # 0-10 for Politigon Drift Tracker

    @property
    def summary(self) -> str:
        return (
            f"{self.institution_id} [{self.institution_type.value}] | "
            f"Legitimacy={self.legitimacy_score:.1f}/10 | "
            f"Phase={self.phase.value} | "
            f"Erosion={self.cumulative_erosion:.2f} | "
            f"Velocity={self.drift_velocity:+.3f}/period"
        )


class LegitimacyScorer:
    """
    Produces a LegitimacyReport from a DriftTimeline.
    """

    def __init__(self) -> None:
        self._erosion_model = JustificationErosionModel()

    def score(self, timeline: DriftTimeline) -> LegitimacyReport:
        snaps = timeline.snapshots
        if not snaps:
            return self._empty_report(timeline)

        latest = snaps[-1]
        leg_score = (
            latest.actual_behavior_score * 0.35 +
            latest.public_trust * 0.25 +
            latest.accountability_score * 0.25 +
            latest.transparency_score * 0.15
        )
        phase   = JustificationErosionModel.classify_phase(leg_score)
        cum_ero = self._erosion_model.cumulative_erosion(timeline)
        vel     = timeline.drift_velocity
        nli     = timeline.narrative_laundering_index()

        # Collect all unique signals from recent 3 periods
        active_signals: List[DriftSignal] = []
        seen: set = set()
        for s in snaps[-3:]:
            for sig in s.signals:
                if sig not in seen:
                    active_signals.append(sig)
                    seen.add(sig)

        authority_decay = min(1.0, (1.0 - leg_score / 10.0) * (1.0 + cum_ero))
        backsliding_risk = min(1.0, math.tanh(vel * 2.0 + cum_ero))

        znie_boost = 0.15 if authority_decay > 0.6 else 0.0
        esa_modifier = 1.0 - (nli / 10.0) * 0.3   # up to -30% TnA
        politigon_drift = min(10.0, cum_ero * 8.0 + vel * 2.0)

        return LegitimacyReport(
            institution_id=timeline.institution_id,
            institution_type=timeline.institution_type,
            legitimacy_score=leg_score,
            phase=phase,
            cumulative_erosion=cum_ero,
            drift_velocity=vel,
            nli=nli,
            active_signals=active_signals,
            authority_decay=authority_decay,
            backsliding_risk=backsliding_risk,
            znie_entropy_boost=znie_boost,
            esa_deception_modifier=esa_modifier,
            politigon_drift_score=politigon_drift,
        )

    def _empty_report(self, timeline: DriftTimeline) -> LegitimacyReport:
        return LegitimacyReport(
            institution_id=timeline.institution_id,
            institution_type=timeline.institution_type,
            legitimacy_score=10.0,
            phase=DriftPhase.GENUINE,
            cumulative_erosion=0.0,
            drift_velocity=0.0,
            nli=0.0,
            active_signals=[],
            authority_decay=0.0,
            backsliding_risk=0.0,
            znie_entropy_boost=0.0,
            esa_deception_modifier=1.0,
            politigon_drift_score=0.0,
        )


# ---------------------------------------------------------------------------
# Institutional Drift Detector — master orchestrator
# ---------------------------------------------------------------------------

@dataclass
class MultiInstitutionReport:
    """Aggregate report across all tracked institutions."""
    reports: Dict[str, LegitimacyReport]   # institution_id → report
    most_eroded: Optional[str]
    mean_legitimacy: float
    systemic_backsliding: bool   # True if >30% of institutions in DECAY/BACKSLIDING

    @property
    def democratic_health_score(self) -> float:
        """0-10: aggregate democratic legitimacy across all institutions."""
        if not self.reports:
            return 10.0
        return sum(r.legitimacy_score for r in self.reports.values()) / len(self.reports)


class InstitutionalDriftDetector:
    """
    Master detector. Tracks multiple institutions concurrently,
    produces comparative analysis, feeds Politigon Drift Tracker.

    Usage:
        detector = InstitutionalDriftDetector()
        timeline = detector.get_timeline("SCOTUS", InstitutionType.JUDICIARY)
        timeline.add_snapshot(...)
        report = detector.analyze("SCOTUS")
        system = detector.system_report()
    """

    def __init__(self) -> None:
        self._timelines: Dict[str, DriftTimeline] = {}
        self._scorer = LegitimacyScorer()

    def get_timeline(
        self, institution_id: str, institution_type: InstitutionType
    ) -> DriftTimeline:
        if institution_id not in self._timelines:
            self._timelines[institution_id] = DriftTimeline(institution_id, institution_type)
        return self._timelines[institution_id]

    def add_snapshot(
        self, institution_id: str, institution_type: InstitutionType,
        snapshot: JustificationSnapshot,
    ) -> None:
        tl = self.get_timeline(institution_id, institution_type)
        tl.add_snapshot(snapshot)

    def analyze(self, institution_id: str) -> LegitimacyReport:
        tl = self._timelines.get(institution_id)
        if tl is None:
            raise ValueError(f"No timeline for {institution_id!r}. Call add_snapshot() first.")
        return self._scorer.score(tl)

    def system_report(self) -> MultiInstitutionReport:
        reports = {
            iid: self._scorer.score(tl)
            for iid, tl in self._timelines.items()
        }
        if not reports:
            return MultiInstitutionReport(
                reports={}, most_eroded=None, mean_legitimacy=10.0,
                systemic_backsliding=False,
            )

        most_eroded = min(reports, key=lambda k: reports[k].legitimacy_score)
        mean_leg = sum(r.legitimacy_score for r in reports.values()) / len(reports)
        decay_count = sum(
            1 for r in reports.values()
            if r.phase in (DriftPhase.DECAY, DriftPhase.BACKSLIDING)
        )
        systemic = decay_count / len(reports) > 0.30

        return MultiInstitutionReport(
            reports=reports,
            most_eroded=most_eroded,
            mean_legitimacy=mean_leg,
            systemic_backsliding=systemic,
        )

    def rank_by_erosion(self) -> List[Tuple[str, float]]:
        """All institutions ranked by cumulative erosion (descending)."""
        return sorted(
            [(iid, self._scorer.score(tl).cumulative_erosion)
             for iid, tl in self._timelines.items()],
            key=lambda x: x[1], reverse=True,
        )

    @property
    def tracked_institutions(self) -> List[str]:
        return list(self._timelines.keys())


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def create_drift_detector() -> InstitutionalDriftDetector:
    return InstitutionalDriftDetector()

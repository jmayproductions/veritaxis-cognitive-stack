"""
NGIDS Scoring Engines (NGIDS-002 through NGIDS-007)

Six engines:
  FirstSignalEngine   — FSDE: detect, rank by confidence
  NISEngine           — recompute NIS from components, flag, rank
  APMEngine           — propagation path queries
  NACEngine           — logistic growth curve, velocity classification
  NOCrEngine          — origin credibility formula, rank, threshold filter
  ArchetypeEngine     — direction + velocity + NIS → archetype classification
  NGIDSEngine         — unified facade combining all six
"""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

from layer_2_intelligence.ngids.models import (
    NGIDSRegistry,
    FirstSignalRecord, NISScore, APMGraph, NACCurve, NOCrScore, ArchetypeRecord,
    NACClass, InjectionArchetype,
)


# ─────────────────────────────────────────────────────────────────────────────
class FirstSignalEngine:
    """FSDE — First Signal Detection Engine."""

    def __init__(self, reg: NGIDSRegistry) -> None:
        self.reg = reg

    def detect(self, narrative_id: str) -> FirstSignalRecord:
        return self.reg.first_signals[narrative_id]

    def rank_by_confidence(self) -> List[Tuple[str, float]]:
        items = [(nid, fs.confidence) for nid, fs in self.reg.first_signals.items()]
        return sorted(items, key=lambda x: x[1], reverse=True)


# ─────────────────────────────────────────────────────────────────────────────
class NISEngine:
    """Narrative Injection Scoring engine."""

    def __init__(self, reg: NGIDSRegistry) -> None:
        self.reg = reg

    def compute_nis(self, narrative_id: str) -> NISScore:
        score = self.reg.nis_scores[narrative_id]
        raw = (
            score.timing_anomaly
            + score.source_coordination
            + score.message_uniformity
            + score.early_amplification_spike
        ) / 4.0
        score.raw_nis = round(raw, 2)
        if raw > 80:
            score.flags = ["HIGHLY_SYNCHRONIZED"]
        elif raw > 50:
            score.flags = ["COORDINATED_INDICATORS"]
        elif raw > 20:
            score.flags = ["MIXED_SIGNALS"]
        else:
            score.flags = ["LIKELY_ORGANIC"]
        return score

    def rank_by_nis(self) -> List[Tuple[str, float]]:
        items = [(nid, s.nis) for nid, s in self.reg.nis_scores.items()]
        return sorted(items, key=lambda x: x[1], reverse=True)

    def likely_injected(self, threshold: float = 50.0) -> List[str]:
        return [nid for nid, s in self.reg.nis_scores.items() if s.nis > threshold]

    def likely_organic(self, threshold: float = 20.0) -> List[str]:
        return [nid for nid, s in self.reg.nis_scores.items() if s.nis <= threshold]

    def mean_nis(self) -> float:
        scores = [s.nis for s in self.reg.nis_scores.values()]
        return round(sum(scores) / len(scores), 2) if scores else 0.0


# ─────────────────────────────────────────────────────────────────────────────
class APMEngine:
    """Amplification Pathway Mapping engine."""

    def __init__(self, reg: NGIDSRegistry) -> None:
        self.reg = reg

    def get_graph(self, narrative_id: str) -> APMGraph:
        return self.reg.apm_graphs[narrative_id]

    def rank_by_speed(self) -> List[Tuple[str, float]]:
        """Rank by time_to_mainstream ascending (fastest first)."""
        items = [(nid, g.time_to_mainstream_hours)
                 for nid, g in self.reg.apm_graphs.items()]
        return sorted(items, key=lambda x: x[1])

    def top_down_narratives(self) -> List[str]:
        return [nid for nid, g in self.reg.apm_graphs.items()
                if g.direction == "top_down"]

    def bottom_up_narratives(self) -> List[str]:
        return [nid for nid, g in self.reg.apm_graphs.items()
                if g.direction == "bottom_up"]


# ─────────────────────────────────────────────────────────────────────────────
class NACEngine:
    """Narrative Adoption Curve engine — logistic growth model."""

    def __init__(self, reg: NGIDSRegistry) -> None:
        self.reg = reg

    @staticmethod
    def logistic_value(L: float, k: float, t: float, t0: float) -> float:
        """L / (1 + exp(-k*(t-t0)))."""
        try:
            return L / (1.0 + math.exp(-k * (t - t0)))
        except OverflowError:
            return L if k > 0 else 0.0

    @staticmethod
    def classify_velocity(nac: NACCurve) -> NACClass:
        if nac.k >= 0.6:
            return NACClass.VIRAL_SPIKE
        if nac.k < 0.3:
            return NACClass.SLOW_BURN
        return NACClass.SUSTAINED_CAMPAIGN

    def get_curve(self, narrative_id: str) -> NACCurve:
        nac = self.reg.nac_curves[narrative_id]
        nac.velocity_class    = self.classify_velocity(nac)
        nac.predicted_reach_m = round(
            self.logistic_value(nac.L, nac.k, 2 * nac.t0, nac.t0), 2
        )
        return nac

    def rank_by_reach(self) -> List[Tuple[str, float]]:
        items = [(nid, c.predicted_reach_m) for nid, c in self.reg.nac_curves.items()]
        return sorted(items, key=lambda x: x[1], reverse=True)

    def viral_narratives(self) -> List[str]:
        return [nid for nid, c in self.reg.nac_curves.items()
                if c.velocity_class == NACClass.VIRAL_SPIKE]


# ─────────────────────────────────────────────────────────────────────────────
class NOCrEngine:
    """Narrative Origin Credibility engine."""

    def __init__(self, reg: NGIDSRegistry) -> None:
        self.reg = reg

    def compute_nocr(self, narrative_id: str) -> NOCrScore:
        score = self.reg.nocr_scores[narrative_id]
        raw = (
            (score.source_history + score.past_accuracy + score.transparency)
            / 3.0
            * ((100.0 - score.affiliation_score) / 100.0)
        )
        score.credibility_score = round(raw, 2)
        return score

    def rank_by_credibility(self) -> List[Tuple[str, float]]:
        items = [(nid, s.credibility_score)
                 for nid, s in self.reg.nocr_scores.items()]
        return sorted(items, key=lambda x: x[1], reverse=True)

    def low_credibility_origins(self, threshold: float = 40.0) -> List[str]:
        return [nid for nid, s in self.reg.nocr_scores.items()
                if s.credibility_score < threshold]


# ─────────────────────────────────────────────────────────────────────────────
class ArchetypeEngine:
    """Classify injection archetype from APM + NAC + NIS."""

    def __init__(self, reg: NGIDSRegistry) -> None:
        self.reg = reg

    @staticmethod
    def _classify(
        direction: str,
        velocity_class: NACClass,
        nis_raw: float,
    ) -> InjectionArchetype:
        if direction == "top_down":
            if velocity_class == NACClass.VIRAL_SPIKE:
                return InjectionArchetype.SHOCK_DROP
            return InjectionArchetype.TOP_DOWN
        if direction == "bottom_up":
            if nis_raw >= 80.0:
                return InjectionArchetype.STEALTH_SEEDING
            return InjectionArchetype.BOTTOM_UP
        return InjectionArchetype.HYBRID_LOOP

    def classify(self, narrative_id: str) -> ArchetypeRecord:
        apm = self.reg.apm_graphs[narrative_id]
        nac = self.reg.nac_curves[narrative_id]
        nis = self.reg.nis_scores[narrative_id]
        rec = self.reg.archetype_records[narrative_id]
        rec.archetype = self._classify(apm.direction, nac.velocity_class, nis.raw_nis)
        return rec

    def by_archetype(self, archetype: InjectionArchetype) -> List[str]:
        return [nid for nid, r in self.reg.archetype_records.items()
                if r.archetype == archetype]


# ─────────────────────────────────────────────────────────────────────────────
class NGIDSEngine:
    """Unified engine facade — delegates to sub-engines."""

    def __init__(self, reg: NGIDSRegistry) -> None:
        self.reg       = reg
        self.fsde      = FirstSignalEngine(reg)
        self.nis_eng   = NISEngine(reg)
        self.apm_eng   = APMEngine(reg)
        self.nac_eng   = NACEngine(reg)
        self.nocr_eng  = NOCrEngine(reg)
        self.arch_eng  = ArchetypeEngine(reg)

    # Query shortcuts
    def nis(self, narrative_id: str) -> NISScore:
        return self.reg.nis_scores[narrative_id]

    def apm(self, narrative_id: str) -> APMGraph:
        return self.reg.apm_graphs[narrative_id]

    def nac(self, narrative_id: str) -> NACCurve:
        return self.reg.nac_curves[narrative_id]

    def nocr(self, narrative_id: str) -> NOCrScore:
        return self.reg.nocr_scores[narrative_id]

    def archetype(self, narrative_id: str) -> ArchetypeRecord:
        return self.reg.archetype_records[narrative_id]

    def first_signal(self, narrative_id: str) -> FirstSignalRecord:
        return self.reg.first_signals[narrative_id]

    def rank_by_nis(self) -> List[Tuple[str, float]]:
        return self.nis_eng.rank_by_nis()

    def rank_by_reach(self) -> List[Tuple[str, float]]:
        return self.nac_eng.rank_by_reach()

    def likely_injected(self, threshold: float = 50.0) -> List[str]:
        return self.nis_eng.likely_injected(threshold)

    def viral_narratives(self) -> List[str]:
        return self.nac_eng.viral_narratives()

    def low_credibility_origins(self, threshold: float = 40.0) -> List[str]:
        return self.nocr_eng.low_credibility_origins(threshold)

    def summary(self) -> dict:
        return {
            "registry": self.reg.summary(),
            "mean_nis": self.nis_eng.mean_nis(),
            "top_down": self.apm_eng.top_down_narratives(),
            "bottom_up": self.apm_eng.bottom_up_narratives(),
            "viral": self.nac_eng.viral_narratives(),
            "low_credibility": self.nocr_eng.low_credibility_origins(),
        }

"""
MPSS Scoring Engine (MPSS-004, MPSS-005, MPSS-006)

NarrativeDriftEngine  — EMA-based position update (MPSS-004)
ClusterMapper         — K-means clustering on NPV space (MPSS-005)
CSISEngine            — Cross-Spectrum Interaction Score (MPSS-006)
MPSSEngine            — Unified facade for all three
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from layer_2_intelligence.mpss.models import (
    NarrativePositionVector,
    MediaOutlet,
    DriftRecord,
    ClusterRecord,
    ClusterLabel,
    CSISScore,
    MPSSRegistry,
)


# ── MPSS-004: Narrative Drift Engine ──────────────────────────────────────────

class NarrativeDriftEngine:
    """NPV_t = NPV_base * (1 - alpha) + NPV_content * alpha  (MPSS-004)."""

    DRIFT_THRESHOLD       = 15.0   # delta_magnitude above this → DRIFT_DETECTED
    MAJOR_DRIFT_THRESHOLD = 30.0

    def __init__(self, registry: MPSSRegistry) -> None:
        self.reg = registry

    def apply_drift(
        self,
        outlet_id: str,
        content_npv: NarrativePositionVector,
        alpha: float = 0.20,
    ) -> DriftRecord:
        """Apply one NDE step; persist updated NPV to outlet; store DriftRecord."""
        outlet  = self.reg.outlets[outlet_id]
        old_npv = outlet.npv
        new_npv = old_npv.blend(content_npv, alpha)
        delta   = old_npv.distance_to(new_npv)
        drifted = delta >= self.DRIFT_THRESHOLD

        flags: List[str] = []
        if drifted:
            flags.append("DRIFT_DETECTED")
        if delta >= self.MAJOR_DRIFT_THRESHOLD:
            flags.append("MAJOR_DRIFT")

        record = DriftRecord(
            outlet_id       = outlet_id,
            alpha           = alpha,
            old_npv         = old_npv,
            new_npv         = new_npv,
            delta_magnitude = round(delta, 2),
            drifted         = drifted,
            flags           = flags,
        )
        outlet.npv = new_npv
        if drifted and "DRIFT_DETECTED" not in outlet.flags:
            outlet.flags.append(f"DRIFT_DETECTED:delta={delta:.1f}")
        self.reg.drift_records[outlet_id] = record
        return record


# ── MPSS-005: Cluster Mapper ───────────────────────────────────────────────────

class ClusterMapper:
    """K-means clustering on NPV vectors — pure Python, no external deps."""

    MAX_ITER = 30

    def __init__(self, registry: MPSSRegistry) -> None:
        self.reg = registry

    # ── internals ─────────────────────────────────────────────────────────────

    def _centroid(self, outlet_ids: List[str]) -> NarrativePositionVector:
        vecs = [self.reg.outlets[oid].npv.as_list() for oid in outlet_ids]
        mean = [sum(v[i] for v in vecs) / len(vecs) for i in range(6)]
        return NarrativePositionVector.from_list(mean)

    def _cohesion(self, outlet_ids: List[str], centroid: NarrativePositionVector) -> float:
        """100 minus normalised mean intra-cluster distance (100 = very tight)."""
        if len(outlet_ids) < 2:
            return 100.0
        dists   = [centroid.distance_to(self.reg.outlets[oid].npv) for oid in outlet_ids]
        avg     = sum(dists) / len(dists)
        return round(max(0.0, 100.0 - avg / 4.0), 2)

    def _label(self, centroid: NarrativePositionVector) -> ClusterLabel:
        e, g, c, gl, it, ns = centroid.as_list()
        if it > 60:
            return ClusterLabel.ESTABLISHMENT
        if it < -30:
            return ClusterLabel.POPULIST_LEFT if e > 20 else ClusterLabel.ANTI_ESTABLISHMENT
        if c > 50:
            return ClusterLabel.CENTER_LEFT
        if c < -50:
            return ClusterLabel.CENTER_RIGHT
        if e < -40:
            return ClusterLabel.POPULIST_RIGHT
        return ClusterLabel.INDEPENDENT

    # ── public ────────────────────────────────────────────────────────────────

    def cluster(self, k: int = 4) -> List[ClusterRecord]:
        """Run K-means; persist ClusterRecords to registry; return list."""
        outlet_ids = list(self.reg.outlets.keys())
        k = max(1, min(k, len(outlet_ids)))

        # Initialise centroids: evenly-spaced outlets
        step      = max(1, len(outlet_ids) // k)
        centroids = [self.reg.outlets[outlet_ids[i * step]].npv for i in range(k)]

        assignments: Dict[str, int] = {}
        for _ in range(self.MAX_ITER):
            new_asgn: Dict[str, int] = {}
            for oid in outlet_ids:
                npv  = self.reg.outlets[oid].npv
                best = min(range(k), key=lambda ci: npv.distance_to(centroids[ci]))
                new_asgn[oid] = best
            if new_asgn == assignments:
                break
            assignments = new_asgn
            for ci in range(k):
                members = [oid for oid, c in assignments.items() if c == ci]
                if members:
                    centroids[ci] = self._centroid(members)

        # Build records
        self.reg.clusters.clear()
        records: List[ClusterRecord] = []
        for ci in range(k):
            members = [oid for oid, c in assignments.items() if c == ci]
            if not members:
                continue
            centroid = centroids[ci]
            cid      = f"mpss_cluster_{ci + 1:02d}"
            rec      = ClusterRecord(
                cluster_id = cid,
                label      = self._label(centroid),
                centroid   = centroid,
                member_ids = members,
                cohesion   = self._cohesion(members, centroid),
            )
            records.append(rec)
            self.reg.clusters[cid] = rec
        return records


# ── MPSS-006: CSIS Engine ─────────────────────────────────────────────────────

class CSISEngine:
    """Computes and ranks Cross-Spectrum Interaction Scores."""

    MAX_NPV_DIST    = 490.0   # sqrt(6) * 200; normalisation denominator
    ECHO_THRESHOLD  = 20.0
    DISCOURSE_THRESHOLD = 50.0

    def __init__(self, registry: MPSSRegistry) -> None:
        self.reg = registry

    def compute_csis(
        self,
        outlet_a: str,
        outlet_b: str,
        cross_citations: float,
        debates: float,
        shared_topics: float,
    ) -> CSISScore:
        """Recompute CSIS from inputs; persist to registry."""
        a_npv    = self.reg.outlets[outlet_a].npv
        b_npv    = self.reg.outlets[outlet_b].npv
        pol_dist = a_npv.distance_to(b_npv)
        pol_norm = round(min(pol_dist / (self.MAX_NPV_DIST / 100.0), 100.0), 2)
        raw      = round(max(0.0, min(100.0, (cross_citations + debates + shared_topics - pol_norm) / 2.0)), 2)

        pair_id = f"{outlet_a}::{outlet_b}"
        flags: List[str] = []
        if raw < self.ECHO_THRESHOLD:
            flags.append("ECHO_CHAMBER_RISK")
        if raw >= self.DISCOURSE_THRESHOLD:
            flags.append("ACTIVE_CROSS_DISCOURSE")

        score = CSISScore(
            pair_id               = pair_id,
            outlet_a              = outlet_a,
            outlet_b              = outlet_b,
            cross_citations       = cross_citations,
            debates               = debates,
            shared_topics         = shared_topics,
            polarization_distance = pol_norm,
            raw_csis              = raw,
            flags                 = flags,
        )
        self.reg.csis_scores[pair_id] = score
        return score

    def rank_by_csis(self) -> List[Tuple[str, float]]:
        return sorted(
            [(k, v.csis) for k, v in self.reg.csis_scores.items()],
            key=lambda x: x[1], reverse=True,
        )

    def echo_chamber_pairs(self, threshold: float = 20.0) -> List[str]:
        return [k for k, v in self.reg.csis_scores.items() if v.csis < threshold]

    def active_discourse_pairs(self, threshold: float = 50.0) -> List[str]:
        return [k for k, v in self.reg.csis_scores.items() if v.csis >= threshold]


# ── Top-level MPSSEngine ──────────────────────────────────────────────────────

class MPSSEngine:
    """Unified engine facade combining drift, clustering, and CSIS."""

    def __init__(self, registry: MPSSRegistry) -> None:
        self.reg     = registry
        self.drift   = NarrativeDriftEngine(registry)
        self.cluster = ClusterMapper(registry)
        self.csis    = CSISEngine(registry)

    def rank_by_magnitude(self) -> List[Tuple[str, float]]:
        """Rank outlets by NPV magnitude — most extreme positions first."""
        return sorted(
            [(oid, o.npv.magnitude()) for oid, o in self.reg.outlets.items()],
            key=lambda x: x[1], reverse=True,
        )

    def mean_csis(self) -> float:
        if not self.reg.csis_scores:
            return 0.0
        vals = [s.csis for s in self.reg.csis_scores.values()]
        return round(sum(vals) / len(vals), 2)

    def summary(self) -> dict:
        return {
            **self.reg.summary(),
            "mean_csis":        self.mean_csis(),
            "echo_chambers":    len(self.csis.echo_chamber_pairs()),
            "active_discourse": len(self.csis.active_discourse_pairs()),
        }

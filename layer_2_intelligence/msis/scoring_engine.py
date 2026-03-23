"""
MSIS Scoring Engine — compute and query all MSIS scores from a populated registry.

All heavy computation stays here; models.py carries only data structures.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .models import (
    MSISRegistry,
    NCIScore, NASScore, CEWScore, MICScore,
    NCISeverity, NASSeverity, CredibilityBand,
)


@dataclass
class InfluenceEdge:
    """Directed influence relationship: outlet → topic."""
    source_id: str          # outlet_id
    target_id: str          # topic slug
    influence_score: float  # 0–100
    mechanism: str          # e.g. "NCI_COHERENCE+ANFE_CENTRALITY+KEY_AMPLIFIER"
    notes: str = ""


class MSISEngine:
    """Query and scoring interface over a populated MSISRegistry."""

    # ── cluster_id → canonical topic slug ──────────────────────────────────
    CLUSTER_TOPIC: Dict[str, str] = {
        "cluster_immigration": "immigration_enforcement",
        "cluster_climate":     "climate_science",
        "cluster_austerity":   "imf_austerity",
    }

    def __init__(self, registry: MSISRegistry) -> None:
        self.reg = registry

    # ── NCI ────────────────────────────────────────────────────────────────

    def compute_nci(self, cluster_id: str) -> NCIScore:
        """Return NCIScore for cluster, recomputing raw from components."""
        score = self.reg.nci_scores.get(cluster_id)
        if score is None:
            raise KeyError(f"No NCIScore for cluster '{cluster_id}'")
        raw = round(
            (score.message_similarity + score.timing_synchronicity
             + score.source_alignment + score.amplification_intensity) / 4, 2
        )
        score.raw_nci = raw
        score.severity = self._nci_severity(raw)
        return score

    @staticmethod
    def _nci_severity(v: float) -> NCISeverity:
        if v <= 20:  return NCISeverity.FRAGMENTED
        if v <= 50:  return NCISeverity.LOOSE
        if v <= 80:  return NCISeverity.COHERENT
        return NCISeverity.SYNCHRONIZED

    # ── NAS ────────────────────────────────────────────────────────────────

    def compute_nas(self, key: str) -> NASScore:
        """Return NASScore by composite key (e.g. 'fox_immigration')."""
        score = self.reg.nas_scores.get(key)
        if score is None:
            raise KeyError(f"No NASScore for key '{key}'")
        raw = round(
            (score.content_alignment + score.historical_consistency
             + score.affiliation_correlation) / 3, 2
        )
        score.raw_nas = raw
        score.severity = self._nas_severity(raw)
        return score

    @staticmethod
    def _nas_severity(v: float) -> NASSeverity:
        if v <= 20:  return NASSeverity.ATYPICAL
        if v <= 50:  return NASSeverity.MIXED
        if v <= 80:  return NASSeverity.ALIGNED
        return NASSeverity.STRONGLY_ALIGNED

    # ── CEW ────────────────────────────────────────────────────────────────

    def compute_cew(self, claim_id: str) -> CEWScore:
        """Return CEWScore for claim, recomputing Bayesian credibility."""
        score = self.reg.cew_scores.get(claim_id)
        if score is None:
            raise KeyError(f"No CEWScore for claim '{claim_id}'")
        raw = round(
            score.evidence_presence             * 0.25
            + score.citation_quality            * 0.20
            + min(score.corroboration_count * 10, 100) * 0.15
            + score.historical_accuracy         * 0.25
            + score.corrections_history         * 0.15,
            2,
        )
        score.credibility_score = raw
        score.band = self._cew_band(raw)
        return score

    @staticmethod
    def _cew_band(v: float) -> CredibilityBand:
        if v <= 25:  return CredibilityBand.VERY_LOW
        if v <= 50:  return CredibilityBand.LOW
        if v <= 75:  return CredibilityBand.MODERATE
        return CredibilityBand.HIGH

    # ── MIC ────────────────────────────────────────────────────────────────

    def compute_mic(self, topic: str) -> MICScore:
        """Return MICScore for topic, recomputing composite."""
        score = self.reg.mic_scores.get(topic)
        if score is None:
            raise KeyError(f"No MICScore for topic '{topic}'")
        raw = round(
            score.nci               * 0.25
            + score.nas             * 0.20
            + score.cew             * 0.20
            + score.ilm_mobilize    * 0.20
            + score.anfe_centrality * 0.15,
            2,
        )
        score.raw_mic = raw
        return score

    # ── Ranking & Filters ─────────────────────────────────────────────────

    def rank_by_mic(self) -> List[Tuple[str, float]]:
        """(topic, mic) sorted descending."""
        return sorted(
            [(t, s.mic) for t, s in self.reg.mic_scores.items()],
            key=lambda x: x[1],
            reverse=True,
        )

    def synchronized_narratives(self, threshold: float = 80.0) -> List[NCIScore]:
        """NCI scores at or above threshold (or severity == SYNCHRONIZED)."""
        return [
            s for s in self.reg.nci_scores.values()
            if s.raw_nci >= threshold or s.severity == NCISeverity.SYNCHRONIZED
        ]

    def coherent_and_above(self) -> List[NCIScore]:
        """Return all COHERENT or SYNCHRONIZED clusters."""
        above = {NCISeverity.COHERENT, NCISeverity.SYNCHRONIZED}
        return [s for s in self.reg.nci_scores.values() if s.severity in above]

    def strongly_aligned_sources(self, threshold: float = 80.0) -> List[NASScore]:
        """NAS scores at or above threshold."""
        return [s for s in self.reg.nas_scores.values() if s.nas >= threshold]

    def high_cognitive_impact_topics(self, threshold: float = 55.0) -> List[MICScore]:
        """MIC scores at or above threshold."""
        return [s for s in self.reg.mic_scores.values() if s.mic >= threshold]

    def low_credibility_claims(self, threshold: float = 50.0) -> List[CEWScore]:
        """CEW scores at or below threshold."""
        return [s for s in self.reg.cew_scores.values()
                if s.credibility_score <= threshold]

    def mean_mic(self) -> float:
        scores = [s.mic for s in self.reg.mic_scores.values()]
        return round(sum(scores) / len(scores), 2) if scores else 0.0

    def highest_mic(self) -> Optional[Tuple[str, float]]:
        ranked = self.rank_by_mic()
        return ranked[0] if ranked else None

    # ── Influence Map ──────────────────────────────────────────────────────

    def compute_influence_map(self) -> List[InfluenceEdge]:
        """
        Build outlet→topic InfluenceEdge pairs.

        Scoring formula (per pairing):
            influence = 0.40 * ANFE_centrality
                      + 0.35 * NCI_raw
                      + 0.25 * NAS_raw   (if NAS available for this pairing)

        An edge is emitted when the outlet appears in the cluster's key_amplifiers
        OR has a NAS record for that topic.
        """
        edges: List[InfluenceEdge] = []

        nci_map  = {cid: s.raw_nci               for cid, s in self.reg.nci_scores.items()}
        anfe_map = {cid: m.influencer_centrality  for cid, m in self.reg.anfe_metrics.items()}
        nas_map  = {k: s.nas                      for k, s in self.reg.nas_scores.items()}

        for outlet_id in self.reg.spav_vectors:
            for cluster_id, topic in self.CLUSTER_TOPIC.items():
                nci  = nci_map.get(cluster_id, 0.0)
                anfe = anfe_map.get(cluster_id, 0.0)

                # NAS key: "{outlet}_{topic}" (underscores, no hyphens)
                nas_key = f"{outlet_id}_{topic.replace('-', '_')}"
                nas = nas_map.get(nas_key, 0.0)

                amplifiers = self.reg.anfe_metrics.get(cluster_id)
                is_amp = bool(amplifiers and outlet_id in amplifiers.key_amplifiers)

                if nas == 0.0 and not is_amp:
                    continue  # insufficient data for this pairing

                mechanism = "NCI_COHERENCE+ANFE_CENTRALITY"
                if is_amp:
                    mechanism += "+KEY_AMPLIFIER"

                score = round(anfe * 0.40 + nci * 0.35 + nas * 0.25, 2)
                edges.append(InfluenceEdge(outlet_id, topic, score, mechanism))

        return sorted(edges, key=lambda e: e.influence_score, reverse=True)

    # ── Summary ────────────────────────────────────────────────────────────

    def summary(self) -> dict:
        ranked = self.rank_by_mic()
        return {
            "topics":    len(self.reg.mic_scores),
            "outlets":   len(self.reg.outlets),
            "claims":    len(self.reg.claims),
            "clusters":  len(self.reg.clusters),
            "highest_mic": ranked[0] if ranked else None,
            "mean_mic":  self.mean_mic(),
            "coherent_clusters": [
                s.cluster_id for s in self.coherent_and_above()
            ],
            "synchronized_clusters": [
                s.cluster_id for s in self.synchronized_narratives()
            ],
            "strongly_aligned_outlets": [
                s.outlet_id for s in self.strongly_aligned_sources()
            ],
            "low_credibility_claims": [
                s.claim_id for s in self.low_credibility_claims()
            ],
            "influence_map_edges": len(self.compute_influence_map()),
        }

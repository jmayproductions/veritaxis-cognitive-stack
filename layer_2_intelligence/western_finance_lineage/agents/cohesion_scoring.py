"""
CohesionScoringAgent (WFLS-008 / Agent 6)
===========================================
Master orchestrator agent that runs the BCIEngine and produces
system-level cohesion reports across institution clusters.

Primary task:
  - Score BCI for all pairs in the "Big Three" asset manager cluster
  - Produce cluster-level cohesion narrative
  - Identify the highest cohesion pairs for regulatory flagging
  - Feed scored results back to WFLSRegistry
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..bci_engine import BCIEngine, BCIReport
from ..models import BCIScore, WFLSRegistry


@dataclass
class ClusterCohesionReport:
    """Aggregated cohesion analysis for a group of institutions."""
    cluster_name: str
    institution_ids: List[str]
    pair_scores: List[BCIScore]           # all pairwise BCI scores
    mean_bci: float
    max_bci_pair: Optional[Tuple[str, str, float]]   # (a_id, b_id, bci)
    min_bci_pair: Optional[Tuple[str, str, float]]
    systemic_unity_pairs: List[Tuple[str, str, float]]   # BCI >= 81
    high_cohesion_pairs: List[Tuple[str, str, float]]    # BCI 51–80
    regulatory_flags: List[str]
    narrative: str


class CohesionScoringAgent:
    """
    System-level BCI orchestrator for WFLS-008.

    Runs BCIEngine across institution clusters, produces ranked reports,
    identifies the highest-risk cohesion pairs, and stores results in
    the WFLSRegistry for downstream consumption.

    Usage:
        agent = CohesionScoringAgent(registry)
        report = agent.score_cluster("Big Three", ["blackrock", "vanguard", "state_street"])
    """

    name = "CohesionScoringAgent"
    description = (
        "Orchestrates BCI scoring across institution clusters. "
        "Produces system-level cohesion reports identifying regulatory risk pairs."
    )
    data_sources = [
        "BCIEngine (computes from InstitutionProfile data)",
        "WFLSRegistry.institutions",
        "WFLSRegistry.bci_scores (pre-computed)",
    ]

    def __init__(
        self,
        registry: WFLSRegistry,
        primary_network_id: Optional[str] = None,
    ) -> None:
        self.registry = registry
        self.engine = BCIEngine(registry, primary_network_id)

    # ── Public API ─────────────────────────────────────

    def score_cluster(
        self,
        cluster_name: str,
        institution_ids: List[str],
        year: int = 2024,
        store_results: bool = True,
    ) -> ClusterCohesionReport:
        """
        Score all pairs in a cluster and produce a cohesion report.

        Args:
            cluster_name: Human-readable name for the cluster (e.g. "Big Three").
            institution_ids: List of institution IDs to score.
            year: Reference year.
            store_results: Whether to write new BCIScores to registry.

        Returns:
            ClusterCohesionReport with all pair scores + narrative.
        """
        pair_scores = self.engine.score_cluster(institution_ids, year)

        # Store new scores in registry
        if store_results:
            for score in pair_scores:
                if not self.registry.get_bci_for_pair(score.entity_a, score.entity_b):
                    self.registry.add_bci_score(score)

        # Compute derived metrics
        mean_bci = round(
            sum(s.bci for s in pair_scores) / len(pair_scores), 2
        ) if pair_scores else 0.0

        sorted_pairs = sorted(pair_scores, key=lambda s: s.bci, reverse=True)
        max_pair = (
            (sorted_pairs[0].entity_a, sorted_pairs[0].entity_b, sorted_pairs[0].bci)
            if sorted_pairs else None
        )
        min_pair = (
            (sorted_pairs[-1].entity_a, sorted_pairs[-1].entity_b, sorted_pairs[-1].bci)
            if sorted_pairs else None
        )

        systemic = [
            (s.entity_a, s.entity_b, s.bci)
            for s in pair_scores if s.bci >= 81
        ]
        high = [
            (s.entity_a, s.entity_b, s.bci)
            for s in pair_scores if 51 <= s.bci < 81
        ]

        flags = self._generate_flags(pair_scores, systemic)
        narrative = self._build_narrative(
            cluster_name, institution_ids, mean_bci, max_pair, systemic, high, flags
        )

        return ClusterCohesionReport(
            cluster_name=cluster_name,
            institution_ids=institution_ids,
            pair_scores=pair_scores,
            mean_bci=mean_bci,
            max_bci_pair=max_pair,
            min_bci_pair=min_pair,
            systemic_unity_pairs=systemic,
            high_cohesion_pairs=high,
            regulatory_flags=flags,
            narrative=narrative,
        )

    def score_big_three(self, year: int = 2024) -> ClusterCohesionReport:
        """Convenience method: score the 'Big Three' asset managers."""
        return self.score_cluster(
            "Big Three Asset Managers",
            ["blackrock", "vanguard", "state_street"],
            year,
        )

    def score_finance_media_nexus(self, year: int = 2024) -> ClusterCohesionReport:
        """Convenience method: score finance × media nexus."""
        ids = ["blackrock", "vanguard", "jpmorgan_chase", "goldman_sachs",
               "blackrock_media_convergence", "news_corp"]
        present = [i for i in ids if i in self.registry.institutions]
        return self.score_cluster("Finance-Media Nexus", present, year)

    def score_revolving_door_cluster(self, year: int = 2024) -> ClusterCohesionReport:
        """Score institutions with known revolving door relationships."""
        ids = ["goldman_sachs", "federal_reserve", "jpmorgan_chase"]
        present = [i for i in ids if i in self.registry.institutions]
        return self.score_cluster("Revolving Door Cluster", present, year)

    def top_risk_pairs(self, n: int = 5) -> List[BCIScore]:
        """Return top-N highest BCI pairs from registry (pre-computed + newly scored)."""
        return self.registry.get_top_bci_scores(n)

    def full_pair_report(
        self,
        entity_a_id: str,
        entity_b_id: str,
        year: int = 2024,
    ) -> BCIReport:
        """Full narrative BCI report for a specific pair."""
        return self.engine.full_report(entity_a_id, entity_b_id, year)

    def summary_table(
        self,
        institution_ids: Optional[List[str]] = None,
        year: int = 2024,
    ) -> List[Dict]:
        """
        Produce a summary table of all pairs.

        Returns list of dicts sortable by BCI:
          [{entity_a, entity_b, bci, interpretation, highest_driver}, ...]
        """
        ids = institution_ids or list(self.registry.institutions.keys())
        scores = self.engine.score_cluster(ids, year)
        return [
            {
                "entity_a": s.entity_a,
                "entity_b": s.entity_b,
                "bci": s.bci,
                "interpretation": s.interpretation.value,
                "highest_driver": s.highest_component.name,
            }
            for s in sorted(scores, key=lambda x: x.bci, reverse=True)
        ]

    # ── Veritaxis hook ─────────────────────────────────

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "wfls_cohesion_scoring",
            "name": self.name,
            "description": self.description,
            "capabilities": [
                "cluster_bci_scoring", "systemic_unity_detection",
                "regulatory_flag_generation", "bci_summary_table"
            ],
            "output_types": ["ClusterCohesionReport", "BCIScore", "BCIReport"],
            "layer": "layer_2_intelligence.western_finance_lineage",
        }

    # ── Private helpers ────────────────────────────────

    @staticmethod
    def _generate_flags(
        pair_scores: List[BCIScore],
        systemic_pairs: List[Tuple[str, str, float]],
    ) -> List[str]:
        flags: List[str] = []
        if systemic_pairs:
            flags.append(
                f"SYSTEMIC_UNITY detected: {len(systemic_pairs)} pair(s) scored ≥ 81. "
                "Antitrust and conflict-of-interest review recommended."
            )
        equity_dominated = [
            s for s in pair_scores if s.equity_overlap.raw_score >= 80
        ]
        if equity_dominated:
            flags.append(
                f"EQUITY_OVERLAP_DOMINANT: {len(equity_dominated)} pair(s) with equity "
                "overlap ≥ 80 — common ownership concern for market competition."
            )
        board_dominated = [
            s for s in pair_scores if s.board_interlocks.raw_score >= 75
        ]
        if board_dominated:
            flags.append(
                f"BOARD_INTERLOCK_DOMINANT: {len(board_dominated)} pair(s) with high "
                "board interlock — fiduciary independence at risk."
            )
        return flags

    @staticmethod
    def _build_narrative(
        cluster_name: str,
        ids: List[str],
        mean_bci: float,
        max_pair: Optional[Tuple[str, str, float]],
        systemic: List,
        high: List,
        flags: List[str],
    ) -> str:
        lines = [
            f"Cluster: {cluster_name} ({len(ids)} institutions).",
            f"Mean BCI: {mean_bci:.1f}/100.",
        ]
        if max_pair:
            lines.append(
                f"Highest cohesion pair: {max_pair[0]} ↔ {max_pair[1]} (BCI={max_pair[2]:.1f})."
            )
        if systemic:
            lines.append(f"Systemic unity pairs: {len(systemic)}.")
        if high:
            lines.append(f"High cohesion pairs: {len(high)}.")
        lines.extend(flags)
        return " ".join(lines)

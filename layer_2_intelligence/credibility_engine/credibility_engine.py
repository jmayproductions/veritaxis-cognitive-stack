"""
Credibility Engine (Aggregator)
================================

Combines all credibility sub-scores into a single composite
credibility score per source.

Score = (0.30 * contradiction_rate_inverse)
      + (0.25 * bias_history_inverse)
      + (0.20 * citation_trust)
      + (0.15 * correction_history)
      + (0.10 * funding_transparency)
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger("veritaxis.credibility.engine")

from core.credibility_engine.source_history_tracker import SourceHistoryTracker, SourceProfile
from core.credibility_engine.contradiction_metrics import ContradictionMetrics
from core.credibility_engine.citation_network import CitationNetwork
from core.credibility_engine.funding_analysis import FundingAnalysis


@dataclass
class CredibilityScore:
    """Composite credibility score for a source."""
    source_name: str
    overall_score: float
    contradiction_rate_inverse: float
    bias_history_inverse: float
    citation_trust: float
    correction_history_score: float
    funding_transparency: float
    state_affiliated: bool
    detail: Dict[str, Any] = field(default_factory=dict)


# Weights
W_CONTRADICTION = 0.30
W_BIAS = 0.25
W_CITATION = 0.20
W_CORRECTION = 0.15
W_FUNDING = 0.10


class CredibilityEngine:
    """
    Computes composite credibility scores for any source.
    """

    def __init__(
        self,
        history_tracker: Optional[SourceHistoryTracker] = None,
        contradiction_metrics: Optional[ContradictionMetrics] = None,
        citation_network: Optional[CitationNetwork] = None,
        funding_analysis: Optional[FundingAnalysis] = None,
    ):
        self.history = history_tracker or SourceHistoryTracker()
        self.contradictions = contradiction_metrics or ContradictionMetrics()
        self.citations = citation_network or CitationNetwork()
        self.funding = funding_analysis or FundingAnalysis()
        logger.info("CredibilityEngine initialised")

    def score_source(self, source_name: str) -> CredibilityScore:
        """Compute the full credibility score for a source."""
        # 1. Contradiction rate inverse
        contradiction_rate = self.contradictions.get_contradiction_rate(source_name)
        contradiction_inv = 1.0 - min(contradiction_rate, 1.0)

        # 2. Bias history inverse (from source profile accuracy)
        profile = self.history.get_profile(source_name)
        if profile:
            bias_inv = profile.accuracy_rate  # 0–1, higher = less biased
        else:
            bias_inv = 0.5  # neutral default

        # 3. Citation trust (PageRank)
        trust_scores = self.citations.citation_trust_scores()
        citation_trust = trust_scores.get(source_name, 0.3)

        # 4. Correction history
        if profile and profile.total_publications > 0:
            correction_score = 1.0 - min(profile.correction_rate, 1.0)
        else:
            correction_score = 0.5

        # 5. Funding transparency
        funding_score = self.funding.get_score(source_name)

        # Composite
        overall = (
            W_CONTRADICTION * contradiction_inv
            + W_BIAS * bias_inv
            + W_CITATION * citation_trust
            + W_CORRECTION * correction_score
            + W_FUNDING * funding_score
        )

        return CredibilityScore(
            source_name=source_name,
            overall_score=round(overall, 3),
            contradiction_rate_inverse=round(contradiction_inv, 3),
            bias_history_inverse=round(bias_inv, 3),
            citation_trust=round(citation_trust, 3),
            correction_history_score=round(correction_score, 3),
            funding_transparency=round(funding_score, 3),
            state_affiliated=self.funding.is_state_affiliated(source_name),
            detail={
                "contradiction_rate": round(contradiction_rate, 3),
                "correction_rate": profile.correction_rate if profile else 0,
                "total_publications": profile.total_publications if profile else 0,
            },
        )

    def score_batch(self, source_names: List[str]) -> List[CredibilityScore]:
        return [self.score_source(s) for s in source_names]

    def score_all_known(self) -> List[CredibilityScore]:
        """Score every source the system has seen."""
        sources = set()
        for p in self.history.get_all_profiles():
            sources.add(p.source_name)
        for p in self.funding.get_all_profiles():
            sources.add(p.source_name)
        return self.score_batch(list(sources))

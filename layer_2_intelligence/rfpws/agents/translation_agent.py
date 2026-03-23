"""
TranslationAgent — Computes Cross-Reality Translation Gap (CRTG) between group pairs.
Measures the inability of groups to understand each other — explains why debates fail.
"""

from typing import List
from ..schemas import (
    ClusterAnalysis,
    BeliefDivergenceScore,
    CrossRealityTranslationGap,
    TranslationAnalysis,
)


class TranslationAgent:
    """
    Computes CRTG (Cross-Reality Translation Gap) for pairs of belief clusters.

    Formula: CRTG = (LanguageMismatch + FrameMismatch + ValueMismatch + TrustGap) / 4
    Range: 0.0 (perfect translation) to 1.0 (complete breakdown)
    """

    def compute_crtg(
        self,
        group_a_id: str,
        group_b_id: str,
        language_mismatch: float,
        frame_mismatch: float,
        value_mismatch: float,
        trust_gap: float
    ) -> CrossRealityTranslationGap:
        """
        Compute Cross-Reality Translation Gap between two groups.

        Args:
            group_a_id: Identifier of first group
            group_b_id: Identifier of second group
            language_mismatch: Different words used for same concepts (0.0–1.0)
            frame_mismatch: Different conceptual frames for interpreting events (0.0–1.0)
            value_mismatch: Different foundational values (0.0–1.0)
            trust_gap: Baseline distrust between the groups (0.0–1.0)

        Returns:
            CrossRealityTranslationGap with crtg_score and breakdown reason.
        """
        crtg_score = (language_mismatch + frame_mismatch + value_mismatch + trust_gap) / 4.0
        crtg_score = max(0.0, min(1.0, crtg_score))

        if crtg_score > 0.8:
            reason = "Complete communication breakdown — groups use incompatible languages, frames, and values"
        elif crtg_score > 0.5:
            reason = "Significant translation gap — debates end in frustration without productive exchange"
        elif crtg_score > 0.3:
            reason = "Bridgeable gap — communication difficult but possible with skilled mediation"
        else:
            reason = "Minor gap — communication possible with modest effort"

        return CrossRealityTranslationGap(
            crtg_score=crtg_score,
            group_a_id=group_a_id,
            group_b_id=group_b_id,
            language_mismatch=language_mismatch,
            frame_mismatch=frame_mismatch,
            value_mismatch=value_mismatch,
            trust_gap=trust_gap,
            communication_breakdown_reason=reason
        )

    def analyze(
        self,
        clusters: ClusterAnalysis,
        pairwise_bds: List[BeliefDivergenceScore]
    ) -> TranslationAnalysis:
        """
        Compute CRTG for all group pairs based on their BDS scores.

        CRTG components are inferred from BDS scores when no explicit
        language/frame/value data is available.

        Args:
            clusters: ClusterAnalysis (used for context only)
            pairwise_bds: List of BeliefDivergenceScore from DivergenceAgent

        Returns:
            TranslationAnalysis with pairwise CRTG scores and aggregate gap.
        """
        pairwise: List[CrossRealityTranslationGap] = []

        for bds in pairwise_bds:
            score = bds.bds_score
            # Infer CRTG components from BDS divergence score
            # Groups with different beliefs naturally develop different language,
            # frames, and values. Trust is inversely related to divergence.
            crtg = self.compute_crtg(
                group_a_id=bds.group_a_id,
                group_b_id=bds.group_b_id,
                language_mismatch=score * 0.9,
                frame_mismatch=score * 0.95,
                value_mismatch=score,
                trust_gap=score * 0.85
            )
            pairwise.append(crtg)

        avg_gap = sum(c.crtg_score for c in pairwise) / len(pairwise) if pairwise else 0.0
        breakdown = avg_gap > 0.8

        return TranslationAnalysis(
            pairwise_crtg=pairwise,
            average_gap=avg_gap,
            full_communication_breakdown=breakdown
        )

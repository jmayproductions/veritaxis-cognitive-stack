"""
ConvergenceAgent — Computes Reality Convergence Score (RCS) per group pair.
Measures how close two reality clusters are to shared understanding.
Finds the alignment paths most likely to succeed.
"""

from typing import List, Dict, Optional, Tuple
from ..schemas import (
    RealityConvergenceScore,
    ConvergenceAnalysis,
    ConvergencePathType,
)


class ConvergenceAgent:
    """
    Computes RCS (Reality Convergence Score) for each pair of belief groups.

    Formula: RCS = 1.0 - (rfi_score + crtg_score) / 2
    Range: 0.0 (total fracture) to 1.0 (fully convergent)

    Alignment difficulty thresholds:
    - trivial  (RCS ≥ 0.70): groups can engage directly
    - moderate (RCS ≥ 0.50): bridge narrative needed
    - hard     (RCS ≥ 0.30): professional mediation required
    - extreme  (RCS < 0.30): convergence not viable short-term
    """

    def compute_rcs(
        self,
        group_a_id: str,
        group_b_id: str,
        rfi_score: float,
        crtg_score: float
    ) -> RealityConvergenceScore:
        """
        Compute RCS for a single group pair.

        Args:
            group_a_id: Identifier of first group
            group_b_id: Identifier of second group
            rfi_score: Reality Fracture Index for this pair (0.0–1.0, from RFPWS)
            crtg_score: Cross-Reality Translation Gap for this pair (0.0–1.0, from RFPWS)

        Returns:
            RealityConvergenceScore with rcs_score, difficulty, and convergence path.
        """
        rcs_score = max(0.0, min(1.0, 1.0 - (rfi_score + crtg_score) / 2.0))

        if rcs_score >= 0.70:
            difficulty = "trivial"
            path = ConvergencePathType.DIRECT
        elif rcs_score >= 0.50:
            difficulty = "moderate"
            path = ConvergencePathType.NARRATIVE_BRIDGE
        elif rcs_score >= 0.30:
            difficulty = "hard"
            path = ConvergencePathType.MEDIATED
        else:
            difficulty = "extreme"
            path = ConvergencePathType.IMPOSSIBLE

        return RealityConvergenceScore(
            rcs_score=rcs_score,
            group_a_id=group_a_id,
            group_b_id=group_b_id,
            rfi_component=1.0 - rfi_score,
            crtg_component=1.0 - crtg_score,
            alignment_difficulty=difficulty,
            convergence_path=path
        )

    def analyze(self, convergence_inputs: List[Dict]) -> ConvergenceAnalysis:
        """
        Compute RCS for all group pairs.

        Args:
            convergence_inputs: List of dicts with keys:
                - group_a (str): first group ID
                - group_b (str): second group ID
                - rfi (float): Reality Fracture Index for this pair (0.0–1.0)
                - crtg (float): Cross-Reality Translation Gap (0.0–1.0)

        Returns:
            ConvergenceAnalysis with all pairwise RCS scores, average, and best pair.
        """
        pairwise: List[RealityConvergenceScore] = []
        for inp in convergence_inputs:
            rcs = self.compute_rcs(
                inp["group_a"],
                inp["group_b"],
                inp["rfi"],
                inp["crtg"]
            )
            pairwise.append(rcs)

        if not pairwise:
            return ConvergenceAnalysis(
                pairwise_rcs=[],
                average_rcs=0.0,
                best_convergence_pair=None,
                convergence_paths={}
            )

        avg_rcs = sum(r.rcs_score for r in pairwise) / len(pairwise)
        best = max(pairwise, key=lambda r: r.rcs_score)
        best_pair: Optional[Tuple[str, str]] = (best.group_a_id, best.group_b_id)

        paths = {
            f"{r.group_a_id}|{r.group_b_id}": r.convergence_path.value
            for r in pairwise
        }

        return ConvergenceAnalysis(
            pairwise_rcs=pairwise,
            average_rcs=avg_rcs,
            best_convergence_pair=best_pair,
            convergence_paths=paths
        )

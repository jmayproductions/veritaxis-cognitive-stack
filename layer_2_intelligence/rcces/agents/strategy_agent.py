"""
StrategyAgent — Designs convergence strategies based on all RCCES analysis outputs.
Selects the optimal path to bring fractured realities closer together.
Accounts for risk, consensus, bridge viability, and group receptivity.
"""

from typing import List
from ..schemas import (
    ConvergenceAnalysis,
    BridgeAnalysis,
    ConsensusAnalysis,
    RiskAnalysis,
    StrategyReport,
)


class StrategyAgent:
    """
    Selects and designs the optimal convergence strategy.

    Decision logic (evaluated in priority order):
    1. de_escalation_first    — if overall risk ≥ 0.70 (too dangerous to converge now)
    2. consensus_first        — if average consensus > 0.40 (strong shared ground exists)
    3. narrative_bridge       — if viable bridge narratives exist (messages can connect)
    4. incentive_alignment    — if avg RCS ≥ 0.50 (groups close enough to align on interests)
    5. long_term_exposure     — fallback (deep fracture, slow trust-building required)
    """

    def recommend_strategy(
        self,
        convergence: ConvergenceAnalysis,
        bridge: BridgeAnalysis,
        consensus: ConsensusAnalysis,
        risk: RiskAnalysis
    ) -> StrategyReport:
        """
        Select the optimal convergence strategy based on all component analyses.

        Args:
            convergence: ConvergenceAnalysis — RCS scores and alignment paths
            bridge: BridgeAnalysis — viable bridge narratives
            consensus: ConsensusAnalysis — mapped shared ground
            risk: RiskAnalysis — escalation risks per group

        Returns:
            StrategyReport with recommended_strategy, priority_actions, and difficulty.
        """
        overall_risk = risk.overall_escalation_risk
        avg_consensus = consensus.average_consensus_score
        viable_bridges = bridge.viable_narratives
        avg_rcs = convergence.average_rcs

        shared_topics_str = ", ".join(consensus.global_consensus_topics[:3])

        if overall_risk >= 0.70:
            strategy = "de_escalation_first"
            actions: List[str] = [
                "Pause direct cross-group contact — de-escalate before convergence",
                "Reduce emotional temperature through neutral, non-confrontational messaging",
                "Identify and neutralize the primary escalation triggers"
            ]
            difficulty = "critical"

        elif avg_consensus > 0.40:
            strategy = "consensus_first"
            consensus_anchor = shared_topics_str or "identified shared concerns"
            actions = [
                f"Lead with shared ground: {consensus_anchor}",
                "Build momentum on agreed points before addressing divergence",
                "Use consensus touchpoints as anchor for broader alignment"
            ]
            difficulty = "moderate"

        elif viable_bridges > 0:
            strategy = "narrative_bridge"
            best = bridge.best_narrative or "Craft neutral framing around shared facts"
            actions = [
                "Deploy bridge narratives that avoid identity triggers",
                "Focus messaging on shared concerns and incentives — not contested beliefs",
                best
            ]
            difficulty = "hard"

        elif avg_rcs >= 0.50:
            strategy = "incentive_alignment"
            actions = [
                "Identify shared economic or social incentives as convergence anchors",
                "Frame alignment as mutual benefit, not compromise or defeat",
                "Use third-party validators trusted by both groups"
            ]
            difficulty = "moderate"

        else:
            strategy = "long_term_exposure"
            actions = [
                "Short-term convergence is not feasible — invest in long-term trust building",
                "Cross-group exposure through neutral shared activities (not debates)",
                "Institutional credibility rebuilding required before direct engagement"
            ]
            difficulty = "extreme"

        return StrategyReport(
            recommended_strategy=strategy,
            priority_actions=actions,
            estimated_difficulty=difficulty
        )

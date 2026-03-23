"""
OrchestratorAgent — Synthesizes all RCCES component analyses into the final
Reality Convergence Intelligence Report (RCIR).

This is the RCCES equivalent of RFPWS's FusionAgent — the final synthesis layer
that maps the complete convergence battlefield and outputs an actionable report.
"""

from datetime import datetime
from typing import List
from ..schemas import (
    ConvergenceAnalysis,
    BridgeAnalysis,
    ConsensusAnalysis,
    TransitionAnalysis,
    RiskAnalysis,
    StrategyReport,
    ConvergenceReport,
)


class OrchestratorAgent:
    """
    Synthesizes all RCCES agent outputs into the final ConvergenceReport.

    The RCIR answers:
    - Can these groups be brought toward alignment?
    - Where do they already agree (CSM)?
    - What messages can bridge them (BNV)?
    - Who can be moved and when (BTP)?
    - What will backfire (CER)?
    - What's the optimal strategy?
    """

    def synthesize(
        self,
        query: str,
        convergence: ConvergenceAnalysis,
        bridge: BridgeAnalysis,
        consensus: ConsensusAnalysis,
        transition: TransitionAnalysis,
        risk: RiskAnalysis,
        strategy: StrategyReport
    ) -> ConvergenceReport:
        """
        Synthesize all component analyses into the final RCIR.

        Args:
            query: The original topic or conflict being analyzed
            convergence: ConvergenceAnalysis — RCS per group pair
            bridge: BridgeAnalysis — cross-reality bridge narratives
            consensus: ConsensusAnalysis — shared ground surfaces
            transition: TransitionAnalysis — per-group belief shift probability
            risk: RiskAnalysis — per-group escalation risk
            strategy: StrategyReport — recommended convergence approach

        Returns:
            ConvergenceReport (RCIR) with the full convergence picture.
        """
        overall_rcs = convergence.average_rcs

        if overall_rcs >= 0.70:
            feasibility = "high"
        elif overall_rcs >= 0.50:
            feasibility = "moderate"
        elif overall_rcs >= 0.30:
            feasibility = "low"
        else:
            feasibility = "critical"

        # Top findings
        findings: List[str] = [
            f"Reality Convergence Score: {overall_rcs * 100:.1f}/100 — "
            f"convergence feasibility: {feasibility}",
            f"{len(convergence.pairwise_rcs)} group pair(s) analyzed for alignment potential",
        ]

        if convergence.best_convergence_pair:
            a, b = convergence.best_convergence_pair
            findings.append(f"Most alignable pair: '{a}' and '{b}'")

        if consensus.global_consensus_topics:
            topics_str = ", ".join(f"'{t}'" for t in consensus.global_consensus_topics[:3])
            findings.append(f"Shared ground identified: {topics_str}")
        elif consensus.average_consensus_score > 0.0:
            findings.append(f"Minimal shared ground detected — consensus score: "
                            f"{consensus.average_consensus_score * 100:.1f}/100")

        if bridge.viable_narratives > 0:
            findings.append(
                f"{bridge.viable_narratives} viable bridge narrative(s) identified — "
                f"cross-reality messaging is possible"
            )

        if risk.overall_escalation_risk >= 0.70:
            findings.append(
                f"CRITICAL RISK: Escalation risk is {risk.overall_escalation_risk * 100:.1f}/100 — "
                f"de-escalation required before any convergence attempt"
            )
        elif risk.overall_escalation_risk >= 0.50:
            findings.append(
                f"Elevated escalation risk: {risk.overall_escalation_risk * 100:.1f}/100 — "
                f"monitor group '{risk.highest_risk_group}' closely"
            )

        if transition.most_receptive_group:
            btp = transition.per_group_btp.get(transition.most_receptive_group)
            if btp:
                findings.append(
                    f"Most receptive group: '{transition.most_receptive_group}' — "
                    f"transition probability: {btp.transition_probability * 100:.1f}%"
                )

        # Convergence roadmap = strategy actions + strategy metadata
        roadmap: List[str] = list(strategy.priority_actions)
        roadmap.append(
            f"Strategy: {strategy.recommended_strategy.replace('_', ' ').title()}"
        )
        roadmap.append(f"Estimated difficulty: {strategy.estimated_difficulty}")

        return ConvergenceReport(
            query=query,
            overall_rcs=overall_rcs,
            convergence_feasibility=feasibility,
            convergence=convergence,
            bridge=bridge,
            consensus=consensus,
            transition=transition,
            risk=risk,
            strategy=strategy,
            top_findings=findings,
            convergence_roadmap=roadmap,
            timestamp=datetime.utcnow().isoformat()
        )

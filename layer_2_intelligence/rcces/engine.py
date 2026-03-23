"""
RCCESEngine — Reality Convergence & Consensus Engineering System
Module #67 of the Veritaxis Cognitive Stack

The engine that drives a fractured information landscape toward convergence.
Orchestrates the full 7-agent pipeline:
    ConsensusAgent → BridgeAgent → ConvergenceAgent →
    TransitionAgent → RiskAgent → StrategyAgent → OrchestratorAgent

Output: ConvergenceReport (RCIR — Reality Convergence Intelligence Report)
"""

from typing import Dict, List, Optional

from .schemas import ConvergenceReport, RCCESConfig
from .agents import (
    ConvergenceAgent,
    BridgeAgent,
    ConsensusAgent,
    TransitionAgent,
    RiskAgent,
    StrategyAgent,
    OrchestratorAgent,
)


class RCCESEngine:
    """
    Main engine for the Reality Convergence & Consensus Engineering System.

    Integrates with:
    - RFPWS: provides RFI (Reality Fracture Index) scores per group pair
    - CIVWS: provides narrative validation signals
    - CIBFS: provides belief model data for transition probabilities

    Standalone usage: pass group_data directly with default RFI values.
    """

    def __init__(self, config: Optional[RCCESConfig] = None) -> None:
        self.config = config or RCCESConfig()
        self.convergence_agent = ConvergenceAgent()
        self.bridge_agent = BridgeAgent()
        self.consensus_agent = ConsensusAgent()
        self.transition_agent = TransitionAgent()
        self.risk_agent = RiskAgent()
        self.strategy_agent = StrategyAgent()
        self.orchestrator = OrchestratorAgent()

    def convergence_plan(
        self,
        query: str,
        group_data: List[Dict],
        rfi_score: float = 0.5,
        pairwise_crtg_scores: Optional[List[Dict]] = None
    ) -> ConvergenceReport:
        """
        Run the full RCCES pipeline and produce a Reality Convergence Intelligence Report.

        Pipeline:
        1. ConsensusAgent  — map shared ground across all group pairs
        2. BridgeAgent     — generate cross-reality bridge narratives
        3. ConvergenceAgent — compute RCS per pair (using consensus as CRTG proxy)
        4. TransitionAgent — compute BTP for each group
        5. RiskAgent       — compute CER for each group
        6. StrategyAgent   — select optimal convergence strategy
        7. OrchestratorAgent — synthesize the final RCIR

        Args:
            query: The topic, conflict, or information battlefield being analyzed
            group_data: List of group dicts with keys:
                - id (str): group identifier
                - beliefs (List[str]): core belief statements
                - concerns (List[str]): concerns/fears
                - incentives (List[str]): material interests/motivations
                - receptivity (float, default 0.5): openness to new information
                - openness (float, default 0.5): openness to worldview change
                - social_pressure (float, default 0.5): in-group conformity pressure
                - identity_threat (float, default 0.5): identity threat sensitivity
                - outgroup_hostility (float, default 0.5): hostility toward other groups
                - emotional_temperature (float, default 0.5): current emotional charge
            rfi_score: Global RFI to use when RFPWS integration is not available (0.0–1.0)
            pairwise_crtg_scores: Optional list of dicts with per-pair CRTG overrides:
                [{"group_a": str, "group_b": str, "crtg": float}]

        Returns:
            ConvergenceReport (RCIR) with the full convergence picture and roadmap.
        """
        # Stage 1: Map consensus surfaces
        consensus = self.consensus_agent.analyze(group_data)

        # Stage 2: Generate bridge narratives from consensus surfaces
        bridge = self.bridge_agent.analyze(consensus.consensus_surfaces)

        # Stage 3: Build convergence inputs for each group pair
        ids = [g["id"] for g in group_data]
        convergence_inputs: List[Dict] = []

        crtg_lookup: Dict[str, float] = {}
        if pairwise_crtg_scores:
            for entry in pairwise_crtg_scores:
                key = f"{entry['group_a']}|{entry['group_b']}"
                crtg_lookup[key] = entry["crtg"]

        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a_id, b_id = ids[i], ids[j]
                key = f"{a_id}|{b_id}"

                if key in crtg_lookup:
                    crtg = crtg_lookup[key]
                else:
                    # Derive CRTG from consensus score: low consensus = high translation gap
                    pair_surface = next(
                        (s for s in consensus.consensus_surfaces
                         if s.group_a_id == a_id and s.group_b_id == b_id),
                        None
                    )
                    crtg = 1.0 - (pair_surface.consensus_score if pair_surface else 0.5)

                convergence_inputs.append({
                    "group_a": a_id,
                    "group_b": b_id,
                    "rfi": rfi_score,
                    "crtg": crtg
                })

        convergence = self.convergence_agent.analyze(convergence_inputs)

        # Stage 4: Model belief transition probabilities
        transition = self.transition_agent.analyze(group_data, target_belief="convergence")

        # Stage 5: Assess escalation risks
        risk = self.risk_agent.analyze(group_data)

        # Stage 6: Select optimal strategy
        strategy = self.strategy_agent.recommend_strategy(
            convergence, bridge, consensus, risk
        )

        # Stage 7: Synthesize the final RCIR
        report = self.orchestrator.synthesize(
            query=query,
            convergence=convergence,
            bridge=bridge,
            consensus=consensus,
            transition=transition,
            risk=risk,
            strategy=strategy
        )

        return report

    def quick_plan(
        self,
        query: str,
        group_a_beliefs: List[str],
        group_b_beliefs: List[str]
    ) -> Dict:
        """
        Fast two-group convergence scan using only belief lists.
        Uses neutral default scores for all psychographic parameters.

        Args:
            query: Topic or conflict being analyzed
            group_a_beliefs: Core belief strings for group A
            group_b_beliefs: Core belief strings for group B

        Returns:
            Dict with keys: query, rcs_score, rcs_display, feasibility, strategy, top_findings
        """
        group_data = [
            {
                "id": "group_a",
                "beliefs": group_a_beliefs,
                "concerns": [],
                "incentives": [],
                "receptivity": 0.5,
                "openness": 0.5,
                "social_pressure": 0.5,
                "identity_threat": 0.5,
                "outgroup_hostility": 0.5,
                "emotional_temperature": 0.5
            },
            {
                "id": "group_b",
                "beliefs": group_b_beliefs,
                "concerns": [],
                "incentives": [],
                "receptivity": 0.5,
                "openness": 0.5,
                "social_pressure": 0.5,
                "identity_threat": 0.5,
                "outgroup_hostility": 0.5,
                "emotional_temperature": 0.5
            }
        ]

        report = self.convergence_plan(query, group_data)

        return {
            "query": query,
            "rcs_score": report.overall_rcs,
            "rcs_display": round(report.overall_rcs * 100, 1),
            "feasibility": report.convergence_feasibility,
            "strategy": report.strategy.recommended_strategy,
            "top_findings": report.top_findings
        }

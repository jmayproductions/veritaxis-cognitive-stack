"""
Reality Fracture & Perception Warfare System (RFPWS) - Main Engine

Orchestrates the 7-agent swarm to produce the Reality Fracture Intelligence Report (RFIR).
Maps parallel realities, belief bubbles, and perception segmentation across populations.

Integration points:
- CSIADS: Crowd signal input
- CIVWS: Validated signal weighting
- CIBFS: Belief model anchoring
- CMES: Narrative competition layer
- AIDDS: Deception overlay
- GTRVS: Ground truth anchoring
"""

from typing import List, Dict, Optional
from .schemas import (
    RealityFractureReport,
    RFPWSConfig,
    PerceptionWarfareArchetype,
)
from .agents.cluster_agent import ClusterAgent
from .agents.divergence_agent import DivergenceAgent
from .agents.isolation_agent import IsolationAgent
from .agents.manipulation_agent import ManipulationAgent
from .agents.translation_agent import TranslationAgent
from .agents.stability_agent import StabilityAgent
from .agents.fusion_agent import FusionAgent


class RFPWSEngine:
    """
    Reality Fracture & Perception Warfare System engine.

    Runs the full 7-agent pipeline:
    1. ClusterAgent   — Identify distinct belief groups
    2. DivergenceAgent — Compute BDS + RFI
    3. IsolationAgent  — Compute IIS per cluster
    4. ManipulationAgent — Compute PMS + detect warfare archetypes
    5. TranslationAgent  — Compute CRTG between groups
    6. StabilityAgent    — Compute RSS_reality per cluster
    7. FusionAgent       — Synthesize final RFIR

    Output: RealityFractureReport (RFIR)
    """

    def __init__(self, config: Optional[RFPWSConfig] = None):
        """
        Initialize the RFPWS engine.

        Args:
            config: RFPWSConfig or None (uses defaults)
        """
        self.config = config or RFPWSConfig()

        self.cluster_agent = ClusterAgent()
        self.divergence_agent = DivergenceAgent()
        self.isolation_agent = IsolationAgent()
        self.manipulation_agent = ManipulationAgent()
        self.translation_agent = TranslationAgent()
        self.stability_agent = StabilityAgent()
        self.fusion_agent = FusionAgent()

    def analyze(
        self,
        query: str,
        group_data: List[Dict],
        narrative_distance: float = 0.5,
        emotional_polarization: float = 0.5
    ) -> RealityFractureReport:
        """
        Run full RFPWS analysis pipeline.

        Args:
            query: The topic or event being analyzed
            group_data: List of group descriptor dicts with keys:
                - id (str): group identifier
                - beliefs (List[str]): core belief statements
                - platforms (Dict[str, float]): platform → usage weight
                - emotions (List[str]): dominant emotional states
                - size (int): approximate group population
                - ideology_tags (List[str]): ideological labels
                - label (str, optional): human-readable name
            narrative_distance: How differently groups frame events (0.0–1.0)
            emotional_polarization: Emotional charge separating groups (0.0–1.0)

        Returns:
            RealityFractureReport (RFIR) — the complete perception battlefield map.
        """
        # Stage 1: Identify belief clusters
        clusters = self.cluster_agent.identify_clusters(group_data)

        # Stage 2: Compute divergence (BDS + RFI)
        divergence = self.divergence_agent.analyze(
            clusters,
            narrative_distance=narrative_distance,
            emotional_polarization=emotional_polarization
        )

        # Stage 3: Compute information isolation per cluster
        isolation = self.isolation_agent.analyze(clusters)

        # Stage 4: Detect perception manipulation + warfare archetypes
        manipulation = self.manipulation_agent.analyze(clusters, isolation)

        # Stage 5: Compute cross-reality translation gaps
        translation = self.translation_agent.analyze(clusters, divergence.pairwise_bds)

        # Stage 6: Compute reality stability per cluster
        stability = self.stability_agent.analyze(clusters, isolation)

        # Stage 7: Fuse into final RFIR
        report = self.fusion_agent.synthesize(
            query=query,
            clusters=clusters,
            divergence=divergence,
            isolation=isolation,
            manipulation=manipulation,
            translation=translation,
            stability=stability
        )

        return report

    def quick_scan(
        self,
        query: str,
        group_a_beliefs: List[str],
        group_b_beliefs: List[str]
    ) -> Dict:
        """
        Fast two-group reality scan.

        Args:
            query: Topic being analyzed
            group_a_beliefs: List of core belief strings for group A
            group_b_beliefs: List of core belief strings for group B

        Returns:
            Dict with: query, rfi_score (0.0–1.0), rfi_display (0–100),
                       fracture_level, belief_divergence, top_findings
        """
        group_data = [
            {
                "id": "group_a",
                "label": "Group A",
                "beliefs": group_a_beliefs,
                "platforms": {"platform_a": 0.8},
                "emotions": ["conviction"],
                "size": 100,
                "ideology_tags": []
            },
            {
                "id": "group_b",
                "label": "Group B",
                "beliefs": group_b_beliefs,
                "platforms": {"platform_b": 0.8},
                "emotions": ["conviction"],
                "size": 100,
                "ideology_tags": []
            }
        ]
        report = self.analyze(query, group_data)
        return {
            "query": query,
            "rfi_score": report.overall_rfi,
            "rfi_display": round(report.overall_rfi * 100, 1),
            "fracture_level": report.fracture_level.value,
            "belief_divergence": report.divergence.rfi.belief_divergence,
            "top_findings": report.top_findings
        }

    def detect_warfare_patterns(self, report: RealityFractureReport) -> List[PerceptionWarfareArchetype]:
        """
        Extract all detected Perception Warfare Archetypes from a report.

        Args:
            report: RealityFractureReport from analyze()

        Returns:
            List of active PerceptionWarfareArchetype enums.
        """
        return report.detected_archetypes

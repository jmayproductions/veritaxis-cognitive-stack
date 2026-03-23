"""
FusionAgent — Synthesizes all RFPWS components into the final Reality Fracture Intelligence Report (RFIR).
Outputs the complete reality map of fractured population perception.
"""

from datetime import datetime
from typing import List
from ..schemas import (
    ClusterAnalysis,
    DivergenceAnalysis,
    IsolationAnalysis,
    ManipulationAnalysis,
    TranslationAnalysis,
    StabilityAnalysis,
    RealityFractureReport,
    PerceptionWarfareArchetype,
)


class FusionAgent:
    """
    Fuses all RFPWS agent outputs into the final Reality Fracture Intelligence Report.

    The RFIR is the complete perception battlefield map:
    - How many realities exist
    - How far apart they are (RFI, BDS)
    - How isolated each bubble is (IIS)
    - How each is being manipulated (PMS)
    - Whether cross-group communication is possible (CRTG)
    - How stable each reality is (RSS_reality)
    - Which warfare archetypes are active
    - Where intervention is possible
    """

    def synthesize(
        self,
        query: str,
        clusters: ClusterAnalysis,
        divergence: DivergenceAnalysis,
        isolation: IsolationAnalysis,
        manipulation: ManipulationAnalysis,
        translation: TranslationAnalysis,
        stability: StabilityAnalysis
    ) -> RealityFractureReport:
        """
        Synthesize all component analyses into the final RFIR.

        Args:
            query: The original query/topic being analyzed
            clusters: ClusterAnalysis — identified belief groups
            divergence: DivergenceAnalysis — RFI and pairwise BDS
            isolation: IsolationAnalysis — per-cluster IIS scores
            manipulation: ManipulationAnalysis — per-cluster PMS + archetypes
            translation: TranslationAnalysis — pairwise CRTG scores
            stability: StabilityAnalysis — per-cluster RSS_reality scores

        Returns:
            RealityFractureReport (RFIR) with complete reality map.
        """
        overall_rfi = divergence.rfi.rfi_score
        fracture_level = divergence.rfi.fracture_level
        detected_archetypes: List[PerceptionWarfareArchetype] = manipulation.active_archetypes

        # Build reality map (visualization data for Reality Map Engine)
        reality_map = {
            "clusters": [
                {
                    "id": c.cluster_id,
                    "label": c.label,
                    "size": c.size,
                    "beliefs": c.core_beliefs,
                    "platforms": list(c.platform_distribution.keys())
                }
                for c in clusters.clusters
            ],
            "rfi": round(overall_rfi * 100, 1),
            "fracture_level": fracture_level.value,
            "isolation": {
                k: round(v.iis_score * 100, 1)
                for k, v in isolation.per_cluster_iis.items()
            },
            "manipulation": {
                k: round(v.pms_score * 100, 1)
                for k, v in manipulation.per_cluster_pms.items()
            },
            "translation_gap": round(translation.average_gap * 100, 1),
            "stability": {
                k: round(v.rss_score * 100, 1)
                for k, v in stability.per_cluster_rss.items()
            },
            "pairwise_divergence": [
                {
                    "group_a": b.group_a_id,
                    "group_b": b.group_b_id,
                    "bds": round(b.bds_score * 100, 1)
                }
                for b in divergence.pairwise_bds
            ]
        }

        # Top findings
        findings = [
            f"Reality Fracture Index: {overall_rfi * 100:.1f}/100 — {divergence.rfi.interpretation}",
            f"Detected {clusters.total_groups_detected} distinct belief clusters operating in parallel realities",
        ]

        if divergence.most_divergent_pair:
            a, b = divergence.most_divergent_pair
            findings.append(f"Most divergent group pair: '{a}' vs '{b}'")

        if translation.full_communication_breakdown:
            findings.append(
                f"Full cross-reality communication breakdown — average translation gap: "
                f"{translation.average_gap * 100:.1f}/100"
            )
        elif translation.average_gap > 0.5:
            findings.append(
                f"Significant communication barriers — average translation gap: "
                f"{translation.average_gap * 100:.1f}/100"
            )

        if isolation.average_isolation > 0.7:
            findings.append(
                f"High information isolation: {isolation.average_isolation * 100:.1f}/100 — "
                f"most isolated group: '{isolation.most_isolated_cluster}'"
            )

        if manipulation.total_manipulation_intensity > 0.6:
            findings.append(
                f"Active perception manipulation detected — intensity: "
                f"{manipulation.total_manipulation_intensity * 100:.1f}/100"
            )

        for archetype in detected_archetypes[:3]:
            findings.append(f"Warfare pattern active: {archetype.value.replace('_', ' ').title()}")

        if stability.most_stable_cluster:
            findings.append(
                f"Most stable reality bubble: '{stability.most_stable_cluster}' — "
                f"highly resistant to information correction"
            )

        # Intervention opportunities
        interventions = []

        if isolation.average_isolation > 0.5:
            interventions.append("Cross-platform information bridges to reduce bubble isolation")

        if translation.average_gap > 0.6:
            interventions.append("Translation layer facilitation for cross-group dialogue")
        elif translation.average_gap > 0.3:
            interventions.append("Mediated dialogue sessions using shared vocabulary")

        if manipulation.total_manipulation_intensity > 0.6:
            interventions.append("Counter-manipulation narrative injection at key amplification nodes")

        if overall_rfi < 0.5:
            interventions.append("Early-stage intervention window — fracture is still bridgeable")

        if not stability.most_stable_cluster == stability.least_stable_cluster and stability.least_stable_cluster:
            interventions.append(
                f"Target unstable cluster '{stability.least_stable_cluster}' — "
                f"most open to reality correction"
            )

        if not interventions:
            interventions.append("Fracture is severe — long-term exposure therapy and institutional trust rebuilding required")

        return RealityFractureReport(
            query=query,
            overall_rfi=overall_rfi,
            fracture_level=fracture_level,
            clusters=clusters,
            divergence=divergence,
            isolation=isolation,
            manipulation=manipulation,
            translation=translation,
            stability=stability,
            detected_archetypes=detected_archetypes,
            reality_map=reality_map,
            top_findings=findings,
            intervention_opportunities=interventions,
            timestamp=datetime.utcnow().isoformat()
        )

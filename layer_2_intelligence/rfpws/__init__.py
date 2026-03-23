"""
Reality Fracture & Perception Warfare System (RFPWS)

Maps parallel realities, belief bubbles, and perception segmentation across populations.
Detects when groups operate under fundamentally different versions of reality and
identifies how narratives weaponize those fractures.

Integrates with: CSIADS, CIVWS, CIBFS, CMES, AIDDS, GTRVS

Usage:
    from layer_2_intelligence.rfpws import RFPWSEngine, RFPWSConfig

    engine = RFPWSEngine()
    report = engine.analyze(
        query="COVID-19 vaccine safety",
        group_data=[
            {"id": "pro_vax", "beliefs": ["vaccines_safe", "science_consensus"], ...},
            {"id": "anti_vax", "beliefs": ["vaccines_dangerous", "big_pharma_lie"], ...},
        ]
    )
    print(f"RFI: {report.overall_rfi * 100:.1f}/100 — {report.fracture_level.value}")

Core Metrics:
    - RFI (Reality Fracture Index): Total population fracture 0–100
    - BDS (Belief Divergence Score): Distance between group realities 0–100
    - IIS (Information Isolation Score): How siloed each group is 0–100
    - PMS (Perception Manipulation Score): Active manipulation intensity 0–100
    - CRTG (Cross-Reality Translation Gap): Communication breakdown risk 0–100
    - RSS_reality (Reality Stability Score): How stable each group's reality is 0–100

Perception Warfare Archetypes:
    - Echo Chamber Lock
    - Parallel Narrative Universes
    - Polarization Amplification
    - Identity Reality Split
    - Algorithmic Segmentation
    - Truth Fragmentation
"""

from .engine import RFPWSEngine
from .schemas import (
    # Config
    RFPWSConfig,

    # Enums
    PerceptionWarfareArchetype,
    RealityFractureLevel,

    # Core Metric Scores
    RealityFractureIndex,
    BeliefDivergenceScore,
    InformationIsolationScore,
    PerceptionManipulationScore,
    CrossRealityTranslationGap,
    RealityStabilityScore,

    # Cluster Types
    BeliefCluster,

    # Agent Analysis Outputs
    ClusterAnalysis,
    DivergenceAnalysis,
    IsolationAnalysis,
    ManipulationAnalysis,
    TranslationAnalysis,
    StabilityAnalysis,

    # Final Output
    RealityFractureReport,
)
from .agents.cluster_agent import ClusterAgent
from .agents.divergence_agent import DivergenceAgent
from .agents.isolation_agent import IsolationAgent
from .agents.manipulation_agent import ManipulationAgent
from .agents.translation_agent import TranslationAgent
from .agents.stability_agent import StabilityAgent
from .agents.fusion_agent import FusionAgent

__all__ = [
    # Engine
    "RFPWSEngine",
    # Config
    "RFPWSConfig",
    # Enums
    "PerceptionWarfareArchetype",
    "RealityFractureLevel",
    # Scores
    "RealityFractureIndex",
    "BeliefDivergenceScore",
    "InformationIsolationScore",
    "PerceptionManipulationScore",
    "CrossRealityTranslationGap",
    "RealityStabilityScore",
    # Cluster
    "BeliefCluster",
    # Analysis outputs
    "ClusterAnalysis",
    "DivergenceAnalysis",
    "IsolationAnalysis",
    "ManipulationAnalysis",
    "TranslationAnalysis",
    "StabilityAnalysis",
    # Final report
    "RealityFractureReport",
    # Agents
    "ClusterAgent",
    "DivergenceAgent",
    "IsolationAgent",
    "ManipulationAgent",
    "TranslationAgent",
    "StabilityAgent",
    "FusionAgent",
]

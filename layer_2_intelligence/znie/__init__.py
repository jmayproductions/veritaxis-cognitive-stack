"""
ZNIE — Zionist Narrative Integrity Engine
Version: 22.1.0
Domain: Geopolitical Narrative Intelligence & Analysis

Public API surface:
    ZNIEMasterOrchestrator  — run all subsystems in parallel
    ZNIEScoreEngine         — compute NPRS/STD/COLD/NDPQ/ESA scores
    ZNIEConfig              — configure module behaviour
    ZNIEResult              — standard result envelope
    ScoreVector             — full score computation output

Legacy exports (backward compat with existing target files):
    ZionistNarrativeIntegrityAgent, ZNIEInput, ZNIEOutput
    PublicTransparencyReportModule, PTRMInput
    LiveSocialFeedMonitor, LSFMInput, LSFMOutput
    CourtroomEvidentiaryModule, CEMInput, EvidencePacket
    RedTeamAbuseTester, RTAATScorecard
"""

__version__ = "22.1.0"
__author__ = "JMAY / Mayskull Stack"


# ── Lazy imports — heavy subsystems are only loaded on first attribute access ──

def __getattr__(name: str):
    # v22.1 infrastructure
    if name == "ZNIEMasterOrchestrator":
        from .znie_master_consolidation import ZNIEMasterOrchestrator
        return ZNIEMasterOrchestrator
    if name == "ZNIEScoreEngine":
        from .znie_score_engine import ZNIEScoreEngine
        return ZNIEScoreEngine
    if name == "ScoreVector":
        from .znie_score_engine import ScoreVector
        return ScoreVector
    if name == "ZNIEConfig":
        from .znie_config import ZNIEConfig
        return ZNIEConfig
    if name == "get_config":
        from .znie_config import get_config
        return get_config
    if name == "set_config":
        from .znie_config import set_config
        return set_config
    if name == "ZNIEResult":
        from .znie_base import ZNIEResult
        return ZNIEResult
    if name == "ZNIEModule":
        from .znie_base import ZNIEModule
        return ZNIEModule

    # Legacy agent exports
    if name in ("ZionistNarrativeIntegrityAgent", "ZNIEInput", "ZNIEOutput"):
        from .znie_agent import ZionistNarrativeIntegrityAgent, ZNIEInput, ZNIEOutput
        mapping = {
            "ZionistNarrativeIntegrityAgent": ZionistNarrativeIntegrityAgent,
            "ZNIEInput": ZNIEInput,
            "ZNIEOutput": ZNIEOutput,
        }
        return mapping[name]
    if name in ("PublicTransparencyReportModule", "PTRMInput"):
        from .znie_ptrm import PublicTransparencyReportModule, PTRMInput
        return {"PublicTransparencyReportModule": PublicTransparencyReportModule,
                "PTRMInput": PTRMInput}[name]
    if name in ("LiveSocialFeedMonitor", "LSFMInput", "LSFMOutput"):
        from .znie_lsfm import LiveSocialFeedMonitor, LSFMInput, LSFMOutput
        return {"LiveSocialFeedMonitor": LiveSocialFeedMonitor,
                "LSFMInput": LSFMInput, "LSFMOutput": LSFMOutput}[name]
    if name in ("CourtroomEvidentiaryModule", "CEMInput", "EvidencePacket"):
        from .znie_cem import CourtroomEvidentiaryModule, CEMInput, EvidencePacket
        return {"CourtroomEvidentiaryModule": CourtroomEvidentiaryModule,
                "CEMInput": CEMInput, "EvidencePacket": EvidencePacket}[name]
    if name in ("RedTeamAbuseTester", "RTAATScorecard"):
        from .znie_rtaat import RedTeamAbuseTester, RTAATScorecard
        return {"RedTeamAbuseTester": RedTeamAbuseTester,
                "RTAATScorecard": RTAATScorecard}[name]

    # Cross-stack entropy bridge (GDF + FFPDS + CULTURAXIS + ContradictionLogger → ZNIE)
    if name in ("apply_entropy", "bridge_from_veritaxis_result"):
        from .znie_entropy_bridge import apply_entropy, bridge_from_veritaxis_result
        return {"apply_entropy": apply_entropy,
                "bridge_from_veritaxis_result": bridge_from_veritaxis_result}[name]
    if name == "ZNIEEntropyBridge":
        from . import znie_entropy_bridge
        return znie_entropy_bridge

    # Pipeline integration
    if name == "ZNIEEvidenceStage":
        from .znie_pipeline_stage import ZNIEEvidenceStage
        return ZNIEEvidenceStage

    # ── Expanded ZNIE sub-module exports (v22.2) ───────────────────────────

    # ACLU vs ADL
    if name in ("ZNIEACLUvsADL", "ACLUOrganization", "ADLCritiqueTimeline"):
        from .znie_aclu_vs_adl import ZNIEACLUvsADL, ACLUOrganization, ADLCritiqueTimeline
        return {"ZNIEACLUvsADL": ZNIEACLUvsADL, "ACLUOrganization": ACLUOrganization,
                "ADLCritiqueTimeline": ADLCritiqueTimeline}[name]

    # ADL Suppression Systems
    if name in ("ZNIEADLSuppressionIntegration", "ADLContentModerationPlatforms", "GNNSuppressionNetwork", "COLDLexicalDrift"):
        from .znie_adl_suppression_systems import ZNIEADLSuppressionIntegration, ADLContentModerationPlatforms, GNNSuppressionNetwork, COLDLexicalDrift
        return {"ZNIEADLSuppressionIntegration": ZNIEADLSuppressionIntegration,
                "ADLContentModerationPlatforms": ADLContentModerationPlatforms,
                "GNNSuppressionNetwork": GNNSuppressionNetwork,
                "COLDLexicalDrift": COLDLexicalDrift}[name]

    # BDS Suppression Forensics
    if name in ("ZNIEBDSSuppressionIntegration", "GNNBDSSuppressionNetwork", "BDSMovement"):
        from .znie_bds_suppression_forensics import ZNIEBDSSuppressionIntegration, GNNBDSSuppressionNetwork, BDSMovement
        return {"ZNIEBDSSuppressionIntegration": ZNIEBDSSuppressionIntegration,
                "GNNBDSSuppressionNetwork": GNNBDSSuppressionNetwork,
                "BDSMovement": BDSMovement}[name]

    # Benign Bloodbaths System
    if name in ("BenignBloodbathsSystem", "AtrocityCase", "ComparativeAnalysis"):
        from .znie_benign_bloodbaths_system import BenignBloodbathsSystem, AtrocityCase, ComparativeAnalysis
        return {"BenignBloodbathsSystem": BenignBloodbathsSystem,
                "AtrocityCase": AtrocityCase, "ComparativeAnalysis": ComparativeAnalysis}[name]

    # CIA Mindset System
    if name in ("CIAMindsetAnalyzer", "CIAMindsetAnalysis"):
        from .znie_cia_mindset_system import CIAMindsetAnalyzer, CIAMindsetAnalysis
        return {"CIAMindsetAnalyzer": CIAMindsetAnalyzer, "CIAMindsetAnalysis": CIAMindsetAnalysis}[name]

    # FBI Mindset System
    if name in ("FBIMindsetAnalyzer", "FBIMindsetAnalysis"):
        from .znie_fbi_mindset_system import FBIMindsetAnalyzer, FBIMindsetAnalysis
        return {"FBIMindsetAnalyzer": FBIMindsetAnalyzer, "FBIMindsetAnalysis": FBIMindsetAnalysis}[name]

    # NSA Mindset System
    if name in ("NSAMindsetAnalyzer", "NSAMindsetAnalysis"):
        from .znie_nsa_mindset_system import NSAMindsetAnalyzer, NSAMindsetAnalysis
        return {"NSAMindsetAnalyzer": NSAMindsetAnalyzer, "NSAMindsetAnalysis": NSAMindsetAnalysis}[name]

    # Mossad Mindset System
    if name in ("MossadMindsetAnalyzer", "MindsetAnalysis", "MindsetScore"):
        from .znie_mossad_mindset_system import MossadMindsetAnalyzer, MindsetAnalysis, MindsetScore
        return {"MossadMindsetAnalyzer": MossadMindsetAnalyzer,
                "MindsetAnalysis": MindsetAnalysis, "MindsetScore": MindsetScore}[name]

    # Funding Network Correlation Engine
    if name in ("FundingNetworkCorrelationEngine", "FNCEInput", "FNCEOutput"):
        from .znie_fnce import FundingNetworkCorrelationEngine, FNCEInput, FNCEOutput
        return {"FundingNetworkCorrelationEngine": FundingNetworkCorrelationEngine,
                "FNCEInput": FNCEInput, "FNCEOutput": FNCEOutput}[name]

    # Genocide Term Integrity Module
    if name in ("GenocideTermIntegrityModule", "GTIMInput", "GTIMOutput"):
        from .znie_gtim import GenocideTermIntegrityModule, GTIMInput, GTIMOutput
        return {"GenocideTermIntegrityModule": GenocideTermIntegrityModule,
                "GTIMInput": GTIMInput, "GTIMOutput": GTIMOutput}[name]

    # Hasbara Ecosystem
    if name in ("ZNIEHasbaraEcosystemIntegration", "HasbaraForensicSystem", "BDSSuppressionSystem", "ADLContentModerationSystem", "AmnestyADLCritiqueSystem"):
        from .znie_hasbara_ecosystem import ZNIEHasbaraEcosystemIntegration, HasbaraForensicSystem, BDSSuppressionSystem, ADLContentModerationSystem, AmnestyADLCritiqueSystem
        return {"ZNIEHasbaraEcosystemIntegration": ZNIEHasbaraEcosystemIntegration,
                "HasbaraForensicSystem": HasbaraForensicSystem,
                "BDSSuppressionSystem": BDSSuppressionSystem,
                "ADLContentModerationSystem": ADLContentModerationSystem,
                "AmnestyADLCritiqueSystem": AmnestyADLCritiqueSystem}[name]

    # ICC War Crimes Normalization
    if name in ("ZNIEWarCrimeNormalizationSystem", "WCAQArchetype", "WCAQMetrics"):
        from .znie_icc_war_crimes_system import ZNIEWarCrimeNormalizationSystem, WCAQArchetype, WCAQMetrics
        return {"ZNIEWarCrimeNormalizationSystem": ZNIEWarCrimeNormalizationSystem,
                "WCAQArchetype": WCAQArchetype, "WCAQMetrics": WCAQMetrics}[name]

    # Israel Algorithms
    if name in ("ZNIEIsraelAlgorithms", "IsraelNarrativeProfile"):
        from .znie_israel_algorithms import ZNIEIsraelAlgorithms, IsraelNarrativeProfile
        return {"ZNIEIsraelAlgorithms": ZNIEIsraelAlgorithms, "IsraelNarrativeProfile": IsraelNarrativeProfile}[name]

    # Israel Geopolitical AI
    if name in ("ZNIEIsraeliGeopoliticalAIIntegration", "IsraeliGeopoliticalAIPerfectedSystem", "Web3Infrastructure"):
        from .znie_israel_geopolitical_ai import ZNIEIsraeliGeopoliticalAIIntegration, IsraeliGeopoliticalAIPerfectedSystem, Web3Infrastructure
        return {"ZNIEIsraeliGeopoliticalAIIntegration": ZNIEIsraeliGeopoliticalAIIntegration,
                "IsraeliGeopoliticalAIPerfectedSystem": IsraeliGeopoliticalAIPerfectedSystem,
                "Web3Infrastructure": Web3Infrastructure}[name]

    # Israel Lobbying
    if name in ("ZNIEIsraelLobbying", "IsraelLobbyingMetrics", "MoneyFlow", "SwingStateInfluence"):
        from .znie_israel_lobbying import ZNIEIsraelLobbying, IsraelLobbyingMetrics, MoneyFlow, SwingStateInfluence
        return {"ZNIEIsraelLobbying": ZNIEIsraelLobbying, "IsraelLobbyingMetrics": IsraelLobbyingMetrics,
                "MoneyFlow": MoneyFlow, "SwingStateInfluence": SwingStateInfluence}[name]

    # Knesset Monitoring System
    if name in ("KnessetMonitoringSystem", "KnessetBill"):
        from .znie_knesset_monitoring_system import KnessetMonitoringSystem, KnessetBill
        return {"KnessetMonitoringSystem": KnessetMonitoringSystem, "KnessetBill": KnessetBill}[name]

    # Netanyahu Decision Engine
    if name in ("NetanyahuDecisionEngine", "NetanyahuPredictionSystem", "NetanyahuEntity"):
        from .znie_netanyahu_decision_system import NetanyahuDecisionEngine, NetanyahuPredictionSystem, NetanyahuEntity
        return {"NetanyahuDecisionEngine": NetanyahuDecisionEngine,
                "NetanyahuPredictionSystem": NetanyahuPredictionSystem,
                "NetanyahuEntity": NetanyahuEntity}[name]

    # Palestine Khalidi Framework
    if name in ("ZNIEPalestineKhalidi",):
        from .znie_palestine_khalidi import ZNIEPalestineKhalidi
        return ZNIEPalestineKhalidi

    # Palestinian POMDP
    if name in ("PalestinianPOMDPSystem", "POMDPScenario", "BeliefState"):
        from .znie_palestinian_pomdp_system import PalestinianPOMDPSystem, POMDPScenario, BeliefState
        return {"PalestinianPOMDPSystem": PalestinianPOMDPSystem,
                "POMDPScenario": POMDPScenario, "BeliefState": BeliefState}[name]

    # Resistance Module
    if name in ("ZNIEResistanceModule", "ZNIEResistanceVector"):
        from .znie_resistance_module import ZNIEResistanceModule, ZNIEResistanceVector
        return {"ZNIEResistanceModule": ZNIEResistanceModule, "ZNIEResistanceVector": ZNIEResistanceVector}[name]

    # Zionist Mindsets
    if name in ("ZNIEZionistMindsets", "ZionistBillionaireMindset", "ZionistZealotMindset"):
        from .znie_zionist_mindsets import ZNIEZionistMindsets, ZionistBillionaireMindset, ZionistZealotMindset
        return {"ZNIEZionistMindsets": ZNIEZionistMindsets,
                "ZionistBillionaireMindset": ZionistBillionaireMindset,
                "ZionistZealotMindset": ZionistZealotMindset}[name]

    # Zionist Shield Censorship
    if name in ("ZionistShieldSystem", "ZSCDetectionFlags", "CensorshipArchetype"):
        from .znie_zionist_shield_censorship import ZionistShieldSystem, ZSCDetectionFlags, CensorshipArchetype
        return {"ZionistShieldSystem": ZionistShieldSystem,
                "ZSCDetectionFlags": ZSCDetectionFlags,
                "CensorshipArchetype": CensorshipArchetype}[name]

    raise AttributeError(f"module 'znie' has no attribute {name!r}")


__all__ = [
    # v22.1 infrastructure
    "ZNIEMasterOrchestrator", "ZNIEScoreEngine", "ScoreVector",
    "ZNIEConfig", "get_config", "set_config", "ZNIEResult", "ZNIEModule", "__version__",
    # Legacy
    "ZionistNarrativeIntegrityAgent", "ZNIEInput", "ZNIEOutput",
    "PublicTransparencyReportModule", "PTRMInput",
    "LiveSocialFeedMonitor", "LSFMInput", "LSFMOutput",
    "CourtroomEvidentiaryModule", "CEMInput", "EvidencePacket",
    "RedTeamAbuseTester", "RTAATScorecard",
    # v22.2 expanded sub-modules
    "ZNIEACLUvsADL", "ACLUOrganization", "ADLCritiqueTimeline",
    "ZNIEADLSuppressionIntegration", "ADLContentModerationPlatforms", "GNNSuppressionNetwork", "COLDLexicalDrift",
    "ZNIEBDSSuppressionIntegration", "GNNBDSSuppressionNetwork", "BDSMovement",
    "ZNIEHasbaraEcosystemIntegration", "HasbaraForensicSystem", "BDSSuppressionSystem", "ADLContentModerationSystem", "AmnestyADLCritiqueSystem",
    "BenignBloodbathsSystem", "AtrocityCase", "ComparativeAnalysis",
    "CIAMindsetAnalyzer", "CIAMindsetAnalysis",
    "FBIMindsetAnalyzer", "FBIMindsetAnalysis",
    "NSAMindsetAnalyzer", "NSAMindsetAnalysis",
    "MossadMindsetAnalyzer", "MindsetAnalysis", "MindsetScore",
    "FundingNetworkCorrelationEngine", "FNCEInput", "FNCEOutput",
    "GenocideTermIntegrityModule", "GTIMInput", "GTIMOutput",
    "ZNIEWarCrimeNormalizationSystem", "WCAQArchetype", "WCAQMetrics",
    "ZNIEIsraelAlgorithms", "IsraelNarrativeProfile",
    "ZNIEIsraeliGeopoliticalAIIntegration", "IsraeliGeopoliticalAIPerfectedSystem", "Web3Infrastructure",
    "ZNIEIsraelLobbying", "IsraelLobbyingMetrics", "MoneyFlow", "SwingStateInfluence",
    "KnessetMonitoringSystem", "KnessetBill",
    "NetanyahuDecisionEngine", "NetanyahuPredictionSystem", "NetanyahuEntity",
    "ZNIEPalestineKhalidi",
    "PalestinianPOMDPSystem", "POMDPScenario", "BeliefState",
    "ZNIEResistanceModule", "ZNIEResistanceVector",
    "ZNIEZionistMindsets", "ZionistBillionaireMindset", "ZionistZealotMindset",
    "ZionistShieldSystem", "ZSCDetectionFlags", "CensorshipArchetype",
]

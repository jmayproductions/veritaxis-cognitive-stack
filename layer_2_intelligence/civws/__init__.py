"""
Collective Intelligence Validation & Weighting System (CIVWS)

Validates and weights crowd intelligence against ground truth, filters bias,
and extracts high-value signals.

Main Components:
- CIVWSEngine: Main orchestration engine
- AlignmentAgent: Computes Crowd Truth Alignment Score (CTAS)
- BiasAgent: Detects bias distortion (BDI)
- LegitimacyAgent: Filters signal from noise (SLS)
- InsightAgent: Extracts elite insights (IDS)
- DivergenceAgent: Maps fractured realities (CDM)
- ConsensusAgent: Evaluates consensus reliability (CRS)
- FusionAgent: Synthesizes final verdict

Usage:
    from layer_2_intelligence.civws import CIVWSEngine, CIVWSConfig
    
    engine = CIVWSEngine()
    verdict = engine.validate(
        query="Topic",
        crowd_hypotheses=[...],
        crowd_signals=[...],
        crowd_comments=[...]
    )
"""

from .engine import CIVWSEngine
from .schemas import (
    # Config
    CIVWSConfig,
    
    # Core Scores
    CrowdTruthAlignmentScore,
    BiasDistortionIndex,
    SignalLegitimacy,
    CrowdDivergenceMap,
    ConsensusReliability,
    InsightDensity,
    
    # Analysis Types
    AlignmentAnalysis,
    BiasAnalysis,
    LegitimacyAnalysis,
    DivergenceAnalysis,
    InsightExtraction,
    ConsensusAnalysis,
    
    # Final Output
    CrowdIntelligenceVerdict,
    
    # Enums
    PerceptionDistortion,
    DivergenceType,
    InsightQuality,
)

from .agents.alignment_agent import AlignmentAgent
from .agents.bias_agent import BiasAgent
from .agents.legitimacy_agent import LegitimacyAgent
from .agents.insight_agent import InsightAgent
from .agents.support_agents import DivergenceAgent, ConsensusAgent
from .agents.fusion_agent import FusionAgent

__all__ = [
    # Engine
    'CIVWSEngine',
    'CIVWSConfig',
    
    # Agents
    'AlignmentAgent',
    'BiasAgent',
    'LegitimacyAgent',
    'InsightAgent',
    'DivergenceAgent',
    'ConsensusAgent',
    'FusionAgent',
    
    # Scores
    'CrowdTruthAlignmentScore',
    'BiasDistortionIndex',
    'SignalLegitimacy',
    'CrowdDivergenceMap',
    'ConsensusReliability',
    'InsightDensity',
    
    # Analysis
    'AlignmentAnalysis',
    'BiasAnalysis',
    'LegitimacyAnalysis',
    'DivergenceAnalysis',
    'InsightExtraction',
    'ConsensusAnalysis',
    
    # Output
    'CrowdIntelligenceVerdict',
    
    # Enums
    'PerceptionDistortion',
    'DivergenceType',
    'InsightQuality',
]

__version__ = '1.0.0'

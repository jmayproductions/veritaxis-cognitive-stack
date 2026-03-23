"""
Military Strategy Package
=========================

Classical military strategy based on Sun Tzu's Art of War.
Implements timeless strategic principles with modern AI analysis.

Modules:
- strategic_analysis: Comprehensive situation assessment
- deception_tactics: Tactical deception and misdirection
- terrain_advantage: Terrain analysis and positioning
- force_multipliers: Strategic advantage optimization

Usage:
    from core.intelligence.military.strategy import StrategyEngine

Based on "The Complete Art of War" by Sun Tzu (288 pages)
"""

from .strategic_analysis import (
    StrategyEngine,
    SituationAssessment,
    StrategicPosition,
    StrategicPrinciple,
    VictoryConditions,
)

from .deception_tactics import (
    DeceptionEngine,
    DeceptionType,
    TacticalDeception,
    EnemyState,
    DeceptionSuccess,
)

from .terrain_advantage import (
    TerrainAnalysis,
    TerrainType,
    TerrainAdvantage,
    PositionalStrategy,
    TerrainAssessment,
)

from .force_multipliers import (
    ForceMultiplier,
    StrategicAdvantage,
    AdvantageFactor,
    CombatEffectiveness,
    MultiplicationEffect,
)

__all__ = [
    # Strategic Analysis
    "StrategyEngine",
    "SituationAssessment",
    "StrategicPosition",
    "StrategicPrinciple",
    "VictoryConditions",
    
    # Deception Tactics
    "DeceptionEngine",
    "DeceptionType",
    "TacticalDeception",
    "EnemyState",
    "DeceptionSuccess",
    
    # Terrain Advantage
    "TerrainAnalysis",
    "TerrainType",
    "TerrainAdvantage",
    "PositionalStrategy",
    "TerrainAssessment",
    
    # Force Multipliers
    "ForceMultiplier",
    "StrategicAdvantage",
    "AdvantageFactor",
    "CombatEffectiveness",
    "MultiplicationEffect",
]

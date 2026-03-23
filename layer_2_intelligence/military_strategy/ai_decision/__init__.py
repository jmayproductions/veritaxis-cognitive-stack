"""
AI Decision Support Module
===========================

AI-powered military decision support systems with blockchain verification.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 8-9)

Submodules:
-----------
- battle_management_ai: Predictive analytics for tactical decisions
- adaptive_decision_support: Real-time adaptive decision making
- threat_assessment: AI-powered threat analysis and prioritization

Key Features:
-------------
1. Predictive Analytics - Forecast battle outcomes
2. Adaptive Learning - Real-time decision adaptation
3. Threat Assessment - Multi-factor threat scoring
4. Decision Trees - Structured decision analysis
5. Risk Assessment - Quantitative risk modeling
6. Scenario Simulation - What-if analysis

Usage:
------
    from core.intelligence.military.ai_decision import (
        BattleManagementAI,
        AdaptiveDecisionSupport,
        ThreatAssessment,
        DecisionType,
        ThreatLevel
    )
    
    # Battle management
    battle_ai = BattleManagementAI()
    outcome = battle_ai.predict_outcome(
        friendly_forces=1000,
        enemy_forces=800,
        terrain="urban"
    )
    
    # Adaptive decisions
    decision_support = AdaptiveDecisionSupport()
    recommendation = decision_support.recommend_action(
        situation=current_situation,
        constraints=constraints
    )
    
    # Threat assessment
    threat_ai = ThreatAssessment()
    threat_score = threat_ai.assess_threat(
        target_id="UNKNOWN_01",
        behaviors=observed_behaviors
    )
"""

from .battle_management_ai import (
    BattleManagementAI,
    BattleScenario,
    OutcomePrediction,
    TacticalRecommendation,
    EngagementType,
    TerrainType,
)

from .adaptive_decision_support import (
    AdaptiveDecisionSupport,
    Decision,
    DecisionContext,
    DecisionOutcome,
    DecisionType,
    AdaptationStrategy,
)

from .threat_assessment import (
    ThreatAssessment,
    ThreatEntity,
    ThreatLevel,
    ThreatIndicator,
    AssessmentResult,
    ThreatType,
)

__all__ = [
    # Battle Management AI
    "BattleManagementAI",
    "BattleScenario",
    "OutcomePrediction",
    "TacticalRecommendation",
    "EngagementType",
    "TerrainType",
    
    # Adaptive Decision Support
    "AdaptiveDecisionSupport",
    "Decision",
    "DecisionContext",
    "DecisionOutcome",
    "DecisionType",
    "AdaptationStrategy",
    
    # Threat Assessment
    "ThreatAssessment",
    "ThreatEntity",
    "ThreatLevel",
    "ThreatIndicator",
    "AssessmentResult",
    "ThreatType",
]

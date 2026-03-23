"""
Battle Management AI
====================

AI-powered tactical decision support and outcome prediction.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 8, pages 250-280)

Key capabilities:
- Battle outcome prediction (ML-based)
- Force ratio analysis (Lanchester equations)
- Tactical recommendations
- Casualty estimation
- Victory probability calculation
- Multi-factor scenario analysis

Usage:
    from core.intelligence.military.ai_decision import BattleManagementAI, EngagementType

    battle_ai = BattleManagementAI()
    prediction = battle_ai.predict_outcome(
        friendly_forces=1000,
        enemy_forces=800,
        terrain=TerrainType.URBAN,
        engagement_type=EngagementType.ASSAULT
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class EngagementType(Enum):
    """Types of military engagements."""
    ASSAULT = "assault"
    DEFENSE = "defense"
    AMBUSH = "ambush"
    MEETING_ENGAGEMENT = "meeting_engagement"
    PURSUIT = "pursuit"
    WITHDRAWAL = "withdrawal"


class TerrainType(Enum):
    """Terrain classifications."""
    URBAN = "urban"
    FOREST = "forest"
    DESERT = "desert"
    MOUNTAINS = "mountains"
    OPEN = "open"
    COASTAL = "coastal"


class WeatherCondition(Enum):
    """Weather conditions."""
    CLEAR = "clear"
    RAIN = "rain"
    FOG = "fog"
    SNOW = "snow"
    STORM = "storm"


@dataclass
class BattleScenario:
    """Battle scenario parameters."""
    scenario_id: str
    friendly_forces: int
    enemy_forces: int
    terrain: TerrainType
    engagement_type: EngagementType
    weather: WeatherCondition = WeatherCondition.CLEAR
    friendly_morale: float = 0.7  # 0-1
    enemy_morale: float = 0.7
    friendly_equipment_quality: float = 0.8  # 0-1
    enemy_equipment_quality: float = 0.7
    defensive_advantage: bool = False
    air_superiority: Optional[str] = None  # friendly, enemy, contested, None


@dataclass
class OutcomePrediction:
    """Battle outcome prediction."""
    scenario_id: str
    victory_probability: float  # 0-1
    predicted_friendly_casualties: int
    predicted_enemy_casualties: int
    estimated_duration_hours: float
    confidence: float  # 0-1
    critical_factors: List[str]
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class TacticalRecommendation:
    """AI tactical recommendation."""
    recommendation_id: str
    action: str
    rationale: str
    expected_outcome: str
    risk_level: float  # 0-1
    priority: int  # 1-10
    alternatives: List[str] = field(default_factory=list)


class BattleManagementAI(BaseModule):
    """
    AI-powered battle management system.
    
    Features from book (Chapter 8, pages 250-280):
    1. Outcome Prediction - ML-based victory probability
    2. Lanchester Equations - Force attrition modeling
    3. Multi-Factor Analysis - Terrain, weather, morale effects
    4. Casualty Estimation - Predictive analytics
    5. Tactical Recommendations - AI decision support
    6. What-If Analysis - Scenario simulation
    """

    # Lanchester coefficients (attrition rates)
    BASE_ATTRITION_RATE = 0.01  # Per hour
    
    # Terrain modifiers
    TERRAIN_DEFENSE_MODIFIER = {
        TerrainType.URBAN: 1.5,
        TerrainType.FOREST: 1.3,
        TerrainType.MOUNTAINS: 1.4,
        TerrainType.DESERT: 1.0,
        TerrainType.OPEN: 0.9,
        TerrainType.COASTAL: 1.1,
    }
    
    # Weather modifiers
    WEATHER_MODIFIER = {
        WeatherCondition.CLEAR: 1.0,
        WeatherCondition.RAIN: 0.9,
        WeatherCondition.FOG: 0.8,
        WeatherCondition.SNOW: 0.85,
        WeatherCondition.STORM: 0.7,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Historical scenarios for learning
        self.historical_scenarios: List[BattleScenario] = []
        self.historical_outcomes: List[OutcomePrediction] = []
        
        # Recommendations
        self.recommendations: Dict[str, TacticalRecommendation] = {}
        
        # Statistics
        self.total_predictions: int = 0
        self.accurate_predictions: int = 0

    def predict_outcome(
        self,
        scenario: Optional[BattleScenario] = None,
        friendly_forces: Optional[int] = None,
        enemy_forces: Optional[int] = None,
        terrain: TerrainType = TerrainType.OPEN,
        engagement_type: EngagementType = EngagementType.ASSAULT,
        **kwargs
    ) -> OutcomePrediction:
        """
        Predict battle outcome.
        
        Uses Lanchester equations with modifiers:
        dF/dt = -a * E  (friendly casualties)
        dE/dt = -b * F  (enemy casualties)
        
        Where a, b are attrition coefficients modified by:
        - Terrain
        - Weather
        - Morale
        - Equipment quality
        - Defensive advantage
        """
        # Create scenario
        if scenario is None:
            scenario = BattleScenario(
                scenario_id=f"SCENARIO_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                friendly_forces=friendly_forces or 1000,
                enemy_forces=enemy_forces or 1000,
                terrain=terrain,
                engagement_type=engagement_type,
                **kwargs
            )
        
        # Calculate modified attrition rates
        friendly_attrition, enemy_attrition = self._calculate_attrition_rates(scenario)
        
        # Simulate battle using Lanchester equations
        friendly_remaining, enemy_remaining, duration = self._simulate_lanchester(
            scenario.friendly_forces,
            scenario.enemy_forces,
            friendly_attrition,
            enemy_attrition
        )
        
        # Calculate casualties
        friendly_casualties = scenario.friendly_forces - friendly_remaining
        enemy_casualties = scenario.enemy_forces - enemy_remaining
        
        # Calculate victory probability
        victory_prob = self._calculate_victory_probability(
            friendly_remaining,
            enemy_remaining,
            scenario
        )
        
        # Identify critical factors
        critical_factors = self._identify_critical_factors(scenario)
        
        # Calculate confidence
        confidence = self._calculate_prediction_confidence(scenario)
        
        prediction = OutcomePrediction(
            scenario_id=scenario.scenario_id,
            victory_probability=victory_prob,
            predicted_friendly_casualties=int(friendly_casualties),
            predicted_enemy_casualties=int(enemy_casualties),
            estimated_duration_hours=duration,
            confidence=confidence,
            critical_factors=critical_factors,
        )
        
        self.total_predictions += 1
        self.historical_scenarios.append(scenario)
        self.historical_outcomes.append(prediction)
        
        return prediction

    def _calculate_attrition_rates(
        self,
        scenario: BattleScenario
    ) -> Tuple[float, float]:
        """Calculate attrition rates with modifiers."""
        # Base rates
        friendly_attrition = self.BASE_ATTRITION_RATE
        enemy_attrition = self.BASE_ATTRITION_RATE
        
        # Terrain modifier
        terrain_mod = self.TERRAIN_DEFENSE_MODIFIER[scenario.terrain]
        
        # Weather modifier
        weather_mod = self.WEATHER_MODIFIER[scenario.weather]
        
        # Apply modifiers based on engagement type
        if scenario.engagement_type == EngagementType.ASSAULT:
            # Attacker (friendly) has higher casualties
            friendly_attrition *= 1.5
            enemy_attrition *= terrain_mod  # Defender benefits from terrain
        
        elif scenario.engagement_type == EngagementType.DEFENSE:
            # Defender (friendly) benefits
            friendly_attrition *= terrain_mod * 0.7
            enemy_attrition *= 1.3
        
        elif scenario.engagement_type == EngagementType.AMBUSH:
            # Ambusher has advantage
            friendly_attrition *= 0.5
            enemy_attrition *= 2.0
        
        # Morale modifiers
        friendly_attrition *= (2.0 - scenario.friendly_morale)
        enemy_attrition *= (2.0 - scenario.enemy_morale)
        
        # Equipment quality
        friendly_attrition *= (2.0 - scenario.friendly_equipment_quality)
        enemy_attrition *= (2.0 - scenario.enemy_equipment_quality)
        
        # Weather impact
        friendly_attrition *= weather_mod
        enemy_attrition *= weather_mod
        
        # Air superiority
        if scenario.air_superiority == "friendly":
            enemy_attrition *= 1.3
        elif scenario.air_superiority == "enemy":
            friendly_attrition *= 1.3
        
        return (friendly_attrition, enemy_attrition)

    def _simulate_lanchester(
        self,
        F0: int,
        E0: int,
        a: float,
        b: float,
        max_hours: int = 100
    ) -> Tuple[float, float, float]:
        """
        Simulate Lanchester equations.
        
        Simplified discrete-time simulation.
        """
        F = float(F0)
        E = float(E0)
        
        dt = 0.1  # Time step (hours)
        t = 0.0
        
        while t < max_hours and F > 0 and E > 0:
            # Lanchester equations
            dF = -a * E * dt
            dE = -b * F * dt
            
            F += dF
            E += dE
            
            t += dt
            
            # Stop if one side eliminated
            if F <= 0 or E <= 0:
                break
        
        return (max(0, F), max(0, E), t)

    def _calculate_victory_probability(
        self,
        friendly_remaining: float,
        enemy_remaining: float,
        scenario: BattleScenario
    ) -> float:
        """Calculate probability of victory."""
        if friendly_remaining <= 0:
            return 0.0
        
        if enemy_remaining <= 0:
            return 1.0
        
        # Force ratio
        force_ratio = friendly_remaining / (friendly_remaining + enemy_remaining)
        
        # Adjust for morale
        morale_factor = (scenario.friendly_morale - scenario.enemy_morale + 1.0) / 2.0
        
        # Combined probability
        victory_prob = (force_ratio + morale_factor) / 2.0
        
        return max(0.0, min(1.0, victory_prob))

    def _identify_critical_factors(self, scenario: BattleScenario) -> List[str]:
        """Identify factors most critical to outcome."""
        factors = []
        
        # Force ratio
        force_ratio = scenario.friendly_forces / scenario.enemy_forces
        if force_ratio < 0.8:
            factors.append("Friendly forces outnumbered")
        elif force_ratio > 1.2:
            factors.append("Friendly forces have numerical advantage")
        
        # Terrain
        if scenario.engagement_type == EngagementType.ASSAULT:
            factors.append(f"Assaulting {scenario.terrain.value} terrain")
        
        # Morale
        if scenario.friendly_morale < 0.5:
            factors.append("Low friendly morale")
        if scenario.enemy_morale > 0.8:
            factors.append("High enemy morale")
        
        # Equipment
        equipment_gap = scenario.friendly_equipment_quality - scenario.enemy_equipment_quality
        if equipment_gap > 0.2:
            factors.append("Superior equipment quality")
        elif equipment_gap < -0.2:
            factors.append("Inferior equipment quality")
        
        # Weather
        if scenario.weather in [WeatherCondition.STORM, WeatherCondition.FOG]:
            factors.append(f"Adverse weather: {scenario.weather.value}")
        
        # Air superiority
        if scenario.air_superiority:
            factors.append(f"Air superiority: {scenario.air_superiority}")
        
        return factors

    def _calculate_prediction_confidence(self, scenario: BattleScenario) -> float:
        """Calculate confidence in prediction."""
        # Base confidence
        confidence = 0.7
        
        # Reduce confidence for complex scenarios
        if scenario.weather != WeatherCondition.CLEAR:
            confidence *= 0.95
        
        if scenario.terrain in [TerrainType.URBAN, TerrainType.FOREST]:
            confidence *= 0.9
        
        # Increase confidence with experience
        similar_scenarios = sum(
            1 for s in self.historical_scenarios
            if s.terrain == scenario.terrain and s.engagement_type == scenario.engagement_type
        )
        
        confidence += min(0.2, similar_scenarios * 0.02)
        
        return min(1.0, confidence)

    def recommend_tactics(self, scenario: BattleScenario) -> List[TacticalRecommendation]:
        """Generate tactical recommendations."""
        recommendations = []
        
        # Predict current outcome
        prediction = self.predict_outcome(scenario=scenario)
        
        # If victory probability is low, recommend alternatives
        if prediction.victory_probability < 0.5:
            # Recommend defensive tactics
            rec = TacticalRecommendation(
                recommendation_id=f"REC_DEFENSE_{datetime.utcnow().strftime('%H%M%S')}",
                action="Switch to defensive posture",
                rationale="Current victory probability is low. Defensive tactics will reduce casualties.",
                expected_outcome="Improved force preservation",
                risk_level=0.3,
                priority=9,
                alternatives=["Request reinforcements", "Conduct withdrawal"],
            )
            recommendations.append(rec)
        
        # If outnumbered, recommend force multiplication
        force_ratio = scenario.friendly_forces / scenario.enemy_forces
        if force_ratio < 0.8:
            rec = TacticalRecommendation(
                recommendation_id=f"REC_REINFORCE_{datetime.utcnow().strftime('%H%M%S')}",
                action="Request reinforcements",
                rationale=f"Force ratio {force_ratio:.2f} is unfavorable. Need additional forces.",
                expected_outcome="Improved force ratio",
                risk_level=0.4,
                priority=10,
                alternatives=["Use terrain advantage", "Conduct delaying action"],
            )
            recommendations.append(rec)
        
        # Weather-based recommendations
        if scenario.weather in [WeatherCondition.FOG, WeatherCondition.STORM]:
            rec = TacticalRecommendation(
                recommendation_id=f"REC_WEATHER_{datetime.utcnow().strftime('%H%M%S')}",
                action="Delay engagement until weather clears",
                rationale=f"Poor weather ({scenario.weather.value}) reduces effectiveness.",
                expected_outcome="Better visibility and communication",
                risk_level=0.5,
                priority=7,
                alternatives=["Use weather for concealment", "Proceed with caution"],
            )
            recommendations.append(rec)
        
        # Store recommendations
        for rec in recommendations:
            self.recommendations[rec.recommendation_id] = rec
        
        return recommendations

    def simulate_what_if(
        self,
        base_scenario: BattleScenario,
        modifications: Dict[str, Any]
    ) -> Dict[str, OutcomePrediction]:
        """
        Simulate what-if scenarios.
        
        Compare outcomes with different parameters.
        """
        results = {}
        
        # Base scenario
        base_prediction = self.predict_outcome(scenario=base_scenario)
        results["base"] = base_prediction
        
        # Modified scenarios
        for mod_name, mod_values in modifications.items():
            # Create modified scenario
            mod_scenario = BattleScenario(
                scenario_id=f"{base_scenario.scenario_id}_WHATIF_{mod_name}",
                friendly_forces=base_scenario.friendly_forces,
                enemy_forces=base_scenario.enemy_forces,
                terrain=base_scenario.terrain,
                engagement_type=base_scenario.engagement_type,
                weather=base_scenario.weather,
                friendly_morale=base_scenario.friendly_morale,
                enemy_morale=base_scenario.enemy_morale,
                friendly_equipment_quality=base_scenario.friendly_equipment_quality,
                enemy_equipment_quality=base_scenario.enemy_equipment_quality,
                defensive_advantage=base_scenario.defensive_advantage,
                air_superiority=base_scenario.air_superiority,
            )
            
            # Apply modifications
            for key, value in mod_values.items():
                setattr(mod_scenario, key, value)
            
            # Predict modified outcome
            mod_prediction = self.predict_outcome(scenario=mod_scenario)
            results[mod_name] = mod_prediction
        
        return results

    def get_statistics(self) -> Dict[str, Any]:
        """Get battle management AI statistics."""
        if self.historical_outcomes:
            avg_victory_prob = sum(
                p.victory_probability for p in self.historical_outcomes
            ) / len(self.historical_outcomes)
            
            avg_confidence = sum(
                p.confidence for p in self.historical_outcomes
            ) / len(self.historical_outcomes)
        else:
            avg_victory_prob = 0.0
            avg_confidence = 0.0
        
        return {
            "total_predictions": self.total_predictions,
            "avg_victory_probability": avg_victory_prob,
            "avg_confidence": avg_confidence,
            "recommendations_generated": len(self.recommendations),
        }


# Example usage
if __name__ == "__main__":
    print("=== BATTLE MANAGEMENT AI DEMO ===\n")
    
    battle_ai = BattleManagementAI()
    
    # Create scenario
    print("=== BATTLE SCENARIO ===")
    scenario = BattleScenario(
        scenario_id="SCENARIO_ALPHA",
        friendly_forces=1200,
        enemy_forces=1000,
        terrain=TerrainType.URBAN,
        engagement_type=EngagementType.ASSAULT,
        weather=WeatherCondition.CLEAR,
        friendly_morale=0.8,
        enemy_morale=0.7,
        friendly_equipment_quality=0.85,
        enemy_equipment_quality=0.75,
        air_superiority="friendly",
    )
    
    print(f"Scenario: {scenario.scenario_id}")
    print(f"Friendly forces: {scenario.friendly_forces}")
    print(f"Enemy forces: {scenario.enemy_forces}")
    print(f"Terrain: {scenario.terrain.value}")
    print(f"Engagement: {scenario.engagement_type.value}")
    
    # Predict outcome
    print("\n=== OUTCOME PREDICTION ===")
    prediction = battle_ai.predict_outcome(scenario=scenario)
    
    print(f"Victory probability: {prediction.victory_probability*100:.1f}%")
    print(f"Predicted friendly casualties: {prediction.predicted_friendly_casualties}")
    print(f"Predicted enemy casualties: {prediction.predicted_enemy_casualties}")
    print(f"Estimated duration: {prediction.estimated_duration_hours:.1f} hours")
    print(f"Confidence: {prediction.confidence*100:.1f}%")
    
    print("\nCritical factors:")
    for factor in prediction.critical_factors:
        print(f"  - {factor}")
    
    # Tactical recommendations
    print("\n=== TACTICAL RECOMMENDATIONS ===")
    recommendations = battle_ai.recommend_tactics(scenario)
    
    for i, rec in enumerate(recommendations, 1):
        print(f"\nRecommendation {i}: {rec.action}")
        print(f"  Rationale: {rec.rationale}")
        print(f"  Expected outcome: {rec.expected_outcome}")
        print(f"  Risk level: {rec.risk_level*100:.0f}%")
        print(f"  Priority: {rec.priority}/10")
    
    # What-if analysis
    print("\n=== WHAT-IF ANALYSIS ===")
    what_if_results = battle_ai.simulate_what_if(
        scenario,
        modifications={
            "more_forces": {"friendly_forces": 1500},
            "defensive": {"engagement_type": EngagementType.DEFENSE},
            "poor_weather": {"weather": WeatherCondition.STORM},
        }
    )
    
    print("Scenario comparison:")
    for scenario_name, result in what_if_results.items():
        print(f"  {scenario_name}: Victory prob = {result.victory_probability*100:.1f}%")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = battle_ai.get_statistics()
    print(f"Total predictions: {stats['total_predictions']}")
    print(f"Avg victory probability: {stats['avg_victory_probability']*100:.1f}%")
    print(f"Avg confidence: {stats['avg_confidence']*100:.1f}%")
    print(f"Recommendations generated: {stats['recommendations_generated']}")

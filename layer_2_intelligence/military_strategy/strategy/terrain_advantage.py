"""
Terrain Advantage
=================

Terrain analysis based on Sun Tzu's nine types of terrain and positional strategy.

Key principles from Art of War:
- Know the terrain and know the seasons
- Occupy high ground (sunny side)
- Avoid low, shaded areas
- Nine types of terrain with specific tactical responses
- Five dangerous terrains to avoid

Nine Terrains (from Chapter 11):
1. Dispersive - Own territory where troops want to return home
2. Light - Entering enemy territory (not deep)
3. Contentious - Position advantageous to both sides
4. Traversable - Both sides can come and go freely
5. Focal - Surrounded by three states, first to arrive gains allies
6. Heavy - Deep in enemy territory
7. Entrapping - Narrow passes, winding routes
8. Encircled - Enter through narrow passes, exit via tortuous routes
9. Fatal - Desperate ground where only swift battle brings survival

Usage:
    from core.intelligence.military.strategy import TerrainAnalysis, TerrainType

    terrain = TerrainAnalysis()
    assessment = terrain.analyze_terrain(
        terrain_type=TerrainType.HEAVY,
        elevation_advantage=0.7,
        water_access=True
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


class TerrainType(Enum):
    """Sun Tzu's nine types of terrain."""
    DISPERSIVE = "dispersive"  # Own territory
    LIGHT = "light"  # Shallow penetration
    CONTENTIOUS = "contentious"  # Both want it
    TRAVERSABLE = "traversable"  # Open movement
    FOCAL = "focal"  # Strategic junction
    HEAVY = "heavy"  # Deep enemy territory
    ENTRAPPING = "entrapping"  # Narrow passes
    ENCIRCLED = "encircled"  # Surrounded
    FATAL = "fatal"  # Desperate ground


class DangerousTerrain(Enum):
    """Five dangerous terrains to avoid (Chapter 11)."""
    HEAVENS_WELL = "heavens_well"  # Deep valley, cliffs all around
    HEAVENS_JAIL = "heavens_jail"  # Natural prison, hard to escape
    HEAVENS_NET = "heavens_net"  # Marshy, entangling ground
    HEAVENS_PIT = "heavens_pit"  # Surrounded by heights
    HEAVENS_FISSURE = "heavens_fissure"  # Narrow ravines


class PositionalAdvantage(Enum):
    """Types of positional advantages."""
    HEIGHT = "height"  # High ground
    WATER = "water"  # Water access
    SUNNY_SIDE = "sunny_side"  # Southern exposure (northern hemisphere)
    COVER = "cover"  # Natural concealment
    OBSERVATION = "observation"  # Clear fields of view
    ESCAPE_ROUTES = "escape_routes"  # Multiple exits
    SUPPLY_ACCESS = "supply_access"  # Easy resupply
    DEFENSIBILITY = "defensibility"  # Natural defenses


@dataclass
class TerrainAdvantage:
    """Specific terrain advantage with value."""
    advantage_type: PositionalAdvantage
    value: float  # 0-1, how strong this advantage is
    description: str
    exploitable: bool  # Can we exploit this?
    enemy_aware: bool  # Does enemy know about this?


@dataclass
class PositionalStrategy:
    """Recommended strategy for terrain type."""
    terrain_type: TerrainType
    
    # Sun Tzu's guidance
    strategic_principle: str
    should_engage: bool
    movement_guidance: str
    
    # Specific recommendations
    force_disposition: str  # How to arrange forces
    priority_actions: List[str]
    things_to_avoid: List[str]
    
    # Conditions
    success_factors: List[str]
    failure_risks: List[str]


@dataclass
class TerrainAssessment:
    """Comprehensive terrain assessment."""
    # Terrain classification
    terrain_type: TerrainType
    dangerous_features: List[DangerousTerrain]
    
    # Advantages
    friendly_advantages: List[TerrainAdvantage]
    enemy_advantages: List[TerrainAdvantage]
    
    # Overall scores
    overall_advantage: float  # -1 to 1 (negative favors enemy)
    defensibility: float  # 0-1
    mobility: float  # 0-1
    observation: float  # 0-1
    
    # Strategy
    recommended_strategy: PositionalStrategy
    tactical_recommendations: List[str]
    
    # Environmental
    season: str = "spring"
    weather: str = "clear"
    time_of_day: str = "day"
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


class TerrainAnalysis(BaseModule):
    """
    Terrain analysis engine based on Sun Tzu's Art of War.
    
    Key principles:
    - "Know the terrain and know the seasons, and your victory will be complete"
    - "One who occupies high ground and faces the sunny side will surely win"
    - "Do not climb heights to engage"
    - "Do not oppose those with a river at their back"
    - "On fatal terrain, engage in battle"
    - "On encircled terrain, use stratagem"
    - "On entrapping terrain, do not halt"
    
    Implements:
    1. Nine terrain types classification
    2. Five dangerous terrains identification
    3. Positional advantage calculation
    4. Tactical recommendations per terrain
    5. Seasonal considerations
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Terrain assessments history
        self.assessments: List[TerrainAssessment] = []
        
        # Statistics
        self.total_assessments: int = 0
        self.engagements_recommended: int = 0

    def analyze_terrain(
        self,
        terrain_type: TerrainType,
        elevation_advantage: float = 0.0,  # -1 to 1
        water_access: bool = False,
        water_at_back: bool = False,
        cover_available: float = 0.5,  # 0-1
        observation_quality: float = 0.5,  # 0-1
        escape_routes: int = 2,
        season: str = "spring",
        weather: str = "clear",
    ) -> TerrainAssessment:
        """
        Comprehensive terrain analysis.
        
        Sun Tzu: "The general who understands the advantages of the nine 
        terrain types knows how to employ troops"
        """
        self.total_assessments += 1
        
        # Identify dangerous features
        dangerous_features = self._identify_dangerous_terrain(
            terrain_type,
            elevation_advantage,
            escape_routes,
        )
        
        # Calculate advantages
        friendly_advantages = self._calculate_advantages(
            elevation_advantage,
            water_access,
            water_at_back,
            cover_available,
            observation_quality,
            escape_routes,
        )
        
        # Estimate enemy advantages (inverse for now)
        enemy_advantages = self._estimate_enemy_advantages(
            elevation_advantage,
            water_access,
        )
        
        # Calculate overall scores
        overall_advantage = self._calculate_overall_advantage(
            friendly_advantages,
            enemy_advantages,
        )
        
        defensibility = self._calculate_defensibility(
            elevation_advantage,
            cover_available,
            escape_routes,
        )
        
        mobility = self._calculate_mobility(
            terrain_type,
            dangerous_features,
            season,
            weather,
        )
        
        observation = observation_quality
        
        # Get recommended strategy
        recommended_strategy = self._get_terrain_strategy(
            terrain_type,
            overall_advantage,
        )
        
        # Generate tactical recommendations
        tactical_recommendations = self._generate_tactical_recommendations(
            terrain_type,
            friendly_advantages,
            dangerous_features,
            season,
            weather,
        )
        
        if recommended_strategy.should_engage:
            self.engagements_recommended += 1
        
        assessment = TerrainAssessment(
            terrain_type=terrain_type,
            dangerous_features=dangerous_features,
            friendly_advantages=friendly_advantages,
            enemy_advantages=enemy_advantages,
            overall_advantage=overall_advantage,
            defensibility=defensibility,
            mobility=mobility,
            observation=observation,
            recommended_strategy=recommended_strategy,
            tactical_recommendations=tactical_recommendations,
            season=season,
            weather=weather,
        )
        
        self.assessments.append(assessment)
        
        return assessment

    def _identify_dangerous_terrain(
        self,
        terrain_type: TerrainType,
        elevation: float,
        escape_routes: int,
    ) -> List[DangerousTerrain]:
        """Identify dangerous terrain features to avoid."""
        dangerous = []
        
        # Entrapping terrain often has dangerous features
        if terrain_type == TerrainType.ENTRAPPING:
            if elevation < -0.5:
                dangerous.append(DangerousTerrain.HEAVENS_WELL)
            if escape_routes <= 1:
                dangerous.append(DangerousTerrain.HEAVENS_JAIL)
        
        # Encircled terrain
        if terrain_type == TerrainType.ENCIRCLED:
            dangerous.append(DangerousTerrain.HEAVENS_NET)
            if elevation < -0.3:
                dangerous.append(DangerousTerrain.HEAVENS_PIT)
        
        return dangerous

    def _calculate_advantages(
        self,
        elevation: float,
        water_access: bool,
        water_at_back: bool,
        cover: float,
        observation: float,
        escape_routes: int,
    ) -> List[TerrainAdvantage]:
        """Calculate friendly positional advantages."""
        advantages = []
        
        # Height advantage
        if elevation > 0.3:
            advantages.append(TerrainAdvantage(
                advantage_type=PositionalAdvantage.HEIGHT,
                value=min(1.0, elevation),
                description="High ground provides defensive advantage and observation",
                exploitable=True,
                enemy_aware=True,
            ))
        
        # Water access
        if water_access and not water_at_back:
            advantages.append(TerrainAdvantage(
                advantage_type=PositionalAdvantage.WATER,
                value=0.7,
                description="Water access for supply and hydration",
                exploitable=True,
                enemy_aware=False,
            ))
        
        # Sunny side (assume we're on it if we have height)
        if elevation > 0.3:
            advantages.append(TerrainAdvantage(
                advantage_type=PositionalAdvantage.SUNNY_SIDE,
                value=0.6,
                description="Sunny side provides better visibility and morale",
                exploitable=True,
                enemy_aware=False,
            ))
        
        # Cover
        if cover > 0.6:
            advantages.append(TerrainAdvantage(
                advantage_type=PositionalAdvantage.COVER,
                value=cover,
                description="Natural concealment for troops",
                exploitable=True,
                enemy_aware=False,
            ))
        
        # Observation
        if observation > 0.7:
            advantages.append(TerrainAdvantage(
                advantage_type=PositionalAdvantage.OBSERVATION,
                value=observation,
                description="Clear fields of view to detect enemy",
                exploitable=True,
                enemy_aware=True,
            ))
        
        # Escape routes
        if escape_routes >= 3:
            advantages.append(TerrainAdvantage(
                advantage_type=PositionalAdvantage.ESCAPE_ROUTES,
                value=min(1.0, escape_routes / 5.0),
                description="Multiple avenues of withdrawal",
                exploitable=True,
                enemy_aware=False,
            ))
        
        return advantages

    def _estimate_enemy_advantages(
        self,
        elevation: float,
        water_access: bool,
    ) -> List[TerrainAdvantage]:
        """Estimate enemy advantages (simplified)."""
        advantages = []
        
        # If we don't have height, they might
        if elevation < -0.3:
            advantages.append(TerrainAdvantage(
                advantage_type=PositionalAdvantage.HEIGHT,
                value=abs(elevation),
                description="Enemy holds high ground",
                exploitable=False,
                enemy_aware=True,
            ))
        
        return advantages

    def _calculate_overall_advantage(
        self,
        friendly: List[TerrainAdvantage],
        enemy: List[TerrainAdvantage],
    ) -> float:
        """Calculate overall terrain advantage (-1 to 1)."""
        friendly_score = sum(adv.value for adv in friendly) / max(1, len(friendly))
        enemy_score = sum(adv.value for adv in enemy) / max(1, len(enemy))
        
        if len(enemy) == 0:
            enemy_score = 0.3  # Assume some baseline capability
        
        # Normalize to -1 to 1
        return (friendly_score - enemy_score)

    def _calculate_defensibility(
        self,
        elevation: float,
        cover: float,
        escape_routes: int,
    ) -> float:
        """Calculate how defensible the position is (0-1)."""
        # Height is major factor
        height_factor = max(0, elevation) * 0.4
        
        # Cover provides defensive value
        cover_factor = cover * 0.3
        
        # Escape routes prevent being trapped
        escape_factor = min(1.0, escape_routes / 4.0) * 0.3
        
        return min(1.0, height_factor + cover_factor + escape_factor)

    def _calculate_mobility(
        self,
        terrain_type: TerrainType,
        dangerous_features: List[DangerousTerrain],
        season: str,
        weather: str,
    ) -> float:
        """Calculate mobility on this terrain (0-1)."""
        # Base mobility by terrain type
        mobility_base = {
            TerrainType.DISPERSIVE: 0.9,  # Home ground, easy
            TerrainType.LIGHT: 0.8,  # Shallow enemy territory
            TerrainType.CONTENTIOUS: 0.7,  # Contested
            TerrainType.TRAVERSABLE: 0.9,  # Open movement
            TerrainType.FOCAL: 0.7,  # Strategic junction
            TerrainType.HEAVY: 0.6,  # Deep enemy territory
            TerrainType.ENTRAPPING: 0.3,  # Narrow passes
            TerrainType.ENCIRCLED: 0.2,  # Surrounded
            TerrainType.FATAL: 0.4,  # Desperate
        }
        
        mobility = mobility_base.get(terrain_type, 0.5)
        
        # Dangerous features reduce mobility
        mobility -= len(dangerous_features) * 0.15
        
        # Seasonal effects (from Art of War)
        if season in ["spring", "autumn"]:
            mobility -= 0.1  # "In spring and autumn do not move troops"
        
        # Weather effects
        if weather in ["rain", "snow", "fog"]:
            mobility -= 0.2
        
        return max(0.1, min(1.0, mobility))

    def _get_terrain_strategy(
        self,
        terrain_type: TerrainType,
        overall_advantage: float,
    ) -> PositionalStrategy:
        """
        Get Sun Tzu's recommended strategy for terrain type.
        
        Direct quotes from Chapter 11 of Art of War.
        """
        strategies = {
            TerrainType.DISPERSIVE: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On dispersive terrain, do not engage",
                should_engage=False,
                movement_guidance="Keep forces unified, prevent scattering",
                force_disposition="Compact defensive formation",
                priority_actions=[
                    "Unify the resolve of troops",
                    "Prevent troops from returning home",
                    "Establish strong defensive position",
                    "Maintain communication with capital",
                ],
                things_to_avoid=[
                    "Battle (troops want to return home)",
                    "Dispersing forces",
                    "Long campaigns",
                ],
                success_factors=[
                    "Strong leadership",
                    "Clear mission understanding",
                    "Morale maintenance",
                ],
                failure_risks=[
                    "Troops desert to return home",
                    "Low morale",
                    "Divided attention",
                ],
            ),
            
            TerrainType.LIGHT: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On light terrain, do not halt",
                should_engage=False,
                movement_guidance="Keep moving forward, don't stop",
                force_disposition="Mobile, aggressive advance",
                priority_actions=[
                    "Continue advancing",
                    "Secure supply lines",
                    "Prevent enemy from cutting retreat",
                    "Maintain momentum",
                ],
                things_to_avoid=[
                    "Stopping/camping",
                    "Extended defensive positions",
                    "Getting cut off from home",
                ],
                success_factors=[
                    "Speed of advance",
                    "Supply line security",
                    "Unified movement",
                ],
                failure_risks=[
                    "Supply line cut",
                    "Enemy counterattack on retreat route",
                    "Troops want to return",
                ],
            ),
            
            TerrainType.CONTENTIOUS: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On contentious terrain, do not attack",
                should_engage=False,
                movement_guidance="If enemy holds it, don't attack; withdraw and lure them",
                force_disposition="Flexible, ready to exploit enemy mistakes",
                priority_actions=[
                    "If you arrive first, occupy heights and sunny side",
                    "If enemy there first, withdraw and lure them out",
                    "Prepare ambush positions",
                    "Don't waste forces in direct assault",
                ],
                things_to_avoid=[
                    "Attacking prepared positions",
                    "Fighting for it if enemy controls heights",
                    "Prolonged engagement",
                ],
                success_factors=[
                    "Arriving first",
                    "Occupying heights",
                    "Enemy makes mistakes",
                ],
                failure_risks=[
                    "Enemy occupies first",
                    "Costly frontal assault",
                    "Mutual exhaustion",
                ],
            ),
            
            TerrainType.TRAVERSABLE: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On traversable terrain, do not get cut off",
                should_engage=True if overall_advantage > 0 else False,
                movement_guidance="Ensure communication lines remain open",
                force_disposition="Mobile with secure flanks",
                priority_actions=[
                    "Maintain communication lines",
                    "Secure flanks",
                    "Prepare withdrawal routes",
                    "Engage if advantageous",
                ],
                things_to_avoid=[
                    "Overextending",
                    "Ignoring flanks",
                    "Losing communication",
                ],
                success_factors=[
                    "Mobility",
                    "Communication",
                    "Flexible response",
                ],
                failure_risks=[
                    "Enemy severs communication",
                    "Flanks turned",
                    "Retreat blocked",
                ],
            ),
            
            TerrainType.FOCAL: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On focal terrain, ally with neighboring states",
                should_engage=False,
                movement_guidance="Diplomatic efforts first",
                force_disposition="Minimal force, maximum diplomacy",
                priority_actions=[
                    "Form alliances with surrounding states",
                    "First to arrive gains advantage",
                    "Prevent enemy from gaining allies",
                    "Control strategic junction",
                ],
                things_to_avoid=[
                    "Alienating potential allies",
                    "Fighting without allies",
                    "Letting enemy arrive first",
                ],
                success_factors=[
                    "Diplomatic skill",
                    "Speed of arrival",
                    "Alliance building",
                ],
                failure_risks=[
                    "Enemy gains allies",
                    "Isolated position",
                    "Multi-front war",
                ],
            ),
            
            TerrainType.HEAVY: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On heavy terrain, plunder",
                should_engage=True,
                movement_guidance="Live off enemy land",
                force_disposition="Aggressive, self-sufficient",
                priority_actions=[
                    "Forage from enemy territory",
                    "Maintain supply from enemy resources",
                    "Keep troops unified",
                    "Destroy enemy resources to prevent use",
                ],
                things_to_avoid=[
                    "Extended supply lines from home",
                    "Dividing forces",
                    "Becoming surrounded",
                ],
                success_factors=[
                    "Local resource acquisition",
                    "Force concentration",
                    "Aggressive posture",
                ],
                failure_risks=[
                    "Supply exhaustion",
                    "Encirclement",
                    "Popular uprising",
                ],
            ),
            
            TerrainType.ENTRAPPING: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On entrapping terrain, keep moving",
                should_engage=False,
                movement_guidance="Don't halt, keep moving through",
                force_disposition="Mobile column, scouts forward",
                priority_actions=[
                    "Move through quickly",
                    "Don't stop or camp",
                    "Scouts forward and rear",
                    "Protect column from ambush",
                ],
                things_to_avoid=[
                    "Stopping",
                    "Camping",
                    "Letting enemy block passage",
                    "Fighting in confined space",
                ],
                success_factors=[
                    "Speed",
                    "Continuous movement",
                    "Good scouting",
                ],
                failure_risks=[
                    "Ambush",
                    "Enemy blocks passage",
                    "Column fragmented",
                ],
            ),
            
            TerrainType.ENCIRCLED: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On encircled terrain, use stratagem",
                should_engage=False,
                movement_guidance="Use deception to escape",
                force_disposition="Deceptive, focused on escape",
                priority_actions=[
                    "Use deception and stratagem",
                    "Find or create escape route",
                    "Fake surrender to buy time",
                    "Night breakout",
                ],
                things_to_avoid=[
                    "Direct confrontation",
                    "Panic",
                    "Wasting resources",
                ],
                success_factors=[
                    "Clever stratagem",
                    "Enemy complacency",
                    "Coordinated breakout",
                ],
                failure_risks=[
                    "Annihilation",
                    "Surrender",
                    "Complete loss",
                ],
            ),
            
            TerrainType.FATAL: PositionalStrategy(
                terrain_type=terrain_type,
                strategic_principle="On fatal terrain, fight",
                should_engage=True,
                movement_guidance="Only survival is swift battle",
                force_disposition="All-out attack, no reserve",
                priority_actions=[
                    "Make clear survival requires victory",
                    "Burn boats/supplies to show no retreat",
                    "All-out attack",
                    "Unity through desperation",
                ],
                things_to_avoid=[
                    "Defensive posture",
                    "Hesitation",
                    "Keeping reserves",
                ],
                success_factors=[
                    "Desperate courage",
                    "Total commitment",
                    "Swift decisive action",
                ],
                failure_risks=[
                    "Annihilation if defeated",
                    "No retreat option",
                    "Complete loss",
                ],
            ),
        }
        
        return strategies.get(terrain_type, PositionalStrategy(
            terrain_type=terrain_type,
            strategic_principle="Unknown terrain type",
            should_engage=False,
            movement_guidance="Proceed with caution",
            force_disposition="Defensive",
            priority_actions=["Assess situation"],
            things_to_avoid=["Hasty action"],
            success_factors=["Information"],
            failure_risks=["Unknown"],
        ))

    def _generate_tactical_recommendations(
        self,
        terrain_type: TerrainType,
        advantages: List[TerrainAdvantage],
        dangerous_features: List[DangerousTerrain],
        season: str,
        weather: str,
    ) -> List[str]:
        """Generate specific tactical recommendations."""
        recommendations = []
        
        # Positional recommendations
        for advantage in advantages:
            if advantage.advantage_type == PositionalAdvantage.HEIGHT:
                recommendations.append(
                    "Occupy high ground and sunny side - Sun Tzu: 'One who occupies high ground and faces the sunny side will surely win'"
                )
            elif advantage.advantage_type == PositionalAdvantage.WATER:
                recommendations.append(
                    "Secure water access but do not camp with river at back"
                )
            elif advantage.advantage_type == PositionalAdvantage.COVER:
                recommendations.append(
                    "Utilize natural concealment for ambush and defense"
                )
        
        # Dangerous terrain warnings
        for danger in dangerous_features:
            if danger == DangerousTerrain.HEAVENS_WELL:
                recommendations.append(
                    "WARNING: Avoid deep valleys with cliffs - Heaven's Well trap"
                )
            elif danger == DangerousTerrain.HEAVENS_PIT:
                recommendations.append(
                    "WARNING: Do not enter positions surrounded by heights"
                )
        
        # Seasonal recommendations
        if season in ["spring", "autumn"]:
            recommendations.append(
                "Sun Tzu warns: 'In spring and autumn do not move troops' - consider timing"
            )
        
        # Weather recommendations
        if weather == "rain":
            recommendations.append(
                "Rain reduces mobility and morale - consider delaying operations"
            )
        elif weather == "fog":
            recommendations.append(
                "Fog provides concealment but reduces observation - use for surprise"
            )
        
        return recommendations

    def compare_positions(
        self,
        position_a: Dict[str, Any],
        position_b: Dict[str, Any],
    ) -> Tuple[str, float, List[str]]:
        """
        Compare two positions and recommend which to occupy.
        
        Returns: (recommended_position, confidence, reasons)
        """
        # Analyze both positions
        assessment_a = self.analyze_terrain(**position_a)
        assessment_b = self.analyze_terrain(**position_b)
        
        # Compare overall advantages
        score_a = assessment_a.overall_advantage
        score_b = assessment_b.overall_advantage
        
        # Factor in defensibility
        score_a += assessment_a.defensibility * 0.5
        score_b += assessment_b.defensibility * 0.5
        
        # Factor in mobility
        score_a += assessment_a.mobility * 0.3
        score_b += assessment_b.mobility * 0.3
        
        reasons = []
        
        if score_a > score_b + 0.3:
            recommended = "Position A"
            confidence = min(0.95, 0.5 + (score_a - score_b) / 2)
            reasons.append(f"Position A has superior overall advantage ({assessment_a.overall_advantage:.2f} vs {assessment_b.overall_advantage:.2f})")
            if assessment_a.defensibility > assessment_b.defensibility:
                reasons.append(f"Position A more defensible ({assessment_a.defensibility:.2f} vs {assessment_b.defensibility:.2f})")
        elif score_b > score_a + 0.3:
            recommended = "Position B"
            confidence = min(0.95, 0.5 + (score_b - score_a) / 2)
            reasons.append(f"Position B has superior overall advantage ({assessment_b.overall_advantage:.2f} vs {assessment_a.overall_advantage:.2f})")
            if assessment_b.defensibility > assessment_a.defensibility:
                reasons.append(f"Position B more defensible ({assessment_b.defensibility:.2f} vs {assessment_a.defensibility:.2f})")
        else:
            recommended = "Position A (marginal)"
            confidence = 0.5
            reasons.append("Positions roughly equivalent")
            reasons.append("Choose based on strategic objectives")
        
        return (recommended, confidence, reasons)

    def get_statistics(self) -> Dict[str, Any]:
        """Get terrain analysis statistics."""
        if self.total_assessments > 0:
            engagement_rate = self.engagements_recommended / self.total_assessments
        else:
            engagement_rate = 0.0
        
        return {
            "total_assessments": self.total_assessments,
            "engagements_recommended": self.engagements_recommended,
            "engagement_rate": engagement_rate,
            "assessments_history": len(self.assessments),
        }


# Example usage
if __name__ == "__main__":
    print("=== SUN TZU TERRAIN ANALYSIS DEMO ===\n")
    
    terrain_analyzer = TerrainAnalysis()
    
    print("=== SCENARIO 1: Heavy Terrain (Deep Enemy Territory) ===")
    assessment1 = terrain_analyzer.analyze_terrain(
        terrain_type=TerrainType.HEAVY,
        elevation_advantage=0.5,
        water_access=True,
        cover_available=0.6,
        observation_quality=0.7,
        escape_routes=2,
    )
    
    print(f"Terrain Type: {assessment1.terrain_type.name}")
    print(f"Overall Advantage: {assessment1.overall_advantage:.2f}")
    print(f"Defensibility: {assessment1.defensibility:.2f}")
    print(f"Mobility: {assessment1.mobility:.2f}")
    print(f"\nSun Tzu's Principle: {assessment1.recommended_strategy.strategic_principle}")
    print(f"Should Engage: {assessment1.recommended_strategy.should_engage}")
    print(f"\nMovement Guidance: {assessment1.recommended_strategy.movement_guidance}")
    print(f"\nPriority Actions:")
    for action in assessment1.recommended_strategy.priority_actions:
        print(f"  - {action}")
    
    print("\n=== SCENARIO 2: Fatal Terrain (Desperate Ground) ===")
    assessment2 = terrain_analyzer.analyze_terrain(
        terrain_type=TerrainType.FATAL,
        elevation_advantage=-0.3,
        water_access=False,
        escape_routes=0,
        cover_available=0.3,
    )
    
    print(f"Terrain Type: {assessment2.terrain_type.name}")
    print(f"Sun Tzu's Principle: {assessment2.recommended_strategy.strategic_principle}")
    print(f"Should Engage: {assessment2.recommended_strategy.should_engage}")
    print(f"\nForce Disposition: {assessment2.recommended_strategy.force_disposition}")
    print(f"\nSuccess Factors:")
    for factor in assessment2.recommended_strategy.success_factors:
        print(f"  - {factor}")
    
    print("\n=== SCENARIO 3: Contentious Terrain ===")
    assessment3 = terrain_analyzer.analyze_terrain(
        terrain_type=TerrainType.CONTENTIOUS,
        elevation_advantage=0.0,
        water_access=True,
        cover_available=0.5,
        observation_quality=0.6,
        escape_routes=3,
    )
    
    print(f"Terrain Type: {assessment3.terrain_type.name}")
    print(f"Sun Tzu's Principle: {assessment3.recommended_strategy.strategic_principle}")
    print(f"\nThings to Avoid:")
    for avoid in assessment3.recommended_strategy.things_to_avoid:
        print(f"  - {avoid}")
    
    print("\n=== TACTICAL RECOMMENDATIONS ===")
    for recommendation in assessment1.tactical_recommendations:
        print(f"  - {recommendation}")
    
    print("\n=== POSITION COMPARISON ===")
    position_a = {
        "terrain_type": TerrainType.TRAVERSABLE,
        "elevation_advantage": 0.7,
        "water_access": True,
        "cover_available": 0.6,
        "observation_quality": 0.8,
        "escape_routes": 3,
    }
    
    position_b = {
        "terrain_type": TerrainType.CONTENTIOUS,
        "elevation_advantage": 0.3,
        "water_access": False,
        "cover_available": 0.7,
        "observation_quality": 0.5,
        "escape_routes": 2,
    }
    
    recommended, confidence, reasons = terrain_analyzer.compare_positions(
        position_a,
        position_b,
    )
    
    print(f"Recommended: {recommended}")
    print(f"Confidence: {confidence:.1%}")
    print("Reasons:")
    for reason in reasons:
        print(f"  - {reason}")
    
    print("\n=== STATISTICS ===")
    stats = terrain_analyzer.get_statistics()
    print(f"Total Assessments: {stats['total_assessments']}")
    print(f"Engagement Rate: {stats['engagement_rate']:.1%}")

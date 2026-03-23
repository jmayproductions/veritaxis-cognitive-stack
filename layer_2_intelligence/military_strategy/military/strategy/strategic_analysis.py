"""
Strategic Analysis
==================

Comprehensive strategic analysis based on Sun Tzu's Art of War.
Implements the "Five Factors" and strategic decision-making framework.

Key principles from Art of War:
- Know yourself and know your enemy
- Attack where they are unprepared
- Appear where they do not expect
- Win without fighting (supreme excellence)
- Deception is the foundation of warfare

Usage:
    from core.intelligence.military.strategy import StrategyEngine, VictoryConditions

    strategy = StrategyEngine()
    assessment = strategy.assess_situation(
        friendly_strength=1000,
        enemy_strength=1500,
        terrain_advantage=0.7,
        morale=0.8
    )
    recommendation = strategy.recommend_action(assessment)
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


class StrategicPrinciple(Enum):
    """Sun Tzu's strategic principles."""
    # Core principles
    KNOW_ENEMY_KNOW_SELF = "know_enemy_know_self"  # "Know your enemy and know yourself"
    WIN_WITHOUT_FIGHTING = "win_without_fighting"  # Supreme excellence
    DECEPTION = "deception"  # Warfare is the way of deception
    SPEED = "speed"  # Rapidity is the essence
    ADAPTABILITY = "adaptability"  # Like water adapting to terrain
    
    # Tactical principles
    ATTACK_WEAKNESS = "attack_weakness"  # Attack where unprepared
    AVOID_STRENGTH = "avoid_strength"  # Avoid what is strong
    UNITY_OF_COMMAND = "unity_of_command"  # Single authority
    ECONOMY_OF_FORCE = "economy_of_force"  # Minimum expenditure
    
    # Offensive principles
    INDIRECT_APPROACH = "indirect_approach"  # Go by circuitous routes
    CONCENTRATION = "concentration"  # Mass at decisive point
    SURPRISE = "surprise"  # Attack where unexpected
    
    # Defensive principles
    INVINCIBILITY = "invincibility"  # Make yourself invincible first
    PATIENCE = "patience"  # Wait for enemy mistakes
    POSITION = "position"  # Hold advantageous ground


class StrategicPosition(Enum):
    """Strategic positions relative to enemy."""
    OVERWHELMING_SUPERIORITY = "overwhelming_superiority"  # 10:1+ advantage
    SUPERIOR = "superior"  # 2:1 to 10:1 advantage
    PARITY = "parity"  # Roughly equal
    INFERIOR = "inferior"  # 1:2 to 1:10 disadvantage
    DESPERATE = "desperate"  # 1:10+ disadvantage


class VictoryConditions(Enum):
    """Conditions for victory assessment."""
    CERTAIN_VICTORY = "certain_victory"  # All factors favorable
    PROBABLE_VICTORY = "probable_victory"  # Most factors favorable
    UNCERTAIN = "uncertain"  # Mixed factors
    PROBABLE_DEFEAT = "probable_defeat"  # Most factors unfavorable
    CERTAIN_DEFEAT = "certain_defeat"  # All factors unfavorable


@dataclass
class FiveFactors:
    """
    Sun Tzu's Five Fundamental Factors.
    
    The Art of War opens with five factors to assess:
    1. The Way (Tao) - Moral alignment of people with ruler
    2. Heaven - Timing, seasons, weather
    3. Earth - Terrain, distances
    4. Commander - Wisdom, credibility, benevolence, courage, strictness
    5. Method/Discipline - Organization, logistics, supply
    """
    tao: float  # 0-1: Unity/morale/alignment
    heaven: float  # 0-1: Temporal advantages (timing, weather)
    earth: float  # 0-1: Terrain/geographical advantages
    commander: float  # 0-1: Leadership quality
    method: float  # 0-1: Organization/discipline/logistics
    
    def calculate_overall_strength(self) -> float:
        """Calculate overall strategic strength from five factors."""
        # Weighted average (equal weights as per classical interpretation)
        return (self.tao + self.heaven + self.earth + self.commander + self.method) / 5.0


@dataclass
class SituationAssessment:
    """Comprehensive situation assessment."""
    # Force comparison
    friendly_strength: int
    enemy_strength: int
    force_ratio: float  # Friendly/enemy
    
    # Five factors
    friendly_factors: FiveFactors
    enemy_factors: FiveFactors
    
    # Relative position
    strategic_position: StrategicPosition
    victory_conditions: VictoryConditions
    
    # Specific assessments
    terrain_advantage: float  # -1 to 1 (negative favors enemy)
    morale_advantage: float  # -1 to 1
    timing_advantage: float  # -1 to 1
    information_advantage: float  # -1 to 1 (knowledge of enemy)
    
    # Recommendations
    recommended_principle: StrategicPrinciple
    should_engage: bool
    confidence: float  # 0-1
    reasoning: List[str] = field(default_factory=list)
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class StrategicOption:
    """Strategic option with assessment."""
    option_id: str
    principle: StrategicPrinciple
    description: str
    success_probability: float  # 0-1
    cost: float  # 0-1 (resources/casualties)
    time_required: float  # Hours/days
    risks: List[str]
    benefits: List[str]
    preconditions: List[str]


class StrategyEngine(BaseModule):
    """
    Strategic analysis engine based on Sun Tzu's Art of War.
    
    Implements classical principles:
    1. Five Factors Assessment
    2. Know Enemy/Know Self principle
    3. Strategic decision framework
    4. Victory condition evaluation
    5. Tactical recommendations
    
    Key quotes integrated:
    - "If you know the enemy and know yourself, you need not fear the result of a hundred battles"
    - "The supreme art of war is to subdue the enemy without fighting"
    - "All warfare is based on deception"
    - "Appear where they do not expect it"
    - "Attack where they are unprepared"
    """

    # Force ratio thresholds (from Sun Tzu's tactical guidance)
    RATIO_OVERWHELMING = 10.0  # 10:1 - Surround them
    RATIO_SUPERIOR_HIGH = 5.0  # 5:1 - Attack them
    RATIO_SUPERIOR = 2.0  # 2:1 - Divide them
    RATIO_PARITY = 1.0  # 1:1 - Able to fight
    RATIO_INFERIOR = 0.5  # 1:2 - Able to withdraw
    RATIO_DESPERATE = 0.1  # 1:10 - Able to evade

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Historical assessments
        self.assessments: List[SituationAssessment] = []
        
        # Strategic options database
        self.strategic_options: Dict[StrategicPrinciple, List[StrategicOption]] = {}
        
        # Statistics
        self.total_assessments: int = 0
        self.engagements_recommended: int = 0
        self.withdrawals_recommended: int = 0

    def assess_situation(
        self,
        base_strength: int,
        enemy_strength: int,
        friendly_factors: Optional[FiveFactors] = None,
        enemy_factors: Optional[FiveFactors] = None,
        terrain_advantage: float = 0.0,
        morale: float = 0.7,
        timing: float = 0.5,
        intelligence: float = 0.5,
    ) -> SituationAssessment:
        """
        Comprehensive situation assessment.
        
        Implements Sun Tzu's principle:
        "Now the reasons a lord and his generals conquer the enemy 
        whenever they move and their achievements surpass the masses 
        are foreknowledge"
        """
        self.total_assessments += 1
        
        # Calculate force ratio
        if enemy_strength > 0:
            force_ratio = base_strength / enemy_strength
        else:
            force_ratio = float('inf')
        
        # Default five factors if not provided
        if friendly_factors is None:
            friendly_factors = FiveFactors(
                tao=morale,
                heaven=timing,
                earth=max(0.0, terrain_advantage),
                commander=0.7,  # Assume competent
                method=0.7,  # Assume organized
            )
        
        if enemy_factors is None:
            # Estimate enemy factors (inverse of advantages)
            enemy_factors = FiveFactors(
                tao=0.7,  # Assume moderate morale
                heaven=1.0 - timing,
                earth=max(0.0, -terrain_advantage),
                commander=0.6,  # Assume slightly less capable
                method=0.6,
            )
        
        # Determine strategic position
        strategic_position = self._determine_position(force_ratio)
        
        # Calculate overall advantages
        friendly_overall = friendly_factors.calculate_overall_strength()
        enemy_overall = enemy_factors.calculate_overall_strength()
        
        # Assess victory conditions
        victory_conditions = self._assess_victory_conditions(
            force_ratio,
            friendly_overall,
            enemy_overall,
            terrain_advantage,
            intelligence
        )
        
        # Determine recommended principle and engagement decision
        recommended_principle, should_engage, confidence, reasoning = self._recommend_strategy(
            strategic_position,
            victory_conditions,
            force_ratio,
            friendly_factors,
            terrain_advantage,
            intelligence
        )
        
        # Create assessment
        assessment = SituationAssessment(
            friendly_strength=base_strength,
            enemy_strength=enemy_strength,
            force_ratio=force_ratio,
            friendly_factors=friendly_factors,
            enemy_factors=enemy_factors,
            strategic_position=strategic_position,
            victory_conditions=victory_conditions,
            terrain_advantage=terrain_advantage,
            morale_advantage=morale - 0.7,  # Relative to assumed enemy morale
            timing_advantage=timing - 0.5,
            information_advantage=intelligence - 0.5,
            recommended_principle=recommended_principle,
            should_engage=should_engage,
            confidence=confidence,
            reasoning=reasoning,
        )
        
        self.assessments.append(assessment)
        
        if should_engage:
            self.engagements_recommended += 1
        else:
            self.withdrawals_recommended += 1
        
        return assessment

    def _determine_position(self, force_ratio: float) -> StrategicPosition:
        """Determine strategic position from force ratio."""
        if force_ratio >= self.RATIO_OVERWHELMING:
            return StrategicPosition.OVERWHELMING_SUPERIORITY
        elif force_ratio >= self.RATIO_SUPERIOR:
            return StrategicPosition.SUPERIOR
        elif force_ratio >= self.RATIO_INFERIOR:
            return StrategicPosition.PARITY
        elif force_ratio >= self.RATIO_DESPERATE:
            return StrategicPosition.INFERIOR
        else:
            return StrategicPosition.DESPERATE

    def _assess_victory_conditions(
        self,
        force_ratio: float,
        friendly_overall: float,
        enemy_overall: float,
        terrain: float,
        intelligence: float,
    ) -> VictoryConditions:
        """
        Assess victory conditions based on all factors.
        
        Sun Tzu: "One who knows the enemy and knows himself will not be 
        endangered in a hundred engagements"
        """
        # Count favorable factors
        favorable_count = 0
        total_factors = 5
        
        # 1. Force ratio
        if force_ratio >= 2.0:
            favorable_count += 1
        elif force_ratio < 0.5:
            favorable_count -= 1
        
        # 2. Overall strategic strength
        if friendly_overall > enemy_overall + 0.2:
            favorable_count += 1
        elif friendly_overall < enemy_overall - 0.2:
            favorable_count -= 1
        
        # 3. Terrain
        if terrain > 0.3:
            favorable_count += 1
        elif terrain < -0.3:
            favorable_count -= 1
        
        # 4. Intelligence/Information
        if intelligence > 0.7:
            favorable_count += 1
        elif intelligence < 0.3:
            favorable_count -= 1
        
        # 5. Combined advantage
        total_advantage = (force_ratio - 1.0) + terrain + (intelligence - 0.5)
        if total_advantage > 1.0:
            favorable_count += 1
        elif total_advantage < -1.0:
            favorable_count -= 1
        
        # Determine victory conditions
        if favorable_count >= 4:
            return VictoryConditions.CERTAIN_VICTORY
        elif favorable_count >= 2:
            return VictoryConditions.PROBABLE_VICTORY
        elif favorable_count >= -1:
            return VictoryConditions.UNCERTAIN
        elif favorable_count >= -3:
            return VictoryConditions.PROBABLE_DEFEAT
        else:
            return VictoryConditions.CERTAIN_DEFEAT

    def _recommend_strategy(
        self,
        position: StrategicPosition,
        victory_conditions: VictoryConditions,
        force_ratio: float,
        factors: FiveFactors,
        terrain: float,
        intelligence: float,
    ) -> Tuple[StrategicPrinciple, bool, float, List[str]]:
        """
        Recommend strategic principle and engagement decision.
        
        Returns: (principle, should_engage, confidence, reasoning)
        """
        reasoning = []
        should_engage = False
        confidence = 0.5
        
        # Sun Tzu's strategic guidance based on position
        if position == StrategicPosition.OVERWHELMING_SUPERIORITY:
            # "When ten to the enemy's one, surround them"
            principle = StrategicPrinciple.CONCENTRATION
            should_engage = True
            confidence = 0.95
            reasoning.append(f"Overwhelming superiority ({force_ratio:.1f}:1) - surround and annihilate")
            reasoning.append("Apply maximum pressure from all sides")
            
        elif position == StrategicPosition.SUPERIOR:
            if force_ratio >= 5.0:
                # "When five times their strength, attack them"
                principle = StrategicPrinciple.ATTACK_WEAKNESS
                should_engage = True
                confidence = 0.9
                reasoning.append(f"Superior strength ({force_ratio:.1f}:1) - attack decisively")
            else:
                # "When double their strength, divide them"
                principle = StrategicPrinciple.INDIRECT_APPROACH
                should_engage = True
                confidence = 0.8
                reasoning.append(f"2:1 advantage - divide enemy forces and attack separately")
            
        elif position == StrategicPosition.PARITY:
            # "If equally matched, you can fight"
            # But only if other factors favor us
            if victory_conditions in [VictoryConditions.CERTAIN_VICTORY, VictoryConditions.PROBABLE_VICTORY]:
                principle = StrategicPrinciple.DECEPTION
                should_engage = True
                confidence = 0.7
                reasoning.append("Equal forces but favorable conditions")
                reasoning.append("Use deception and surprise to create advantage")
            else:
                principle = StrategicPrinciple.INVINCIBILITY
                should_engage = False
                confidence = 0.6
                reasoning.append("Equal forces without clear advantage")
                reasoning.append("Make yourself invincible first, await enemy mistakes")
            
        elif position == StrategicPosition.INFERIOR:
            # "If weaker, be capable of withdrawing"
            if intelligence > 0.8 and terrain > 0.5:
                # Exception: Perfect knowledge + terrain advantage
                principle = StrategicPrinciple.SURPRISE
                should_engage = True
                confidence = 0.6
                reasoning.append("Inferior numbers but perfect intelligence and terrain")
                reasoning.append("Strike where unprepared using element of surprise")
            else:
                principle = StrategicPrinciple.AVOID_STRENGTH
                should_engage = False
                confidence = 0.8
                reasoning.append(f"Inferior strength ({force_ratio:.2f}:1)")
                reasoning.append("Avoid strength, preserve forces, seek advantage")
            
        else:  # DESPERATE
            # "If outmatched, be capable of eluding them"
            principle = StrategicPrinciple.ADAPTABILITY
            should_engage = False
            confidence = 0.95
            reasoning.append(f"Desperate situation ({force_ratio:.2f}:1)")
            reasoning.append("Avoid engagement, evade and survive")
            reasoning.append("Wait for circumstances to change")
        
        # Additional reasoning based on factors
        if factors.tao < 0.5:
            reasoning.append("WARNING: Low morale/unity - address before engagement")
        if factors.commander < 0.6:
            reasoning.append("WARNING: Leadership concerns - may need replacement")
        if intelligence < 0.5:
            reasoning.append("Insufficient intelligence - reconnaissance needed")
        
        return (principle, should_engage, confidence, reasoning)

    def generate_strategic_options(
        self,
        assessment: SituationAssessment,
    ) -> List[StrategicOption]:
        """Generate specific strategic options based on assessment."""
        options = []
        
        position = assessment.strategic_position
        principle = assessment.recommended_principle
        
        # Generate options based on Sun Tzu's tactical principles
        if position == StrategicPosition.OVERWHELMING_SUPERIORITY:
            options.append(StrategicOption(
                option_id="ENCIRCLE",
                principle=StrategicPrinciple.CONCENTRATION,
                description="Encircle enemy forces and cut off escape",
                success_probability=0.95,
                cost=0.2,
                time_required=24,
                risks=["Enemy breakout attempt", "Overextension of forces"],
                benefits=["Complete annihilation", "Capture of equipment", "Psychological impact"],
                preconditions=["Maintain force cohesion", "Secure supply lines"],
            ))
            
        elif position == StrategicPosition.SUPERIOR:
            options.append(StrategicOption(
                option_id="DIVIDE_CONQUER",
                principle=StrategicPrinciple.INDIRECT_APPROACH,
                description="Feint in one direction, attack in another to divide enemy",
                success_probability=0.85,
                cost=0.3,
                time_required=48,
                risks=["Enemy detects deception", "Coordination challenges"],
                benefits=["Fight smaller detachments", "Exploit enemy mistakes", "Conserve forces"],
                preconditions=["Good intelligence", "Mobile forces", "Communication capability"],
            ))
            
        elif principle == StrategicPrinciple.WIN_WITHOUT_FIGHTING:
            options.append(StrategicOption(
                option_id="DIPLOMATIC_VICTORY",
                principle=StrategicPrinciple.WIN_WITHOUT_FIGHTING,
                description="Undermine enemy alliances, attack their strategy",
                success_probability=0.6,
                cost=0.1,
                time_required=240,  # 10 days
                risks=["Time favors enemy", "Diplomacy fails"],
                benefits=["No casualties", "Preserve resources", "Gain allies"],
                preconditions=["Political leverage", "Time available", "Enemy has weak alliances"],
            ))
        
        elif principle == StrategicPrinciple.DECEPTION:
            options.append(StrategicOption(
                option_id="FEIGN_RETREAT",
                principle=StrategicPrinciple.DECEPTION,
                description="Feign retreat to lure enemy into ambush",
                success_probability=0.75,
                cost=0.4,
                time_required=12,
                risks=["Retreat becomes real", "Ambush detected", "Morale impact"],
                benefits=["Enemy overextends", "Fight on chosen ground", "Psychological advantage"],
                preconditions=["Disciplined troops", "Prepared ambush position", "Enemy is aggressive"],
            ))
        
        elif principle == StrategicPrinciple.INVINCIBILITY:
            options.append(StrategicOption(
                option_id="FORTIFY_WAIT",
                principle=StrategicPrinciple.INVINCIBILITY,
                description="Fortify position, make yourself invincible, await opportunity",
                success_probability=0.8,
                cost=0.15,
                time_required=168,  # 7 days
                risks=["Enemy attacks first", "Besieged", "Resource depletion"],
                benefits=["Defensive advantage", "Enemy exhausts themselves", "Time to prepare"],
                preconditions=["Defensible position", "Adequate supplies", "Time available"],
            ))
        
        return options

    def apply_principle(
        self,
        principle: StrategicPrinciple,
        situation: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply strategic principle to specific situation."""
        result = {
            "principle": principle.value,
            "actions": [],
            "expected_outcome": "",
            "sun_tzu_quote": "",
        }
        
        if principle == StrategicPrinciple.KNOW_ENEMY_KNOW_SELF:
            result["actions"] = [
                "Deploy scouts and spies",
                "Conduct reconnaissance",
                "Analyze own capabilities honestly",
                "Assess enemy strengths and weaknesses",
            ]
            result["expected_outcome"] = "Perfect knowledge enables flawless victory"
            result["sun_tzu_quote"] = "Know the enemy and know yourself; in a hundred battles you will never be in peril"
            
        elif principle == StrategicPrinciple.WIN_WITHOUT_FIGHTING:
            result["actions"] = [
                "Attack enemy's strategy and plans",
                "Disrupt enemy alliances",
                "Undermine enemy morale",
                "Demonstrate overwhelming strength",
            ]
            result["expected_outcome"] = "Enemy surrenders without battle"
            result["sun_tzu_quote"] = "To subdue the enemy without fighting is the supreme excellence"
            
        elif principle == StrategicPrinciple.DECEPTION:
            result["actions"] = [
                "Display weakness when strong",
                "Feign disorder when organized",
                "Appear far when near",
                "Appear inactive when ready to strike",
            ]
            result["expected_outcome"] = "Enemy deceived, commits fatal error"
            result["sun_tzu_quote"] = "All warfare is based on deception"
            
        elif principle == StrategicPrinciple.ATTACK_WEAKNESS:
            result["actions"] = [
                "Identify enemy weak points",
                "Concentrate forces at weakness",
                "Strike decisively",
                "Exploit breakthrough",
            ]
            result["expected_outcome"] = "Rapid breakthrough, enemy collapse"
            result["sun_tzu_quote"] = "Attack where they are unprepared, appear where they do not expect"
            
        elif principle == StrategicPrinciple.AVOID_STRENGTH:
            result["actions"] = [
                "Locate enemy strong points",
                "Bypass and ignore them",
                "Force enemy to move",
                "Engage only at advantage",
            ]
            result["expected_outcome"] = "Avoid losses, preserve strength"
            result["sun_tzu_quote"] = "Avoid what is strong, attack what is weak"
        
        return result

    def get_statistics(self) -> Dict[str, Any]:
        """Get strategy engine statistics."""
        if self.total_assessments > 0:
            engagement_rate = self.engagements_recommended / self.total_assessments
        else:
            engagement_rate = 0.0
        
        return {
            "total_assessments": self.total_assessments,
            "engagements_recommended": self.engagements_recommended,
            "withdrawals_recommended": self.withdrawals_recommended,
            "engagement_rate": engagement_rate,
            "assessments_history": len(self.assessments),
        }


# Example usage
if __name__ == "__main__":
    print("=== SUN TZU STRATEGY ENGINE DEMO ===\n")
    
    strategy = StrategyEngine()
    
    print("=== SCENARIO 1: Overwhelming Superiority ===")
    assessment1 = strategy.assess_situation(
        base_strength=10000,
        enemy_strength=800,
        terrain_advantage=0.5,
        morale=0.9,
        intelligence=0.8,
    )
    
    print(f"Position: {assessment1.strategic_position.name}")
    print(f"Force Ratio: {assessment1.force_ratio:.1f}:1")
    print(f"Victory Conditions: {assessment1.victory_conditions.name}")
    print(f"Recommended Principle: {assessment1.recommended_principle.name}")
    print(f"Should Engage: {assessment1.should_engage}")
    print(f"Confidence: {assessment1.confidence:.1%}")
    print("Reasoning:")
    for reason in assessment1.reasoning:
        print(f"  - {reason}")
    
    print("\n=== SCENARIO 2: Parity with Uncertain Conditions ===")
    assessment2 = strategy.assess_situation(
        base_strength=5000,
        enemy_strength=5200,
        terrain_advantage=0.0,
        morale=0.6,
        intelligence=0.4,
    )
    
    print(f"Position: {assessment2.strategic_position.name}")
    print(f"Victory Conditions: {assessment2.victory_conditions.name}")
    print(f"Recommended Principle: {assessment2.recommended_principle.name}")
    print(f"Should Engage: {assessment2.should_engage}")
    print("Reasoning:")
    for reason in assessment2.reasoning:
        print(f"  - {reason}")
    
    print("\n=== SCENARIO 3: Inferior Forces ===")
    assessment3 = strategy.assess_situation(
        base_strength=2000,
        enemy_strength=6000,
        terrain_advantage=-0.3,
        morale=0.5,
        intelligence=0.3,
    )
    
    print(f"Position: {assessment3.strategic_position.name}")
    print(f"Force Ratio: {assessment3.force_ratio:.2f}:1")
    print(f"Victory Conditions: {assessment3.victory_conditions.name}")
    print(f"Recommended Principle: {assessment3.recommended_principle.name}")
    print(f"Should Engage: {assessment3.should_engage}")
    print("Reasoning:")
    for reason in assessment3.reasoning:
        print(f"  - {reason}")
    
    print("\n=== STRATEGIC OPTIONS (Scenario 1) ===")
    options = strategy.generate_strategic_options(assessment1)
    for option in options:
        print(f"\n{option.option_id}: {option.description}")
        print(f"  Success Probability: {option.success_probability:.1%}")
        print(f"  Cost: {option.cost:.1%}")
        print(f"  Time: {option.time_required} hours")
        print(f"  Benefits: {', '.join(option.benefits[:2])}")
    
    print("\n=== APPLYING PRINCIPLES ===")
    result = strategy.apply_principle(StrategicPrinciple.WIN_WITHOUT_FIGHTING, {})
    print(f"\nPrinciple: {result['principle']}")
    print(f"Sun Tzu: \"{result['sun_tzu_quote']}\"")
    print("Actions:")
    for action in result['actions']:
        print(f"  - {action}")
    
    print("\n=== STATISTICS ===")
    stats = strategy.get_statistics()
    print(f"Total assessments: {stats['total_assessments']}")
    print(f"Engagements recommended: {stats['engagements_recommended']}")
    print(f"Withdrawals recommended: {stats['withdrawals_recommended']}")
    print(f"Engagement rate: {stats['engagement_rate']:.1%}")

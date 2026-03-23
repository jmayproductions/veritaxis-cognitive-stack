"""
Force Multipliers
=================

Force multiplication based on Sun Tzu's orthodox/unorthodox tactics principle.

Key principles from Art of War:
- "In battle, use the orthodox to engage, the unorthodox to win"
- "Orthodox and unorthodox mutually produce each other, like a circle without end"
- "Speed is the essence of warfare"
- "Be swift as wind, quiet as forest, fierce as fire, immovable as mountain"
- "One who knows when they can fight and when they cannot will be victorious"

Strategic Advantages:
- Intelligence superiority
- Temporal advantage (timing)
- Deceptive positioning
- Terrain exploitation
- Morale/unity
- Leadership quality
- Technological edge

Usage:
    from core.intelligence.military.strategy import ForceMultiplier, StrategicAdvantage

    multiplier = ForceMultiplier()
    effectiveness = multiplier.calculate_effectiveness(
        base_strength=1000,
        advantages=[
            {"type": "INTELLIGENCE", "value": 0.9},
            {"type": "MORALE", "value": 0.8}
        ]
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


class AdvantageFactor(Enum):
    """Types of strategic advantages that multiply force."""
    # Intelligence/information
    INTELLIGENCE = "intelligence"  # Knowledge of enemy
    SURPRISE = "surprise"  # Unexpected action
    DECEPTION = "deception"  # Enemy deceived
    
    # Temporal
    TIMING = "timing"  # Perfect timing
    SPEED = "speed"  # Faster than enemy
    INITIATIVE = "initiative"  # Act first
    
    # Positional
    TERRAIN = "terrain"  # Terrain advantage
    POSITION = "position"  # Superior position
    MANEUVER = "maneuver"  # Maneuver advantage
    
    # Psychological
    MORALE = "morale"  # High morale
    UNITY = "unity"  # Force cohesion
    LEADERSHIP = "leadership"  # Superior command
    FEAR = "fear"  # Enemy demoralized
    
    # Material
    TECHNOLOGY = "technology"  # Tech superiority
    SUPPLY = "supply"  # Logistics advantage
    NUMBERS = "numbers"  # Numerical superiority
    
    # Tactical
    CONCENTRATION = "concentration"  # Force concentration
    FLEXIBILITY = "flexibility"  # Adaptive capability
    COORDINATION = "coordination"  # Combined arms


class TacticType(Enum):
    """Orthodox vs Unorthodox tactics."""
    ORTHODOX = "orthodox"  # Expected, conventional
    UNORTHODOX = "unorthodox"  # Unexpected, unconventional
    COMBINED = "combined"  # Mixed approach


@dataclass
class StrategicAdvantage:
    """A specific strategic advantage with quantified value."""
    advantage_type: AdvantageFactor
    value: float  # 0-1, strength of advantage
    description: str
    sustainability: float  # 0-1, how long can we maintain this
    enemy_awareness: float  # 0-1, how aware is enemy
    exploitation_plan: List[str]  # How to exploit


@dataclass
class CombatEffectiveness:
    """Combat effectiveness with multipliers applied."""
    base_strength: int
    effective_strength: float  # After multipliers
    multiplication_factor: float  # Total multiplier
    
    # Component multipliers
    intelligence_multiplier: float = 1.0
    terrain_multiplier: float = 1.0
    morale_multiplier: float = 1.0
    leadership_multiplier: float = 1.0
    timing_multiplier: float = 1.0
    tactical_multiplier: float = 1.0
    
    # Breakdown
    advantages_applied: List[StrategicAdvantage] = field(default_factory=list)
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class MultiplicationEffect:
    """Effect of combining multiple advantages."""
    base_force: int
    initial_effectiveness: float
    final_effectiveness: float
    
    # Synergies
    synergistic_combinations: List[Tuple[str, str, float]]  # (adv1, adv2, bonus)
    total_synergy_bonus: float
    
    # Recommendations
    optimization_suggestions: List[str]
    diminishing_returns_warning: bool


class ForceMultiplier(BaseModule):
    """
    Force multiplication engine based on Sun Tzu's Art of War.
    
    Core principle: "In battle, use the orthodox to engage, the unorthodox to win"
    
    Sun Tzu teaches that true military advantage comes not from brute force,
    but from intelligently applying strategic advantages to multiply effectiveness.
    
    Key concepts:
    - Orthodox tactics (正 zheng): Direct, expected, conventional
    - Unorthodox tactics (奇 qi): Indirect, unexpected, unconventional
    - Endless combination: "Like yin and yang, they give birth to each other"
    
    Implements:
    1. Strategic advantage identification
    2. Force multiplication calculation
    3. Orthodox/unorthodox combination
    4. Synergy analysis
    5. Optimization recommendations
    """

    # Multiplication factors for each advantage type
    # Based on Sun Tzu's emphasis and historical effectiveness
    BASE_MULTIPLIERS = {
        # Intelligence (highest priority for Sun Tzu)
        AdvantageFactor.INTELLIGENCE: 1.8,  # "Know enemy, know self"
        AdvantageFactor.SURPRISE: 1.6,  # "Attack where unprepared"
        AdvantageFactor.DECEPTION: 1.7,  # "All warfare is deception"
        
        # Temporal
        AdvantageFactor.TIMING: 1.5,  # "Wait for disorder"
        AdvantageFactor.SPEED: 1.4,  # "Swift as wind"
        AdvantageFactor.INITIATIVE: 1.3,  # "Go forth first"
        
        # Positional
        AdvantageFactor.TERRAIN: 1.6,  # "Know terrain"
        AdvantageFactor.POSITION: 1.5,  # "High ground"
        AdvantageFactor.MANEUVER: 1.4,  # "Indirect approach"
        
        # Psychological
        AdvantageFactor.MORALE: 1.5,  # "The Tao"
        AdvantageFactor.UNITY: 1.4,  # "Unified in purpose"
        AdvantageFactor.LEADERSHIP: 1.6,  # "General's wisdom"
        AdvantageFactor.FEAR: 1.3,  # "Perturb the enemy"
        
        # Material
        AdvantageFactor.TECHNOLOGY: 1.3,  # "Method and discipline"
        AdvantageFactor.SUPPLY: 1.4,  # "Plunder enemy"
        AdvantageFactor.NUMBERS: 1.2,  # "Ten to one, surround"
        
        # Tactical
        AdvantageFactor.CONCENTRATION: 1.5,  # "Divide enemy, concentrate self"
        AdvantageFactor.FLEXIBILITY: 1.3,  # "Like water"
        AdvantageFactor.COORDINATION: 1.4,  # "Orchestrated as one"
    }

    # Synergistic combinations (some advantages multiply each other)
    SYNERGIES = [
        (AdvantageFactor.INTELLIGENCE, AdvantageFactor.SURPRISE, 0.3),
        (AdvantageFactor.DECEPTION, AdvantageFactor.SURPRISE, 0.4),
        (AdvantageFactor.SPEED, AdvantageFactor.INITIATIVE, 0.2),
        (AdvantageFactor.TERRAIN, AdvantageFactor.POSITION, 0.3),
        (AdvantageFactor.MORALE, AdvantageFactor.LEADERSHIP, 0.3),
        (AdvantageFactor.MORALE, AdvantageFactor.UNITY, 0.2),
        (AdvantageFactor.DECEPTION, AdvantageFactor.MANEUVER, 0.3),
        (AdvantageFactor.SURPRISE, AdvantageFactor.TIMING, 0.3),
        (AdvantageFactor.CONCENTRATION, AdvantageFactor.COORDINATION, 0.2),
    ]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Effectiveness calculations history
        self.effectiveness_history: List[CombatEffectiveness] = []
        
        # Statistics
        self.total_calculations: int = 0
        self.average_multiplier: float = 1.0

    def calculate_effectiveness(
        self,
        base_strength: int,
        advantages: List[Dict[str, Any]],
        enemy_strength: Optional[int] = None,
    ) -> CombatEffectiveness:
        """
        Calculate combat effectiveness with force multipliers.
        
        Sun Tzu: "One who knows when they can fight and when they cannot 
        will be victorious"
        
        Args:
            base_strength: Base numerical strength
            advantages: List of {type: AdvantageFactor, value: 0-1}
            enemy_strength: Optional enemy strength for comparison
        """
        self.total_calculations += 1
        
        # Convert advantages to structured format
        structured_advantages = self._structure_advantages(advantages)
        
        # Calculate individual multipliers by category
        intel_mult = self._calculate_category_multiplier(
            structured_advantages,
            [AdvantageFactor.INTELLIGENCE, AdvantageFactor.SURPRISE, AdvantageFactor.DECEPTION]
        )
        
        terrain_mult = self._calculate_category_multiplier(
            structured_advantages,
            [AdvantageFactor.TERRAIN, AdvantageFactor.POSITION, AdvantageFactor.MANEUVER]
        )
        
        morale_mult = self._calculate_category_multiplier(
            structured_advantages,
            [AdvantageFactor.MORALE, AdvantageFactor.UNITY, AdvantageFactor.FEAR]
        )
        
        leadership_mult = self._calculate_category_multiplier(
            structured_advantages,
            [AdvantageFactor.LEADERSHIP]
        )
        
        timing_mult = self._calculate_category_multiplier(
            structured_advantages,
            [AdvantageFactor.TIMING, AdvantageFactor.SPEED, AdvantageFactor.INITIATIVE]
        )
        
        tactical_mult = self._calculate_category_multiplier(
            structured_advantages,
            [AdvantageFactor.CONCENTRATION, AdvantageFactor.FLEXIBILITY, AdvantageFactor.COORDINATION]
        )
        
        # Calculate total multiplication
        total_multiplier = (
            intel_mult *
            terrain_mult *
            morale_mult *
            leadership_mult *
            timing_mult *
            tactical_mult
        )
        
        # Apply diminishing returns for extreme multipliers
        if total_multiplier > 5.0:
            # Sun Tzu: Even with 10:1 advantage, there are limits
            total_multiplier = 5.0 + math.log(total_multiplier - 4.0)
        
        effective_strength = base_strength * total_multiplier
        
        effectiveness = CombatEffectiveness(
            base_strength=base_strength,
            effective_strength=effective_strength,
            multiplication_factor=total_multiplier,
            intelligence_multiplier=intel_mult,
            terrain_multiplier=terrain_mult,
            morale_multiplier=morale_mult,
            leadership_multiplier=leadership_mult,
            timing_multiplier=timing_mult,
            tactical_multiplier=tactical_mult,
            advantages_applied=structured_advantages,
        )
        
        self.effectiveness_history.append(effectiveness)
        self.average_multiplier = (
            (self.average_multiplier * (self.total_calculations - 1) + total_multiplier) /
            self.total_calculations
        )
        
        return effectiveness

    def _structure_advantages(
        self,
        advantages: List[Dict[str, Any]]
    ) -> List[StrategicAdvantage]:
        """Convert advantage dictionaries to structured objects."""
        structured = []
        
        for adv in advantages:
            advantage_type = adv.get("type")
            if isinstance(advantage_type, str):
                advantage_type = AdvantageFactor[advantage_type.upper()]
            
            structured.append(StrategicAdvantage(
                advantage_type=advantage_type,
                value=adv.get("value", 0.5),
                description=adv.get("description", f"{advantage_type.name} advantage"),
                sustainability=adv.get("sustainability", 0.7),
                enemy_awareness=adv.get("enemy_awareness", 0.3),
                exploitation_plan=adv.get("exploitation_plan", []),
            ))
        
        return structured

    def _calculate_category_multiplier(
        self,
        advantages: List[StrategicAdvantage],
        category_factors: List[AdvantageFactor],
    ) -> float:
        """Calculate multiplier for a category of advantages."""
        multiplier = 1.0
        
        for advantage in advantages:
            if advantage.advantage_type in category_factors:
                # Base multiplier for this advantage type
                base_mult = self.BASE_MULTIPLIERS.get(advantage.advantage_type, 1.0)
                
                # Scale by advantage value (0-1)
                # Use: 1 + (base_mult - 1) * value
                # So value=0 gives 1.0, value=1 gives base_mult
                scaled_mult = 1.0 + (base_mult - 1.0) * advantage.value
                
                # Reduce if enemy is aware
                awareness_penalty = advantage.enemy_awareness * 0.3
                scaled_mult = scaled_mult * (1.0 - awareness_penalty)
                
                multiplier *= scaled_mult
        
        return multiplier

    def analyze_synergies(
        self,
        advantages: List[StrategicAdvantage],
    ) -> Tuple[List[Tuple[str, str, float]], float]:
        """
        Analyze synergistic combinations.
        
        Sun Tzu: "Orthodox and unorthodox tactics mutually produce each other"
        
        Returns: (synergistic_pairs, total_bonus)
        """
        synergies_found = []
        total_bonus = 0.0
        
        # Check each defined synergy
        for factor_a, factor_b, bonus in self.SYNERGIES:
            # Check if we have both advantages
            has_a = any(adv.advantage_type == factor_a for adv in advantages)
            has_b = any(adv.advantage_type == factor_b for adv in advantages)
            
            if has_a and has_b:
                # Get values of both
                value_a = next(
                    adv.value for adv in advantages
                    if adv.advantage_type == factor_a
                )
                value_b = next(
                    adv.value for adv in advantages
                    if adv.advantage_type == factor_b
                )
                
                # Synergy bonus scales with both values
                actual_bonus = bonus * value_a * value_b
                
                synergies_found.append((
                    factor_a.name,
                    factor_b.name,
                    actual_bonus
                ))
                
                total_bonus += actual_bonus
        
        return (synergies_found, total_bonus)

    def optimize_advantages(
        self,
        base_strength: int,
        available_advantages: List[Dict[str, Any]],
        resource_budget: float = 1.0,
    ) -> Tuple[List[Dict[str, Any]], float, List[str]]:
        """
        Optimize which advantages to pursue given limited resources.
        
        Sun Tzu: "One who excels at warfare seeks victory through 
        advantageous posture and does not demand it of others"
        
        Returns: (optimal_advantages, expected_effectiveness, reasoning)
        """
        # Convert to structured
        all_advantages = self._structure_advantages(available_advantages)
        
        # Score each advantage by ROI
        scored_advantages = []
        for adv in all_advantages:
            # Assume cost proportional to value
            cost = adv.value * 0.5  # Simplified cost model
            
            # Calculate isolated benefit
            test_effectiveness = self.calculate_effectiveness(
                base_strength=base_strength,
                advantages=[{
                    "type": adv.advantage_type,
                    "value": adv.value,
                }]
            )
            
            benefit = test_effectiveness.multiplication_factor - 1.0
            roi = benefit / cost if cost > 0 else 0
            
            scored_advantages.append((adv, cost, benefit, roi))
        
        # Sort by ROI
        scored_advantages.sort(key=lambda x: x[3], reverse=True)
        
        # Greedy selection within budget
        selected = []
        remaining_budget = resource_budget
        reasoning = []
        
        for adv, cost, benefit, roi in scored_advantages:
            if remaining_budget >= cost:
                selected.append({
                    "type": adv.advantage_type,
                    "value": adv.value,
                })
                remaining_budget -= cost
                reasoning.append(
                    f"Selected {adv.advantage_type.name} (ROI: {roi:.2f}, benefit: +{benefit:.1%})"
                )
        
        # Calculate final effectiveness
        final_effectiveness = self.calculate_effectiveness(
            base_strength=base_strength,
            advantages=selected,
        )
        
        # Check for synergies
        structured_selected = self._structure_advantages(selected)
        synergies, total_synergy = self.analyze_synergies(structured_selected)
        
        if synergies:
            reasoning.append(f"Synergies detected: +{total_synergy:.1%} bonus")
            for factor_a, factor_b, bonus in synergies:
                reasoning.append(f"  {factor_a} + {factor_b} = +{bonus:.1%}")
        
        return (selected, final_effectiveness.effective_strength, reasoning)

    def combine_orthodox_unorthodox(
        self,
        orthodox_strength: int,
        unorthodox_strength: int,
        coordination: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Calculate effectiveness of combined orthodox/unorthodox approach.
        
        Sun Tzu: "In battle, use the orthodox to engage, the unorthodox to win.
        One who excels at sending forth the unorthodox is as inexhaustible as 
        Heaven and Earth"
        """
        # Orthodox forces (正 zheng): Direct engagement, expected
        # Unorthodox forces (奇 qi): Flanking, ambush, surprise
        
        # Base effectiveness
        orthodox_effectiveness = orthodox_strength * 1.0  # Holds enemy
        
        # Unorthodox gets multipliers from surprise, maneuver
        unorthodox_multiplier = 1.5  # Base surprise advantage
        if coordination > 0.7:
            unorthodox_multiplier += 0.5  # Well-coordinated
        
        unorthodox_effectiveness = unorthodox_strength * unorthodox_multiplier
        
        # Combination bonus (when orthodox fixes enemy, unorthodox strikes)
        if coordination > 0.6:
            combination_bonus = coordination * 0.3
        else:
            combination_bonus = 0.0
        
        total_effectiveness = (
            orthodox_effectiveness +
            unorthodox_effectiveness +
            (orthodox_effectiveness + unorthodox_effectiveness) * combination_bonus
        )
        
        return {
            "orthodox_effectiveness": orthodox_effectiveness,
            "unorthodox_effectiveness": unorthodox_effectiveness,
            "combination_bonus": combination_bonus,
            "total_effectiveness": total_effectiveness,
            "multiplication_factor": total_effectiveness / (orthodox_strength + unorthodox_strength),
            "sun_tzu_quote": "Use the orthodox to engage, the unorthodox to win",
        }

    def assess_multiplication_effect(
        self,
        base_force: int,
        advantages: List[Dict[str, Any]],
    ) -> MultiplicationEffect:
        """
        Comprehensive assessment of force multiplication.
        
        Includes synergy analysis and optimization suggestions.
        """
        # Calculate current effectiveness
        effectiveness = self.calculate_effectiveness(base_force, advantages)
        
        # Analyze synergies
        structured_advantages = self._structure_advantages(advantages)
        synergies, total_synergy = self.analyze_synergies(structured_advantages)
        
        # Check for diminishing returns
        diminishing_returns = effectiveness.multiplication_factor > 5.0
        
        # Generate optimization suggestions
        suggestions = []
        
        # Check for missing high-value advantages
        present_types = {adv.advantage_type for adv in structured_advantages}
        
        if AdvantageFactor.INTELLIGENCE not in present_types:
            suggestions.append(
                "CRITICAL: Lack intelligence advantage - Sun Tzu: 'Foreknowledge cannot be had from ghosts and spirits'"
            )
        
        if AdvantageFactor.TERRAIN not in present_types:
            suggestions.append(
                "Consider terrain advantage - Sun Tzu: 'Know the terrain and know the seasons'"
            )
        
        if AdvantageFactor.MORALE not in present_types:
            suggestions.append(
                "Ensure high morale - Sun Tzu: 'The Tao causes the people to be in harmony with their ruler'"
            )
        
        # Check for potential synergies not exploited
        for factor_a, factor_b, bonus in self.SYNERGIES:
            has_a = factor_a in present_types
            has_b = factor_b in present_types
            
            if has_a and not has_b:
                suggestions.append(
                    f"Add {factor_b.name} to synergize with {factor_a.name} (+{bonus:.0%} potential)"
                )
            elif has_b and not has_a:
                suggestions.append(
                    f"Add {factor_a.name} to synergize with {factor_b.name} (+{bonus:.0%} potential)"
                )
        
        # Check balance
        if effectiveness.intelligence_multiplier < 1.3:
            suggestions.append(
                "Improve intelligence - Sun Tzu: 'Know the enemy and know yourself'"
            )
        
        if effectiveness.morale_multiplier < 1.2:
            suggestions.append(
                "Boost morale - Sun Tzu: 'Throw them into hopeless situations and they will survive'"
            )
        
        return MultiplicationEffect(
            base_force=base_force,
            initial_effectiveness=base_force,
            final_effectiveness=effectiveness.effective_strength,
            synergistic_combinations=synergies,
            total_synergy_bonus=total_synergy,
            optimization_suggestions=suggestions,
            diminishing_returns_warning=diminishing_returns,
        )

    def get_statistics(self) -> Dict[str, Any]:
        """Get force multiplier statistics."""
        if len(self.effectiveness_history) > 0:
            recent_multipliers = [
                eff.multiplication_factor
                for eff in self.effectiveness_history[-10:]
            ]
            recent_avg = sum(recent_multipliers) / len(recent_multipliers)
        else:
            recent_avg = 1.0
        
        return {
            "total_calculations": self.total_calculations,
            "average_multiplier": self.average_multiplier,
            "recent_average_multiplier": recent_avg,
            "calculations_history": len(self.effectiveness_history),
        }


# Example usage
if __name__ == "__main__":
    print("=== SUN TZU FORCE MULTIPLIER DEMO ===\n")
    
    multiplier = ForceMultiplier()
    
    # Scenario 1: Multiple advantages
    print("=== SCENARIO 1: Multiple Strategic Advantages ===")
    advantages = [
        {"type": "INTELLIGENCE", "value": 0.9},
        {"type": "SURPRISE", "value": 0.8},
        {"type": "TERRAIN", "value": 0.7},
        {"type": "MORALE", "value": 0.8},
        {"type": "LEADERSHIP", "value": 0.9},
    ]
    
    effectiveness = multiplier.calculate_effectiveness(
        base_strength=1000,
        advantages=advantages,
    )
    
    print(f"Base Strength: {effectiveness.base_strength}")
    print(f"Effective Strength: {effectiveness.effective_strength:.0f}")
    print(f"Multiplication Factor: {effectiveness.multiplication_factor:.2f}x")
    print(f"\nComponent Multipliers:")
    print(f"  Intelligence: {effectiveness.intelligence_multiplier:.2f}x")
    print(f"  Terrain: {effectiveness.terrain_multiplier:.2f}x")
    print(f"  Morale: {effectiveness.morale_multiplier:.2f}x")
    print(f"  Leadership: {effectiveness.leadership_multiplier:.2f}x")
    
    # Analyze synergies
    print("\n=== SYNERGY ANALYSIS ===")
    synergies, total_bonus = multiplier.analyze_synergies(effectiveness.advantages_applied)
    print(f"Total Synergy Bonus: +{total_bonus:.1%}")
    for factor_a, factor_b, bonus in synergies:
        print(f"  {factor_a} + {factor_b}: +{bonus:.1%}")
    
    # Orthodox/Unorthodox combination
    print("\n=== ORTHODOX/UNORTHODOX COMBINATION ===")
    combined = multiplier.combine_orthodox_unorthodox(
        orthodox_strength=700,  # Main force
        unorthodox_strength=300,  # Flanking force
        coordination=0.8,
    )
    
    print(f"Orthodox Force: 700 -> {combined['orthodox_effectiveness']:.0f} effective")
    print(f"Unorthodox Force: 300 -> {combined['unorthodox_effectiveness']:.0f} effective")
    print(f"Combination Bonus: +{combined['combination_bonus']:.1%}")
    print(f"Total Effectiveness: {combined['total_effectiveness']:.0f}")
    print(f"Overall Multiplier: {combined['multiplication_factor']:.2f}x")
    print(f"\nSun Tzu: \"{combined['sun_tzu_quote']}\"")
    
    # Optimization
    print("\n=== ADVANTAGE OPTIMIZATION ===")
    available_advantages = [
        {"type": "INTELLIGENCE", "value": 0.9},
        {"type": "SURPRISE", "value": 0.8},
        {"type": "DECEPTION", "value": 0.7},
        {"type": "TERRAIN", "value": 0.6},
        {"type": "MORALE", "value": 0.8},
        {"type": "SPEED", "value": 0.7},
        {"type": "LEADERSHIP", "value": 0.9},
    ]
    
    optimal, expected_effectiveness, reasoning = multiplier.optimize_advantages(
        base_strength=1000,
        available_advantages=available_advantages,
        resource_budget=1.5,
    )
    
    print(f"Expected Effectiveness: {expected_effectiveness:.0f}")
    print("Optimization Reasoning:")
    for reason in reasoning:
        print(f"  - {reason}")
    
    # Comprehensive assessment
    print("\n=== COMPREHENSIVE MULTIPLICATION ASSESSMENT ===")
    assessment = multiplier.assess_multiplication_effect(
        base_force=1000,
        advantages=advantages,
    )
    
    print(f"Base Force: {assessment.base_force}")
    print(f"Final Effectiveness: {assessment.final_effectiveness:.0f}")
    print(f"Multiplication: {(assessment.final_effectiveness / assessment.base_force):.2f}x")
    print(f"\nOptimization Suggestions:")
    for suggestion in assessment.optimization_suggestions[:5]:
        print(f"  - {suggestion}")
    
    if assessment.diminishing_returns_warning:
        print("\n⚠️  WARNING: Diminishing returns detected at extreme multipliers")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = multiplier.get_statistics()
    print(f"Total Calculations: {stats['total_calculations']}")
    print(f"Average Multiplier: {stats['average_multiplier']:.2f}x")
    print(f"Recent Average: {stats['recent_average_multiplier']:.2f}x")

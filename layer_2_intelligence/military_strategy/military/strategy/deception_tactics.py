"""
Deception Tactics
=================

Deception engine based on Sun Tzu's principle: "All warfare is based on deception"

Implements tactical misdirection, feints, and psychological manipulation.

Key principles from Art of War:
- When capable, feign incapacity
- When active, feign inactivity
- When near, feign distance
- When far, feign nearness
- Display profits to entice
- Create disorder and take them
- If they are substantial, prepare for them
- If they are strong, avoid them
- If they are angry, perturb them
- If they are humble, make them haughty
- If they are rested, make them toil
- If they are united, separate them

Usage:
    from core.intelligence.military.strategy import DeceptionEngine, DeceptionType

    deception = DeceptionEngine()
    plan = deception.create_deception(
        enemy_state={"morale": 0.8, "readiness": 0.9},
        objective="lure into ambush"
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import random
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class DeceptionType(Enum):
    """Types of tactical deception from Sun Tzu."""
    # Capability deceptions
    FEIGN_WEAKNESS = "feign_weakness"  # Appear weak when strong
    FEIGN_STRENGTH = "feign_strength"  # Appear strong when weak
    
    # Activity deceptions
    FEIGN_INACTIVITY = "feign_inactivity"  # Appear inactive when ready
    FEIGN_ACTIVITY = "feign_activity"  # Appear busy when passive
    
    # Distance/position deceptions
    FEIGN_DISTANCE = "feign_distance"  # Appear far when near
    FEIGN_NEARNESS = "feign_nearness"  # Appear near when far
    
    # Intent deceptions
    FEIGN_RETREAT = "feign_retreat"  # Fake withdrawal
    FEIGN_ATTACK = "feign_attack"  # Fake offensive
    
    # Psychological deceptions
    DISPLAY_PROFIT = "display_profit"  # Bait them with advantage
    CREATE_DISORDER = "create_disorder"  # Spread chaos
    PERTURB_ANGER = "perturb_anger"  # Make them angry
    FOSTER_ARROGANCE = "foster_arrogance"  # Make them overconfident
    CAUSE_FATIGUE = "cause_fatigue"  # Exhaust them
    CAUSE_SEPARATION = "cause_separation"  # Divide them


class EnemyState(Enum):
    """Enemy psychological/physical states to exploit."""
    STRONG = "strong"  # Avoid or deceive
    WEAK = "weak"  # Attack directly
    RESTED = "rested"  # Make them toil
    TIRED = "tired"  # Attack swiftly
    UNITED = "united"  # Separate them
    DIVIDED = "divided"  # Attack piecemeal
    ANGRY = "angry"  # Perturb further
    CALM = "calm"  # Provoke them
    ARROGANT = "arrogant"  # Exploit mistakes
    HUMBLE = "humble"  # Make arrogant
    PREPARED = "prepared"  # Attack elsewhere
    UNPREPARED = "unprepared"  # Attack immediately


@dataclass
class TacticalDeception:
    """A specific deception operation."""
    deception_id: str
    deception_type: DeceptionType
    
    # Operation details
    objective: str  # What we're trying to achieve
    target: str  # Who we're deceiving
    
    # Execution
    actions: List[str]  # Specific deceptive actions
    duration: float  # Hours
    resources_required: List[str]
    
    # Expected effects
    expected_enemy_response: str
    success_probability: float  # 0-1
    risks: List[str]
    
    # Timing
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    
    # Results (if executed)
    executed: bool = False
    actual_enemy_response: Optional[str] = None
    success: Optional[bool] = None
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DeceptionSuccess:
    """Assessment of deception operation success."""
    deception_id: str
    achieved_objective: bool
    enemy_deceived: bool
    unexpected_responses: List[str]
    casualties_avoided: int
    tactical_advantage_gained: float  # 0-1
    lessons_learned: List[str]
    timestamp: datetime = field(default_factory=datetime.utcnow)


class DeceptionEngine(BaseModule):
    """
    Tactical deception engine based on Sun Tzu's Art of War.
    
    Core quote: "All warfare is based on deception. Hence, when able to attack, 
    we must seem unable; when using our forces, we must seem inactive; 
    when we are near, we must make the enemy believe we are far away; 
    when far away, we must make him believe we are near."
    
    Implements:
    1. Eight classic deception types
    2. Enemy state assessment
    3. Deception planning and execution
    4. Success evaluation
    5. Adaptive deception based on enemy reactions
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Active deceptions
        self.active_deceptions: Dict[str, TacticalDeception] = {}
        
        # Historical deceptions
        self.deception_history: List[TacticalDeception] = []
        self.success_history: List[DeceptionSuccess] = []
        
        # Enemy behavior model
        self.enemy_behavior: Dict[str, Any] = {}
        self.enemy_gullibility: float = 0.5  # How easily they're deceived
        
        # Statistics
        self.total_deceptions: int = 0
        self.successful_deceptions: int = 0
        self.failed_deceptions: int = 0

    def assess_enemy_state(
        self,
        strength: float,  # 0-1
        readiness: float,  # 0-1
        morale: float,  # 0-1
        cohesion: float,  # 0-1
        recent_activity: str = "normal",
    ) -> List[EnemyState]:
        """
        Assess enemy state to identify vulnerabilities.
        
        Sun Tzu: "If the enemy is rested, make them toil. If they are 
        united, cause them to separate."
        """
        states = []
        
        # Strength assessment
        if strength > 0.7:
            states.append(EnemyState.STRONG)
        elif strength < 0.4:
            states.append(EnemyState.WEAK)
        
        # Readiness/fatigue
        if readiness > 0.7:
            states.append(EnemyState.RESTED)
        elif readiness < 0.4:
            states.append(EnemyState.TIRED)
        
        # Cohesion
        if cohesion > 0.7:
            states.append(EnemyState.UNITED)
        elif cohesion < 0.4:
            states.append(EnemyState.DIVIDED)
        
        # Morale/psychology
        if morale > 0.8:
            states.append(EnemyState.ARROGANT)
        elif morale < 0.4:
            states.append(EnemyState.HUMBLE)
        
        # Activity analysis
        if recent_activity == "aggressive":
            states.append(EnemyState.ANGRY)
        elif recent_activity == "defensive":
            states.append(EnemyState.CALM)
        
        return states

    def create_deception(
        self,
        deception_type: DeceptionType,
        enemy_states: List[EnemyState],
        objective: str,
        target: str = "enemy_main_force",
        friendly_strength: float = 0.7,
    ) -> TacticalDeception:
        """
        Create a deception operation plan.
        
        Sun Tzu: "Attack where they are unprepared, appear where they 
        do not expect"
        """
        self.total_deceptions += 1
        deception_id = f"DECEPTION_{self.total_deceptions:04d}"
        
        # Determine actions based on deception type
        actions = self._plan_deception_actions(
            deception_type,
            enemy_states,
            friendly_strength
        )
        
        # Estimate duration
        duration = self._estimate_duration(deception_type)
        
        # Identify resources
        resources = self._required_resources(deception_type)
        
        # Predict enemy response
        expected_response = self._predict_enemy_response(
            deception_type,
            enemy_states
        )
        
        # Calculate success probability
        success_prob = self._calculate_success_probability(
            deception_type,
            enemy_states,
            friendly_strength
        )
        
        # Identify risks
        risks = self._identify_risks(deception_type, enemy_states)
        
        deception = TacticalDeception(
            deception_id=deception_id,
            deception_type=deception_type,
            objective=objective,
            target=target,
            actions=actions,
            duration=duration,
            resources_required=resources,
            expected_enemy_response=expected_response,
            success_probability=success_prob,
            risks=risks,
        )
        
        self.active_deceptions[deception_id] = deception
        
        return deception

    def _plan_deception_actions(
        self,
        deception_type: DeceptionType,
        enemy_states: List[EnemyState],
        friendly_strength: float,
    ) -> List[str]:
        """Plan specific actions for deception type."""
        actions = []
        
        if deception_type == DeceptionType.FEIGN_WEAKNESS:
            actions.extend([
                "Withdraw small detachments visibly",
                "Display disorganization in camp",
                "Send messages suggesting low morale (allow intercept)",
                "Reduce visible patrols",
                "Show supply shortages",
                "Exaggerate casualties in communications",
            ])
            
        elif deception_type == DeceptionType.FEIGN_STRENGTH:
            actions.extend([
                "Light extra campfires at night",
                "Create dummy positions and equipment",
                "Increase patrol activity",
                "Make loud preparations for attack",
                "Send reinforcement rumors via spies",
                "Display captured enemy equipment",
            ])
            
        elif deception_type == DeceptionType.FEIGN_INACTIVITY:
            actions.extend([
                "Cease all visible movement",
                "Hide preparations completely",
                "Send troops to rest visibly",
                "Begin defensive fortifications",
                "Spread rumors of waiting for orders",
                "All units maintain radio silence",
            ])
            
        elif deception_type == DeceptionType.FEIGN_ACTIVITY:
            actions.extend([
                "Constant movement without purpose",
                "Multiple minor probing attacks",
                "Frequent position changes",
                "High communication traffic",
                "Visible reconnaissance",
                "Simulate attack preparations repeatedly",
            ])
            
        elif deception_type == DeceptionType.FEIGN_DISTANCE:
            actions.extend([
                "Simulate radio transmissions from distant location",
                "Leave obvious trail leading away",
                "Use scouts to spread false reports",
                "Time movements to appear far",
                "Create visible camps far from actual position",
                "Send decoy units on visible march",
            ])
            
        elif deception_type == DeceptionType.FEIGN_NEARNESS:
            actions.extend([
                "Scouts make contact with enemy",
                "Artillery fire from forward positions",
                "Aggressive patrols",
                "Position decoy troops near enemy",
                "Increase communications suggesting proximity",
                "Create noise/smoke near enemy positions",
            ])
            
        elif deception_type == DeceptionType.FEIGN_RETREAT:
            actions.extend([
                "Withdraw visibly in disorder",
                "Abandon equipment (worthless items)",
                "Leave wounded (actors/volunteers)",
                "Create panic appearance",
                "Break communication discipline suggesting chaos",
                "Prepare ambush at withdrawal endpoint",
            ])
            
        elif deception_type == DeceptionType.FEIGN_ATTACK:
            actions.extend([
                "Mass troops visibly in one sector",
                "Artillery preparation on false objective",
                "Reconnaissance of false target",
                "Engineer preparation for assault",
                "Move actual assault forces covertly to real target",
                "Time feint to draw enemy reserves",
            ])
            
        elif deception_type == DeceptionType.DISPLAY_PROFIT:
            actions.extend([
                "Leave valuable supplies in vulnerable position",
                "Create fake supply dump",
                "Position small, apparently isolated unit",
                "Spread rumors of treasure/objective",
                "Make 'undefended' objective visible",
                "Prepare trap at profit location",
            ])
            
        elif deception_type == DeceptionType.CREATE_DISORDER:
            actions.extend([
                "Spread contradictory orders",
                "Use double agents to sow confusion",
                "Disrupt enemy communications",
                "Create false intelligence",
                "Spread panic rumors",
                "Attack supply lines unpredictably",
            ])
            
        elif deception_type == DeceptionType.PERTURB_ANGER:
            actions.extend([
                "Minor insulting attacks",
                "Harass with snipers",
                "Spread mocking propaganda",
                "Attack enemy prestige targets",
                "Provoke with minor losses",
                "Prepare to exploit reckless response",
            ])
            
        elif deception_type == DeceptionType.FOSTER_ARROGANCE:
            actions.extend([
                "Accept minor defeats gracefully",
                "Exaggerate own losses",
                "Retreat before contact",
                "Send captured prisoners back",
                "Spread defeatist propaganda",
                "Prepare counterattack for overconfident enemy",
            ])
            
        elif deception_type == DeceptionType.CAUSE_FATIGUE:
            actions.extend([
                "Constant minor probing attacks (day/night)",
                "Harassing artillery fire irregularly",
                "Keep enemy on alert continuously",
                "Attack supply lines to reduce rations",
                "Force enemy to maintain high readiness",
                "Rotate own units to stay fresh",
            ])
            
        elif deception_type == DeceptionType.CAUSE_SEPARATION:
            actions.extend([
                "Spread rumors of betrayal",
                "Attack selectively to create favorites",
                "Use propaganda to divide units",
                "Bribe enemy officers",
                "Create appearance of favoritism",
                "Attack communication between enemy units",
            ])
        
        return actions

    def _estimate_duration(self, deception_type: DeceptionType) -> float:
        """Estimate deception duration in hours."""
        durations = {
            DeceptionType.FEIGN_WEAKNESS: 48.0,  # 2 days to be convincing
            DeceptionType.FEIGN_STRENGTH: 24.0,  # 1 day
            DeceptionType.FEIGN_INACTIVITY: 72.0,  # 3 days
            DeceptionType.FEIGN_ACTIVITY: 12.0,  # 12 hours
            DeceptionType.FEIGN_DISTANCE: 36.0,  # 1.5 days
            DeceptionType.FEIGN_NEARNESS: 6.0,  # 6 hours
            DeceptionType.FEIGN_RETREAT: 8.0,  # 8 hours
            DeceptionType.FEIGN_ATTACK: 12.0,  # 12 hours
            DeceptionType.DISPLAY_PROFIT: 24.0,  # 1 day
            DeceptionType.CREATE_DISORDER: 96.0,  # 4 days
            DeceptionType.PERTURB_ANGER: 48.0,  # 2 days
            DeceptionType.FOSTER_ARROGANCE: 120.0,  # 5 days
            DeceptionType.CAUSE_FATIGUE: 168.0,  # 7 days
            DeceptionType.CAUSE_SEPARATION: 240.0,  # 10 days
        }
        return durations.get(deception_type, 24.0)

    def _required_resources(self, deception_type: DeceptionType) -> List[str]:
        """Identify required resources."""
        base_resources = ["Communications", "Scouts", "Intelligence"]
        
        specific_resources = {
            DeceptionType.FEIGN_WEAKNESS: ["False reports", "Decoy casualties"],
            DeceptionType.FEIGN_STRENGTH: ["Dummy equipment", "Extra fires", "Sound equipment"],
            DeceptionType.FEIGN_INACTIVITY: ["Concealment", "Radio silence"],
            DeceptionType.FEIGN_ACTIVITY: ["Mobile units", "Ammunition for demonstrations"],
            DeceptionType.FEIGN_DISTANCE: ["Decoy camps", "False trails"],
            DeceptionType.FEIGN_NEARNESS: ["Forward scouts", "Artillery support"],
            DeceptionType.FEIGN_RETREAT: ["Decoy equipment", "Ambush forces"],
            DeceptionType.FEIGN_ATTACK: ["Artillery", "Assault troops", "Engineers"],
            DeceptionType.DISPLAY_PROFIT: ["Bait supplies", "Trap preparation"],
            DeceptionType.CREATE_DISORDER: ["Cyber/EW assets", "Double agents"],
            DeceptionType.PERTURB_ANGER: ["Snipers", "Propaganda"],
            DeceptionType.FOSTER_ARROGANCE: ["Sacrificial units", "False intelligence"],
            DeceptionType.CAUSE_FATIGUE: ["Night attack units", "Harassing forces"],
            DeceptionType.CAUSE_SEPARATION: ["Psychological operations", "Bribery funds"],
        }
        
        return base_resources + specific_resources.get(deception_type, [])

    def _predict_enemy_response(
        self,
        deception_type: DeceptionType,
        enemy_states: List[EnemyState],
    ) -> str:
        """Predict most likely enemy response."""
        responses = {
            DeceptionType.FEIGN_WEAKNESS: "Enemy becomes aggressive, attacks perceived weakness",
            DeceptionType.FEIGN_STRENGTH: "Enemy hesitates, requests reinforcements, delays attack",
            DeceptionType.FEIGN_INACTIVITY: "Enemy relaxes guard, reduces readiness",
            DeceptionType.FEIGN_ACTIVITY: "Enemy maintains high alert, exhausts reserves",
            DeceptionType.FEIGN_DISTANCE: "Enemy reduces vigilance, assumes safe from attack",
            DeceptionType.FEIGN_NEARNESS: "Enemy fortifies, pulls back, goes defensive",
            DeceptionType.FEIGN_RETREAT: "Enemy pursues aggressively into ambush",
            DeceptionType.FEIGN_ATTACK: "Enemy reinforces false objective, weakens real target",
            DeceptionType.DISPLAY_PROFIT: "Enemy attempts to seize bait, enters trap",
            DeceptionType.CREATE_DISORDER: "Enemy becomes confused, makes errors",
            DeceptionType.PERTURB_ANGER: "Enemy attacks rashly, makes mistakes",
            DeceptionType.FOSTER_ARROGANCE: "Enemy becomes overconfident, takes risks",
            DeceptionType.CAUSE_FATIGUE: "Enemy exhaustion leads to reduced effectiveness",
            DeceptionType.CAUSE_SEPARATION: "Enemy units lose coordination, act independently",
        }
        
        base_response = responses.get(deception_type, "Enemy reacts")
        
        # Modify based on enemy state
        if EnemyState.ARROGANT in enemy_states:
            base_response += " (amplified by arrogance)"
        if EnemyState.ANGRY in enemy_states:
            base_response += " (amplified by anger)"
        if EnemyState.TIRED in enemy_states:
            base_response += " (slower reaction)"
        
        return base_response

    def _calculate_success_probability(
        self,
        deception_type: DeceptionType,
        enemy_states: List[EnemyState],
        friendly_strength: float,
    ) -> float:
        """Calculate probability of deception success."""
        # Base probabilities (from Sun Tzu's effectiveness)
        base_probs = {
            DeceptionType.FEIGN_WEAKNESS: 0.75,
            DeceptionType.FEIGN_STRENGTH: 0.7,
            DeceptionType.FEIGN_INACTIVITY: 0.8,
            DeceptionType.FEIGN_ACTIVITY: 0.65,
            DeceptionType.FEIGN_DISTANCE: 0.7,
            DeceptionType.FEIGN_NEARNESS: 0.65,
            DeceptionType.FEIGN_RETREAT: 0.8,  # Very effective historically
            DeceptionType.FEIGN_ATTACK: 0.75,
            DeceptionType.DISPLAY_PROFIT: 0.7,
            DeceptionType.CREATE_DISORDER: 0.6,
            DeceptionType.PERTURB_ANGER: 0.65,
            DeceptionType.FOSTER_ARROGANCE: 0.7,
            DeceptionType.CAUSE_FATIGUE: 0.8,
            DeceptionType.CAUSE_SEPARATION: 0.55,
        }
        
        prob = base_probs.get(deception_type, 0.5)
        
        # Adjust for enemy states
        if EnemyState.ARROGANT in enemy_states:
            prob += 0.15  # Arrogant enemies easier to deceive
        if EnemyState.ANGRY in enemy_states:
            prob += 0.1  # Angry enemies less cautious
        if EnemyState.TIRED in enemy_states:
            prob += 0.1  # Tired enemies less attentive
        if EnemyState.DIVIDED in enemy_states:
            prob += 0.05  # Divided enemies less coordinated
        
        if EnemyState.CALM in enemy_states:
            prob -= 0.05  # Calm enemies more thoughtful
        if EnemyState.PREPARED in enemy_states:
            prob -= 0.1  # Prepared enemies harder to deceive
        
        # Adjust for friendly strength (need resources to execute)
        if friendly_strength < 0.5:
            prob -= 0.15  # Hard to deceive without resources
        
        # Apply enemy gullibility
        prob = prob * (0.5 + 0.5 * self.enemy_gullibility)
        
        return min(0.95, max(0.1, prob))  # Clamp between 10-95%

    def _identify_risks(
        self,
        deception_type: DeceptionType,
        enemy_states: List[EnemyState],
    ) -> List[str]:
        """Identify risks of deception operation."""
        risks = []
        
        # Common risks
        risks.append("Enemy may detect deception")
        risks.append("Deception may fail to influence enemy")
        
        # Specific risks
        if deception_type == DeceptionType.FEIGN_RETREAT:
            risks.append("Retreat may become real if troops panic")
            risks.append("Ambush may be detected during setup")
        
        if deception_type == DeceptionType.FEIGN_WEAKNESS:
            risks.append("Enemy may attack before we're ready")
            risks.append("Own troops may believe false weakness")
        
        if deception_type == DeceptionType.DISPLAY_PROFIT:
            risks.append("Enemy may take bait but avoid trap")
            risks.append("Bait may be too valuable to risk")
        
        if deception_type in [DeceptionType.CAUSE_FATIGUE, DeceptionType.PERTURB_ANGER]:
            risks.append("Own forces also become fatigued")
            risks.append("Enemy may strike decisively if provoked too much")
        
        # Enemy state risks
        if EnemyState.CALM in enemy_states:
            risks.append("Calm enemy may see through deception")
        if EnemyState.STRONG in enemy_states:
            risks.append("Strong enemy may counterattack effectively")
        
        return risks

    def execute_deception(
        self,
        deception_id: str,
        actual_enemy_response: Optional[str] = None,
    ) -> bool:
        """
        Mark deception as executed and assess results.
        
        Returns True if deception succeeded.
        """
        if deception_id not in self.active_deceptions:
            return False
        
        deception = self.active_deceptions[deception_id]
        deception.executed = True
        deception.start_time = datetime.utcnow()
        deception.end_time = deception.start_time + timedelta(hours=deception.duration)
        
        # Simulate success based on probability
        if actual_enemy_response is None:
            # Simulate if not provided
            success = random.random() < deception.success_probability
            if success:
                deception.actual_enemy_response = deception.expected_enemy_response
            else:
                deception.actual_enemy_response = "Enemy did not react as expected"
        else:
            deception.actual_enemy_response = actual_enemy_response
            # Check if actual response matches expected
            success = actual_enemy_response.lower() in deception.expected_enemy_response.lower()
        
        deception.success = success
        
        if success:
            self.successful_deceptions += 1
            # Increase enemy gullibility (they're learning to distrust us less)
            self.enemy_gullibility = min(1.0, self.enemy_gullibility + 0.05)
        else:
            self.failed_deceptions += 1
            # Decrease enemy gullibility (they're learning)
            self.enemy_gullibility = max(0.0, self.enemy_gullibility - 0.1)
        
        # Move to history
        self.deception_history.append(deception)
        del self.active_deceptions[deception_id]
        
        return success

    def assess_deception_success(
        self,
        deception_id: str,
        achieved_objective: bool,
        enemy_deceived: bool,
        casualties_avoided: int = 0,
        advantage_gained: float = 0.0,
    ) -> DeceptionSuccess:
        """Assess overall success of deception operation."""
        # Find deception in history
        deception = next(
            (d for d in self.deception_history if d.deception_id == deception_id),
            None
        )
        
        if deception is None:
            raise ValueError(f"Deception {deception_id} not found in history")
        
        # Generate lessons learned
        lessons = []
        if achieved_objective and enemy_deceived:
            lessons.append(f"{deception.deception_type.name} highly effective")
            lessons.append("Maintain similar tactics for future operations")
        elif achieved_objective and not enemy_deceived:
            lessons.append("Objective achieved despite enemy awareness")
            lessons.append("Enemy may anticipate this deception in future")
        elif not achieved_objective and enemy_deceived:
            lessons.append("Deception worked but failed to achieve objective")
            lessons.append("Better coordination needed between deception and main operation")
        else:
            lessons.append(f"{deception.deception_type.name} failed")
            lessons.append("Enemy may have detected preparation")
            lessons.append("Avoid this deception type for some time")
        
        if casualties_avoided > 0:
            lessons.append(f"Deception saved {casualties_avoided} casualties")
        
        success_assessment = DeceptionSuccess(
            deception_id=deception_id,
            achieved_objective=achieved_objective,
            enemy_deceived=enemy_deceived,
            unexpected_responses=[],
            casualties_avoided=casualties_avoided,
            tactical_advantage_gained=advantage_gained,
            lessons_learned=lessons,
        )
        
        self.success_history.append(success_assessment)
        
        return success_assessment

    def recommend_deception(
        self,
        enemy_states: List[EnemyState],
        objective: str,
        friendly_strength: float = 0.7,
    ) -> List[Tuple[DeceptionType, float]]:
        """
        Recommend deception types based on enemy state.
        
        Returns: List of (deception_type, effectiveness) sorted by effectiveness
        """
        recommendations = []
        
        for deception_type in DeceptionType:
            effectiveness = self._calculate_success_probability(
                deception_type,
                enemy_states,
                friendly_strength
            )
            recommendations.append((deception_type, effectiveness))
        
        # Sort by effectiveness
        recommendations.sort(key=lambda x: x[1], reverse=True)
        
        return recommendations

    def get_statistics(self) -> Dict[str, Any]:
        """Get deception engine statistics."""
        if self.total_deceptions > 0:
            success_rate = self.successful_deceptions / self.total_deceptions
        else:
            success_rate = 0.0
        
        return {
            "total_deceptions": self.total_deceptions,
            "successful_deceptions": self.successful_deceptions,
            "failed_deceptions": self.failed_deceptions,
            "success_rate": success_rate,
            "active_deceptions": len(self.active_deceptions),
            "enemy_gullibility": self.enemy_gullibility,
        }


# Example usage
if __name__ == "__main__":
    print("=== SUN TZU DECEPTION ENGINE DEMO ===\n")
    
    deception_engine = DeceptionEngine()
    
    # Assess enemy
    print("=== ENEMY ASSESSMENT ===")
    enemy_states = deception_engine.assess_enemy_state(
        strength=0.8,
        readiness=0.9,
        morale=0.85,
        cohesion=0.9,
        recent_activity="aggressive"
    )
    print(f"Enemy States: {[state.name for state in enemy_states]}")
    
    # Get recommendations
    print("\n=== DECEPTION RECOMMENDATIONS ===")
    recommendations = deception_engine.recommend_deception(
        enemy_states=enemy_states,
        objective="Lure enemy into ambush",
        friendly_strength=0.6,
    )
    
    print("Top 5 recommended deceptions:")
    for i, (dec_type, effectiveness) in enumerate(recommendations[:5], 1):
        print(f"{i}. {dec_type.name}: {effectiveness:.1%} effective")
    
    # Create deception plan
    print("\n=== CREATING DECEPTION PLAN ===")
    best_deception = recommendations[0][0]
    plan = deception_engine.create_deception(
        deception_type=best_deception,
        enemy_states=enemy_states,
        objective="Lure enemy into killing zone",
        friendly_strength=0.6,
    )
    
    print(f"Deception ID: {plan.deception_id}")
    print(f"Type: {plan.deception_type.name}")
    print(f"Objective: {plan.objective}")
    print(f"Duration: {plan.duration} hours")
    print(f"Success Probability: {plan.success_probability:.1%}")
    print(f"\nExpected Enemy Response: {plan.expected_enemy_response}")
    print(f"\nActions ({len(plan.actions)} steps):")
    for i, action in enumerate(plan.actions[:5], 1):
        print(f"  {i}. {action}")
    if len(plan.actions) > 5:
        print(f"  ... and {len(plan.actions) - 5} more actions")
    
    print(f"\nResources Required:")
    for resource in plan.resources_required:
        print(f"  - {resource}")
    
    print(f"\nRisks:")
    for risk in plan.risks:
        print(f"  - {risk}")
    
    # Execute deception
    print("\n=== EXECUTING DECEPTION ===")
    success = deception_engine.execute_deception(plan.deception_id)
    print(f"Execution Result: {'SUCCESS' if success else 'FAILED'}")
    print(f"Actual Enemy Response: {plan.actual_enemy_response}")
    
    # Assess success
    print("\n=== SUCCESS ASSESSMENT ===")
    assessment = deception_engine.assess_deception_success(
        deception_id=plan.deception_id,
        achieved_objective=success,
        enemy_deceived=success,
        casualties_avoided=150 if success else 0,
        advantage_gained=0.8 if success else 0.2,
    )
    
    print(f"Objective Achieved: {assessment.achieved_objective}")
    print(f"Enemy Deceived: {assessment.enemy_deceived}")
    print(f"Casualties Avoided: {assessment.casualties_avoided}")
    print(f"Advantage Gained: {assessment.tactical_advantage_gained:.1%}")
    print(f"\nLessons Learned:")
    for lesson in assessment.lessons_learned:
        print(f"  - {lesson}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = deception_engine.get_statistics()
    print(f"Total Deceptions: {stats['total_deceptions']}")
    print(f"Success Rate: {stats['success_rate']:.1%}")
    print(f"Enemy Gullibility: {stats['enemy_gullibility']:.1%}")

"""
Habit Formation and Behavioral Change.

Models for analyzing habit loops, behavioral patterns,
and change psychology.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta

from ..core.base import PsychModel, PsychOutput, AnalysisDomain
from ..core.schemas import BehaviorPattern, BehaviorCategory


class HabitStrength(Enum):
    """Habit strength levels."""
    NASCENT = "nascent"  # Just starting
    DEVELOPING = "developing"  # Building
    ESTABLISHED = "established"  # Regular
    AUTOMATIC = "automatic"  # Fully habitual
    ENTRENCHED = "entrenched"  # Hard to break


class ChangeStage(Enum):
    """Stages of change (Transtheoretical Model)."""
    PRECONTEMPLATION = "precontemplation"  # Not thinking about change
    CONTEMPLATION = "contemplation"  # Thinking about change
    PREPARATION = "preparation"  # Planning to change
    ACTION = "action"  # Actively changing
    MAINTENANCE = "maintenance"  # Sustaining change
    RELAPSE = "relapse"  # Returned to old behavior


class HabitType(Enum):
    """Types of habits."""
    KEYSTONE = "keystone"  # Triggers other positive habits
    ROUTINE = "routine"  # Regular daily habits
    COPING = "coping"  # Stress response habits
    SOCIAL = "social"  # Social context habits
    IDENTITY = "identity"  # Identity-based habits


@dataclass
class HabitLoop:
    """
    The habit loop structure (cue-routine-reward).
    """
    name: str
    habit_type: HabitType
    
    # Cue
    cue_type: str  # time, location, emotional, social, preceding_action
    cue_trigger: str
    
    # Routine
    routine_behavior: str
    routine_difficulty: float = 0.5  # 0-1
    
    # Reward
    reward_type: str = "intrinsic"  # intrinsic, extrinsic, social, emotional
    reward_strength: float = 0.5  # 0-1
    
    # Habit properties
    strength: HabitStrength = HabitStrength.NASCENT
    days_active: int = 0
    success_rate: float = 0.0
    
    def is_established(self) -> bool:
        """Check if habit is established (66+ days)."""
        return self.days_active >= 66 and self.success_rate >= 0.8


@dataclass
class BehaviorChange:
    """Represents a behavior change attempt."""
    target_behavior: str
    current_stage: ChangeStage
    start_date: Optional[datetime] = None
    
    # Motivation
    intrinsic_motivation: float = 0.5
    extrinsic_motivation: float = 0.5
    
    # Barriers and enablers
    barriers: List[str] = field(default_factory=list)
    enablers: List[str] = field(default_factory=list)
    
    # Progress
    days_in_stage: int = 0
    relapse_count: int = 0
    
    @property
    def total_motivation(self) -> float:
        """Calculate total motivation."""
        # Intrinsic is weighted more for sustainability
        return (self.intrinsic_motivation * 0.7) + (self.extrinsic_motivation * 0.3)


class HabitAnalyzer(PsychModel):
    """
    Analyzes habit patterns and behavioral change.
    """
    
    def __init__(self):
        self.habits: List[HabitLoop] = []
        self.changes: List[BehaviorChange] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze habit and behavior data."""
        habits = self._parse_habits(input_data.get("habits", []))
        changes = self._parse_changes(input_data.get("changes", []))
        
        # Analyze patterns
        patterns = self.identify_patterns(habits)
        
        # Generate behaviors
        behaviors = [
            BehaviorPattern(
                category=BehaviorCategory.HEALTH if h.habit_type == HabitType.KEYSTONE else BehaviorCategory.SOCIAL,
                frequency="daily" if h.strength in [HabitStrength.AUTOMATIC, HabitStrength.ENTRENCHED] else "irregular",
                triggers=[h.cue_trigger],
                emotional_drivers=[h.reward_type],
            )
            for h in habits
        ]
        
        return PsychOutput(
            biases=[],
            emotions=[],
            behaviors=behaviors,
            identity_markers=[],
            risk_factors=patterns.get("risk_factors", []),
            confidence=0.7,
            raw_output={
                "habits": [h.__dict__ for h in habits],
                "patterns": patterns,
            }
        )
    
    def _parse_habits(self, habit_data: List[Dict[str, Any]]) -> List[HabitLoop]:
        """Parse habit data into HabitLoop objects."""
        habits = []
        for h in habit_data:
            habit = HabitLoop(
                name=h.get("name", "Unknown"),
                habit_type=HabitType(h.get("type", "routine")),
                cue_type=h.get("cue_type", "time"),
                cue_trigger=h.get("cue_trigger", ""),
                routine_behavior=h.get("behavior", ""),
                reward_type=h.get("reward_type", "intrinsic"),
                reward_strength=h.get("reward_strength", 0.5),
                days_active=h.get("days_active", 0),
                success_rate=h.get("success_rate", 0.0),
            )
            
            # Calculate strength
            habit.strength = self._calculate_habit_strength(habit)
            habits.append(habit)
        
        return habits
    
    def _parse_changes(self, change_data: List[Dict[str, Any]]) -> List[BehaviorChange]:
        """Parse behavior change data."""
        changes = []
        for c in change_data:
            change = BehaviorChange(
                target_behavior=c.get("target", ""),
                current_stage=ChangeStage(c.get("stage", "contemplation")),
                intrinsic_motivation=c.get("intrinsic_motivation", 0.5),
                extrinsic_motivation=c.get("extrinsic_motivation", 0.5),
                barriers=c.get("barriers", []),
                enablers=c.get("enablers", []),
                days_in_stage=c.get("days_in_stage", 0),
                relapse_count=c.get("relapse_count", 0),
            )
            changes.append(change)
        return changes
    
    def _calculate_habit_strength(self, habit: HabitLoop) -> HabitStrength:
        """Calculate habit strength from metrics."""
        if habit.days_active < 7:
            return HabitStrength.NASCENT
        elif habit.days_active < 21:
            return HabitStrength.DEVELOPING
        elif habit.days_active < 66:
            if habit.success_rate >= 0.7:
                return HabitStrength.ESTABLISHED
            else:
                return HabitStrength.DEVELOPING
        else:
            if habit.success_rate >= 0.9:
                return HabitStrength.ENTRENCHED
            elif habit.success_rate >= 0.8:
                return HabitStrength.AUTOMATIC
            else:
                return HabitStrength.ESTABLISHED
    
    def identify_patterns(self, habits: List[HabitLoop]) -> Dict[str, Any]:
        """Identify patterns across habits."""
        patterns = {
            "total_habits": len(habits),
            "keystone_count": 0,
            "automatic_count": 0,
            "nascent_count": 0,
            "common_cues": {},
            "common_rewards": {},
            "risk_factors": [],
        }
        
        for habit in habits:
            if habit.habit_type == HabitType.KEYSTONE:
                patterns["keystone_count"] += 1
            
            if habit.strength in [HabitStrength.AUTOMATIC, HabitStrength.ENTRENCHED]:
                patterns["automatic_count"] += 1
            elif habit.strength == HabitStrength.NASCENT:
                patterns["nascent_count"] += 1
            
            # Track cues
            cue = habit.cue_type
            patterns["common_cues"][cue] = patterns["common_cues"].get(cue, 0) + 1
            
            # Track rewards
            reward = habit.reward_type
            patterns["common_rewards"][reward] = patterns["common_rewards"].get(reward, 0) + 1
        
        # Identify risks
        if patterns["nascent_count"] > patterns["automatic_count"]:
            patterns["risk_factors"].append(
                "Many new habits - risk of overload and abandonment"
            )
        
        if patterns["keystone_count"] == 0:
            patterns["risk_factors"].append(
                "No keystone habits identified - consider adding foundational habits"
            )
        
        return patterns
    
    def create_habit_plan(
        self,
        target_behavior: str,
        cue_options: List[str],
        reward_options: List[str],
        current_habits: List[HabitLoop] = None
    ) -> Dict[str, Any]:
        """
        Create a habit formation plan.
        
        Uses habit stacking and implementation intentions.
        """
        plan = {
            "target": target_behavior,
            "implementation_intention": "",
            "habit_stack": None,
            "recommended_cue": None,
            "recommended_reward": None,
            "milestones": [],
            "potential_obstacles": [],
            "strategies": [],
        }
        
        # Select best cue (prefer time-based for consistency)
        if "time" in [c.lower() for c in cue_options]:
            plan["recommended_cue"] = "time-based cue"
        elif cue_options:
            plan["recommended_cue"] = cue_options[0]
        
        # Select reward (prefer intrinsic)
        intrinsic_rewards = [r for r in reward_options if "intrinsic" in r.lower()]
        if intrinsic_rewards:
            plan["recommended_reward"] = intrinsic_rewards[0]
        elif reward_options:
            plan["recommended_reward"] = reward_options[0]
        
        # Generate implementation intention
        plan["implementation_intention"] = (
            f"When [cue: {plan['recommended_cue']}], "
            f"I will [{target_behavior}], "
            f"and then reward myself with [{plan['recommended_reward']}]."
        )
        
        # Check for habit stacking opportunity
        if current_habits:
            established = [h for h in current_habits if h.is_established()]
            if established:
                plan["habit_stack"] = (
                    f"After I [{established[0].routine_behavior}], "
                    f"I will [{target_behavior}]."
                )
        
        # Generate milestones
        plan["milestones"] = [
            {"day": 7, "description": "First week complete - habit is fragile"},
            {"day": 21, "description": "Three weeks - developing neural pathways"},
            {"day": 66, "description": "Two months - habit becoming automatic"},
            {"day": 90, "description": "Three months - habit is established"},
        ]
        
        # Generate strategies
        plan["strategies"] = [
            "Start incredibly small - make it impossible to fail",
            "Never miss twice in a row",
            "Track your progress visually",
            "Design your environment to make the habit easier",
            "Join or create a community around the habit",
        ]
        
        return plan
    
    def analyze_change_readiness(
        self,
        change: BehaviorChange
    ) -> Dict[str, Any]:
        """
        Analyze readiness for behavior change.
        """
        readiness = {
            "stage": change.current_stage.value,
            "motivation_score": change.total_motivation,
            "barrier_count": len(change.barriers),
            "enabler_count": len(change.enablers),
            "readiness_score": 0.0,
            "recommendations": [],
        }
        
        # Calculate readiness score
        stage_scores = {
            ChangeStage.PRECONTEMPLATION: 0.1,
            ChangeStage.CONTEMPLATION: 0.3,
            ChangeStage.PREPARATION: 0.5,
            ChangeStage.ACTION: 0.7,
            ChangeStage.MAINTENANCE: 0.9,
            ChangeStage.RELAPSE: 0.4,
        }
        
        base_score = stage_scores.get(change.current_stage, 0.3)
        motivation_factor = change.total_motivation
        barrier_penalty = min(len(change.barriers) * 0.05, 0.2)
        enabler_bonus = min(len(change.enablers) * 0.03, 0.15)
        
        readiness["readiness_score"] = min(max(
            base_score + motivation_factor * 0.3 - barrier_penalty + enabler_bonus,
            0.0
        ), 1.0)
        
        # Stage-specific recommendations
        if change.current_stage == ChangeStage.PRECONTEMPLATION:
            readiness["recommendations"] = [
                "Raise awareness of the issue",
                "Explore values and goals",
                "Avoid pressuring - focus on information",
            ]
        elif change.current_stage == ChangeStage.CONTEMPLATION:
            readiness["recommendations"] = [
                "Explore pros and cons",
                "Address ambivalence",
                "Build confidence in ability to change",
            ]
        elif change.current_stage == ChangeStage.PREPARATION:
            readiness["recommendations"] = [
                "Create specific action plan",
                "Set start date",
                "Prepare environment",
                "Build support system",
            ]
        elif change.current_stage == ChangeStage.ACTION:
            readiness["recommendations"] = [
                "Implement plan consistently",
                "Monitor and adjust",
                "Celebrate small wins",
                "Plan for obstacles",
            ]
        elif change.current_stage == ChangeStage.MAINTENANCE:
            readiness["recommendations"] = [
                "Identify high-risk situations",
                "Develop coping strategies",
                "Build identity around new behavior",
            ]
        elif change.current_stage == ChangeStage.RELAPSE:
            readiness["recommendations"] = [
                "Treat as learning, not failure",
                "Analyze what triggered relapse",
                "Return to preparation stage",
                "Strengthen coping strategies",
            ]
        
        return readiness
    
    def predict_habit_success(
        self,
        habit: HabitLoop,
        barriers: List[str],
        support_level: float
    ) -> Dict[str, Any]:
        """
        Predict probability of habit success.
        """
        # Base probability from habit characteristics
        base_prob = 0.3
        
        # Reward strength effect
        base_prob += habit.reward_strength * 0.15
        
        # Difficulty effect (inverse)
        base_prob -= habit.routine_difficulty * 0.1
        
        # Keystone habit bonus
        if habit.habit_type == HabitType.KEYSTONE:
            base_prob += 0.1
        
        # Current progress
        if habit.days_active > 0:
            progress_bonus = min(habit.days_active / 66 * 0.3, 0.3)
            base_prob += progress_bonus
        
        # Success rate effect
        if habit.success_rate > 0:
            base_prob += habit.success_rate * 0.1
        
        # Barrier effect
        barrier_penalty = min(len(barriers) * 0.05, 0.25)
        base_prob -= barrier_penalty
        
        # Support effect
        base_prob += support_level * 0.15
        
        success_prob = min(max(base_prob, 0.1), 0.95)
        
        return {
            "success_probability": success_prob,
            "days_to_automation": self._estimate_days_to_automation(habit),
            "risk_factors": barriers,
            "success_factors": [
                f"Reward strength: {habit.reward_strength:.0%}",
                f"Support level: {support_level:.0%}",
            ],
            "recommendation": self._get_probability_recommendation(success_prob),
        }
    
    def _estimate_days_to_automation(self, habit: HabitLoop) -> int:
        """Estimate days until habit becomes automatic."""
        # Average is 66 days, but varies by difficulty
        base_days = 66
        
        # Adjust for difficulty
        difficulty_factor = 1 + habit.routine_difficulty
        
        # Adjust for reward strength (stronger rewards = faster)
        reward_factor = 1 - (habit.reward_strength * 0.3)
        
        estimated = base_days * difficulty_factor * reward_factor
        
        # Subtract days already active
        remaining = max(int(estimated) - habit.days_active, 1)
        
        return remaining
    
    def _get_probability_recommendation(self, prob: float) -> str:
        """Get recommendation based on success probability."""
        if prob >= 0.8:
            return "High success likelihood - maintain consistency"
        elif prob >= 0.6:
            return "Good chance - address remaining barriers"
        elif prob >= 0.4:
            return "Moderate chance - simplify the habit or increase support"
        elif prob >= 0.2:
            return "Challenging - consider smaller steps or different approach"
        else:
            return "Low probability - significantly redesign the habit"
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on habit examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "habit_analyzer",
            "habit_count": len(self.habits),
            "change_count": len(self.changes),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.habits = []
        self.changes = []

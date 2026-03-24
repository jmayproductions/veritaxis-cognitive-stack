"""
Resilience and Stress Response Analysis.

Models for analyzing psychological resilience, coping mechanisms,
and stress response patterns.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from ..core.base import PsychModel, PsychOutput, AnalysisDomain, RiskLevel
from ..core.schemas import EmotionState, EmotionCategory, TraumaIndicator
from ..core.metrics import calculate_resilience_index


class CopingStyle(Enum):
    """Coping style categories."""
    PROBLEM_FOCUSED = "problem_focused"
    EMOTION_FOCUSED = "emotion_focused"
    AVOIDANT = "avoidant"
    SOCIAL_SUPPORT = "social_support"
    COGNITIVE_REFRAME = "cognitive_reframe"
    SPIRITUAL = "spiritual"


class StressLevel(Enum):
    """Stress level categories."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    SEVERE = "severe"
    CRISIS = "crisis"


class ResilienceFactor(Enum):
    """Resilience factor types."""
    OPTIMISM = "optimism"
    SELF_EFFICACY = "self_efficacy"
    SOCIAL_SUPPORT = "social_support"
    EMOTIONAL_REGULATION = "emotional_regulation"
    COGNITIVE_FLEXIBILITY = "cognitive_flexibility"
    PURPOSE = "purpose"
    ADAPTABILITY = "adaptability"
    PROBLEM_SOLVING = "problem_solving"


@dataclass
class CopingMechanism:
    """Represents a coping mechanism."""
    name: str
    style: CopingStyle
    effectiveness: float  # 0-1
    frequency: str  # rarely, sometimes, often, always
    is_adaptive: bool = True
    contexts: List[str] = field(default_factory=list)


@dataclass
class StressResponse:
    """Represents a stress response pattern."""
    trigger_type: str
    intensity: float
    duration_minutes: int
    physical_symptoms: List[str]
    cognitive_symptoms: List[str]
    behavioral_response: str
    coping_used: List[str]
    recovery_time_hours: float


@dataclass
class ResilienceProfile:
    """Psychological resilience profile."""
    
    # Core resilience factors (0-1 scale)
    optimism: float = 0.5
    self_efficacy: float = 0.5
    social_support: float = 0.5
    emotional_regulation: float = 0.5
    cognitive_flexibility: float = 0.5
    sense_of_purpose: float = 0.5
    adaptability: float = 0.5
    problem_solving: float = 0.5
    
    # Coping mechanisms
    primary_coping_style: CopingStyle = CopingStyle.PROBLEM_FOCUSED
    coping_mechanisms: List[CopingMechanism] = field(default_factory=list)
    
    # Stress response
    baseline_stress: float = 0.3
    stress_tolerance: float = 0.5
    recovery_speed: float = 0.5
    
    # Vulnerability factors
    past_trauma_count: int = 0
    chronic_stressors: int = 0
    
    @property
    def resilience_score(self) -> float:
        """Calculate overall resilience score."""
        factors = [
            self.optimism,
            self.self_efficacy,
            self.social_support,
            self.emotional_regulation,
            self.cognitive_flexibility,
            self.sense_of_purpose,
            self.adaptability,
            self.problem_solving,
        ]
        
        base_score = sum(factors) / len(factors)
        
        # Adjust for coping
        adaptive_coping = sum(1 for c in self.coping_mechanisms if c.is_adaptive)
        coping_bonus = min(adaptive_coping * 0.02, 0.1)
        
        # Adjust for vulnerabilities
        trauma_penalty = min(self.past_trauma_count * 0.02, 0.1)
        stressor_penalty = min(self.chronic_stressors * 0.03, 0.15)
        
        return max(min(base_score + coping_bonus - trauma_penalty - stressor_penalty, 1.0), 0.0)
    
    @property
    def antifragility_potential(self) -> float:
        """
        Calculate potential for antifragility.
        
        Antifragility = growing stronger from stressors.
        """
        growth_factors = [
            self.cognitive_flexibility,
            self.adaptability,
            self.problem_solving,
        ]
        
        base = sum(growth_factors) / len(growth_factors)
        
        # Past trauma can increase antifragility if well-processed
        if self.past_trauma_count > 0 and self.recovery_speed > 0.6:
            base += 0.1  # Post-traumatic growth potential
        
        return min(base, 1.0)


# =============================================================================
# MALADAPTIVE COPING PATTERNS
# =============================================================================

MALADAPTIVE_PATTERNS: Dict[str, Dict[str, Any]] = {
    "avoidance": {
        "name": "Avoidance",
        "description": "Avoiding stressors rather than addressing them",
        "signs": ["procrastination", "denial", "distraction", "withdrawal"],
        "risks": ["problem escalation", "anxiety increase", "isolation"],
        "intervention": "Gradual exposure with support",
    },
    "rumination": {
        "name": "Rumination",
        "description": "Repetitive negative thinking about past events",
        "signs": ["dwelling on past", "self-blame", "endless analysis", "regret loops"],
        "risks": ["depression", "anxiety", "sleep problems"],
        "intervention": "Mindfulness and cognitive restructuring",
    },
    "catastrophizing": {
        "name": "Catastrophizing",
        "description": "Assuming worst-case outcomes",
        "signs": ["worst-case thinking", "exaggeration", "panic", "paralysis"],
        "risks": ["chronic anxiety", "decision paralysis", "relationship strain"],
        "intervention": "Probability assessment and evidence gathering",
    },
    "emotional_suppression": {
        "name": "Emotional Suppression",
        "description": "Blocking or denying emotional experience",
        "signs": ["emotional numbness", "fake positivity", "avoiding feelings"],
        "risks": ["physical symptoms", "eventual breakdown", "relationship issues"],
        "intervention": "Safe emotional expression and processing",
    },
    "substance_use": {
        "name": "Substance Use",
        "description": "Using substances to cope with stress",
        "signs": ["increased alcohol", "self-medication", "dependence"],
        "risks": ["addiction", "health problems", "worsening mental health"],
        "intervention": "Professional support and alternative coping",
    },
    "social_withdrawal": {
        "name": "Social Withdrawal",
        "description": "Isolating from social support",
        "signs": ["canceling plans", "avoiding contact", "isolation"],
        "risks": ["depression", "lost support", "loneliness"],
        "intervention": "Gradual social re-engagement",
    },
}


class ResilienceAnalyzer(PsychModel):
    """
    Analyzes psychological resilience and stress response.
    """
    
    def __init__(self):
        self.profiles: List[ResilienceProfile] = []
        self.stress_history: List[StressResponse] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze resilience from input data."""
        profile = self.build_profile(input_data)
        
        # Detect maladaptive patterns
        patterns = self._detect_maladaptive_patterns(input_data)
        
        # Calculate risk factors
        risk_factors = []
        if profile.resilience_score < 0.4:
            risk_factors.append("Low resilience score")
        if profile.baseline_stress > 0.7:
            risk_factors.append("High baseline stress")
        if len(patterns) > 0:
            risk_factors.append(f"{len(patterns)} maladaptive coping patterns detected")
        
        return PsychOutput(
            biases=[],
            emotions=[],
            behaviors=[],
            identity_markers=[],
            risk_factors=risk_factors,
            confidence=0.7,
            raw_output={
                "profile": profile.__dict__,
                "resilience_score": profile.resilience_score,
                "maladaptive_patterns": patterns,
            }
        )
    
    def build_profile(self, data: Dict[str, Any]) -> ResilienceProfile:
        """Build resilience profile from data."""
        profile = ResilienceProfile(
            optimism=data.get("optimism", 0.5),
            self_efficacy=data.get("self_efficacy", 0.5),
            social_support=data.get("social_support", 0.5),
            emotional_regulation=data.get("emotional_regulation", 0.5),
            cognitive_flexibility=data.get("cognitive_flexibility", 0.5),
            sense_of_purpose=data.get("purpose", 0.5),
            adaptability=data.get("adaptability", 0.5),
            problem_solving=data.get("problem_solving", 0.5),
            baseline_stress=data.get("baseline_stress", 0.3),
            stress_tolerance=data.get("stress_tolerance", 0.5),
            recovery_speed=data.get("recovery_speed", 0.5),
            past_trauma_count=data.get("trauma_count", 0),
            chronic_stressors=data.get("chronic_stressors", 0),
        )
        
        # Parse coping mechanisms
        for cm in data.get("coping_mechanisms", []):
            profile.coping_mechanisms.append(CopingMechanism(
                name=cm.get("name", "Unknown"),
                style=CopingStyle(cm.get("style", "problem_focused")),
                effectiveness=cm.get("effectiveness", 0.5),
                frequency=cm.get("frequency", "sometimes"),
                is_adaptive=cm.get("is_adaptive", True),
            ))
        
        self.profiles.append(profile)
        return profile
    
    def _detect_maladaptive_patterns(
        self,
        data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Detect maladaptive coping patterns."""
        detected = []
        
        # Check behavioral indicators
        behaviors = data.get("recent_behaviors", [])
        behaviors_lower = [b.lower() for b in behaviors]
        
        for pattern_id, pattern_info in MALADAPTIVE_PATTERNS.items():
            for sign in pattern_info["signs"]:
                if any(sign.lower() in b for b in behaviors_lower):
                    detected.append({
                        "pattern": pattern_info["name"],
                        "evidence": sign,
                        "risks": pattern_info["risks"],
                        "intervention": pattern_info["intervention"],
                    })
                    break
        
        return detected
    
    def assess_stress_response(
        self,
        stressor: str,
        intensity: float,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Assess predicted stress response to a stressor.
        """
        profile = self.profiles[-1] if self.profiles else ResilienceProfile()
        
        # Calculate expected stress level
        base_stress = intensity * 0.5
        
        # Adjust for resilience
        stress_reduction = profile.resilience_score * 0.3
        
        # Adjust for support
        support_reduction = profile.social_support * 0.2
        
        expected_stress = max(base_stress - stress_reduction - support_reduction, 0.1)
        
        # Predict recovery
        recovery_hours = (intensity * 24) / (profile.recovery_speed + 0.1)
        
        # Predict coping strategy
        predicted_coping = self._predict_coping(profile, intensity)
        
        return {
            "expected_stress_level": expected_stress,
            "stress_category": self._categorize_stress(expected_stress),
            "predicted_recovery_hours": recovery_hours,
            "predicted_coping": predicted_coping,
            "recommendations": self._generate_stress_recommendations(
                expected_stress, profile
            ),
        }
    
    def _predict_coping(
        self,
        profile: ResilienceProfile,
        intensity: float
    ) -> str:
        """Predict likely coping strategy."""
        if profile.coping_mechanisms:
            # Use most effective adaptive mechanism
            adaptive = [c for c in profile.coping_mechanisms if c.is_adaptive]
            if adaptive:
                best = max(adaptive, key=lambda c: c.effectiveness)
                return f"{best.style.value}: {best.name}"
        
        # Default based on profile
        if profile.problem_solving > 0.6:
            return "problem_focused: Active problem solving"
        elif profile.social_support > 0.6:
            return "social_support: Seeking support from others"
        elif profile.emotional_regulation > 0.6:
            return "emotion_focused: Emotional processing"
        else:
            return "cognitive_reframe: Perspective change"
    
    def _categorize_stress(self, level: float) -> str:
        """Categorize stress level."""
        if level < 0.2:
            return StressLevel.MINIMAL.value
        elif level < 0.4:
            return StressLevel.LOW.value
        elif level < 0.6:
            return StressLevel.MODERATE.value
        elif level < 0.8:
            return StressLevel.HIGH.value
        elif level < 0.9:
            return StressLevel.SEVERE.value
        else:
            return StressLevel.CRISIS.value
    
    def _generate_stress_recommendations(
        self,
        stress_level: float,
        profile: ResilienceProfile
    ) -> List[str]:
        """Generate stress management recommendations."""
        recommendations = []
        
        if stress_level > 0.7:
            recommendations.append("Consider professional support")
            recommendations.append("Prioritize immediate self-care")
        
        if profile.social_support < 0.4:
            recommendations.append("Reach out to trusted contacts for support")
        
        if profile.emotional_regulation < 0.4:
            recommendations.append("Practice grounding exercises")
        
        if profile.cognitive_flexibility < 0.4:
            recommendations.append("Try to identify alternative perspectives")
        
        # Always include
        recommendations.extend([
            "Maintain basic self-care (sleep, nutrition, movement)",
            "Break problems into smaller, manageable steps",
        ])
        
        return recommendations[:5]
    
    def calculate_post_traumatic_growth_potential(
        self,
        profile: ResilienceProfile,
        trauma_severity: float,
        support_quality: float,
        time_since_months: int
    ) -> Dict[str, Any]:
        """
        Calculate potential for post-traumatic growth.
        
        PTG = positive psychological change from struggle with challenging circumstances.
        """
        # Base potential
        potential = 0.3
        
        # Resilience factors increase potential
        potential += profile.cognitive_flexibility * 0.15
        potential += profile.sense_of_purpose * 0.1
        potential += profile.adaptability * 0.1
        
        # Support is critical
        potential += support_quality * 0.2
        
        # Time allows processing
        time_factor = min(time_since_months / 24, 1.0) * 0.1
        potential += time_factor
        
        # Very severe trauma can overwhelm
        if trauma_severity > 0.8:
            potential *= 0.7
        
        ptg_areas = {
            "new_possibilities": profile.adaptability * 0.8,
            "personal_strength": profile.self_efficacy * 0.8,
            "relating_to_others": profile.social_support * 0.8,
            "appreciation_of_life": min(time_since_months / 12, 1.0) * 0.7,
            "spiritual_change": profile.sense_of_purpose * 0.6,
        }
        
        return {
            "growth_potential": min(potential, 1.0),
            "ptg_areas": ptg_areas,
            "strongest_area": max(ptg_areas, key=ptg_areas.get),
            "recommendations": [
                "Narrative processing - writing about experience",
                "Meaning-making - finding purpose in struggle",
                "Social processing - sharing with trusted others",
                "Identity reconstruction - integrating experience",
            ],
        }
    
    def build_resilience_plan(
        self,
        profile: ResilienceProfile
    ) -> Dict[str, Any]:
        """
        Build personalized resilience enhancement plan.
        """
        # Identify weakest factors
        factors = {
            "optimism": profile.optimism,
            "self_efficacy": profile.self_efficacy,
            "social_support": profile.social_support,
            "emotional_regulation": profile.emotional_regulation,
            "cognitive_flexibility": profile.cognitive_flexibility,
            "sense_of_purpose": profile.sense_of_purpose,
            "adaptability": profile.adaptability,
            "problem_solving": profile.problem_solving,
        }
        
        sorted_factors = sorted(factors.items(), key=lambda x: x[1])
        weakest = sorted_factors[:3]
        
        # Generate targeted interventions
        interventions = {}
        
        intervention_map = {
            "optimism": [
                "Keep a gratitude journal (3 things daily)",
                "Practice 'best possible self' visualization",
                "Challenge negative automatic thoughts",
            ],
            "self_efficacy": [
                "Set and achieve small goals progressively",
                "Recall past successes when facing challenges",
                "Model behavior from successful others",
            ],
            "social_support": [
                "Schedule regular social activities",
                "Practice vulnerability with trusted people",
                "Join community or interest groups",
            ],
            "emotional_regulation": [
                "Practice mindfulness meditation",
                "Use emotion labeling and naming",
                "Develop a feelings vocabulary",
            ],
            "cognitive_flexibility": [
                "Practice perspective-taking exercises",
                "Learn new skills regularly",
                "Challenge your routines intentionally",
            ],
            "sense_of_purpose": [
                "Clarify personal values through exercises",
                "Connect daily activities to larger meaning",
                "Volunteer or help others regularly",
            ],
            "adaptability": [
                "Deliberately introduce small changes",
                "Practice problem-solving under uncertainty",
                "Develop multiple contingency plans",
            ],
            "problem_solving": [
                "Use structured problem-solving frameworks",
                "Practice breaking problems into components",
                "Seek diverse perspectives on problems",
            ],
        }
        
        for factor, score in weakest:
            interventions[factor] = {
                "current_score": score,
                "priority": "high" if score < 0.3 else "medium",
                "activities": intervention_map.get(factor, []),
            }
        
        return {
            "current_resilience": profile.resilience_score,
            "target_resilience": min(profile.resilience_score + 0.2, 0.9),
            "priority_factors": [f[0] for f in weakest],
            "interventions": interventions,
            "timeline_weeks": 12,
            "review_frequency": "weekly",
        }
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on resilience examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "resilience_analyzer",
            "profile_count": len(self.profiles),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.profiles = []
        self.stress_history = []

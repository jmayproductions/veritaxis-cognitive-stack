"""
Strategic Pressure Navigation System (SPNS)
============================================
Cognitive-state diplomacy with fractal feedback loops and gamified engagement.

Real-Time Diplomatic Command System (RT-DCS)
============================================
Real-time crisis diplomacy with decision trees and platform reaction curves.

Global Sentiment Diplomacy Engine (GSDE)
=========================================
Emotion-to-strategy matching with sentiment-driven narrative modulation.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
from datetime import datetime
from ..core.base import PsychModel


# ============================================================================
# STRATEGIC PRESSURE NAVIGATION SYSTEM (SPNS)
# ============================================================================

class GameLevel(Enum):
    REACTION = "level_1_reaction"
    SYMBOLIC = "level_2_symbolic_posturing"
    STRATEGIC = "level_3_strategic_mythos"


@dataclass
class CulturalFractureIndex:
    """Cultural Fracture Index (CFI) for high-susceptibility regions."""
    region: str
    susceptibility_score: float  # 0-1
    fracture_factors: List[str] = field(default_factory=list)
    

@dataclass
class AdaptiveAgent:
    """Agent with harm acceptance and cultural empathy metrics."""
    agent_id: str
    harm_acceptance_threshold: float  # HAT 0-1
    cultural_empathy_quotient: float  # CEQ 0-1
    behavioral_patterns: List[str] = field(default_factory=list)


class SPNS(PsychModel):
    """
    Strategic Pressure Navigation System
    Cognitive-state diplomacy with fractal feedback loops.
    """
    
    def __init__(self):
        super().__init__()
        self.fracture_indices = {}
        self.adaptive_agents = {}
        self.pressure_time_grid = {}
        self.game_levels = {
            GameLevel.REACTION: {"speed": "instant", "depth": "shallow", "engagement": 0.3},
            GameLevel.SYMBOLIC: {"speed": "hours", "depth": "moderate", "engagement": 0.6},
            GameLevel.STRATEGIC: {"speed": "days", "depth": "deep", "engagement": 0.9}
        }
        
    def calculate_cultural_fracture_index(
        self,
        region: str,
        ethnic_tension: float,
        economic_disparity: float,
        historical_grievance: float,
        media_polarization: float
    ) -> CulturalFractureIndex:
        """Calculate CFI for a region."""
        weights = {
            "ethnic": 0.30,
            "economic": 0.25,
            "historical": 0.25,
            "media": 0.20
        }
        
        cfi_score = (
            ethnic_tension * weights["ethnic"] +
            economic_disparity * weights["economic"] +
            historical_grievance * weights["historical"] +
            media_polarization * weights["media"]
        )
        
        factors = []
        if ethnic_tension > 0.7:
            factors.append("high_ethnic_tension")
        if economic_disparity > 0.7:
            factors.append("extreme_inequality")
        if historical_grievance > 0.7:
            factors.append("unresolved_historical_trauma")
        if media_polarization > 0.7:
            factors.append("severe_media_fragmentation")
            
        cfi = CulturalFractureIndex(
            region=region,
            susceptibility_score=cfi_score,
            fracture_factors=factors
        )
        
        self.fracture_indices[region] = cfi
        return cfi
    
    def simulate_gamified_engagement(
        self,
        message: str,
        target_audience: str,
        pressure_intensity: float
    ) -> Dict:
        """Simulate engagement through gamified layers."""
        # Determine appropriate game level based on pressure
        if pressure_intensity < 0.3:
            level = GameLevel.REACTION
        elif pressure_intensity < 0.7:
            level = GameLevel.SYMBOLIC
        else:
            level = GameLevel.STRATEGIC
            
        level_config = self.game_levels[level]
        
        # Calculate engagement score
        engagement_score = level_config["engagement"] * pressure_intensity
        
        return {
            "game_level": level.value,
            "engagement_score": engagement_score,
            "speed": level_config["speed"],
            "depth": level_config["depth"],
            "recommended_format": self._recommend_format(level)
        }
    
    def _recommend_format(self, level: GameLevel) -> str:
        """Recommend content format for game level."""
        formats = {
            GameLevel.REACTION: "instant_tweet",
            GameLevel.SYMBOLIC: "symbolic_imagery",
            GameLevel.STRATEGIC: "narrative_mythos_video"
        }
        return formats[level]
    
    def create_pressure_time_grid(
        self,
        event: str,
        time_windows: List[int],  # hours
        pressure_values: List[float]
    ) -> Dict:
        """Create Pressure-Time Grid (PTG)."""
        grid = {}
        for t, p in zip(time_windows, pressure_values):
            grid[f"T+{t}h"] = {
                "pressure": p,
                "risk_zone": "high" if p > 0.7 else "medium" if p > 0.4 else "low"
            }
            
        self.pressure_time_grid[event] = grid
        return {"event": event, "grid": grid}
    
    def analyze(self, data: Dict) -> Dict:
        region = data.get("region", "default")
        pressure = data.get("pressure_intensity", 0.5)
        message = data.get("message", "")
        return self.simulate_gamified_engagement(message, region, pressure)


# ============================================================================
# REAL-TIME DIPLOMATIC COMMAND SYSTEM (RT-DCS)
# ============================================================================

class DecisionBranch(Enum):
    DIRECT_REBUTTAL = "branch_a_direct"
    COUNTER_NARRATIVE = "branch_b_counter_narrative"
    SYMBOLIC_DIVERSION = "branch_c_symbolic"
    PLATFORM_SILENCE = "branch_d_silence"


@dataclass
class PlatformViralization:
    """Platform reaction curve with viralization speeds."""
    platform: str
    viralization_time_hours: float
    toxicity_rating: float
    reach_multiplier: float


class RTDCS(PsychModel):
    """
    Real-Time Diplomatic Command System
    Decision tree logic with platform reaction curves.
    """
    
    def __init__(self):
        super().__init__()
        self.platform_curves = {
            "TikTok": PlatformViralization("TikTok", 3.0, 0.6, 3.5),
            "Telegram": PlatformViralization("Telegram", 0.5, 0.8, 2.0),
            "YouTube": PlatformViralization("YouTube", 24.0, 0.4, 2.5),
            "Instagram": PlatformViralization("Instagram", 6.0, 0.5, 2.0),
            "Twitter_X": PlatformViralization("Twitter/X", 0.25, 0.9, 4.0)
        }
        self.decision_history = []
        
    def execute_decision_tree(
        self,
        crisis_severity: float,
        audience_hostility: float,
        time_pressure: float,
        available_evidence: float
    ) -> DecisionBranch:
        """Execute RT-DT-01 decision tree."""
        # Branch logic
        if available_evidence > 0.7 and time_pressure < 0.5:
            return DecisionBranch.DIRECT_REBUTTAL
        elif crisis_severity > 0.6 and audience_hostility < 0.5:
            return DecisionBranch.COUNTER_NARRATIVE
        elif time_pressure > 0.7:
            return DecisionBranch.PLATFORM_SILENCE
        else:
            return DecisionBranch.SYMBOLIC_DIVERSION
    
    def analyze_platform_reaction(
        self,
        platform: str,
        message_content: str
    ) -> Dict:
        """Analyze expected platform reaction curve."""
        if platform not in self.platform_curves:
            platform = "Twitter_X"  # Default
            
        curve = self.platform_curves[platform]
        
        return {
            "platform": platform,
            "viralization_time_hours": curve.viralization_time_hours,
            "toxicity_rating": curve.toxicity_rating,
            "reach_multiplier": curve.reach_multiplier,
            "recommendation": self._platform_recommendation(curve)
        }
    
    def _platform_recommendation(self, curve: PlatformViralization) -> str:
        """Generate platform recommendation."""
        if curve.toxicity_rating > 0.7:
            return "use_with_extreme_caution"
        elif curve.viralization_time_hours < 1.0:
            return "prepare_rapid_response_team"
        else:
            return "standard_monitoring"
    
    def generate_counterfactual_futures(
        self,
        current_state: Dict,
        num_futures: int = 3
    ) -> List[Dict]:
        """Generate counterfactual future states."""
        futures = []
        for i in range(num_futures):
            future = {
                "future_id": f"future_{i+1}",
                "probability": 1.0 / num_futures,
                "outcome": f"Scenario {i+1}: " + self._generate_outcome(current_state, i),
                "recommended_prep": self._prep_for_future(i)
            }
            futures.append(future)
        return futures
    
    def _generate_outcome(self, state: Dict, scenario_num: int) -> str:
        """Generate outcome description."""
        outcomes = [
            "Narrative accepted, crisis contained",
            "Narrative rejected, escalation moderate",
            "Narrative ignored, alternative emerges"
        ]
        return outcomes[scenario_num % len(outcomes)]
    
    def _prep_for_future(self, scenario_num: int) -> str:
        """Generate preparation recommendation."""
        preps = [
            "Prepare celebration messaging",
            "Prepare escalation containment",
            "Prepare alternative narrative pivot"
        ]
        return preps[scenario_num % len(preps)]
    
    def analyze(self, data: Dict) -> Dict:
        platform = data.get("platform", "Twitter_X")
        message = data.get("message", "")
        return self.analyze_platform_reaction(platform, message)


# ============================================================================
# GLOBAL SENTIMENT DIPLOMACY ENGINE (GSDE)
# ============================================================================

class EmotionType(Enum):
    ANGER = "anger"
    FEAR = "fear"
    GRIEF = "grief"
    PRIDE = "pride"
    DISGUST = "disgust"
    JOY = "joy"


@dataclass
class EmotionStrategy:
    """Emotion to strategy matching."""
    emotion: EmotionType
    strategy: str
    format_recommendation: str
    risk_level: str


class GSDE(PsychModel):
    """
    Global Sentiment Diplomacy Engine
    Emotion-to-strategy matching with sentiment modulation.
    """
    
    def __init__(self):
        super().__init__()
        self.emotion_strategy_map = {
            EmotionType.ANGER: EmotionStrategy(
                EmotionType.ANGER,
                "cathartic_redirection",
                "hero_speech",
                "medium"
            ),
            EmotionType.FEAR: EmotionStrategy(
                EmotionType.FEAR,
                "stabilizing_reassurance",
                "faq_explainer",
                "low"
            ),
            EmotionType.GRIEF: EmotionStrategy(
                EmotionType.GRIEF,
                "symbolic_solidarity",
                "memorial_montage",
                "low"
            ),
            EmotionType.PRIDE: EmotionStrategy(
                EmotionType.PRIDE,
                "identity_amplification",
                "hashtag_campaign",
                "high"
            ),
            EmotionType.DISGUST: EmotionStrategy(
                EmotionType.DISGUST,
                "scapegoat_displacement",
                "satire_content",
                "high"
            ),
            EmotionType.JOY: EmotionStrategy(
                EmotionType.JOY,
                "momentum_building",
                "viral_celebration",
                "low"
            )
        }
        self.sentiment_history = []
        
    def match_emotion_to_strategy(
        self,
        dominant_emotion: EmotionType,
        intensity: float
    ) -> Dict:
        """Match emotion to diplomatic strategy."""
        strategy = self.emotion_strategy_map[dominant_emotion]
        
        return {
            "emotion": dominant_emotion.value,
            "intensity": intensity,
            "strategy": strategy.strategy,
            "format": strategy.format_recommendation,
            "risk_level": strategy.risk_level,
            "deployment_timing": self._calculate_timing(intensity)
        }
    
    def _calculate_timing(self, intensity: float) -> str:
        """Calculate emotional peak timing."""
        if intensity > 0.8:
            return "T+1.5h_to_T+3h"  # Peak window
        elif intensity > 0.5:
            return "T+3h_to_T+6h"  # Sustained window
        else:
            return "T+6h_plus"  # Extended window
    
    def calculate_disinformation_bloom_index(
        self,
        misinformation_volume: float,
        spread_velocity: float,
        emotional_intensity: float
    ) -> Dict:
        """Calculate Disinformation Bloom Index (DBI)."""
        dbi = (
            misinformation_volume * 0.4 +
            spread_velocity * 0.35 +
            emotional_intensity * 0.25
        ) * 5  # Scale to 0-5
        
        if dbi > 3.0:
            crisis_level = "crisis"
        elif dbi > 2.0:
            crisis_level = "elevated"
        elif dbi > 1.0:
            crisis_level = "monitoring"
        else:
            crisis_level = "normal"
            
        return {
            "dbi_score": dbi,
            "crisis_level": crisis_level,
            "recommended_action": self._dbi_action(crisis_level)
        }
    
    def _dbi_action(self, crisis_level: str) -> str:
        """Recommend action based on DBI."""
        actions = {
            "crisis": "deploy_emergency_counter_narrative",
            "elevated": "increase_monitoring_frequency",
            "monitoring": "standard_fact_checking",
            "normal": "routine_surveillance"
        }
        return actions[crisis_level]
    
    def calculate_cultural_vulnerability_score(
        self,
        cultural_cohesion: float,
        media_literacy: float,
        institutional_trust: float
    ) -> float:
        """Calculate Cultural Vulnerability Score (CVS) 0-1."""
        cvs = 1.0 - (
            cultural_cohesion * 0.35 +
            media_literacy * 0.35 +
            institutional_trust * 0.30
        )
        return cvs
    
    def sentiment_narrative_modulation_workflow(
        self,
        current_sentiment: Dict[EmotionType, float],
        target_sentiment: Dict[EmotionType, float]
    ) -> Dict:
        """Generate sentiment modulation workflow."""
        # Find dominant current emotion
        dominant_current = max(current_sentiment, key=current_sentiment.get)
        dominant_target = max(target_sentiment, key=target_sentiment.get)
        
        # Get strategy
        strategy = self.match_emotion_to_strategy(dominant_current, current_sentiment[dominant_current])
        
        # Calculate modulation path
        modulation_steps = []
        if dominant_current != dominant_target:
            modulation_steps.append(f"Transition from {dominant_current.value} to {dominant_target.value}")
            modulation_steps.append(f"Use {strategy['strategy']} as bridge")
            modulation_steps.append(f"Deploy within {strategy['deployment_timing']}")
            
        return {
            "current_emotion": dominant_current.value,
            "target_emotion": dominant_target.value,
            "strategy": strategy,
            "modulation_steps": modulation_steps
        }
    
    def analyze(self, data: Dict) -> Dict:
        emotion = EmotionType(data.get("emotion", "fear"))
        intensity = data.get("intensity", 0.5)
        return self.match_emotion_to_strategy(emotion, intensity)

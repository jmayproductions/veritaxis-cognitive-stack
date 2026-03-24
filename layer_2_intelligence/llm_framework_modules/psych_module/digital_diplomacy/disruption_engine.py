# Digital Diplomacy Disruption Module
"""
Advanced geopolitical narrative warfare and digital statecraft systems.
Implements Digital Diplomacy Disruption Engine (DDDE), Crisis Modulation,
and Cultural Targeting algorithms from sophisticated diplomatic intelligence analysis.
"""

from ..core.base_model import PsychModel
from typing import Dict, List, Tuple, Optional, Any
import numpy as np
from dataclasses import dataclass
from enum import Enum


class ActorType(Enum):
    STATE = "state"
    NGO = "ngo"
    DIASPORA = "diaspora"
    MFA = "mfa"
    IO = "international_org"
    TECH_FIRM = "tech_firm"


class ChannelType(Enum):
    SOCIAL_MEDIA = "social_media"
    DIPLOMATIC_PLATFORM = "diplomatic_platform"
    HYBRID_COMMS = "hybrid_comms"


class DisruptionPattern(Enum):
    FROM_BELOW = "from_below"
    FROM_ABOVE = "from_above"
    FROM_ASIDE = "from_aside"
    THROUGH_DIFFUSION = "through_diffusion"
    THROUGH_CRISIS = "through_crisis"


@dataclass
class DiplomaticMessage:
    content: str
    actor_type: ActorType
    channel: ChannelType
    objective: str
    emotional_frame: str
    visual_density: float
    cultural_hooks: List[str]


@dataclass
class DisruptionTrajectory:
    engagement_score: float
    narrative_control_index: float
    disruption_vector: Dict[str, float]
    penetration_score: float
    cultural_resilience_impact: float


class DigitalDiplomacyDisruptionEngine(PsychModel):
    """
    Digital Diplomacy Disruption Engine (DDDE)
    Sophisticated system for geopolitical narrative warfare and cultural targeting.
    """
    
    def __init__(self):
        super().__init__()
        self.disruption_rules = {
            "visual_simplicity": {"boost": 1.5, "threshold": 0.7},
            "emotional_framing": {"boost": 2.0, "threshold": 0.8},
            "computational_personalization": {"boost": 1.8, "threshold": 0.6},
            "hybrid_engagement": {"boost": 1.3, "threshold": 0.5}
        }
        self.pattern_multipliers = {
            DisruptionPattern.FROM_BELOW: 0.8,
            DisruptionPattern.FROM_ABOVE: 1.2,
            DisruptionPattern.FROM_ASIDE: 1.0,
            DisruptionPattern.THROUGH_DIFFUSION: 1.1,
            DisruptionPattern.THROUGH_CRISIS: 2.0
        }
        self.disruption_logs = []
        
    def analyze(self, diplomatic_message: DiplomaticMessage, 
                disruption_pattern: DisruptionPattern,
                target_culture: Dict[str, Any]) -> DisruptionTrajectory:
        """
        Core disruption analysis using DDDE rules and patterns.
        """
        # Rule-based scoring
        rule_scores = self._apply_disruption_rules(diplomatic_message, target_culture)
        
        # Pattern-based modification
        pattern_modifier = self.pattern_multipliers[disruption_pattern]
        
        # Calculate base metrics
        engagement_score = self._calculate_engagement(diplomatic_message, rule_scores, pattern_modifier)
        narrative_control = self._calculate_narrative_control(diplomatic_message, target_culture)
        penetration_score = self._calculate_penetration(diplomatic_message, target_culture, pattern_modifier)
        cultural_impact = self._calculate_cultural_impact(diplomatic_message, target_culture)
        
        # Generate disruption vector
        disruption_vector = {
            "viral_potential": engagement_score * 0.8,
            "credibility_damage": narrative_control * 0.6,
            "cognitive_disruption": penetration_score * 0.7,
            "emotional_resonance": cultural_impact * 0.9
        }
        
        trajectory = DisruptionTrajectory(
            engagement_score=engagement_score,
            narrative_control_index=narrative_control,
            disruption_vector=disruption_vector,
            penetration_score=penetration_score,
            cultural_resilience_impact=cultural_impact
        )
        
        self.disruption_logs.append({
            "message": diplomatic_message,
            "pattern": disruption_pattern,
            "trajectory": trajectory,
            "timestamp": self._get_timestamp()
        })
        
        return trajectory
    
    def _apply_disruption_rules(self, message: DiplomaticMessage, 
                               target_culture: Dict[str, Any]) -> Dict[str, float]:
        """Apply DDDE rules: Visual Simplicity, Emotional Framing, etc."""
        scores = {}
        
        # Rule 1: Visual Simplicity → Engagement Boost
        visual_score = min(1.0, message.visual_density * 0.8)
        if visual_score > self.disruption_rules["visual_simplicity"]["threshold"]:
            scores["visual_simplicity"] = visual_score * self.disruption_rules["visual_simplicity"]["boost"]
        else:
            scores["visual_simplicity"] = visual_score
            
        # Rule 2: Emotional Framing → Amplification
        emotional_intensity = self._measure_emotional_intensity(message.emotional_frame)
        if emotional_intensity > self.disruption_rules["emotional_framing"]["threshold"]:
            scores["emotional_framing"] = emotional_intensity * self.disruption_rules["emotional_framing"]["boost"]
        else:
            scores["emotional_framing"] = emotional_intensity
            
        # Rule 3: Computational Personalization → Algorithmic Penetration
        cultural_alignment = self._measure_cultural_alignment(message.cultural_hooks, target_culture)
        if cultural_alignment > self.disruption_rules["computational_personalization"]["threshold"]:
            scores["personalization"] = cultural_alignment * self.disruption_rules["computational_personalization"]["boost"]
        else:
            scores["personalization"] = cultural_alignment
            
        # Rule 4: Hybrid Engagement → Diplomatic Flow Continuity
        hybrid_score = self._measure_hybrid_engagement(message.channel)
        if hybrid_score > self.disruption_rules["hybrid_engagement"]["threshold"]:
            scores["hybrid_engagement"] = hybrid_score * self.disruption_rules["hybrid_engagement"]["boost"]
        else:
            scores["hybrid_engagement"] = hybrid_score
            
        return scores
    
    def _calculate_engagement(self, message: DiplomaticMessage, 
                            rule_scores: Dict[str, float], 
                            pattern_modifier: float) -> float:
        """Calculate weighted engagement score."""
        base_score = np.mean(list(rule_scores.values()))
        actor_modifier = self._get_actor_credibility(message.actor_type)
        channel_modifier = self._get_channel_reach(message.channel)
        
        engagement = base_score * pattern_modifier * actor_modifier * channel_modifier
        return min(100.0, engagement * 100)
    
    def _calculate_narrative_control(self, message: DiplomaticMessage,
                                   target_culture: Dict[str, Any]) -> float:
        """Calculate narrative control index based on cultural penetration."""
        cultural_fit = self._measure_cultural_alignment(message.cultural_hooks, target_culture)
        emotional_power = self._measure_emotional_intensity(message.emotional_frame)
        actor_authority = self._get_actor_credibility(message.actor_type)
        
        control_index = (cultural_fit * 0.4 + emotional_power * 0.4 + actor_authority * 0.2) * 100
        return min(100.0, control_index)
    
    def _calculate_penetration(self, message: DiplomaticMessage,
                             target_culture: Dict[str, Any],
                             pattern_modifier: float) -> float:
        """Calculate cultural penetration score."""
        base_penetration = self._measure_cultural_alignment(message.cultural_hooks, target_culture)
        emotional_penetration = self._measure_emotional_intensity(message.emotional_frame)
        
        penetration = (base_penetration * 0.6 + emotional_penetration * 0.4) * pattern_modifier * 100
        return min(100.0, penetration)
    
    def _calculate_cultural_impact(self, message: DiplomaticMessage,
                                 target_culture: Dict[str, Any]) -> float:
        """Calculate cultural resilience impact."""
        taboo_violations = self._detect_taboo_violations(message, target_culture)
        myth_alignments = self._detect_myth_alignments(message, target_culture)
        
        # High taboo violations reduce cultural resilience
        # High myth alignments increase cultural impact
        impact = (myth_alignments * 0.7 - taboo_violations * 0.3) * 100
        return max(0.0, min(100.0, impact))
    
    def _measure_emotional_intensity(self, emotional_frame: str) -> float:
        """Measure emotional intensity of the frame."""
        intensity_map = {
            "joy": 0.7, "fear": 0.9, "defiance": 0.8, "sarcasm": 0.6,
            "outrage": 0.9, "pride": 0.7, "solidarity": 0.8, "neutral": 0.2
        }
        return intensity_map.get(emotional_frame.lower(), 0.5)
    
    def _measure_cultural_alignment(self, cultural_hooks: List[str],
                                  target_culture: Dict[str, Any]) -> float:
        """Measure alignment with target culture."""
        if not cultural_hooks:
            return 0.3
            
        alignment_score = 0.0
        total_hooks = len(cultural_hooks)
        
        culture_keywords = target_culture.get("keywords", [])
        culture_taboos = target_culture.get("taboos", [])
        
        for hook in cultural_hooks:
            if hook.lower() in [k.lower() for k in culture_keywords]:
                alignment_score += 0.8
            elif hook.lower() in [t.lower() for t in culture_taboos]:
                alignment_score -= 0.5
            else:
                alignment_score += 0.2
                
        return max(0.0, min(1.0, alignment_score / total_hooks))
    
    def _measure_hybrid_engagement(self, channel: ChannelType) -> float:
        """Measure hybrid engagement capability of channel."""
        hybrid_scores = {
            ChannelType.SOCIAL_MEDIA: 0.9,
            ChannelType.DIPLOMATIC_PLATFORM: 0.6,
            ChannelType.HYBRID_COMMS: 1.0
        }
        return hybrid_scores.get(channel, 0.5)
    
    def _get_actor_credibility(self, actor_type: ActorType) -> float:
        """Get credibility modifier for actor type."""
        credibility_map = {
            ActorType.STATE: 1.0,
            ActorType.MFA: 0.9,
            ActorType.IO: 0.8,
            ActorType.NGO: 0.6,
            ActorType.DIASPORA: 0.7,
            ActorType.TECH_FIRM: 0.5
        }
        return credibility_map.get(actor_type, 0.5)
    
    def _get_channel_reach(self, channel: ChannelType) -> float:
        """Get reach modifier for channel type."""
        reach_map = {
            ChannelType.SOCIAL_MEDIA: 1.2,
            ChannelType.DIPLOMATIC_PLATFORM: 0.6,
            ChannelType.HYBRID_COMMS: 1.0
        }
        return reach_map.get(channel, 0.8)
    
    def _detect_taboo_violations(self, message: DiplomaticMessage,
                                target_culture: Dict[str, Any]) -> float:
        """Detect potential taboo violations in message."""
        taboos = target_culture.get("taboos", [])
        violations = 0
        
        content_words = message.content.lower().split()
        cultural_words = [hook.lower() for hook in message.cultural_hooks]
        
        for taboo in taboos:
            if taboo.lower() in content_words or taboo.lower() in cultural_words:
                violations += 1
                
        return min(1.0, violations / max(1, len(taboos)))
    
    def _detect_myth_alignments(self, message: DiplomaticMessage,
                              target_culture: Dict[str, Any]) -> float:
        """Detect alignment with cultural myths and narratives."""
        myths = target_culture.get("myths", [])
        alignments = 0
        
        content_words = message.content.lower().split()
        cultural_words = [hook.lower() for hook in message.cultural_hooks]
        
        for myth in myths:
            if myth.lower() in content_words or myth.lower() in cultural_words:
                alignments += 1
                
        return min(1.0, alignments / max(1, len(myths)))
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train disruption pattern recognition."""
        for epoch in range(epochs):
            for data_point in training_data:
                message = data_point["message"]
                pattern = data_point["pattern"]
                target_culture = data_point["target_culture"]
                expected_outcome = data_point["outcome"]
                
                predicted_trajectory = self.analyze(message, pattern, target_culture)
                
                # Update weights based on prediction accuracy
                self._update_rule_weights(predicted_trajectory, expected_outcome)
    
    def _update_rule_weights(self, predicted: DisruptionTrajectory, expected: Dict):
        """Update disruption rule weights based on prediction accuracy."""
        # Simplified weight update logic
        engagement_error = abs(predicted.engagement_score - expected.get("engagement_score", 50))
        if engagement_error > 20:
            # Adjust rule thresholds
            for rule in self.disruption_rules:
                if engagement_error > 30:
                    self.disruption_rules[rule]["threshold"] *= 0.95
                else:
                    self.disruption_rules[rule]["threshold"] *= 1.05
    
    def export(self) -> Dict:
        """Export disruption analysis results."""
        return {
            "disruption_logs": self.disruption_logs,
            "rule_configuration": self.disruption_rules,
            "pattern_multipliers": {k.value: v for k, v in self.pattern_multipliers.items()},
            "total_analyses": len(self.disruption_logs)
        }
    
    def reset(self):
        """Reset disruption logs and restore default configurations."""
        self.disruption_logs.clear()
        self.__init__()


class CrisisModulationSystem(PsychModel):
    """
    Diplomatic Crisis Modulation System (DCMS)
    Advanced escalation/de-escalation modeling for geopolitical crises.
    """
    
    def __init__(self):
        super().__init__()
        self.crisis_triggers = {
            "cyberattack": {"base_escalation": 0.8, "digital_factor": 1.5},
            "military_skirmish": {"base_escalation": 0.9, "digital_factor": 1.2},
            "assassination": {"base_escalation": 0.95, "digital_factor": 1.8},
            "election_interference": {"base_escalation": 0.7, "digital_factor": 2.0}
        }
        self.platform_amplification = {
            "twitter": 1.5, "telegram": 1.8, "tiktok": 2.0,
            "youtube": 1.3, "facebook": 1.2, "state_tv": 0.8
        }
        self.modulation_scenarios = []
        
    def analyze(self, crisis_trigger: str, platforms: List[str],
                state_power_profile: str, digital_penetration: float,
                cultural_taboo_map: Dict[str, Any]) -> Dict[str, float]:
        """
        Analyze crisis modulation scenario and predict escalation risks.
        """
        # Base escalation from trigger type
        base_escalation = self.crisis_triggers.get(crisis_trigger, {}).get("base_escalation", 0.5)
        digital_factor = self.crisis_triggers.get(crisis_trigger, {}).get("digital_factor", 1.0)
        
        # Platform amplification effects
        platform_effect = np.mean([self.platform_amplification.get(p, 1.0) for p in platforms])
        
        # State power modulation
        power_modifier = self._get_power_modifier(state_power_profile)
        
        # Digital penetration impact
        digital_impact = digital_penetration * digital_factor
        
        # Cultural sensitivity factor
        cultural_sensitivity = self._calculate_cultural_sensitivity(cultural_taboo_map)
        
        # Calculate final escalation risk
        escalation_risk = (base_escalation * platform_effect * power_modifier * 
                          digital_impact * cultural_sensitivity)
        escalation_risk = min(1.0, escalation_risk)
        
        # Generate scenario
        scenario = {
            "escalation_risk_tier": self._categorize_risk(escalation_risk),
            "escalation_probability": escalation_risk,
            "counter_narrative_index": 1.0 - escalation_risk,
            "platform_amplification": platform_effect,
            "cultural_volatility": cultural_sensitivity,
            "digital_amplification": digital_impact,
            "recommended_response": self._recommend_response(escalation_risk)
        }
        
        self.modulation_scenarios.append({
            "crisis_trigger": crisis_trigger,
            "scenario": scenario,
            "timestamp": self._get_timestamp()
        })
        
        return scenario
    
    def _get_power_modifier(self, state_power_profile: str) -> float:
        """Get modifier based on state power profile."""
        power_modifiers = {
            "hegemon": 1.3,
            "rising_power": 1.1,
            "middle_power": 1.0,
            "fragile_state": 0.7
        }
        return power_modifiers.get(state_power_profile, 1.0)
    
    def _calculate_cultural_sensitivity(self, cultural_taboo_map: Dict[str, Any]) -> float:
        """Calculate cultural sensitivity factor."""
        taboo_count = len(cultural_taboo_map.get("taboos", []))
        myth_count = len(cultural_taboo_map.get("myths", []))
        
        # More taboos = higher sensitivity
        # More myths = higher narrative resilience
        sensitivity = min(1.0, (taboo_count * 0.1) + 0.3)
        resilience = min(1.0, (myth_count * 0.05) + 0.2)
        
        return sensitivity * (1.0 - resilience * 0.5)
    
    def _categorize_risk(self, escalation_risk: float) -> str:
        """Categorize escalation risk into tiers."""
        if escalation_risk < 0.3:
            return "LOW"
        elif escalation_risk < 0.6:
            return "MEDIUM"
        elif escalation_risk < 0.8:
            return "HIGH"
        else:
            return "CRITICAL"
    
    def _recommend_response(self, escalation_risk: float) -> str:
        """Recommend diplomatic response strategy."""
        if escalation_risk < 0.3:
            return "Standard diplomatic channels, monitor social media"
        elif escalation_risk < 0.6:
            return "Enhanced diplomatic engagement, counter-narrative deployment"
        elif escalation_risk < 0.8:
            return "High-level diplomatic intervention, coordinated counter-messaging"
        else:
            return "Crisis management protocols, full spectrum diplomatic response"
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train crisis modulation prediction model."""
        for epoch in range(epochs):
            for scenario in training_data:
                predicted = self.analyze(
                    scenario["crisis_trigger"],
                    scenario["platforms"], 
                    scenario["state_power"],
                    scenario["digital_penetration"],
                    scenario["cultural_map"]
                )
                
                # Update crisis trigger weights based on accuracy
                expected_escalation = scenario.get("actual_escalation", 0.5)
                prediction_error = abs(predicted["escalation_probability"] - expected_escalation)
                
                if prediction_error > 0.2:
                    # Adjust trigger base escalation
                    trigger = scenario["crisis_trigger"]
                    if trigger in self.crisis_triggers:
                        self.crisis_triggers[trigger]["base_escalation"] *= 0.95
    
    def export(self) -> Dict:
        """Export crisis modulation analysis."""
        return {
            "modulation_scenarios": self.modulation_scenarios,
            "crisis_triggers": self.crisis_triggers,
            "platform_amplification": self.platform_amplification,
            "total_scenarios": len(self.modulation_scenarios)
        }
    
    def reset(self):
        """Reset analysis logs."""
        self.modulation_scenarios.clear()
        self.__init__()
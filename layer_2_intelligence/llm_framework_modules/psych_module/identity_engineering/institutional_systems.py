# Institutional Identity Engineering and Political Narrative Systems
"""
GPSE - Gamified Politics Simulation Engine
IIFG - Institutional Identity Feedback Grid
CNG - Cultural Narrative Generator
Advanced systems for modeling institutional identity construction and political narrative generation.
"""

from ..core.base_model import PsychModel
from typing import Dict, List, Tuple, Optional, Any
import numpy as np
from dataclasses import dataclass
from enum import Enum


class AvatarType(Enum):
    PROGRESSIVE_WARRIOR = "progressive_warrior"
    CONSERVATIVE_PATRIOT = "conservative_patriot"
    CENTRIST_PRAGMATIST = "centrist_pragmatist"
    LIBERTARIAN_REBEL = "libertarian_rebel"


class ChallengeType(Enum):
    DUNK = "dunk"
    RATIO = "ratio"
    DEBUNK = "debunk"
    TROLL = "troll"


@dataclass
class IdentityArchetype:
    name: str
    demographics: Dict[str, Any]
    media_habits: List[str]
    emotion_profile: Dict[str, float]
    targeting_score: float


@dataclass
class NarrativeTemplate:
    threat_type: str
    hero_frame: str
    moral_payoff: str
    emotional_valence: float
    identity_alignment: Dict[str, float]


class GamifiedPoliticsSimulationEngine(PsychModel):
    """
    GPSE - Gamified Politics Simulation Engine
    Models politics as identity-based performance through game mechanics.
    
    Game Loop:
    1. Select avatar (Progressive Warrior / Conservative Patriot)
    2. Input emotion (trigger cue)
    3. Complete challenge: dunk, ratio, debunk, or troll
    4. Score points via likes/RTs/shares
    5. Unlock next-level badge
    
    Politics becomes identity-based performance, not civic engagement.
    """
    
    def __init__(self):
        super().__init__()
        self.avatar = None
        self.score = 0
        self.badges = []
        self.emotional_amplification_rate = 1.0
        self.social_reinforcement_factor = 0
        self.identity_signaling_strength = 0.0
        self.belief_entrenchment_score = 0
        self.challenge_history = []
        
    def select_avatar(self, avatar_type: AvatarType):
        """Select political identity avatar."""
        self.avatar = avatar_type
        
    def input_emotion(self, emotion: str, intensity: float):
        """Input emotional trigger cue."""
        amplified_intensity = intensity * self.emotional_amplification_rate
        
        self.challenge_history.append({
            "type": "emotion_input",
            "emotion": emotion,
            "intensity": amplified_intensity,
            "timestamp": self._get_timestamp()
        })
        
        return amplified_intensity
    
    def complete_challenge(self, challenge: ChallengeType, engagement_metrics: Dict[str, int]):
        """
        Complete political performance challenge.
        
        Args:
            challenge: Type of challenge (dunk, ratio, debunk, troll)
            engagement_metrics: {"likes": int, "retweets": int, "shares": int}
        """
        # Calculate score
        points = (
            engagement_metrics.get("likes", 0) * 1 +
            engagement_metrics.get("retweets", 0) * 3 +
            engagement_metrics.get("shares", 0) * 5
        )
        
        self.score += points
        self.social_reinforcement_factor += points * 0.1
        self.identity_signaling_strength = min(1.0, self.identity_signaling_strength + 0.1)
        self.belief_entrenchment_score += 1
        
        self.challenge_history.append({
            "type": "challenge",
            "challenge": challenge.value,
            "points": points,
            "engagement": engagement_metrics,
            "timestamp": self._get_timestamp()
        })
        
        # Check for badge unlocks
        self._check_badge_unlock()
        
        return points
    
    def _check_badge_unlock(self):
        """Check and unlock achievement badges."""
        if self.score > 100 and "Patriot Level 10" not in self.badges:
            self.badges.append("Patriot Level 10")
        if self.score > 500 and "Lib-Troll Slayer" not in self.badges:
            self.badges.append("Lib-Troll Slayer")
        if self.score > 1000 and "Narrative Warrior Elite" not in self.badges:
            self.badges.append("Narrative Warrior Elite")
    
    def analyze(self, game_session: Dict[str, Any]) -> Dict[str, float]:
        """Analyze gamified politics patterns."""
        return {
            "emotional_amplification_rate": self.emotional_amplification_rate,
            "social_reinforcement_factor": min(100, self.social_reinforcement_factor),
            "identity_signaling_strength": self.identity_signaling_strength,
            "belief_entrenchment_score": min(100, self.belief_entrenchment_score),
            "total_score": self.score,
            "badges_earned": len(self.badges),
            "identity_over_civic_ratio": self.identity_signaling_strength / max(0.01, 1.0)
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train gamification pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export game state and metrics."""
        return {
            "avatar": self.avatar.value if self.avatar else None,
            "score": self.score,
            "badges": self.badges,
            "metrics": self.analyze({}),
            "challenge_history": self.challenge_history
        }
    
    def reset(self):
        """Reset game state."""
        self.avatar = None
        self.score = 0
        self.badges.clear()
        self.emotional_amplification_rate = 1.0
        self.social_reinforcement_factor = 0
        self.identity_signaling_strength = 0.0
        self.belief_entrenchment_score = 0
        self.challenge_history.clear()


class InstitutionalIdentityFeedbackGrid(PsychModel):
    """
    IIFG - Institutional Identity Feedback Grid
    Models how institutions generate, reinforce, and adapt identities through content targeting.
    
    Schema: Identity Category Construction Pipeline
    1. Segmentation: Demographics + media habits → Identity archetypes
    2. Messaging Fit: Archetype + Emotion profile → Candidate messages
    3. Performance Loop: Engagement feedback → Next message optimized
    
    Implements Anticipatory Narrative Calibration (ANC) Algorithm:
    Next_Message = argmax(Mi) where Mi = match(P) × urgency(T)
    """
    
    def __init__(self):
        super().__init__()
        self.archetypes = []
        self.message_pool = []
        self.engagement_history = []
        self.institutional_influence = {}
        
    def segment_audience(self, demographics: Dict[str, Any], media_habits: List[str]) -> IdentityArchetype:
        """
        Phase 1: Segmentation
        Cluster analysis to create identity archetypes.
        """
        # Simplified archetype creation
        archetype_name = self._generate_archetype_name(demographics, media_habits)
        
        # Create emotion profile based on media habits
        emotion_profile = self._generate_emotion_profile(media_habits)
        
        archetype = IdentityArchetype(
            name=archetype_name,
            demographics=demographics,
            media_habits=media_habits,
            emotion_profile=emotion_profile,
            targeting_score=0.0
        )
        
        self.archetypes.append(archetype)
        return archetype
    
    def _generate_archetype_name(self, demographics: Dict, media_habits: List[str]) -> str:
        """Generate archetype name from demographics and media consumption."""
        # Simplified naming logic
        if "fox_news" in media_habits:
            return "Conservative Suburban"
        elif "msnbc" in media_habits:
            return "Progressive Urban"
        elif "npr" in media_habits:
            return "Educated Centrist"
        else:
            return "Generic Voter"
    
    def _generate_emotion_profile(self, media_habits: List[str]) -> Dict[str, float]:
        """Generate emotion profile from media consumption patterns."""
        profile = {
            "anger": 0.0,
            "fear": 0.0,
            "hope": 0.0,
            "pride": 0.0,
            "disgust": 0.0
        }
        
        # Simplified emotion mapping
        if "outrage_media" in media_habits:
            profile["anger"] = 0.8
            profile["disgust"] = 0.6
        if "fear_based_news" in media_habits:
            profile["fear"] = 0.9
        if "inspirational_content" in media_habits:
            profile["hope"] = 0.7
            profile["pride"] = 0.5
            
        return profile
    
    def calibrate_message(self, archetype: IdentityArchetype, message_candidates: List[str]) -> str:
        """
        Phase 2: Messaging Fit
        Tone calibration + sentiment tagging to select best message.
        """
        best_message = None
        best_score = -1.0
        
        for message in message_candidates:
            # Calculate match score based on emotion profile alignment
            score = self._calculate_message_match(message, archetype.emotion_profile)
            
            if score > best_score:
                best_score = score
                best_message = message
        
        self.message_pool.append({
            "archetype": archetype.name,
            "message": best_message,
            "score": best_score,
            "timestamp": self._get_timestamp()
        })
        
        return best_message
    
    def _calculate_message_match(self, message: str, emotion_profile: Dict[str, float]) -> float:
        """Calculate how well message matches emotion profile."""
        # Simplified matching
        score = 0.0
        message_lower = message.lower()
        
        if "threat" in message_lower or "danger" in message_lower:
            score += emotion_profile.get("fear", 0.0) * 0.3
        if "outrage" in message_lower or "betrayal" in message_lower:
            score += emotion_profile.get("anger", 0.0) * 0.3
        if "hope" in message_lower or "future" in message_lower:
            score += emotion_profile.get("hope", 0.0) * 0.2
        if "patriot" in message_lower or "hero" in message_lower:
            score += emotion_profile.get("pride", 0.0) * 0.2
            
        return score
    
    def anticipatory_narrative_calibration(
        self, 
        identity_performance_trend: float,
        time_since_last_signal: float,
        available_messages: List[str]
    ) -> str:
        """
        ANC Algorithm Implementation
        Next_Message = argmax(Mi) where Mi = match(P) × urgency(T)
        
        Args:
            identity_performance_trend (P): Recent behavior trend
            time_since_last_signal (T): Time since last rewarded signal
            available_messages: Message pool
        """
        urgency = min(1.0, time_since_last_signal / 24.0)  # Normalize to days
        
        best_message = None
        best_combined_score = -1.0
        
        for message in available_messages:
            match_score = identity_performance_trend  # Simplified
            combined_score = match_score * urgency
            
            if combined_score > best_combined_score:
                best_combined_score = combined_score
                best_message = message
        
        return best_message
    
    def identity_emotion_content_feedback(self, user_signal: Dict[str, Any]):
        """
        Identity–Emotion–Content Feedback Chain
        1. User Signal: Shares outrage meme
        2. System Adjustment: Feed prioritizes similar content
        3. Engagement: Likes, replies reinforce identity
        4. Content Engine Update: Raises weight
        5. Political Campaign Logic: Targeted messaging
        """
        self.engagement_history.append({
            "signal": user_signal,
            "timestamp": self._get_timestamp()
        })
        
        # Extract identity markers
        emotion = user_signal.get("emotion", "neutral")
        identity_tags = user_signal.get("identity_tags", [])
        
        # Update content weights (simplified)
        for tag in identity_tags:
            if tag not in self.institutional_influence:
                self.institutional_influence[tag] = 0.0
            self.institutional_influence[tag] += 0.1
        
        return {
            "emotion": emotion,
            "identity_tags": identity_tags,
            "updated_weights": self.institutional_influence.copy()
        }
    
    def calculate_metrics(self) -> Dict[str, float]:
        """Calculate IIFG-specific metrics."""
        total_messages = len(self.message_pool)
        
        # Identity Stability Index
        identity_stability = 100.0 if self.engagement_history else 0.0
        
        # Targeting Response Efficiency
        targeting_efficiency = sum(m["score"] for m in self.message_pool) / max(total_messages, 1)
        
        # Feedback Loop Momentum
        feedback_momentum = min(10.0, len(self.engagement_history) * 0.5)
        
        # Narrative Stickiness
        narrative_stickiness = min(100.0, len(set(m["archetype"] for m in self.message_pool)) * 10)
        
        # Institutional Identity Imprint
        institutional_imprint = sum(self.institutional_influence.values()) / max(len(self.institutional_influence), 1)
        
        return {
            "identity_stability_index": identity_stability,
            "targeting_response_efficiency": targeting_efficiency,
            "feedback_loop_momentum": feedback_momentum,
            "narrative_stickiness_score": narrative_stickiness,
            "institutional_identity_imprint": min(1.0, institutional_imprint)
        }
    
    def analyze(self, institution_data: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive institutional identity analysis."""
        metrics = self.calculate_metrics()
        
        return {
            "archetypes_created": len(self.archetypes),
            "messages_calibrated": len(self.message_pool),
            "engagement_cycles": len(self.engagement_history),
            "institutional_influence_map": self.institutional_influence,
            **metrics
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train identity feedback patterns."""
        pass
    
    def export(self) -> Dict:
        """Export institutional identity grid."""
        return {
            "archetypes": [
                {
                    "name": a.name,
                    "demographics": a.demographics,
                    "media_habits": a.media_habits,
                    "emotion_profile": a.emotion_profile
                }
                for a in self.archetypes
            ],
            "message_pool": self.message_pool,
            "engagement_history": self.engagement_history,
            "institutional_influence": self.institutional_influence,
            "metrics": self.calculate_metrics()
        }
    
    def reset(self):
        """Reset all tracking."""
        self.archetypes.clear()
        self.message_pool.clear()
        self.engagement_history.clear()
        self.institutional_influence.clear()


class CulturalNarrativeGenerator(PsychModel):
    """
    CNG - Cultural Narrative Generator
    Builds predictable narrative templates to manufacture culture-aligned belief systems.
    
    Narrative Matrix by Axis:
    - Axis 1: Threat Type (invasion, erosion, corruption, betrayal, chaos, confusion)
    - Axis 2: Hero Frame (patriot, prophet, rebel, insider-turned-whistleblower, truth seeker)
    - Axis 3: Moral Payoff (safety, purity, restoration, cleansing, vindication, order, stability, knowledge)
    
    Supports institutional input types: Church, Party, News outlet, Social movement
    """
    
    def __init__(self):
        super().__init__()
        self.narrative_templates = []
        self.institutional_multipliers = {
            "church": 1.0,
            "party": 1.0,
            "news_outlet": 1.0,
            "social_movement": 1.0
        }
        self.generated_narratives = []
        
    def set_institutional_multiplier(self, institution_type: str, multiplier: float):
        """Set influence multiplier for institution type (e.g., Fox News = +0.8 Right Identity)."""
        if institution_type in self.institutional_multipliers:
            self.institutional_multipliers[institution_type] = multiplier
    
    def create_narrative_template(
        self,
        threat_type: str,
        hero_frame: str,
        moral_payoff: str,
        emotional_valence: float = 0.5
    ) -> NarrativeTemplate:
        """Create a narrative template from threat/hero/payoff axes."""
        template = NarrativeTemplate(
            threat_type=threat_type,
            hero_frame=hero_frame,
            moral_payoff=moral_payoff,
            emotional_valence=emotional_valence,
            identity_alignment={}
        )
        
        # Calculate identity alignment scores
        template.identity_alignment = self._calculate_identity_alignment(template)
        
        self.narrative_templates.append(template)
        return template
    
    def _calculate_identity_alignment(self, template: NarrativeTemplate) -> Dict[str, float]:
        """Calculate which identities align with this narrative template."""
        alignment = {
            "conservative": 0.0,
            "progressive": 0.0,
            "libertarian": 0.0,
            "authoritarian": 0.0
        }
        
        # Threat type alignments
        if template.threat_type in ["invasion", "erosion"]:
            alignment["conservative"] += 0.8
            alignment["authoritarian"] += 0.6
        elif template.threat_type in ["corruption", "betrayal"]:
            alignment["progressive"] += 0.7
            alignment["libertarian"] += 0.6
        
        # Hero frame alignments
        if template.hero_frame in ["patriot", "prophet"]:
            alignment["conservative"] += 0.7
        elif template.hero_frame in ["rebel", "truth seeker"]:
            alignment["libertarian"] += 0.8
            alignment["progressive"] += 0.5
        
        # Moral payoff alignments
        if template.moral_payoff in ["safety", "purity", "restoration"]:
            alignment["conservative"] += 0.9
        elif template.moral_payoff in ["order", "stability"]:
            alignment["authoritarian"] += 0.8
        elif template.moral_payoff in ["vindication", "knowledge"]:
            alignment["progressive"] += 0.6
        
        # Normalize to 0-1 range
        max_score = max(alignment.values()) if alignment.values() else 1.0
        return {k: v/max_score for k, v in alignment.items()}
    
    def generate_narrative(
        self,
        institution_type: str,
        target_identity: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate culture-aligned narrative for specific institution and target.
        
        Args:
            institution_type: church, party, news_outlet, social_movement
            target_identity: conservative, progressive, libertarian, etc.
            context: Additional context for narrative generation
        """
        # Find best matching template
        best_template = None
        best_score = -1.0
        
        for template in self.narrative_templates:
            score = template.identity_alignment.get(target_identity, 0.0)
            score *= self.institutional_multipliers.get(institution_type, 1.0)
            
            if score > best_score:
                best_score = score
                best_template = template
        
        if not best_template:
            # Create default template
            best_template = self.create_narrative_template(
                threat_type="chaos",
                hero_frame="truth seeker",
                moral_payoff="stability"
            )
        
        narrative = {
            "template": best_template,
            "institution": institution_type,
            "target_identity": target_identity,
            "alignment_score": best_score,
            "narrative_text": self._generate_narrative_text(best_template, context),
            "timestamp": self._get_timestamp()
        }
        
        self.generated_narratives.append(narrative)
        return narrative
    
    def _generate_narrative_text(self, template: NarrativeTemplate, context: Dict[str, Any]) -> str:
        """Generate actual narrative text from template."""
        text = f"There is a {template.threat_type} threatening our way of life. "
        text += f"We need a {template.hero_frame} to lead us. "
        text += f"Together we will achieve {template.moral_payoff}."
        
        return text
    
    def simulate_with_control_points(
        self,
        actors: List[Dict[str, Any]],
        identity_fatigue_threshold: int = 10
    ) -> Dict[str, Any]:
        """
        Simulate narrative propagation with control points:
        - Institutional influence multipliers
        - Belief stickiness delays
        - Identity fatigue cycles
        """
        simulation_results = {
            "actors": [],
            "fatigue_triggered": 0,
            "belief_shifts": 0
        }
        
        for actor in actors:
            exposure_count = actor.get("exposure_count", 0)
            
            # Check identity fatigue
            if exposure_count >= identity_fatigue_threshold:
                simulation_results["fatigue_triggered"] += 1
                actor["fatigued"] = True
            else:
                actor["fatigued"] = False
            
            # Simulate belief shift based on narrative alignment
            if not actor.get("fatigued", False):
                identity = actor.get("identity", "neutral")
                # Generate narrative for this actor
                narrative = self.generate_narrative(
                    institution_type=actor.get("institution", "news_outlet"),
                    target_identity=identity,
                    context={}
                )
                
                if narrative["alignment_score"] > 0.6:
                    simulation_results["belief_shifts"] += 1
            
            simulation_results["actors"].append(actor)
        
        return simulation_results
    
    def analyze(self, narrative_campaign: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze narrative generation patterns."""
        return {
            "total_templates": len(self.narrative_templates),
            "generated_narratives": len(self.generated_narratives),
            "institutional_multipliers": self.institutional_multipliers,
            "average_alignment_score": np.mean([
                n["alignment_score"] for n in self.generated_narratives
            ]) if self.generated_narratives else 0.0,
            "identity_distribution": self._calculate_identity_distribution()
        }
    
    def _calculate_identity_distribution(self) -> Dict[str, int]:
        """Calculate distribution of narratives across identities."""
        distribution = {}
        for narrative in self.generated_narratives:
            identity = narrative["target_identity"]
            distribution[identity] = distribution.get(identity, 0) + 1
        return distribution
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train narrative generation patterns."""
        pass
    
    def export(self) -> Dict:
        """Export narrative generator state."""
        return {
            "narrative_templates": [
                {
                    "threat_type": t.threat_type,
                    "hero_frame": t.hero_frame,
                    "moral_payoff": t.moral_payoff,
                    "emotional_valence": t.emotional_valence,
                    "identity_alignment": t.identity_alignment
                }
                for t in self.narrative_templates
            ],
            "institutional_multipliers": self.institutional_multipliers,
            "generated_narratives": self.generated_narratives
        }
    
    def reset(self):
        """Reset narrative generator."""
        self.narrative_templates.clear()
        self.generated_narratives.clear()
        for key in self.institutional_multipliers:
            self.institutional_multipliers[key] = 1.0

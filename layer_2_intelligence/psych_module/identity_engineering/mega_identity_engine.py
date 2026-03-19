# Mega-Identity Construction and Narrative Immunity Systems
"""
Advanced identity engineering, belief entrenchment, and narrative immunity systems.
Implements Mega-Identity Construction Engine (MICE), Narrative Immunity Reversal Engine (NIRE),
Emotional Belief Entrenchment System (EBES), and Epistemic Framework of Motivated Reasoning (EFMR).
"""

from ..core.base_model import PsychModel
from typing import Dict, List, Tuple, Optional, Any, Union
import numpy as np
from dataclasses import dataclass
from enum import Enum


class IdentityLayer(Enum):
    PERSONAL = "personal"
    CULTURAL = "cultural"
    POLITICAL = "political"
    ECONOMIC = "economic"
    RELIGIOUS = "religious"


class MediaType(Enum):
    CABLE_NEWS = "cable_news"
    TALK_RADIO = "talk_radio"
    SOCIAL_MEDIA = "social_media"
    LONGFORM_PRINT = "longform_print"


class EpistemicNeed(Enum):
    COMPREHENSION = "comprehension"
    CONTROL = "control"
    COMMUNITY = "community"


@dataclass
class MegaIdentityProfile:
    identity_layers: Dict[IdentityLayer, float]
    media_reinforcement_score: float
    social_reward_value: float
    cognitive_load_to_contradict: float
    anchoring_resistance: float
    mega_identity_index: float


@dataclass
class BeliefRecalibrationReport:
    humility_score: float
    vulnerability_score: float
    ingroup_status: float
    correction_accuracy: float
    recalibration_score: float
    identity_lock_loosening: float
    belief_flexibility_index: float


@dataclass
class EmotionalEntrenchment:
    emotional_intensity: float
    reward_count: int
    identity_alignment: float
    entrenchment_score: float
    performance_cycles: int


class MegaIdentityConstructionEngine(PsychModel):
    """
    Mega-Identity Construction Engine (MICE)
    Simulates fusion of multiple identity strands into hardened partisan mega-identity.
    """
    
    def __init__(self):
        super().__init__()
        self.identity_weights = {
            IdentityLayer.PERSONAL: 0.2,
            IdentityLayer.CULTURAL: 0.25,
            IdentityLayer.POLITICAL: 0.3,
            IdentityLayer.ECONOMIC: 0.15,
            IdentityLayer.RELIGIOUS: 0.1
        }
        self.media_influence = {
            MediaType.CABLE_NEWS: {"cognitive_load": 0.3, "identity_trigger": 0.9, "polarization": 0.95},
            MediaType.TALK_RADIO: {"cognitive_load": 0.2, "identity_trigger": 0.9, "polarization": 0.85},
            MediaType.SOCIAL_MEDIA: {"cognitive_load": 0.1, "identity_trigger": 0.75, "polarization": 0.85},
            MediaType.LONGFORM_PRINT: {"cognitive_load": 0.8, "identity_trigger": 0.3, "polarization": 0.4}
        }
        self.mega_identities = []
        
    def analyze(self, identity_fragments: Dict[IdentityLayer, float],
                partisan_narrative: str, media_exposure: Dict[MediaType, float],
                social_validation: float) -> MegaIdentityProfile:
        """
        Construct mega-identity from fragmented identity components.
        """
        # Calculate media reinforcement score
        media_reinforcement = self._calculate_media_reinforcement(media_exposure)
        
        # Calculate social reward value
        social_reward = self._calculate_social_reward(social_validation, identity_fragments)
        
        # Calculate cognitive load to contradict
        cognitive_load = self._calculate_cognitive_load(identity_fragments, media_exposure)
        
        # Calculate Identity Anchoring Resistance Model (IARM)
        anchoring_resistance = self._calculate_anchoring_resistance(
            media_reinforcement, social_reward, cognitive_load
        )
        
        # Calculate overall mega-identity index
        mega_identity_index = self._calculate_mega_identity_index(
            identity_fragments, media_reinforcement, anchoring_resistance
        )
        
        profile = MegaIdentityProfile(
            identity_layers=identity_fragments,
            media_reinforcement_score=media_reinforcement,
            social_reward_value=social_reward,
            cognitive_load_to_contradict=cognitive_load,
            anchoring_resistance=anchoring_resistance,
            mega_identity_index=mega_identity_index
        )
        
        self.mega_identities.append({
            "profile": profile,
            "partisan_narrative": partisan_narrative,
            "timestamp": self._get_timestamp()
        })
        
        return profile
    
    def _calculate_media_reinforcement(self, media_exposure: Dict[MediaType, float]) -> float:
        """Calculate media reinforcement score based on exposure patterns."""
        reinforcement = 0.0
        total_exposure = sum(media_exposure.values())
        
        if total_exposure == 0:
            return 0.3  # Default low reinforcement
        
        for media_type, exposure_hours in media_exposure.items():
            media_props = self.media_influence[media_type]
            # Lower cognitive load and higher identity trigger = stronger reinforcement
            reinforcement_factor = (1.0 - media_props["cognitive_load"]) * media_props["identity_trigger"]
            reinforcement += (exposure_hours / total_exposure) * reinforcement_factor
        
        return min(1.0, reinforcement)
    
    def _calculate_social_reward(self, validation_score: float, 
                                identity_fragments: Dict[IdentityLayer, float]) -> float:
        """Calculate social reward value from validation and identity strength."""
        # Stronger identities amplify social reward impact
        avg_identity_strength = np.mean(list(identity_fragments.values()))
        social_reward = validation_score * (1.0 + avg_identity_strength) * 5.0  # Scale to 0-10
        return min(10.0, social_reward)
    
    def _calculate_cognitive_load(self, identity_fragments: Dict[IdentityLayer, float],
                                 media_exposure: Dict[MediaType, float]) -> float:
        """Calculate cognitive load required to contradict established identity."""
        # Strong identities increase cognitive load
        identity_load = np.mean(list(identity_fragments.values())) * 5.0
        
        # Low cognitive load media reduces resistance to contradiction
        total_exposure = sum(media_exposure.values())
        if total_exposure > 0:
            avg_media_load = sum(
                (exposure / total_exposure) * self.media_influence[media_type]["cognitive_load"]
                for media_type, exposure in media_exposure.items()
            )
            # Inverse: low media cognitive load = high contradiction difficulty
            media_load_factor = (1.0 - avg_media_load) * 5.0
        else:
            media_load_factor = 2.5
        
        total_load = identity_load + media_load_factor
        return min(10.0, total_load)
    
    def _calculate_anchoring_resistance(self, media_reinforcement: float,
                                      social_reward: float, cognitive_load: float) -> float:
        """
        Calculate Identity Anchoring Resistance Model (IARM):
        A = (M × S) / C
        High M and S, low C → near-impossible belief reversal
        """
        if cognitive_load < 0.5:
            cognitive_load = 0.5  # Prevent division issues
        
        anchoring = (media_reinforcement * social_reward) / cognitive_load
        return min(10.0, anchoring)
    
    def _calculate_mega_identity_index(self, identity_fragments: Dict[IdentityLayer, float],
                                     media_reinforcement: float, anchoring_resistance: float) -> float:
        """
        Calculate overall mega-identity fusion index (0-1).
        Higher values indicate stronger fused identity-politics worldview.
        """
        # Weight identity fragments
        weighted_identity = sum(
            strength * self.identity_weights[layer]
            for layer, strength in identity_fragments.items()
        )
        
        # Combine with media and anchoring effects
        mega_index = (weighted_identity * 0.4 + 
                     media_reinforcement * 0.3 + 
                     (anchoring_resistance / 10.0) * 0.3)
        
        return min(1.0, mega_index)
    
    def simulate_echo_chamber(self, profile: MegaIdentityProfile,
                            external_stimulus: str, time_steps: int = 30) -> List[Dict[str, float]]:
        """Simulate echo chamber reinforcement over time."""
        simulation = []
        
        current_index = profile.mega_identity_index
        current_resistance = profile.anchoring_resistance
        
        for step in range(time_steps):
            # Echo chamber strengthens identity over time
            reinforcement_boost = profile.media_reinforcement_score * 0.01
            social_boost = (profile.social_reward_value / 10.0) * 0.01
            
            current_index = min(1.0, current_index + reinforcement_boost + social_boost)
            current_resistance = min(10.0, current_resistance + reinforcement_boost * 10)
            
            # Random event: counter-narrative exposure
            if np.random.random() < 0.05:  # 5% chance
                # Resistance to counter-narrative
                counter_effect = -0.02 * (1.0 - current_resistance / 10.0)
                current_index = max(0.0, current_index + counter_effect)
            
            simulation.append({
                "day": step + 1,
                "mega_identity_index": current_index,
                "anchoring_resistance": current_resistance,
                "belief_reversal_difficulty": current_resistance / 10.0
            })
        
        return simulation
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train mega-identity formation prediction."""
        for epoch in range(epochs):
            for case in training_data:
                identity_fragments = case["identity_fragments"]
                narrative = case["partisan_narrative"]
                media_exposure = case["media_exposure"]
                social_validation = case["social_validation"]
                
                predicted = self.analyze(identity_fragments, narrative, media_exposure, social_validation)
                
                # Update weights based on actual outcomes
                if "actual_mega_identity_index" in case:
                    actual_index = case["actual_mega_identity_index"]
                    error = abs(predicted.mega_identity_index - actual_index)
                    
                    if error > 0.2:
                        self._adjust_identity_weights(error)
    
    def _adjust_identity_weights(self, error: float):
        """Adjust identity layer weights based on prediction error."""
        adjustment = 0.95 if error > 0.3 else 1.05
        
        for layer in self.identity_weights:
            self.identity_weights[layer] *= adjustment
        
        # Normalize weights
        total = sum(self.identity_weights.values())
        for layer in self.identity_weights:
            self.identity_weights[layer] /= total
    
    def export(self) -> Dict:
        """Export mega-identity analysis results."""
        return {
            "mega_identities": self.mega_identities,
            "identity_weights": {k.value: v for k, v in self.identity_weights.items()},
            "media_influence": {k.value: v for k, v in self.media_influence.items()},
            "total_analyses": len(self.mega_identities)
        }
    
    def reset(self):
        """Reset analysis logs."""
        self.mega_identities.clear()
        self.__init__()


class NarrativeImmunityReversalEngine(PsychModel):
    """
    Narrative Immunity Reversal Engine (NIRE)
    Identifies, weakens, and reverses misinformation immunity formed through identity-binding.
    """
    
    def __init__(self):
        super().__init__()
        self.correction_strategies = {
            "empathic_disagreement": {"effectiveness": 0.7, "identity_risk": 0.2},
            "ingroup_ambassador": {"effectiveness": 0.85, "identity_risk": 0.1},
            "shared_values_translation": {"effectiveness": 0.75, "identity_risk": 0.3},
            "multi_source_consensus": {"effectiveness": 0.6, "identity_risk": 0.4}
        }
        self.recalibration_sessions = []
        
    def analyze(self, target_identity: Dict[str, float], misinformation: str,
                correction_approach: str, messenger_attributes: Dict[str, float]) -> BeliefRecalibrationReport:
        """
        Calculate belief recalibration potential using Disruption Through Humility (DTH) algorithm.
        BRS = (H + V + S) × C
        """
        # Extract messenger attributes
        humility = messenger_attributes.get("humility", 0.5)
        vulnerability = messenger_attributes.get("vulnerability", 0.5)
        ingroup_status = messenger_attributes.get("ingroup_status", 0.5)
        correction_accuracy = messenger_attributes.get("accuracy", 0.8)
        
        # Calculate Belief Recalibration Score (BRS)
        recalibration_score = (humility + vulnerability + ingroup_status) * correction_accuracy
        
        # Calculate identity lock loosening potential
        strategy_effectiveness = self.correction_strategies.get(
            correction_approach, {"effectiveness": 0.5, "identity_risk": 0.5}
        )["effectiveness"]
        
        identity_lock_loosening = recalibration_score * strategy_effectiveness
        
        # Calculate belief flexibility index
        identity_strength = np.mean(list(target_identity.values()))
        belief_flexibility = 1.0 - (identity_strength * (1.0 - identity_lock_loosening))
        
        report = BeliefRecalibrationReport(
            humility_score=humility,
            vulnerability_score=vulnerability,
            ingroup_status=ingroup_status,
            correction_accuracy=correction_accuracy,
            recalibration_score=recalibration_score,
            identity_lock_loosening=identity_lock_loosening,
            belief_flexibility_index=belief_flexibility
        )
        
        self.recalibration_sessions.append({
            "misinformation": misinformation,
            "approach": correction_approach,
            "report": report,
            "timestamp": self._get_timestamp()
        })
        
        return report
    
    def generate_correction_workflow(self, target_identity: Dict[str, Any],
                                   misinformation: str) -> List[str]:
        """
        Generate Identity-Affirming Misinformation Correction workflow.
        """
        workflow = [
            f"1. IDENTIFY CORE IDENTITY: {target_identity.get('core_identity', 'unknown')}",
            f"2. REFRAME THROUGH SHARED VALUES: {target_identity.get('shared_values', 'community, family')}",
            "3. ACKNOWLEDGE EMOTION: 'I understand why this matters deeply to you...'",
            f"4. INTRODUCE INCONSISTENCY: Gently present factual correction for: '{misinformation}'",
            "5. USE IN-GROUP NARRATOR: Find messenger with high in-group status",
            "6. VALIDATE IDENTITY: 'Your concern for [value] is valid regardless of this fact'"
        ]
        
        return workflow
    
    def calculate_disruption_effectiveness(self, emotional_approach: bool,
                                         storytelling: bool, curiosity_trigger: bool,
                                         analogies: bool, fact_bombardment: bool,
                                         authority_based: bool, superiority_tone: bool) -> float:
        """
        Calculate effectiveness of disruption approach.
        Emotion first, then logic. Avoid fact bombardment, authority, superiority.
        """
        effectiveness = 0.5  # Base
        
        # Positive factors
        if emotional_approach:
            effectiveness += 0.2
        if storytelling:
            effectiveness += 0.15
        if curiosity_trigger:
            effectiveness += 0.1
        if analogies:
            effectiveness += 0.1
        
        # Negative factors
        if fact_bombardment:
            effectiveness -= 0.3
        if authority_based:
            effectiveness -= 0.2
        if superiority_tone:
            effectiveness -= 0.25
        
        return max(0.0, min(1.0, effectiveness))
    
    def simulate_depolarization(self, agent_a_identity: Dict[str, float],
                              agent_b_identity: Dict[str, float],
                              shared_hardship: bool, bridge_narrative: str,
                              time_steps: int = 30) -> List[Dict[str, float]]:
        """Simulate Depolarization Simulation Module (DSM)."""
        simulation = []
        
        # Initial belief flexibility
        a_flexibility = 1.0 - np.mean(list(agent_a_identity.values()))
        b_flexibility = 1.0 - np.mean(list(agent_b_identity.values()))
        
        for step in range(time_steps):
            # Shared hardship increases empathy
            if shared_hardship:
                empathy_boost = 0.02
                a_flexibility = min(1.0, a_flexibility + empathy_boost)
                b_flexibility = min(1.0, b_flexibility + empathy_boost)
            
            # Bridge narrative reduces polarization
            if bridge_narrative:
                narrative_effect = 0.015
                a_flexibility = min(1.0, a_flexibility + narrative_effect)
                b_flexibility = min(1.0, b_flexibility + narrative_effect)
            
            # Calculate shared reality restoration
            shared_reality = (a_flexibility + b_flexibility) / 2.0 * 100
            
            simulation.append({
                "day": step + 1,
                "agent_a_flexibility": a_flexibility,
                "agent_b_flexibility": b_flexibility,
                "shared_reality_percent": shared_reality,
                "polarization_level": 100 - shared_reality
            })
        
        return simulation
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train recalibration prediction model."""
        for epoch in range(epochs):
            for case in training_data:
                target_identity = case["target_identity"]
                misinformation = case["misinformation"]
                approach = case["correction_approach"]
                messenger = case["messenger_attributes"]
                
                predicted = self.analyze(target_identity, misinformation, approach, messenger)
                
                if "actual_recalibration" in case:
                    actual = case["actual_recalibration"]
                    error = abs(predicted.recalibration_score - actual)
                    
                    if error > 0.2:
                        self._adjust_correction_strategies(approach, error, actual < predicted.recalibration_score)
    
    def _adjust_correction_strategies(self, approach: str, error: float, was_overestimate: bool):
        """Adjust correction strategy effectiveness based on outcomes."""
        if approach in self.correction_strategies:
            adjustment = 0.95 if was_overestimate else 1.05
            self.correction_strategies[approach]["effectiveness"] *= adjustment
            self.correction_strategies[approach]["effectiveness"] = max(0.1, min(0.95,
                self.correction_strategies[approach]["effectiveness"]))
    
    def export(self) -> Dict:
        """Export recalibration analysis."""
        return {
            "recalibration_sessions": self.recalibration_sessions,
            "correction_strategies": self.correction_strategies,
            "total_sessions": len(self.recalibration_sessions)
        }
    
    def reset(self):
        """Reset session logs."""
        self.recalibration_sessions.clear()
        self.__init__()


class EmotionalBeliefEntrenchmentSystem(PsychModel):
    """
    Emotional Belief Entrenchment System (EBES)
    Models how emotionally charged content strengthens belief via performative validation.
    """
    
    def __init__(self):
        super().__init__()
        self.performance_modes = {
            "political_apparel": {"emotion": "pride/fear", "social_outcome": 0.8},
            "virtue_signaling": {"emotion": "righteousness", "social_outcome": 0.7},
            "elite_mocking": {"emotion": "resentment", "social_outcome": 0.6}
        }
        self.entrenchment_records = []
        
    def analyze(self, political_identity: str, emotional_stimulus: str,
                public_expression: str, social_rewards: int,
                identity_alignment: float) -> EmotionalEntrenchment:
        """
        Calculate Belief Entrenchment Score (BES):
        BES = E × √R × I
        """
        # Map emotional stimulus to intensity
        emotion_intensity_map = {
            "pride": 7.0, "fear": 9.0, "anger": 8.5, "joy": 6.0,
            "righteousness": 7.5, "resentment": 8.0, "disgust": 7.0
        }
        
        emotional_intensity = emotion_intensity_map.get(emotional_stimulus.lower(), 5.0)
        
        # Calculate entrenchment score
        entrenchment_score = emotional_intensity * np.sqrt(social_rewards) * identity_alignment
        
        # Track performance cycles
        performance_cycles = len([r for r in self.entrenchment_records 
                                if r["identity"] == political_identity])
        
        entrenchment = EmotionalEntrenchment(
            emotional_intensity=emotional_intensity,
            reward_count=social_rewards,
            identity_alignment=identity_alignment,
            entrenchment_score=entrenchment_score,
            performance_cycles=performance_cycles + 1
        )
        
        self.entrenchment_records.append({
            "identity": political_identity,
            "expression": public_expression,
            "entrenchment": entrenchment,
            "timestamp": self._get_timestamp()
        })
        
        return entrenchment
    
    def simulate_belief_performance_loop(self, identity: str, initial_emotion: float,
                                       initial_rewards: int, time_steps: int = 30) -> List[Dict[str, float]]:
        """Simulate emotional feedback loop in belief performance."""
        simulation = []
        
        current_emotion = initial_emotion
        current_rewards = initial_rewards
        current_entrenchment = 0.0
        
        for step in range(time_steps):
            # Performance increases emotion and rewards over time (Skinner box dynamics)
            performance_boost = 0.1
            current_emotion = min(10.0, current_emotion + performance_boost)
            current_rewards = int(current_rewards * 1.05)  # 5% growth
            
            # Calculate entrenchment
            identity_alignment = 0.8  # Assume strong alignment
            current_entrenchment = current_emotion * np.sqrt(current_rewards) * identity_alignment
            
            # Resistance to change increases with entrenchment
            resistance_to_change = 1.0 - (1.0 / (1.0 + current_entrenchment / 10.0))
            
            simulation.append({
                "day": step + 1,
                "emotional_intensity": current_emotion,
                "social_rewards": current_rewards,
                "entrenchment_score": current_entrenchment,
                "resistance_to_change": resistance_to_change
            })
        
        return simulation
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train entrenchment prediction model."""
        for epoch in range(epochs):
            for case in training_data:
                identity = case["political_identity"]
                emotion = case["emotional_stimulus"]
                expression = case["public_expression"]
                rewards = case["social_rewards"]
                alignment = case["identity_alignment"]
                
                predicted = self.analyze(identity, emotion, expression, rewards, alignment)
                
                if "actual_entrenchment" in case:
                    actual = case["actual_entrenchment"]
                    error = abs(predicted.entrenchment_score - actual)
                    
                    # Could adjust emotion intensity mappings here
                    # For now, just log
    
    def export(self) -> Dict:
        """Export entrenchment analysis."""
        return {
            "entrenchment_records": self.entrenchment_records,
            "performance_modes": self.performance_modes,
            "total_records": len(self.entrenchment_records)
        }
    
    def reset(self):
        """Reset records."""
        self.entrenchment_records.clear()
        self.__init__()


class EpistemicFrameworkMotivatedReasoning(PsychModel):
    """
    Epistemic Framework of Motivated Reasoning (EFMR)
    Models how individuals interpret evidence through identity lens and group loyalty.
    """
    
    def __init__(self):
        super().__init__()
        self.epistemic_needs = {
            EpistemicNeed.COMPREHENSION: {"weight": 0.3, "bias_factor": 0.5},
            EpistemicNeed.CONTROL: {"weight": 0.3, "bias_factor": 0.6},
            EpistemicNeed.COMMUNITY: {"weight": 0.4, "bias_factor": 0.8}
        }
        self.reasoning_logs = []
        
    def analyze(self, factual_info: str, identity_centrality: float,
                truth_alignment: float, emotional_trigger: float,
                social_reinforcement: float) -> Dict[str, float]:
        """
        Calculate Motivated Belief Update Model (MBUM):
        BAS = (I × E) + (R × (1 - T))
        """
        # Belief Adoption Score
        belief_adoption_score = ((identity_centrality * emotional_trigger) + 
                                (social_reinforcement * (1.0 - truth_alignment)))
        
        # Calculate epistemic need satisfaction
        comprehension_need = self._calculate_need_satisfaction(
            EpistemicNeed.COMPREHENSION, factual_info
        )
        control_need = self._calculate_need_satisfaction(
            EpistemicNeed.CONTROL, factual_info
        )
        community_need = identity_centrality * social_reinforcement
        
        # Overall motivated reasoning strength
        motivated_reasoning_strength = (
            comprehension_need * self.epistemic_needs[EpistemicNeed.COMPREHENSION]["bias_factor"] +
            control_need * self.epistemic_needs[EpistemicNeed.CONTROL]["bias_factor"] +
            community_need * self.epistemic_needs[EpistemicNeed.COMMUNITY]["bias_factor"]
        ) / 3.0
        
        # Truth resistance
        truth_resistance = motivated_reasoning_strength * (1.0 - truth_alignment)
        
        analysis = {
            "belief_adoption_score": belief_adoption_score,
            "motivated_reasoning_strength": motivated_reasoning_strength,
            "truth_resistance": truth_resistance,
            "comprehension_need": comprehension_need,
            "control_need": control_need,
            "community_need": community_need,
            "identity_filter_strength": identity_centrality
        }
        
        self.reasoning_logs.append({
            "factual_info": factual_info,
            "analysis": analysis,
            "timestamp": self._get_timestamp()
        })
        
        return analysis
    
    def _calculate_need_satisfaction(self, need_type: EpistemicNeed, info: str) -> float:
        """Calculate satisfaction of specific epistemic need."""
        # Simplified heuristic based on information characteristics
        if need_type == EpistemicNeed.COMPREHENSION:
            # Clear, familiar narratives satisfy comprehension
            clarity_score = min(1.0, len(info.split()) / 50.0)  # Shorter = clearer
            return clarity_score
        elif need_type == EpistemicNeed.CONTROL:
            # Predictable, non-chaotic info satisfies control
            control_keywords = ["plan", "strategy", "will", "ensure", "guarantee"]
            control_score = sum(1 for word in info.lower().split() if word in control_keywords) / 10.0
            return min(1.0, control_score + 0.3)
        else:  # COMMUNITY
            # This is calculated externally based on social factors
            return 0.5
    
    def simulate_polarization_amplification(self, group_a_identity: float, group_b_identity: float,
                                          ambiguous_event: str, time_steps: int = 30) -> List[Dict[str, float]]:
        """Simulate Polarization Amplifier System."""
        simulation = []
        
        # Initial divergence based on identity strength
        a_interpretation = group_a_identity
        b_interpretation = 1.0 - group_b_identity
        
        for step in range(time_steps):
            # Motivated reasoning drives divergent interpretations
            a_motivated = a_interpretation * 1.02
            b_motivated = b_interpretation * 1.02
            
            # Echo chamber reinforcement
            a_interpretation = min(1.0, a_motivated)
            b_interpretation = max(0.0, b_motivated - 1.0)
            
            # Calculate polarization metrics
            interpretation_gap = abs(a_interpretation - b_interpretation)
            ingroup_cohesion = (a_interpretation + (1.0 - b_interpretation)) / 2.0
            outgroup_animosity = interpretation_gap
            shared_reality = 1.0 - interpretation_gap
            
            simulation.append({
                "day": step + 1,
                "group_a_interpretation": a_interpretation,
                "group_b_interpretation": b_interpretation,
                "interpretation_gap": interpretation_gap,
                "ingroup_cohesion": ingroup_cohesion,
                "outgroup_animosity": outgroup_animosity,
                "shared_reality_index": shared_reality * 100
            })
        
        return simulation
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train motivated reasoning model."""
        for epoch in range(epochs):
            for case in training_data:
                info = case["factual_info"]
                identity = case["identity_centrality"]
                truth = case["truth_alignment"]
                emotion = case["emotional_trigger"]
                social = case["social_reinforcement"]
                
                predicted = self.analyze(info, identity, truth, emotion, social)
                
                # Update weights if actual outcomes provided
                if "actual_belief_adoption" in case:
                    actual = case["actual_belief_adoption"]
                    error = abs(predicted["belief_adoption_score"] - actual)
                    
                    if error > 0.3:
                        self._adjust_need_weights(error)
    
    def _adjust_need_weights(self, error: float):
        """Adjust epistemic need weights."""
        adjustment = 0.95 if error > 0.5 else 1.05
        
        for need in self.epistemic_needs:
            self.epistemic_needs[need]["bias_factor"] *= adjustment
            self.epistemic_needs[need]["bias_factor"] = max(0.1, min(1.0,
                self.epistemic_needs[need]["bias_factor"]))
    
    def export(self) -> Dict:
        """Export reasoning analysis."""
        return {
            "reasoning_logs": self.reasoning_logs,
            "epistemic_needs": {k.value: v for k, v in self.epistemic_needs.items()},
            "total_analyses": len(self.reasoning_logs)
        }
    
    def reset(self):
        """Reset logs."""
        self.reasoning_logs.clear()
        self.__init__()
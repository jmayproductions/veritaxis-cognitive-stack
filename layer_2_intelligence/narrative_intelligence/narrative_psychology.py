"""
Narrative Psychology and Cognitive Misinformation Framework

This module implements advanced narrative psychology systems including
identity-driven reasoning, epistemic frameworks, mega-identity construction,
and misinformation propagation models based on cognitive psychology research.

Author: Veritaxis Logic Framework
Version: 1.0
Domain: Political Psychology / Narrative Influence / Cognitive Manipulation
Source: "Wrong" by Dannagal G. Young - Cognitive-Narrative Models
"""

import json
import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import hashlib


class IdentityType(Enum):
    ETHNIC_NATIONAL = "ethnic_national"
    RELIGIOUS = "religious"
    PARTISAN = "partisan"
    CIVIC = "civic"
    ECONOMIC_CLASS = "economic_class"
    CULTURAL = "cultural"


class EpistemicNeed(Enum):
    COMPREHENSION = "comprehension"  # Desire for understanding, low ambiguity
    CONTROL = "control"              # Desire to predict/manipulate outcomes
    COMMUNITY = "community"          # Desire to belong & signal loyalty


class MediaType(Enum):
    CABLE_NEWS = "cable_news"
    TALK_RADIO = "talk_radio"
    SOCIAL_MEDIA = "social_media"
    LONGFORM_PRINT = "longform_print"
    PODCAST = "podcast"
    VIRAL_CONTENT = "viral_content"


class NarrativeState(Enum):
    ADOPTION = "adoption"
    RESISTANCE = "resistance"
    IMMUNE = "immune"
    FRAGMENTED = "fragmented"


@dataclass
class IdentityProfile:
    """Individual identity configuration"""
    identity_type: IdentityType
    strength: float  # 0.0-1.0
    rigidity: float  # 0.0-1.0 (0=fluid, 1=dogmatic)
    emotional_valence: float  # -1.0 to 1.0
    cultural_markers: List[str] = field(default_factory=list)
    threat_sensitivity: float = 0.5  # 0.0-1.0


@dataclass
class EpistemicProfile:
    """Epistemic needs and processing preferences"""
    comprehension_need: float = 0.5   # 0.0-1.0
    control_need: float = 0.5         # 0.0-1.0
    community_need: float = 0.5       # 0.0-1.0
    truth_alignment_weight: float = 0.7  # 0.0-1.0
    ambiguity_tolerance: float = 0.5  # 0.0-1.0


@dataclass
class NarrativeTarget:
    """Target for narrative influence operations"""
    target_id: str
    name: str
    identities: List[IdentityProfile]
    epistemic_profile: EpistemicProfile
    current_beliefs: Dict[str, float]  # belief -> strength
    
    # Vulnerability metrics
    misinformation_susceptibility: float = 0.5
    emotional_trigger_sensitivity: Dict[str, float] = field(default_factory=dict)
    media_exposure_patterns: Dict[MediaType, float] = field(default_factory=dict)
    
    # State tracking
    narrative_resistance: float = 0.5
    identity_lock_instances: int = 0
    echo_exposure_count: int = 0
    current_narrative_state: NarrativeState = NarrativeState.ADOPTION


@dataclass
class NarrativeOperation:
    """Narrative influence operation"""
    operation_id: str
    target_id: str
    narrative_content: str
    target_identities: List[IdentityType]
    emotional_triggers: List[str]
    media_channels: List[MediaType]
    
    # Operation metrics
    exposure_count: int = 0
    adoption_probability: float = 0.0
    resistance_encountered: float = 0.0
    identity_reinforcement_achieved: bool = False


class NarrativePsychologySystem:
    """
    Comprehensive narrative psychology framework implementing
    identity-driven reasoning, epistemic manipulation, and
    mega-identity construction for influence operations
    """
    
    def __init__(self):
        self.targets: Dict[str, NarrativeTarget] = {}
        self.operations: Dict[str, NarrativeOperation] = {}
        self.cultural_decoders = self._initialize_cultural_decoders()
        self.media_effectiveness = self._initialize_media_effectiveness()
        self.operation_log: List[Dict[str, Any]] = []
        
    def create_narrative_target(self, 
                              name: str,
                              identity_data: List[Dict[str, Any]],
                              epistemic_data: Dict[str, float],
                              demographic_data: Optional[Dict[str, Any]] = None) -> NarrativeTarget:
        """
        Create narrative influence target with identity and epistemic profiles
        """
        target_id = self._generate_target_id(name)
        
        # Create identity profiles
        identities = []
        for identity_info in identity_data:
            identity = IdentityProfile(
                identity_type=IdentityType(identity_info['type']),
                strength=identity_info.get('strength', 0.5),
                rigidity=identity_info.get('rigidity', 0.5),
                emotional_valence=identity_info.get('emotional_valence', 0.0),
                cultural_markers=identity_info.get('cultural_markers', []),
                threat_sensitivity=identity_info.get('threat_sensitivity', 0.5)
            )
            identities.append(identity)
            
        # Create epistemic profile
        epistemic_profile = EpistemicProfile(
            comprehension_need=epistemic_data.get('comprehension_need', 0.5),
            control_need=epistemic_data.get('control_need', 0.5),
            community_need=epistemic_data.get('community_need', 0.5),
            truth_alignment_weight=epistemic_data.get('truth_alignment_weight', 0.7),
            ambiguity_tolerance=epistemic_data.get('ambiguity_tolerance', 0.5)
        )
        
        # Calculate base susceptibility
        susceptibility = self._calculate_misinformation_susceptibility(identities, epistemic_profile)
        
        # Initialize emotional trigger sensitivity
        trigger_sensitivity = {
            'anger': random.uniform(0.3, 0.9),
            'fear': random.uniform(0.3, 0.9),
            'pride': random.uniform(0.2, 0.7),
            'sadness': random.uniform(0.1, 0.5),
            'disgust': random.uniform(0.2, 0.8)
        }
        
        # Initialize media exposure patterns
        demo_data = demographic_data or {}
        media_exposure = self._calculate_media_exposure_patterns(identities, demo_data)
        
        target = NarrativeTarget(
            target_id=target_id,
            name=name,
            identities=identities,
            epistemic_profile=epistemic_profile,
            current_beliefs={},
            misinformation_susceptibility=susceptibility,
            emotional_trigger_sensitivity=trigger_sensitivity,
            media_exposure_patterns=media_exposure
        )
        
        self.targets[target_id] = target
        
        self._log_operation({
            'action': 'narrative_target_created',
            'target_id': target_id,
            'timestamp': datetime.now(),
            'name': name,
            'susceptibility': susceptibility,
            'identity_count': len(identities)
        })
        
        return target
    
    def execute_identity_narrative_engine(self, 
                                        target_id: str,
                                        narrative_input: str,
                                        trigger_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Identity-Narrative Misinformation Engine: Simulate narrative adoption/resistance
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
            
        target = self.targets[target_id]
        
        # Extract trigger information
        trigger_type = trigger_context.get('trigger_type', 'general')
        emotional_intensity = trigger_context.get('emotional_intensity', 0.5)
        group_identity_markers = trigger_context.get('identity_markers', [])
        media_source = MediaType(trigger_context.get('media_source', 'social_media'))
        
        # Analyze narrative-identity alignment
        alignment_scores = {}
        for identity in target.identities:
            alignment = self._calculate_narrative_identity_alignment(
                narrative_input, identity, group_identity_markers
            )
            alignment_scores[identity.identity_type.value] = alignment
            
        # Determine dominant identity response
        dominant_identity = max(target.identities, key=lambda i: i.strength * i.rigidity)
        dominant_alignment = alignment_scores[dominant_identity.identity_type.value]
        
        # Calculate adoption probability using MBUM (Motivated Belief Update Model)
        adoption_result = self._calculate_motivated_belief_update(
            target, dominant_identity, emotional_intensity, dominant_alignment
        )
        
        # Apply cultural decoder
        cultural_response = self._apply_cultural_decoder(
            trigger_type, dominant_identity, narrative_input
        )
        
        # Update target state
        if adoption_result['adopted']:
            target.current_beliefs[narrative_input] = adoption_result['belief_strength']
            target.identity_lock_instances += 1 if dominant_alignment > 0.7 else 0
            
        # Check for narrative immunity
        if target.identity_lock_instances >= 3:
            target.current_narrative_state = NarrativeState.IMMUNE
        elif adoption_result['adopted']:
            target.current_narrative_state = NarrativeState.ADOPTION
        else:
            target.current_narrative_state = NarrativeState.RESISTANCE
            
        result = {
            'target_id': target_id,
            'narrative_input': narrative_input,
            'adoption_result': adoption_result,
            'cultural_response': cultural_response,
            'alignment_scores': alignment_scores,
            'dominant_identity': dominant_identity.identity_type.value,
            'narrative_state': target.current_narrative_state.value,
            'identity_lock_instances': target.identity_lock_instances,
            'execution_timestamp': datetime.now().isoformat()
        }
        
        self._log_operation({
            'action': 'identity_narrative_engine_executed',
            'target_id': target_id,
            'timestamp': datetime.now(),
            'adopted': adoption_result['adopted'],
            'narrative_state': target.current_narrative_state.value,
            'alignment_score': dominant_alignment
        })
        
        return result
    
    def simulate_polarization_amplifier(self, 
                                      group_a_targets: List[str],
                                      group_b_targets: List[str],
                                      ambiguous_event: str,
                                      event_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Polarization Amplifier System: Simulate divergent narrative interpretation
        """
        # Initialize group responses
        group_responses = {'group_a': [], 'group_b': []}
        
        # Process Group A
        for target_id in group_a_targets:
            if target_id in self.targets:
                target = self.targets[target_id]
                response = self._generate_polarized_interpretation(
                    target, ambiguous_event, event_context, 'group_a'
                )
                group_responses['group_a'].append(response)
                
        # Process Group B  
        for target_id in group_b_targets:
            if target_id in self.targets:
                target = self.targets[target_id]
                response = self._generate_polarized_interpretation(
                    target, ambiguous_event, event_context, 'group_b'
                )
                group_responses['group_b'].append(response)
                
        # Calculate polarization metrics
        polarization_metrics = self._calculate_polarization_metrics(group_responses)
        
        # Simulate echo chamber amplification
        echo_effects = self._simulate_echo_chamber_effects(group_responses)
        
        # Calculate outcome effects
        outcome_effects = {
            'in_group_cohesion_increase': polarization_metrics['divergence_score'] * 0.8,
            'out_group_animosity_increase': polarization_metrics['emotional_intensity'] * 0.9,
            'shared_reality_decrease': polarization_metrics['divergence_score'] * 0.7
        }
        
        result = {
            'ambiguous_event': ambiguous_event,
            'group_a_responses': group_responses['group_a'],
            'group_b_responses': group_responses['group_b'],
            'polarization_metrics': polarization_metrics,
            'echo_effects': echo_effects,
            'outcome_effects': outcome_effects,
            'shared_reality_index': max(0, 100 - (polarization_metrics['divergence_score'] * 100)),
            'simulation_timestamp': datetime.now().isoformat()
        }
        
        self._log_operation({
            'action': 'polarization_amplifier_simulated',
            'timestamp': datetime.now(),
            'group_a_count': len(group_a_targets),
            'group_b_count': len(group_b_targets),
            'divergence_score': polarization_metrics['divergence_score'],
            'shared_reality_index': result['shared_reality_index']
        })
        
        return result
    
    def construct_mega_identity(self, 
                              target_id: str,
                              identity_fusion_inputs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Mega-Identity Construction Engine (MICE): Fuse multiple identities into hardened partisan mega-identity
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
            
        target = self.targets[target_id]
        
        # Process identity fusion inputs
        fusion_scores = {}
        reinforcement_events = []
        
        for fusion_input in identity_fusion_inputs:
            input_type = fusion_input.get('type', 'media_exposure')
            partisan_alignment = fusion_input.get('partisan_alignment', 0.0)
            emotional_intensity = fusion_input.get('emotional_intensity', 0.5)
            validation_received = fusion_input.get('validation_received', False)
            
            # Calculate fusion effectiveness
            fusion_effectiveness = self._calculate_identity_fusion_effectiveness(
                target, input_type, partisan_alignment, emotional_intensity
            )
            
            fusion_scores[input_type] = fusion_effectiveness
            
            if validation_received:
                reinforcement_events.append({
                    'type': input_type,
                    'effectiveness': fusion_effectiveness,
                    'timestamp': datetime.now()
                })
                
        # Calculate mega-identity strength
        mega_identity_strength = sum(fusion_scores.values()) / len(fusion_scores)
        
        # Update target identities - strengthen partisan connections
        for identity in target.identities:
            if identity.identity_type in [IdentityType.PARTISAN, IdentityType.CULTURAL]:
                identity.strength = min(1.0, identity.strength + mega_identity_strength * 0.2)
                identity.rigidity = min(1.0, identity.rigidity + mega_identity_strength * 0.15)
                
        # Check for cross-issue orthodoxy formation
        orthodoxy_threshold = 0.7
        cross_issue_orthodoxy = mega_identity_strength > orthodoxy_threshold
        
        if cross_issue_orthodoxy:
            # All issues now filtered through partisan lens
            target.narrative_resistance = max(0.0, target.narrative_resistance - 0.3)
            
        result = {
            'target_id': target_id,
            'mega_identity_strength': mega_identity_strength,
            'fusion_scores': fusion_scores,
            'reinforcement_events': reinforcement_events,
            'cross_issue_orthodoxy': cross_issue_orthodoxy,
            'narrative_alignment_achieved': mega_identity_strength > 0.6,
            'rigid_ideological_worldview': all(i.rigidity > 0.7 for i in target.identities),
            'construction_timestamp': datetime.now().isoformat()
        }
        
        self._log_operation({
            'action': 'mega_identity_constructed',
            'target_id': target_id,
            'timestamp': datetime.now(),
            'mega_identity_strength': mega_identity_strength,
            'cross_issue_orthodoxy': cross_issue_orthodoxy,
            'fusion_inputs_count': len(identity_fusion_inputs)
        })
        
        return result
    
    def simulate_narrative_immunity_system(self, 
                                         target_id: str,
                                         counter_narrative: str,
                                         source_credibility: float) -> Dict[str, Any]:
        """
        Simulate narrative immunity and fact-checking resistance
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
            
        target = self.targets[target_id]
        
        # Check immunity triggers
        immunity_triggers = {
            'emotional_extremes': max(target.emotional_trigger_sensitivity.values()) > 0.8,
            'echo_repetition': target.echo_exposure_count >= 5,
            'identity_lock': target.identity_lock_instances >= 3
        }
        
        immune_response = any(immunity_triggers.values())
        
        if immune_response:
            # Narrative immunity active - counter-narrative rejected
            resistance_mechanisms = []
            
            if immunity_triggers['emotional_extremes']:
                resistance_mechanisms.append('Emotional override - logical rebuttals ignored')
                
            if immunity_triggers['echo_repetition']:
                resistance_mechanisms.append('Echo chamber reinforcement - truth resistance activated')
                
            if immunity_triggers['identity_lock']:
                resistance_mechanisms.append('Identity protection - fact-checks trigger defense')
                
            # Counter-narrative actually strengthens original belief
            original_belief_reinforcement = 0.2
            
            result = {
                'target_id': target_id,
                'counter_narrative': counter_narrative,
                'immune_response': True,
                'immunity_triggers': immunity_triggers,
                'resistance_mechanisms': resistance_mechanisms,
                'original_belief_reinforcement': original_belief_reinforcement,
                'counter_narrative_rejected': True,
                'backfire_effect': True,
                'source_credibility_impact': source_credibility * -0.5  # Credible sources hurt
            }
        else:
            # Some susceptibility to counter-narrative
            susceptibility = (1.0 - target.narrative_resistance) * source_credibility
            narrative_revision = susceptibility > 0.6
            
            if narrative_revision:
                # Update beliefs slightly
                belief_adjustment = susceptibility * 0.3
                target.narrative_resistance = min(1.0, target.narrative_resistance + 0.1)
                
            result = {
                'target_id': target_id,
                'counter_narrative': counter_narrative,
                'immune_response': False,
                'susceptibility': susceptibility,
                'narrative_revision': narrative_revision,
                'belief_adjustment': belief_adjustment if narrative_revision else 0.0,
                'source_credibility_impact': source_credibility
            }
            
        self._log_operation({
            'action': 'narrative_immunity_simulated',
            'target_id': target_id,
            'timestamp': datetime.now(),
            'immune_response': immune_response,
            'counter_narrative_rejected': result.get('counter_narrative_rejected', False),
            'source_credibility': source_credibility
        })
        
        return result
    
    def get_narrative_identity_grid(self) -> List[Dict[str, Any]]:
        """
        Get narrative identity alignment grid for reference
        """
        return [
            {
                'identity_type': 'Ethnic/National',
                'narrative_alignment': 'High',
                'reaction_to_contradiction': 'Rejection, backlash',
                'misinformation_susceptibility': 'High'
            },
            {
                'identity_type': 'Religious', 
                'narrative_alignment': 'Very High',
                'reaction_to_contradiction': 'Defensive restructuring',
                'misinformation_susceptibility': 'Very High'
            },
            {
                'identity_type': 'Partisan',
                'narrative_alignment': 'Medium-High', 
                'reaction_to_contradiction': 'Reframe as attack',
                'misinformation_susceptibility': 'High'
            },
            {
                'identity_type': 'Civic',
                'narrative_alignment': 'Low-Medium',
                'reaction_to_contradiction': 'Cognitive dissonance', 
                'misinformation_susceptibility': 'Medium'
            }
        ]
    
    def get_cultural_decoders(self) -> Dict[str, Dict[str, str]]:
        """Get cultural decoder mappings"""
        return self.cultural_decoders.copy()
    
    def generate_narrative_analysis_report(self, target_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive narrative psychology analysis report
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
            
        target = self.targets[target_id]
        
        # Calculate overall vulnerability
        identity_vulnerability = sum(i.strength * i.rigidity for i in target.identities) / len(target.identities)
        epistemic_vulnerability = (
            target.epistemic_profile.community_need * 0.4 +
            (1.0 - target.epistemic_profile.ambiguity_tolerance) * 0.3 +
            (1.0 - target.epistemic_profile.truth_alignment_weight) * 0.3
        )
        
        overall_vulnerability = (identity_vulnerability + epistemic_vulnerability) / 2
        
        # Determine manipulation recommendations
        manipulation_recommendations = self._generate_manipulation_recommendations(target)
        
        # Calculate resistance factors
        resistance_factors = self._calculate_resistance_factors(target)
        
        report = {
            'target_id': target_id,
            'target_name': target.name,
            'report_timestamp': datetime.now().isoformat(),
            
            # Vulnerability assessment
            'overall_vulnerability': overall_vulnerability,
            'identity_vulnerability': identity_vulnerability,
            'epistemic_vulnerability': epistemic_vulnerability,
            'misinformation_susceptibility': target.misinformation_susceptibility,
            
            # Current state
            'narrative_state': target.current_narrative_state.value,
            'narrative_resistance': target.narrative_resistance,
            'identity_lock_instances': target.identity_lock_instances,
            'echo_exposure_count': target.echo_exposure_count,
            
            # Identity analysis
            'dominant_identities': [i.identity_type.value for i in sorted(target.identities, key=lambda x: x.strength, reverse=True)[:3]],
            'identity_rigidity_average': sum(i.rigidity for i in target.identities) / len(target.identities),
            
            # Recommendations
            'manipulation_recommendations': manipulation_recommendations,
            'optimal_media_channels': self._get_optimal_media_channels(target),
            'emotional_trigger_priorities': sorted(target.emotional_trigger_sensitivity.items(), key=lambda x: x[1], reverse=True),
            
            # Risk factors
            'resistance_factors': resistance_factors,
            'counter_narrative_susceptibility': 1.0 - target.narrative_resistance,
            'fact_check_immunity': target.identity_lock_instances >= 3
        }
        
        self._log_operation({
            'action': 'narrative_analysis_report_generated',
            'target_id': target_id,
            'timestamp': datetime.now(),
            'overall_vulnerability': overall_vulnerability,
            'narrative_state': target.current_narrative_state.value
        })
        
        return report
    
    def _initialize_cultural_decoders(self) -> Dict[str, Dict[str, str]]:
        """Initialize cultural decoder mappings"""
        return {
            'immigrant_crisis': {
                'nationalist': "They're invading our country!",
                'economic': "They're taking our jobs!",
                'security': "They're a threat to our safety!"
            },
            'scientific_report': {
                'partisan': "That's fake news from the elites!",
                'religious': "Science conflicts with our beliefs!",
                'populist': "Experts can't be trusted!"
            },
            'religious_contradiction': {
                'doctrinal': "This is a test of faith",
                'fundamentalist': "Satan is deceiving people",
                'moderate': "Faith and reason can coexist"
            },
            'economic_stress': {
                'class_solidarity': "The system is rigged against us",
                'individualist': "Work harder to succeed",
                'populist': "The elites are stealing from us"
            }
        }
    
    def _initialize_media_effectiveness(self) -> Dict[MediaType, Dict[str, float]]:
        """Initialize media type effectiveness ratings"""
        return {
            MediaType.CABLE_NEWS: {
                'cognitive_load': 0.3,
                'identity_trigger': 0.9,
                'polarization_potential': 0.95
            },
            MediaType.TALK_RADIO: {
                'cognitive_load': 0.1,
                'identity_trigger': 0.9,
                'polarization_potential': 0.8
            },
            MediaType.SOCIAL_MEDIA: {
                'cognitive_load': 0.05,
                'identity_trigger': 0.7,
                'polarization_potential': 0.8
            },
            MediaType.LONGFORM_PRINT: {
                'cognitive_load': 0.9,
                'identity_trigger': 0.3,
                'polarization_potential': 0.3
            }
        }
    
    def _calculate_misinformation_susceptibility(self, 
                                               identities: List[IdentityProfile],
                                               epistemic_profile: EpistemicProfile) -> float:
        """Calculate base misinformation susceptibility"""
        # Identity factors
        identity_factor = sum(i.strength * i.rigidity for i in identities) / len(identities)
        
        # Epistemic factors
        epistemic_factor = (
            epistemic_profile.community_need * 0.4 +
            (1.0 - epistemic_profile.truth_alignment_weight) * 0.4 +
            (1.0 - epistemic_profile.ambiguity_tolerance) * 0.2
        )
        
        # Combined susceptibility
        susceptibility = (identity_factor * 0.6 + epistemic_factor * 0.4)
        
        return min(1.0, max(0.0, susceptibility))
    
    def _calculate_media_exposure_patterns(self, 
                                         identities: List[IdentityProfile],
                                         demographic_data: Dict[str, Any]) -> Dict[MediaType, float]:
        """Calculate media exposure patterns based on identity and demographics"""
        exposure = {}
        
        # Base patterns
        for media_type in MediaType:
            exposure[media_type] = 0.3  # Base exposure
            
        # Adjust based on identities
        for identity in identities:
            if identity.identity_type == IdentityType.PARTISAN and identity.strength > 0.6:
                exposure[MediaType.CABLE_NEWS] += 0.4
                exposure[MediaType.TALK_RADIO] += 0.3
                
        # Demographic adjustments
        age = demographic_data.get('age', 40)
        if age < 35:
            exposure[MediaType.SOCIAL_MEDIA] += 0.5
        elif age > 55:
            exposure[MediaType.CABLE_NEWS] += 0.3
            
        # Normalize
        for media_type in exposure:
            exposure[media_type] = min(1.0, exposure[media_type])
            
        return exposure
    
    def _calculate_narrative_identity_alignment(self, 
                                              narrative: str,
                                              identity: IdentityProfile,
                                              identity_markers: List[str]) -> float:
        """Calculate how well narrative aligns with identity"""
        base_alignment = 0.5
        
        # Check for identity markers in narrative
        marker_matches = sum(1 for marker in identity_markers if marker.lower() in narrative.lower())
        marker_bonus = min(0.4, marker_matches * 0.1)
        
        # Emotional valence alignment
        emotional_alignment = abs(identity.emotional_valence) * 0.2
        
        # Threat sensitivity bonus
        threat_keywords = ['threat', 'danger', 'attack', 'invasion', 'crisis']
        threat_present = any(keyword in narrative.lower() for keyword in threat_keywords)
        threat_bonus = identity.threat_sensitivity * 0.3 if threat_present else 0
        
        alignment = base_alignment + marker_bonus + emotional_alignment + threat_bonus
        
        return min(1.0, max(0.0, alignment))
    
    def _calculate_motivated_belief_update(self, 
                                         target: NarrativeTarget,
                                         identity: IdentityProfile,
                                         emotional_intensity: float,
                                         narrative_alignment: float) -> Dict[str, Any]:
        """
        Calculate Motivated Belief Update Model (MBUM)
        BAS = (I × E) + (R × (1 - T))
        """
        I = identity.strength  # Identity centrality score
        T = target.epistemic_profile.truth_alignment_weight  # Truth alignment weight
        E = emotional_intensity  # Emotional trigger level (scaled 0-1)
        R = target.epistemic_profile.community_need  # Social group reinforcement
        
        # Calculate Belief Adoption Score
        BAS = (I * E) + (R * (1 - T))
        
        # Determine adoption
        adoption_threshold = 0.5
        adopted = BAS > adoption_threshold
        
        # Calculate belief strength if adopted
        belief_strength = min(1.0, BAS) if adopted else 0.0
        
        return {
            'adopted': adopted,
            'belief_adoption_score': BAS,
            'belief_strength': belief_strength,
            'identity_centrality': I,
            'truth_alignment': T,
            'emotional_trigger': E,
            'social_reinforcement': R
        }
    
    def _apply_cultural_decoder(self, 
                              trigger_type: str,
                              identity: IdentityProfile,
                              narrative: str) -> str:
        """Apply cultural decoder to generate identity-filtered response"""
        decoders = self.cultural_decoders.get(trigger_type, {})
        
        # Match identity to decoder
        identity_key = 'default'
        if identity.identity_type == IdentityType.ETHNIC_NATIONAL:
            identity_key = 'nationalist'
        elif identity.identity_type == IdentityType.PARTISAN:
            identity_key = 'partisan'
        elif identity.identity_type == IdentityType.RELIGIOUS:
            identity_key = 'religious'
        elif identity.identity_type == IdentityType.ECONOMIC_CLASS:
            identity_key = 'economic'
            
        return decoders.get(identity_key, f"Identity-filtered interpretation of: {narrative}")
    
    def _generate_polarized_interpretation(self, 
                                         target: NarrativeTarget,
                                         event: str,
                                         context: Dict[str, Any],
                                         group: str) -> Dict[str, Any]:
        """Generate polarized interpretation of ambiguous event"""
        dominant_identity = max(target.identities, key=lambda i: i.strength)
        
        # Generate group-specific interpretation
        if group == 'group_a':
            interpretation = f"Event supports our group's worldview: {event}"
            emotional_valence = 0.6
        else:
            interpretation = f"Event contradicts our group's worldview: {event}"
            emotional_valence = -0.6
            
        # Calculate emotional intensity
        emotional_intensity = dominant_identity.threat_sensitivity * abs(emotional_valence)
        
        return {
            'target_id': target.target_id,
            'interpretation': interpretation,
            'emotional_valence': emotional_valence,
            'emotional_intensity': emotional_intensity,
            'confidence': dominant_identity.rigidity,
            'sharing_likelihood': emotional_intensity * dominant_identity.strength
        }
    
    def _calculate_polarization_metrics(self, group_responses: Dict[str, List[Dict]]) -> Dict[str, float]:
        """Calculate polarization metrics from group responses"""
        group_a_valence = [r['emotional_valence'] for r in group_responses['group_a']]
        group_b_valence = [r['emotional_valence'] for r in group_responses['group_b']]
        
        # Calculate divergence
        avg_a = sum(group_a_valence) / len(group_a_valence) if group_a_valence else 0
        avg_b = sum(group_b_valence) / len(group_b_valence) if group_b_valence else 0
        divergence_score = abs(avg_a - avg_b) / 2  # Normalize to 0-1
        
        # Calculate emotional intensity
        all_intensities = [r['emotional_intensity'] for responses in group_responses.values() for r in responses]
        avg_intensity = sum(all_intensities) / len(all_intensities) if all_intensities else 0
        
        return {
            'divergence_score': divergence_score,
            'emotional_intensity': avg_intensity,
            'group_a_average_valence': avg_a,
            'group_b_average_valence': avg_b
        }
    
    def _simulate_echo_chamber_effects(self, group_responses: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Simulate echo chamber amplification effects"""
        amplification_factor = 1.5
        
        effects = {}
        for group, responses in group_responses.items():
            # Simulate narrative sharing and reinforcement
            shared_narratives = [r for r in responses if r['sharing_likelihood'] > 0.6]
            
            # Calculate echo chamber strength
            echo_strength = len(shared_narratives) / len(responses) if responses else 0
            
            effects[group] = {
                'echo_strength': echo_strength,
                'narrative_amplification': echo_strength * amplification_factor,
                'shared_narratives_count': len(shared_narratives),
                'total_responses': len(responses)
            }
            
        return effects
    
    def _calculate_identity_fusion_effectiveness(self, 
                                               target: NarrativeTarget,
                                               input_type: str,
                                               partisan_alignment: float,
                                               emotional_intensity: float) -> float:
        """Calculate effectiveness of identity fusion inputs"""
        base_effectiveness = 0.3
        
        # Media type modifier
        media_modifiers = {
            'cable_news': 0.4,
            'social_media': 0.3,
            'peer_validation': 0.5,
            'in_group_messaging': 0.6
        }
        
        media_modifier = media_modifiers.get(input_type, 0.2)
        
        # Calculate total effectiveness
        effectiveness = (
            base_effectiveness +
            media_modifier +
            partisan_alignment * 0.3 +
            emotional_intensity * 0.2
        )
        
        return min(1.0, max(0.0, effectiveness))
    
    def _generate_manipulation_recommendations(self, target: NarrativeTarget) -> List[str]:
        """Generate manipulation recommendations based on target profile"""
        recommendations = []
        
        # Identity-based recommendations
        dominant_identities = sorted(target.identities, key=lambda i: i.strength, reverse=True)[:2]
        
        for identity in dominant_identities:
            if identity.identity_type == IdentityType.PARTISAN:
                recommendations.append("Use partisan framing and in-group/out-group messaging")
            elif identity.identity_type == IdentityType.RELIGIOUS:
                recommendations.append("Frame narratives in moral/religious terms")
            elif identity.identity_type == IdentityType.ETHNIC_NATIONAL:
                recommendations.append("Use national identity and threat framing")
                
        # Epistemic-based recommendations
        if target.epistemic_profile.community_need > 0.7:
            recommendations.append("Emphasize social validation and group belonging")
            
        if target.epistemic_profile.ambiguity_tolerance < 0.4:
            recommendations.append("Provide simple, clear narratives with emotional certainty")
            
        # Media recommendations
        optimal_media = max(target.media_exposure_patterns.items(), key=lambda x: x[1])
        recommendations.append(f"Primary delivery via {optimal_media[0].value}")
        
        return recommendations
    
    def _get_optimal_media_channels(self, target: NarrativeTarget) -> List[str]:
        """Get optimal media channels ranked by effectiveness"""
        channels = []
        for media_type, exposure in target.media_exposure_patterns.items():
            effectiveness = exposure * self.media_effectiveness[media_type]['polarization_potential']
            channels.append((media_type.value, effectiveness))
            
        # Sort by effectiveness
        channels.sort(key=lambda x: x[1], reverse=True)
        
        return [channel[0] for channel in channels[:3]]
    
    def _calculate_resistance_factors(self, target: NarrativeTarget) -> List[str]:
        """Calculate factors that create resistance to manipulation"""
        factors = []
        
        if target.epistemic_profile.truth_alignment_weight > 0.7:
            factors.append("High truth alignment creates fact-checking tendency")
            
        if target.epistemic_profile.ambiguity_tolerance > 0.6:
            factors.append("High ambiguity tolerance resists simple narratives")
            
        if target.narrative_resistance > 0.7:
            factors.append("High narrative resistance from previous exposure")
            
        if any(i.rigidity < 0.4 for i in target.identities):
            factors.append("Fluid identities resist rigid narrative alignment")
            
        return factors
    
    def _generate_target_id(self, name: str) -> str:
        """Generate unique target identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name_hash = hashlib.md5(name.encode()).hexdigest()[:8]
        return f"NT_{name_hash}_{timestamp}"
    
    def _log_operation(self, operation_data: Dict[str, Any]) -> None:
        """Log operation for audit trail"""
        self.operation_log.append(operation_data)


if __name__ == "__main__":
    # Example usage
    narrative_system = NarrativePsychologySystem()
    
    # Create narrative target with multiple identities
    identity_data = [
        {
            'type': 'partisan',
            'strength': 0.8,
            'rigidity': 0.7,
            'emotional_valence': 0.6,
            'cultural_markers': ['conservative', 'traditional'],
            'threat_sensitivity': 0.8
        },
        {
            'type': 'religious',
            'strength': 0.9,
            'rigidity': 0.9,
            'emotional_valence': 0.5,
            'cultural_markers': ['christian', 'evangelical'],
            'threat_sensitivity': 0.7
        },
        {
            'type': 'ethnic_national',
            'strength': 0.6,
            'rigidity': 0.6,
            'emotional_valence': 0.4,
            'cultural_markers': ['american', 'patriotic'],
            'threat_sensitivity': 0.9
        }
    ]
    
    epistemic_data = {
        'comprehension_need': 0.3,    # Prefers simple explanations
        'control_need': 0.8,          # High need for control
        'community_need': 0.9,        # High need for belonging
        'truth_alignment_weight': 0.4, # Low truth prioritization
        'ambiguity_tolerance': 0.2    # Low ambiguity tolerance
    }
    
    demographic_data = {
        'age': 58,
        'education': 'high_school',
        'location': 'rural',
        'media_diet': 'conservative'
    }
    
    target = narrative_system.create_narrative_target(
        "Robert Johnson",
        identity_data,
        epistemic_data,
        demographic_data
    )
    
    print(f"Target created: {target.name} ({target.target_id})")
    print(f"Misinformation Susceptibility: {target.misinformation_susceptibility:.2f}")
    print(f"Dominant Identity: {target.identities[0].identity_type.value}")
    
    # Execute identity-narrative engine
    narrative_input = "Illegal immigrants are flooding across the border and threatening American jobs"
    trigger_context = {
        'trigger_type': 'immigrant_crisis',
        'emotional_intensity': 0.8,
        'identity_markers': ['american', 'jobs', 'threat'],
        'media_source': 'cable_news'
    }
    
    narrative_result = narrative_system.execute_identity_narrative_engine(
        target.target_id,
        narrative_input,
        trigger_context
    )
    
    print(f"\nNarrative Engine Result:")
    print(f"Adopted: {narrative_result['adoption_result']['adopted']}")
    print(f"Belief Strength: {narrative_result['adoption_result']['belief_strength']:.2f}")
    print(f"Cultural Response: {narrative_result['cultural_response']}")
    print(f"Narrative State: {narrative_result['narrative_state']}")
    
    # Simulate mega-identity construction
    fusion_inputs = [
        {
            'type': 'cable_news',
            'partisan_alignment': 0.9,
            'emotional_intensity': 0.7,
            'validation_received': True
        },
        {
            'type': 'social_media',
            'partisan_alignment': 0.8,
            'emotional_intensity': 0.8,
            'validation_received': True
        },
        {
            'type': 'peer_validation',
            'partisan_alignment': 0.9,
            'emotional_intensity': 0.6,
            'validation_received': True
        }
    ]
    
    mega_identity_result = narrative_system.construct_mega_identity(
        target.target_id,
        fusion_inputs
    )
    
    print(f"\nMega-Identity Construction:")
    print(f"Mega-Identity Strength: {mega_identity_result['mega_identity_strength']:.2f}")
    print(f"Cross-Issue Orthodoxy: {mega_identity_result['cross_issue_orthodoxy']}")
    print(f"Rigid Ideological Worldview: {mega_identity_result['rigid_ideological_worldview']}")
    
    # Test narrative immunity
    counter_narrative = "Studies show immigration actually benefits the economy"
    immunity_result = narrative_system.simulate_narrative_immunity_system(
        target.target_id,
        counter_narrative,
        0.8  # High source credibility
    )
    
    print(f"\nNarrative Immunity Test:")
    print(f"Immune Response: {immunity_result['immune_response']}")
    print(f"Counter-Narrative Rejected: {immunity_result.get('counter_narrative_rejected', False)}")
    print(f"Backfire Effect: {immunity_result.get('backfire_effect', False)}")
    
    # Generate comprehensive analysis
    analysis_report = narrative_system.generate_narrative_analysis_report(target.target_id)
    
    print(f"\nNarrative Analysis Report:")
    print(f"Overall Vulnerability: {analysis_report['overall_vulnerability']:.2f}")
    print(f"Dominant Identities: {', '.join(analysis_report['dominant_identities'])}")
    print(f"Optimal Media Channels: {', '.join(analysis_report['optimal_media_channels'])}")
    print(f"Fact-Check Immunity: {analysis_report['fact_check_immunity']}")
    
    print(f"\nManipulation Recommendations:")
    for i, rec in enumerate(analysis_report['manipulation_recommendations'], 1):
        print(f"{i}. {rec}")
        
    print(f"\nTop Emotional Triggers:")
    for emotion, sensitivity in analysis_report['emotional_trigger_priorities'][:3]:
        print(f"- {emotion}: {sensitivity:.2f}")
    
    # Display narrative identity grid
    print(f"\nNarrative Identity Alignment Grid:")
    grid = narrative_system.get_narrative_identity_grid()
    for entry in grid:
        print(f"- {entry['identity_type']}: {entry['misinformation_susceptibility']} susceptibility")
        
    # Simulate polarization between two groups
    group_a_targets = [target.target_id]
    
    # Create opposing target for Group B
    opposing_identity_data = [
        {
            'type': 'partisan',
            'strength': 0.8,
            'rigidity': 0.6,
            'emotional_valence': -0.6,  # Opposite valence
            'cultural_markers': ['progressive', 'liberal'],
            'threat_sensitivity': 0.5
        }
    ]
    
    opposing_epistemic_data = {
        'comprehension_need': 0.7,
        'control_need': 0.5,
        'community_need': 0.6,
        'truth_alignment_weight': 0.8,  # Higher truth alignment
        'ambiguity_tolerance': 0.7      # Higher ambiguity tolerance
    }
    
    opposing_target = narrative_system.create_narrative_target(
        "Sarah Williams",
        opposing_identity_data,
        opposing_epistemic_data,
        {'age': 32, 'education': 'college', 'location': 'urban'}
    )
    
    group_b_targets = [opposing_target.target_id]
    
    # Simulate polarization over ambiguous event
    ambiguous_event = "Protest turns violent in downtown area"
    event_context = {
        'location': 'urban',
        'participants': 'mixed',
        'media_coverage': 'fragmented'
    }
    
    polarization_result = narrative_system.simulate_polarization_amplifier(
        group_a_targets,
        group_b_targets,
        ambiguous_event,
        event_context
    )
    
    print(f"\nPolarization Simulation:")
    print(f"Event: {ambiguous_event}")
    print(f"Divergence Score: {polarization_result['polarization_metrics']['divergence_score']:.2f}")
    print(f"Shared Reality Index: {polarization_result['shared_reality_index']:.1f}")
    print(f"In-Group Cohesion Increase: {polarization_result['outcome_effects']['in_group_cohesion_increase']:.2f}")
    print(f"Out-Group Animosity Increase: {polarization_result['outcome_effects']['out_group_animosity_increase']:.2f}")
    
    print(f"\nGroup A Interpretation: {polarization_result['group_a_responses'][0]['interpretation']}")
    print(f"Group B Interpretation: {polarization_result['group_b_responses'][0]['interpretation']}")
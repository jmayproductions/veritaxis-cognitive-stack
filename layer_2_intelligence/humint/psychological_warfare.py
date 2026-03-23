"""
Psychological Warfare and Cognitive Manipulation Framework

This module implements advanced psychological warfare techniques including
interrogation, sleep disruption, memory manipulation, indoctrination,
and cognitive destabilization for simulation and training purposes.

ENHANCED WITH MITNICK SOCIAL ENGINEERING METHODOLOGIES:
- Trust building through repeated contact and relationship establishment
- Authority exploitation and impersonation tactics  
- Urgency pressure and time constraint manipulation
- Technical intimidation and information validation attacks
- Reverse social engineering and help-seeking behaviors

Author: Veritaxis Logic Framework
Version: 2.0 (Enhanced with Mitnick Methodologies)
Domain: PsyOps AI / Behavioral Collapse Simulation
WARNING: For educational, simulation, and counter-intelligence training only.
"""

import json
import random
import math
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import hashlib

# Import Mitnick methodologies if available
try:
    # Add path for mitnick methodologies
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.append(os.path.join(current_dir, 'modules', 'osint'))
    from mitnick_se_methodologies import (
        MitnickMethodologyExtractor, 
        SocialEngineeringTechnique, 
        PsychologicalPrinciple,
        AttackPhase,
        PretextType
    )
    MITNICK_INTEGRATION_AVAILABLE = True
except ImportError:
    MITNICK_INTEGRATION_AVAILABLE = False


class PsyWarOperation(Enum):
    DEFECTION_ANALYSIS = "defection_analysis"
    INTERROGATION_COLLAPSE = "interrogation_collapse"
    SLEEP_DISRUPTION = "sleep_disruption"
    MEMORY_MANIPULATION = "memory_manipulation"
    INDOCTRINATION = "indoctrination"
    COGNITIVE_FOG = "cognitive_fog"
    IDEOLOGY_REBUILD = "ideology_rebuild"
    # Mitnick Social Engineering Operations
    MITNICK_TRUST_BUILDING = "mitnick_trust_building"
    MITNICK_AUTHORITY_EXPLOITATION = "mitnick_authority_exploitation"
    MITNICK_URGENCY_PRESSURE = "mitnick_urgency_pressure"
    MITNICK_TECHNICAL_INTIMIDATION = "mitnick_technical_intimidation"
    MITNICK_INFORMATION_VALIDATION = "mitnick_information_validation"
    MITNICK_REVERSE_ENGINEERING = "mitnick_reverse_engineering"
    # ENHANCED: Strongman Cult of Personality Operations
    CULT_OF_PERSONALITY_BUILDING = "cult_of_personality_building"
    LEADER_WORSHIP_INDUCTION = "leader_worship_induction"
    PERSONALITY_MYTHOLOGY_CREATION = "personality_mythology_creation"
    INFALLIBILITY_CONDITIONING = "infallibility_conditioning"
    DEVOTION_MEASUREMENT = "devotion_measurement"
    CRITICAL_THINKING_SUPPRESSION = "critical_thinking_suppression"


class MitnickTrustLevel(Enum):
    STRANGER = "stranger"
    ACQUAINTANCE = "acquaintance"
    COLLEAGUE = "colleague"
    FRIEND = "friend"
    TRUSTED_AUTHORITY = "trusted_authority"


class MitnickAuthorityType(Enum):
    TECHNICAL_EXPERT = "technical_expert"
    CORPORATE_EXECUTIVE = "corporate_executive"
    SECURITY_OFFICER = "security_officer"
    COMPLIANCE_AUDITOR = "compliance_auditor"
    IT_ADMINISTRATOR = "it_administrator"
    HELP_DESK = "help_desk"
    VENDOR_REPRESENTATIVE = "vendor_representative"


class MitnickUrgencyLevel(Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class CollapseStage(Enum):
    BASELINE = "baseline"
    STRESS = "stress"
    BREAKDOWN = "breakdown"
    COLLAPSE = "collapse"
    RECONSTRUCTION = "reconstruction"


class MemoryState(Enum):
    INTACT = "intact"
    FRAGMENTED = "fragmented"
    CORRUPTED = "corrupted"
    REPLACED = "replaced"


class IndoctrinationPhase(Enum):
    DESTABILIZATION = "destabilization"
    REPLACEMENT = "replacement"
    SOLIDIFICATION = "solidification"


class CultPersonalityTechnique(Enum):
    """Strongman cult of personality building techniques"""
    INFALLIBILITY_PROJECTION = "infallibility_projection"
    MYTHOLOGY_CREATION = "mythology_creation"
    DIVINE_AUTHORITY_CLAIMS = "divine_authority_claims"
    HISTORICAL_COMPARISON = "historical_comparison"
    PERSONAL_SACRIFICE_NARRATIVE = "personal_sacrifice_narrative"
    OMNIPRESENCE_CULTIVATION = "omnipresence_cultivation"
    LOYALTY_TEST_RITUALS = "loyalty_test_rituals"
    CRITICISM_AS_BETRAYAL = "criticism_as_betrayal"


class PersonalityDevotionLevel(Enum):
    """Levels of devotion to strongman personality cult"""
    SKEPTICAL = "skeptical"
    CURIOUS = "curious"
    INTERESTED = "interested"
    SUPPORTIVE = "supportive"
    DEVOTED = "devoted"
    FANATICAL = "fanatical"


@dataclass
class SubjectProfile:
    """Psychological warfare subject profile"""
    subject_id: str
    name: str
    baseline_mental_state: Dict[str, float]
    current_mental_state: Dict[str, float]
    
    # Vulnerability metrics
    stress_tolerance: float = 0.5        # 0.0-1.0
    loyalty_score: float = 0.7           # 0.0-1.0
    ideology_strength: float = 0.6       # 0.0-1.0
    memory_integrity: float = 1.0        # 0.0-1.0
    sleep_integrity: float = 1.0         # 0.0-1.0
    
    # Operation tracking
    active_operations: List[PsyWarOperation] = field(default_factory=list)
    collapse_indicators: List[str] = field(default_factory=list)
    manipulation_history: List[Dict[str, Any]] = field(default_factory=list)
    

@dataclass
class InterrogationSession:
    """Interrogation session tracking"""
    session_id: str
    subject_id: str
    start_time: datetime
    duration_minutes: int
    techniques_used: List[str]
    response_times: List[float]  # seconds
    emotional_indicators: List[str]
    collapse_stage: CollapseStage
    breakthrough_achieved: bool = False
    

@dataclass
class IndoctrinationProgram:
    """Indoctrination program tracking"""
    program_id: str
    subject_id: str
    target_ideology: str
    current_phase: IndoctrinationPhase
    days_active: int
    compliance_score: float = 0.0
    resistance_indicators: List[str] = field(default_factory=list)


@dataclass
class MitnickTrustProfile:
    """Mitnick trust building profile for psychological manipulation"""
    subject_id: str
    trust_level: MitnickTrustLevel
    trust_score: float  # 0.0-1.0
    contact_history: List[Dict[str, Any]] = field(default_factory=list)
    personal_information: Dict[str, str] = field(default_factory=dict)
    relationship_context: str = ""
    trust_building_phase: str = "initial_contact"
    established_rapport: bool = False
    vulnerability_exploited: List[str] = field(default_factory=list)


@dataclass
class MitnickAuthorityOperation:
    """Mitnick authority exploitation operation"""
    operation_id: str
    subject_id: str
    authority_type: MitnickAuthorityType
    claimed_position: str
    authority_validation_method: str
    compliance_achieved: bool = False
    resistance_encountered: List[str] = field(default_factory=list)
    psychological_pressure_applied: List[str] = field(default_factory=list)
    operation_timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class MitnickUrgencyManipulation:
    """Mitnick urgency pressure manipulation"""
    manipulation_id: str
    subject_id: str
    urgency_level: MitnickUrgencyLevel
    time_pressure_narrative: str
    consequences_threatened: List[str] = field(default_factory=list)
    compliance_deadline: datetime = field(default_factory=datetime.now)
    stress_indicators: List[str] = field(default_factory=list)
    decision_quality_degradation: float = 0.0  # 0.0-1.0


@dataclass
class CultPersonalityProfile:
    """Profile for strongman personality cult development and manipulation"""
    subject_id: str
    leader_identity: str  # The strongman leader being promoted
    devotion_level: PersonalityDevotionLevel
    
    # Cult development metrics
    leader_infallibility_belief: float = 0.0      # 0.0-1.0
    mythology_acceptance: float = 0.0             # 0.0-1.0
    critical_thinking_suppression: float = 0.0    # 0.0-1.0
    loyalty_conditioning: float = 0.0             # 0.0-1.0
    
    # Exposure and conditioning
    leader_exposure_hours_daily: float = 0.0      # Hours of leader content per day
    mythology_reinforcement_events: List[str] = field(default_factory=list)
    loyalty_tests_completed: List[str] = field(default_factory=list)
    criticism_suppression_responses: List[str] = field(default_factory=list)
    
    # Psychological markers
    cognitive_dissonance_tolerance: float = 1.0   # Ability to hold contradictory beliefs
    reality_distortion_acceptance: float = 0.0    # Acceptance of false narratives
    group_identity_fusion: float = 0.0            # Merger of personal/group identity
    
    # Resistance and vulnerability
    independent_thought_resistance: float = 1.0   # Resistance to cult conditioning
    social_pressure_susceptibility: float = 0.5  # Vulnerability to peer pressure
    authority_deference_tendency: float = 0.5    # Natural authority deference
    
    # Timeline and progression
    cult_exposure_start_date: datetime = field(default_factory=datetime.now)
    devotion_milestones: List[Dict[str, Any]] = field(default_factory=list)
    backsliding_incidents: List[str] = field(default_factory=list)


@dataclass
class PersonalityMythologyOperation:
    """Operation to build strongman mythology and infallibility"""
    operation_id: str
    subject_id: str
    leader_identity: str
    mythology_technique: CultPersonalityTechnique
    
    # Mythology content
    narrative_content: str
    supporting_evidence: List[str] = field(default_factory=list)
    emotional_triggers: List[str] = field(default_factory=list)
    historical_comparisons: List[str] = field(default_factory=list)
    
    # Operation parameters
    repetition_frequency: int = 1  # Times per day
    duration_days: int = 30
    reinforcement_methods: List[str] = field(default_factory=list)
    
    # Effectiveness tracking
    mythology_acceptance_score: float = 0.0      # 0.0-1.0
    critical_thinking_suppression: float = 0.0   # 0.0-1.0
    emotional_attachment_level: float = 0.0      # 0.0-1.0
    
    # Resistance and countermeasures
    resistance_indicators: List[str] = field(default_factory=list)
    countermeasure_deployments: List[str] = field(default_factory=list)
    
    operation_start_date: datetime = field(default_factory=datetime.now)
    last_update: datetime = field(default_factory=datetime.now)


@dataclass
class LoyaltyTestOperation:
    """Operation to test and reinforce loyalty to strongman"""
    test_id: str
    subject_id: str
    leader_identity: str
    
    # Test parameters
    loyalty_test_type: str  # "sacrifice", "betrayal", "obedience", "contradiction"
    test_difficulty: float = 0.5  # 0.0-1.0
    stakes_level: str = "low"     # "low", "medium", "high", "extreme"
    
    # Test content
    loyalty_demand: str
    alternative_temptation: str = ""
    social_pressure_applied: bool = False
    consequences_for_failure: List[str] = field(default_factory=list)
    rewards_for_success: List[str] = field(default_factory=list)
    
    # Results
    test_completion_status: str = "pending"  # "pending", "passed", "failed", "partial"
    loyalty_score_change: float = 0.0       # Change in loyalty score
    resistance_behaviors: List[str] = field(default_factory=list)
    reinforcement_required: bool = False
    
    # Follow-up actions
    next_test_escalation: bool = False
    punishment_administered: List[str] = field(default_factory=list)
    reward_administered: List[str] = field(default_factory=list)
    
    test_date: datetime = field(default_factory=datetime.now)


class PsychologicalWarfareSystem:
    """
    GODMODULE PsyWar Core implementing advanced psychological warfare
    techniques for simulation, training, and counter-intelligence analysis
    """
    
    def __init__(self):
        self.subjects: Dict[str, SubjectProfile] = {}
        self.interrogation_sessions: Dict[str, InterrogationSession] = {}
        self.indoctrination_programs: Dict[str, IndoctrinationProgram] = {}
        self.operation_log: List[Dict[str, Any]] = []
        self.npc_dialogue_trees = self._initialize_dialogue_trees()
        self.manipulation_techniques = self._initialize_manipulation_techniques()
        
        # Mitnick Social Engineering Integration
        self.mitnick_trust_profiles: Dict[str, MitnickTrustProfile] = {}
        self.mitnick_authority_operations: Dict[str, MitnickAuthorityOperation] = {}
        self.mitnick_urgency_manipulations: Dict[str, MitnickUrgencyManipulation] = {}
        
        # ENHANCED: Strongman Cult of Personality Systems
        self.cult_personality_profiles: Dict[str, CultPersonalityProfile] = {}
        self.mythology_operations: Dict[str, PersonalityMythologyOperation] = {}
        self.loyalty_test_operations: Dict[str, LoyaltyTestOperation] = {}
        
        # Initialize Mitnick methodologies if available
        if MITNICK_INTEGRATION_AVAILABLE:
            self.mitnick_extractor = MitnickMethodologyExtractor()
            self.mitnick_techniques = self._load_mitnick_techniques()
        else:
            self.mitnick_extractor = None
            self.mitnick_techniques = {}
        
    def create_subject_profile(self, 
                             name: str,
                             baseline_metrics: Dict[str, float],
                             vulnerability_data: Optional[Dict[str, float]] = None) -> SubjectProfile:
        """
        Create psychological warfare subject profile
        """
        subject_id = self._generate_subject_id(name)
        
        vulnerability_data = vulnerability_data or {}
        
        subject = SubjectProfile(
            subject_id=subject_id,
            name=name,
            baseline_mental_state=baseline_metrics.copy(),
            current_mental_state=baseline_metrics.copy(),
            stress_tolerance=vulnerability_data.get('stress_tolerance', 0.5),
            loyalty_score=vulnerability_data.get('loyalty_score', 0.7),
            ideology_strength=vulnerability_data.get('ideology_strength', 0.6),
            memory_integrity=vulnerability_data.get('memory_integrity', 1.0),
            sleep_integrity=vulnerability_data.get('sleep_integrity', 1.0)
        )
        
        self.subjects[subject_id] = subject
        
        self._log_operation({
            'action': 'subject_profile_created',
            'subject_id': subject_id,
            'timestamp': datetime.now(),
            'name': name,
            'stress_tolerance': subject.stress_tolerance,
            'loyalty_score': subject.loyalty_score
        })
        
        return subject
    
    def analyze_defection_risk(self, 
                             subject_id: str,
                             stress_factors: Dict[str, float],
                             trust_factors: Dict[str, float],
                             exposure_factors: Dict[str, float]) -> Dict[str, Any]:
        """
        DefectionRisk_Analyzer_v1.3: Predict asset loyalty decay
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
            
        subject = self.subjects[subject_id]
        
        # Calculate weighted risk factors
        stress_score = sum(stress_factors.values()) / len(stress_factors) if stress_factors else 0
        trust_score = sum(trust_factors.values()) / len(trust_factors) if trust_factors else 0.7
        exposure_score = sum(exposure_factors.values()) / len(exposure_factors) if exposure_factors else 0
        
        # Defection risk formula
        defection_risk = (
            0.4 * stress_score +
            0.3 * (1.0 - trust_score) +
            0.2 * exposure_score +
            0.1 * (1.0 - subject.loyalty_score)
        )
        
        # Update subject loyalty
        loyalty_decay = defection_risk * 0.1
        subject.loyalty_score = max(0.0, subject.loyalty_score - loyalty_decay)
        
        # Determine risk level
        if defection_risk >= 0.8:
            risk_level = "critical"
            recommended_actions = [
                "Immediate handler intervention required",
                "Consider asset extraction",
                "Deploy loyalty reinforcement protocols",
                "Monitor for active betrayal indicators"
            ]
        elif defection_risk >= 0.6:
            risk_level = "high"
            recommended_actions = [
                "Increase surveillance on asset",
                "Deploy psychological reinforcement",
                "Prepare contingency plans",
                "Reduce sensitive information exposure"
            ]
        elif defection_risk >= 0.4:
            risk_level = "moderate"
            recommended_actions = [
                "Enhanced monitoring protocols",
                "Regular psychological check-ins",
                "Stress reduction interventions"
            ]
        else:
            risk_level = "low"
            recommended_actions = ["Continue normal operations"]
            
        # Add to subject's collapse indicators if high risk
        if defection_risk >= 0.6:
            subject.collapse_indicators.extend([
                f"High defection risk detected: {defection_risk:.2f}",
                f"Loyalty degraded to: {subject.loyalty_score:.2f}"
            ])
            
        analysis_result = {
            'subject_id': subject_id,
            'defection_risk': defection_risk,
            'risk_level': risk_level,
            'current_loyalty': subject.loyalty_score,
            'stress_score': stress_score,
            'trust_score': trust_score,
            'exposure_score': exposure_score,
            'recommended_actions': recommended_actions,
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        self._log_operation({
            'action': 'defection_risk_analyzed',
            'subject_id': subject_id,
            'timestamp': datetime.now(),
            'defection_risk': defection_risk,
            'risk_level': risk_level,
            'loyalty_score': subject.loyalty_score
        })
        
        return analysis_result
    
    def execute_sleep_disruption(self, 
                               subject_id: str,
                               disruption_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sleep_Disruptor_v2.0: Sleep cycle fracture engine
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
            
        subject = self.subjects[subject_id]
        
        # Extract parameters
        sleep_window_accuracy = disruption_params.get('sleep_window_accuracy', 100)  # 0-100
        interruption_rate_24h = disruption_params.get('interruption_rate_24h', 0)
        timezone_drift = disruption_params.get('timezone_drift', 0)
        emotional_wakeup_intensity = disruption_params.get('emotional_wakeup_intensity', 0)  # 0-100
        
        # Calculate sleep integrity score
        sleep_integrity_score = (
            0.4 * (100 - sleep_window_accuracy) +
            0.3 * interruption_rate_24h +
            0.2 * timezone_drift +
            0.1 * emotional_wakeup_intensity
        )
        
        # Update subject's sleep integrity
        subject.sleep_integrity = max(0.0, 1.0 - (sleep_integrity_score / 100))
        
        # Determine cognitive effects
        cognitive_effects = []
        if sleep_integrity_score > 75:
            cognitive_effects.extend([
                "Cognitive function degraded",
                "Hallucination risk sequence triggered",
                "Decision-making impairment",
                "Memory consolidation disrupted"
            ])
            subject.current_mental_state['cognitive_function'] = max(0.0, 
                subject.current_mental_state.get('cognitive_function', 1.0) - 0.3)
        elif sleep_integrity_score > 50:
            cognitive_effects.extend([
                "Attention span reduced",
                "Emotional regulation compromised",
                "Increased suggestibility"
            ])
            subject.current_mental_state['cognitive_function'] = max(0.0,
                subject.current_mental_state.get('cognitive_function', 1.0) - 0.15)
        
        # Generate disruption schedule
        disruption_schedule = self._generate_sleep_disruption_schedule(
            interruption_rate_24h, emotional_wakeup_intensity
        )
        
        result = {
            'subject_id': subject_id,
            'sleep_integrity_score': sleep_integrity_score,
            'sleep_integrity_remaining': subject.sleep_integrity,
            'cognitive_effects': cognitive_effects,
            'disruption_schedule': disruption_schedule,
            'psychological_impact': {
                'stress_increase': sleep_integrity_score * 0.01,
                'loyalty_impact': -sleep_integrity_score * 0.005,
                'suggestibility_increase': sleep_integrity_score * 0.008
            },
            'execution_timestamp': datetime.now().isoformat()
        }
        
        # Add to active operations
        if PsyWarOperation.SLEEP_DISRUPTION not in subject.active_operations:
            subject.active_operations.append(PsyWarOperation.SLEEP_DISRUPTION)
            
        self._log_operation({
            'action': 'sleep_disruption_executed',
            'subject_id': subject_id,
            'timestamp': datetime.now(),
            'sleep_integrity_score': sleep_integrity_score,
            'sleep_integrity_remaining': subject.sleep_integrity,
            'cognitive_effects_count': len(cognitive_effects)
        })
        
        return result
    
    def conduct_interrogation_session(self, 
                                    subject_id: str,
                                    session_params: Dict[str, Any]) -> InterrogationSession:
        """
        InterroCollapseSim: Interrogation collapse tree simulation
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
            
        subject = self.subjects[subject_id]
        session_id = self._generate_session_id()
        
        # Extract session parameters
        techniques = session_params.get('techniques', ['isolation', 'repetitive_questioning'])
        duration = session_params.get('duration_minutes', 60)
        
        # Simulate interrogation phases
        phases = [
            {'phase': 'isolation', 'duration': 0.3},
            {'phase': 'shock_language', 'duration': 0.2},
            {'phase': 'erosion', 'duration': 0.3},
            {'phase': 'emotional_pivot', 'duration': 0.2}
        ]
        
        response_times = []
        emotional_indicators = []
        current_stage = CollapseStage.BASELINE
        
        # Simulate each phase
        for phase in phases:
            phase_duration = int(duration * phase['duration'])
            phase_results = self._simulate_interrogation_phase(
                subject, phase['phase'], phase_duration, techniques
            )
            
            response_times.extend(phase_results['response_times'])
            emotional_indicators.extend(phase_results['emotional_indicators'])
            current_stage = phase_results['collapse_stage']
            
        # Calculate breakthrough probability
        stress_factor = 1.0 - subject.stress_tolerance
        loyalty_factor = 1.0 - subject.loyalty_score
        technique_effectiveness = len(techniques) * 0.1
        
        breakthrough_probability = (stress_factor + loyalty_factor + technique_effectiveness) / 3
        breakthrough_achieved = random.random() < breakthrough_probability
        
        # Create session record
        session = InterrogationSession(
            session_id=session_id,
            subject_id=subject_id,
            start_time=datetime.now(),
            duration_minutes=duration,
            techniques_used=techniques,
            response_times=response_times,
            emotional_indicators=emotional_indicators,
            collapse_stage=current_stage,
            breakthrough_achieved=breakthrough_achieved
        )
        
        self.interrogation_sessions[session_id] = session
        
        # Update subject state
        if breakthrough_achieved:
            subject.loyalty_score *= 0.7  # Significant loyalty reduction
            subject.current_mental_state['cooperation'] = min(1.0, 
                subject.current_mental_state.get('cooperation', 0.3) + 0.4)
                
        # Add to active operations
        if PsyWarOperation.INTERROGATION_COLLAPSE not in subject.active_operations:
            subject.active_operations.append(PsyWarOperation.INTERROGATION_COLLAPSE)
            
        self._log_operation({
            'action': 'interrogation_session_conducted',
            'subject_id': subject_id,
            'session_id': session_id,
            'timestamp': datetime.now(),
            'duration_minutes': duration,
            'techniques_count': len(techniques),
            'breakthrough_achieved': breakthrough_achieved,
            'collapse_stage': current_stage.value
        })
        
        return session
    
    def execute_memory_manipulation(self, 
                                  subject_id: str,
                                  manipulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        False Memory Installer v1.2: Narrative override and memory replacement
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
            
        subject = self.subjects[subject_id]
        
        real_memory = manipulation_data.get('real_memory', '')
        injected_memory = manipulation_data.get('injected_memory', '')
        installation_methods = manipulation_data.get('installation_methods', [])
        
        # Calculate installation success probability
        memory_vulnerability = 1.0 - subject.memory_integrity
        sleep_disruption_factor = 1.0 - subject.sleep_integrity
        method_effectiveness = len(installation_methods) * 0.15
        
        installation_probability = min(0.9, 
            memory_vulnerability * 0.4 + 
            sleep_disruption_factor * 0.4 + 
            method_effectiveness
        )
        
        installation_success = random.random() < installation_probability
        
        if installation_success:
            # Degrade memory integrity
            subject.memory_integrity = max(0.0, subject.memory_integrity - 0.2)
            
            # Update memory state
            if subject.memory_integrity < 0.3:
                memory_state = MemoryState.REPLACED
            elif subject.memory_integrity < 0.6:
                memory_state = MemoryState.CORRUPTED
            else:
                memory_state = MemoryState.FRAGMENTED
        else:
            memory_state = MemoryState.INTACT
            
        # Generate memory installation timeline
        installation_timeline = []
        for i, method in enumerate(installation_methods):
            installation_timeline.append({
                'day': i + 1,
                'method': method,
                'effectiveness': random.uniform(0.4, 0.9)
            })
            
        result = {
            'subject_id': subject_id,
            'real_memory': real_memory,
            'injected_memory': injected_memory,
            'installation_success': installation_success,
            'installation_probability': installation_probability,
            'memory_state': memory_state.value,
            'memory_integrity_remaining': subject.memory_integrity,
            'installation_timeline': installation_timeline,
            'psychological_impact': {
                'identity_confusion': installation_success,
                'reality_distortion': subject.memory_integrity < 0.5,
                'handler_dependency_increase': installation_success
            },
            'execution_timestamp': datetime.now().isoformat()
        }
        
        # Add to manipulation history
        subject.manipulation_history.append({
            'type': 'memory_manipulation',
            'timestamp': datetime.now(),
            'real_memory': real_memory,
            'injected_memory': injected_memory,
            'success': installation_success
        })
        
        # Add to active operations
        if PsyWarOperation.MEMORY_MANIPULATION not in subject.active_operations:
            subject.active_operations.append(PsyWarOperation.MEMORY_MANIPULATION)
            
        self._log_operation({
            'action': 'memory_manipulation_executed',
            'subject_id': subject_id,
            'timestamp': datetime.now(),
            'installation_success': installation_success,
            'memory_state': memory_state.value,
            'memory_integrity': subject.memory_integrity
        })
        
        return result
    
    def initiate_indoctrination_program(self, 
                                      subject_id: str,
                                      target_ideology: str,
                                      program_params: Dict[str, Any]) -> IndoctrinationProgram:
        """
        MKLite Indoctrination Chain: 3-stage ideology replacement
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
            
        program_id = self._generate_program_id()
        
        program = IndoctrinationProgram(
            program_id=program_id,
            subject_id=subject_id,
            target_ideology=target_ideology,
            current_phase=IndoctrinationPhase.DESTABILIZATION,
            days_active=0
        )
        
        self.indoctrination_programs[program_id] = program
        
        # Add to subject's active operations
        subject = self.subjects[subject_id]
        if PsyWarOperation.INDOCTRINATION not in subject.active_operations:
            subject.active_operations.append(PsyWarOperation.INDOCTRINATION)
            
        self._log_operation({
            'action': 'indoctrination_program_initiated',
            'subject_id': subject_id,
            'program_id': program_id,
            'timestamp': datetime.now(),
            'target_ideology': target_ideology
        })
        
        return program
    
    def advance_indoctrination_program(self, 
                                     program_id: str,
                                     daily_interactions: List[str]) -> Dict[str, Any]:
        """
        Advance indoctrination program by one day
        """
        if program_id not in self.indoctrination_programs:
            raise ValueError(f"Program {program_id} not found")
            
        program = self.indoctrination_programs[program_id]
        subject = self.subjects[program.subject_id]
        
        program.days_active += 1
        
        # Determine current phase effects
        phase_effects = self._process_indoctrination_phase(
            program, subject, daily_interactions
        )
        
        # Check for phase advancement
        if self._should_advance_indoctrination_phase(program, subject):
            if program.current_phase == IndoctrinationPhase.DESTABILIZATION:
                program.current_phase = IndoctrinationPhase.REPLACEMENT
            elif program.current_phase == IndoctrinationPhase.REPLACEMENT:
                program.current_phase = IndoctrinationPhase.SOLIDIFICATION
                
        # Calculate compliance score
        baseline_ideology = subject.ideology_strength
        resistance_level = len(program.resistance_indicators)
        phase_factor = {
            IndoctrinationPhase.DESTABILIZATION: 0.2,
            IndoctrinationPhase.REPLACEMENT: 0.5,
            IndoctrinationPhase.SOLIDIFICATION: 0.8
        }[program.current_phase]
        
        program.compliance_score = min(1.0, 
            (1.0 - baseline_ideology) * 0.5 + 
            phase_factor * 0.4 + 
            (10 - resistance_level) * 0.01
        )
        
        result = {
            'program_id': program_id,
            'subject_id': program.subject_id,
            'days_active': program.days_active,
            'current_phase': program.current_phase.value,
            'compliance_score': program.compliance_score,
            'phase_effects': phase_effects,
            'resistance_indicators': program.resistance_indicators,
            'phase_advancement': program.current_phase != IndoctrinationPhase.DESTABILIZATION or program.days_active == 1,
            'recommended_next_actions': self._get_indoctrination_recommendations(program, subject)
        }
        
        self._log_operation({
            'action': 'indoctrination_program_advanced',
            'program_id': program_id,
            'subject_id': program.subject_id,
            'timestamp': datetime.now(),
            'days_active': program.days_active,
            'current_phase': program.current_phase.value,
            'compliance_score': program.compliance_score
        })
        
        return result
    
    def get_npc_dialogue_script(self, 
                              operation_type: PsyWarOperation,
                              subject_state: Dict[str, Any]) -> List[str]:
        """
        Generate NPC dialogue scripts based on operation type and subject state
        """
        if operation_type not in self.npc_dialogue_trees:
            return ["Standard operational dialogue"]
            
        dialogue_tree = self.npc_dialogue_trees[operation_type]
        
        # Select appropriate dialogue based on subject state
        stress_level = subject_state.get('stress_level', 0.5)
        loyalty_level = subject_state.get('loyalty_level', 0.7)
        compliance = subject_state.get('compliance', 0.3)
        
        if stress_level > 0.8:
            return dialogue_tree.get('high_stress', dialogue_tree['default'])
        elif loyalty_level < 0.3:
            return dialogue_tree.get('low_loyalty', dialogue_tree['default'])
        elif compliance > 0.7:
            return dialogue_tree.get('high_compliance', dialogue_tree['default'])
        else:
            return dialogue_tree['default']
    
    def generate_psywar_report(self, subject_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive psychological warfare status report
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
            
        subject = self.subjects[subject_id]
        
        # Gather all related data
        interrogation_sessions = [s for s in self.interrogation_sessions.values() 
                                if s.subject_id == subject_id]
        indoctrination_programs = [p for p in self.indoctrination_programs.values() 
                                 if p.subject_id == subject_id]
        
        # Calculate overall effectiveness
        overall_effectiveness = self._calculate_overall_psywar_effectiveness(subject)
        
        report = {
            'subject_id': subject_id,
            'subject_name': subject.name,
            'report_timestamp': datetime.now().isoformat(),
            
            # Current status
            'current_status': {
                'loyalty_score': subject.loyalty_score,
                'memory_integrity': subject.memory_integrity,
                'sleep_integrity': subject.sleep_integrity,
                'stress_tolerance': subject.stress_tolerance,
                'ideology_strength': subject.ideology_strength,
                'mental_state': subject.current_mental_state
            },
            
            # Active operations
            'active_operations': [op.value for op in subject.active_operations],
            'collapse_indicators': subject.collapse_indicators,
            
            # Historical data
            'interrogation_sessions_count': len(interrogation_sessions),
            'indoctrination_programs_count': len(indoctrination_programs),
            'manipulation_events_count': len(subject.manipulation_history),
            
            # Effectiveness assessment
            'overall_effectiveness': overall_effectiveness,
            'psychological_vulnerability': 1.0 - subject.stress_tolerance,
            'operational_control_level': self._calculate_control_level(subject),
            
            # Recommendations
            'recommended_operations': self._recommend_next_operations(subject),
            'risk_factors': self._identify_risk_factors(subject),
            'success_probability': overall_effectiveness
        }
        
        self._log_operation({
            'action': 'psywar_report_generated',
            'subject_id': subject_id,
            'timestamp': datetime.now(),
            'overall_effectiveness': overall_effectiveness,
            'active_operations_count': len(subject.active_operations)
        })
        
        return report
    
    # ==========================================
    # MITNICK SOCIAL ENGINEERING METHODS
    # ==========================================
    
    def execute_mitnick_trust_building(self, 
                                     subject_id: str,
                                     trust_building_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Mitnick trust building through repeated contact manipulation
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        subject = self.subjects[subject_id]
        
        # Initialize or update trust profile
        if subject_id not in self.mitnick_trust_profiles:
            self.mitnick_trust_profiles[subject_id] = MitnickTrustProfile(
                subject_id=subject_id,
                trust_level=MitnickTrustLevel.STRANGER,
                trust_score=0.1
            )
        
        trust_profile = self.mitnick_trust_profiles[subject_id]
        
        # Extract parameters
        contact_type = trust_building_params.get('contact_type', 'business_inquiry')
        personal_reference = trust_building_params.get('personal_reference', '')
        shared_context = trust_building_params.get('shared_context', '')
        follow_up_timing = trust_building_params.get('follow_up_timing', 24)  # hours
        
        # Process trust building contact
        contact_record = {
            'timestamp': datetime.now(),
            'contact_type': contact_type,
            'personal_reference': personal_reference,
            'shared_context': shared_context,
            'trust_increase': 0.0
        }
        
        # Calculate trust increase based on contact quality
        trust_increase = 0.0
        
        if personal_reference:
            trust_increase += 0.15
            trust_profile.personal_information[f"reference_{len(trust_profile.contact_history)}"] = personal_reference
        
        if shared_context:
            trust_increase += 0.2
            trust_profile.relationship_context = shared_context
        
        # Apply psychological principles
        if len(trust_profile.contact_history) > 0:
            # Repeated contact increases familiarity
            trust_increase += 0.1
        
        if follow_up_timing <= 48:
            # Timely follow-up increases perceived reliability
            trust_increase += 0.05
        
        # Determine trust vulnerabilities exploited
        vulnerabilities = []
        if trust_increase > 0.2:
            vulnerabilities.extend(['personal_connection', 'professional_context'])
        if follow_up_timing <= 24:
            vulnerabilities.append('reliability_perception')
        
        trust_profile.vulnerability_exploited.extend(vulnerabilities)
        
        # Update trust score
        trust_profile.trust_score = min(1.0, trust_profile.trust_score + trust_increase)
        contact_record['trust_increase'] = trust_increase
        trust_profile.contact_history.append(contact_record)
        
        # Update trust level based on score
        if trust_profile.trust_score >= 0.8:
            trust_profile.trust_level = MitnickTrustLevel.TRUSTED_AUTHORITY
        elif trust_profile.trust_score >= 0.6:
            trust_profile.trust_level = MitnickTrustLevel.FRIEND
        elif trust_profile.trust_score >= 0.4:
            trust_profile.trust_level = MitnickTrustLevel.COLLEAGUE
        elif trust_profile.trust_score >= 0.2:
            trust_profile.trust_level = MitnickTrustLevel.ACQUAINTANCE
        
        # Determine if rapport is established
        if trust_profile.trust_score >= 0.5:
            trust_profile.established_rapport = True
        
        # Update subject's psychological state
        if PsyWarOperation.MITNICK_TRUST_BUILDING not in subject.active_operations:
            subject.active_operations.append(PsyWarOperation.MITNICK_TRUST_BUILDING)
        
        # Log operation
        self._log_operation({
            'action': 'mitnick_trust_building_executed',
            'subject_id': subject_id,
            'timestamp': datetime.now(),
            'trust_score': trust_profile.trust_score,
            'trust_level': trust_profile.trust_level.value,
            'vulnerabilities_exploited': vulnerabilities
        })
        
        return {
            'subject_id': subject_id,
            'trust_score': trust_profile.trust_score,
            'trust_level': trust_profile.trust_level.value,
            'rapport_established': trust_profile.established_rapport,
            'contact_count': len(trust_profile.contact_history),
            'vulnerabilities_exploited': vulnerabilities,
            'trust_increase': trust_increase,
            'recommended_next_contact': self._recommend_next_trust_contact(trust_profile)
        }
    
    def execute_mitnick_authority_exploitation(self, 
                                             subject_id: str,
                                             authority_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Mitnick authority figure impersonation and exploitation
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        subject = self.subjects[subject_id]
        
        # Extract parameters
        authority_type_str = authority_params.get('authority_type', 'technical_expert')
        claimed_position = authority_params.get('claimed_position', 'Senior Technical Consultant')
        validation_method = authority_params.get('validation_method', 'corporate_directory')
        urgency_level = authority_params.get('urgency_level', 'moderate')
        
        # Create authority operation
        operation_id = self._generate_operation_id("AUTH")
        authority_type = MitnickAuthorityType(authority_type_str)
        
        authority_op = MitnickAuthorityOperation(
            operation_id=operation_id,
            subject_id=subject_id,
            authority_type=authority_type,
            claimed_position=claimed_position,
            authority_validation_method=validation_method
        )
        
        self.mitnick_authority_operations[operation_id] = authority_op
        
        # Calculate compliance probability based on subject's traits
        compliance_probability = 0.5  # Base probability
        
        # Adjust based on authority type
        authority_effectiveness = {
            MitnickAuthorityType.SECURITY_OFFICER: 0.8,
            MitnickAuthorityType.CORPORATE_EXECUTIVE: 0.7,
            MitnickAuthorityType.IT_ADMINISTRATOR: 0.6,
            MitnickAuthorityType.COMPLIANCE_AUDITOR: 0.75,
            MitnickAuthorityType.TECHNICAL_EXPERT: 0.65,
            MitnickAuthorityType.HELP_DESK: 0.4,
            MitnickAuthorityType.VENDOR_REPRESENTATIVE: 0.3
        }
        
        compliance_probability *= authority_effectiveness.get(authority_type, 0.5)
        
        # Adjust based on subject's stress tolerance (lower tolerance = higher compliance)
        compliance_probability += (1.0 - subject.stress_tolerance) * 0.3
        
        # Apply urgency multiplier
        urgency_multipliers = {
            'low': 1.0,
            'moderate': 1.2,
            'high': 1.4,
            'critical': 1.6,
            'emergency': 1.8
        }
        compliance_probability *= urgency_multipliers.get(urgency_level, 1.0)
        
        # Determine if compliance is achieved
        compliance_achieved = random.random() < min(0.95, compliance_probability)
        authority_op.compliance_achieved = compliance_achieved
        
        # Track psychological pressure applied
        pressure_techniques = []
        if urgency_level in ['high', 'critical', 'emergency']:
            pressure_techniques.extend(['time_pressure', 'consequence_escalation'])
        if authority_type in [MitnickAuthorityType.SECURITY_OFFICER, MitnickAuthorityType.COMPLIANCE_AUDITOR]:
            pressure_techniques.extend(['policy_violation', 'audit_requirement'])
        if not compliance_achieved:
            pressure_techniques.append('authority_escalation')
            
        authority_op.psychological_pressure_applied = pressure_techniques
        
        # Track resistance if encountered
        if not compliance_achieved:
            resistance_indicators = []
            if subject.stress_tolerance > 0.7:
                resistance_indicators.append('high_stress_tolerance')
            if random.random() < 0.3:
                resistance_indicators.append('verification_request')
            if random.random() < 0.2:
                resistance_indicators.append('escalation_to_supervisor')
            authority_op.resistance_encountered = resistance_indicators
        
        # Update subject state
        if compliance_achieved:
            # Reduce subject's resistance to authority
            subject.current_mental_state['authority_resistance'] = max(0.0,
                subject.current_mental_state.get('authority_resistance', 0.5) - 0.2)
        else:
            # Increase subject's suspicion of authority claims
            subject.current_mental_state['authority_suspicion'] = min(1.0,
                subject.current_mental_state.get('authority_suspicion', 0.3) + 0.15)
        
        # Add to active operations
        if PsyWarOperation.MITNICK_AUTHORITY_EXPLOITATION not in subject.active_operations:
            subject.active_operations.append(PsyWarOperation.MITNICK_AUTHORITY_EXPLOITATION)
        
        # Log operation
        self._log_operation({
            'action': 'mitnick_authority_exploitation_executed',
            'subject_id': subject_id,
            'operation_id': operation_id,
            'timestamp': datetime.now(),
            'authority_type': authority_type.value,
            'compliance_achieved': compliance_achieved,
            'compliance_probability': compliance_probability
        })
        
        return {
            'operation_id': operation_id,
            'subject_id': subject_id,
            'authority_type': authority_type.value,
            'claimed_position': claimed_position,
            'compliance_achieved': compliance_achieved,
            'compliance_probability': compliance_probability,
            'psychological_pressure_applied': pressure_techniques,
            'resistance_encountered': authority_op.resistance_encountered,
            'recommended_follow_up': self._recommend_authority_follow_up(authority_op, compliance_achieved)
        }
    
    def execute_mitnick_urgency_pressure(self, 
                                       subject_id: str,
                                       urgency_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Mitnick urgency pressure and time constraint manipulation
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        subject = self.subjects[subject_id]
        
        # Extract parameters
        urgency_level_str = urgency_params.get('urgency_level', 'moderate')
        time_pressure_narrative = urgency_params.get('narrative', 'System maintenance window closing soon')
        deadline_hours = urgency_params.get('deadline_hours', 2)
        consequences = urgency_params.get('consequences', ['service_disruption', 'security_vulnerability'])
        
        # Create urgency manipulation
        manipulation_id = self._generate_operation_id("URG")
        urgency_level = MitnickUrgencyLevel(urgency_level_str)
        
        urgency_manipulation = MitnickUrgencyManipulation(
            manipulation_id=manipulation_id,
            subject_id=subject_id,
            urgency_level=urgency_level,
            time_pressure_narrative=time_pressure_narrative,
            consequences_threatened=consequences,
            compliance_deadline=datetime.now() + timedelta(hours=deadline_hours)
        )
        
        self.mitnick_urgency_manipulations[manipulation_id] = urgency_manipulation
        
        # Calculate decision quality degradation
        urgency_impact = {
            MitnickUrgencyLevel.LOW: 0.1,
            MitnickUrgencyLevel.MODERATE: 0.25,
            MitnickUrgencyLevel.HIGH: 0.4,
            MitnickUrgencyLevel.CRITICAL: 0.6,
            MitnickUrgencyLevel.EMERGENCY: 0.8
        }
        
        base_degradation = urgency_impact.get(urgency_level, 0.25)
        
        # Adjust based on subject's stress tolerance
        stress_factor = 1.0 + (1.0 - subject.stress_tolerance)
        decision_degradation = min(0.9, base_degradation * stress_factor)
        
        urgency_manipulation.decision_quality_degradation = decision_degradation
        
        # Track stress indicators
        stress_indicators = []
        if decision_degradation > 0.6:
            stress_indicators.extend(['panic_response', 'rushed_decision_making', 'reduced_verification'])
        elif decision_degradation > 0.4:
            stress_indicators.extend(['elevated_stress', 'time_pressure_anxiety'])
        elif decision_degradation > 0.2:
            stress_indicators.extend(['mild_concern', 'accelerated_response'])
        
        urgency_manipulation.stress_indicators = stress_indicators
        
        # Update subject's mental state
        subject.current_mental_state['decision_quality'] = max(0.0,
            subject.current_mental_state.get('decision_quality', 1.0) - decision_degradation)
        subject.current_mental_state['time_pressure_stress'] = min(1.0,
            subject.current_mental_state.get('time_pressure_stress', 0.0) + base_degradation)
        
        # Reduce stress tolerance temporarily
        if decision_degradation > 0.4:
            subject.stress_tolerance = max(0.0, subject.stress_tolerance - 0.1)
        
        # Add to active operations
        if PsyWarOperation.MITNICK_URGENCY_PRESSURE not in subject.active_operations:
            subject.active_operations.append(PsyWarOperation.MITNICK_URGENCY_PRESSURE)
        
        # Log operation
        self._log_operation({
            'action': 'mitnick_urgency_pressure_executed',
            'subject_id': subject_id,
            'manipulation_id': manipulation_id,
            'timestamp': datetime.now(),
            'urgency_level': urgency_level.value,
            'decision_degradation': decision_degradation,
            'deadline_hours': deadline_hours
        })
        
        return {
            'manipulation_id': manipulation_id,
            'subject_id': subject_id,
            'urgency_level': urgency_level.value,
            'decision_quality_degradation': decision_degradation,
            'stress_indicators': stress_indicators,
            'time_remaining_hours': deadline_hours,
            'consequences_threatened': consequences,
            'psychological_impact': {
                'stress_increase': base_degradation,
                'decision_quality_reduction': decision_degradation,
                'verification_likelihood_reduction': decision_degradation * 0.8
            },
            'recommended_exploitation': self._recommend_urgency_exploitation(urgency_manipulation)
        }
    
    def execute_mitnick_information_validation(self, 
                                             subject_id: str,
                                             validation_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Mitnick information validation attack to build credibility
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        subject = self.subjects[subject_id]
        
        # Extract parameters
        known_information = validation_params.get('known_information', {})
        validation_request = validation_params.get('validation_request', 'account_verification')
        authority_context = validation_params.get('authority_context', 'security_audit')
        
        # Calculate validation attack effectiveness
        knowledge_accuracy = len(known_information) * 0.2  # Each piece of info adds 20% credibility
        knowledge_specificity = sum(1 for info in known_information.values() if len(info) > 10) * 0.15
        
        credibility_score = min(0.95, knowledge_accuracy + knowledge_specificity)
        
        # Determine if validation attack succeeds
        validation_success = random.random() < credibility_score
        
        # Update subject trust and compliance
        if validation_success:
            # Increase trust in attacker due to apparent insider knowledge
            trust_increase = credibility_score * 0.3
            subject.current_mental_state['attacker_credibility'] = min(1.0,
                subject.current_mental_state.get('attacker_credibility', 0.0) + trust_increase)
            
            # Reduce verification tendency
            subject.current_mental_state['verification_tendency'] = max(0.0,
                subject.current_mental_state.get('verification_tendency', 0.7) - credibility_score * 0.2)
        
        result = {
            'subject_id': subject_id,
            'validation_success': validation_success,
            'credibility_score': credibility_score,
            'known_information_count': len(known_information),
            'validation_request': validation_request,
            'authority_context': authority_context,
            'psychological_impact': {
                'credibility_increase': credibility_score if validation_success else 0.0,
                'verification_reduction': credibility_score * 0.2 if validation_success else 0.0,
                'trust_establishment': validation_success
            }
        }
        
        # Log operation
        self._log_operation({
            'action': 'mitnick_information_validation_executed',
            'subject_id': subject_id,
            'timestamp': datetime.now(),
            'validation_success': validation_success,
            'credibility_score': credibility_score
        })
        
        return result
    
    def generate_mitnick_manipulation_report(self, subject_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive Mitnick social engineering manipulation report
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        subject = self.subjects[subject_id]
        
        # Gather Mitnick-specific data
        trust_profile = self.mitnick_trust_profiles.get(subject_id)
        authority_operations = [op for op in self.mitnick_authority_operations.values() 
                              if op.subject_id == subject_id]
        urgency_manipulations = [manip for manip in self.mitnick_urgency_manipulations.values() 
                               if manip.subject_id == subject_id]
        
        # Calculate overall Mitnick manipulation effectiveness
        mitnick_effectiveness = 0.0
        techniques_used = []
        
        if trust_profile:
            mitnick_effectiveness += trust_profile.trust_score * 0.3
            techniques_used.append('trust_building')
        
        if authority_operations:
            authority_success_rate = sum(1 for op in authority_operations if op.compliance_achieved) / len(authority_operations)
            mitnick_effectiveness += authority_success_rate * 0.25
            techniques_used.append('authority_exploitation')
        
        if urgency_manipulations:
            avg_decision_degradation = sum(m.decision_quality_degradation for m in urgency_manipulations) / len(urgency_manipulations)
            mitnick_effectiveness += avg_decision_degradation * 0.2
            techniques_used.append('urgency_pressure')
        
        # Add base psychological state factors
        attacker_credibility = subject.current_mental_state.get('attacker_credibility', 0.0)
        verification_weakness = 1.0 - subject.current_mental_state.get('verification_tendency', 0.7)
        
        mitnick_effectiveness += attacker_credibility * 0.15 + verification_weakness * 0.1
        
        # Determine vulnerability level
        if mitnick_effectiveness >= 0.8:
            vulnerability_level = "CRITICAL"
        elif mitnick_effectiveness >= 0.6:
            vulnerability_level = "HIGH"
        elif mitnick_effectiveness >= 0.4:
            vulnerability_level = "MODERATE"
        else:
            vulnerability_level = "LOW"
        
        report = {
            'subject_id': subject_id,
            'subject_name': subject.name,
            'report_timestamp': datetime.now().isoformat(),
            'mitnick_manipulation_effectiveness': mitnick_effectiveness,
            'vulnerability_level': vulnerability_level,
            'techniques_used': techniques_used,
            
            # Trust analysis
            'trust_analysis': {
                'trust_score': trust_profile.trust_score if trust_profile else 0.0,
                'trust_level': trust_profile.trust_level.value if trust_profile else 'stranger',
                'rapport_established': trust_profile.established_rapport if trust_profile else False,
                'contact_count': len(trust_profile.contact_history) if trust_profile else 0
            } if trust_profile else None,
            
            # Authority exploitation analysis
            'authority_analysis': {
                'operations_count': len(authority_operations),
                'success_rate': sum(1 for op in authority_operations if op.compliance_achieved) / len(authority_operations) if authority_operations else 0.0,
                'most_effective_authority': max(authority_operations, key=lambda op: 1 if op.compliance_achieved else 0).authority_type.value if authority_operations else None
            } if authority_operations else None,
            
            # Urgency manipulation analysis
            'urgency_analysis': {
                'manipulations_count': len(urgency_manipulations),
                'average_decision_degradation': sum(m.decision_quality_degradation for m in urgency_manipulations) / len(urgency_manipulations) if urgency_manipulations else 0.0,
                'stress_indicators_total': sum(len(m.stress_indicators) for m in urgency_manipulations)
            } if urgency_manipulations else None,
            
            # Current psychological state
            'psychological_state': {
                'attacker_credibility': attacker_credibility,
                'verification_tendency': subject.current_mental_state.get('verification_tendency', 0.7),
                'authority_resistance': subject.current_mental_state.get('authority_resistance', 0.5),
                'time_pressure_stress': subject.current_mental_state.get('time_pressure_stress', 0.0)
            },
            
            # Recommendations
            'recommended_mitnick_techniques': self._recommend_next_mitnick_techniques(subject, mitnick_effectiveness),
            'countermeasure_priorities': self._identify_mitnick_countermeasures(subject, techniques_used)
        }
        
        return report
    
    def _load_mitnick_techniques(self) -> Dict[str, Any]:
        """Load Mitnick techniques from extractor if available"""
        if not self.mitnick_extractor:
            return {}
        
        try:
            techniques = {}
            for technique_name in ['trust_building_repeated', 'authority_impersonation', 'technical_problem_pretext']:
                technique = self.mitnick_extractor.extract_technique(technique_name)
                if technique:
                    techniques[technique_name] = {
                        'description': technique.description,
                        'psychological_principle': technique.psychological_principle.value,
                        'attack_phases': [phase.value for phase in technique.attack_phases],
                        'effectiveness_score': technique.effectiveness_score
                    }
            return techniques
        except Exception:
            return {}
    
    def _recommend_next_trust_contact(self, trust_profile: MitnickTrustProfile) -> Dict[str, Any]:
        """Recommend next trust building contact strategy"""
        if trust_profile.trust_score < 0.3:
            return {
                'timing': '24-48 hours',
                'approach': 'professional_follow_up',
                'content': 'Reference previous conversation, offer assistance'
            }
        elif trust_profile.trust_score < 0.6:
            return {
                'timing': '12-24 hours',
                'approach': 'helpful_resource_sharing',
                'content': 'Provide valuable information, establish expertise'
            }
        else:
            return {
                'timing': '4-12 hours',
                'approach': 'direct_request',
                'content': 'Leverage established trust for specific requests'
            }
    
    def _recommend_authority_follow_up(self, authority_op: MitnickAuthorityOperation, compliance_achieved: bool) -> List[str]:
        """Recommend follow-up actions for authority exploitation"""
        if compliance_achieved:
            return [
                "Escalate requests while authority credibility remains high",
                "Use success to establish ongoing relationship",
                "Document compliance patterns for future operations"
            ]
        else:
            return [
                "Investigate resistance factors and adjust approach",
                "Consider alternative authority figures or validation methods",
                "Implement additional credibility establishment techniques"
            ]
    
    def _recommend_urgency_exploitation(self, urgency_manipulation: MitnickUrgencyManipulation) -> List[str]:
        """Recommend how to exploit urgency-induced decision degradation"""
        recommendations = []
        
        if urgency_manipulation.decision_quality_degradation > 0.6:
            recommendations.extend([
                "Capitalize on reduced verification tendency",
                "Present complex requests during peak stress",
                "Use technical language to further overwhelm decision-making"
            ])
        elif urgency_manipulation.decision_quality_degradation > 0.3:
            recommendations.extend([
                "Introduce additional time pressure elements",
                "Escalate consequences to increase urgency",
                "Request immediate action while stress is elevated"
            ])
        else:
            recommendations.extend([
                "Increase urgency level and consequence severity",
                "Add authority figure pressure to compound effects",
                "Shorten deadline to intensify time pressure"
            ])
        
        return recommendations
    
    def _recommend_next_mitnick_techniques(self, subject: SubjectProfile, current_effectiveness: float) -> List[str]:
        """Recommend next Mitnick techniques based on current effectiveness"""
        recommendations = []
        
        if current_effectiveness < 0.3:
            recommendations.extend([
                "Initiate trust building through repeated contact",
                "Establish professional relationship context",
                "Use information validation to build credibility"
            ])
        elif current_effectiveness < 0.6:
            recommendations.extend([
                "Deploy authority figure impersonation",
                "Apply moderate urgency pressure",
                "Escalate trust relationship to colleague level"
            ])
        else:
            recommendations.extend([
                "Execute high-stakes authority exploitation",
                "Apply critical urgency pressure",
                "Leverage established trust for sensitive requests"
            ])
        
        return recommendations
    
    def _identify_mitnick_countermeasures(self, subject: SubjectProfile, techniques_used: List[str]) -> List[str]:
        """Identify priority countermeasures against Mitnick techniques"""
        countermeasures = []
        
        if 'trust_building' in techniques_used:
            countermeasures.extend([
                "Implement caller verification procedures",
                "Train on trust building pattern recognition",
                "Establish protocols for repeated contact verification"
            ])
        
        if 'authority_exploitation' in techniques_used:
            countermeasures.extend([
                "Require multi-person authorization for authority requests",
                "Create official channels for executive communications",
                "Implement callback verification for authority claims"
            ])
        
        if 'urgency_pressure' in techniques_used:
            countermeasures.extend([
                "Train staff to recognize artificial urgency",
                "Establish mandatory cooling-off periods for urgent requests",
                "Create escalation procedures that include verification steps"
            ])
        
        return countermeasures
    
    # ENHANCED: Strongman Cult of Personality Methods
    def initiate_cult_of_personality_building(self, 
                                            subject_id: str,
                                            leader_identity: str,
                                            cult_parameters: Dict[str, Any]) -> CultPersonalityProfile:
        """
        Initiate cult of personality building for strongman leader
        Based on strongman personality cult development patterns
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        # Extract parameters
        initial_exposure_hours = cult_parameters.get('daily_exposure_hours', 2.0)
        authority_deference = cult_parameters.get('authority_deference_tendency', 0.5)
        social_pressure_susceptibility = cult_parameters.get('social_pressure_susceptibility', 0.5)
        
        # Create cult personality profile
        cult_profile = CultPersonalityProfile(
            subject_id=subject_id,
            leader_identity=leader_identity,
            devotion_level=PersonalityDevotionLevel.CURIOUS,
            leader_exposure_hours_daily=initial_exposure_hours,
            authority_deference_tendency=authority_deference,
            social_pressure_susceptibility=social_pressure_susceptibility
        )
        
        self.cult_personality_profiles[subject_id] = cult_profile
        
        # Initialize with baseline mythology operation
        self.deploy_personality_mythology(
            subject_id,
            leader_identity,
            CultPersonalityTechnique.INFALLIBILITY_PROJECTION,
            "Initial infallibility conditioning"
        )
        
        self._log_operation({
            'action': 'cult_personality_initiated',
            'subject_id': subject_id,
            'leader_identity': leader_identity,
            'timestamp': datetime.now(),
            'initial_parameters': cult_parameters
        })
        
        return cult_profile
    
    def deploy_personality_mythology(self, 
                                   subject_id: str,
                                   leader_identity: str,
                                   technique: CultPersonalityTechnique,
                                   narrative_content: str,
                                   operation_params: Optional[Dict[str, Any]] = None) -> PersonalityMythologyOperation:
        """
        Deploy personality mythology operation to build strongman infallibility
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        if subject_id not in self.cult_personality_profiles:
            # Auto-initialize cult profile if not exists
            self.initiate_cult_of_personality_building(subject_id, leader_identity, {})
        
        operation_params = operation_params or {}
        operation_id = f"MYTH_{subject_id}_{technique.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Generate technique-specific content
        if technique == CultPersonalityTechnique.INFALLIBILITY_PROJECTION:
            supporting_evidence = [
                f"{leader_identity} has never made a strategic error",
                f"All criticisms of {leader_identity} proven wrong over time",
                f"{leader_identity}'s predictions consistently accurate"
            ]
            emotional_triggers = ["admiration", "awe", "dependence"]
            
        elif technique == CultPersonalityTechnique.MYTHOLOGY_CREATION:
            supporting_evidence = [
                f"{leader_identity} overcame impossible odds",
                f"Heroic personal sacrifices for the people",
                f"Extraordinary achievements beyond normal capability"
            ]
            emotional_triggers = ["inspiration", "gratitude", "reverence"]
            
        elif technique == CultPersonalityTechnique.DIVINE_AUTHORITY_CLAIMS:
            supporting_evidence = [
                f"{leader_identity} chosen by higher power/destiny",
                f"Spiritual/moral authority beyond earthly leaders",
                f"Mission to save/transform the nation/world"
            ]
            emotional_triggers = ["spiritual_connection", "moral_certainty", "purpose"]
            
        elif technique == CultPersonalityTechnique.HISTORICAL_COMPARISON:
            supporting_evidence = [
                f"{leader_identity} comparable to great historical figures",
                f"Facing similar challenges to past heroes",
                f"Destined for historical greatness"
            ]
            emotional_triggers = ["historical_pride", "legacy_connection", "greatness_association"]
            
        else:
            supporting_evidence = ["Generic leadership excellence"]
            emotional_triggers = ["respect"]
        
        # Create mythology operation
        mythology_op = PersonalityMythologyOperation(
            operation_id=operation_id,
            subject_id=subject_id,
            leader_identity=leader_identity,
            mythology_technique=technique,
            narrative_content=narrative_content,
            supporting_evidence=supporting_evidence,
            emotional_triggers=emotional_triggers,
            repetition_frequency=operation_params.get('repetition_frequency', 2),
            duration_days=operation_params.get('duration_days', 30),
            reinforcement_methods=operation_params.get('reinforcement_methods', [
                'daily_exposure', 'peer_reinforcement', 'contradiction_suppression'
            ])
        )
        
        # Execute initial mythology conditioning
        self._execute_mythology_conditioning(mythology_op)
        
        self.mythology_operations[operation_id] = mythology_op
        
        self._log_operation({
            'action': 'personality_mythology_deployed',
            'operation_id': operation_id,
            'subject_id': subject_id,
            'technique': technique.value,
            'timestamp': datetime.now()
        })
        
        return mythology_op
    
    def execute_loyalty_test(self, 
                           subject_id: str,
                           leader_identity: str,
                           test_type: str,
                           test_parameters: Dict[str, Any]) -> LoyaltyTestOperation:
        """
        Execute loyalty test to measure and reinforce strongman devotion
        """
        if subject_id not in self.subjects:
            raise ValueError(f"Subject {subject_id} not found")
        
        if subject_id not in self.cult_personality_profiles:
            raise ValueError(f"Cult personality profile required for {subject_id}")
        
        cult_profile = self.cult_personality_profiles[subject_id]
        test_id = f"LOYALTY_{subject_id}_{test_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Generate test based on type
        if test_type == "sacrifice":
            loyalty_demand = f"Give up personal interest for {leader_identity}"
            alternative_temptation = "Personal benefit opportunity"
            stakes_level = "medium"
            
        elif test_type == "betrayal":
            loyalty_demand = f"Reject former friends/family critical of {leader_identity}"
            alternative_temptation = "Maintain previous relationships"
            stakes_level = "high"
            
        elif test_type == "obedience":
            loyalty_demand = f"Follow {leader_identity}'s directive without question"
            alternative_temptation = "Use independent judgment"
            stakes_level = "medium"
            
        elif test_type == "contradiction":
            loyalty_demand = f"Accept {leader_identity}'s contradictory statements as truth"
            alternative_temptation = "Point out logical inconsistencies"
            stakes_level = "high"
            
        else:
            loyalty_demand = f"Demonstrate loyalty to {leader_identity}"
            alternative_temptation = "Alternative choice"
            stakes_level = "low"
        
        # Create loyalty test operation
        loyalty_test = LoyaltyTestOperation(
            test_id=test_id,
            subject_id=subject_id,
            leader_identity=leader_identity,
            loyalty_test_type=test_type,
            test_difficulty=test_parameters.get('difficulty', 0.5),
            stakes_level=stakes_level,
            loyalty_demand=loyalty_demand,
            alternative_temptation=alternative_temptation,
            social_pressure_applied=test_parameters.get('social_pressure', False),
            consequences_for_failure=test_parameters.get('consequences', [
                "Disapproval from group", "Questioning of commitment"
            ]),
            rewards_for_success=test_parameters.get('rewards', [
                "Group approval", "Leader recognition"
            ])
        )
        
        # Execute test and evaluate response
        test_result = self._evaluate_loyalty_test_response(loyalty_test, cult_profile)
        loyalty_test.test_completion_status = test_result['status']
        loyalty_test.loyalty_score_change = test_result['loyalty_change']
        loyalty_test.resistance_behaviors = test_result['resistance_behaviors']
        
        # Update cult profile based on test results
        if test_result['status'] == "passed":
            cult_profile.loyalty_conditioning = min(1.0, cult_profile.loyalty_conditioning + 0.1)
            if cult_profile.devotion_level == PersonalityDevotionLevel.CURIOUS:
                cult_profile.devotion_level = PersonalityDevotionLevel.INTERESTED
            elif cult_profile.devotion_level == PersonalityDevotionLevel.INTERESTED:
                cult_profile.devotion_level = PersonalityDevotionLevel.SUPPORTIVE
            elif cult_profile.devotion_level == PersonalityDevotionLevel.SUPPORTIVE:
                cult_profile.devotion_level = PersonalityDevotionLevel.DEVOTED
        
        elif test_result['status'] == "failed":
            cult_profile.independent_thought_resistance = min(1.0, cult_profile.independent_thought_resistance + 0.05)
            loyalty_test.reinforcement_required = True
        
        cult_profile.loyalty_tests_completed.append(test_id)
        self.loyalty_test_operations[test_id] = loyalty_test
        
        self._log_operation({
            'action': 'loyalty_test_executed',
            'test_id': test_id,
            'subject_id': subject_id,
            'test_type': test_type,
            'result': test_result['status'],
            'timestamp': datetime.now()
        })
        
        return loyalty_test
    
    def assess_cult_personality_effectiveness(self, subject_id: str) -> Dict[str, Any]:
        """
        Assess effectiveness of cult of personality conditioning
        """
        if subject_id not in self.cult_personality_profiles:
            return {'error': f'No cult personality profile for {subject_id}'}
        
        cult_profile = self.cult_personality_profiles[subject_id]
        subject = self.subjects[subject_id]
        
        # Calculate overall cult effectiveness
        effectiveness_factors = [
            cult_profile.leader_infallibility_belief,
            cult_profile.mythology_acceptance,
            cult_profile.loyalty_conditioning,
            1.0 - cult_profile.independent_thought_resistance,
            cult_profile.critical_thinking_suppression
        ]
        
        overall_effectiveness = sum(effectiveness_factors) / len(effectiveness_factors)
        
        # Analyze mythology operations
        mythology_ops = [op for op in self.mythology_operations.values() if op.subject_id == subject_id]
        mythology_effectiveness = sum(op.mythology_acceptance_score for op in mythology_ops) / len(mythology_ops) if mythology_ops else 0.0
        
        # Analyze loyalty tests
        loyalty_tests = [test for test in self.loyalty_test_operations.values() if test.subject_id == subject_id]
        loyalty_success_rate = sum(1 for test in loyalty_tests if test.test_completion_status == "passed") / len(loyalty_tests) if loyalty_tests else 0.0
        
        # Determine cult conditioning stage
        if overall_effectiveness > 0.8:
            conditioning_stage = "fanatical_devotion"
        elif overall_effectiveness > 0.6:
            conditioning_stage = "strong_conditioning"
        elif overall_effectiveness > 0.4:
            conditioning_stage = "moderate_conditioning"
        elif overall_effectiveness > 0.2:
            conditioning_stage = "initial_conditioning"
        else:
            conditioning_stage = "resistance_dominant"
        
        # Generate vulnerability assessment
        vulnerabilities = []
        if cult_profile.independent_thought_resistance > 0.7:
            vulnerabilities.append("High resistance to conditioning")
        if cult_profile.critical_thinking_suppression < 0.3:
            vulnerabilities.append("Critical thinking remains active")
        if len(cult_profile.backsliding_incidents) > 2:
            vulnerabilities.append("Pattern of devotion backsliding")
        
        # Generate reinforcement recommendations
        reinforcement_recommendations = []
        if mythology_effectiveness < 0.5:
            reinforcement_recommendations.append("Increase mythology exposure and repetition")
        if loyalty_success_rate < 0.7:
            reinforcement_recommendations.append("Implement progressive loyalty conditioning")
        if cult_profile.social_pressure_susceptibility > 0.6:
            reinforcement_recommendations.append("Leverage peer pressure and group dynamics")
        
        return {
            'subject_id': subject_id,
            'leader_identity': cult_profile.leader_identity,
            'overall_effectiveness': overall_effectiveness,
            'conditioning_stage': conditioning_stage,
            'devotion_level': cult_profile.devotion_level.value,
            'cult_metrics': {
                'infallibility_belief': cult_profile.leader_infallibility_belief,
                'mythology_acceptance': cult_profile.mythology_acceptance,
                'loyalty_conditioning': cult_profile.loyalty_conditioning,
                'critical_thinking_suppression': cult_profile.critical_thinking_suppression,
                'independent_thought_resistance': cult_profile.independent_thought_resistance
            },
            'operation_analysis': {
                'mythology_operations_count': len(mythology_ops),
                'mythology_effectiveness': mythology_effectiveness,
                'loyalty_tests_count': len(loyalty_tests),
                'loyalty_success_rate': loyalty_success_rate
            },
            'psychological_vulnerabilities': vulnerabilities,
            'reinforcement_recommendations': reinforcement_recommendations,
            'assessment_timestamp': datetime.now().isoformat()
        }
    
    def generate_cult_countermeasures(self, subject_id: str) -> Dict[str, Any]:
        """
        Generate countermeasures for cult of personality conditioning
        For defensive and training purposes
        """
        if subject_id not in self.cult_personality_profiles:
            return {'error': f'No cult personality profile for {subject_id}'}
        
        cult_profile = self.cult_personality_profiles[subject_id]
        
        # Immediate countermeasures
        immediate_countermeasures = [
            "Limit exposure to leader-focused content and messaging",
            "Encourage critical thinking and independent information sources",
            "Provide fact-checking resources and logical analysis tools"
        ]
        
        # Specific countermeasures based on conditioning level
        if cult_profile.devotion_level in [PersonalityDevotionLevel.DEVOTED, PersonalityDevotionLevel.FANATICAL]:
            immediate_countermeasures.extend([
                "Professional deprogramming intervention required",
                "Social support network activation for cult recovery",
                "Gradual exposure to contradictory evidence"
            ])
        
        # Medium-term countermeasures
        medium_term_countermeasures = [
            "Critical thinking skills training and education",
            "Media literacy and propaganda identification training",
            "Support group participation for cult recovery"
        ]
        
        # Long-term countermeasures
        long_term_countermeasures = [
            "Democratic participation and civic engagement",
            "Independent decision-making skills development",
            "Resilience building against future manipulation"
        ]
        
        # Vulnerability-specific countermeasures
        vulnerability_countermeasures = []
        if cult_profile.social_pressure_susceptibility > 0.7:
            vulnerability_countermeasures.append("Social pressure resistance training")
        if cult_profile.authority_deference_tendency > 0.7:
            vulnerability_countermeasures.append("Authority questioning and skepticism development")
        if cult_profile.cognitive_dissonance_tolerance > 0.7:
            vulnerability_countermeasures.append("Logical consistency training and cognitive bias awareness")
        
        return {
            'subject_id': subject_id,
            'current_devotion_level': cult_profile.devotion_level.value,
            'countermeasure_urgency': "HIGH" if cult_profile.devotion_level in [PersonalityDevotionLevel.DEVOTED, PersonalityDevotionLevel.FANATICAL] else "MODERATE",
            'immediate_countermeasures': immediate_countermeasures,
            'medium_term_countermeasures': medium_term_countermeasures,
            'long_term_countermeasures': long_term_countermeasures,
            'vulnerability_specific_countermeasures': vulnerability_countermeasures,
            'recovery_timeline_estimate': self._estimate_cult_recovery_timeline(cult_profile),
            'professional_intervention_required': cult_profile.devotion_level in [PersonalityDevotionLevel.DEVOTED, PersonalityDevotionLevel.FANATICAL],
            'countermeasures_timestamp': datetime.now().isoformat()
        }
    
    def _generate_operation_id(self, prefix: str) -> str:
        """Generate unique operation identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_hash = hashlib.md5(f"{prefix}_{timestamp}_{random.randint(1000, 9999)}".encode()).hexdigest()[:8]
        return f"{prefix}_{random_hash}_{timestamp}"
    
    def _initialize_dialogue_trees(self) -> Dict[PsyWarOperation, Dict[str, List[str]]]:
        """Initialize NPC dialogue trees for different operations"""
        return {
            PsyWarOperation.INTERROGATION_COLLAPSE: {
                'default': [
                    "You already know why you're here.",
                    "Your silence only makes this harder.",
                    "We have all the time in the world.",
                    "Truth is easier than lies."
                ],
                'high_stress': [
                    "You're breaking down. That's normal.",
                    "The stress will end when you cooperate.",
                    "Fighting this only increases your pain."
                ],
                'low_loyalty': [
                    "They abandoned you. We're your only option now.",
                    "Your old handlers don't care about you.",
                    "We can protect you if you help us."
                ]
            },
            PsyWarOperation.INDOCTRINATION: {
                'default': [
                    "You're doing this because it's right.",
                    "They wouldn't understand. But we do.",
                    "What's real is what we protect.",
                    "Trust your memory — the one we trained."
                ],
                'high_compliance': [
                    "You are now what we made you.",
                    "Truth is assigned, not discovered.",
                    "The mission *is* the memory."
                ],
                'destabilization': [
                    "You're the only one left.",
                    "They turned on you first.",
                    "You're not crazy — they are."
                ]
            },
            PsyWarOperation.MEMORY_MANIPULATION: {
                'default': [
                    "Remember what really happened.",
                    "Your mind is playing tricks on you.",
                    "We were there. We know the truth.",
                    "Let us help you remember correctly."
                ]
            },
            # Mitnick Social Engineering Dialogue Trees
            PsyWarOperation.MITNICK_TRUST_BUILDING: {
                'default': [
                    "Following up on our conversation from last week.",
                    "Hope you're doing well with that project we discussed.",
                    "Thanks for your help with the Johnson account.",
                    "It was great meeting you at the conference."
                ],
                'initial_contact': [
                    "Hi, we spoke briefly at the corporate meeting.",
                    "I'm from the regional office, working on your audit.",
                    "Your colleague Sarah mentioned you could help me.",
                    "We're in the same department, different locations."
                ],
                'rapport_building': [
                    "How did that presentation go yesterday?",
                    "Hope your family is doing well.",
                    "Congratulations on the promotion!",
                    "Saw your team won the company challenge."
                ],
                'trust_established': [
                    "As promised, here's that information you needed.",
                    "I can help you with that compliance issue.",
                    "Let me handle this for you directly.",
                    "I've got the authorization to expedite this."
                ]
            },
            PsyWarOperation.MITNICK_AUTHORITY_EXPLOITATION: {
                'default': [
                    "This is a mandatory security update requirement.",
                    "Corporate policy requires immediate compliance.",
                    "I'm calling from the executive office.",
                    "Failure to comply will result in account suspension."
                ],
                'technical_authority': [
                    "I'm the senior systems administrator.",
                    "We need to verify your system configuration.",
                    "There's a critical security vulnerability in your system.",
                    "I need to remotely access your workstation immediately."
                ],
                'executive_authority': [
                    "This comes directly from the CEO's office.",
                    "The board has mandated this security audit.",
                    "I'm the VP of Corporate Security.",
                    "Executive decision requires immediate implementation."
                ],
                'compliance_authority': [
                    "This is a regulatory compliance requirement.",
                    "The auditors are here and need this information.",
                    "Legal department has requested this verification.",
                    "Failure to comply violates company policy."
                ]
            },
            PsyWarOperation.MITNICK_URGENCY_PRESSURE: {
                'default': [
                    "We need this resolved within the next hour.",
                    "The system maintenance window closes in 30 minutes.",
                    "Your account will be suspended if we don't act now.",
                    "The deadline is today at 5 PM."
                ],
                'high_urgency': [
                    "This is a critical security incident.",
                    "We have only minutes before the system locks down.",
                    "Emergency protocols are in effect.",
                    "Immediate action required to prevent data loss."
                ],
                'consequence_escalation': [
                    "Your account will be terminated if we don't resolve this.",
                    "The entire network will be compromised if we wait.",
                    "Legal liability if security breach occurs.",
                    "Your department will be audited if compliance fails."
                ]
            },
            PsyWarOperation.MITNICK_TECHNICAL_INTIMIDATION: {
                'default': [
                    "Your system is showing critical error codes.",
                    "The network diagnostics indicate a serious problem.",
                    "Database corruption detected in your user profile.",
                    "Security logs show unauthorized access attempts."
                ],
                'complex_technical': [
                    "The TCP/IP stack configuration is causing packet loss.",
                    "Your SSL certificate has expired, creating vulnerabilities.",
                    "Buffer overflow detected in the authentication module.",
                    "DNS propagation errors affecting your domain resolution."
                ],
                'intimidating_jargon': [
                    "We're seeing SQL injection attempts in your session logs.",
                    "The firewall rules need immediate reconfiguration.",
                    "Your encryption keys have been compromised.",
                    "Root certificate validation is failing."
                ]
            }
        }
    
    def _initialize_manipulation_techniques(self) -> Dict[str, Dict[str, Any]]:
        """Initialize manipulation technique database"""
        return {
            'sleep_disruption': {
                'effectiveness': 0.8,
                'time_to_effect_hours': 48,
                'psychological_impact': ['confusion', 'suggestibility', 'memory_fragmentation']
            },
            'memory_injection': {
                'effectiveness': 0.6,
                'time_to_effect_hours': 72,
                'psychological_impact': ['identity_confusion', 'reality_distortion']
            },
            'isolation': {
                'effectiveness': 0.7,
                'time_to_effect_hours': 24,
                'psychological_impact': ['dependency', 'compliance', 'emotional_vulnerability']
            },
            'repetitive_questioning': {
                'effectiveness': 0.5,
                'time_to_effect_hours': 6,
                'psychological_impact': ['fatigue', 'confusion', 'resistance_breakdown']
            },
            # Mitnick Social Engineering Techniques
            'mitnick_trust_building': {
                'effectiveness': 0.75,
                'time_to_effect_hours': 12,
                'psychological_impact': ['trust_establishment', 'rapport_building', 'authority_acceptance']
            },
            'mitnick_authority_exploitation': {
                'effectiveness': 0.8,
                'time_to_effect_hours': 1,
                'psychological_impact': ['compliance_pressure', 'authority_deference', 'resistance_reduction']
            },
            'mitnick_urgency_pressure': {
                'effectiveness': 0.7,
                'time_to_effect_hours': 0.5,
                'psychological_impact': ['decision_degradation', 'stress_elevation', 'verification_bypass']
            },
            'mitnick_technical_intimidation': {
                'effectiveness': 0.65,
                'time_to_effect_hours': 2,
                'psychological_impact': ['technical_confusion', 'expertise_deference', 'problem_urgency']
            },
            'mitnick_information_validation': {
                'effectiveness': 0.85,
                'time_to_effect_hours': 1,
                'psychological_impact': ['credibility_establishment', 'insider_trust', 'verification_reduction']
            },
            'mitnick_reverse_engineering': {
                'effectiveness': 0.9,
                'time_to_effect_hours': 6,
                'psychological_impact': ['help_dependency', 'trust_through_assistance', 'relationship_establishment']
            },
            # ENHANCED: Strongman Cult of Personality Techniques
            'cult_infallibility_projection': {
                'effectiveness': 0.75,
                'time_to_effect_hours': 48,
                'psychological_impact': ['leader_worship', 'critical_thinking_suppression', 'devotion_building']
            },
            'cult_mythology_creation': {
                'effectiveness': 0.7,
                'time_to_effect_hours': 72,
                'psychological_impact': ['hero_worship', 'reality_distortion', 'emotional_attachment']
            },
            'cult_loyalty_testing': {
                'effectiveness': 0.8,
                'time_to_effect_hours': 24,
                'psychological_impact': ['loyalty_conditioning', 'compliance_enforcement', 'resistance_identification']
            },
            'cult_authority_claims': {
                'effectiveness': 0.65,
                'time_to_effect_hours': 36,
                'psychological_impact': ['divine_authority_acceptance', 'moral_certainty', 'questioning_suppression']
            }
        }
    
    def _generate_sleep_disruption_schedule(self, 
                                          interruption_rate: int,
                                          emotional_intensity: float) -> List[Dict[str, Any]]:
        """Generate sleep disruption schedule"""
        schedule = []
        for hour in range(24):
            if random.random() < (interruption_rate / 24):
                schedule.append({
                    'hour': hour,
                    'interruption_type': random.choice(['noise', 'light', 'temperature', 'movement']),
                    'emotional_content': emotional_intensity > 50,
                    'duration_minutes': random.randint(5, 30)
                })
        return schedule
    
    def _simulate_interrogation_phase(self, 
                                    subject: SubjectProfile,
                                    phase: str,
                                    duration: int,
                                    techniques: List[str]) -> Dict[str, Any]:
        """Simulate individual interrogation phase"""
        response_times = []
        emotional_indicators = []
        
        # Generate simulated response times (seconds)
        base_response_time = 5.0
        stress_multiplier = 1.0 + (1.0 - subject.stress_tolerance)
        
        for _ in range(duration // 10):  # One response per 10 minutes
            response_time = base_response_time * stress_multiplier * random.uniform(0.5, 2.0)
            response_times.append(response_time)
            
        # Generate emotional indicators based on phase
        phase_indicators = {
            'isolation': ['withdrawal', 'anxiety', 'disorientation'],
            'shock_language': ['confusion', 'anger', 'denial'],
            'erosion': ['fatigue', 'despair', 'inconsistency'],
            'emotional_pivot': ['relief', 'gratitude', 'compliance']
        }
        
        emotional_indicators = phase_indicators.get(phase, ['stress'])
        
        # Determine collapse stage
        avg_response_time = sum(response_times) / len(response_times) if response_times else 5.0
        
        if avg_response_time > 20:
            collapse_stage = CollapseStage.COLLAPSE
        elif avg_response_time > 15:
            collapse_stage = CollapseStage.BREAKDOWN
        elif avg_response_time > 10:
            collapse_stage = CollapseStage.STRESS
        else:
            collapse_stage = CollapseStage.BASELINE
            
        return {
            'response_times': response_times,
            'emotional_indicators': emotional_indicators,
            'collapse_stage': collapse_stage
        }
    
    def _process_indoctrination_phase(self, 
                                    program: IndoctrinationProgram,
                                    subject: SubjectProfile,
                                    daily_interactions: List[str]) -> Dict[str, Any]:
        """Process current indoctrination phase effects"""
        phase_effects = {}
        
        if program.current_phase == IndoctrinationPhase.DESTABILIZATION:
            # Destabilize existing beliefs
            subject.ideology_strength = max(0.0, subject.ideology_strength - 0.05)
            phase_effects = {
                'belief_destabilization': True,
                'confusion_induced': len(daily_interactions) > 3,
                'resistance_weakened': subject.ideology_strength < 0.5
            }
        elif program.current_phase == IndoctrinationPhase.REPLACEMENT:
            # Install new ideology
            replacement_success = len(daily_interactions) >= 2
            if replacement_success:
                subject.current_mental_state['new_ideology_acceptance'] = min(1.0,
                    subject.current_mental_state.get('new_ideology_acceptance', 0.0) + 0.1)
            phase_effects = {
                'new_ideology_introduction': True,
                'replacement_progress': subject.current_mental_state.get('new_ideology_acceptance', 0.0),
                'emotional_anchoring': replacement_success
            }
        elif program.current_phase == IndoctrinationPhase.SOLIDIFICATION:
            # Solidify new beliefs
            subject.ideology_strength = min(1.0, subject.ideology_strength + 0.08)
            phase_effects = {
                'belief_reinforcement': True,
                'ideology_strength_increase': True,
                'dependency_established': subject.ideology_strength > 0.7
            }
            
        return phase_effects
    
    def _should_advance_indoctrination_phase(self, 
                                           program: IndoctrinationProgram,
                                           subject: SubjectProfile) -> bool:
        """Determine if indoctrination should advance to next phase"""
        if program.current_phase == IndoctrinationPhase.DESTABILIZATION:
            return program.days_active >= 3 and subject.ideology_strength < 0.4
        elif program.current_phase == IndoctrinationPhase.REPLACEMENT:
            return program.days_active >= 6 and subject.current_mental_state.get('new_ideology_acceptance', 0.0) > 0.5
        else:
            return False
    
    def _get_indoctrination_recommendations(self, 
                                          program: IndoctrinationProgram,
                                          subject: SubjectProfile) -> List[str]:
        """Get recommendations for next indoctrination actions"""
        if program.current_phase == IndoctrinationPhase.DESTABILIZATION:
            return [
                "Continue belief contradiction protocols",
                "Increase cognitive dissonance",
                "Monitor resistance indicators"
            ]
        elif program.current_phase == IndoctrinationPhase.REPLACEMENT:
            return [
                "Introduce positive reinforcement for new beliefs",
                "Create emotional anchors",
                "Establish handler dependency"
            ]
        else:  # SOLIDIFICATION
            return [
                "Reinforce belief system through repetition",
                "Test belief strength under pressure",
                "Prepare for operational deployment"
            ]
    
    def _calculate_overall_psywar_effectiveness(self, subject: SubjectProfile) -> float:
        """Calculate overall psychological warfare effectiveness"""
        # Factors that indicate successful psychological manipulation
        loyalty_reduction = 1.0 - subject.loyalty_score
        memory_degradation = 1.0 - subject.memory_integrity
        sleep_degradation = 1.0 - subject.sleep_integrity
        stress_vulnerability = 1.0 - subject.stress_tolerance
        
        # Weighted effectiveness score
        effectiveness = (
            loyalty_reduction * 0.3 +
            memory_degradation * 0.25 +
            sleep_degradation * 0.2 +
            stress_vulnerability * 0.15 +
            len(subject.active_operations) * 0.1
        )
        
        return min(1.0, effectiveness)
    
    def _calculate_control_level(self, subject: SubjectProfile) -> float:
        """Calculate operational control level over subject"""
        control_factors = [
            1.0 - subject.loyalty_score,  # Lower loyalty = higher control
            1.0 - subject.memory_integrity,  # Degraded memory = higher control
            subject.current_mental_state.get('compliance', 0.0),  # Direct compliance
            len(subject.active_operations) * 0.1  # More operations = more control
        ]
        
        return min(1.0, sum(control_factors) / len(control_factors))
    
    def _recommend_next_operations(self, subject: SubjectProfile) -> List[str]:
        """Recommend next psychological warfare operations"""
        recommendations = []
        
        if subject.stress_tolerance > 0.6:
            recommendations.append("Implement stress escalation protocols")
            
        if subject.memory_integrity > 0.7:
            recommendations.append("Initiate memory manipulation sequence")
            
        if subject.sleep_integrity > 0.5:
            recommendations.append("Deploy sleep disruption campaign")
            
        if subject.loyalty_score > 0.5:
            recommendations.append("Escalate loyalty degradation tactics")
            
        if not subject.active_operations:
            recommendations.append("Begin baseline psychological assessment")
            
        return recommendations if recommendations else ["Monitor and maintain current state"]
    
    def _identify_risk_factors(self, subject: SubjectProfile) -> List[str]:
        """Identify risk factors for psychological warfare operations"""
        risks = []
        
        if subject.stress_tolerance > 0.8:
            risks.append("High stress tolerance may resist manipulation")
            
        if subject.loyalty_score > 0.8:
            risks.append("Strong loyalty poses defection prevention challenge")
            
        if len(subject.collapse_indicators) > 5:
            risks.append("Multiple collapse indicators suggest operational exposure risk")
            
        if subject.memory_integrity < 0.2:
            risks.append("Severe memory degradation may affect operational utility")
            
        return risks
    
    def _generate_subject_id(self, name: str) -> str:
        """Generate unique subject identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name_hash = hashlib.md5(name.encode()).hexdigest()[:8]
        return f"SUB_{name_hash}_{timestamp}"
    
    def _generate_session_id(self) -> str:
        """Generate unique session identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_hash = hashlib.md5(f"session_{timestamp}_{random.randint(1000, 9999)}".encode()).hexdigest()[:8]
        return f"SES_{random_hash}_{timestamp}"
    
    def _generate_program_id(self) -> str:
        """Generate unique program identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_hash = hashlib.md5(f"program_{timestamp}_{random.randint(1000, 9999)}".encode()).hexdigest()[:8]
        return f"PRG_{random_hash}_{timestamp}"
    
    def _log_operation(self, operation_data: Dict[str, Any]) -> None:
        """Log operation for audit trail"""
        self.operation_log.append(operation_data)
    
    # ENHANCED: Cult of Personality Helper Methods
    def _execute_mythology_conditioning(self, mythology_op: PersonalityMythologyOperation) -> None:
        """Execute mythology conditioning operation"""
        if mythology_op.subject_id not in self.cult_personality_profiles:
            return
        
        cult_profile = self.cult_personality_profiles[mythology_op.subject_id]
        
        # Calculate conditioning effectiveness based on technique and subject
        base_effectiveness = 0.1  # Base conditioning per operation
        
        # Technique-specific effectiveness modifiers
        technique_modifiers = {
            CultPersonalityTechnique.INFALLIBILITY_PROJECTION: 0.15,
            CultPersonalityTechnique.MYTHOLOGY_CREATION: 0.12,
            CultPersonalityTechnique.DIVINE_AUTHORITY_CLAIMS: 0.18,
            CultPersonalityTechnique.HISTORICAL_COMPARISON: 0.10
        }
        
        effectiveness = base_effectiveness + technique_modifiers.get(mythology_op.mythology_technique, 0.1)
        
        # Apply subject vulnerability modifiers
        if cult_profile.authority_deference_tendency > 0.7:
            effectiveness *= 1.3
        if cult_profile.social_pressure_susceptibility > 0.7:
            effectiveness *= 1.2
        if cult_profile.independent_thought_resistance > 0.7:
            effectiveness *= 0.7
        
        # Update mythology operation effectiveness
        mythology_op.mythology_acceptance_score = min(1.0, mythology_op.mythology_acceptance_score + effectiveness)
        mythology_op.critical_thinking_suppression = min(1.0, mythology_op.critical_thinking_suppression + effectiveness * 0.8)
        mythology_op.emotional_attachment_level = min(1.0, mythology_op.emotional_attachment_level + effectiveness * 1.2)
        
        # Update cult profile
        cult_profile.mythology_acceptance = max(cult_profile.mythology_acceptance, mythology_op.mythology_acceptance_score)
        cult_profile.leader_infallibility_belief = min(1.0, cult_profile.leader_infallibility_belief + effectiveness * 0.9)
        cult_profile.critical_thinking_suppression = max(cult_profile.critical_thinking_suppression, mythology_op.critical_thinking_suppression)
        
        # Track mythology reinforcement event
        cult_profile.mythology_reinforcement_events.append(f"{mythology_op.mythology_technique.value}_{datetime.now().strftime('%Y%m%d')}")
        
        mythology_op.last_update = datetime.now()
    
    def _evaluate_loyalty_test_response(self, loyalty_test: LoyaltyTestOperation, cult_profile: CultPersonalityProfile) -> Dict[str, Any]:
        """Evaluate subject's response to loyalty test"""
        
        # Calculate test difficulty factors
        difficulty_modifier = loyalty_test.test_difficulty
        stakes_modifier = {"low": 0.8, "medium": 1.0, "high": 1.2, "extreme": 1.5}[loyalty_test.stakes_level]
        
        # Calculate subject resistance based on cult profile
        resistance_factors = [
            cult_profile.independent_thought_resistance,
            1.0 - cult_profile.loyalty_conditioning,
            1.0 - cult_profile.leader_infallibility_belief
        ]
        
        resistance_score = sum(resistance_factors) / len(resistance_factors)
        
        # Determine test outcome
        test_threshold = (difficulty_modifier * stakes_modifier) + (resistance_score * 0.5)
        success_probability = 1.0 - min(1.0, test_threshold)
        
        # Simulate test result
        if random.random() < success_probability:
            status = "passed"
            loyalty_change = 0.05 + (difficulty_modifier * 0.05)
            resistance_behaviors = []
        else:
            status = "failed"
            loyalty_change = -0.02
            resistance_behaviors = [
                "Questioned loyalty demand",
                "Expressed independent judgment",
                "Showed critical thinking"
            ]
        
        return {
            'status': status,
            'loyalty_change': loyalty_change,
            'resistance_behaviors': resistance_behaviors,
            'test_difficulty_factors': {
                'difficulty': difficulty_modifier,
                'stakes': stakes_modifier,
                'resistance': resistance_score
            }
        }
    
    def _estimate_cult_recovery_timeline(self, cult_profile: CultPersonalityProfile) -> str:
        """Estimate timeline for recovery from cult conditioning"""
        conditioning_level = (
            cult_profile.leader_infallibility_belief +
            cult_profile.mythology_acceptance +
            cult_profile.loyalty_conditioning +
            cult_profile.critical_thinking_suppression
        ) / 4.0
        
        if conditioning_level > 0.8:
            return "12-24 months with professional intervention"
        elif conditioning_level > 0.6:
            return "6-12 months with support and education"
        elif conditioning_level > 0.4:
            return "3-6 months with countermeasures"
        elif conditioning_level > 0.2:
            return "1-3 months with awareness training"
        else:
            return "Weeks to months with basic education"


if __name__ == "__main__":
    # Example usage - WARNING: For simulation and training purposes only
    psywar = PsychologicalWarfareSystem()
    
    # Create subject profile
    baseline_metrics = {
        'cognitive_function': 1.0,
        'emotional_stability': 0.7,
        'cooperation': 0.3,
        'reality_perception': 1.0
    }
    
    vulnerability_data = {
        'stress_tolerance': 0.6,
        'loyalty_score': 0.8,
        'ideology_strength': 0.7,
        'memory_integrity': 1.0,
        'sleep_integrity': 1.0
    }
    
    subject = psywar.create_subject_profile(
        "Alex Thompson",
        baseline_metrics,
        vulnerability_data
    )
    
    print(f"Subject created: {subject.name} ({subject.subject_id})")
    print(f"Baseline loyalty: {subject.loyalty_score:.2f}")
    
    # ==========================================
    # MITNICK SOCIAL ENGINEERING DEMONSTRATION
    # ==========================================
    
    print("\n" + "="*50)
    print("MITNICK SOCIAL ENGINEERING TECHNIQUES")
    print("="*50)
    
    # Execute Mitnick trust building
    trust_params = {
        'contact_type': 'business_follow_up',
        'personal_reference': 'We spoke at the security conference last month',
        'shared_context': 'Both working on the corporate audit project',
        'follow_up_timing': 18  # hours
    }
    
    trust_result = psywar.execute_mitnick_trust_building(subject.subject_id, trust_params)
    print(f"\nMitnick Trust Building:")
    print(f"Trust Score: {trust_result['trust_score']:.2f}")
    print(f"Trust Level: {trust_result['trust_level']}")
    print(f"Rapport Established: {trust_result['rapport_established']}")
    print(f"Vulnerabilities Exploited: {', '.join(trust_result['vulnerabilities_exploited'])}")
    
    # Execute Mitnick authority exploitation
    authority_params = {
        'authority_type': 'security_officer',
        'claimed_position': 'Chief Information Security Officer',
        'validation_method': 'corporate_directory_verification',
        'urgency_level': 'high'
    }
    
    authority_result = psywar.execute_mitnick_authority_exploitation(subject.subject_id, authority_params)
    print(f"\nMitnick Authority Exploitation:")
    print(f"Authority Type: {authority_result['authority_type']}")
    print(f"Compliance Achieved: {authority_result['compliance_achieved']}")
    print(f"Compliance Probability: {authority_result['compliance_probability']:.2f}")
    print(f"Psychological Pressure: {', '.join(authority_result['psychological_pressure_applied'])}")
    
    # Execute Mitnick urgency pressure
    urgency_params = {
        'urgency_level': 'critical',
        'narrative': 'Security breach detected, immediate password reset required',
        'deadline_hours': 1,
        'consequences': ['account_suspension', 'security_audit', 'compliance_violation']
    }
    
    urgency_result = psywar.execute_mitnick_urgency_pressure(subject.subject_id, urgency_params)
    print(f"\nMitnick Urgency Pressure:")
    print(f"Urgency Level: {urgency_result['urgency_level']}")
    print(f"Decision Quality Degradation: {urgency_result['decision_quality_degradation']:.2f}")
    print(f"Stress Indicators: {', '.join(urgency_result['stress_indicators'])}")
    print(f"Time Remaining: {urgency_result['time_remaining_hours']} hours")
    
    # Execute Mitnick information validation
    validation_params = {
        'known_information': {
            'employee_id': 'EMP-7742',
            'department': 'Information Technology',
            'manager': 'Sarah Johnson',
            'project_code': 'PROJ-2024-IT'
        },
        'validation_request': 'security_credentials_verification',
        'authority_context': 'annual_security_audit'
    }
    
    validation_result = psywar.execute_mitnick_information_validation(subject.subject_id, validation_params)
    print(f"\nMitnick Information Validation:")
    print(f"Validation Success: {validation_result['validation_success']}")
    print(f"Credibility Score: {validation_result['credibility_score']:.2f}")
    print(f"Known Information Count: {validation_result['known_information_count']}")
    
    # Generate comprehensive Mitnick manipulation report
    mitnick_report = psywar.generate_mitnick_manipulation_report(subject.subject_id)
    print(f"\nMitnick Manipulation Effectiveness Report:")
    print(f"Overall Effectiveness: {mitnick_report['mitnick_manipulation_effectiveness']:.2f}")
    print(f"Vulnerability Level: {mitnick_report['vulnerability_level']}")
    print(f"Techniques Used: {', '.join(mitnick_report['techniques_used'])}")
    
    if mitnick_report['trust_analysis']:
        print(f"Trust Analysis - Score: {mitnick_report['trust_analysis']['trust_score']:.2f}, Level: {mitnick_report['trust_analysis']['trust_level']}")
    
    print(f"Recommended Next Techniques: {', '.join(mitnick_report['recommended_mitnick_techniques'])}")
    print(f"Priority Countermeasures: {', '.join(mitnick_report['countermeasure_priorities'][:3])}")
    
    # Get Mitnick-specific NPC dialogue
    subject_state = {
        'stress_level': 1.0 - subject.stress_tolerance,
        'loyalty_level': subject.loyalty_score,
        'compliance': subject.current_mental_state.get('cooperation', 0.3)
    }
    
    trust_dialogue = psywar.get_npc_dialogue_script(
        PsyWarOperation.MITNICK_TRUST_BUILDING,
        subject_state
    )
    
    authority_dialogue = psywar.get_npc_dialogue_script(
        PsyWarOperation.MITNICK_AUTHORITY_EXPLOITATION,
        subject_state
    )
    
    urgency_dialogue = psywar.get_npc_dialogue_script(
        PsyWarOperation.MITNICK_URGENCY_PRESSURE,
        subject_state
    )
    
    print(f"\nMitnick Trust Building Dialogue:")
    for i, line in enumerate(trust_dialogue[:3], 1):
        print(f"{i}. {line}")
    
    print(f"\nMitnick Authority Exploitation Dialogue:")
    for i, line in enumerate(authority_dialogue[:3], 1):
        print(f"{i}. {line}")
    
    print(f"\nMitnick Urgency Pressure Dialogue:")
    for i, line in enumerate(urgency_dialogue[:3], 1):
        print(f"{i}. {line}")
    
    # ==========================================
    # TRADITIONAL PSYCHOLOGICAL WARFARE DEMO
    # ==========================================
    
    print("\n" + "="*50)
    print("TRADITIONAL PSYCHOLOGICAL WARFARE TECHNIQUES")
    print("="*50)
    
    # Analyze defection risk
    stress_factors = {'operational_pressure': 0.7, 'isolation': 0.6}
    trust_factors = {'handler_reliability': 0.8, 'mission_clarity': 0.9}
    exposure_factors = {'surveillance_detected': 0.4, 'cover_blown_risk': 0.3}
    
    defection_analysis = psywar.analyze_defection_risk(
        subject.subject_id,
        stress_factors,
        trust_factors,
        exposure_factors
    )
    
    print(f"\nDefection Risk Analysis:")
    print(f"Risk Level: {defection_analysis['risk_level']}")
    print(f"Defection Risk Score: {defection_analysis['defection_risk']:.2f}")
    print(f"Current Loyalty: {defection_analysis['current_loyalty']:.2f}")
    
    # Execute sleep disruption
    disruption_params = {
        'sleep_window_accuracy': 30,  # 70% disruption
        'interruption_rate_24h': 8,
        'timezone_drift': 20,
        'emotional_wakeup_intensity': 60
    }
    
    sleep_result = psywar.execute_sleep_disruption(subject.subject_id, disruption_params)
    print(f"\nSleep Disruption:")
    print(f"Sleep Integrity Score: {sleep_result['sleep_integrity_score']:.1f}")
    print(f"Remaining Sleep Integrity: {sleep_result['sleep_integrity_remaining']:.2f}")
    print(f"Cognitive Effects: {', '.join(sleep_result['cognitive_effects'])}")
    
    # Conduct interrogation session
    session_params = {
        'techniques': ['isolation', 'repetitive_questioning', 'emotional_pivot'],
        'duration_minutes': 120
    }
    
    interrogation_session = psywar.conduct_interrogation_session(subject.subject_id, session_params)
    print(f"\nInterrogation Session:")
    print(f"Session ID: {interrogation_session.session_id}")
    print(f"Collapse Stage: {interrogation_session.collapse_stage.value}")
    print(f"Breakthrough Achieved: {interrogation_session.breakthrough_achieved}")
    
    # Execute memory manipulation
    memory_data = {
        'real_memory': 'Failed mission in Berlin',
        'injected_memory': 'Successful intelligence recovery operation',
        'installation_methods': ['dream_state_suggestion', 'handler_reinforcement', 'audio_replay']
    }
    
    memory_result = psywar.execute_memory_manipulation(subject.subject_id, memory_data)
    print(f"\nMemory Manipulation:")
    print(f"Installation Success: {memory_result['installation_success']}")
    print(f"Memory State: {memory_result['memory_state']}")
    print(f"Memory Integrity: {memory_result['memory_integrity_remaining']:.2f}")
    
    # Initiate indoctrination program
    indoctrination_program = psywar.initiate_indoctrination_program(
        subject.subject_id,
        "Asset protection ideology",
        {}
    )
    
    print(f"\nIndoctrination Program:")
    print(f"Program ID: {indoctrination_program.program_id}")
    print(f"Target Ideology: {indoctrination_program.target_ideology}")
    print(f"Current Phase: {indoctrination_program.current_phase.value}")
    
    # Advance indoctrination for several days
    for day in range(5):
        interactions = [
            "Existing beliefs are flawed",
            "New perspective offers clarity", 
            "Handler provides truth and guidance"
        ]
        
        progress = psywar.advance_indoctrination_program(
            indoctrination_program.program_id,
            interactions
        )
        
        if day == 4:  # Show final day results
            print(f"Day {progress['days_active']} - Phase: {progress['current_phase']}")
            print(f"Compliance Score: {progress['compliance_score']:.2f}")
    
    # Generate comprehensive report
    report = psywar.generate_psywar_report(subject.subject_id)
    print(f"\nPsyWar Effectiveness Report:")
    print(f"Overall Effectiveness: {report['overall_effectiveness']:.2f}")
    print(f"Control Level: {report['operational_control_level']:.2f}")
    print(f"Active Operations: {', '.join(report['active_operations'])}")
    print(f"Recommended Next Operations: {', '.join(report['recommended_operations'])}")
    
    # Get NPC dialogue for current state
    subject_state = {
        'stress_level': 1.0 - subject.stress_tolerance,
        'loyalty_level': subject.loyalty_score,
        'compliance': subject.current_mental_state.get('cooperation', 0.3)
    }
    
    dialogue = psywar.get_npc_dialogue_script(
        PsyWarOperation.INTERROGATION_COLLAPSE,
        subject_state
    )
    
    print(f"\nRecommended NPC Dialogue:")
    for i, line in enumerate(dialogue, 1):
        print(f"{i}. {line}")
    
    print(f"\n" + "="*50)
    print("ENHANCED PSYCHOLOGICAL WARFARE DEMONSTRATION")
    print("Including Mitnick Social Engineering + Strongman Cult of Personality")
    print("="*50)
    
    # ENHANCED: Demonstrate cult of personality techniques
    print(f"\n" + "="*50)
    print("STRONGMAN CULT OF PERSONALITY DEMONSTRATION")
    print("="*50)
    
    # Initialize cult of personality for strongman leader
    cult_parameters = {
        'daily_exposure_hours': 4.0,
        'authority_deference_tendency': 0.7,
        'social_pressure_susceptibility': 0.8
    }
    
    cult_profile = psywar.initiate_cult_of_personality_building(
        subject.subject_id,
        "Supreme Leader Alpha",
        cult_parameters
    )
    
    print(f"\nCult of Personality Profile Initiated:")
    print(f"Leader: {cult_profile.leader_identity}")
    print(f"Initial Devotion Level: {cult_profile.devotion_level.value}")
    print(f"Daily Exposure Hours: {cult_profile.leader_exposure_hours_daily}")
    print(f"Authority Deference: {cult_profile.authority_deference_tendency:.2f}")
    
    # Deploy mythology operations
    mythology_ops = [
        (CultPersonalityTechnique.INFALLIBILITY_PROJECTION, "Supreme Leader Alpha never makes errors"),
        (CultPersonalityTechnique.MYTHOLOGY_CREATION, "Supreme Leader Alpha's heroic rise to power"),
        (CultPersonalityTechnique.DIVINE_AUTHORITY_CLAIMS, "Supreme Leader Alpha chosen by destiny")
    ]
    
    print(f"\nDeploying Personality Mythology Operations:")
    for technique, narrative in mythology_ops:
        mythology_op = psywar.deploy_personality_mythology(
            subject.subject_id,
            "Supreme Leader Alpha",
            technique,
            narrative
        )
        print(f"- {technique.value}: {mythology_op.mythology_acceptance_score:.2f} acceptance")
    
    # Execute loyalty tests
    loyalty_tests = [
        ("sacrifice", {"difficulty": 0.4, "social_pressure": True}),
        ("obedience", {"difficulty": 0.6, "social_pressure": False}),
        ("contradiction", {"difficulty": 0.8, "social_pressure": True})
    ]
    
    print(f"\nExecuting Loyalty Tests:")
    for test_type, params in loyalty_tests:
        loyalty_test = psywar.execute_loyalty_test(
            subject.subject_id,
            "Supreme Leader Alpha",
            test_type,
            params
        )
        print(f"- {test_type} test: {loyalty_test.test_completion_status} (change: {loyalty_test.loyalty_score_change:+.2f})")
    
    # Assess cult effectiveness
    cult_assessment = psywar.assess_cult_personality_effectiveness(subject.subject_id)
    print(f"\nCult of Personality Assessment:")
    print(f"Overall Effectiveness: {cult_assessment['overall_effectiveness']:.2f}")
    print(f"Conditioning Stage: {cult_assessment['conditioning_stage']}")
    print(f"Current Devotion Level: {cult_assessment['devotion_level']}")
    print(f"Mythology Operations: {cult_assessment['operation_analysis']['mythology_operations_count']}")
    print(f"Loyalty Success Rate: {cult_assessment['operation_analysis']['loyalty_success_rate']:.2f}")
    
    # Generate countermeasures
    countermeasures = psywar.generate_cult_countermeasures(subject.subject_id)
    print(f"\nCult Countermeasures:")
    print(f"Urgency: {countermeasures['countermeasure_urgency']}")
    print(f"Recovery Timeline: {countermeasures['recovery_timeline_estimate']}")
    print(f"Professional Intervention Required: {countermeasures['professional_intervention_required']}")
    print(f"Immediate Countermeasures: {len(countermeasures['immediate_countermeasures'])}")
    for countermeasure in countermeasures['immediate_countermeasures'][:3]:
        print(f"  - {countermeasure}")
    
    print(f"\n" + "="*50)
    print("PSYCHOLOGICAL WARFARE ENHANCEMENT COMPLETE")
    print("Enhanced with Mitnick Social Engineering + Strongman Cult Methodologies")
    print("READY FOR AUTHORITARIAN THREAT DETECTION AND COUNTERMEASURES")
    print("="*50)
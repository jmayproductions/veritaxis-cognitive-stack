"""
Social Engineering Attack Surface Matrix and Human Hacking Framework

This module implements comprehensive social engineering capabilities including
attack vector analysis, emotional manipulation, and human vulnerability exploitation.

Enhanced with Mitnick Methodologies from "The Art of Deception"

Author: Veritaxis Logic Framework  
Version: 3.0 (Enhanced with Mitnick SE Methodologies)
Domain: Intelligence Tradecraft / Offensive Security
"""

import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import hashlib

# Import Mitnick methodologies
try:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from mitnick_se_methodologies import (
        MitnickMethodologyExtractor, PsychologicalPrinciple, AttackPhase,
        PreTextType, InformationType, SocialEngineeringTechnique
    )
    MITNICK_METHODOLOGIES_AVAILABLE = True
except ImportError:
    MITNICK_METHODOLOGIES_AVAILABLE = False


class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium" 
    HIGH = "high"
    CRITICAL = "critical"


class ChannelType(Enum):
    EMAIL = "email"
    LINKEDIN = "linkedin"
    CONFERENCE = "conference"
    PHONE = "phone"
    PHYSICAL = "physical"
    SOCIAL_MEDIA = "social_media"
    REVERSE_ENGINEERING = "reverse_engineering"  # Mitnick addition


class EmotionalState(Enum):
    VOLATILE = "emotionally_volatile"      # 80-100: High manipulation opportunity
    RECEPTIVE = "emotionally_receptive"    # 60-79: Prime long-con target  
    GUARDED = "emotionally_guarded"        # <60: Use indirect/passive tactics


class MitnickAttackVector(Enum):
    """Mitnick-specific attack vectors from The Art of Deception"""
    TRUST_BUILDING_REPEATED = "trust_building_repeated"
    AUTHORITY_IMPERSONATION = "authority_impersonation" 
    TECHNICAL_PROBLEM_PRETEXT = "technical_problem_pretext"
    INFO_VALIDATION_ATTACK = "info_validation_attack"
    REVERSE_SOCIAL_ENGINEERING = "reverse_social_engineering"
    URGENCY_PRESSURE = "urgency_pressure"
    INNOCUOUS_INFO_COLLECTION = "innocuous_info_collection"


class VulnerabilityType(Enum):
    """Enhanced vulnerability types based on Mitnick analysis"""
    AUTHORITY_DEFERENCE = "authority_deference"
    HELPFULNESS_EXPLOITATION = "helpfulness_exploitation"
    TECHNICAL_INTIMIDATION = "technical_intimidation"
    TIME_PRESSURE_SUSCEPTIBILITY = "time_pressure_susceptibility"
    TRUST_MISPLACEMENT = "trust_misplacement"
    INFORMATION_UNDERVALUATION = "information_undervaluation"


@dataclass
class AttackChannel:
    """Attack channel configuration"""
    channel_type: ChannelType
    entry_strategy: str
    risk_level: RiskLevel
    notes: str
    success_rate_modifier: float = 1.0
    mitnick_technique: Optional[str] = None  # Reference to Mitnick technique
    psychological_principles: List[str] = field(default_factory=list)
    

@dataclass 
class EmotionalProfile:
    """Target emotional vulnerability assessment"""
    isolation_score: int = 0        # 0-10
    career_insecurity: int = 0      # 0-10  
    recognition_desire: int = 0     # 0-10
    ideological_bias: int = 0       # 0-10
    financial_pressure: int = 0     # 0-10
    emotional_vector_score: float = 0.0
    emotional_state: EmotionalState = EmotionalState.GUARDED
    # Mitnick-specific vulnerability factors
    authority_deference: float = 0.5
    helpfulness_level: float = 0.5
    technical_intimidation: float = 0.5
    time_pressure_susceptibility: float = 0.5


@dataclass
class MitnickVulnerabilityAssessment:
    """Mitnick-style vulnerability assessment"""
    target_id: str
    vulnerability_factors: Dict[str, float]
    susceptible_techniques: List[MitnickAttackVector]
    resistance_factors: List[str]
    recommended_attack_chain: List[str]
    success_probability: float
    detection_risk: float


@dataclass
class SocialEngineeringTarget:
    """Complete SE target profile"""
    target_id: str
    name: str
    role: str
    organization: str
    emotional_profile: EmotionalProfile
    digital_exposure: int = 5
    prior_compromise_signs: int = 0
    ego_behavior_score: int = 0
    organizational_criticality: int = 5
    target_risk_score: float = 0.0
    preferred_channels: List[ChannelType] = field(default_factory=list)
    vulnerabilities: List[str] = field(default_factory=list)
    

@dataclass
class LongConOperation:
    """Long-term social engineering operation"""
    target_id: str
    operation_id: str
    start_date: datetime
    current_stage: int = 1
    trust_level: float = 0.0
    dependency_level: float = 0.0
    emotional_anchor_strength: float = 0.0
    cover_story: str = ""
    interaction_log: List[Dict[str, Any]] = field(default_factory=list)
    

class SocialEngineeringFramework:
    """
    Human Hacking Operational Schema implementing systematic
    social engineering and human vulnerability exploitation
    
    Enhanced with Mitnick Methodologies from "The Art of Deception"
    """
    
    def __init__(self):
        self.targets: Dict[str, SocialEngineeringTarget] = {}
        self.operations: Dict[str, LongConOperation] = {}
        self.attack_channels = self._initialize_attack_channels()
        self.operation_log: List[Dict[str, Any]] = []
        
        # Initialize Mitnick methodologies
        if MITNICK_METHODOLOGIES_AVAILABLE:
            self.mitnick_extractor = MitnickMethodologyExtractor()
            self.mitnick_techniques = self.mitnick_extractor.techniques
            self.vulnerability_assessments: Dict[str, MitnickVulnerabilityAssessment] = {}
        else:
            self.mitnick_extractor = None
            self.mitnick_techniques = {}
            self.vulnerability_assessments = {}
        
    def create_target_profile(self, 
                            name: str,
                            role: str, 
                            organization: str,
                            emotional_data: Dict[str, int],
                            additional_data: Optional[Dict[str, Any]] = None) -> SocialEngineeringTarget:
        """
        Create comprehensive target profile with emotional vulnerability assessment
        """
        target_id = self._generate_target_id(name)
        
        # Create emotional profile
        emotional_profile = EmotionalProfile(
            isolation_score=emotional_data.get('isolation', 0),
            career_insecurity=emotional_data.get('insecurity', 0),
            recognition_desire=emotional_data.get('recognition', 0),
            ideological_bias=emotional_data.get('ideology', 0),
            financial_pressure=emotional_data.get('financial', 0)
        )
        
        # Calculate emotional vector score
        emotional_profile.emotional_vector_score = self._calculate_emotional_vector_score(emotional_profile)
        emotional_profile.emotional_state = self._classify_emotional_state(emotional_profile.emotional_vector_score)
        
        # Create target profile
        additional = additional_data or {}
        target = SocialEngineeringTarget(
            target_id=target_id,
            name=name,
            role=role,
            organization=organization,
            emotional_profile=emotional_profile,
            digital_exposure=additional.get('digital_exposure', 5),
            prior_compromise_signs=additional.get('prior_compromise', 0),
            ego_behavior_score=additional.get('ego_behavior', 0),
            organizational_criticality=additional.get('org_criticality', 5)
        )
        
        # Calculate overall risk score
        target.target_risk_score = self._calculate_target_risk_score(target)
        
        # Determine preferred attack channels
        target.preferred_channels = self._determine_preferred_channels(target)
        
        # Extract vulnerabilities
        target.vulnerabilities = self._extract_vulnerabilities(target)
        
        self.targets[target_id] = target
        
        self._log_operation({
            'action': 'target_profile_created',
            'target_id': target_id,
            'timestamp': datetime.now(),
            'risk_score': target.target_risk_score,
            'emotional_state': target.emotional_profile.emotional_state.value
        })
        
        return target
    
    def design_attack_approach(self, target_id: str) -> Dict[str, Any]:
        """
        Design comprehensive attack approach based on target profile
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
            
        target = self.targets[target_id]
        
        # Select optimal channel
        optimal_channel = self._select_optimal_channel(target)
        
        # Design pretext
        pretext = self._design_pretext(target)
        
        # Create manipulation strategy
        manipulation_strategy = self._create_manipulation_strategy(target)
        
        # Estimate timeline
        estimated_timeline = self._estimate_operation_timeline(target)
        
        approach = {
            'target_id': target_id,
            'optimal_channel': optimal_channel,
            'pretext': pretext,
            'manipulation_strategy': manipulation_strategy,
            'estimated_timeline_days': estimated_timeline,
            'success_probability': self._calculate_success_probability(target),
            'recommended_tactics': self._recommend_tactics(target),
            'risk_mitigation': self._identify_risk_mitigation(target)
        }
        
        self._log_operation({
            'action': 'attack_approach_designed',
            'target_id': target_id,
            'timestamp': datetime.now(),
            'channel': optimal_channel.value,
            'success_probability': approach['success_probability']
        })
        
        return approach
    
    def initiate_long_con_operation(self, target_id: str, cover_story: str) -> LongConOperation:
        """
        Initiate long-term social engineering operation
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
            
        operation_id = self._generate_operation_id(target_id)
        
        operation = LongConOperation(
            target_id=target_id,
            operation_id=operation_id,
            start_date=datetime.now(),
            cover_story=cover_story
        )
        
        self.operations[operation_id] = operation
        
        self._log_operation({
            'action': 'long_con_initiated',
            'target_id': target_id,
            'operation_id': operation_id,
            'timestamp': datetime.now(),
            'cover_story': cover_story
        })
        
        return operation
    
    def execute_long_con_stage(self, 
                              operation_id: str, 
                              interaction_type: str,
                              interaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute specific stage of long-con operation
        
        Stages:
        1. Perception Engineering - Public persona scanning, entry hook
        2. Trust & Dependency Building - Time-based attention control  
        3. Exploit Trigger - Subtle urgency injection
        4. Behavioral Modification - Alter communication patterns
        """
        if operation_id not in self.operations:
            raise ValueError(f"Operation {operation_id} not found")
            
        operation = self.operations[operation_id]
        target = self.targets[operation.target_id]
        
        # Log interaction
        interaction_log = {
            'timestamp': datetime.now(),
            'type': interaction_type,
            'stage': operation.current_stage,
            'data': interaction_data.copy()
        }
        operation.interaction_log.append(interaction_log)
        
        # Update operation metrics based on interaction
        stage_results = self._process_stage_interaction(operation, target, interaction_type, interaction_data)
        
        # Check for stage advancement
        if stage_results.get('advance_stage', False):
            operation.current_stage += 1
            stage_results['stage_advanced'] = True
            
        self._log_operation({
            'action': 'long_con_stage_executed',
            'operation_id': operation_id,
            'target_id': operation.target_id,
            'timestamp': datetime.now(),
            'stage': operation.current_stage,
            'interaction_type': interaction_type,
            'trust_level': operation.trust_level
        })
        
        return stage_results
    
    def get_emotional_manipulation_script(self, target_id: str, scenario: str) -> List[str]:
        """
        Generate emotional manipulation script based on target profile
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
            
        target = self.targets[target_id]
        emotional_state = target.emotional_profile.emotional_state
        
        scripts = {
            EmotionalState.VOLATILE: [
                "Hey, your last comment on that breach was 🔥. Rare to see that kind of insight.",
                "You always been in the field or shift from dev side?",
                "Honestly, half my team has no clue what they're doing.",
                "Would love your take on this short doc I'm writing. Mind peeking at it?"
            ],
            EmotionalState.RECEPTIVE: [
                "I've been following your work - really impressive stuff.",
                "Your expertise in [field] is exactly what we need for this project.",
                "I think you'd be perfect for this opportunity I'm putting together.",
                "Can I send you something confidential to get your thoughts?"
            ],
            EmotionalState.GUARDED: [
                "Saw your name mentioned in the industry report - congratulations.",
                "A mutual contact suggested I reach out about [relevant topic].",
                "Your company's work on [project] caught our attention.",
                "Would you be open to a brief discussion about industry trends?"
            ]
        }
        
        base_script = scripts.get(emotional_state, scripts[EmotionalState.GUARDED])
        
        # Customize based on specific vulnerabilities
        if 'ego_driven' in target.vulnerabilities:
            base_script[0] = base_script[0].replace("insight", "brilliant insight")
            
        if 'isolation_tendency' in target.vulnerabilities:
            base_script.append("I feel like I'm the only one who really gets this stuff sometimes.")
            
        return base_script
    
    def get_attack_surface_matrix(self) -> List[Dict[str, Any]]:
        """Return complete attack surface matrix"""
        return [
            {
                'channel': channel.channel_type.value,
                'entry_strategy': channel.entry_strategy,
                'risk_level': channel.risk_level.value,
                'notes': channel.notes,
                'success_modifier': channel.success_rate_modifier
            }
            for channel in self.attack_channels
        ]
    
    def _initialize_attack_channels(self) -> List[AttackChannel]:
        """Initialize attack channel configurations"""
        return [
            AttackChannel(
                ChannelType.EMAIL,
                "Spearphish with behavioral mimicry",
                RiskLevel.LOW,
                "High yield, low noise",
                1.2
            ),
            AttackChannel(
                ChannelType.LINKEDIN,
                "Soft intro via mutual interest bait",
                RiskLevel.MEDIUM, 
                "Good for long-cons",
                1.1
            ),
            AttackChannel(
                ChannelType.CONFERENCE,
                "Cold approach + event baiting",
                RiskLevel.HIGH,
                "Needs tailored cover story",
                0.8
            ),
            AttackChannel(
                ChannelType.PHONE,
                "Authority impersonation", 
                RiskLevel.MEDIUM,
                "Strong w/ urgency triggers",
                1.0
            ),
            AttackChannel(
                ChannelType.PHYSICAL,
                "Delivery drop + badge mirroring",
                RiskLevel.HIGH,
                "Requires intel on access control",
                0.7
            ),
            AttackChannel(
                ChannelType.SOCIAL_MEDIA,
                "Rapport via shared cause/hobby",
                RiskLevel.LOW,
                "Excellent for emotional anchoring",
                1.3
            )
        ]
    
    def _calculate_emotional_vector_score(self, emotional_profile: EmotionalProfile) -> float:
        """
        Calculate emotional vector score using weighted formula:
        ev_score = (0.2 * isolation + 0.2 * insecurity + 0.25 * recognition + 
                   0.15 * ideology + 0.2 * financial)
        """
        score = (
            0.2 * emotional_profile.isolation_score +
            0.2 * emotional_profile.career_insecurity +
            0.25 * emotional_profile.recognition_desire +
            0.15 * emotional_profile.ideological_bias +
            0.2 * emotional_profile.financial_pressure
        )
        return round(score, 2)
    
    def _classify_emotional_state(self, ev_score: float) -> EmotionalState:
        """Classify emotional state based on EV score"""
        if ev_score >= 8.0:
            return EmotionalState.VOLATILE
        elif ev_score >= 6.0:
            return EmotionalState.RECEPTIVE
        else:
            return EmotionalState.GUARDED
    
    def _calculate_target_risk_score(self, target: SocialEngineeringTarget) -> float:
        """
        Calculate target risk score:
        target_risk_score = (0.25 * digital_exposure + 0.25 * emotional_vulnerability +
                           0.2 * organizational_criticality + 0.15 * prior_compromise +
                           0.15 * ego_behavior)
        """
        ev_normalized = target.emotional_profile.emotional_vector_score  # Already 0-10
        
        score = (
            0.25 * target.digital_exposure +
            0.25 * ev_normalized +
            0.2 * target.organizational_criticality +
            0.15 * target.prior_compromise_signs +
            0.15 * target.ego_behavior_score
        )
        return round(score, 2)
    
    def _determine_preferred_channels(self, target: SocialEngineeringTarget) -> List[ChannelType]:
        """Determine preferred attack channels based on target profile"""
        channels = []
        
        # High digital exposure targets
        if target.digital_exposure >= 7:
            channels.extend([ChannelType.EMAIL, ChannelType.SOCIAL_MEDIA])
            
        # High recognition desire
        if target.emotional_profile.recognition_desire >= 7:
            channels.extend([ChannelType.LINKEDIN, ChannelType.CONFERENCE])
            
        # High isolation score
        if target.emotional_profile.isolation_score >= 6:
            channels.append(ChannelType.SOCIAL_MEDIA)
            
        # High career insecurity
        if target.emotional_profile.career_insecurity >= 6:
            channels.append(ChannelType.LINKEDIN)
            
        # Remove duplicates and return
        return list(set(channels)) if channels else [ChannelType.EMAIL]
    
    def _extract_vulnerabilities(self, target: SocialEngineeringTarget) -> List[str]:
        """Extract vulnerabilities from target profile"""
        vulnerabilities = []
        
        ep = target.emotional_profile
        
        if ep.isolation_score >= 7:
            vulnerabilities.append('isolation_tendency')
            
        if ep.recognition_desire >= 7:
            vulnerabilities.append('ego_driven')
            
        if ep.career_insecurity >= 6:
            vulnerabilities.append('career_anxiety')
            
        if ep.financial_pressure >= 7:
            vulnerabilities.append('financial_stress')
            
        if ep.ideological_bias >= 7:
            vulnerabilities.append('ideological_manipulation')
            
        if target.digital_exposure >= 8:
            vulnerabilities.append('digital_overexposure')
            
        return vulnerabilities
    
    def _select_optimal_channel(self, target: SocialEngineeringTarget) -> ChannelType:
        """Select optimal attack channel"""
        if target.preferred_channels:
            return target.preferred_channels[0]
        else:
            return ChannelType.EMAIL  # Default fallback
    
    def _design_pretext(self, target: SocialEngineeringTarget) -> str:
        """Design pretext based on target vulnerabilities"""
        pretexts = {
            'ego_driven': f"Exclusive invitation to industry thought leadership panel",
            'isolation_tendency': f"Professional networking group for {target.role}s",
            'career_anxiety': f"Career advancement opportunity in {target.organization}",
            'financial_stress': f"Consulting opportunity with competitive compensation",
            'ideological_manipulation': f"Cause-aligned initiative seeking {target.role} expertise",
            'default': f"Collaborative project in {target.role} domain"
        }
        
        for vuln in target.vulnerabilities:
            if vuln in pretexts:
                return pretexts[vuln]
                
        return pretexts['default']
    
    def _create_manipulation_strategy(self, target: SocialEngineeringTarget) -> Dict[str, str]:
        """Create manipulation strategy based on emotional profile"""
        strategies = {
            EmotionalState.VOLATILE: {
                'approach': 'Emotional trigger exploitation',
                'primary_tactic': 'Fear → Validation → Control loop',
                'secondary_tactic': 'Urgency injection with ego stroking'
            },
            EmotionalState.RECEPTIVE: {
                'approach': 'Trust building and dependency creation',
                'primary_tactic': 'Gradual escalation with validation rewards',
                'secondary_tactic': 'Exclusive opportunity framing'
            },
            EmotionalState.GUARDED: {
                'approach': 'Indirect and passive engagement',
                'primary_tactic': 'Authority and credibility establishment',
                'secondary_tactic': 'Mutual benefit positioning'
            }
        }
        
        return strategies[target.emotional_profile.emotional_state]
    
    def _estimate_operation_timeline(self, target: SocialEngineeringTarget) -> int:
        """Estimate operation timeline in days"""
        base_timeline = 14  # Base 2 weeks
        
        # Adjust based on emotional state
        if target.emotional_profile.emotional_state == EmotionalState.VOLATILE:
            base_timeline -= 7  # Faster exploitation
        elif target.emotional_profile.emotional_state == EmotionalState.GUARDED:
            base_timeline += 14  # Longer development needed
            
        # Adjust based on organizational criticality
        if target.organizational_criticality >= 8:
            base_timeline += 7  # More careful approach
            
        return base_timeline
    
    def _calculate_success_probability(self, target: SocialEngineeringTarget) -> float:
        """Calculate success probability"""
        base_probability = 0.4  # 40% base
        
        # Emotional state modifier
        state_modifiers = {
            EmotionalState.VOLATILE: 0.3,
            EmotionalState.RECEPTIVE: 0.2,
            EmotionalState.GUARDED: -0.1
        }
        
        probability = base_probability + state_modifiers[target.emotional_profile.emotional_state]
        
        # Risk score modifier
        probability += (target.target_risk_score / 10) * 0.2
        
        # Vulnerability count modifier
        probability += len(target.vulnerabilities) * 0.05
        
        return min(max(probability, 0.1), 0.9)  # Clamp between 10% and 90%
    
    def _recommend_tactics(self, target: SocialEngineeringTarget) -> List[str]:
        """Recommend specific tactics based on target profile"""
        tactics = []
        
        for vuln in target.vulnerabilities:
            if vuln == 'ego_driven':
                tactics.append('Flattery and recognition-based approaches')
            elif vuln == 'isolation_tendency':
                tactics.append('Social validation and belonging tactics')
            elif vuln == 'career_anxiety':
                tactics.append('Professional opportunity and security appeals')
            elif vuln == 'financial_stress':
                tactics.append('Financial incentive and relief positioning')
                
        if not tactics:
            tactics.append('General trust-building and rapport development')
            
        return tactics
    
    def _identify_risk_mitigation(self, target: SocialEngineeringTarget) -> List[str]:
        """Identify risk mitigation strategies"""
        mitigations = [
            'Maintain plausible deniability throughout operation',
            'Use layered identity masks and compartmentalization',
            'Implement rapid disengagement protocols',
            'Monitor for counter-surveillance indicators'
        ]
        
        if target.organizational_criticality >= 8:
            mitigations.append('Enhanced operational security due to high-value target')
            
        if target.digital_exposure >= 8:
            mitigations.append('Digital forensics countermeasures required')
            
        return mitigations
    
    def _process_stage_interaction(self, 
                                 operation: LongConOperation,
                                 target: SocialEngineeringTarget, 
                                 interaction_type: str,
                                 interaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process interaction and update operation metrics"""
        results = {'advance_stage': False}
        
        # Update trust level based on interaction
        trust_increase = interaction_data.get('trust_impact', 0.1)
        operation.trust_level = min(operation.trust_level + trust_increase, 1.0)
        
        # Update dependency level  
        dependency_increase = interaction_data.get('dependency_impact', 0.05)
        operation.dependency_level = min(operation.dependency_level + dependency_increase, 1.0)
        
        # Check stage advancement criteria
        stage_thresholds = {
            1: 0.3,  # Perception Engineering → Trust Building
            2: 0.6,  # Trust Building → Exploit Trigger  
            3: 0.8,  # Exploit Trigger → Behavioral Modification
            4: 0.9   # Behavioral Modification → Complete
        }
        
        if operation.current_stage in stage_thresholds:
            if operation.trust_level >= stage_thresholds[operation.current_stage]:
                results['advance_stage'] = True
                
        results['current_trust'] = operation.trust_level
        results['current_dependency'] = operation.dependency_level
        results['current_stage'] = operation.current_stage
        
        return results
    
    def _generate_target_id(self, name: str) -> str:
        """Generate unique target identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name_hash = hashlib.md5(name.encode()).hexdigest()[:8]
        return f"SE_{name_hash}_{timestamp}"
    
    def _generate_operation_id(self, target_id: str) -> str:
        """Generate unique operation identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        op_hash = hashlib.md5(f"{target_id}_{timestamp}".encode()).hexdigest()[:8]
        return f"OP_{op_hash}_{timestamp}"
    
    def _log_operation(self, operation_data: Dict[str, Any]) -> None:
        """Log operation for audit trail"""
        self.operation_log.append(operation_data)


def get_human_failpoint_database() -> List[Dict[str, str]]:
    """
    Comprehensive human failpoint mapping for vulnerability exploitation
    """
    return [
        {
            "vulnerability": "Ego",
            "exploit_style": "Praise + Flattery",
            "psychological_trigger": "Need for recognition and validation",
            "risk_reduction_counter": "Peer-reviewed feedback protocols",
            "example_approach": "Your expertise is exactly what this project needs"
        },
        {
            "vulnerability": "Guilt", 
            "exploit_style": "Victim story + urgency",
            "psychological_trigger": "Moral obligation and empathy",
            "risk_reduction_counter": "Cross-check identity chain",
            "example_approach": "People are suffering and you're the only one who can help"
        },
        {
            "vulnerability": "Isolation",
            "exploit_style": "Belonging bait (clubs/groups)",
            "psychological_trigger": "Need for social connection",
            "risk_reduction_counter": "Verified org charts and social proof",
            "example_approach": "Join our exclusive group of industry experts"
        },
        {
            "vulnerability": "Overconfidence",
            "exploit_style": "Technical jargon mirroring",
            "psychological_trigger": "Desire to demonstrate expertise",
            "risk_reduction_counter": "Reverse interview prompts",
            "example_approach": "I'd love to get your expert opinion on this complex issue"
        },
        {
            "vulnerability": "Ideological Bias",
            "exploit_style": "Fake cause alignment", 
            "psychological_trigger": "Confirmation bias and tribal loyalty",
            "risk_reduction_counter": "Multi-auth factor validation",
            "example_approach": "We share the same values and fight for the same cause"
        },
        {
            "vulnerability": "Curiosity",
            "exploit_style": "Obscure challenge lure",
            "psychological_trigger": "Need to solve puzzles and mysteries",
            "risk_reduction_counter": "Content pre-scan sandboxing", 
            "example_approach": "Here's an interesting puzzle I thought you might enjoy"
        },
        {
            "vulnerability": "Authority Compliance",
            "exploit_style": "Impersonation of authority figures",
            "psychological_trigger": "Ingrained obedience to hierarchy",
            "risk_reduction_counter": "Independent verification procedures",
            "example_approach": "This is urgent directive from senior management"
        },
        {
            "vulnerability": "Time Pressure",
            "exploit_style": "Artificial urgency creation",
            "psychological_trigger": "Stress-induced decision shortcuts",
            "risk_reduction_counter": "Mandatory cooling-off periods",
            "example_approach": "We need your response within the next hour"
        }
    ]


def get_advanced_manipulation_techniques() -> Dict[str, Dict[str, str]]:
    """
    Advanced psychological manipulation techniques for sophisticated operations
    """
    return {
        "emotional_anchoring": {
            "description": "Create strong emotional associations with the manipulator",
            "technique": "Share personal vulnerabilities to create false intimacy",
            "example": "I've been going through a difficult divorce myself..."
        },
        "cognitive_dissonance_exploitation": {
            "description": "Exploit the discomfort of contradictory beliefs",
            "technique": "Present information that conflicts with existing beliefs",
            "example": "I know this contradicts what you've heard, but the real truth is..."
        },
        "social_proof_manipulation": {
            "description": "Use fake social validation to influence behavior",
            "technique": "Reference non-existent peer approval or participation",
            "example": "All the other department heads have already signed off on this..."
        },
        "reciprocity_exploitation": {
            "description": "Create artificial debt through unsolicited favors",
            "technique": "Provide unexpected help to create obligation",
            "example": "I helped you with that report, now I need a small favor..."
        },
        "scarcity_manipulation": {
            "description": "Create false sense of limited opportunity",
            "technique": "Impose artificial deadlines and availability limits",
            "example": "This opportunity is only available to three people..."
        },
        "commitment_consistency": {
            "description": "Leverage desire to appear consistent with past statements",
            "technique": "Reference previous commitments or stated beliefs",
            "example": "You mentioned you care about security, so surely you'll..."
        }
    }


if __name__ == "__main__":
    # Example usage
    se_framework = SocialEngineeringFramework()
    
    # Create target profile
    emotional_data = {
        'isolation': 7,      # High isolation
        'insecurity': 6,     # Moderate career insecurity  
        'recognition': 8,    # High need for recognition
        'ideology': 4,       # Low ideological bias
        'financial': 3       # Low financial pressure
    }
    
    additional_data = {
        'digital_exposure': 8,
        'org_criticality': 7,
        'ego_behavior': 9
    }
    
    target = se_framework.create_target_profile(
        "Sarah Chen",
        "Senior Security Analyst", 
        "CyberTech Solutions",
        emotional_data,
        additional_data
    )
    
    print(f"Target created: {target.name}")
    print(f"Risk Score: {target.target_risk_score}")
    print(f"Emotional State: {target.emotional_profile.emotional_state.value}")
    print(f"Vulnerabilities: {', '.join(target.vulnerabilities)}")
    
    # Design attack approach
    approach = se_framework.design_attack_approach(target.target_id)
    print(f"\nOptimal Channel: {approach['optimal_channel'].value}")
    print(f"Pretext: {approach['pretext']}")
    print(f"Success Probability: {approach['success_probability']:.2f}")
    
    # Get manipulation script
    script = se_framework.get_emotional_manipulation_script(target.target_id, "initial_contact")
    print(f"\nManipulation Script:")
    for i, line in enumerate(script, 1):
        print(f"{i}. {line}")
    
    # Initiate long-con operation
    operation = se_framework.initiate_long_con_operation(
        target.target_id,
        "Technology journalist researching industry trends"
    )
    
    print(f"\nLong-con operation initiated: {operation.operation_id}")
    
    # Execute first stage interaction
    interaction_data = {
        'trust_impact': 0.15,
        'dependency_impact': 0.05,
        'interaction_success': True
    }
    
    results = se_framework.execute_long_con_stage(
        operation.operation_id,
        "initial_contact",
        interaction_data
    )
    
    print(f"Stage 1 executed - Trust Level: {results['current_trust']:.2f}")
    
    # Display attack surface matrix
    print(f"\nAttack Surface Matrix:")
    matrix = se_framework.get_attack_surface_matrix()
    for channel in matrix:
        print(f"- {channel['channel']}: {channel['entry_strategy']} (Risk: {channel['risk_level']})")
    
    # ==========================================
    # MITNICK METHODOLOGY ENHANCEMENTS DEMO
    # ==========================================
    
    if MITNICK_METHODOLOGIES_AVAILABLE:
        print(f"\n" + "="*60)
        print("MITNICK METHODOLOGY ENHANCEMENTS DEMO")
        print("="*60)
        
        # Perform Mitnick vulnerability assessment
        print("\n1. MITNICK VULNERABILITY ASSESSMENT")
        print("-" * 40)
        
        assessment = se_framework.perform_mitnick_vulnerability_assessment(target.target_id)
        print(f"✓ Vulnerability Assessment Complete")
        print(f"✓ Success Probability: {assessment.success_probability:.2%}")
        print(f"✓ Detection Risk: {assessment.detection_risk:.2%}")
        print(f"✓ Susceptible Techniques: {[t.value for t in assessment.susceptible_techniques[:3]]}")
        
        # Design Mitnick attack sequence
        print("\n2. MITNICK ATTACK SEQUENCE DESIGN")
        print("-" * 40)
        
        attack_seq = se_framework.design_mitnick_attack_sequence(target.target_id, "credential_theft")
        print(f"✓ Primary Technique: {attack_seq['primary_technique'].value}")
        print(f"✓ Attack Chain: {' -> '.join(attack_seq['attack_chain'])}")
        print(f"✓ Estimated Duration: {attack_seq['estimated_duration']}")
        print(f"✓ Psychological Hooks: {attack_seq['psychological_hooks'][:2]}")
        
        # Execute a Mitnick technique
        print("\n3. MITNICK TECHNIQUE EXECUTION")
        print("-" * 40)
        
        pretext_data = {
            "pretext": "IT Security conducting mandatory compliance review",
            "urgency_level": "high",
            "authority_level": "senior"
        }
        
        execution_result = se_framework.execute_mitnick_technique(
            target.target_id,
            MitnickAttackVector.AUTHORITY_IMPERSONATION,
            pretext_data
        )
        
        print(f"✓ Technique: {execution_result['technique']}")
        print(f"✓ Success: {execution_result['success']}")
        print(f"✓ Trust Impact: {execution_result.get('trust_impact', 0):.2f}")
        
        # Show case studies
        print("\n4. MITNICK CASE STUDIES")
        print("-" * 40)
        
        case_studies = se_framework.get_mitnick_case_studies()
        for study_name, study_data in list(case_studies.items())[:2]:
            print(f"✓ {study_name.replace('_', ' ').title()}")
            print(f"  Technique: {study_data['technique']}")
            print(f"  Key Lesson: {study_data['lessons'][0]}")
    
    else:
        print("\nMitnick methodologies not available - install mitnick_se_methodologies module")


# ==========================================
# MITNICK METHODOLOGY ENHANCEMENTS
# ==========================================

def add_mitnick_methods_to_framework():
    """
    Add Mitnick methodology methods to SocialEngineeringFramework class
    """
    
    def perform_mitnick_vulnerability_assessment(self, target_id: str) -> MitnickVulnerabilityAssessment:
        """
        Perform Mitnick-style vulnerability assessment on target
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
        
        target = self.targets[target_id]
        
        # Calculate Mitnick-specific vulnerability factors
        vulnerability_factors = {
            "authority_deference": getattr(target.emotional_profile, 'authority_deference', 0.5),
            "helpfulness_level": getattr(target.emotional_profile, 'helpfulness_level', 0.5),
            "technical_intimidation": getattr(target.emotional_profile, 'technical_intimidation', 0.5),
            "time_pressure_susceptibility": getattr(target.emotional_profile, 'time_pressure_susceptibility', 0.5),
            "security_awareness": max(0.1, 1.0 - (target.digital_exposure / 10.0)),
            "policy_compliance": max(0.2, 1.0 - (target.prior_compromise_signs / 10.0)),
            "ego_vulnerability": min(1.0, target.ego_behavior_score / 10.0)
        }
        
        # Determine susceptible techniques based on vulnerability profile
        susceptible_techniques = []
        
        if vulnerability_factors["authority_deference"] > 0.6:
            susceptible_techniques.append(MitnickAttackVector.AUTHORITY_IMPERSONATION)
        
        if vulnerability_factors["helpfulness_level"] > 0.7:
            susceptible_techniques.append(MitnickAttackVector.REVERSE_SOCIAL_ENGINEERING)
            susceptible_techniques.append(MitnickAttackVector.INNOCUOUS_INFO_COLLECTION)
        
        if vulnerability_factors["technical_intimidation"] > 0.5:
            susceptible_techniques.append(MitnickAttackVector.TECHNICAL_PROBLEM_PRETEXT)
        
        if vulnerability_factors["time_pressure_susceptibility"] > 0.6:
            susceptible_techniques.append(MitnickAttackVector.URGENCY_PRESSURE)
        
        if vulnerability_factors["security_awareness"] < 0.5:
            susceptible_techniques.append(MitnickAttackVector.INFO_VALIDATION_ATTACK)
            susceptible_techniques.append(MitnickAttackVector.TRUST_BUILDING_REPEATED)
        
        # Generate recommended attack chain
        recommended_chain = self._generate_mitnick_attack_chain(susceptible_techniques, vulnerability_factors)
        
        # Calculate success probability and detection risk
        success_probability = self._calculate_mitnick_success_probability(vulnerability_factors, recommended_chain)
        detection_risk = self._calculate_mitnick_detection_risk(target, recommended_chain)
        
        # Identify resistance factors
        resistance_factors = []
        if vulnerability_factors["security_awareness"] > 0.7:
            resistance_factors.append("High security awareness")
        if vulnerability_factors["policy_compliance"] > 0.8:
            resistance_factors.append("Strong policy compliance")
        if target.organizational_criticality > 8:
            resistance_factors.append("High-value target with additional protections")
        
        assessment = MitnickVulnerabilityAssessment(
            target_id=target_id,
            vulnerability_factors=vulnerability_factors,
            susceptible_techniques=susceptible_techniques,
            resistance_factors=resistance_factors,
            recommended_attack_chain=recommended_chain,
            success_probability=success_probability,
            detection_risk=detection_risk
        )
        
        if not hasattr(self, 'vulnerability_assessments'):
            self.vulnerability_assessments = {}
        self.vulnerability_assessments[target_id] = assessment
        return assessment
    
    def design_mitnick_attack_sequence(self, target_id: str, objective: str) -> Dict[str, Any]:
        """
        Design attack sequence using Mitnick methodologies
        """
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
        
        # Perform vulnerability assessment if not already done
        if not hasattr(self, 'vulnerability_assessments') or target_id not in self.vulnerability_assessments:
            assessment = self.perform_mitnick_vulnerability_assessment(target_id)
        else:
            assessment = self.vulnerability_assessments[target_id]
        
        # Select optimal technique based on objective and vulnerability
        technique_mapping = {
            "credential_theft": [MitnickAttackVector.TRUST_BUILDING_REPEATED, MitnickAttackVector.TECHNICAL_PROBLEM_PRETEXT],
            "information_gathering": [MitnickAttackVector.INNOCUOUS_INFO_COLLECTION, MitnickAttackVector.INFO_VALIDATION_ATTACK],
            "access_elevation": [MitnickAttackVector.AUTHORITY_IMPERSONATION, MitnickAttackVector.URGENCY_PRESSURE],
            "system_access": [MitnickAttackVector.REVERSE_SOCIAL_ENGINEERING, MitnickAttackVector.TECHNICAL_PROBLEM_PRETEXT]
        }
        
        objective_techniques = technique_mapping.get(objective, assessment.susceptible_techniques)
        
        # Build comprehensive attack sequence
        attack_sequence = {
            "objective": objective,
            "target_id": target_id,
            "primary_technique": objective_techniques[0] if objective_techniques else MitnickAttackVector.TRUST_BUILDING_REPEATED,
            "attack_chain": assessment.recommended_attack_chain,
            "estimated_duration": self._estimate_attack_duration(assessment.recommended_attack_chain),
            "success_probability": assessment.success_probability,
            "detection_risk": assessment.detection_risk,
            "pretext_recommendations": self._generate_mitnick_pretexts(assessment),
            "psychological_hooks": self._identify_psychological_hooks(target_id, assessment),
            "countermeasure_evasion": self._generate_evasion_strategies(assessment)
        }
        
        return attack_sequence
    
    def execute_mitnick_technique(self, target_id: str, technique: MitnickAttackVector, pretext_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute specific Mitnick technique against target
        """
        if not MITNICK_METHODOLOGIES_AVAILABLE:
            return {"error": "Mitnick methodologies not available"}
        
        target = self.targets.get(target_id)
        if not target:
            return {"error": f"Target {target_id} not found"}
        
        # Get technique details from Mitnick extractor
        technique_name = technique.value
        if hasattr(self, 'mitnick_techniques') and technique_name in self.mitnick_techniques:
            mitnick_technique = self.mitnick_techniques[technique_name]
        else:
            # Create mock technique for simulation
            mitnick_technique = type('MockTechnique', (), {
                'name': technique_name,
                'psychological_principles': [],
                'effectiveness_rating': 0.7
            })()
        
        # Simulate technique execution
        execution_result = {
            "technique": technique.value,
            "target_id": target_id,
            "pretext_used": pretext_data.get("pretext", "Generic pretext"),
            "psychological_principles": getattr(mitnick_technique, 'psychological_principles', []),
            "execution_timestamp": datetime.now(),
            "success": self._simulate_technique_success(target, mitnick_technique, pretext_data),
            "information_gathered": [],
            "trust_impact": 0.0,
            "detection_indicators": []
        }
        
        # Calculate technique-specific results
        if execution_result["success"]:
            execution_result.update(self._process_successful_technique(target, mitnick_technique, pretext_data))
        else:
            execution_result.update(self._process_failed_technique(target, mitnick_technique, pretext_data))
        
        # Log the execution
        self._log_operation({
            "action": "mitnick_technique_executed",
            "target_id": target_id,
            "technique": technique.value,
            "success": execution_result["success"],
            "timestamp": datetime.now()
        })
        
        return execution_result
    
    def get_mitnick_case_studies(self) -> Dict[str, Any]:
        """
        Return relevant Mitnick case studies for training purposes
        """
        return {
            "creditchex_information_chain": {
                "technique": "Information Validation Attack",
                "description": "Multi-step information gathering to obtain credit check access",
                "phases": [
                    "Gather merchant ID terminology from bank employee",
                    "Impersonate CreditChex for survey to get bank details", 
                    "Use gathered info to impersonate bank to CreditChex"
                ],
                "psychological_principles": ["authority", "helpfulness", "trust"],
                "lessons": [
                    "Seemingly innocuous information enables larger attacks",
                    "Authority validation through insider knowledge",
                    "Chain attacks compound credibility"
                ]
            },
            
            "studio_video_trust_building": {
                "technique": "Trust Building Through Repeated Contact",
                "description": "Establishing relationship before credential request",
                "phases": [
                    "Initial friendly contact as fellow manager",
                    "Multiple helpful interactions over time",
                    "Technical problem pretext for final credential theft"
                ],
                "psychological_principles": ["trust", "reciprocity", "authority"],
                "lessons": [
                    "Repeated contact builds false familiarity",
                    "Technical problems justify unusual requests",
                    "Established trust bypasses verification procedures"
                ]
            }
        }
    
    # Helper methods
    def _generate_mitnick_attack_chain(self, susceptible_techniques: List[MitnickAttackVector], vulnerability_factors: Dict[str, float]) -> List[str]:
        """Generate optimal attack chain based on vulnerabilities"""
        chain = []
        
        # Always start with innocuous information gathering
        if MitnickAttackVector.INNOCUOUS_INFO_COLLECTION in susceptible_techniques:
            chain.append("innocuous_info_collection")
        
        # Build trust if target is susceptible
        if vulnerability_factors.get("helpfulness_level", 0) > 0.6:
            chain.append("trust_building_repeated")
        
        # Add validation attack if security awareness is low
        if vulnerability_factors.get("security_awareness", 1.0) < 0.5:
            chain.append("info_validation_attack")
        
        # Add primary exploitation technique
        if MitnickAttackVector.AUTHORITY_IMPERSONATION in susceptible_techniques:
            chain.append("authority_impersonation")
        elif MitnickAttackVector.TECHNICAL_PROBLEM_PRETEXT in susceptible_techniques:
            chain.append("technical_problem_pretext")
        elif MitnickAttackVector.REVERSE_SOCIAL_ENGINEERING in susceptible_techniques:
            chain.append("reverse_social_engineering")
        
        return chain
    
    def _calculate_mitnick_success_probability(self, vulnerability_factors: Dict[str, float], attack_chain: List[str]) -> float:
        """Calculate success probability based on Mitnick analysis"""
        base_probability = sum(vulnerability_factors.values()) / len(vulnerability_factors)
        
        # Adjust for attack chain complexity
        complexity_modifier = 0.9 ** (len(attack_chain) - 1)
        
        # Adjust for specific vulnerabilities
        if vulnerability_factors.get("authority_deference", 0) > 0.8:
            base_probability *= 1.2
        if vulnerability_factors.get("security_awareness", 1.0) < 0.3:
            base_probability *= 1.3
        
        return min(0.95, base_probability * complexity_modifier)
    
    def _calculate_mitnick_detection_risk(self, target: SocialEngineeringTarget, attack_chain: List[str]) -> float:
        """Calculate detection risk based on target profile and attack chain"""
        base_risk = target.organizational_criticality / 10.0
        
        # Increase risk for complex chains
        chain_risk = len(attack_chain) * 0.1
        
        # Decrease risk for high trust/low awareness targets
        awareness_modifier = getattr(target.emotional_profile, 'authority_deference', 0.5)
        
        return min(0.9, base_risk + chain_risk - awareness_modifier)
    
    def _generate_mitnick_pretexts(self, assessment: MitnickVulnerabilityAssessment) -> List[str]:
        """Generate Mitnick-style pretexts based on vulnerability assessment"""
        pretexts = []
        
        for technique in assessment.susceptible_techniques:
            if technique == MitnickAttackVector.AUTHORITY_IMPERSONATION:
                pretexts.append("Senior manager from corporate office")
                pretexts.append("IT security auditor conducting compliance review")
            elif technique == MitnickAttackVector.TECHNICAL_PROBLEM_PRETEXT:
                pretexts.append("System administrator fixing network connectivity issues")
                pretexts.append("Help desk technician resolving authentication problems")
            elif technique == MitnickAttackVector.REVERSE_SOCIAL_ENGINEERING:
                pretexts.append("Technical support offering to help with system issues")
                pretexts.append("Vendor providing assistance with software problems")
        
        return pretexts
    
    def _identify_psychological_hooks(self, target_id: str, assessment: MitnickVulnerabilityAssessment) -> List[str]:
        """Identify psychological hooks for target based on Mitnick analysis"""
        target = self.targets[target_id]
        hooks = []
        
        if assessment.vulnerability_factors.get("authority_deference", 0) > 0.7:
            hooks.append("Authority compliance - emphasize senior position")
        
        if assessment.vulnerability_factors.get("helpfulness_level", 0) > 0.7:
            hooks.append("Reciprocity - offer help first, then request favor")
        
        if target.emotional_profile.recognition_desire > 7:
            hooks.append("Recognition - acknowledge expertise and competence")
        
        if assessment.vulnerability_factors.get("time_pressure_susceptibility", 0) > 0.6:
            hooks.append("Urgency - create artificial time constraints")
        
        return hooks
    
    def _generate_evasion_strategies(self, assessment: MitnickVulnerabilityAssessment) -> List[str]:
        """Generate evasion strategies based on resistance factors"""
        strategies = []
        
        if "High security awareness" in assessment.resistance_factors:
            strategies.append("Use reverse social engineering to make target initiate contact")
            strategies.append("Leverage established business relationships")
        
        if "Strong policy compliance" in assessment.resistance_factors:
            strategies.append("Frame requests as policy compliance requirements")
            strategies.append("Use authority figures to override policy concerns")
        
        if assessment.detection_risk > 0.6:
            strategies.append("Use multiple small interactions instead of single large request")
            strategies.append("Employ time delays between interaction phases")
        
        return strategies
    
    def _estimate_attack_duration(self, attack_chain: List[str]) -> timedelta:
        """Estimate total attack duration based on chain complexity"""
        base_duration = timedelta(hours=2)  # Base time per technique
        return base_duration * len(attack_chain)
    
    def _simulate_technique_success(self, target: SocialEngineeringTarget, technique, pretext_data: Dict[str, Any]) -> bool:
        """Simulate technique execution success"""
        # Calculate success based on technique effectiveness and target vulnerability
        base_success = getattr(technique, 'effectiveness_rating', 0.7)
        
        # Adjust for target-specific factors
        vulnerability_modifier = 1.0
        if hasattr(target.emotional_profile, 'authority_deference'):
            vulnerability_modifier = target.emotional_profile.authority_deference
        
        # Random factor for simulation
        random_factor = random.random()
        
        return (base_success * vulnerability_modifier) > random_factor
    
    def _process_successful_technique(self, target: SocialEngineeringTarget, technique, pretext_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process results of successful technique execution"""
        return {
            "information_gathered": [
                f"Target responded positively to {getattr(technique, 'name', 'technique')}",
                f"Confirmed susceptibility to psychological manipulation"
            ],
            "trust_impact": random.uniform(0.1, 0.3),
            "detection_indicators": []
        }
    
    def _process_failed_technique(self, target: SocialEngineeringTarget, technique, pretext_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process results of failed technique execution"""
        return {
            "information_gathered": [],
            "trust_impact": random.uniform(-0.2, -0.1),
            "detection_indicators": [
                "Target showed suspicion during interaction",
                "Verification procedures were initiated",
                "Request was escalated to supervisor"
            ]
        }
    
    # Add methods to the class
    SocialEngineeringFramework.perform_mitnick_vulnerability_assessment = perform_mitnick_vulnerability_assessment
    SocialEngineeringFramework.design_mitnick_attack_sequence = design_mitnick_attack_sequence
    SocialEngineeringFramework.execute_mitnick_technique = execute_mitnick_technique
    SocialEngineeringFramework.get_mitnick_case_studies = get_mitnick_case_studies
    SocialEngineeringFramework._generate_mitnick_attack_chain = _generate_mitnick_attack_chain
    SocialEngineeringFramework._calculate_mitnick_success_probability = _calculate_mitnick_success_probability
    SocialEngineeringFramework._calculate_mitnick_detection_risk = _calculate_mitnick_detection_risk
    SocialEngineeringFramework._generate_mitnick_pretexts = _generate_mitnick_pretexts
    SocialEngineeringFramework._identify_psychological_hooks = _identify_psychological_hooks
    SocialEngineeringFramework._generate_evasion_strategies = _generate_evasion_strategies
    SocialEngineeringFramework._estimate_attack_duration = _estimate_attack_duration
    SocialEngineeringFramework._simulate_technique_success = _simulate_technique_success
    SocialEngineeringFramework._process_successful_technique = _process_successful_technique
    SocialEngineeringFramework._process_failed_technique = _process_failed_technique

# Apply the enhancements
add_mitnick_methods_to_framework()
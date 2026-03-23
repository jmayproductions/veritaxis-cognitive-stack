"""
Occult Behavioral Analysis Module
==================================

Advanced behavioral profiling and analysis for occult crimes, cult dynamics,
and religious extremism. Integrates with psychological reasoning frameworks
and existing CSI/OSINT behavioral analysis systems.

Core Capabilities:
- Religious extremism behavioral profiling
- Cult leader psychology analysis
- Ritualistic motivation assessment
- Group dynamics in religious violence
- Radicalization pathway analysis
- Cult member victimology
- Deprogramming assessment
- Threat prediction modeling

Integration Points:
- Psychological Reasoning (CSI Integration)
- Serial Predator Investigation (Behavioral Analysis)
- Social Engineering (Cult Manipulation)
- Psychological Warfare (Cult of Personality)
- Ritual Crime Investigation Core
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, Counter
import statistics


# ============================================================================
# ENUMERATIONS
# ============================================================================

class CultLeadershipType(Enum):
    """Types of cult leadership structures"""
    CHARISMATIC_AUTOCRAT = "charismatic_autocrat"
    PROPHETIC_VISIONARY = "prophetic_visionary"
    HIERARCHICAL_COLLECTIVE = "hierarchical_collective"
    DECENTRALIZED_IDEOLOGY = "decentralized_ideology"
    FAMILY_DYNASTY = "family_dynasty"


class CultMemberPsychology(Enum):
    """Psychological profiles of cult members"""
    SEEKER = "seeker"  # Searching for meaning/belonging
    DEVOTEE = "devotee"  # True believer, fully committed
    COERCED = "coerced"  # Forced/manipulated participation
    OPPORTUNIST = "opportunist"  # Using cult for personal gain
    GENERATIONAL = "generational"  # Born/raised in cult
    TRAUMATIZED = "traumatized"  # Trauma bonded to group


class RadicalizationStage(Enum):
    """Stages of radicalization process"""
    PRE_RADICALIZATION = "pre_radicalization"
    SELF_IDENTIFICATION = "self_identification"
    INDOCTRINATION = "indoctrination"
    JIHADIZATION_ACTIVATION = "jihadization_activation"
    POST_ATTACK = "post_attack"


class MotivationalDriver(Enum):
    """Primary motivational drivers for ritual violence"""
    IDEOLOGICAL_BELIEF = "ideological_belief"
    SPIRITUAL_TRANSCENDENCE = "spiritual_transcendence"
    POWER_CONTROL = "power_control"
    REVENGE_PUNISHMENT = "revenge_punishment"
    APOCALYPTIC_FULFILLMENT = "apocalyptic_fulfillment"
    INITIATION_BELONGING = "initiation_belonging"
    FINANCIAL_EXPLOITATION = "financial_exploitation"
    PSYCHOTIC_DELUSION = "psychotic_delusion"


class GroupCohesionMechanism(Enum):
    """Mechanisms maintaining cult cohesion"""
    ISOLATION_DEPENDENCY = "isolation_dependency"
    FEAR_PUNISHMENT = "fear_punishment"
    LOVE_BOMBING = "love_bombing"
    THOUGHT_CONTROL = "thought_control"
    INFORMATION_CONTROL = "information_control"
    PEER_PRESSURE = "peer_pressure"
    RITUAL_BONDING = "ritual_bonding"
    TRAUMA_BONDING = "trauma_bonding"


class DeprogrammingPotential(Enum):
    """Assessment of deprogramming potential"""
    HIGH_RECEPTIVE = "high_receptive"
    MODERATE_QUESTIONING = "moderate_questioning"
    LOW_RESISTANT = "low_resistant"
    ZERO_ZEALOT = "zero_zealot"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class CultLeaderProfile:
    """Psychological profile of cult leader"""
    leader_id: str
    leader_name: str
    cult_affiliation: str
    
    # Leadership characteristics
    leadership_type: CultLeadershipType
    charisma_level: float = 0.0  # 0.0-1.0
    narcissism_indicators: List[str] = field(default_factory=list)
    psychopathy_traits: List[str] = field(default_factory=list)
    
    # Control mechanisms
    manipulation_techniques: List[str] = field(default_factory=list)
    fear_tactics: List[str] = field(default_factory=list)
    reward_systems: List[str] = field(default_factory=list)
    isolation_methods: List[str] = field(default_factory=list)
    
    # Ideological framework
    core_beliefs: List[str] = field(default_factory=list)
    apocalyptic_narrative: str = ""
    enemy_construction: List[str] = field(default_factory=list)
    utopian_promises: List[str] = field(default_factory=list)
    
    # Behavioral patterns
    sexual_exploitation: bool = False
    financial_exploitation: bool = False
    violence_authorization: bool = False
    martyr_complex: bool = False
    messiah_complex: bool = False
    
    # Risk assessment
    violence_prediction_score: float = 0.0  # 0.0-1.0
    mass_casualty_potential: bool = False
    suicide_pact_likelihood: float = 0.0  # 0.0-1.0
    
    # Historical patterns
    past_violence: List[Dict[str, str]] = field(default_factory=list)
    escalation_trajectory: str = ""
    trigger_events: List[str] = field(default_factory=list)


@dataclass
class CultMemberProfile:
    """Profile of cult member for victimology/threat assessment"""
    member_id: str
    member_name: str
    cult_affiliation: str
    
    # Member psychology
    member_psychology: CultMemberPsychology
    vulnerability_factors: List[str] = field(default_factory=list)
    pre_cult_trauma: List[str] = field(default_factory=list)
    
    # Involvement level
    membership_duration: timedelta = timedelta(days=0)
    commitment_level: float = 0.0  # 0.0-1.0
    leadership_position: str = ""
    recruitment_count: int = 0
    
    # Indoctrination assessment
    belief_internalization: float = 0.0  # 0.0-1.0
    critical_thinking_suppression: float = 0.0  # 0.0-1.0
    outside_relationship_deterioration: float = 0.0  # 0.0-1.0
    financial_entanglement: float = 0.0  # 0.0-1.0
    
    # Behavioral indicators
    behavioral_changes: List[str] = field(default_factory=list)
    emotional_state: str = ""
    cognitive_dissonance_signs: List[str] = field(default_factory=list)
    exit_attempts: int = 0
    
    # Deprogramming assessment
    deprogramming_potential: DeprogrammingPotential
    family_support_available: bool = False
    questioning_indicators: List[str] = field(default_factory=list)
    external_connections: List[str] = field(default_factory=list)
    
    # Risk factors
    violence_risk: float = 0.0  # 0.0-1.0
    self_harm_risk: float = 0.0  # 0.0-1.0
    victimization_ongoing: bool = False


@dataclass
class RadicalizationPathway:
    """Analysis of radicalization pathway"""
    pathway_id: str
    subject_id: str
    
    # Radicalization tracking
    current_stage: RadicalizationStage
    radicalization_timeline: List[Dict[str, Any]] = field(default_factory=list)
    
    # Pre-radicalization factors
    pre_existing_grievances: List[str] = field(default_factory=list)
    identity_crisis_indicators: List[str] = field(default_factory=list)
    social_marginalization: bool = False
    economic_hardship: bool = False
    
    # Self-identification phase
    ideology_exposure_sources: List[str] = field(default_factory=list)
    online_radicalization: bool = False
    peer_influence: List[str] = field(default_factory=list)
    charismatic_recruiter: str = ""
    
    # Indoctrination phase
    indoctrination_methods: List[str] = field(default_factory=list)
    isolation_tactics_employed: List[str] = field(default_factory=list)
    identity_transformation: str = ""
    us_vs_them_adoption: float = 0.0  # 0.0-1.0
    
    # Activation phase
    violence_justification_narrative: str = ""
    target_identification: List[str] = field(default_factory=list)
    operational_planning: bool = False
    capability_acquisition: List[str] = field(default_factory=list)
    
    # Intervention opportunities
    disengagement_windows: List[Dict[str, str]] = field(default_factory=list)
    counter_narrative_susceptibility: float = 0.0  # 0.0-1.0
    relationship_leverage_points: List[str] = field(default_factory=list)


@dataclass
class RitualisticMotivationProfile:
    """Assessment of ritualistic motivation for violence"""
    profile_id: str
    subject_id: str
    
    # Primary motivation
    primary_driver: MotivationalDriver
    secondary_drivers: List[MotivationalDriver] = field(default_factory=list)
    
    # Ideological beliefs
    core_ideology: str = ""
    religious_framework: str = ""
    apocalyptic_timeline: str = ""
    divine_mandate_belief: bool = False
    
    # Spiritual/transcendence seeking
    spiritual_goals: List[str] = field(default_factory=list)
    transcendence_methods: List[str] = field(default_factory=list)
    mystical_experiences_reported: List[str] = field(default_factory=list)
    altered_consciousness_use: bool = False
    
    # Power/control dynamics
    power_fantasies: List[str] = field(default_factory=list)
    control_mechanisms_valued: List[str] = field(default_factory=list)
    submission_enforcement: List[str] = field(default_factory=list)
    
    # Revenge/punishment mindset
    perceived_wrongs: List[str] = field(default_factory=list)
    target_selection_criteria: str = ""
    retribution_theology: str = ""
    
    # Initiation/belonging needs
    group_acceptance_importance: float = 0.0  # 0.0-1.0
    status_seeking: bool = False
    loyalty_demonstration_pressure: float = 0.0  # 0.0-1.0
    
    # Psychotic elements
    delusional_beliefs: List[str] = field(default_factory=list)
    hallucinations_reported: bool = False
    reality_testing_impairment: float = 0.0  # 0.0-1.0
    psychiatric_history: List[str] = field(default_factory=list)


@dataclass
class GroupDynamicsAnalysis:
    """Analysis of cult/extremist group dynamics"""
    group_id: str
    group_name: str
    
    # Group structure
    size_estimate: int = 0
    hierarchy_levels: int = 0
    subgroup_factions: List[str] = field(default_factory=list)
    
    # Cohesion mechanisms
    primary_cohesion_mechanisms: List[GroupCohesionMechanism] = field(default_factory=list)
    ritual_practices: List[str] = field(default_factory=list)
    shared_trauma_events: List[str] = field(default_factory=list)
    information_isolation_level: float = 0.0  # 0.0-1.0
    
    # Decision-making processes
    decision_authority: str = ""  # leader, collective, hierarchical
    dissent_tolerance: float = 0.0  # 0.0-1.0
    internal_punishment_systems: List[str] = field(default_factory=list)
    
    # Group psychology
    groupthink_indicators: List[str] = field(default_factory=list)
    deindividuation_level: float = 0.0  # 0.0-1.0
    conformity_pressure: float = 0.0  # 0.0-1.0
    moral_disengagement_mechanisms: List[str] = field(default_factory=list)
    
    # Violence dynamics
    collective_violence_threshold: float = 0.0  # 0.0-1.0
    escalation_patterns: List[str] = field(default_factory=list)
    internal_violence: bool = False
    external_violence: bool = False
    
    # Dissolution risks
    fragmentation_indicators: List[str] = field(default_factory=list)
    leadership_succession_crisis: bool = False
    resource_depletion: bool = False
    external_pressure_impact: float = 0.0  # 0.0-1.0


@dataclass
class ThreatPredictionModel:
    """Predictive model for ritual violence threats"""
    model_id: str
    subject_or_group_id: str
    assessment_date: datetime = field(default_factory=datetime.now)
    
    # Threat indicators
    ideology_extremism_score: float = 0.0  # 0.0-1.0
    capability_assessment_score: float = 0.0  # 0.0-1.0
    intent_indicators_score: float = 0.0  # 0.0-1.0
    opportunity_factors_score: float = 0.0  # 0.0-1.0
    
    # Specific threat vectors
    self_harm_probability: float = 0.0  # 0.0-1.0
    individual_violence_probability: float = 0.0  # 0.0-1.0
    group_violence_probability: float = 0.0  # 0.0-1.0
    mass_casualty_probability: float = 0.0  # 0.0-1.0
    
    # Target analysis
    likely_targets: List[str] = field(default_factory=list)
    target_selection_logic: str = ""
    symbolic_target_preference: bool = False
    
    # Timeline assessment
    threat_imminence: str = ""  # immediate, near-term, long-term, indeterminate
    trigger_events: List[str] = field(default_factory=list)
    temporal_factors: List[str] = field(default_factory=list)
    
    # Intervention points
    intervention_opportunities: List[str] = field(default_factory=list)
    prevention_strategies: List[str] = field(default_factory=list)
    monitoring_recommendations: List[str] = field(default_factory=list)
    
    # Overall assessment
    composite_threat_score: float = 0.0  # 0.0-1.0
    threat_level: str = ""  # minimal, low, moderate, high, extreme
    confidence_level: float = 0.0  # 0.0-1.0


# ============================================================================
# CORE ANALYSIS SYSTEM
# ============================================================================

class OccultBehavioralAnalyzer:
    """
    Advanced behavioral analysis system for occult crimes and cult dynamics
    
    Provides comprehensive psychological profiling, radicalization analysis,
    and threat prediction for ritual violence investigations.
    """
    
    def __init__(self):
        self.leader_profiles: Dict[str, CultLeaderProfile] = {}
        self.member_profiles: Dict[str, CultMemberProfile] = {}
        self.radicalization_pathways: Dict[str, RadicalizationPathway] = {}
        self.motivation_profiles: Dict[str, RitualisticMotivationProfile] = {}
        self.group_analyses: Dict[str, GroupDynamicsAnalysis] = {}
        self.threat_models: Dict[str, ThreatPredictionModel] = {}
        
        self.logger = logging.getLogger('OccultBehavioralAnalyzer')
    
    def profile_cult_leader(
        self,
        leader_id: str,
        leader_name: str,
        cult_affiliation: str,
        leadership_type: CultLeadershipType,
        behavioral_indicators: Dict[str, Any]
    ) -> CultLeaderProfile:
        """Create comprehensive cult leader psychological profile"""
        
        profile = CultLeaderProfile(
            leader_id=leader_id,
            leader_name=leader_name,
            cult_affiliation=cult_affiliation,
            leadership_type=leadership_type
        )
        
        # Assess charisma level
        charisma_indicators = behavioral_indicators.get('charisma_indicators', [])
        profile.charisma_level = min(1.0, len(charisma_indicators) * 0.2)
        
        # Populate psychological traits
        profile.narcissism_indicators = behavioral_indicators.get('narcissism', [])
        profile.psychopathy_traits = behavioral_indicators.get('psychopathy', [])
        profile.manipulation_techniques = behavioral_indicators.get('manipulation', [])
        
        # Exploitation patterns
        profile.sexual_exploitation = behavioral_indicators.get('sexual_exploitation', False)
        profile.financial_exploitation = behavioral_indicators.get('financial_exploitation', False)
        profile.violence_authorization = behavioral_indicators.get('violence_authorization', False)
        
        # Complex indicators
        profile.messiah_complex = behavioral_indicators.get('messiah_complex', False)
        profile.martyr_complex = behavioral_indicators.get('martyr_complex', False)
        
        # Calculate violence prediction score
        violence_score = 0.0
        if profile.violence_authorization:
            violence_score += 0.3
        if profile.messiah_complex:
            violence_score += 0.2
        if profile.martyr_complex:
            violence_score += 0.2
        if len(profile.psychopathy_traits) > 3:
            violence_score += 0.3
        
        profile.violence_prediction_score = min(1.0, violence_score)
        
        # Mass casualty assessment
        profile.mass_casualty_potential = (
            profile.violence_prediction_score > 0.7 and
            behavioral_indicators.get('apocalyptic_ideology', False)
        )
        
        self.leader_profiles[leader_id] = profile
        self.logger.info(f"Created cult leader profile: {leader_id}")
        
        return profile
    
    def profile_cult_member(
        self,
        member_id: str,
        member_name: str,
        cult_affiliation: str,
        member_psychology: CultMemberPsychology,
        involvement_data: Dict[str, Any]
    ) -> CultMemberProfile:
        """Profile cult member for victimology and threat assessment"""
        
        profile = CultMemberProfile(
            member_id=member_id,
            member_name=member_name,
            cult_affiliation=cult_affiliation,
            member_psychology=member_psychology
        )
        
        # Involvement metrics
        profile.membership_duration = involvement_data.get('duration', timedelta(days=0))
        profile.commitment_level = involvement_data.get('commitment', 0.5)
        profile.recruitment_count = involvement_data.get('recruitments', 0)
        
        # Indoctrination assessment
        profile.belief_internalization = involvement_data.get('belief_internalization', 0.5)
        profile.critical_thinking_suppression = involvement_data.get('critical_suppression', 0.5)
        
        # Assess deprogramming potential
        deprogramming_score = 0
        
        if profile.commitment_level < 0.5:
            deprogramming_score += 2
        if involvement_data.get('questioning_signs', False):
            deprogramming_score += 2
        if involvement_data.get('family_support', False):
            deprogramming_score += 1
        if profile.membership_duration < timedelta(days=365):
            deprogramming_score += 1
        
        if deprogramming_score >= 5:
            profile.deprogramming_potential = DeprogrammingPotential.HIGH_RECEPTIVE
        elif deprogramming_score >= 3:
            profile.deprogramming_potential = DeprogrammingPotential.MODERATE_QUESTIONING
        elif deprogramming_score >= 1:
            profile.deprogramming_potential = DeprogrammingPotential.LOW_RESISTANT
        else:
            profile.deprogramming_potential = DeprogrammingPotential.ZERO_ZEALOT
        
        # Risk assessment
        profile.violence_risk = involvement_data.get('violence_risk', 0.0)
        profile.self_harm_risk = involvement_data.get('self_harm_risk', 0.0)
        
        self.member_profiles[member_id] = profile
        self.logger.info(f"Created cult member profile: {member_id}")
        
        return profile
    
    def analyze_radicalization_pathway(
        self,
        subject_id: str,
        current_stage: RadicalizationStage,
        pathway_data: Dict[str, Any]
    ) -> RadicalizationPathway:
        """Analyze subject's radicalization pathway"""
        
        pathway_id = f"RAD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        pathway = RadicalizationPathway(
            pathway_id=pathway_id,
            subject_id=subject_id,
            current_stage=current_stage
        )
        
        # Pre-radicalization factors
        pathway.pre_existing_grievances = pathway_data.get('grievances', [])
        pathway.identity_crisis_indicators = pathway_data.get('identity_crisis', [])
        pathway.social_marginalization = pathway_data.get('marginalization', False)
        
        # Exposure and recruitment
        pathway.ideology_exposure_sources = pathway_data.get('exposure_sources', [])
        pathway.online_radicalization = pathway_data.get('online', False)
        pathway.peer_influence = pathway_data.get('peers', [])
        
        # Indoctrination assessment
        pathway.indoctrination_methods = pathway_data.get('indoctrination_methods', [])
        pathway.us_vs_them_adoption = pathway_data.get('us_vs_them', 0.5)
        
        # Calculate counter-narrative susceptibility
        susceptibility = 1.0 - pathway.us_vs_them_adoption
        if current_stage in [RadicalizationStage.PRE_RADICALIZATION, RadicalizationStage.SELF_IDENTIFICATION]:
            susceptibility += 0.3
        
        pathway.counter_narrative_susceptibility = min(1.0, susceptibility)
        
        self.radicalization_pathways[pathway_id] = pathway
        self.logger.info(f"Analyzed radicalization pathway: {pathway_id}")
        
        return pathway
    
    def assess_ritualistic_motivation(
        self,
        subject_id: str,
        primary_driver: MotivationalDriver,
        motivation_data: Dict[str, Any]
    ) -> RitualisticMotivationProfile:
        """Assess ritualistic motivation for violence"""
        
        profile_id = f"MOT-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        profile = RitualisticMotivationProfile(
            profile_id=profile_id,
            subject_id=subject_id,
            primary_driver=primary_driver
        )
        
        # Populate belief systems
        profile.core_ideology = motivation_data.get('ideology', '')
        profile.religious_framework = motivation_data.get('religious_framework', '')
        profile.divine_mandate_belief = motivation_data.get('divine_mandate', False)
        
        # Spiritual seeking
        profile.spiritual_goals = motivation_data.get('spiritual_goals', [])
        profile.transcendence_methods = motivation_data.get('transcendence_methods', [])
        
        # Power dynamics
        profile.power_fantasies = motivation_data.get('power_fantasies', [])
        profile.control_mechanisms_valued = motivation_data.get('control_mechanisms', [])
        
        # Revenge mindset
        profile.perceived_wrongs = motivation_data.get('perceived_wrongs', [])
        profile.target_selection_criteria = motivation_data.get('target_criteria', '')
        
        # Belonging needs
        profile.group_acceptance_importance = motivation_data.get('acceptance_importance', 0.5)
        profile.loyalty_demonstration_pressure = motivation_data.get('loyalty_pressure', 0.5)
        
        # Psychotic elements
        profile.delusional_beliefs = motivation_data.get('delusions', [])
        profile.hallucinations_reported = motivation_data.get('hallucinations', False)
        profile.reality_testing_impairment = motivation_data.get('reality_impairment', 0.0)
        
        self.motivation_profiles[profile_id] = profile
        self.logger.info(f"Assessed ritualistic motivation: {profile_id}")
        
        return profile
    
    def analyze_group_dynamics(
        self,
        group_id: str,
        group_name: str,
        group_data: Dict[str, Any]
    ) -> GroupDynamicsAnalysis:
        """Analyze cult/extremist group dynamics"""
        
        analysis = GroupDynamicsAnalysis(
            group_id=group_id,
            group_name=group_name
        )
        
        # Group structure
        analysis.size_estimate = group_data.get('size', 0)
        analysis.hierarchy_levels = group_data.get('hierarchy', 1)
        analysis.subgroup_factions = group_data.get('factions', [])
        
        # Cohesion mechanisms
        cohesion_mechanisms = group_data.get('cohesion_mechanisms', [])
        analysis.primary_cohesion_mechanisms = cohesion_mechanisms
        analysis.information_isolation_level = group_data.get('isolation', 0.5)
        
        # Group psychology
        analysis.groupthink_indicators = group_data.get('groupthink', [])
        analysis.deindividuation_level = group_data.get('deindividuation', 0.5)
        analysis.conformity_pressure = group_data.get('conformity', 0.5)
        
        # Violence assessment
        analysis.collective_violence_threshold = group_data.get('violence_threshold', 0.5)
        analysis.internal_violence = group_data.get('internal_violence', False)
        analysis.external_violence = group_data.get('external_violence', False)
        
        # Dissolution risks
        analysis.fragmentation_indicators = group_data.get('fragmentation', [])
        analysis.leadership_succession_crisis = group_data.get('succession_crisis', False)
        
        self.group_analyses[group_id] = analysis
        self.logger.info(f"Analyzed group dynamics: {group_id}")
        
        return analysis
    
    def predict_threat_level(
        self,
        subject_or_group_id: str,
        threat_indicators: Dict[str, Any]
    ) -> ThreatPredictionModel:
        """Generate predictive threat assessment model"""
        
        model_id = f"THREAT-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        model = ThreatPredictionModel(
            model_id=model_id,
            subject_or_group_id=subject_or_group_id
        )
        
        # Score individual components
        model.ideology_extremism_score = threat_indicators.get('ideology_score', 0.0)
        model.capability_assessment_score = threat_indicators.get('capability_score', 0.0)
        model.intent_indicators_score = threat_indicators.get('intent_score', 0.0)
        model.opportunity_factors_score = threat_indicators.get('opportunity_score', 0.0)
        
        # Calculate composite threat score
        model.composite_threat_score = statistics.mean([
            model.ideology_extremism_score,
            model.capability_assessment_score,
            model.intent_indicators_score,
            model.opportunity_factors_score
        ])
        
        # Determine threat level
        if model.composite_threat_score >= 0.8:
            model.threat_level = "extreme"
        elif model.composite_threat_score >= 0.6:
            model.threat_level = "high"
        elif model.composite_threat_score >= 0.4:
            model.threat_level = "moderate"
        elif model.composite_threat_score >= 0.2:
            model.threat_level = "low"
        else:
            model.threat_level = "minimal"
        
        # Specific probability assessments
        model.self_harm_probability = threat_indicators.get('self_harm_prob', 0.0)
        model.individual_violence_probability = threat_indicators.get('individual_violence_prob', 0.0)
        model.group_violence_probability = threat_indicators.get('group_violence_prob', 0.0)
        model.mass_casualty_probability = threat_indicators.get('mass_casualty_prob', 0.0)
        
        # Temporal assessment
        model.threat_imminence = threat_indicators.get('imminence', 'indeterminate')
        model.trigger_events = threat_indicators.get('triggers', [])
        
        # Intervention recommendations
        model.intervention_opportunities = threat_indicators.get('interventions', [])
        model.prevention_strategies = threat_indicators.get('prevention', [])
        model.monitoring_recommendations = threat_indicators.get('monitoring', [])
        
        # Confidence assessment
        data_completeness = threat_indicators.get('data_completeness', 0.5)
        source_reliability = threat_indicators.get('source_reliability', 0.5)
        model.confidence_level = (data_completeness + source_reliability) / 2.0
        
        self.threat_models[model_id] = model
        self.logger.info(f"Generated threat prediction model: {model_id}")
        
        return model
    
    def generate_behavioral_assessment_report(
        self,
        subject_or_group_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive behavioral assessment report"""
        
        report = {
            'subject_or_group_id': subject_or_group_id,
            'assessment_date': datetime.now().isoformat(),
            'profiles': {},
            'threat_assessment': {},
            'recommendations': []
        }
        
        # Check for leader profile
        if subject_or_group_id in self.leader_profiles:
            leader = self.leader_profiles[subject_or_group_id]
            report['profiles']['leader'] = {
                'leadership_type': leader.leadership_type.value,
                'charisma_level': leader.charisma_level,
                'violence_prediction_score': leader.violence_prediction_score,
                'mass_casualty_potential': leader.mass_casualty_potential
            }
        
        # Check for member profile
        if subject_or_group_id in self.member_profiles:
            member = self.member_profiles[subject_or_group_id]
            report['profiles']['member'] = {
                'psychology_type': member.member_psychology.value,
                'commitment_level': member.commitment_level,
                'deprogramming_potential': member.deprogramming_potential.value,
                'violence_risk': member.violence_risk
            }
        
        # Check for group analysis
        if subject_or_group_id in self.group_analyses:
            group = self.group_analyses[subject_or_group_id]
            report['profiles']['group'] = {
                'size_estimate': group.size_estimate,
                'collective_violence_threshold': group.collective_violence_threshold,
                'internal_violence': group.internal_violence,
                'external_violence': group.external_violence
            }
        
        # Find latest threat model
        relevant_threats = [
            t for t in self.threat_models.values()
            if t.subject_or_group_id == subject_or_group_id
        ]
        
        if relevant_threats:
            latest_threat = max(relevant_threats, key=lambda t: t.assessment_date)
            report['threat_assessment'] = {
                'threat_level': latest_threat.threat_level,
                'composite_score': latest_threat.composite_threat_score,
                'imminence': latest_threat.threat_imminence,
                'confidence': latest_threat.confidence_level,
                'mass_casualty_probability': latest_threat.mass_casualty_probability
            }
            
            report['recommendations'] = latest_threat.intervention_opportunities
        
        return report


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    # Enumerations
    'CultLeadershipType',
    'CultMemberPsychology',
    'RadicalizationStage',
    'MotivationalDriver',
    'GroupCohesionMechanism',
    'DeprogrammingPotential',
    
    # Data Classes
    'CultLeaderProfile',
    'CultMemberProfile',
    'RadicalizationPathway',
    'RitualisticMotivationProfile',
    'GroupDynamicsAnalysis',
    'ThreatPredictionModel',
    
    # Core System
    'OccultBehavioralAnalyzer'
]

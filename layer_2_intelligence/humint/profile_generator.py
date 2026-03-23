"""
Psychological Profile Generator
================================

Generates psychological profiles from behavioral data using social psychology principles.
Assesses personality traits, motivations, vulnerabilities, and behavioral patterns.

Applications:
- OSINT target profiling
- HUMINT recruitment assessment
- Behavioral prediction
- Risk assessment
- Social engineering vulnerability analysis
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum
import statistics


class PersonalityTrait(Enum):
    """Big Five personality traits + additional"""
    OPENNESS = "openness"
    CONSCIENTIOUSNESS = "conscientiousness"
    EXTRAVERSION = "extraversion"
    AGREEABLENESS = "agreeableness"
    NEUROTICISM = "neuroticism"
    NARCISSISM = "narcissism"
    MACHIAVELLIANISM = "machiavellianism"
    PSYCHOPATHY = "psychopathy"


class MotivationType(Enum):
    """Primary motivations (MICE+)"""
    MONEY = "money"
    IDEOLOGY = "ideology"
    COMPROMISE = "compromise"
    EGO = "ego"
    EXCITEMENT = "excitement"
    REVENGE = "revenge"
    ALTRUISM = "altruism"
    BELONGING = "belonging"


class VulnerabilityType(Enum):
    """Psychological vulnerabilities"""
    FINANCIAL_STRESS = "financial_stress"
    LONELINESS = "loneliness"
    NARCISSISTIC_SUPPLY = "narcissistic_supply"
    AUTHORITY_COMPLIANCE = "authority_compliance"
    PEER_PRESSURE = "peer_pressure"
    IDEOLOGICAL_EXTREMISM = "ideological_extremism"
    IMPULSIVITY = "impulsivity"
    LOW_SELF_ESTEEM = "low_self_esteem"
    CONFIRMATION_BIAS = "confirmation_bias"
    # Criminal psychology vulnerabilities
    LACK_OF_EMPATHY = "lack_of_empathy"
    POOR_IMPULSE_CONTROL = "poor_impulse_control"
    FANTASY_DRIVEN = "fantasy_driven"
    NEED_FOR_CONTROL = "need_for_control"
    THRILL_SEEKING = "thrill_seeking"


class BehavioralPattern(Enum):
    """Observable behavioral patterns"""
    RISK_SEEKING = "risk_seeking"
    RULE_BREAKING = "rule_breaking"
    ATTENTION_SEEKING = "attention_seeking"
    CONFLICT_AVOIDANT = "conflict_avoidant"
    PERFECTIONISTIC = "perfectionistic"
    IMPULSIVE = "impulsive"
    METHODICAL = "methodical"
    ADAPTIVE = "adaptive"
    # Criminal psychology patterns
    PREDATORY = "predatory"
    MANIPULATIVE = "manipulative"
    CALLOUS = "callous"
    GRANDIOSE = "grandiose"
    DECEPTIVE = "deceptive"
    SUPERFICIAL_CHARM = "superficial_charm"


class DarkTriadTrait(Enum):
    """Dark Triad personality traits (criminal psychology)"""
    # Psychopathy facets
    LACK_EMPATHY = "lack_empathy"
    SHALLOW_AFFECT = "shallow_affect"
    CALLOUSNESS = "callousness"
    IMPULSIVITY = "impulsivity"
    IRRESPONSIBILITY = "irresponsibility"
    PARASITIC_LIFESTYLE = "parasitic_lifestyle"
    
    # Narcissism facets
    GRANDIOSITY = "grandiosity"
    NEED_FOR_ADMIRATION = "need_for_admiration"
    SENSE_OF_ENTITLEMENT = "sense_of_entitlement"
    EXPLOITATIVE = "exploitative"
    LACK_OF_EMPATHY_NARC = "lack_of_empathy_narcissistic"
    
    # Machiavellianism facets
    MANIPULATION = "manipulation"
    STRATEGIC_DECEPTION = "strategic_deception"
    CYNICAL_WORLDVIEW = "cynical_worldview"
    EMOTIONAL_DETACHMENT = "emotional_detachment"
    AMORALITY = "amorality"


class CriminalTypology(Enum):
    """Criminal behavioral typologies"""
    ORGANIZED = "organized"  # Planned, controlled, methodical
    DISORGANIZED = "disorganized"  # Spontaneous, chaotic, impulsive
    MIXED = "mixed"  # Combination of both
    POWER_CONTROL = "power_control"  # Motivated by domination
    HEDONISTIC = "hedonistic"  # Pleasure-seeking
    MISSION_ORIENTED = "mission_oriented"  # Ideological/mission-driven
    VISIONARY = "visionary"  # Delusional/psychotic
    COMFORT = "comfort"  # Material gain
    SADISTIC = "sadistic"  # Arousal from inflicting suffering


class SadisticTrait(Enum):
    """Sadistic personality traits"""
    PHYSICAL_CRUELTY = "physical_cruelty"  # Enjoyment of physical pain
    PSYCHOLOGICAL_TORTURE = "psychological_torture"  # Emotional torment
    ENJOYMENT_OF_SUFFERING = "enjoyment_of_suffering"  # Arousal from victim distress
    CONTROL_THROUGH_PAIN = "control_through_pain"  # Dominance via suffering
    RITUAL_TORTURE = "ritual_torture"  # Systematic, ritualized cruelty
    ESCALATING_BRUTALITY = "escalating_brutality"  # Progressive increase in violence
    HUMILIATION_SEEKING = "humiliation_seeking"  # Degradation of victims
    PROLONGED_SUFFERING = "prolonged_suffering"  # Extended torture/abuse


class FantasyType(Enum):
    """Fantasy-driven behavior types"""
    VIOLENT_FANTASY = "violent_fantasy"  # Violent scenarios
    SEXUAL_FANTASY = "sexual_fantasy"  # Sexual scenarios
    POWER_CONTROL_FANTASY = "power_control_fantasy"  # Domination scenarios
    REVENGE_FANTASY = "revenge_fantasy"  # Retribution scenarios
    GRANDIOSE_FANTASY = "grandiose_fantasy"  # Superiority scenarios
    DESTRUCTION_FANTASY = "destruction_fantasy"  # Chaos/destruction scenarios


@dataclass
class BehavioralObservation:
    """Single behavioral observation"""
    observation_id: str
    timestamp: datetime
    
    # Observation
    behavior_type: str
    description: str
    context: str = ""
    
    # Assessment
    trait_indicators: List[PersonalityTrait] = field(default_factory=list)
    motivation_indicators: List[MotivationType] = field(default_factory=list)


@dataclass
class CommunicationSample:
    """Communication sample for analysis"""
    sample_id: str
    content: str
    medium: str = "text"  # text, speech, social_media
    
    # Linguistic markers
    emotional_tone: str = "neutral"
    complexity_level: str = "medium"
    assertiveness: float = 0.5  # 0-1
    
    # Content
    self_references: int = 0  # I, me, my
    other_references: int = 0  # You, they, them
    certainty_language: int = 0  # Always, never, definitely
    hedging_language: int = 0  # Maybe, perhaps, possibly


@dataclass
class Subject:
    """Subject for profiling"""
    subject_id: str
    name: str
    
    # Demographics
    age: Optional[int] = None
    occupation: str = ""
    education: str = ""
    
    # Background
    background_summary: str = ""
    life_events: List[str] = field(default_factory=list)
    
    # Data sources
    observations: List[BehavioralObservation] = field(default_factory=list)
    communications: List[CommunicationSample] = field(default_factory=list)


@dataclass
class PsychologicalProfile:
    """Complete psychological profile"""
    profile_id: str
    subject_id: str
    subject_name: str
    profile_date: datetime
    
    # Personality assessment (0-1 scores)
    personality_traits: Dict[PersonalityTrait, float] = field(default_factory=dict)
    
    # Motivations (ranked by strength)
    primary_motivations: List[tuple[MotivationType, float]] = field(default_factory=list)
    
    # Vulnerabilities
    vulnerabilities: List[tuple[VulnerabilityType, float]] = field(default_factory=list)
    
    # Behavioral patterns
    patterns: List[BehavioralPattern] = field(default_factory=list)
    
    # Criminal psychology additions
    dark_triad_traits: Dict[DarkTriadTrait, float] = field(default_factory=dict)
    criminal_typology: Optional[CriminalTypology] = None
    psychopathy_score: float = 0.0  # 0-40 (PCL-R style)
    dangerousness_level: str = "low"  # low, moderate, high, extreme
    
    # Sadistic and fantasy assessments
    sadistic_traits: Dict[SadisticTrait, float] = field(default_factory=dict)
    sadism_score: float = 0.0  # 0-10
    fantasy_types: Dict[FantasyType, float] = field(default_factory=dict)
    fantasy_intensity: float = 0.0  # 0-1 (how strong/frequent)
    fantasy_to_action_risk: float = 0.0  # 0-1 (likelihood of acting on fantasies)
    
    # Predictive assessment
    risk_tolerance: float = 0.5  # 0-1
    susceptibility_to_influence: float = 0.5  # 0-1
    recruitment_viability: float = 0.5  # 0-1 (HUMINT)
    violence_potential: float = 0.0  # 0-1 (criminal psychology)
    social_engineering_risk: float = 0.5  # 0-1
    
    # Recommendations
    engagement_strategy: str = ""
    red_flags: List[str] = field(default_factory=list)
    opportunities: List[str] = field(default_factory=list)
    
    # Summary
    profile_summary: str = ""
    confidence_score: float = 0.5  # 0-1


class ProfileGenerator:
    """
    Psychological Profile Generator
    
    Generates profiles using:
    - Big Five personality assessment
    - MICE motivation analysis
    - Vulnerability identification
    - Behavioral pattern recognition
    - Linguistic analysis
    
    OSINT Applications:
    - Target profiling from public data
    - Social media personality analysis
    - Risk assessment
    - Influence strategy development
    """
    
    def __init__(self):
        self.subjects: Dict[str, Subject] = {}
        self.profiles: Dict[str, PsychologicalProfile] = {}
        self.profile_count = 0
    
    def add_subject(self, subject: Subject) -> None:
        """Add subject for profiling"""
        self.subjects[subject.subject_id] = subject
    
    def generate_profile(
        self,
        subject_id: str,
        profile_id: str = "profile_001"
    ) -> PsychologicalProfile:
        """
        Generate psychological profile for subject.
        
        Args:
            subject_id: Subject to profile
            profile_id: Unique profile identifier
            
        Returns:
            PsychologicalProfile with assessment
        """
        self.profile_count += 1
        
        subject = self.subjects.get(subject_id)
        if not subject:
            raise ValueError(f"Subject {subject_id} not found")
        
        profile = PsychologicalProfile(
            profile_id=profile_id,
            subject_id=subject_id,
            subject_name=subject.name,
            profile_date=datetime.now()
        )
        
        # Assess personality
        self._assess_personality(subject, profile)
        
        # Identify motivations
        self._identify_motivations(subject, profile)
        
        # Identify vulnerabilities
        self._identify_vulnerabilities(subject, profile)
        
        # Identify behavioral patterns
        self._identify_patterns(subject, profile)
        
        # Analyze communications
        self._analyze_communications(subject, profile)
        
        # Generate predictions
        self._generate_predictions(subject, profile)
        
        # Generate recommendations
        self._generate_recommendations(profile)
        
        # Criminal psychology assessment
        self._assess_dark_triad(subject, profile)
        self._assess_criminal_typology(subject, profile)
        self._assess_dangerousness(profile)
        self._assess_sadism(subject, profile)
        self._assess_fantasy_driven_behavior(subject, profile)
        
        self.profiles[profile_id] = profile
        
        return profile
    
    def _assess_personality(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Assess Big Five + Dark Triad traits"""
        # Initialize with neutral scores
        for trait in PersonalityTrait:
            profile.personality_traits[trait] = 0.5
        
        # Analyze observations
        for obs in subject.observations:
            for trait in obs.trait_indicators:
                # Increment trait score
                current = profile.personality_traits.get(trait, 0.5)
                profile.personality_traits[trait] = min(1.0, current + 0.1)
        
        # Analyze communication patterns
        if subject.communications:
            avg_self_ref = statistics.mean([c.self_references for c in subject.communications])
            
            # High self-reference indicates extraversion/narcissism
            if avg_self_ref > 10:
                profile.personality_traits[PersonalityTrait.EXTRAVERSION] += 0.2
                profile.personality_traits[PersonalityTrait.NARCISSISM] += 0.15
            
            avg_assertiveness = statistics.mean([c.assertiveness for c in subject.communications])
            if avg_assertiveness > 0.7:
                profile.personality_traits[PersonalityTrait.EXTRAVERSION] += 0.15
            elif avg_assertiveness < 0.3:
                profile.personality_traits[PersonalityTrait.AGREEABLENESS] += 0.15
        
        # Clamp all scores to 0-1
        for trait in profile.personality_traits:
            profile.personality_traits[trait] = max(0.0, min(1.0, profile.personality_traits[trait]))
    
    def _identify_motivations(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Identify primary motivations"""
        motivation_scores = {mot: 0.0 for mot in MotivationType}
        
        # Analyze observations
        for obs in subject.observations:
            for mot in obs.motivation_indicators:
                motivation_scores[mot] += 0.2
        
        # Infer from personality
        if profile.personality_traits.get(PersonalityTrait.NARCISSISM, 0) > 0.7:
            motivation_scores[MotivationType.EGO] += 0.3
        
        if profile.personality_traits.get(PersonalityTrait.OPENNESS, 0) > 0.7:
            motivation_scores[MotivationType.IDEOLOGY] += 0.2
        
        # Background inference
        if "financial" in subject.background_summary.lower() or "debt" in subject.background_summary.lower():
            motivation_scores[MotivationType.MONEY] += 0.3
        
        if "betrayed" in subject.background_summary.lower() or "wronged" in subject.background_summary.lower():
            motivation_scores[MotivationType.REVENGE] += 0.4
        
        # Rank motivations
        ranked = sorted(motivation_scores.items(), key=lambda x: x[1], reverse=True)
        profile.primary_motivations = [(mot, score) for mot, score in ranked if score > 0.1]
    
    def _identify_vulnerabilities(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Identify psychological vulnerabilities"""
        vulnerability_scores = {vuln: 0.0 for vuln in VulnerabilityType}
        
        # From personality traits
        if profile.personality_traits.get(PersonalityTrait.NEUROTICISM, 0) > 0.7:
            vulnerability_scores[VulnerabilityType.LOW_SELF_ESTEEM] += 0.4
        
        if profile.personality_traits.get(PersonalityTrait.NARCISSISM, 0) > 0.7:
            vulnerability_scores[VulnerabilityType.NARCISSISTIC_SUPPLY] += 0.5
        
        if profile.personality_traits.get(PersonalityTrait.AGREEABLENESS, 0) > 0.7:
            vulnerability_scores[VulnerabilityType.AUTHORITY_COMPLIANCE] += 0.3
            vulnerability_scores[VulnerabilityType.PEER_PRESSURE] += 0.3
        
        # From background
        if "isolated" in subject.background_summary.lower() or "lonely" in subject.background_summary.lower():
            vulnerability_scores[VulnerabilityType.LONELINESS] += 0.5
        
        if "financial" in subject.background_summary.lower() or "debt" in subject.background_summary.lower():
            vulnerability_scores[VulnerabilityType.FINANCIAL_STRESS] += 0.6
        
        # Rank vulnerabilities
        ranked = sorted(vulnerability_scores.items(), key=lambda x: x[1], reverse=True)
        profile.vulnerabilities = [(vuln, score) for vuln, score in ranked if score > 0.2]
    
    def _identify_patterns(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Identify behavioral patterns"""
        # From personality
        if profile.personality_traits.get(PersonalityTrait.CONSCIENTIOUSNESS, 0) > 0.7:
            profile.patterns.append(BehavioralPattern.METHODICAL)
            profile.patterns.append(BehavioralPattern.PERFECTIONISTIC)
        
        if profile.personality_traits.get(PersonalityTrait.NEUROTICISM, 0) > 0.7:
            profile.patterns.append(BehavioralPattern.CONFLICT_AVOIDANT)
        
        if profile.personality_traits.get(PersonalityTrait.EXTRAVERSION, 0) > 0.7:
            profile.patterns.append(BehavioralPattern.ATTENTION_SEEKING)
        
        if profile.personality_traits.get(PersonalityTrait.OPENNESS, 0) > 0.7:
            profile.patterns.append(BehavioralPattern.ADAPTIVE)
            profile.patterns.append(BehavioralPattern.RISK_SEEKING)
    
    def _analyze_communications(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Analyze communication samples"""
        if not subject.communications:
            return
        
        # Calculate averages
        avg_certainty = statistics.mean([c.certainty_language for c in subject.communications])
        avg_hedging = statistics.mean([c.hedging_language for c in subject.communications])
        
        # High certainty language = lower openness
        if avg_certainty > 5:
            profile.personality_traits[PersonalityTrait.OPENNESS] = max(0.3, 
                profile.personality_traits.get(PersonalityTrait.OPENNESS, 0.5) - 0.2)
        
        # High hedging = higher neuroticism
        if avg_hedging > 5:
            profile.personality_traits[PersonalityTrait.NEUROTICISM] = min(0.8,
                profile.personality_traits.get(PersonalityTrait.NEUROTICISM, 0.5) + 0.2)
    
    def _generate_predictions(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Generate predictive assessments"""
        # Risk tolerance
        openness = profile.personality_traits.get(PersonalityTrait.OPENNESS, 0.5)
        neuroticism = profile.personality_traits.get(PersonalityTrait.NEUROTICISM, 0.5)
        profile.risk_tolerance = (openness + (1 - neuroticism)) / 2
        
        # Susceptibility to influence
        agreeableness = profile.personality_traits.get(PersonalityTrait.AGREEABLENESS, 0.5)
        neuroticism = profile.personality_traits.get(PersonalityTrait.NEUROTICISM, 0.5)
        profile.susceptibility_to_influence = (agreeableness + neuroticism) / 2
        
        # Recruitment viability (HUMINT)
        has_strong_motivation = any(score > 0.5 for _, score in profile.primary_motivations[:3])
        has_vulnerabilities = len(profile.vulnerabilities) > 0
        
        if has_strong_motivation and has_vulnerabilities:
            profile.recruitment_viability = 0.7 + (len(profile.vulnerabilities) * 0.05)
        else:
            profile.recruitment_viability = 0.3
        
        # Social engineering risk
        profile.social_engineering_risk = profile.susceptibility_to_influence
        if any(v[0] == VulnerabilityType.AUTHORITY_COMPLIANCE for v in profile.vulnerabilities):
            profile.social_engineering_risk = min(1.0, profile.social_engineering_risk + 0.2)
    
    def _generate_recommendations(self, profile: PsychologicalProfile) -> None:
        """Generate engagement recommendations"""
        # Confidence based on data quantity
        subject = self.subjects[profile.subject_id]
        data_points = len(subject.observations) + len(subject.communications)
        profile.confidence_score = min(0.9, 0.3 + (data_points * 0.05))
        
        # Engagement strategy
        if profile.primary_motivations:
            top_motivation = profile.primary_motivations[0][0]
            
            if top_motivation == MotivationType.MONEY:
                profile.engagement_strategy = "Financial incentive approach - emphasize monetary rewards"
            elif top_motivation == MotivationType.IDEOLOGY:
                profile.engagement_strategy = "Ideological alignment - appeal to beliefs and values"
            elif top_motivation == MotivationType.EGO:
                profile.engagement_strategy = "Recognition and flattery - emphasize importance and expertise"
            elif top_motivation == MotivationType.REVENGE:
                profile.engagement_strategy = "Justice framing - position as opportunity to right wrongs"
            else:
                profile.engagement_strategy = f"Appeal to {top_motivation.value}"
        
        # Red flags
        if profile.personality_traits.get(PersonalityTrait.PSYCHOPATHY, 0) > 0.7:
            profile.red_flags.append("🚨 HIGH psychopathy - unpredictable and potentially dangerous")
        
        if profile.recruitment_viability > 0.8:
            profile.red_flags.append("⚠️ HIGH recruitment vulnerability")
        
        if profile.social_engineering_risk > 0.7:
            profile.red_flags.append("⚠️ HIGH social engineering risk")
        
        # Opportunities
        if profile.vulnerabilities:
            for vuln, score in profile.vulnerabilities[:2]:
                if score > 0.5:
                    profile.opportunities.append(
                        f"Exploit {vuln.value.replace('_', ' ')} (strength: {score:.0%})"
                    )
        
        # Summary
        trait_summary = ", ".join([
            f"{trait.value}: {score:.0%}"
            for trait, score in sorted(profile.personality_traits.items(), key=lambda x: x[1], reverse=True)[:3]
        ])
        
        motivation_summary = profile.primary_motivations[0][0].value if profile.primary_motivations else "unclear"
        
        profile.profile_summary = (
            f"Personality: {trait_summary}. "
            f"Primary motivation: {motivation_summary}. "
            f"Recruitment viability: {profile.recruitment_viability:.0%}. "
            f"Social engineering risk: {profile.social_engineering_risk:.0%}. "
            f"Confidence: {profile.confidence_score:.0%}."
        )
    
    def _assess_dark_triad(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Assess Dark Triad traits (Psychopathy, Narcissism, Machiavellianism)"""
        # Initialize Dark Triad scores
        for trait in DarkTriadTrait:
            profile.dark_triad_traits[trait] = 0.0
        
        # Psychopathy indicators
        if profile.personality_traits.get(PersonalityTrait.PSYCHOPATHY, 0) > 0.6:
            profile.dark_triad_traits[DarkTriadTrait.LACK_EMPATHY] = 0.7
            profile.dark_triad_traits[DarkTriadTrait.CALLOUSNESS] = 0.6
            profile.dark_triad_traits[DarkTriadTrait.SHALLOW_AFFECT] = 0.6
        
        if BehavioralPattern.MANIPULATIVE in profile.patterns:
            profile.dark_triad_traits[DarkTriadTrait.MANIPULATION] = 0.7
        
        if BehavioralPattern.IMPULSIVE in profile.patterns:
            profile.dark_triad_traits[DarkTriadTrait.IMPULSIVITY] = 0.6
            profile.dark_triad_traits[DarkTriadTrait.IRRESPONSIBILITY] = 0.5
        
        # Narcissism indicators
        if profile.personality_traits.get(PersonalityTrait.NARCISSISM, 0) > 0.6:
            profile.dark_triad_traits[DarkTriadTrait.GRANDIOSITY] = 0.7
            profile.dark_triad_traits[DarkTriadTrait.NEED_FOR_ADMIRATION] = 0.6
            profile.dark_triad_traits[DarkTriadTrait.SENSE_OF_ENTITLEMENT] = 0.6
        
        if BehavioralPattern.GRANDIOSE in profile.patterns:
            profile.dark_triad_traits[DarkTriadTrait.GRANDIOSITY] = 0.8
        
        if BehavioralPattern.ATTENTION_SEEKING in profile.patterns:
            profile.dark_triad_traits[DarkTriadTrait.NEED_FOR_ADMIRATION] = 0.7
        
        # Machiavellianism indicators
        if profile.personality_traits.get(PersonalityTrait.MACHIAVELLIANISM, 0) > 0.6:
            profile.dark_triad_traits[DarkTriadTrait.STRATEGIC_DECEPTION] = 0.7
            profile.dark_triad_traits[DarkTriadTrait.CYNICAL_WORLDVIEW] = 0.6
            profile.dark_triad_traits[DarkTriadTrait.AMORALITY] = 0.5
        
        if BehavioralPattern.DECEPTIVE in profile.patterns:
            profile.dark_triad_traits[DarkTriadTrait.STRATEGIC_DECEPTION] = 0.8
        
        # Calculate psychopathy score (PCL-R style, 0-40)
        psychopathy_indicators = [
            profile.dark_triad_traits.get(DarkTriadTrait.LACK_EMPATHY, 0),
            profile.dark_triad_traits.get(DarkTriadTrait.SHALLOW_AFFECT, 0),
            profile.dark_triad_traits.get(DarkTriadTrait.CALLOUSNESS, 0),
            profile.dark_triad_traits.get(DarkTriadTrait.IMPULSIVITY, 0),
            profile.dark_triad_traits.get(DarkTriadTrait.IRRESPONSIBILITY, 0),
            profile.dark_triad_traits.get(DarkTriadTrait.PARASITIC_LIFESTYLE, 0),
        ]
        
        # Average score * 40 (PCL-R max score)
        profile.psychopathy_score = statistics.mean(psychopathy_indicators) * 40
    
    def _assess_criminal_typology(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Assess criminal typology (organized/disorganized/mixed)"""
        organized_score = 0.0
        disorganized_score = 0.0
        
        # Organized indicators
        if BehavioralPattern.METHODICAL in profile.patterns:
            organized_score += 0.3
        if BehavioralPattern.PERFECTIONISTIC in profile.patterns:
            organized_score += 0.2
        if profile.personality_traits.get(PersonalityTrait.CONSCIENTIOUSNESS, 0) > 0.6:
            organized_score += 0.2
        if BehavioralPattern.MANIPULATIVE in profile.patterns:
            organized_score += 0.2
        if BehavioralPattern.SUPERFICIAL_CHARM in profile.patterns:
            organized_score += 0.1
        
        # Disorganized indicators
        if BehavioralPattern.IMPULSIVE in profile.patterns:
            disorganized_score += 0.3
        if BehavioralPattern.RISK_SEEKING in profile.patterns:
            disorganized_score += 0.2
        if profile.personality_traits.get(PersonalityTrait.NEUROTICISM, 0) > 0.7:
            disorganized_score += 0.2
        if any(v[0] == VulnerabilityType.POOR_IMPULSE_CONTROL for v in profile.vulnerabilities):
            disorganized_score += 0.2
        
        # Determine typology
        if organized_score > 0.5 and disorganized_score < 0.3:
            profile.criminal_typology = CriminalTypology.ORGANIZED
        elif disorganized_score > 0.5 and organized_score < 0.3:
            profile.criminal_typology = CriminalTypology.DISORGANIZED
        elif organized_score > 0.3 and disorganized_score > 0.3:
            profile.criminal_typology = CriminalTypology.MIXED
        else:
            # Check for specific typologies
            if any(m[0] == MotivationType.IDEOLOGY for m in profile.primary_motivations[:2]):
                profile.criminal_typology = CriminalTypology.MISSION_ORIENTED
            elif any(v[0] == VulnerabilityType.NEED_FOR_CONTROL for v in profile.vulnerabilities):
                profile.criminal_typology = CriminalTypology.POWER_CONTROL
            elif any(v[0] == VulnerabilityType.THRILL_SEEKING for v in profile.vulnerabilities):
                profile.criminal_typology = CriminalTypology.HEDONISTIC
            elif any(m[0] == MotivationType.MONEY for m in profile.primary_motivations[:2]):
                profile.criminal_typology = CriminalTypology.COMFORT
            else:
                profile.criminal_typology = CriminalTypology.MIXED
    
    def _assess_dangerousness(self, profile: PsychologicalProfile) -> None:
        """Assess overall dangerousness level"""
        danger_score = 0.0
        
        # Psychopathy contribution (highest weight)
        if profile.psychopathy_score > 30:  # Severe psychopathy
            danger_score += 0.4
        elif profile.psychopathy_score > 20:  # Moderate psychopathy
            danger_score += 0.25
        elif profile.psychopathy_score > 10:  # Mild psychopathy
            danger_score += 0.1
        
        # Behavioral patterns
        if BehavioralPattern.PREDATORY in profile.patterns:
            danger_score += 0.2
        if BehavioralPattern.CALLOUS in profile.patterns:
            danger_score += 0.15
        if BehavioralPattern.IMPULSIVE in profile.patterns:
            danger_score += 0.1
        
        # Vulnerabilities
        if any(v[0] == VulnerabilityType.LACK_OF_EMPATHY for v in profile.vulnerabilities):
            danger_score += 0.15
        if any(v[0] == VulnerabilityType.FANTASY_DRIVEN for v in profile.vulnerabilities):
            danger_score += 0.1
        if any(v[0] == VulnerabilityType.POOR_IMPULSE_CONTROL for v in profile.vulnerabilities):
            danger_score += 0.1
        
        # Criminal typology
        if profile.criminal_typology == CriminalTypology.ORGANIZED:
            danger_score += 0.1  # More dangerous due to planning
        elif profile.criminal_typology == CriminalTypology.DISORGANIZED:
            danger_score += 0.05  # Less controlled, more unpredictable
        elif profile.criminal_typology == CriminalTypology.SADISTIC:
            danger_score += 0.3  # Extremely dangerous
        
        # Sadism score contribution
        if profile.sadism_score > 0:
            danger_score += (profile.sadism_score / 10) * 0.3
        
        # Fantasy-to-action risk
        if profile.fantasy_to_action_risk > 0.7:
            danger_score += 0.2
        
        # Set violence potential
        profile.violence_potential = min(1.0, danger_score)
        
        # Classify dangerousness
        if danger_score >= 0.75:
            profile.dangerousness_level = "extreme"
        elif danger_score >= 0.5:
            profile.dangerousness_level = "high"
        elif danger_score >= 0.25:
            profile.dangerousness_level = "moderate"
        else:
            profile.dangerousness_level = "low"
        
        # Add red flags for high dangerousness
        if profile.dangerousness_level in ["extreme", "high"]:
            profile.red_flags.append(
                f"🚨 {profile.dangerousness_level.upper()} DANGEROUSNESS - "
                f"Psychopathy: {profile.psychopathy_score:.1f}/40, "
                f"Violence potential: {profile.violence_potential:.0%}"
            )
        
        # Sadism warnings
        if profile.sadism_score >= 7:
            profile.red_flags.append(
                f"🚨 EXTREME SADISM - Score: {profile.sadism_score:.1f}/10 - "
                f"High risk of torture/prolonged suffering"
            )
        elif profile.sadism_score >= 5:
            profile.red_flags.append(
                f"⚠️  MODERATE SADISM - Score: {profile.sadism_score:.1f}/10 - "
                f"Cruelty/brutality indicators present"
            )
    
    def _assess_sadism(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Assess sadistic personality traits"""
        sadism_scores = {trait: 0.0 for trait in SadisticTrait}
        
        # Check Dark Triad for sadistic indicators
        callousness = profile.dark_triad_traits.get(DarkTriadTrait.CALLOUSNESS, 0.0)
        lack_empathy = profile.dark_triad_traits.get(DarkTriadTrait.LACK_EMPATHY, 0.0)
        
        if callousness > 0.7 or lack_empathy > 0.7:
            sadism_scores[SadisticTrait.ENJOYMENT_OF_SUFFERING] += 0.4
            sadism_scores[SadisticTrait.PSYCHOLOGICAL_TORTURE] += 0.3
        
        # Check behavioral patterns
        if BehavioralPattern.CALLOUS in profile.patterns:
            sadism_scores[SadisticTrait.PHYSICAL_CRUELTY] += 0.3
            sadism_scores[SadisticTrait.CONTROL_THROUGH_PAIN] += 0.3
        
        if BehavioralPattern.PREDATORY in profile.patterns:
            sadism_scores[SadisticTrait.HUMILIATION_SEEKING] += 0.3
        
        # Check for keywords in background/communications
        sadistic_keywords = {
            "cruel": [SadisticTrait.PHYSICAL_CRUELTY, SadisticTrait.ENJOYMENT_OF_SUFFERING],
            "torture": [SadisticTrait.RITUAL_TORTURE, SadisticTrait.PROLONGED_SUFFERING],
            "suffer": [SadisticTrait.ENJOYMENT_OF_SUFFERING, SadisticTrait.PROLONGED_SUFFERING],
            "pain": [SadisticTrait.CONTROL_THROUGH_PAIN, SadisticTrait.PHYSICAL_CRUELTY],
            "humiliat": [SadisticTrait.HUMILIATION_SEEKING, SadisticTrait.PSYCHOLOGICAL_TORTURE],
            "dominate": [SadisticTrait.CONTROL_THROUGH_PAIN],
            "brutal": [SadisticTrait.ESCALATING_BRUTALITY, SadisticTrait.PHYSICAL_CRUELTY],
        }
        
        background_text = subject.background_summary.lower()
        for comm in subject.communications:
            background_text += " " + comm.content.lower()
        
        for keyword, traits in sadistic_keywords.items():
            if keyword in background_text:
                for trait in traits:
                    sadism_scores[trait] += 0.2
        
        # Check for need for control vulnerability
        if any(v[0] == VulnerabilityType.NEED_FOR_CONTROL for v in profile.vulnerabilities):
            sadism_scores[SadisticTrait.CONTROL_THROUGH_PAIN] += 0.3
            sadism_scores[SadisticTrait.PSYCHOLOGICAL_TORTURE] += 0.2
        
        # Check fantasy-driven vulnerability
        if any(v[0] == VulnerabilityType.FANTASY_DRIVEN for v in profile.vulnerabilities):
            sadism_scores[SadisticTrait.RITUAL_TORTURE] += 0.3
        
        # Check for escalation in observations
        escalation_indicators = sum(1 for obs in subject.observations if "escalat" in obs.description.lower())
        if escalation_indicators > 0:
            sadism_scores[SadisticTrait.ESCALATING_BRUTALITY] += min(0.5, escalation_indicators * 0.2)
        
        # Store scores
        profile.sadistic_traits = {k: min(1.0, v) for k, v in sadism_scores.items() if v > 0.1}
        
        # Calculate overall sadism score (0-10)
        if profile.sadistic_traits:
            avg_sadism = statistics.mean(profile.sadistic_traits.values())
            trait_count = len(profile.sadistic_traits)
            # Score increases with both intensity and variety of traits
            profile.sadism_score = min(10.0, (avg_sadism * 5) + (trait_count * 0.5))
        
        # Update criminal typology if high sadism
        if profile.sadism_score >= 5:
            profile.criminal_typology = CriminalTypology.SADISTIC
    
    def _assess_fantasy_driven_behavior(self, subject: Subject, profile: PsychologicalProfile) -> None:
        """Assess fantasy-driven behavioral patterns"""
        fantasy_scores = {ftype: 0.0 for ftype in FantasyType}
        
        # Check vulnerability
        fantasy_driven_vuln = any(v[0] == VulnerabilityType.FANTASY_DRIVEN for v in profile.vulnerabilities)
        
        # Analyze background and communications for fantasy indicators
        all_text = subject.background_summary.lower()
        for comm in subject.communications:
            all_text += " " + comm.content.lower()
        
        fantasy_keywords = {
            "fantasy": 0.3,
            "imagine": 0.2,
            "dream": 0.2,
            "obsess": 0.3,
            "think about": 0.2,
            "daydream": 0.3,
        }
        
        total_fantasy_indicators = 0
        for keyword, weight in fantasy_keywords.items():
            if keyword in all_text:
                total_fantasy_indicators += weight
        
        # Classify fantasy types
        if fantasy_driven_vuln or total_fantasy_indicators > 0.3:
            # Violent fantasy
            violent_keywords = ["hurt", "kill", "destroy", "attack", "violence"]
            if any(kw in all_text for kw in violent_keywords):
                fantasy_scores[FantasyType.VIOLENT_FANTASY] += 0.5
            
            # Sexual fantasy
            sexual_keywords = ["sexual", "rape", "assault", "victim"]
            if any(kw in all_text for kw in sexual_keywords):
                fantasy_scores[FantasyType.SEXUAL_FANTASY] += 0.5
            
            # Power/control fantasy
            control_keywords = ["control", "power", "dominate", "command"]
            if any(kw in all_text for kw in control_keywords):
                fantasy_scores[FantasyType.POWER_CONTROL_FANTASY] += 0.5
            
            # Revenge fantasy
            revenge_keywords = ["revenge", "payback", "retaliat", "get back"]
            if any(kw in all_text for kw in revenge_keywords):
                fantasy_scores[FantasyType.REVENGE_FANTASY] += 0.5
            
            # Grandiose fantasy
            if profile.personality_traits.get(PersonalityTrait.NARCISSISM, 0) > 0.7:
                fantasy_scores[FantasyType.GRANDIOSE_FANTASY] += 0.6
            
            # Destruction fantasy
            destruction_keywords = ["destroy", "chaos", "ruin", "devastate"]
            if any(kw in all_text for kw in destruction_keywords):
                fantasy_scores[FantasyType.DESTRUCTION_FANTASY] += 0.5
        
        # Dark Triad influence
        if profile.dark_triad_traits.get(DarkTriadTrait.GRANDIOSITY, 0) > 0.7:
            fantasy_scores[FantasyType.GRANDIOSE_FANTASY] += 0.3
        
        if profile.sadism_score > 5:
            fantasy_scores[FantasyType.VIOLENT_FANTASY] += 0.4
            fantasy_scores[FantasyType.POWER_CONTROL_FANTASY] += 0.4
        
        # Store fantasy types
        profile.fantasy_types = {k: min(1.0, v) for k, v in fantasy_scores.items() if v > 0.2}
        
        # Calculate fantasy intensity
        if profile.fantasy_types:
            profile.fantasy_intensity = min(1.0, total_fantasy_indicators + (len(profile.fantasy_types) * 0.15))
        
        # Calculate fantasy-to-action risk
        action_risk = 0.0
        
        if fantasy_driven_vuln:
            action_risk += 0.3
        
        # Impulsivity increases action risk
        if profile.personality_traits.get(PersonalityTrait.PSYCHOPATHY, 0) > 0.7:
            action_risk += 0.3
        
        if any(v[0] == VulnerabilityType.POOR_IMPULSE_CONTROL for v in profile.vulnerabilities):
            action_risk += 0.2
        
        # High fantasy intensity with low impulse control
        if profile.fantasy_intensity > 0.7:
            action_risk += 0.2
        
        # Organized criminal type (planning capability)
        if profile.criminal_typology == CriminalTypology.ORGANIZED:
            action_risk += 0.2
        
        # Prior behavioral escalation
        escalation_count = sum(1 for obs in subject.observations if "escalat" in obs.description.lower())
        if escalation_count > 0:
            action_risk += min(0.3, escalation_count * 0.1)
        
        profile.fantasy_to_action_risk = min(1.0, action_risk)
        
        # Add red flags
        if profile.fantasy_to_action_risk >= 0.7:
            profile.red_flags.append(
                f"🚨 HIGH FANTASY-TO-ACTION RISK ({profile.fantasy_to_action_risk:.0%}) - "
                f"Strong likelihood of acting on violent/destructive fantasies"
            )
        elif profile.fantasy_to_action_risk >= 0.5:
            profile.red_flags.append(
                f"⚠️  MODERATE FANTASY-TO-ACTION RISK ({profile.fantasy_to_action_risk:.0%}) - "
                f"Monitor for behavioral escalation"
            )
        
        if profile.fantasy_intensity > 0.7 and profile.fantasy_types:
            fantasy_list = ", ".join([f.value for f in profile.fantasy_types.keys()])
            profile.red_flags.append(
                f"⚠️  INTENSE FANTASY PATTERNS - Types: {fantasy_list}"
            )
    
    def get_statistics(self) -> Dict[str, any]:
        """Get generator statistics"""
        return {
            "total_subjects": len(self.subjects),
            "profiles_generated": self.profile_count,
            "avg_recruitment_viability": statistics.mean([p.recruitment_viability for p in self.profiles.values()]) if self.profiles else 0.0
        }


# Test
if __name__ == "__main__":
    print("="*80)
    print("PSYCHOLOGICAL PROFILE GENERATOR - Test Cases")
    print("="*80)
    
    generator = ProfileGenerator()
    
    # Test Case 1: Vulnerable insider
    insider = Subject(
        subject_id="subj_001",
        name="Michael Stevens",
        age=42,
        occupation="IT Administrator",
        education="Bachelor's Degree",
        background_summary="Recently divorced, significant debt from legal fees. Feels underappreciated at work.",
        life_events=["Divorce", "Demotion passed over", "Financial stress"]
    )
    
    # Add observations
    insider.observations.append(BehavioralObservation(
        observation_id="obs_001",
        timestamp=datetime.now(),
        behavior_type="workplace",
        description="Frequently complains about lack of recognition",
        trait_indicators=[PersonalityTrait.NEUROTICISM, PersonalityTrait.NARCISSISM],
        motivation_indicators=[MotivationType.EGO, MotivationType.MONEY]
    ))
    
    insider.observations.append(BehavioralObservation(
        observation_id="obs_002",
        timestamp=datetime.now(),
        behavior_type="social",
        description="Isolated, few social connections",
        trait_indicators=[PersonalityTrait.NEUROTICISM],
        motivation_indicators=[MotivationType.BELONGING]
    ))
    
    # Add communications
    insider.communications.append(CommunicationSample(
        sample_id="comm_001",
        content="I deserve better than this. They never appreciate what I do.",
        emotional_tone="negative",
        assertiveness=0.7,
        self_references=3,
        certainty_language=2
    ))
    
    generator.add_subject(insider)
    
    # Test Case 2: Ideological target
    activist = Subject(
        subject_id="subj_002",
        name="Sarah Chen",
        age=28,
        occupation="NGO Researcher",
        education="Master's Degree",
        background_summary="Strong environmental activist, passionate about climate change. Highly educated, idealistic.",
        life_events=["Participated in protests", "Published research papers"]
    )
    
    activist.observations.append(BehavioralObservation(
        observation_id="obs_003",
        timestamp=datetime.now(),
        behavior_type="public",
        description="Actively campaigns for environmental causes",
        trait_indicators=[PersonalityTrait.OPENNESS, PersonalityTrait.CONSCIENTIOUSNESS],
        motivation_indicators=[MotivationType.IDEOLOGY, MotivationType.ALTRUISM]
    ))
    
    activist.communications.append(CommunicationSample(
        sample_id="comm_002",
        content="We must act now to save the planet. The science is clear.",
        emotional_tone="passionate",
        assertiveness=0.8,
        certainty_language=5,
        hedging_language=1
    ))
    
    generator.add_subject(activist)
    
    # Generate profiles
    print("\n" + "="*80)
    print("PROFILE 1: Vulnerable Insider (Michael Stevens)")
    print("="*80)
    
    profile1 = generator.generate_profile("subj_001")
    
    print(f"\nSubject: {profile1.subject_name}")
    print(f"Profile Date: {profile1.profile_date.strftime('%Y-%m-%d %H:%M')}")
    print(f"Confidence: {profile1.confidence_score:.0%}")
    
    print(f"\n{'='*80}")
    print("PERSONALITY TRAITS (Top 5)")
    print("="*80)
    sorted_traits = sorted(profile1.personality_traits.items(), key=lambda x: x[1], reverse=True)
    for trait, score in sorted_traits[:5]:
        bar = "█" * int(score * 20)
        print(f"{trait.value:20s} {bar} {score:.0%}")
    
    print(f"\n{'='*80}")
    print("PRIMARY MOTIVATIONS")
    print("="*80)
    for i, (motivation, score) in enumerate(profile1.primary_motivations[:3], 1):
        print(f"{i}. {motivation.value.upper()} ({score:.0%})")
    
    print(f"\n{'='*80}")
    print("VULNERABILITIES")
    print("="*80)
    for vuln, score in profile1.vulnerabilities:
        print(f"  ⚠️  {vuln.value.replace('_', ' ').title()} ({score:.0%})")
    
    print(f"\n{'='*80}")
    print("BEHAVIORAL PATTERNS")
    print("="*80)
    for pattern in profile1.patterns:
        print(f"  • {pattern.value.replace('_', ' ').title()}")
    
    print(f"\n{'='*80}")
    print("PREDICTIVE ASSESSMENT")
    print("="*80)
    print(f"Risk Tolerance: {profile1.risk_tolerance:.0%}")
    print(f"Susceptibility to Influence: {profile1.susceptibility_to_influence:.0%}")
    print(f"Recruitment Viability: {profile1.recruitment_viability:.0%} {'🚨' if profile1.recruitment_viability > 0.7 else ''}")
    print(f"Social Engineering Risk: {profile1.social_engineering_risk:.0%}")
    
    print(f"\n{'='*80}")
    print("ENGAGEMENT STRATEGY")
    print("="*80)
    print(profile1.engagement_strategy)
    
    if profile1.opportunities:
        print(f"\nOpportunities:")
        for opp in profile1.opportunities:
            print(f"  • {opp}")
    
    if profile1.red_flags:
        print(f"\nRed Flags:")
        for flag in profile1.red_flags:
            print(f"  {flag}")
    
    print(f"\n{'='*80}")
    print("SUMMARY")
    print("="*80)
    print(profile1.profile_summary)
    
    # Profile 2
    print("\n\n" + "="*80)
    print("PROFILE 2: Ideological Target (Sarah Chen)")
    print("="*80)
    
    profile2 = generator.generate_profile("subj_002")
    
    print(f"\nSubject: {profile2.subject_name}")
    print(f"Confidence: {profile2.confidence_score:.0%}")
    
    print(f"\n{'='*80}")
    print("PERSONALITY TRAITS (Top 5)")
    print("="*80)
    sorted_traits2 = sorted(profile2.personality_traits.items(), key=lambda x: x[1], reverse=True)
    for trait, score in sorted_traits2[:5]:
        bar = "█" * int(score * 20)
        print(f"{trait.value:20s} {bar} {score:.0%}")
    
    print(f"\n{'='*80}")
    print("PRIMARY MOTIVATIONS")
    print("="*80)
    for i, (motivation, score) in enumerate(profile2.primary_motivations[:3], 1):
        print(f"{i}. {motivation.value.upper()} ({score:.0%})")
    
    print(f"\n{'='*80}")
    print("PREDICTIVE ASSESSMENT")
    print("="*80)
    print(f"Risk Tolerance: {profile2.risk_tolerance:.0%}")
    print(f"Recruitment Viability: {profile2.recruitment_viability:.0%}")
    
    print(f"\n{'='*80}")
    print("ENGAGEMENT STRATEGY")
    print("="*80)
    print(profile2.engagement_strategy)
    
    print(f"\n{'='*80}")
    print("SUMMARY")
    print("="*80)
    print(profile2.profile_summary)
    
    # Statistics
    print("\n\n" + "="*80)
    print("GENERATOR STATISTICS")
    print("="*80)
    
    stats = generator.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.0%}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Psychological Profile Generator: OPERATIONAL")

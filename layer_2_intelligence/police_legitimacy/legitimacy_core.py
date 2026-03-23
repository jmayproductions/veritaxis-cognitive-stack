"""
Police Legitimacy - Legitimacy Core Module

Implements police legitimacy theory, procedural justice principles, public trust
measurement, and community relations based on research in policing, procedural justice,
and police-community dynamics.

Classes:
    - PoliceLegitimacy: Legitimacy assessment and management
    - ProceduralJustice: Four-pillar procedural justice model
    - PublicTrust: Trust measurement and tracking
    - CommunityRelations: Community-police relationship management
    - LegitimacyAssessment: Survey and evaluation tools
    
Enumerations:
    - LegitimacyDimension: Obligation to obey, trust, confidence
    - JusticePrinciple: Voice, neutrality, respect, trustworthiness
    - TrustLevel: Very high to very low
    - CommunityType: Majority, minority, diverse
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict


class LegitimacyDimension(Enum):
    """Dimensions of police legitimacy"""
    OBLIGATION_TO_OBEY = "obligation_to_obey"  # Felt duty to obey police
    TRUST_IN_POLICE = "trust_in_police"  # Confidence in police intentions
    CONFIDENCE_IN_EFFECTIVENESS = "confidence_in_effectiveness"  # Belief police can control crime
    MORAL_ALIGNMENT = "moral_alignment"  # Police share community values
    LAWFULNESS = "lawfulness"  # Police act within the law


class JusticePrinciple(Enum):
    """Four principles of procedural justice (Tyler's model)"""
    VOICE = "voice"  # Opportunity to explain situation
    NEUTRALITY = "neutrality"  # Fair, unbiased decision-making
    RESPECT = "respect"  # Dignified, polite treatment
    TRUSTWORTHINESS = "trustworthiness"  # Benevolent, caring motives


class TrustLevel(Enum):
    """Levels of public trust in police"""
    VERY_HIGH = "very_high"  # >80% trust
    HIGH = "high"  # 60-80% trust
    MODERATE = "moderate"  # 40-60% trust
    LOW = "low"  # 20-40% trust
    VERY_LOW = "very_low"  # <20% trust


class CommunityType(Enum):
    """Types of community groups"""
    MAJORITY = "majority"  # Majority population
    MINORITY = "minority"  # Minority population
    IMMIGRANT = "immigrant"  # Immigrant community
    RELIGIOUS = "religious"  # Religious community
    ETHNIC = "ethnic"  # Ethnic minority
    LOW_INCOME = "low_income"  # Low-income area
    HIGH_CRIME = "high_crime"  # High-crime neighborhood
    DIVERSE = "diverse"  # Ethnically diverse


class EngagementType(Enum):
    """Types of community engagement"""
    FORMAL_MEETING = "formal_meeting"  # Town hall, community board
    INFORMAL_CONTACT = "informal_contact"  # Street conversations
    PARTNERSHIP = "partnership"  # Collaborative program
    CONSULTATION = "consultation"  # Policy input
    COMPLAINT_RESOLUTION = "complaint_resolution"  # Grievance handling
    EDUCATION = "education"  # Community education
    YOUTH_PROGRAM = "youth_program"  # Youth engagement


@dataclass
class ProceduralJustice:
    """Procedural justice implementation and measurement"""
    encounter_id: str
    officer_name: str
    citizen_name: str
    encounter_type: str  # Traffic stop, arrest, investigation, etc.
    date: datetime
    
    # Four pillars of procedural justice
    voice_given: bool = False  # Citizen allowed to explain
    voice_notes: str = ""
    
    neutrality_demonstrated: bool = False  # Fair, unbiased decision-making
    neutrality_notes: str = ""
    
    respect_shown: bool = False  # Dignified treatment
    respect_notes: str = ""
    
    trustworthiness_shown: bool = False  # Caring, benevolent motives explained
    trustworthiness_notes: str = ""
    
    overall_score: Optional[float] = None  # 0-100
    citizen_satisfaction: Optional[int] = None  # 1-5 scale
    citizen_feedback: str = ""
    
    def calculate_score(self) -> float:
        """Calculate procedural justice score (0-100)"""
        pillars = [self.voice_given, self.neutrality_demonstrated, 
                  self.respect_shown, self.trustworthiness_shown]
        score = (sum(pillars) / 4) * 100
        self.overall_score = score
        return score
    
    def assess_voice(self, given: bool, notes: str) -> None:
        """Assess if citizen was given voice"""
        self.voice_given = given
        self.voice_notes = notes
    
    def assess_neutrality(self, demonstrated: bool, notes: str) -> None:
        """Assess if neutrality was demonstrated"""
        self.neutrality_demonstrated = demonstrated
        self.neutrality_notes = notes
    
    def assess_respect(self, shown: bool, notes: str) -> None:
        """Assess if respect was shown"""
        self.respect_shown = shown
        self.respect_notes = notes
    
    def assess_trustworthiness(self, shown: bool, notes: str) -> None:
        """Assess if trustworthiness was shown"""
        self.trustworthiness_shown = shown
        self.trustworthiness_notes = notes
    
    def record_citizen_feedback(self, satisfaction: int, feedback: str) -> None:
        """Record citizen satisfaction (1-5)"""
        self.citizen_satisfaction = satisfaction
        self.citizen_feedback = feedback


@dataclass
class PublicTrust:
    """Public trust measurement and tracking"""
    community_id: str
    community_type: CommunityType
    measurement_date: datetime
    sample_size: int
    
    # Trust metrics (percentages)
    trust_police_generally: float = 0.0  # % who trust police
    trust_fair_treatment: float = 0.0  # % who believe police treat people fairly
    trust_effectiveness: float = 0.0  # % who believe police are effective
    confidence_in_law: float = 0.0  # % confident police follow the law
    willingness_to_cooperate: float = 0.0  # % willing to help police
    
    # Demographic breakdown
    trust_by_age: Dict[str, float] = field(default_factory=dict)  # Age group: trust %
    trust_by_ethnicity: Dict[str, float] = field(default_factory=dict)  # Ethnicity: trust %
    trust_by_income: Dict[str, float] = field(default_factory=dict)  # Income level: trust %
    
    trust_level: Optional[TrustLevel] = None
    previous_measurement: Optional[float] = None  # For trend analysis
    
    def calculate_overall_trust(self) -> float:
        """Calculate overall trust index (0-100)"""
        metrics = [
            self.trust_police_generally,
            self.trust_fair_treatment,
            self.trust_effectiveness,
            self.confidence_in_law,
            self.willingness_to_cooperate
        ]
        overall = sum(metrics) / len(metrics)
        
        # Classify trust level
        if overall >= 80:
            self.trust_level = TrustLevel.VERY_HIGH
        elif overall >= 60:
            self.trust_level = TrustLevel.HIGH
        elif overall >= 40:
            self.trust_level = TrustLevel.MODERATE
        elif overall >= 20:
            self.trust_level = TrustLevel.LOW
        else:
            self.trust_level = TrustLevel.VERY_LOW
        
        return overall
    
    def set_demographic_trust(self, demographic: str, category: str, trust_pct: float) -> None:
        """Set trust for demographic category"""
        if demographic == "age":
            self.trust_by_age[category] = trust_pct
        elif demographic == "ethnicity":
            self.trust_by_ethnicity[category] = trust_pct
        elif demographic == "income":
            self.trust_by_income[category] = trust_pct
    
    def calculate_trust_gap(self) -> Optional[Dict[str, float]]:
        """Calculate trust gaps between groups"""
        if not self.trust_by_ethnicity:
            return None
        
        values = list(self.trust_by_ethnicity.values())
        return {
            "max": max(values),
            "min": min(values),
            "gap": max(values) - min(values)
        }


@dataclass
class CommunityRelations:
    """Community-police relationship management"""
    community_id: str
    community_name: str
    community_type: CommunityType
    population: int
    liaison_officer: str
    
    engagements: List[Dict[str, any]] = field(default_factory=list)
    partnerships: List[str] = field(default_factory=list)  # Active partnerships
    complaints: List[Dict[str, str]] = field(default_factory=list)
    positive_feedback: List[str] = field(default_factory=list)
    
    trust_score: Optional[float] = None
    relationship_quality: str = "unknown"  # excellent, good, fair, poor, hostile
    key_issues: List[str] = field(default_factory=list)
    improvement_initiatives: List[str] = field(default_factory=list)
    
    def log_engagement(self, engagement_type: EngagementType, description: str,
                      attendees: int, outcome: str) -> None:
        """Log community engagement event"""
        engagement = {
            "type": engagement_type.value,
            "date": datetime.now().isoformat(),
            "description": description,
            "attendees": attendees,
            "outcome": outcome
        }
        self.engagements.append(engagement)
    
    def establish_partnership(self, partner_name: str, purpose: str) -> None:
        """Establish community partnership"""
        partnership = f"{partner_name}: {purpose}"
        self.partnerships.append(partnership)
    
    def file_complaint(self, complainant: str, issue: str, severity: str) -> None:
        """File community complaint"""
        complaint = {
            "complainant": complainant,
            "issue": issue,
            "severity": severity,
            "date": datetime.now().isoformat(),
            "status": "pending"
        }
        self.complaints.append(complaint)
    
    def record_positive_feedback(self, feedback: str) -> None:
        """Record positive community feedback"""
        self.positive_feedback.append(f"{datetime.now().date()}: {feedback}")
    
    def identify_issue(self, issue: str) -> None:
        """Identify key community issue"""
        if issue not in self.key_issues:
            self.key_issues.append(issue)
    
    def add_improvement_initiative(self, initiative: str) -> None:
        """Add relationship improvement initiative"""
        self.improvement_initiatives.append(initiative)
    
    def assess_relationship(self, trust_score: float) -> str:
        """Assess relationship quality based on trust score"""
        self.trust_score = trust_score
        
        if trust_score >= 80:
            self.relationship_quality = "excellent"
        elif trust_score >= 60:
            self.relationship_quality = "good"
        elif trust_score >= 40:
            self.relationship_quality = "fair"
        elif trust_score >= 20:
            self.relationship_quality = "poor"
        else:
            self.relationship_quality = "hostile"
        
        return self.relationship_quality


@dataclass
class LegitimacyAssessment:
    """Comprehensive legitimacy assessment"""
    assessment_id: str
    jurisdiction: str
    assessment_date: datetime
    
    # Legitimacy dimensions (percentages agreeing)
    obligation_to_obey: float = 0.0  # % who feel duty to obey police
    trust_in_police: float = 0.0  # % who trust police
    confidence_effectiveness: float = 0.0  # % confident police effective
    moral_alignment: float = 0.0  # % believe police share community values
    lawfulness_perception: float = 0.0  # % believe police act lawfully
    
    # Procedural justice perceptions (percentages agreeing)
    voice_perception: float = 0.0  # % who feel heard
    neutrality_perception: float = 0.0  # % who perceive fairness
    respect_perception: float = 0.0  # % who feel respected
    trustworthiness_perception: float = 0.0  # % who perceive caring motives
    
    # Outcomes
    compliance_intention: float = 0.0  # % willing to comply
    cooperation_intention: float = 0.0  # % willing to cooperate
    crime_reporting_intention: float = 0.0  # % willing to report crimes
    
    overall_legitimacy_score: Optional[float] = None
    sample_size: int = 0
    response_rate: Optional[float] = None
    
    def calculate_legitimacy(self) -> float:
        """Calculate overall legitimacy score"""
        dimensions = [
            self.obligation_to_obey,
            self.trust_in_police,
            self.confidence_effectiveness,
            self.moral_alignment,
            self.lawfulness_perception
        ]
        self.overall_legitimacy_score = sum(dimensions) / len(dimensions)
        return self.overall_legitimacy_score
    
    def calculate_procedural_justice(self) -> float:
        """Calculate overall procedural justice score"""
        pillars = [
            self.voice_perception,
            self.neutrality_perception,
            self.respect_perception,
            self.trustworthiness_perception
        ]
        return sum(pillars) / len(pillars)
    
    def calculate_outcomes(self) -> float:
        """Calculate behavioral outcomes score"""
        outcomes = [
            self.compliance_intention,
            self.cooperation_intention,
            self.crime_reporting_intention
        ]
        return sum(outcomes) / len(outcomes)


@dataclass
class PoliceLegitimacy:
    """Police legitimacy management system"""
    jurisdiction: str
    department_name: str
    
    assessments: List[LegitimacyAssessment] = field(default_factory=list)
    encounters: List[ProceduralJustice] = field(default_factory=list)
    community_relations: List[CommunityRelations] = field(default_factory=list)
    trust_measurements: List[PublicTrust] = field(default_factory=list)
    
    current_legitimacy_score: Optional[float] = None
    current_trust_level: Optional[TrustLevel] = None
    
    legitimacy_initiatives: List[str] = field(default_factory=list)
    training_programs: List[str] = field(default_factory=list)
    
    def conduct_assessment(self, assessment: LegitimacyAssessment) -> None:
        """Conduct legitimacy assessment"""
        self.assessments.append(assessment)
        self.current_legitimacy_score = assessment.calculate_legitimacy()
    
    def record_encounter(self, encounter: ProceduralJustice) -> None:
        """Record procedural justice encounter"""
        self.encounters.append(encounter)
    
    def add_community_relations(self, relations: CommunityRelations) -> None:
        """Add community relations record"""
        self.community_relations.append(relations)
    
    def measure_trust(self, trust: PublicTrust) -> None:
        """Conduct trust measurement"""
        self.trust_measurements.append(trust)
        trust.calculate_overall_trust()
        self.current_trust_level = trust.trust_level
    
    def launch_initiative(self, initiative: str, purpose: str) -> None:
        """Launch legitimacy improvement initiative"""
        self.legitimacy_initiatives.append(f"{initiative}: {purpose}")
    
    def implement_training(self, program: str, focus: str) -> None:
        """Implement procedural justice training"""
        self.training_programs.append(f"{program} - Focus: {focus}")
    
    def get_average_encounter_score(self) -> Optional[float]:
        """Get average procedural justice score across encounters"""
        if not self.encounters:
            return None
        scores = [e.overall_score for e in self.encounters if e.overall_score is not None]
        return sum(scores) / len(scores) if scores else None
    
    def get_community_trust_by_type(self, community_type: CommunityType) -> List[float]:
        """Get trust scores for specific community type"""
        return [
            trust.calculate_overall_trust() 
            for trust in self.trust_measurements 
            if trust.community_type == community_type
        ]
    
    def get_summary(self) -> Dict[str, any]:
        """Get legitimacy summary"""
        return {
            "jurisdiction": self.jurisdiction,
            "current_legitimacy": self.current_legitimacy_score,
            "current_trust_level": self.current_trust_level.value if self.current_trust_level else None,
            "assessments_conducted": len(self.assessments),
            "encounters_recorded": len(self.encounters),
            "communities_tracked": len(self.community_relations),
            "trust_measurements": len(self.trust_measurements),
            "active_initiatives": len(self.legitimacy_initiatives),
            "training_programs": len(self.training_programs)
        }

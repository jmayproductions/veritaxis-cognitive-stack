"""
Psychopathy Assessment - PCL-R Style Evaluation
================================================

Psychopathy Checklist-Revised (PCL-R) style assessment tool.
Evaluates psychopathic traits across interpersonal, affective, lifestyle, and antisocial dimensions.

Applications:
- Threat actor personality assessment
- Insider threat psychological evaluation
- Criminal behavior prediction
- Risk assessment for dangerous individuals
- Interview/interrogation strategy planning

Note: This is for intelligence/investigative purposes only, not clinical diagnosis.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum
import statistics


class PCLRFactor(Enum):
    """PCL-R four-factor model"""
    INTERPERSONAL = "interpersonal"  # Superficial, grandiose, deceitful
    AFFECTIVE = "affective"  # Lack of empathy, shallow emotions
    LIFESTYLE = "lifestyle"  # Impulsive, irresponsible, parasitic
    ANTISOCIAL = "antisocial"  # Poor behavioral controls, criminal versatility


class PCLRItem(Enum):
    """PCL-R 20 items"""
    # Factor 1: Interpersonal
    GLIBNESS_SUPERFICIAL_CHARM = "glibness_superficial_charm"
    GRANDIOSE_SENSE_OF_SELF_WORTH = "grandiose_sense_of_self_worth"
    PATHOLOGICAL_LYING = "pathological_lying"
    CONNING_MANIPULATIVE = "conning_manipulative"
    
    # Factor 2: Affective
    LACK_OF_REMORSE_OR_GUILT = "lack_of_remorse_or_guilt"
    SHALLOW_AFFECT = "shallow_affect"
    CALLOUS_LACK_OF_EMPATHY = "callous_lack_of_empathy"
    FAILURE_TO_ACCEPT_RESPONSIBILITY = "failure_to_accept_responsibility"
    
    # Factor 3: Lifestyle
    NEED_FOR_STIMULATION = "need_for_stimulation"
    PARASITIC_LIFESTYLE = "parasitic_lifestyle"
    LACK_OF_REALISTIC_LONG_TERM_GOALS = "lack_of_realistic_long_term_goals"
    IMPULSIVITY = "impulsivity"
    IRRESPONSIBILITY = "irresponsibility"
    
    # Factor 4: Antisocial
    POOR_BEHAVIORAL_CONTROLS = "poor_behavioral_controls"
    EARLY_BEHAVIOR_PROBLEMS = "early_behavior_problems"
    JUVENILE_DELINQUENCY = "juvenile_delinquency"
    REVOCATION_OF_CONDITIONAL_RELEASE = "revocation_of_conditional_release"
    CRIMINAL_VERSATILITY = "criminal_versatility"
    
    # Additional items
    PROMISCUOUS_SEXUAL_BEHAVIOR = "promiscuous_sexual_behavior"
    MANY_SHORT_TERM_RELATIONSHIPS = "many_short_term_relationships"


class RiskCategory(Enum):
    """Psychopathy risk categories"""
    LOW = "low"  # PCL-R < 20
    MODERATE = "moderate"  # PCL-R 20-29
    HIGH = "high"  # PCL-R 30+


class FantasyType(Enum):
    """Fantasy-driven behavior types"""
    VIOLENT_FANTASY = "violent_fantasy"
    SEXUAL_FANTASY = "sexual_fantasy"
    POWER_CONTROL_FANTASY = "power_control_fantasy"
    REVENGE_FANTASY = "revenge_fantasy"
    GRANDIOSE_FANTASY = "grandiose_fantasy"
    DESTRUCTION_FANTASY = "destruction_fantasy"


@dataclass
class BehavioralIndicator:
    """Single behavioral indicator for psychopathy assessment"""
    indicator_id: str
    pcl_item: PCLRItem
    description: str
    observed_date: datetime
    
    # Evidence
    source: str = ""  # interview, records, observation
    evidence_strength: str = "moderate"  # weak, moderate, strong
    
    # Scoring
    score: int = 0  # 0, 1, or 2


@dataclass
class InterviewResponse:
    """Interview response for assessment"""
    response_id: str
    question: str
    response: str
    
    # Analysis
    emotional_depth: str = "shallow"  # shallow, moderate, deep
    empathy_shown: bool = False
    responsibility_taken: bool = False
    deception_indicators: int = 0
    grandiosity_level: str = "none"  # none, mild, moderate, severe


@dataclass
class HistoricalRecord:
    """Historical record for assessment"""
    record_id: str
    record_type: str  # criminal, employment, relationships, etc.
    date: datetime
    description: str
    
    # Relevance to psychopathy
    relevant_items: List[PCLRItem] = field(default_factory=list)
    severity: str = "low"  # low, moderate, high


@dataclass
class Subject:
    """Subject for psychopathy assessment"""
    subject_id: str
    name: str
    
    # Demographics
    age: Optional[int] = None
    gender: str = ""
    
    # Assessment data
    behavioral_indicators: List[BehavioralIndicator] = field(default_factory=list)
    interview_responses: List[InterviewResponse] = field(default_factory=list)
    historical_records: List[HistoricalRecord] = field(default_factory=list)
    
    # Background
    criminal_history: List[str] = field(default_factory=list)
    relationship_history: str = ""
    employment_history: str = ""
    childhood_background: str = ""


@dataclass
class PsychopathyAssessment:
    """Complete psychopathy assessment"""
    assessment_id: str
    subject_id: str
    subject_name: str
    assessment_date: datetime
    assessor: str = "Automated System"
    
    # PCL-R scoring (0-40 scale)
    item_scores: Dict[PCLRItem, int] = field(default_factory=dict)
    factor_scores: Dict[PCLRFactor, float] = field(default_factory=dict)
    total_score: float = 0.0
    
    # Risk classification
    risk_category: RiskCategory = RiskCategory.LOW
    percentile: float = 0.0  # Compared to general population
    
    # Factor analysis
    interpersonal_score: float = 0.0  # 0-8
    affective_score: float = 0.0  # 0-8
    lifestyle_score: float = 0.0  # 0-10
    antisocial_score: float = 0.0  # 0-10
    
    # Behavioral predictions
    violence_risk: float = 0.0  # 0-1
    recidivism_risk: float = 0.0  # 0-1
    treatment_amenability: float = 0.5  # 0-1 (lower = less amenable)
    manipulation_capability: float = 0.5  # 0-1
    
    # Fantasy assessment
    fantasy_types: Dict[FantasyType, float] = field(default_factory=dict)
    fantasy_intensity: float = 0.0  # 0-1
    fantasy_to_action_risk: float = 0.0  # 0-1
    
    # Red flags
    critical_items: List[str] = field(default_factory=list)
    red_flags: List[str] = field(default_factory=list)
    
    # Recommendations
    management_strategy: str = ""
    interrogation_approach: str = ""
    risk_mitigation: List[str] = field(default_factory=list)
    
    # Summary
    assessment_summary: str = ""
    confidence_level: float = 0.5  # 0-1


class PsychopathyAssessor:
    """
    Psychopathy Assessment System
    
    PCL-R style psychopathy evaluation for intelligence/investigative purposes.
    
    Applications:
    - Threat actor psychological profiling
    - Insider threat assessment
    - Criminal behavior prediction
    - Interview strategy development
    - Risk assessment
    """
    
    def __init__(self):
        self.subjects: Dict[str, Subject] = {}
        self.assessments: Dict[str, PsychopathyAssessment] = {}
        self.assessment_count = 0
        
        # PCL-R item to factor mapping
        self.item_factor_map = {
            # Interpersonal (Factor 1)
            PCLRItem.GLIBNESS_SUPERFICIAL_CHARM: PCLRFactor.INTERPERSONAL,
            PCLRItem.GRANDIOSE_SENSE_OF_SELF_WORTH: PCLRFactor.INTERPERSONAL,
            PCLRItem.PATHOLOGICAL_LYING: PCLRFactor.INTERPERSONAL,
            PCLRItem.CONNING_MANIPULATIVE: PCLRFactor.INTERPERSONAL,
            
            # Affective (Factor 2)
            PCLRItem.LACK_OF_REMORSE_OR_GUILT: PCLRFactor.AFFECTIVE,
            PCLRItem.SHALLOW_AFFECT: PCLRFactor.AFFECTIVE,
            PCLRItem.CALLOUS_LACK_OF_EMPATHY: PCLRFactor.AFFECTIVE,
            PCLRItem.FAILURE_TO_ACCEPT_RESPONSIBILITY: PCLRFactor.AFFECTIVE,
            
            # Lifestyle (Factor 3)
            PCLRItem.NEED_FOR_STIMULATION: PCLRFactor.LIFESTYLE,
            PCLRItem.PARASITIC_LIFESTYLE: PCLRFactor.LIFESTYLE,
            PCLRItem.LACK_OF_REALISTIC_LONG_TERM_GOALS: PCLRFactor.LIFESTYLE,
            PCLRItem.IMPULSIVITY: PCLRFactor.LIFESTYLE,
            PCLRItem.IRRESPONSIBILITY: PCLRFactor.LIFESTYLE,
            
            # Antisocial (Factor 4)
            PCLRItem.POOR_BEHAVIORAL_CONTROLS: PCLRFactor.ANTISOCIAL,
            PCLRItem.EARLY_BEHAVIOR_PROBLEMS: PCLRFactor.ANTISOCIAL,
            PCLRItem.JUVENILE_DELINQUENCY: PCLRFactor.ANTISOCIAL,
            PCLRItem.REVOCATION_OF_CONDITIONAL_RELEASE: PCLRFactor.ANTISOCIAL,
            PCLRItem.CRIMINAL_VERSATILITY: PCLRFactor.ANTISOCIAL,
        }
    
    def add_subject(self, subject: Subject) -> None:
        """Add subject for assessment"""
        self.subjects[subject.subject_id] = subject
    
    def conduct_assessment(
        self,
        subject_id: str,
        assessment_id: str = "assessment_001",
        assessor: str = "Automated System"
    ) -> PsychopathyAssessment:
        """
        Conduct psychopathy assessment.
        
        Args:
            subject_id: Subject to assess
            assessment_id: Unique assessment identifier
            assessor: Name of assessor
            
        Returns:
            PsychopathyAssessment with PCL-R style scoring
        """
        self.assessment_count += 1
        
        subject = self.subjects.get(subject_id)
        if not subject:
            raise ValueError(f"Subject {subject_id} not found")
        
        assessment = PsychopathyAssessment(
            assessment_id=assessment_id,
            subject_id=subject_id,
            subject_name=subject.name,
            assessment_date=datetime.now(),
            assessor=assessor
        )
        
        # Score PCL-R items
        self._score_items(subject, assessment)
        
        # Calculate factor scores
        self._calculate_factor_scores(assessment)
        
        # Classify risk
        self._classify_risk(assessment)
        
        # Assess fantasy-driven behavior
        self._assess_fantasy(subject, assessment)
        
        # Generate predictions
        self._generate_predictions(assessment)
        
        # Generate recommendations
        self._generate_recommendations(assessment)
        
        self.assessments[assessment_id] = assessment
        
        return assessment
    
    def _score_items(self, subject: Subject, assessment: PsychopathyAssessment) -> None:
        """Score individual PCL-R items"""
        # Initialize all items to 0
        for item in PCLRItem:
            assessment.item_scores[item] = 0
        
        # Score from behavioral indicators
        for indicator in subject.behavioral_indicators:
            current_score = assessment.item_scores.get(indicator.pcl_item, 0)
            assessment.item_scores[indicator.pcl_item] = max(current_score, indicator.score)
        
        # Score from interview responses
        for response in subject.interview_responses:
            # Shallow affect
            if response.emotional_depth == "shallow":
                assessment.item_scores[PCLRItem.SHALLOW_AFFECT] = max(
                    assessment.item_scores[PCLRItem.SHALLOW_AFFECT], 1
                )
            
            # Lack of empathy
            if not response.empathy_shown:
                assessment.item_scores[PCLRItem.CALLOUS_LACK_OF_EMPATHY] = max(
                    assessment.item_scores[PCLRItem.CALLOUS_LACK_OF_EMPATHY], 1
                )
            
            # Failure to accept responsibility
            if not response.responsibility_taken:
                assessment.item_scores[PCLRItem.FAILURE_TO_ACCEPT_RESPONSIBILITY] = max(
                    assessment.item_scores[PCLRItem.FAILURE_TO_ACCEPT_RESPONSIBILITY], 1
                )
            
            # Grandiosity
            if response.grandiosity_level in ["moderate", "severe"]:
                assessment.item_scores[PCLRItem.GRANDIOSE_SENSE_OF_SELF_WORTH] = 2 if response.grandiosity_level == "severe" else 1
            
            # Pathological lying
            if response.deception_indicators > 2:
                assessment.item_scores[PCLRItem.PATHOLOGICAL_LYING] = 2
            elif response.deception_indicators > 0:
                assessment.item_scores[PCLRItem.PATHOLOGICAL_LYING] = max(
                    assessment.item_scores[PCLRItem.PATHOLOGICAL_LYING], 1
                )
        
        # Score from historical records
        for record in subject.historical_records:
            for item in record.relevant_items:
                if record.severity == "high":
                    assessment.item_scores[item] = 2
                elif record.severity == "moderate":
                    assessment.item_scores[item] = max(assessment.item_scores[item], 1)
    
    def _calculate_factor_scores(self, assessment: PsychopathyAssessment) -> None:
        """Calculate factor scores and total"""
        # Initialize factor scores
        for factor in PCLRFactor:
            assessment.factor_scores[factor] = 0.0
        
        # Sum scores by factor
        for item, score in assessment.item_scores.items():
            if item in self.item_factor_map:
                factor = self.item_factor_map[item]
                assessment.factor_scores[factor] += score
        
        # Set individual factor scores
        assessment.interpersonal_score = assessment.factor_scores.get(PCLRFactor.INTERPERSONAL, 0)
        assessment.affective_score = assessment.factor_scores.get(PCLRFactor.AFFECTIVE, 0)
        assessment.lifestyle_score = assessment.factor_scores.get(PCLRFactor.LIFESTYLE, 0)
        assessment.antisocial_score = assessment.factor_scores.get(PCLRFactor.ANTISOCIAL, 0)
        
        # Calculate total score (max 40)
        assessment.total_score = sum(assessment.item_scores.values())
        
        # Calculate percentile (rough approximation)
        # General population mean ~4, SD ~5
        # Criminal population mean ~22, SD ~7
        assessment.percentile = min(99, (assessment.total_score / 40) * 100)
    
    def _classify_risk(self, assessment: PsychopathyAssessment) -> None:
        """Classify risk category"""
        if assessment.total_score >= 30:
            assessment.risk_category = RiskCategory.HIGH
        elif assessment.total_score >= 20:
            assessment.risk_category = RiskCategory.MODERATE
        else:
            assessment.risk_category = RiskCategory.LOW
    
    def _assess_fantasy(self, subject: Subject, assessment: PsychopathyAssessment) -> None:
        """Assess fantasy-driven behavior patterns"""
        fantasy_scores = {ftype: 0.0 for ftype in FantasyType}
        
        # Gather all text data
        all_text = (subject.childhood_background + " " + 
                    subject.employment_history + " " + 
                    subject.relationship_history).lower()
        
        for record in subject.historical_records:
            all_text += " " + record.description.lower()
        
        for response in subject.interview_responses:
            all_text += " " + response.response.lower()
        
        # Fantasy indicators
        fantasy_keywords = ["fantasy", "imagine", "dream", "obsess", "think about", "daydream", "preoccup"]
        fantasy_indicator_count = sum(all_text.count(kw) for kw in fantasy_keywords)
        
        if fantasy_indicator_count > 0:
            # Classify fantasy types
            if any(kw in all_text for kw in ["hurt", "kill", "destroy", "attack", "violence"]):
                fantasy_scores[FantasyType.VIOLENT_FANTASY] = min(1.0, 0.3 + (fantasy_indicator_count * 0.1))
            
            if any(kw in all_text for kw in ["sexual", "rape", "assault", "victim", "abuse"]):
                fantasy_scores[FantasyType.SEXUAL_FANTASY] = min(1.0, 0.3 + (fantasy_indicator_count * 0.1))
            
            if any(kw in all_text for kw in ["control", "power", "dominate", "command", "superior"]):
                fantasy_scores[FantasyType.POWER_CONTROL_FANTASY] = min(1.0, 0.3 + (fantasy_indicator_count * 0.1))
            
            if any(kw in all_text for kw in ["revenge", "payback", "retaliat", "get back", "punish"]):
                fantasy_scores[FantasyType.REVENGE_FANTASY] = min(1.0, 0.3 + (fantasy_indicator_count * 0.1))
            
            if any(kw in all_text for kw in ["great", "superior", "genius", "special", "chosen"]):
                fantasy_scores[FantasyType.GRANDIOSE_FANTASY] = min(1.0, 0.3 + (fantasy_indicator_count * 0.1))
            
            if any(kw in all_text for kw in ["destroy", "chaos", "ruin", "devastate", "burn"]):
                fantasy_scores[FantasyType.DESTRUCTION_FANTASY] = min(1.0, 0.3 + (fantasy_indicator_count * 0.1))
        
        # Store fantasy types
        assessment.fantasy_types = {k: v for k, v in fantasy_scores.items() if v > 0.2}
        
        # Calculate fantasy intensity
        if assessment.fantasy_types:
            assessment.fantasy_intensity = min(1.0, statistics.mean(assessment.fantasy_types.values()))
        
        # Calculate fantasy-to-action risk
        action_risk = 0.0
        
        # High psychopathy increases action risk
        if assessment.total_score >= 30:
            action_risk += 0.4
        elif assessment.total_score >= 20:
            action_risk += 0.3
        
        # Impulsivity factor
        if assessment.item_scores.get(PCLRItem.IMPULSIVITY, 0) == 2:
            action_risk += 0.2
        
        # Poor behavioral controls
        if assessment.item_scores.get(PCLRItem.POOR_BEHAVIORAL_CONTROLS, 0) == 2:
            action_risk += 0.2
        
        # Need for stimulation
        if assessment.item_scores.get(PCLRItem.NEED_FOR_STIMULATION, 0) >= 1:
            action_risk += 0.1
        
        # Fantasy intensity amplifies risk
        if assessment.fantasy_intensity > 0.7:
            action_risk += 0.2
        
        # Criminal history amplifies risk
        if len(subject.criminal_history) > 2:
            action_risk += 0.2
        
        assessment.fantasy_to_action_risk = min(1.0, action_risk)
        
        # Add fantasy-related red flags
        if assessment.fantasy_to_action_risk >= 0.7:
            assessment.red_flags.append(
                f"🚨 EXTREME FANTASY-TO-ACTION RISK ({assessment.fantasy_to_action_risk:.0%}) - "
                f"Very high likelihood of acting on fantasies"
            )
        elif assessment.fantasy_to_action_risk >= 0.5:
            assessment.red_flags.append(
                f"⚠️  HIGH FANTASY-TO-ACTION RISK ({assessment.fantasy_to_action_risk:.0%}) - "
                f"Monitor for behavioral progression"
            )
        
        if assessment.fantasy_intensity > 0.7 and assessment.fantasy_types:
            fantasy_list = ", ".join([f.value.replace('_', ' ').title() for f in assessment.fantasy_types.keys()])
            assessment.red_flags.append(
                f"⚠️  INTENSE FANTASY PATTERNS - Active fantasies: {fantasy_list}"
            )
    
    def _generate_predictions(self, assessment: PsychopathyAssessment) -> None:
        """Generate behavioral predictions"""
        total = assessment.total_score
        
        # Violence risk (increases with psychopathy score and fantasy)
        base_violence_risk = (total / 40) * 1.2
        if assessment.fantasy_to_action_risk > 0.7:
            base_violence_risk += 0.2
        assessment.violence_risk = min(1.0, base_violence_risk)
        
        # Recidivism risk (very high for psychopaths)
        if total >= 30:
            assessment.recidivism_risk = 0.9
        elif total >= 20:
            assessment.recidivism_risk = 0.7
        else:
            assessment.recidivism_risk = 0.4
        
        # Treatment amenability (psychopaths respond poorly to treatment)
        assessment.treatment_amenability = max(0.1, 1.0 - (total / 40))
        
        # Manipulation capability
        interpersonal_ratio = assessment.interpersonal_score / 8.0
        assessment.manipulation_capability = min(1.0, interpersonal_ratio * 1.2)
        
        # Identify critical items
        critical_items = [
            PCLRItem.CALLOUS_LACK_OF_EMPATHY,
            PCLRItem.LACK_OF_REMORSE_OR_GUILT,
            PCLRItem.CONNING_MANIPULATIVE,
            PCLRItem.POOR_BEHAVIORAL_CONTROLS
        ]
        
        for item in critical_items:
            if assessment.item_scores.get(item, 0) == 2:
                assessment.critical_items.append(item.value.replace('_', ' ').title())
        
        # Red flags
        if total >= 30:
            assessment.red_flags.append(
                f"🚨 EXTREME PSYCHOPATHY - PCL-R: {total}/40 (Top 1%)"
            )
        elif total >= 25:
            assessment.red_flags.append(
                f"🚨 SEVERE PSYCHOPATHY - PCL-R: {total}/40"
            )
        elif total >= 20:
            assessment.red_flags.append(
                f"⚠️  MODERATE PSYCHOPATHY - PCL-R: {total}/40"
            )
        
        if assessment.interpersonal_score >= 6:
            assessment.red_flags.append(
                f"⚠️  HIGH manipulation capability ({assessment.manipulation_capability:.0%})"
            )
        
        if assessment.affective_score >= 6:
            assessment.red_flags.append(
                "⚠️  SEVERE emotional deficit - lacks empathy and remorse"
            )
        
        if assessment.antisocial_score >= 8:
            assessment.red_flags.append(
                "⚠️  SEVERE antisocial behavior - extensive criminal history"
            )
    
    def _generate_recommendations(self, assessment: PsychopathyAssessment) -> None:
        """Generate management and interrogation recommendations"""
        total = assessment.total_score
        
        # Management strategy
        if total >= 30:
            assessment.management_strategy = (
                "MAXIMUM SECURITY - Extreme risk. Require highest level of supervision. "
                "Unlikely to respond to rehabilitation. Focus on containment and monitoring."
            )
        elif total >= 20:
            assessment.management_strategy = (
                "HIGH SECURITY - Significant risk. Close supervision required. "
                "Limited treatment prospects. Implement strict behavioral controls."
            )
        else:
            assessment.management_strategy = (
                "MODERATE SECURITY - Some risk. Standard supervision protocols. "
                "May respond to structured interventions."
            )
        
        # Interrogation approach
        if assessment.manipulation_capability > 0.7:
            assessment.interrogation_approach = (
                "HARDBALL TACTICS - Subject is highly manipulative. Avoid rapport-building. "
                "Use confrontational approach, present irrefutable evidence, limit conversation. "
                "Expect lies and manipulation. Record everything."
            )
        elif assessment.interpersonal_score > 4:
            assessment.interrogation_approach = (
                "SKEPTICAL APPROACH - Subject has manipulative tendencies. "
                "Verify all statements. Use evidence-based confrontation. "
                "Avoid being charmed by superficial charm."
            )
        else:
            assessment.interrogation_approach = (
                "STANDARD APPROACH - Use evidence-based interviewing techniques. "
                "Rapport may be effective. Monitor for deception."
            )
        
        # Risk mitigation
        if assessment.violence_risk > 0.7:
            assessment.risk_mitigation.append(
                "Implement violence risk protocols - physical security measures"
            )
        
        if assessment.recidivism_risk > 0.7:
            assessment.risk_mitigation.append(
                "High reoffense risk - intensive monitoring required post-release"
            )
        
        if assessment.manipulation_capability > 0.6:
            assessment.risk_mitigation.append(
                "Manipulation risk - rotate staff, maintain professional boundaries"
            )
        
        if assessment.treatment_amenability < 0.3:
            assessment.risk_mitigation.append(
                "Poor treatment response expected - focus on supervision over rehabilitation"
            )
        
        # Confidence based on data quality
        subject = self.subjects[assessment.subject_id]
        data_points = (
            len(subject.behavioral_indicators) +
            len(subject.interview_responses) +
            len(subject.historical_records)
        )
        assessment.confidence_level = min(0.95, 0.4 + (data_points * 0.05))
        
        # Summary
        assessment.assessment_summary = (
            f"PCL-R Score: {assessment.total_score:.1f}/40 ({assessment.percentile:.0f}th percentile). "
            f"Risk: {assessment.risk_category.value.upper()}. "
            f"Violence risk: {assessment.violence_risk:.0%}, Recidivism: {assessment.recidivism_risk:.0%}. "
            f"Manipulation capability: {assessment.manipulation_capability:.0%}. "
            f"Treatment amenability: {assessment.treatment_amenability:.0%}. "
            f"Confidence: {assessment.confidence_level:.0%}."
        )
    
    def get_statistics(self) -> Dict[str, any]:
        """Get assessor statistics"""
        if not self.assessments:
            return {
                "total_assessments": 0,
                "avg_score": 0.0,
                "high_risk_count": 0
            }
        
        scores = [a.total_score for a in self.assessments.values()]
        high_risk = sum(1 for a in self.assessments.values() if a.risk_category == RiskCategory.HIGH)
        
        return {
            "total_assessments": len(self.assessments),
            "avg_score": statistics.mean(scores),
            "high_risk_count": high_risk,
            "high_risk_percentage": (high_risk / len(self.assessments)) * 100
        }


# Test
if __name__ == "__main__":
    print("="*80)
    print("PSYCHOPATHY ASSESSMENT - PCL-R Style Test")
    print("="*80)
    
    assessor = PsychopathyAssessor()
    
    # Test Subject: High psychopathy individual
    subject = Subject(
        subject_id="subject_001",
        name="John Doe",
        age=35,
        gender="male"
    )
    
    # Add behavioral indicators
    subject.behavioral_indicators = [
        BehavioralIndicator(
            indicator_id="bi_001",
            pcl_item=PCLRItem.GLIBNESS_SUPERFICIAL_CHARM,
            description="Extremely charming in initial interactions, uses charm to manipulate",
            observed_date=datetime.now(),
            evidence_strength="strong",
            score=2
        ),
        BehavioralIndicator(
            indicator_id="bi_002",
            pcl_item=PCLRItem.GRANDIOSE_SENSE_OF_SELF_WORTH,
            description="Believes he is smarter than everyone, constant self-aggrandizement",
            observed_date=datetime.now(),
            evidence_strength="strong",
            score=2
        ),
        BehavioralIndicator(
            indicator_id="bi_003",
            pcl_item=PCLRItem.PATHOLOGICAL_LYING,
            description="Lies habitually even when truth would serve better",
            observed_date=datetime.now(),
            evidence_strength="strong",
            score=2
        ),
        BehavioralIndicator(
            indicator_id="bi_004",
            pcl_item=PCLRItem.CONNING_MANIPULATIVE,
            description="Manipulates others for personal gain, sees people as tools",
            observed_date=datetime.now(),
            evidence_strength="strong",
            score=2
        ),
        BehavioralIndicator(
            indicator_id="bi_005",
            pcl_item=PCLRItem.LACK_OF_REMORSE_OR_GUILT,
            description="No remorse for harming others, rationalizes all actions",
            observed_date=datetime.now(),
            evidence_strength="strong",
            score=2
        ),
        BehavioralIndicator(
            indicator_id="bi_006",
            pcl_item=PCLRItem.CALLOUS_LACK_OF_EMPATHY,
            description="Complete absence of empathy, cold and calculating",
            observed_date=datetime.now(),
            evidence_strength="strong",
            score=2
        ),
    ]
    
    # Add interview responses
    subject.interview_responses = [
        InterviewResponse(
            response_id="ir_001",
            question="How do you feel about the harm you caused?",
            response="They deserved it. They were weak and stupid.",
            emotional_depth="shallow",
            empathy_shown=False,
            responsibility_taken=False,
            grandiosity_level="severe"
        )
    ]
    
    # Add historical records
    subject.historical_records = [
        HistoricalRecord(
            record_id="hr_001",
            record_type="criminal",
            date=datetime(2015, 3, 1),
            description="Arrested for fraud at age 25",
            relevant_items=[PCLRItem.CRIMINAL_VERSATILITY],
            severity="high"
        ),
        HistoricalRecord(
            record_id="hr_002",
            record_type="criminal",
            date=datetime(2020, 7, 15),
            description="Multiple relationship failures due to infidelity and exploitation",
            relevant_items=[PCLRItem.MANY_SHORT_TERM_RELATIONSHIPS],
            severity="moderate"
        )
    ]
    
    assessor.add_subject(subject)
    
    # Conduct assessment
    print("\n" + "="*80)
    print("PSYCHOPATHY ASSESSMENT: John Doe")
    print("="*80)
    
    assessment = assessor.conduct_assessment("subject_001")
    
    print(f"\nSubject: {assessment.subject_name}")
    print(f"Assessment Date: {assessment.assessment_date.strftime('%Y-%m-%d %H:%M')}")
    print(f"Assessor: {assessment.assessor}")
    print(f"Confidence: {assessment.confidence_level:.0%}")
    
    print(f"\n{'='*80}")
    print("PCL-R SCORING")
    print("="*80)
    print(f"Total Score: {assessment.total_score:.1f}/40")
    print(f"Percentile: {assessment.percentile:.0f}th")
    print(f"Risk Category: {assessment.risk_category.value.upper()}")
    
    print(f"\n{'='*80}")
    print("FACTOR SCORES")
    print("="*80)
    print(f"Interpersonal (F1):  {assessment.interpersonal_score:.0f}/8  {'█' * int(assessment.interpersonal_score)}")
    print(f"Affective (F2):      {assessment.affective_score:.0f}/8  {'█' * int(assessment.affective_score)}")
    print(f"Lifestyle (F3):      {assessment.lifestyle_score:.0f}/10 {'█' * int(assessment.lifestyle_score)}")
    print(f"Antisocial (F4):     {assessment.antisocial_score:.0f}/10 {'█' * int(assessment.antisocial_score)}")
    
    print(f"\n{'='*80}")
    print("BEHAVIORAL PREDICTIONS")
    print("="*80)
    print(f"Violence Risk: {assessment.violence_risk:.0%}")
    print(f"Recidivism Risk: {assessment.recidivism_risk:.0%}")
    print(f"Treatment Amenability: {assessment.treatment_amenability:.0%}")
    print(f"Manipulation Capability: {assessment.manipulation_capability:.0%}")
    
    if assessment.critical_items:
        print(f"\n{'='*80}")
        print("CRITICAL ITEMS (Score = 2)")
        print("="*80)
        for item in assessment.critical_items:
            print(f"  • {item}")
    
    if assessment.red_flags:
        print(f"\n{'='*80}")
        print("RED FLAGS")
        print("="*80)
        for flag in assessment.red_flags:
            print(f"  {flag}")
    
    print(f"\n{'='*80}")
    print("MANAGEMENT STRATEGY")
    print("="*80)
    print(assessment.management_strategy)
    
    print(f"\n{'='*80}")
    print("INTERROGATION APPROACH")
    print("="*80)
    print(assessment.interrogation_approach)
    
    if assessment.risk_mitigation:
        print(f"\n{'='*80}")
        print("RISK MITIGATION")
        print("="*80)
        for mitigation in assessment.risk_mitigation:
            print(f"  • {mitigation}")
    
    print(f"\n{'='*80}")
    print("SUMMARY")
    print("="*80)
    print(assessment.assessment_summary)
    
    # Statistics
    print("\n\n" + "="*80)
    print("ASSESSOR STATISTICS")
    print("="*80)
    
    stats = assessor.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.1f}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Psychopathy Assessment: OPERATIONAL")

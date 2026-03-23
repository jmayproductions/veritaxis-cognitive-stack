"""
HUMINT Source Evaluator
=======================

Evaluates human intelligence (HUMINT) sources for credibility, reliability,
and information quality using standardized intelligence assessment frameworks.

Based on "Spycraft Manual" source evaluation and validation techniques.

Applications:
- Witness credibility assessment
- Informant reliability scoring
- Open-source intelligence validation
- Social media source verification
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
import statistics


class SourceReliability(Enum):
    """NATO source reliability ratings"""
    A = "A - Completely Reliable"  # No doubt of authenticity, trustworthiness, or competency
    B = "B - Usually Reliable"  # Minor doubt about authenticity, trustworthiness, or competency
    C = "C - Fairly Reliable"  # Doubt about authenticity, trustworthiness, or competency
    D = "D - Not Usually Reliable"  # Significant doubt about authenticity, trustworthiness, or competency
    E = "E - Unreliable"  # Lacking authenticity, trustworthiness, or competency
    F = "F - Cannot Be Judged"  # No basis for evaluation
    
    def to_score(self) -> float:
        """Convert to numerical score (0-1)"""
        mapping = {'A': 1.0, 'B': 0.8, 'C': 0.6, 'D': 0.4, 'E': 0.2, 'F': 0.0}
        return mapping.get(self.name, 0.0)


class InformationCredibility(Enum):
    """NATO information credibility ratings"""
    ONE = "1 - Confirmed"  # Confirmed by other independent sources
    TWO = "2 - Probably True"  # Not confirmed; logical in itself; consistent with other information
    THREE = "3 - Possibly True"  # Not confirmed; reasonably logical; agrees with some information
    FOUR = "4 - Doubtful"  # Not confirmed; possible but not logical; no other information on the subject
    FIVE = "5 - Improbable"  # Not confirmed; not logical; contradicted by other information
    SIX = "6 - Cannot Be Judged"  # No basis for evaluation
    
    def to_score(self) -> float:
        """Convert to numerical score (0-1)"""
        mapping = {'ONE': 1.0, 'TWO': 0.8, 'THREE': 0.6, 'FOUR': 0.4, 'FIVE': 0.2, 'SIX': 0.0}
        return mapping.get(self.name, 0.0)


class SourceType(Enum):
    """Type of intelligence source"""
    AGENT = "agent"  # Recruited agent
    ASSET = "asset"  # Uncontrolled source
    INFORMANT = "informant"  # Voluntary informant
    DEFECTOR = "defector"  # Defected from adversary
    WITNESS = "witness"  # Eyewitness
    TECHNICAL = "technical"  # SIGINT/IMINT/etc
    OPEN_SOURCE = "open_source"  # OSINT
    LIAISON = "liaison"  # Foreign liaison service
    WALK_IN = "walk_in"  # Unsolicited volunteer


class MotivationType(Enum):
    """Source motivation (MICE model)"""
    MONEY = "money"  # Financial reward
    IDEOLOGY = "ideology"  # Belief system
    COMPROMISE = "compromise"  # Coercion/blackmail
    EGO = "ego"  # Recognition/importance
    REVENGE = "revenge"  # Grudge/retaliation
    MIXED = "mixed"  # Multiple motivations


class BiasType(Enum):
    """Types of source bias"""
    CONFIRMATION = "confirmation"  # Tells you what you want to hear
    CULTURAL = "cultural"  # Cultural misunderstanding
    POLITICAL = "political"  # Political agenda
    FINANCIAL = "financial"  # Financial interest
    PERSONAL = "personal"  # Personal grudge
    RECENCY = "recency"  # Overemphasis on recent events
    AVAILABILITY = "availability"  # Overemphasis on available information


@dataclass
class InformationReport:
    """Individual intelligence report from source"""
    report_id: str
    source_id: str
    
    # Timing
    report_date: datetime
    information_date: Optional[datetime] = None  # When info was obtained
    
    # Content
    subject: str = ""
    content: str = ""
    priority: str = "routine"  # flash, immediate, priority, routine
    
    # Classification
    classification: str = "unclassified"
    
    # Assessment
    source_reliability: SourceReliability = SourceReliability.F
    information_credibility: InformationCredibility = InformationCredibility.SIX
    
    # Validation
    corroborated: bool = False
    corroborating_sources: List[str] = field(default_factory=list)
    contradicted: bool = False
    contradicting_sources: List[str] = field(default_factory=list)
    
    # Verification
    verified: bool = False
    verification_method: str = ""
    
    # Value
    actionable: bool = False
    unique: bool = False  # Information not available elsewhere


@dataclass
class AccessAssessment:
    """Source's access to target information"""
    target_area: str
    
    # Access level
    access_level: str = "none"  # direct, indirect, secondhand, hearsay
    access_frequency: str = "rare"  # constant, frequent, occasional, rare
    
    # Reliability
    demonstrated: bool = False  # Has demonstrated access
    claimed: bool = False  # Claims access
    
    # Evidence
    evidence: List[str] = field(default_factory=list)
    
    # Assessment
    confidence: float = 0.0  # 0-1


@dataclass
class BiasIndicator:
    """Detected bias in source reporting"""
    bias_type: BiasType
    description: str
    
    # Evidence
    examples: List[str] = field(default_factory=list)
    
    # Impact
    severity: str = "low"  # low, medium, high
    affects_reliability: bool = False


@dataclass
class Source:
    """Intelligence source profile"""
    source_id: str
    codename: str
    
    # Classification
    source_type: SourceType
    recruitment_date: Optional[date] = None
    
    # Motivation
    primary_motivation: MotivationType = MotivationType.MIXED
    motivations: List[MotivationType] = field(default_factory=list)
    
    # Background
    nationality: str = ""
    occupation: str = ""
    age: Optional[int] = None
    education_level: str = ""
    
    # Access
    access_areas: List[AccessAssessment] = field(default_factory=list)
    
    # Track record
    reports_submitted: int = 0
    reports_verified: int = 0
    reports_contradicted: int = 0
    unique_reports: int = 0
    
    # Assessment
    overall_reliability: SourceReliability = SourceReliability.F
    reliability_history: List[Tuple[datetime, SourceReliability]] = field(default_factory=list)
    
    # Biases
    known_biases: List[BiasIndicator] = field(default_factory=list)
    
    # Handler information
    handler_id: Optional[str] = None
    last_contact: Optional[datetime] = None
    contact_frequency_days: int = 30
    
    # Status
    active: bool = True
    last_validated: Optional[datetime] = None


@dataclass
class SourceEvaluation:
    """Comprehensive source evaluation"""
    evaluation_id: str
    evaluation_date: datetime
    
    # Subject
    source_id: str
    source_codename: str
    
    # Reliability assessment
    current_reliability: SourceReliability
    reliability_trend: str = "stable"  # improving, stable, declining
    
    # Credibility scoring
    credibility_score: float = 0.0  # 0-1 composite score
    
    # Component scores
    track_record_score: float = 0.0  # Historical accuracy
    access_score: float = 0.0  # Access to target information
    corroboration_score: float = 0.0  # Confirmation by other sources
    timeliness_score: float = 0.0  # Reporting speed
    uniqueness_score: float = 0.0  # Unique information value
    
    # Risk assessment
    bias_risk: float = 0.0  # 0-1
    deception_risk: float = 0.0  # 0-1
    manipulation_risk: float = 0.0  # 0-1
    
    # Analysis
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    red_flags: List[str] = field(default_factory=list)
    
    # Recommendations
    recommended_reliability: SourceReliability = SourceReliability.F
    recommended_actions: List[str] = field(default_factory=list)
    handling_guidance: List[str] = field(default_factory=list)
    
    # Comparison
    peer_ranking: Optional[int] = None  # Rank among similar sources
    
    # Verdict
    assessment_summary: str = ""


class HUMINTSourceEvaluator:
    """
    HUMINT Source Evaluator
    
    Evaluates intelligence sources using:
    - NATO source reliability ratings (A-F)
    - Information credibility assessment (1-6)
    - Track record analysis
    - Access assessment
    - Bias detection
    - Corroboration analysis
    
    OSINT Applications:
    - Witness credibility assessment
    - Social media source verification
    - Informant reliability scoring
    - Expert source validation
    """
    
    # Evaluation thresholds
    MIN_REPORTS_FOR_TRACK_RECORD = 5
    HIGH_VERIFICATION_RATE = 0.75
    LOW_VERIFICATION_RATE = 0.4
    HIGH_CORROBORATION_RATE = 0.6
    TIMELINESS_THRESHOLD_HOURS = 48
    
    def __init__(self):
        self.sources: Dict[str, Source] = {}
        self.reports: Dict[str, InformationReport] = {}
        self.evaluation_count = 0
    
    def add_source(self, source: Source) -> None:
        """Add source for evaluation"""
        self.sources[source.source_id] = source
    
    def add_report(self, report: InformationReport) -> None:
        """Add intelligence report"""
        self.reports[report.report_id] = report
        
        # Update source statistics
        if report.source_id in self.sources:
            source = self.sources[report.source_id]
            source.reports_submitted += 1
            
            if report.verified:
                source.reports_verified += 1
            
            if report.contradicted:
                source.reports_contradicted += 1
            
            if report.unique:
                source.unique_reports += 1
            
            source.last_contact = report.report_date
    
    def evaluate_source(
        self,
        source_id: str,
        evaluation_id: str = "eval_001"
    ) -> SourceEvaluation:
        """
        Perform comprehensive source evaluation.
        
        Args:
            source_id: Source to evaluate
            evaluation_id: Unique evaluation identifier
            
        Returns:
            SourceEvaluation with assessment and recommendations
        """
        self.evaluation_count += 1
        
        source = self.sources.get(source_id)
        if not source:
            raise ValueError(f"Source {source_id} not found")
        
        evaluation = SourceEvaluation(
            evaluation_id=evaluation_id,
            evaluation_date=datetime.now(),
            source_id=source_id,
            source_codename=source.codename,
            current_reliability=source.overall_reliability
        )
        
        # Get source reports
        source_reports = [r for r in self.reports.values() if r.source_id == source_id]
        
        # Calculate component scores
        evaluation.track_record_score = self._assess_track_record(source, source_reports)
        evaluation.access_score = self._assess_access(source)
        evaluation.corroboration_score = self._assess_corroboration(source_reports)
        evaluation.timeliness_score = self._assess_timeliness(source_reports)
        evaluation.uniqueness_score = self._assess_uniqueness(source, source_reports)
        
        # Calculate composite credibility score
        weights = {
            'track_record': 0.35,
            'access': 0.25,
            'corroboration': 0.20,
            'timeliness': 0.10,
            'uniqueness': 0.10
        }
        
        evaluation.credibility_score = (
            evaluation.track_record_score * weights['track_record'] +
            evaluation.access_score * weights['access'] +
            evaluation.corroboration_score * weights['corroboration'] +
            evaluation.timeliness_score * weights['timeliness'] +
            evaluation.uniqueness_score * weights['uniqueness']
        )
        
        # Risk assessment
        evaluation.bias_risk = self._assess_bias_risk(source)
        evaluation.deception_risk = self._assess_deception_risk(source, source_reports)
        evaluation.manipulation_risk = self._assess_manipulation_risk(source)
        
        # Analyze strengths and weaknesses
        self._analyze_strengths_weaknesses(source, source_reports, evaluation)
        
        # Detect red flags
        self._detect_red_flags(source, source_reports, evaluation)
        
        # Assess reliability trend
        self._assess_reliability_trend(source, evaluation)
        
        # Generate recommendations
        self._generate_recommendations(source, evaluation)
        
        # Update source
        source.last_validated = datetime.now()
        
        return evaluation
    
    def _assess_track_record(self, source: Source, reports: List[InformationReport]) -> float:
        """Assess source's historical accuracy"""
        if source.reports_submitted < self.MIN_REPORTS_FOR_TRACK_RECORD:
            return 0.5  # Neutral - insufficient data
        
        # Verification rate
        verification_rate = source.reports_verified / source.reports_submitted
        
        # Contradiction penalty
        contradiction_rate = source.reports_contradicted / source.reports_submitted
        
        # Calculate score
        score = verification_rate - (contradiction_rate * 0.5)
        
        return max(0.0, min(1.0, score))
    
    def _assess_access(self, source: Source) -> float:
        """Assess source's access to target information"""
        if not source.access_areas:
            return 0.0
        
        # Average confidence across access areas
        access_scores = []
        
        for access in source.access_areas:
            score = 0.0
            
            # Access level
            level_scores = {
                'direct': 1.0,
                'indirect': 0.7,
                'secondhand': 0.4,
                'hearsay': 0.2,
                'none': 0.0
            }
            score += level_scores.get(access.access_level, 0.0) * 0.5
            
            # Access frequency
            freq_scores = {
                'constant': 1.0,
                'frequent': 0.8,
                'occasional': 0.5,
                'rare': 0.3
            }
            score += freq_scores.get(access.access_frequency, 0.0) * 0.3
            
            # Demonstrated vs claimed
            if access.demonstrated:
                score += 0.2
            elif access.claimed:
                score += 0.1
            
            access_scores.append(score)
        
        return statistics.mean(access_scores) if access_scores else 0.0
    
    def _assess_corroboration(self, reports: List[InformationReport]) -> float:
        """Assess how often source information is corroborated"""
        if not reports:
            return 0.0
        
        corroborated_count = sum(1 for r in reports if r.corroborated)
        corroboration_rate = corroborated_count / len(reports)
        
        return corroboration_rate
    
    def _assess_timeliness(self, reports: List[InformationReport]) -> float:
        """Assess reporting timeliness"""
        if not reports:
            return 0.0
        
        timely_reports = 0
        
        for report in reports:
            if report.information_date and report.report_date:
                delay = (report.report_date - report.information_date).total_seconds() / 3600
                
                if delay <= self.TIMELINESS_THRESHOLD_HOURS:
                    timely_reports += 1
        
        if not any(r.information_date for r in reports):
            return 0.5  # Cannot judge
        
        total_assessable = sum(1 for r in reports if r.information_date)
        timeliness_rate = timely_reports / max(1, total_assessable)
        
        return timeliness_rate
    
    def _assess_uniqueness(self, source: Source, reports: List[InformationReport]) -> float:
        """Assess value of unique information"""
        if source.reports_submitted == 0:
            return 0.0
        
        uniqueness_rate = source.unique_reports / source.reports_submitted
        
        return uniqueness_rate
    
    def _assess_bias_risk(self, source: Source) -> float:
        """Assess risk from source biases"""
        if not source.known_biases:
            return 0.0
        
        bias_score = 0.0
        
        for bias in source.known_biases:
            severity_scores = {
                'high': 0.3,
                'medium': 0.15,
                'low': 0.05
            }
            bias_score += severity_scores.get(bias.severity, 0.0)
        
        return min(1.0, bias_score)
    
    def _assess_deception_risk(self, source: Source, reports: List[InformationReport]) -> float:
        """Assess risk of deliberate deception"""
        risk = 0.0
        
        # High contradiction rate
        if source.reports_submitted > 0:
            contradiction_rate = source.reports_contradicted / source.reports_submitted
            if contradiction_rate > 0.3:
                risk += 0.4
        
        # Patterns in false information
        if source.reports_contradicted > 3:
            risk += 0.2
        
        # Motivation-based risk
        if source.primary_motivation == MotivationType.MONEY:
            risk += 0.1  # Financial motivation = higher risk
        elif source.primary_motivation == MotivationType.IDEOLOGY:
            risk += 0.15  # May distort to fit ideology
        
        return min(1.0, risk)
    
    def _assess_manipulation_risk(self, source: Source) -> float:
        """Assess risk of source being manipulated by adversary"""
        risk = 0.0
        
        # Walk-ins are high risk
        if source.source_type == SourceType.WALK_IN:
            risk += 0.3
        
        # Defectors can be plants
        if source.source_type == SourceType.DEFECTOR:
            risk += 0.2
        
        # Compromise motivation = already manipulated
        if source.primary_motivation == MotivationType.COMPROMISE:
            risk += 0.2
        
        return min(1.0, risk)
    
    def _analyze_strengths_weaknesses(
        self,
        source: Source,
        reports: List[InformationReport],
        evaluation: SourceEvaluation
    ) -> None:
        """Identify source strengths and weaknesses"""
        # Strengths
        if evaluation.track_record_score > 0.75:
            evaluation.strengths.append(f"Excellent track record ({evaluation.track_record_score:.0%} accuracy)")
        
        if evaluation.access_score > 0.7:
            evaluation.strengths.append(f"Strong access to target information")
        
        if evaluation.uniqueness_score > 0.5:
            evaluation.strengths.append(f"Provides unique intelligence ({evaluation.uniqueness_score:.0%} unique reports)")
        
        if evaluation.corroboration_score > self.HIGH_CORROBORATION_RATE:
            evaluation.strengths.append(f"Highly corroborated reporting ({evaluation.corroboration_score:.0%})")
        
        # Weaknesses
        if evaluation.track_record_score < 0.4:
            evaluation.weaknesses.append("Poor historical accuracy")
        
        if evaluation.access_score < 0.3:
            evaluation.weaknesses.append("Limited access to target information")
        
        if evaluation.bias_risk > 0.5:
            evaluation.weaknesses.append("Significant bias detected")
        
        if source.reports_submitted < self.MIN_REPORTS_FOR_TRACK_RECORD:
            evaluation.weaknesses.append(f"Insufficient reporting history ({source.reports_submitted} reports)")
    
    def _detect_red_flags(
        self,
        source: Source,
        reports: List[InformationReport],
        evaluation: SourceEvaluation
    ) -> None:
        """Detect warning signs about source"""
        # Deception indicators
        if evaluation.deception_risk > 0.6:
            evaluation.red_flags.append(f"HIGH deception risk ({evaluation.deception_risk:.0%})")
        
        # Manipulation indicators
        if evaluation.manipulation_risk > 0.6:
            evaluation.red_flags.append(f"HIGH manipulation risk ({evaluation.manipulation_risk:.0%})")
        
        # Walk-in without verification
        if source.source_type == SourceType.WALK_IN and source.reports_verified < 3:
            evaluation.red_flags.append("Walk-in source with minimal verification")
        
        # Too good to be true
        if source.reports_submitted > 10 and source.reports_contradicted == 0:
            evaluation.red_flags.append("Zero contradictions - possibly too good to be true")
        
        # Confirmation bias pattern
        confirmation_biases = [b for b in source.known_biases if b.bias_type == BiasType.CONFIRMATION]
        if confirmation_biases:
            evaluation.red_flags.append("Confirmation bias detected - may tell handlers what they want to hear")
    
    def _assess_reliability_trend(self, source: Source, evaluation: SourceEvaluation) -> None:
        """Assess if reliability is improving, stable, or declining"""
        if len(source.reliability_history) < 3:
            evaluation.reliability_trend = "stable"
            return
        
        # Compare recent vs older ratings
        recent = [r.to_score() for _, r in source.reliability_history[-3:]]
        older = [r.to_score() for _, r in source.reliability_history[:3]]
        
        recent_avg = statistics.mean(recent)
        older_avg = statistics.mean(older)
        
        if recent_avg > older_avg + 0.15:
            evaluation.reliability_trend = "improving"
        elif recent_avg < older_avg - 0.15:
            evaluation.reliability_trend = "declining"
        else:
            evaluation.reliability_trend = "stable"
    
    def _generate_recommendations(self, source: Source, evaluation: SourceEvaluation) -> None:
        """Generate recommendations for source handling"""
        # Recommend reliability rating
        if evaluation.credibility_score >= 0.85:
            evaluation.recommended_reliability = SourceReliability.A
        elif evaluation.credibility_score >= 0.70:
            evaluation.recommended_reliability = SourceReliability.B
        elif evaluation.credibility_score >= 0.55:
            evaluation.recommended_reliability = SourceReliability.C
        elif evaluation.credibility_score >= 0.35:
            evaluation.recommended_reliability = SourceReliability.D
        else:
            evaluation.recommended_reliability = SourceReliability.E
        
        # Actions
        if evaluation.red_flags:
            evaluation.recommended_actions.append(
                f"PRIORITY: Investigate {len(evaluation.red_flags)} red flags"
            )
        
        if evaluation.track_record_score < 0.5 and source.reports_submitted >= self.MIN_REPORTS_FOR_TRACK_RECORD:
            evaluation.recommended_actions.append(
                "Consider downgrading or terminating source due to poor accuracy"
            )
        
        if evaluation.reliability_trend == "declining":
            evaluation.recommended_actions.append(
                "Source reliability declining - increase validation requirements"
            )
        
        if evaluation.deception_risk > 0.6:
            evaluation.recommended_actions.append(
                "HIGH deception risk - implement enhanced verification"
            )
        
        # Handling guidance
        if evaluation.bias_risk > 0.5:
            evaluation.handling_guidance.append(
                "Account for known biases when evaluating reports"
            )
        
        if source.primary_motivation == MotivationType.MONEY:
            evaluation.handling_guidance.append(
                "Financial motivation - validate all information independently"
            )
        
        if evaluation.corroboration_score < 0.4:
            evaluation.handling_guidance.append(
                "Low corroboration rate - seek independent confirmation for all reports"
            )
        
        # Summary
        reliability_desc = evaluation.recommended_reliability.value.split(' - ')[1]
        evaluation.assessment_summary = (
            f"Source assessed as {evaluation.recommended_reliability.name} ({reliability_desc}) "
            f"with {evaluation.credibility_score:.0%} overall credibility. "
        )
        
        if evaluation.reliability_trend != "stable":
            evaluation.assessment_summary += f"Reliability trend: {evaluation.reliability_trend.upper()}. "
        
        if evaluation.red_flags:
            evaluation.assessment_summary += f"WARNING: {len(evaluation.red_flags)} red flags detected."
    
    def compare_sources(self, source_ids: List[str]) -> List[Tuple[str, float]]:
        """Compare credibility of multiple sources"""
        evaluations = []
        
        for source_id in source_ids:
            if source_id in self.sources:
                eval_result = self.evaluate_source(source_id, f"compare_{source_id}")
                evaluations.append((source_id, eval_result.credibility_score))
        
        # Sort by credibility score
        evaluations.sort(key=lambda x: x[1], reverse=True)
        
        return evaluations
    
    def get_source(self, source_id: str) -> Optional[Source]:
        """Get source by ID"""
        return self.sources.get(source_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get evaluator statistics"""
        return {
            "total_sources": len(self.sources),
            "active_sources": sum(1 for s in self.sources.values() if s.active),
            "total_reports": len(self.reports),
            "evaluations_performed": self.evaluation_count,
            "sources_by_type": {
                stype.value: sum(1 for s in self.sources.values() if s.source_type == stype)
                for stype in SourceType
            }
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("HUMINT SOURCE EVALUATOR - Test Case")
    print("Intelligence Source Credibility Assessment")
    print("=" * 80)
    
    evaluator = HUMINTSourceEvaluator()
    
    # Create high-reliability source
    good_source = Source(
        source_id="src_alpha",
        codename="CARDINAL",
        source_type=SourceType.AGENT,
        recruitment_date=date(2022, 3, 15),
        primary_motivation=MotivationType.IDEOLOGY,
        motivations=[MotivationType.IDEOLOGY],
        nationality="Foreign",
        occupation="Government Official",
        age=45,
        education_level="Masters"
    )
    
    good_source.access_areas.append(AccessAssessment(
        target_area="Foreign Policy",
        access_level="direct",
        access_frequency="frequent",
        demonstrated=True,
        confidence=0.9
    ))
    
    evaluator.add_source(good_source)
    
    # Add verified reports
    for i in range(12):
        report = InformationReport(
            report_id=f"report_alpha_{i}",
            source_id="src_alpha",
            report_date=datetime(2024, 1 + i % 12, 15, 10, 0),
            information_date=datetime(2024, 1 + i % 12, 14, 15, 0),
            subject=f"Intelligence Report {i}",
            content="Sensitive information",
            source_reliability=SourceReliability.B,
            information_credibility=InformationCredibility.TWO,
            verified=True if i < 10 else False,  # 10/12 verified
            corroborated=True if i < 8 else False,  # 8/12 corroborated
            unique=True if i % 3 == 0 else False  # 4/12 unique
        )
        evaluator.add_report(report)
    
    # Create suspicious source (potential deception)
    bad_source = Source(
        source_id="src_beta",
        codename="RAVEN",
        source_type=SourceType.WALK_IN,
        recruitment_date=date(2024, 10, 1),
        primary_motivation=MotivationType.MONEY,
        motivations=[MotivationType.MONEY, MotivationType.EGO],
        nationality="Unknown",
        occupation="Claims to be insider",
        age=38
    )
    
    bad_source.access_areas.append(AccessAssessment(
        target_area="Classified Operations",
        access_level="secondhand",
        access_frequency="rare",
        claimed=True,
        demonstrated=False,
        confidence=0.3
    ))
    
    bad_source.known_biases.append(BiasIndicator(
        bias_type=BiasType.CONFIRMATION,
        description="Tells handlers what they want to hear",
        severity="high",
        affects_reliability=True
    ))
    
    evaluator.add_source(bad_source)
    
    # Add suspicious reports
    for i in range(8):
        report = InformationReport(
            report_id=f"report_beta_{i}",
            source_id="src_beta",
            report_date=datetime(2024, 11, 1 + i, 14, 0),
            information_date=datetime(2024, 10, 20 + i, 10, 0),  # Old information
            subject=f"Suspicious Report {i}",
            content="Too good to be true",
            source_reliability=SourceReliability.D,
            information_credibility=InformationCredibility.FOUR,
            verified=False,
            contradicted=True if i > 4 else False,  # 3/8 contradicted
            corroborated=False
        )
        evaluator.add_report(report)
    
    # Evaluate sources
    print("\n" + "=" * 80)
    print("SOURCE EVALUATION: CARDINAL (High-Quality Source)")
    print("=" * 80)
    
    eval_good = evaluator.evaluate_source("src_alpha")
    
    print(f"\nSource: {eval_good.source_codename}")
    print(f"Evaluation Date: {eval_good.evaluation_date.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nCurrent Reliability: {eval_good.current_reliability.value}")
    print(f"Recommended Reliability: {eval_good.recommended_reliability.value}")
    print(f"Reliability Trend: {eval_good.reliability_trend.upper()}")
    
    print(f"\n{'=' * 80}")
    print("CREDIBILITY SCORING")
    print(f"{'=' * 80}")
    print(f"Overall Credibility: {eval_good.credibility_score:.0%}")
    print(f"\nComponent Scores:")
    print(f"  Track Record: {eval_good.track_record_score:.0%}")
    print(f"  Access: {eval_good.access_score:.0%}")
    print(f"  Corroboration: {eval_good.corroboration_score:.0%}")
    print(f"  Timeliness: {eval_good.timeliness_score:.0%}")
    print(f"  Uniqueness: {eval_good.uniqueness_score:.0%}")
    
    print(f"\n{'=' * 80}")
    print("RISK ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Bias Risk: {eval_good.bias_risk:.0%}")
    print(f"Deception Risk: {eval_good.deception_risk:.0%}")
    print(f"Manipulation Risk: {eval_good.manipulation_risk:.0%}")
    
    print(f"\nStrengths ({len(eval_good.strengths)}):")
    for strength in eval_good.strengths:
        print(f"  ✓ {strength}")
    
    if eval_good.weaknesses:
        print(f"\nWeaknesses ({len(eval_good.weaknesses)}):")
        for weakness in eval_good.weaknesses:
            print(f"  • {weakness}")
    
    if eval_good.red_flags:
        print(f"\nRed Flags ({len(eval_good.red_flags)}):")
        for flag in eval_good.red_flags:
            print(f"  ⚠️  {flag}")
    
    print(f"\nRecommendations:")
    for rec in eval_good.recommended_actions:
        print(f"  • {rec}")
    
    if eval_good.handling_guidance:
        print(f"\nHandling Guidance:")
        for guidance in eval_good.handling_guidance:
            print(f"  • {guidance}")
    
    print(f"\n{'=' * 80}")
    print("ASSESSMENT SUMMARY")
    print(f"{'=' * 80}")
    print(eval_good.assessment_summary)
    
    # Evaluate suspicious source
    print("\n\n" + "=" * 80)
    print("SOURCE EVALUATION: RAVEN (Suspicious Source)")
    print("=" * 80)
    
    eval_bad = evaluator.evaluate_source("src_beta")
    
    print(f"\nSource: {eval_bad.source_codename}")
    print(f"\nCurrent Reliability: {eval_bad.current_reliability.value}")
    print(f"Recommended Reliability: {eval_bad.recommended_reliability.value}")
    
    print(f"\n{'=' * 80}")
    print("CREDIBILITY SCORING")
    print(f"{'=' * 80}")
    print(f"Overall Credibility: {eval_bad.credibility_score:.0%}")
    print(f"\nComponent Scores:")
    print(f"  Track Record: {eval_bad.track_record_score:.0%}")
    print(f"  Access: {eval_bad.access_score:.0%}")
    print(f"  Corroboration: {eval_bad.corroboration_score:.0%}")
    print(f"  Timeliness: {eval_bad.timeliness_score:.0%}")
    
    print(f"\n{'=' * 80}")
    print("RISK ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Bias Risk: {eval_bad.bias_risk:.0%} ⚠️")
    print(f"Deception Risk: {eval_bad.deception_risk:.0%} ⚠️")
    print(f"Manipulation Risk: {eval_bad.manipulation_risk:.0%} ⚠️")
    
    if eval_bad.weaknesses:
        print(f"\nWeaknesses ({len(eval_bad.weaknesses)}):")
        for weakness in eval_bad.weaknesses:
            print(f"  • {weakness}")
    
    if eval_bad.red_flags:
        print(f"\n🚨 RED FLAGS ({len(eval_bad.red_flags)}):")
        for flag in eval_bad.red_flags:
            print(f"  ⚠️  {flag}")
    
    print(f"\nRecommendations:")
    for rec in eval_bad.recommended_actions:
        print(f"  • {rec}")
    
    print(f"\n{'=' * 80}")
    print("ASSESSMENT SUMMARY")
    print(f"{'=' * 80}")
    print(eval_bad.assessment_summary)
    
    # Compare sources
    print("\n\n" + "=" * 80)
    print("SOURCE COMPARISON")
    print("=" * 80)
    
    comparison = evaluator.compare_sources(["src_alpha", "src_beta"])
    
    print("\nRanked by Credibility:")
    for i, (source_id, score) in enumerate(comparison, 1):
        source = evaluator.get_source(source_id)
        print(f"{i}. {source.codename}: {score:.0%}")
    
    print("\n" + "=" * 80)
    print("EVALUATOR STATISTICS")
    print("=" * 80)
    
    stats = evaluator.get_statistics()
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"{key.replace('_', ' ').title()}:")
            for k, v in value.items():
                if v > 0:
                    print(f"  {k}: {v}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ HUMINT Source Evaluator: OPERATIONAL")

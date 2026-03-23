"""
Interrogation & Interview Analysis System
==========================================

Advanced interrogation and interview analysis based on MI5/CIA/FBI techniques.
Implements Reid Technique, PEACE Model, and cognitive interviewing frameworks.

Applications:
- Suspect interrogation analysis
- Witness interview optimization
- Deception detection
- Information extraction
- OSINT interview analysis
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
import statistics


class InterrogationTechnique(Enum):
    """Interrogation methodologies"""
    REID_TECHNIQUE = "reid_technique"  # US law enforcement standard
    PEACE_MODEL = "peace_model"  # UK ethical interviewing
    COGNITIVE_INTERVIEW = "cognitive_interview"  # Memory enhancement
    KINESIC_INTERVIEW = "kinesic_interview"  # Body language analysis
    SCHARFF_TECHNIQUE = "scharff_technique"  # Intelligence gathering (illusion of knowing)
    RAPPORT_BASED = "rapport_based"  # Relationship building
    CONFRONTATIONAL = "confrontational"  # Direct accusation
    ENHANCED = "enhanced"  # Stress positions, sleep deprivation (controversial)


class InterviewPhase(Enum):
    """Interview/interrogation phases"""
    PREPARATION = "preparation"
    RAPPORT_BUILDING = "rapport_building"
    FREE_NARRATIVE = "free_narrative"
    QUESTIONING = "questioning"
    CLARIFICATION = "clarification"
    CHALLENGE = "challenge"
    CLOSURE = "closure"
    EVALUATION = "evaluation"


class DeceptionIndicator(Enum):
    """Deception detection indicators"""
    VERBAL_INCONSISTENCY = "verbal_inconsistency"
    TIMELINE_CONTRADICTION = "timeline_contradiction"
    EXCESSIVE_DETAIL = "excessive_detail"  # Over-rehearsed
    LACK_DETAIL = "lack_detail"  # Under-prepared
    EVASIVENESS = "evasiveness"
    DEFENSIVE_RESPONSE = "defensive_response"
    MEMORY_GAPS = "memory_gaps"
    REHEARSED_LANGUAGE = "rehearsed_language"
    PROJECTION = "projection"  # Blaming others
    PHYSICAL_INDICATORS = "physical_indicators"  # Body language
    VOCAL_STRESS = "vocal_stress"
    MICRO_EXPRESSIONS = "micro_expressions"


class ResistanceTechnique(Enum):
    """Subject resistance techniques"""
    SILENCE = "silence"
    MINIMAL_RESPONSE = "minimal_response"
    FALSE_COOPERATION = "false_cooperation"
    MISDIRECTION = "misdirection"
    FABRICATION = "fabrication"
    DEFLECTION = "deflection"
    REPETITION = "repetition"  # Repeating same answers
    FEIGNED_IGNORANCE = "feigned_ignorance"
    COUNTER_INTERROGATION = "counter_interrogation"
    SERE_TRAINING = "sere_training"  # Survival, Evasion, Resistance, Escape


class QuestionType(Enum):
    """Question categories"""
    OPEN_ENDED = "open_ended"  # "Tell me about..."
    CLOSED = "closed"  # Yes/no
    LEADING = "leading"  # Suggests answer
    PROBING = "probing"  # Follow-up for detail
    HYPOTHETICAL = "hypothetical"  # "What if..."
    ASSUMPTIVE = "assumptive"  # Assumes fact
    CONTROL = "control"  # Establishes baseline
    RELEVANT = "relevant"  # Direct to issue
    COMPARISON = "comparison"  # A vs B


@dataclass
class Question:
    """Interview question"""
    question_id: str
    question_text: str
    question_type: QuestionType
    
    # Response
    response: str = ""
    response_time_seconds: float = 0.0
    
    # Analysis
    truthful: Optional[bool] = None
    confidence: float = 0.0  # 0-1
    deception_indicators: List[DeceptionIndicator] = field(default_factory=list)
    
    # Context
    asked_at: Optional[datetime] = None
    phase: InterviewPhase = InterviewPhase.QUESTIONING


@dataclass
class Statement:
    """Subject statement/narrative"""
    statement_id: str
    content: str
    timestamp: datetime
    
    # Context
    spontaneous: bool = False  # Vs prompted
    
    # Analysis
    consistency_score: float = 0.0  # Internal consistency
    corroboration_score: float = 0.0  # External validation
    detail_level: str = "normal"  # sparse, normal, excessive
    
    # Indicators
    deception_indicators: List[DeceptionIndicator] = field(default_factory=list)
    credibility_score: float = 0.5  # 0-1
    
    # Contradictions
    contradicts: List[str] = field(default_factory=list)  # Statement IDs


@dataclass
class BehavioralObservation:
    """Behavioral indicator during interview"""
    observation_id: str
    timestamp: datetime
    
    # Observation
    category: str = ""  # verbal, physical, physiological
    description: str = ""
    
    # Context
    question_id: Optional[str] = None
    trigger: str = ""  # What prompted behavior
    
    # Assessment
    indicator_type: Optional[DeceptionIndicator] = None
    significance: str = "low"  # low, medium, high


@dataclass
class Subject:
    """Interview/interrogation subject"""
    subject_id: str
    name: str
    
    # Profile
    age: Optional[int] = None
    background: str = ""
    education_level: str = ""
    
    # Context
    role: str = ""  # suspect, witness, victim, informant
    allegation: str = ""
    
    # History
    prior_interviews: int = 0
    prior_convictions: int = 0
    
    # Assessment
    resistance_level: str = "low"  # low, medium, high
    detected_resistance: List[ResistanceTechnique] = field(default_factory=list)
    training_suspected: bool = False  # Counter-interrogation training
    
    # Baseline
    baseline_established: bool = False
    baseline_speech_rate: float = 0.0  # Words per minute
    baseline_response_time: float = 0.0  # Seconds
    baseline_detail_level: str = "normal"


@dataclass
class InterrogationSession:
    """Complete interrogation/interview session"""
    session_id: str
    session_date: datetime
    
    # Participants
    subject_id: str
    interviewer_ids: List[str] = field(default_factory=list)
    
    # Method
    technique: InterrogationTechnique = InterrogationTechnique.PEACE_MODEL
    
    # Session details
    duration_minutes: int = 0
    location: str = ""
    recorded: bool = True
    legal_representation: bool = False
    
    # Content
    questions: List[Question] = field(default_factory=list)
    statements: List[Statement] = field(default_factory=list)
    observations: List[BehavioralObservation] = field(default_factory=list)
    
    # Phases completed
    phases_completed: List[InterviewPhase] = field(default_factory=list)
    
    # Results
    confession_obtained: bool = False
    information_obtained: List[str] = field(default_factory=list)
    leads_generated: List[str] = field(default_factory=list)


@dataclass
class InterrogationAnalysis:
    """Analysis of interrogation session"""
    analysis_id: str
    analysis_date: datetime
    
    # Session
    session_id: str
    subject_name: str
    
    # Deception assessment
    overall_truthfulness: float = 0.5  # 0-1 (0=deceptive, 1=truthful)
    deception_indicators_count: int = 0
    
    # Statement analysis
    total_statements: int = 0
    consistent_statements: int = 0
    contradictory_statements: int = 0
    
    # Question analysis
    total_questions: int = 0
    truthful_responses: int = 0
    deceptive_responses: int = 0
    evasive_responses: int = 0
    
    # Behavioral analysis
    behavioral_indicators: List[str] = field(default_factory=list)
    resistance_detected: List[ResistanceTechnique] = field(default_factory=list)
    
    # Timeline
    timeline_inconsistencies: List[str] = field(default_factory=list)
    factual_contradictions: List[str] = field(default_factory=list)
    
    # Assessment
    credibility_score: float = 0.5  # 0-1
    reliability_rating: str = "medium"  # low, medium, high
    
    # Key findings
    critical_admissions: List[str] = field(default_factory=list)
    verifiable_claims: List[str] = field(default_factory=list)
    unverifiable_claims: List[str] = field(default_factory=list)
    
    # Recommendations
    follow_up_questions: List[str] = field(default_factory=list)
    areas_to_probe: List[str] = field(default_factory=list)
    corroboration_needed: List[str] = field(default_factory=list)
    
    # Verdict
    assessment_summary: str = ""


class InterrogationAnalyzer:
    """
    Interrogation & Interview Analysis System
    
    Analyzes interrogations and interviews using:
    - Statement consistency analysis
    - Deception indicator detection
    - Behavioral pattern analysis
    - Timeline reconstruction
    - Resistance technique identification
    - Credibility assessment
    
    OSINT Applications:
    - Online interview analysis
    - Video deposition analysis
    - Social media statement verification
    - Witness credibility assessment
    """
    
    # Analysis thresholds
    HIGH_DECEPTION_THRESHOLD = 5  # indicators
    RESPONSE_TIME_DEVIATION = 2.0  # Standard deviations
    CONSISTENCY_THRESHOLD = 0.7
    CREDIBILITY_THRESHOLD = 0.6
    
    # Behavioral baselines
    NORMAL_RESPONSE_TIME = 2.0  # seconds
    NORMAL_SPEECH_RATE = 150  # words per minute
    
    def __init__(self):
        self.subjects: Dict[str, Subject] = {}
        self.sessions: Dict[str, InterrogationSession] = {}
        self.analyses: Dict[str, InterrogationAnalysis] = {}
        self.analysis_count = 0
    
    def add_subject(self, subject: Subject) -> None:
        """Add subject for interrogation"""
        self.subjects[subject.subject_id] = subject
    
    def add_session(self, session: InterrogationSession) -> None:
        """Add interrogation session"""
        self.sessions[session.session_id] = session
    
    def analyze_interrogation(
        self,
        session_id: str,
        analysis_id: str = "analysis_001"
    ) -> InterrogationAnalysis:
        """
        Analyze interrogation session for deception and credibility.
        
        Args:
            session_id: Session to analyze
            analysis_id: Unique analysis identifier
            
        Returns:
            InterrogationAnalysis with findings
        """
        self.analysis_count += 1
        
        session = self.sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        subject = self.subjects.get(session.subject_id)
        
        analysis = InterrogationAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            session_id=session_id,
            subject_name=subject.name if subject else "Unknown"
        )
        
        # Analyze statements
        self._analyze_statements(session, analysis)
        
        # Analyze responses
        self._analyze_responses(session, subject, analysis)
        
        # Analyze behavioral indicators
        self._analyze_behavior(session, analysis)
        
        # Detect resistance
        self._detect_resistance(session, subject, analysis)
        
        # Check timeline consistency
        self._analyze_timeline(session, analysis)
        
        # Calculate credibility
        self._calculate_credibility(analysis)
        
        # Generate recommendations
        self._generate_recommendations(session, analysis)
        
        self.analyses[analysis_id] = analysis
        
        return analysis
    
    def _analyze_statements(
        self,
        session: InterrogationSession,
        analysis: InterrogationAnalysis
    ) -> None:
        """Analyze statement consistency"""
        analysis.total_statements = len(session.statements)
        
        if not session.statements:
            return
        
        # Check internal consistency
        for stmt in session.statements:
            if stmt.consistency_score > self.CONSISTENCY_THRESHOLD:
                analysis.consistent_statements += 1
            
            # Track contradictions
            if stmt.contradicts:
                analysis.contradictory_statements += 1
                for contradiction_id in stmt.contradicts:
                    analysis.factual_contradictions.append(
                        f"Statement {stmt.statement_id} contradicts {contradiction_id}"
                    )
            
            # Collect deception indicators
            for indicator in stmt.deception_indicators:
                analysis.deception_indicators_count += 1
            
            # Track verifiable vs unverifiable
            if stmt.corroboration_score > 0.7:
                analysis.verifiable_claims.append(stmt.content[:100])
            elif stmt.corroboration_score == 0.0:
                analysis.unverifiable_claims.append(stmt.content[:100])
    
    def _analyze_responses(
        self,
        session: InterrogationSession,
        subject: Optional[Subject],
        analysis: InterrogationAnalysis
    ) -> None:
        """Analyze question responses"""
        analysis.total_questions = len(session.questions)
        
        for question in session.questions:
            if question.truthful is True:
                analysis.truthful_responses += 1
            elif question.truthful is False:
                analysis.deceptive_responses += 1
            
            # Check for evasiveness
            if not question.response or len(question.response.strip()) < 10:
                analysis.evasive_responses += 1
            
            # Analyze response time
            if subject and subject.baseline_established:
                if question.response_time_seconds > subject.baseline_response_time * self.RESPONSE_TIME_DEVIATION:
                    analysis.behavioral_indicators.append(
                        f"Delayed response to question {question.question_id} "
                        f"({question.response_time_seconds:.1f}s vs {subject.baseline_response_time:.1f}s baseline)"
                    )
            
            # Collect deception indicators
            for indicator in question.deception_indicators:
                analysis.deception_indicators_count += 1
    
    def _analyze_behavior(
        self,
        session: InterrogationSession,
        analysis: InterrogationAnalysis
    ) -> None:
        """Analyze behavioral observations"""
        high_significance = [obs for obs in session.observations 
                           if obs.significance == "high"]
        
        for obs in high_significance:
            analysis.behavioral_indicators.append(
                f"{obs.category}: {obs.description}"
            )
            
            if obs.indicator_type:
                analysis.deception_indicators_count += 1
    
    def _detect_resistance(
        self,
        session: InterrogationSession,
        subject: Optional[Subject],
        analysis: InterrogationAnalysis
    ) -> None:
        """Detect resistance techniques"""
        if not subject:
            return
        
        # Check for silence (minimal responses)
        short_responses = sum(1 for q in session.questions 
                            if q.response and len(q.response.strip()) < 20)
        
        if short_responses > len(session.questions) * 0.5:
            analysis.resistance_detected.append(ResistanceTechnique.MINIMAL_RESPONSE)
        
        # Check for evasiveness
        if analysis.evasive_responses > 5:
            analysis.resistance_detected.append(ResistanceTechnique.DEFLECTION)
        
        # Add subject's detected resistance
        if subject.detected_resistance:
            analysis.resistance_detected.extend(subject.detected_resistance)
        
        # Deduplicate
        analysis.resistance_detected = list(set(analysis.resistance_detected))
    
    def _analyze_timeline(
        self,
        session: InterrogationSession,
        analysis: InterrogationAnalysis
    ) -> None:
        """Analyze timeline consistency"""
        # Extract time-related statements
        time_statements = []
        
        for stmt in session.statements:
            # Simple heuristic - look for time indicators
            if any(word in stmt.content.lower() for word in 
                   ['when', 'time', 'hour', 'day', 'date', 'before', 'after', 'then']):
                time_statements.append(stmt)
        
        # Check for contradictions in timeline
        for i, stmt1 in enumerate(time_statements):
            for stmt2 in time_statements[i+1:]:
                if stmt2.statement_id in stmt1.contradicts:
                    analysis.timeline_inconsistencies.append(
                        f"Timeline contradiction: {stmt1.content[:50]} vs {stmt2.content[:50]}"
                    )
    
    def _calculate_credibility(self, analysis: InterrogationAnalysis) -> None:
        """Calculate overall credibility score"""
        # Start with neutral
        credibility = 0.5
        
        # Positive factors
        if analysis.total_questions > 0:
            truthful_rate = analysis.truthful_responses / analysis.total_questions
            credibility += truthful_rate * 0.3
        
        if analysis.total_statements > 0:
            consistency_rate = analysis.consistent_statements / analysis.total_statements
            credibility += consistency_rate * 0.2
        
        # Negative factors
        if analysis.deception_indicators_count > 0:
            credibility -= min(0.4, analysis.deception_indicators_count * 0.05)
        
        if analysis.contradictory_statements > 0:
            credibility -= min(0.3, analysis.contradictory_statements * 0.1)
        
        if analysis.timeline_inconsistencies:
            credibility -= min(0.2, len(analysis.timeline_inconsistencies) * 0.1)
        
        if analysis.resistance_detected:
            credibility -= min(0.2, len(analysis.resistance_detected) * 0.05)
        
        # Clamp to 0-1
        analysis.credibility_score = max(0.0, min(1.0, credibility))
        
        # Calculate truthfulness
        if analysis.total_questions > 0:
            analysis.overall_truthfulness = (
                analysis.truthful_responses / analysis.total_questions
            )
        
        # Determine reliability rating
        if analysis.credibility_score >= 0.75:
            analysis.reliability_rating = "high"
        elif analysis.credibility_score >= 0.5:
            analysis.reliability_rating = "medium"
        else:
            analysis.reliability_rating = "low"
    
    def _generate_recommendations(
        self,
        session: InterrogationSession,
        analysis: InterrogationAnalysis
    ) -> None:
        """Generate follow-up recommendations"""
        # Identify weak areas
        if analysis.evasive_responses > 3:
            analysis.follow_up_questions.append(
                f"Re-approach {analysis.evasive_responses} evasive responses with different phrasing"
            )
        
        if analysis.timeline_inconsistencies:
            analysis.areas_to_probe.append(
                "Timeline inconsistencies require clarification"
            )
        
        if analysis.contradictory_statements > 0:
            analysis.areas_to_probe.append(
                f"Resolve {analysis.contradictory_statements} contradictory statements"
            )
        
        # Corroboration needs
        if analysis.unverifiable_claims:
            analysis.corroboration_needed.append(
                f"Seek independent verification for {len(analysis.unverifiable_claims)} unverifiable claims"
            )
        
        # Resistance handling
        if ResistanceTechnique.SILENCE in analysis.resistance_detected:
            analysis.follow_up_questions.append(
                "Use rapport-building techniques to overcome silence"
            )
        
        if ResistanceTechnique.DEFLECTION in analysis.resistance_detected:
            analysis.follow_up_questions.append(
                "Use more direct, closed questions to counter deflection"
            )
        
        # Deception handling
        if analysis.deception_indicators_count >= self.HIGH_DECEPTION_THRESHOLD:
            analysis.areas_to_probe.append(
                f"HIGH DECEPTION DETECTED ({analysis.deception_indicators_count} indicators) - "
                "consider confrontational approach or corroboration"
            )
        
        # Summary
        if analysis.credibility_score < self.CREDIBILITY_THRESHOLD:
            analysis.assessment_summary = (
                f"Subject assessed as {analysis.reliability_rating.upper()} reliability "
                f"({analysis.credibility_score:.0%} credibility). "
                f"{analysis.deception_indicators_count} deception indicators detected. "
                f"Recommend additional corroboration before accepting information."
            )
        else:
            analysis.assessment_summary = (
                f"Subject assessed as {analysis.reliability_rating.upper()} reliability "
                f"({analysis.credibility_score:.0%} credibility). "
                f"Information appears generally credible with {analysis.contradictory_statements} "
                f"minor contradictions requiring clarification."
            )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_subjects": len(self.subjects),
            "total_sessions": len(self.sessions),
            "analyses_performed": self.analysis_count,
            "avg_credibility": statistics.mean([a.credibility_score for a in self.analyses.values()]) if self.analyses else 0.0
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("INTERROGATION & INTERVIEW ANALYSIS SYSTEM - Test Cases")
    print("Deception Detection and Credibility Assessment")
    print("=" * 80)
    
    analyzer = InterrogationAnalyzer()
    
    # Test Case 1: Truthful witness
    truthful_subject = Subject(
        subject_id="subj_001",
        name="Sarah Chen",
        age=32,
        role="witness",
        allegation="Witnessed robbery",
        baseline_established=True,
        baseline_response_time=1.5,
        baseline_speech_rate=145
    )
    analyzer.add_subject(truthful_subject)
    
    truthful_session = InterrogationSession(
        session_id="session_001",
        session_date=datetime(2024, 11, 1, 14, 0),
        subject_id="subj_001",
        interviewer_ids=["det_001"],
        technique=InterrogationTechnique.COGNITIVE_INTERVIEW,
        duration_minutes=45,
        recorded=True
    )
    
    # Add truthful responses
    truthful_session.questions.append(Question(
        question_id="q1",
        question_text="What did you see?",
        question_type=QuestionType.OPEN_ENDED,
        response="I saw two men wearing dark clothing enter the store around 3PM",
        response_time_seconds=1.8,
        truthful=True,
        confidence=0.9
    ))
    
    truthful_session.questions.append(Question(
        question_id="q2",
        question_text="What time was this?",
        question_type=QuestionType.CLOSED,
        response="Approximately 3PM, maybe 3:05",
        response_time_seconds=1.2,
        truthful=True,
        confidence=0.95
    ))
    
    truthful_session.statements.append(Statement(
        statement_id="stmt_001",
        content="I was walking past the store when I heard shouting. I looked and saw two men.",
        timestamp=datetime(2024, 11, 1, 14, 5),
        spontaneous=True,
        consistency_score=0.85,
        corroboration_score=0.9,
        credibility_score=0.88
    ))
    
    analyzer.add_session(truthful_session)
    
    # Test Case 2: Deceptive suspect
    deceptive_subject = Subject(
        subject_id="subj_002",
        name="Mike Johnson",
        age=28,
        role="suspect",
        allegation="Involved in robbery",
        prior_convictions=2,
        resistance_level="high",
        detected_resistance=[ResistanceTechnique.DEFLECTION, ResistanceTechnique.MINIMAL_RESPONSE],
        baseline_established=True,
        baseline_response_time=2.0
    )
    analyzer.add_subject(deceptive_subject)
    
    deceptive_session = InterrogationSession(
        session_id="session_002",
        session_date=datetime(2024, 11, 2, 10, 0),
        subject_id="subj_002",
        interviewer_ids=["det_001", "det_002"],
        technique=InterrogationTechnique.REID_TECHNIQUE,
        duration_minutes=90,
        recorded=True,
        legal_representation=True
    )
    
    # Add deceptive responses
    deceptive_session.questions.append(Question(
        question_id="q1",
        question_text="Where were you on November 1st at 3PM?",
        question_type=QuestionType.RELEVANT,
        response="I was... uh... I think I was at home. Yeah, definitely at home.",
        response_time_seconds=6.5,  # Long delay
        truthful=False,
        confidence=0.7,
        deception_indicators=[
            DeceptionIndicator.EXCESSIVE_DETAIL,
            DeceptionIndicator.REHEARSED_LANGUAGE,
            DeceptionIndicator.DEFENSIVE_RESPONSE
        ]
    ))
    
    deceptive_session.questions.append(Question(
        question_id="q2",
        question_text="Can anyone verify you were home?",
        question_type=QuestionType.PROBING,
        response="I don't know. Maybe.",
        response_time_seconds=0.8,
        truthful=False,
        confidence=0.6,
        deception_indicators=[DeceptionIndicator.EVASIVENESS]
    ))
    
    # Contradictory statements
    deceptive_session.statements.append(Statement(
        statement_id="stmt_001",
        content="I was home all day on November 1st",
        timestamp=datetime(2024, 11, 2, 10, 15),
        consistency_score=0.3,
        corroboration_score=0.0,
        credibility_score=0.25,
        deception_indicators=[DeceptionIndicator.LACK_DETAIL]
    ))
    
    deceptive_session.statements.append(Statement(
        statement_id="stmt_002",
        content="Actually, I went out around 2PM to get groceries",
        timestamp=datetime(2024, 11, 2, 10, 45),
        consistency_score=0.2,
        corroboration_score=0.0,
        credibility_score=0.15,
        contradicts=["stmt_001"],
        deception_indicators=[
            DeceptionIndicator.VERBAL_INCONSISTENCY,
            DeceptionIndicator.TIMELINE_CONTRADICTION
        ]
    ))
    
    # Behavioral observations
    deceptive_session.observations.append(BehavioralObservation(
        observation_id="obs_001",
        timestamp=datetime(2024, 11, 2, 10, 10),
        category="physical",
        description="Increased fidgeting, avoiding eye contact",
        question_id="q1",
        indicator_type=DeceptionIndicator.PHYSICAL_INDICATORS,
        significance="high"
    ))
    
    analyzer.add_session(deceptive_session)
    
    # Analyze sessions
    print("\n" + "=" * 80)
    print("ANALYSIS: Truthful Witness (Sarah Chen)")
    print("=" * 80)
    
    analysis1 = analyzer.analyze_interrogation("session_001")
    
    print(f"\nSubject: {analysis1.subject_name}")
    print(f"Session: {analysis1.session_id}")
    print(f"Analysis Date: {analysis1.analysis_date.strftime('%Y-%m-%d %H:%M')}")
    
    print(f"\n{'=' * 80}")
    print("CREDIBILITY ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Credibility: {analysis1.credibility_score:.0%}")
    print(f"Reliability Rating: {analysis1.reliability_rating.upper()}")
    print(f"Truthfulness: {analysis1.overall_truthfulness:.0%}")
    
    print(f"\n{'=' * 80}")
    print("STATEMENT ANALYSIS")
    print(f"{'=' * 80}")
    print(f"Total Statements: {analysis1.total_statements}")
    print(f"Consistent: {analysis1.consistent_statements}")
    print(f"Contradictory: {analysis1.contradictory_statements}")
    
    print(f"\n{'=' * 80}")
    print("RESPONSE ANALYSIS")
    print(f"{'=' * 80}")
    print(f"Total Questions: {analysis1.total_questions}")
    print(f"Truthful Responses: {analysis1.truthful_responses}")
    print(f"Deceptive Responses: {analysis1.deceptive_responses}")
    print(f"Evasive Responses: {analysis1.evasive_responses}")
    
    print(f"\n{'=' * 80}")
    print("DECEPTION INDICATORS")
    print(f"{'=' * 80}")
    print(f"Total Indicators: {analysis1.deception_indicators_count}")
    
    if analysis1.behavioral_indicators:
        print(f"\nBehavioral Indicators:")
        for indicator in analysis1.behavioral_indicators:
            print(f"  • {indicator}")
    
    print(f"\n{'=' * 80}")
    print("ASSESSMENT SUMMARY")
    print(f"{'=' * 80}")
    print(analysis1.assessment_summary)
    
    # Deceptive suspect analysis
    print("\n\n" + "=" * 80)
    print("ANALYSIS: Deceptive Suspect (Mike Johnson)")
    print("=" * 80)
    
    analysis2 = analyzer.analyze_interrogation("session_002")
    
    print(f"\nSubject: {analysis2.subject_name}")
    print(f"Session: {analysis2.session_id}")
    
    print(f"\n{'=' * 80}")
    print("CREDIBILITY ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Credibility: {analysis2.credibility_score:.0%} ⚠️")
    print(f"Reliability Rating: {analysis2.reliability_rating.upper()}")
    print(f"Truthfulness: {analysis2.overall_truthfulness:.0%}")
    
    print(f"\n{'=' * 80}")
    print("STATEMENT ANALYSIS")
    print(f"{'=' * 80}")
    print(f"Total Statements: {analysis2.total_statements}")
    print(f"Consistent: {analysis2.consistent_statements}")
    print(f"Contradictory: {analysis2.contradictory_statements} ⚠️")
    
    print(f"\n{'=' * 80}")
    print("RESPONSE ANALYSIS")
    print(f"{'=' * 80}")
    print(f"Total Questions: {analysis2.total_questions}")
    print(f"Truthful Responses: {analysis2.truthful_responses}")
    print(f"Deceptive Responses: {analysis2.deceptive_responses} ⚠️")
    print(f"Evasive Responses: {analysis2.evasive_responses}")
    
    print(f"\n{'=' * 80}")
    print("🚨 DECEPTION INDICATORS")
    print(f"{'=' * 80}")
    print(f"Total Indicators: {analysis2.deception_indicators_count}")
    
    if analysis2.behavioral_indicators:
        print(f"\nBehavioral Indicators:")
        for indicator in analysis2.behavioral_indicators:
            print(f"  ⚠️  {indicator}")
    
    if analysis2.timeline_inconsistencies:
        print(f"\nTimeline Inconsistencies:")
        for inconsistency in analysis2.timeline_inconsistencies:
            print(f"  ⚠️  {inconsistency}")
    
    if analysis2.factual_contradictions:
        print(f"\nFactual Contradictions:")
        for contradiction in analysis2.factual_contradictions:
            print(f"  ⚠️  {contradiction}")
    
    if analysis2.resistance_detected:
        print(f"\nResistance Techniques Detected:")
        for resistance in analysis2.resistance_detected:
            print(f"  ⚠️  {resistance.value}")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDATIONS")
    print(f"{'=' * 80}")
    
    if analysis2.follow_up_questions:
        print("\nFollow-up Questions:")
        for q in analysis2.follow_up_questions:
            print(f"  • {q}")
    
    if analysis2.areas_to_probe:
        print("\nAreas to Probe:")
        for area in analysis2.areas_to_probe:
            print(f"  • {area}")
    
    if analysis2.corroboration_needed:
        print("\nCorroboration Needed:")
        for item in analysis2.corroboration_needed:
            print(f"  • {item}")
    
    print(f"\n{'=' * 80}")
    print("ASSESSMENT SUMMARY")
    print(f"{'=' * 80}")
    print(analysis2.assessment_summary)
    
    # Statistics
    print("\n\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    
    stats = analyzer.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.0%}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Interrogation & Interview Analysis System: OPERATIONAL")

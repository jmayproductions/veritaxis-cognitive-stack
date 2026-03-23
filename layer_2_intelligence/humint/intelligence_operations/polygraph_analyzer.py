"""
Polygraph Analysis System - Physiological deception detection
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum
import statistics


class QuestionType(Enum):
    CONTROL = "control"
    RELEVANT = "relevant"
    IRRELEVANT = "irrelevant"


class ResponseIndicator(Enum):
    RESPIRATION_CHANGE = "respiration_change"
    HEART_RATE_INCREASE = "heart_rate_increase"
    BLOOD_PRESSURE_SPIKE = "blood_pressure_spike"
    SKIN_CONDUCTANCE_INCREASE = "skin_conductance_increase"


@dataclass
class PolygraphQuestion:
    question_id: str
    question_text: str
    question_type: QuestionType
    response: str = ""
    
    # Physiological readings
    heart_rate: int = 70
    respiration_rate: int = 15
    blood_pressure_systolic: int = 120
    skin_conductance: float = 5.0
    
    # Analysis
    deception_indicators: List[ResponseIndicator] = field(default_factory=list)
    deception_probability: float = 0.5


@dataclass
class PolygraphSession:
    session_id: str
    session_date: datetime
    subject_id: str
    examiner: str = ""
    
    # Baseline (neutral questions)
    baseline_heart_rate: int = 70
    baseline_respiration: int = 15
    baseline_blood_pressure: int = 120
    baseline_skin_conductance: float = 5.0
    
    questions: List[PolygraphQuestion] = field(default_factory=list)


@dataclass
class PolygraphAnalysis:
    analysis_id: str
    session_id: str
    
    total_questions: int = 0
    relevant_questions: int = 0
    deceptive_responses: int = 0
    
    overall_deception_probability: float = 0.5
    result: str = "INCONCLUSIVE"  # PASS, FAIL, INCONCLUSIVE
    
    critical_questions: List[str] = field(default_factory=list)
    assessment_summary: str = ""


class PolygraphAnalyzer:
    DECEPTION_THRESHOLD = 0.7
    HR_SPIKE_THRESHOLD = 15
    RESP_CHANGE_THRESHOLD = 5
    BP_SPIKE_THRESHOLD = 20
    SC_SPIKE_THRESHOLD = 2.0
    
    def __init__(self):
        self.sessions: Dict[str, PolygraphSession] = {}
        self.analyses: Dict[str, PolygraphAnalysis] = {}
    
    def add_session(self, session: PolygraphSession):
        self.sessions[session.session_id] = session
    
    def analyze_polygraph(self, session_id: str) -> PolygraphAnalysis:
        session = self.sessions.get(session_id)
        
        analysis = PolygraphAnalysis(
            analysis_id=f"analysis_{session_id}",
            session_id=session_id,
            total_questions=len(session.questions)
        )
        
        relevant_qs = [q for q in session.questions if q.question_type == QuestionType.RELEVANT]
        analysis.relevant_questions = len(relevant_qs)
        
        for q in session.questions:
            # Analyze physiological responses
            indicators = []
            
            hr_delta = q.heart_rate - session.baseline_heart_rate
            if hr_delta >= self.HR_SPIKE_THRESHOLD:
                indicators.append(ResponseIndicator.HEART_RATE_INCREASE)
            
            resp_delta = abs(q.respiration_rate - session.baseline_respiration)
            if resp_delta >= self.RESP_CHANGE_THRESHOLD:
                indicators.append(ResponseIndicator.RESPIRATION_CHANGE)
            
            bp_delta = q.blood_pressure_systolic - session.baseline_blood_pressure
            if bp_delta >= self.BP_SPIKE_THRESHOLD:
                indicators.append(ResponseIndicator.BLOOD_PRESSURE_SPIKE)
            
            sc_delta = q.skin_conductance - session.baseline_skin_conductance
            if sc_delta >= self.SC_SPIKE_THRESHOLD:
                indicators.append(ResponseIndicator.SKIN_CONDUCTANCE_INCREASE)
            
            q.deception_indicators = indicators
            
            # Calculate deception probability
            if len(indicators) >= 3:
                q.deception_probability = 0.85
            elif len(indicators) == 2:
                q.deception_probability = 0.65
            elif len(indicators) == 1:
                q.deception_probability = 0.55
            else:
                q.deception_probability = 0.2
        
        # Count deceptive responses in relevant questions
        analysis.deceptive_responses = sum(
            1 for q in relevant_qs if q.deception_probability >= self.DECEPTION_THRESHOLD
        )
        
        # Overall assessment
        if relevant_qs:
            analysis.overall_deception_probability = statistics.mean(
                [q.deception_probability for q in relevant_qs]
            )
        
        # Determine result
        if analysis.overall_deception_probability >= 0.75:
            analysis.result = "FAIL"
        elif analysis.overall_deception_probability <= 0.35:
            analysis.result = "PASS"
        else:
            analysis.result = "INCONCLUSIVE"
        
        # Identify critical questions
        analysis.critical_questions = [
            q.question_text for q in relevant_qs 
            if q.deception_probability >= self.DECEPTION_THRESHOLD
        ]
        
        analysis.assessment_summary = (
            f"{analysis.result}: {analysis.deceptive_responses}/{analysis.relevant_questions} "
            f"relevant questions show deception ({analysis.overall_deception_probability:.0%} probability)"
        )
        
        self.analyses[analysis.analysis_id] = analysis
        return analysis


if __name__ == "__main__":
    print("="*80)
    print("POLYGRAPH ANALYSIS SYSTEM - Test")
    print("="*80)
    
    analyzer = PolygraphAnalyzer()
    
    # Test 1: Truthful subject
    truthful_session = PolygraphSession(
        session_id="poly_001",
        session_date=datetime.now(),
        subject_id="subj_001",
        examiner="John Smith",
        baseline_heart_rate=72,
        baseline_respiration=16,
        baseline_blood_pressure=118,
        baseline_skin_conductance=4.5
    )
    
    truthful_session.questions.append(PolygraphQuestion(
        question_id="q1",
        question_text="Did you steal classified documents?",
        question_type=QuestionType.RELEVANT,
        response="No",
        heart_rate=75,
        respiration_rate=17,
        blood_pressure_systolic=120,
        skin_conductance=4.8
    ))
    
    truthful_session.questions.append(PolygraphQuestion(
        question_id="q2",
        question_text="Have you ever contacted foreign intelligence?",
        question_type=QuestionType.RELEVANT,
        response="No",
        heart_rate=74,
        respiration_rate=16,
        blood_pressure_systolic=119,
        skin_conductance=4.6
    ))
    
    analyzer.add_session(truthful_session)
    
    # Test 2: Deceptive subject
    deceptive_session = PolygraphSession(
        session_id="poly_002",
        session_date=datetime.now(),
        subject_id="subj_002",
        examiner="John Smith",
        baseline_heart_rate=70,
        baseline_respiration=15,
        baseline_blood_pressure=120,
        baseline_skin_conductance=5.0
    )
    
    deceptive_session.questions.append(PolygraphQuestion(
        question_id="q1",
        question_text="Did you provide information to unauthorized persons?",
        question_type=QuestionType.RELEVANT,
        response="No",
        heart_rate=95,  # +25
        respiration_rate=22,  # +7
        blood_pressure_systolic=145,  # +25
        skin_conductance=8.5  # +3.5
    ))
    
    deceptive_session.questions.append(PolygraphQuestion(
        question_id="q2",
        question_text="Have you been approached by foreign agents?",
        question_type=QuestionType.RELEVANT,
        response="No",
        heart_rate=92,  # +22
        respiration_rate=21,  # +6
        blood_pressure_systolic=142,  # +22
        skin_conductance=8.0  # +3.0
    ))
    
    analyzer.add_session(deceptive_session)
    
    # Analyze both
    print("\nANALYSIS 1: Truthful Subject")
    print("="*80)
    analysis1 = analyzer.analyze_polygraph("poly_001")
    print(f"Result: {analysis1.result}")
    print(f"Deception Probability: {analysis1.overall_deception_probability:.0%}")
    print(f"Deceptive Responses: {analysis1.deceptive_responses}/{analysis1.relevant_questions}")
    print(f"Summary: {analysis1.assessment_summary}")
    
    print("\n\nANALYSIS 2: Deceptive Subject")
    print("="*80)
    analysis2 = analyzer.analyze_polygraph("poly_002")
    print(f"Result: {analysis2.result} 🚨")
    print(f"Deception Probability: {analysis2.overall_deception_probability:.0%}")
    print(f"Deceptive Responses: {analysis2.deceptive_responses}/{analysis2.relevant_questions}")
    
    if analysis2.critical_questions:
        print(f"\nCritical Questions:")
        for q in analysis2.critical_questions:
            print(f"  🚨 {q}")
    
    print(f"\nSummary: {analysis2.assessment_summary}")
    print("\n✅ Polygraph Analysis System: OPERATIONAL")

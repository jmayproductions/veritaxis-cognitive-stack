"""
Debriefing Framework - Systematic intelligence extraction from defectors/agents
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum
import statistics


class SubjectType(Enum):
    DEFECTOR = "defector"
    AGENT = "agent"
    DETAINEE = "detainee"
    WITNESS = "witness"


class InformationCategory(Enum):
    ORGANIZATIONAL = "organizational"
    OPERATIONAL = "operational"
    TECHNICAL = "technical"
    BIOGRAPHICAL = "biographical"
    INTELLIGENCE_METHODS = "intelligence_methods"


class VerificationLevel(Enum):
    UNVERIFIED = "unverified"
    PARTIALLY_VERIFIED = "partially_verified"
    VERIFIED = "verified"
    CONTRADICTED = "contradicted"


@dataclass
class InformationItem:
    item_id: str
    category: InformationCategory
    content: str
    verification_level: VerificationLevel = VerificationLevel.UNVERIFIED
    credibility: float = 0.5
    sources_corroborating: int = 0
    intelligence_value: str = "medium"


@dataclass
class DebriefingSession:
    session_id: str
    session_date: datetime
    subject_id: str
    duration_minutes: int = 0
    information_items: List[InformationItem] = field(default_factory=list)
    questions_asked: int = 0
    cooperation_level: float = 0.5


@dataclass
class Subject:
    subject_id: str
    name: str
    subject_type: SubjectType
    background: str = ""
    access_level: str = ""
    credibility_score: float = 0.5


@dataclass
class DebriefingAnalysis:
    analysis_id: str
    subject_id: str
    total_sessions: int = 0
    total_information_items: int = 0
    verified_items: int = 0
    high_value_items: int = 0
    overall_credibility: float = 0.5
    assessment_summary: str = ""


class DebriefingAnalyzer:
    def __init__(self):
        self.subjects: Dict[str, Subject] = {}
        self.sessions: List[DebriefingSession] = []
        self.analyses: Dict[str, DebriefingAnalysis] = {}
    
    def add_subject(self, subject: Subject):
        self.subjects[subject.subject_id] = subject
    
    def add_session(self, session: DebriefingSession):
        self.sessions.append(session)
    
    def analyze_debriefing(self, subject_id: str) -> DebriefingAnalysis:
        subject = self.subjects.get(subject_id)
        subject_sessions = [s for s in self.sessions if s.subject_id == subject_id]
        
        all_items = []
        for session in subject_sessions:
            all_items.extend(session.information_items)
        
        verified = sum(1 for i in all_items if i.verification_level == VerificationLevel.VERIFIED)
        high_value = sum(1 for i in all_items if i.intelligence_value == "high")
        
        avg_cred = statistics.mean([i.credibility for i in all_items]) if all_items else 0.5
        
        analysis = DebriefingAnalysis(
            analysis_id=f"analysis_{subject_id}",
            subject_id=subject_id,
            total_sessions=len(subject_sessions),
            total_information_items=len(all_items),
            verified_items=verified,
            high_value_items=high_value,
            overall_credibility=avg_cred,
            assessment_summary=f"{verified}/{len(all_items)} items verified, {high_value} high-value intelligence"
        )
        
        self.analyses[analysis.analysis_id] = analysis
        return analysis


if __name__ == "__main__":
    print("="*80)
    print("DEBRIEFING FRAMEWORK - Test")
    print("="*80)
    
    analyzer = DebriefingAnalyzer()
    
    subject = Subject(
        subject_id="def_001",
        name="Viktor Ivanov",
        subject_type=SubjectType.DEFECTOR,
        background="Former SVR officer",
        access_level="SECRET",
        credibility_score=0.8
    )
    analyzer.add_subject(subject)
    
    session = DebriefingSession(
        session_id="ses_001",
        session_date=datetime.now(),
        subject_id="def_001",
        duration_minutes=120,
        questions_asked=45,
        cooperation_level=0.85
    )
    
    session.information_items.append(InformationItem(
        item_id="info_001",
        category=InformationCategory.OPERATIONAL,
        content="SVR rezidentura in London has 12 officers",
        verification_level=VerificationLevel.VERIFIED,
        credibility=0.9,
        sources_corroborating=2,
        intelligence_value="high"
    ))
    
    session.information_items.append(InformationItem(
        item_id="info_002",
        category=InformationCategory.ORGANIZATIONAL,
        content="Directorate S handles illegals program",
        verification_level=VerificationLevel.VERIFIED,
        credibility=0.95,
        sources_corroborating=3,
        intelligence_value="high"
    ))
    
    analyzer.add_session(session)
    
    analysis = analyzer.analyze_debriefing("def_001")
    
    print(f"\nSubject: {subject.name}")
    print(f"Type: {subject.subject_type.value}")
    print(f"Sessions: {analysis.total_sessions}")
    print(f"Information Items: {analysis.total_information_items}")
    print(f"Verified: {analysis.verified_items}")
    print(f"High-Value: {analysis.high_value_items}")
    print(f"Credibility: {analysis.overall_credibility:.0%}")
    print(f"\nSummary: {analysis.assessment_summary}")
    print("\n✅ Debriefing Framework: OPERATIONAL")

"""
Witness and Interrogation Module
==================================

Witness management, interview techniques, statement analysis,
and suspect interrogation for homicide investigations.

Author: Veritaxis Framework
Date: November 2, 2025
Updated: November 4, 2025 - Behavioral analysis integration
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4

# Behavioral analysis integration
try:
    from ..behavioral_analysis import (
        MultimodalDeceptionDetector,
        BaselineProfiler,
        SubjectType,
        DeceptionScore
    )
    BEHAVIORAL_ANALYSIS_AVAILABLE = True
except ImportError:
    BEHAVIORAL_ANALYSIS_AVAILABLE = False


class WitnessType(Enum):
    """Type of witness"""
    EYEWITNESS = "eyewitness"  # Saw the crime
    EAR_WITNESS = "ear_witness"  # Heard something
    CHARACTER_WITNESS = "character_witness"  # Knows victim/suspect
    EXPERT_WITNESS = "expert_witness"  # Forensic expert
    FIRST_RESPONDER = "first_responder"  # Police/EMS
    PERSON_WHO_DISCOVERED_BODY = "discovered_body"
    ALIBIALIAS_WITNESS = "alibi_witness"  # Confirms alibi
    INFORMANT = "informant"


class StatementReliability(Enum):
    """Reliability of witness statement"""
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    QUESTIONABLE = "questionable"
    CONTRADICTORY = "contradictory"


class InterrogationTechnique(Enum):
    """Interrogation approaches"""
    RAPPORT_BUILDING = "rapport_building"
    COGNITIVE_INTERVIEW = "cognitive_interview"
    REID_TECHNIQUE = "reid_technique"
    PEACE_MODEL = "peace_model"  # UK method
    DIRECT_CONFRONTATION = "direct_confrontation"
    MINIMIZATION = "minimization"
    MAXIMIZATION = "maximization"
    GOOD_COP_BAD_COP = "good_cop_bad_cop"


@dataclass
class Witness:
    """Witness information"""
    witness_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    witness_type: WitnessType = WitnessType.EYEWITNESS
    
    # Contact information
    phone: str = ""
    address: str = ""
    email: str = ""
    
    # Background
    age: Optional[int] = None
    occupation: str = ""
    relationship_to_victim: str = ""
    relationship_to_suspect: str = ""
    
    # Statement details
    statement_given: bool = False
    statement_date: Optional[datetime] = None
    interviewed_by: str = ""
    statement_reliability: StatementReliability = StatementReliability.MODERATE
    
    # What they know
    what_witnessed: str = ""
    time_of_observation: Optional[datetime] = None
    location_during_incident: str = ""
    
    # Credibility factors
    intoxicated: bool = False
    vision_impaired: bool = False
    hearing_impaired: bool = False
    mental_state: str = "stable"
    prior_convictions: List[str] = field(default_factory=list)
    motive_to_lie: bool = False
    motive_to_lie_reason: str = ""
    
    # Cooperation
    cooperative: bool = True
    willing_to_testify: bool = False
    
    # Notes
    notes: str = ""


@dataclass
class WitnessStatement:
    """Formal witness statement"""
    statement_id: str = field(default_factory=lambda: str(uuid4()))
    witness_id: str = ""
    
    # Statement details
    statement_date: Optional[datetime] = None
    location_given: str = ""
    interviewer: str = ""
    
    # Content
    statement_text: str = ""
    recorded: bool = False
    recording_type: str = ""  # Audio, video, written
    transcribed: bool = False
    
    # Key points
    key_facts: List[str] = field(default_factory=list)
    timeline_elements: List[Dict[str, Any]] = field(default_factory=list)
    descriptions: Dict[str, str] = field(default_factory=dict)  # Person, vehicle, weapon
    
    # Verification
    sworn: bool = False
    signed: bool = False
    contradictions: List[str] = field(default_factory=list)
    corroborated_by: List[str] = field(default_factory=list)  # Other witness IDs
    
    # Follow-up
    follow_up_needed: bool = False
    follow_up_questions: List[str] = field(default_factory=list)


@dataclass
class SuspectInterview:
    """Suspect interview/interrogation record"""
    interview_id: str = field(default_factory=lambda: str(uuid4()))
    suspect_id: str = ""
    
    # Interview details
    interview_date: Optional[datetime] = None
    location: str = ""
    duration_minutes: int = 0
    
    # Legal
    miranda_rights_given: bool = False
    attorney_present: bool = False
    attorney_requested: bool = False
    waived_rights: bool = False
    
    # Personnel
    interviewer: str = ""
    second_detective: str = ""
    
    # Technique
    technique_used: InterrogationTechnique = InterrogationTechnique.RAPPORT_BUILDING
    
    # Content
    statement_given: bool = False
    confession: bool = False
    confession_details: str = ""
    alibi_provided: bool = False
    alibi_details: str = ""
    
    # Responses
    denied_involvement: bool = False
    admitted_presence: bool = False
    blame_shifted_to: str = ""
    
    # Behavior observations
    demeanor: str = ""
    emotional_state: str = ""
    deceptive_indicators: List[str] = field(default_factory=list)
    
    # Recording
    recorded: bool = False
    recording_type: str = ""
    transcribed: bool = False
    
    # Evidence confronted with
    evidence_presented: List[str] = field(default_factory=list)
    response_to_evidence: str = ""
    
    # Results
    incriminating_statements: List[str] = field(default_factory=list)
    exculpatory_statements: List[str] = field(default_factory=list)
    
    notes: str = ""


class WitnessManager:
    """Manage witnesses and statements"""
    
    def __init__(self, case_number: str):
        self.case_number = case_number
        self.witnesses: List[Witness] = []
        self.statements: List[WitnessStatement] = []
    
    def add_witness(
        self,
        name: str,
        witness_type: WitnessType,
        what_witnessed: str = ""
    ) -> Witness:
        """Add witness to case"""
        witness = Witness(
            name=name,
            witness_type=witness_type,
            what_witnessed=what_witnessed
        )
        self.witnesses.append(witness)
        return witness
    
    def record_statement(
        self,
        witness_id: str,
        statement_text: str,
        interviewer: str,
        recorded: bool = False
    ) -> WitnessStatement:
        """Record witness statement"""
        statement = WitnessStatement(
            witness_id=witness_id,
            statement_text=statement_text,
            interviewer=interviewer,
            statement_date=datetime.now(),
            recorded=recorded
        )
        
        self.statements.append(statement)
        
        # Update witness record
        for witness in self.witnesses:
            if witness.witness_id == witness_id:
                witness.statement_given = True
                witness.statement_date = datetime.now()
                witness.interviewed_by = interviewer
                break
        
        return statement
    
    def assess_reliability(
        self,
        witness_id: str,
        factors: Dict[str, Any]
    ) -> StatementReliability:
        """Assess witness statement reliability"""
        reliability_score = 100
        
        # Negative factors
        if factors.get("intoxicated", False):
            reliability_score -= 30
        if factors.get("vision_impaired", False):
            reliability_score -= 20
        if factors.get("motive_to_lie", False):
            reliability_score -= 40
        if factors.get("prior_convictions", 0) > 0:
            reliability_score -= 15
        if factors.get("contradictions", 0) > 2:
            reliability_score -= 25
        
        # Positive factors
        if factors.get("corroborated", False):
            reliability_score += 20
        if factors.get("physical_evidence_supports", False):
            reliability_score += 25
        
        # Determine reliability
        if reliability_score >= 80:
            reliability = StatementReliability.HIGH
        elif reliability_score >= 60:
            reliability = StatementReliability.MODERATE
        elif reliability_score >= 40:
            reliability = StatementReliability.LOW
        else:
            reliability = StatementReliability.QUESTIONABLE
        
        # Update witness record
        for witness in self.witnesses:
            if witness.witness_id == witness_id:
                witness.statement_reliability = reliability
                break
        
        return reliability
    
    def find_contradictions(
        self,
        statement_id: str,
        other_statement_ids: List[str]
    ) -> List[str]:
        """Identify contradictions between statements"""
        contradictions: List[str] = []
        
        target_statement = None
        for stmt in self.statements:
            if stmt.statement_id == statement_id:
                target_statement = stmt
                break
        
        if not target_statement:
            return contradictions
        
        # Simple keyword-based contradiction detection
        # In practice, this would be more sophisticated
        for other_id in other_statement_ids:
            for stmt in self.statements:
                if stmt.statement_id == other_id:
                    # Look for opposing statements
                    if "left" in target_statement.statement_text and "right" in stmt.statement_text:
                        contradictions.append("Directional contradiction")
                    if "yes" in target_statement.statement_text and "no" in stmt.statement_text:
                        contradictions.append("Affirmative contradiction")
        
        return contradictions
    
    def get_witness_summary(self) -> Dict[str, Any]:
        """Generate witness summary"""
        return {
            "total_witnesses": len(self.witnesses),
            "statements_recorded": len(self.statements),
            "eyewitnesses": sum(
                1 for w in self.witnesses 
                if w.witness_type == WitnessType.EYEWITNESS
            ),
            "willing_to_testify": sum(1 for w in self.witnesses if w.willing_to_testify),
            "high_reliability": sum(
                1 for w in self.witnesses 
                if w.statement_reliability == StatementReliability.HIGH
            ),
            "cooperative": sum(1 for w in self.witnesses if w.cooperative)
        }


class InterrogationManager:
    """Manage suspect interrogations with behavioral analysis"""
    
    def __init__(self, case_number: str, enable_behavioral_analysis: bool = True):
        self.case_number = case_number
        self.interviews: List[SuspectInterview] = []
        
        # Behavioral analysis integration
        self.behavioral_analysis_enabled = enable_behavioral_analysis and BEHAVIORAL_ANALYSIS_AVAILABLE
        if self.behavioral_analysis_enabled:
            self.deception_detector = MultimodalDeceptionDetector()
            self.baseline_profiler = BaselineProfiler()
            self.baselines: Dict[str, Any] = {}  # suspect_id -> baseline
        else:
            self.deception_detector = None
            self.baseline_profiler = None
            self.baselines = {}
    
    def conduct_interrogation(
        self,
        suspect_id: str,
        interviewer: str,
        location: str = "interview_room",
        video_frames: Optional[List[Any]] = None,
        audio_data: Optional[Any] = None
    ) -> SuspectInterview:
        """Begin suspect interrogation with optional behavioral analysis"""
        interview = SuspectInterview(
            suspect_id=suspect_id,
            interviewer=interviewer,
            location=location,
            interview_date=datetime.now()
        )
        
        # Establish baseline if behavioral analysis enabled
        if self.behavioral_analysis_enabled and video_frames and audio_data:
            if suspect_id not in self.baselines:
                # Use first few minutes of casual conversation for baseline
                baseline = self.baseline_profiler.create_baseline_from_session(
                    video_frames=video_frames[:300],  # First 5 min at 60fps
                    audio_segments=audio_data[:300],
                    transcripts=["casual conversation"],
                    subject_id=suspect_id
                )
                self.baselines[suspect_id] = baseline
        
        self.interviews.append(interview)
        return interview
    
    def administer_miranda_rights(
        self,
        interview_id: str,
        waived: bool = False
    ) -> bool:
        """Record Miranda rights administration"""
        for interview in self.interviews:
            if interview.interview_id == interview_id:
                interview.miranda_rights_given = True
                interview.waived_rights = waived
                return True
        return False
    
    def record_confession(
        self,
        interview_id: str,
        confession_details: str,
        incriminating_statements: List[str]
    ) -> bool:
        """Record confession"""
        for interview in self.interviews:
            if interview.interview_id == interview_id:
                interview.confession = True
                interview.confession_details = confession_details
                interview.incriminating_statements = incriminating_statements
                interview.statement_given = True
                return True
        return False
    
    def record_deceptive_indicators(
        self,
        interview_id: str,
        indicators: List[str],
        video_frames: Optional[List[Any]] = None,
        audio_data: Optional[Any] = None,
        transcript: str = "",
        question: str = ""
    ) -> Dict[str, Any]:
        """Record behavioral deception indicators with multimodal analysis"""
        for interview in self.interviews:
            if interview.interview_id == interview_id:
                interview.deceptive_indicators.extend(indicators)
                
                # Perform multimodal behavioral analysis if enabled
                behavioral_result = {"behavioral_analysis_performed": False}
                if self.behavioral_analysis_enabled and video_frames and audio_data:
                    baseline = self.baselines.get(interview.suspect_id)
                    
                    deception_score = self.deception_detector.analyze_interview_segment(
                        video_frames=video_frames,
                        audio_data=audio_data,
                        transcript=transcript,
                        question=question,
                        baseline=baseline,
                        subject_type=SubjectType.SUSPECT
                    )
                    
                    behavioral_result = {
                        "behavioral_analysis_performed": True,
                        "overall_deception_probability": deception_score.overall_deception_probability,
                        "confidence": deception_score.confidence.value,
                        "body_language_deception": deception_score.body_language_deception,
                        "facial_deception": deception_score.facial_deception,
                        "voice_deception": deception_score.voice_deception,
                        "total_deception_markers": deception_score.total_deception_markers,
                        "behavioral_flags": deception_score.behavioral_flags,
                        "cross_modal_conflicts": deception_score.cross_modal_conflicts,
                        "recommended_follow_ups": deception_score.recommended_follow_ups[:3]
                    }
                    
                    # Add high-confidence deception markers to interview record
                    if deception_score.overall_deception_probability > 0.7:
                        interview.deceptive_indicators.append(
                            f"MULTIMODAL DECEPTION: {deception_score.overall_deception_probability:.1%} probability"
                        )
                        interview.deceptive_indicators.extend(deception_score.behavioral_flags[:5])
                
                return behavioral_result
        
        return {"error": "Interview not found", "behavioral_analysis_performed": False}
    
    def get_interrogation_summary(self) -> Dict[str, Any]:
        """Generate interrogation summary with behavioral analysis"""
        summary = {
            "total_interviews": len(self.interviews),
            "confessions": sum(1 for i in self.interviews if i.confession),
            "miranda_given": sum(1 for i in self.interviews if i.miranda_rights_given),
            "attorney_requested": sum(1 for i in self.interviews if i.attorney_requested),
            "alibis_provided": sum(1 for i in self.interviews if i.alibi_provided),
            "denials": sum(1 for i in self.interviews if i.denied_involvement),
            "recorded": sum(1 for i in self.interviews if i.recorded),
            "behavioral_analysis_enabled": self.behavioral_analysis_enabled
        }
        
        if self.behavioral_analysis_enabled:
            summary["baselines_established"] = len(self.baselines)
            summary["suspects_with_baselines"] = list(self.baselines.keys())
        
        return summary
    
    def analyze_full_interrogation(
        self,
        interview_id: str,
        video_frames: List[Any],
        audio_data: Any,
        segments: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Analyze complete interrogation with behavioral analysis.
        
        Args:
            interview_id: ID of the interview
            video_frames: All video frames from interrogation
            audio_data: Complete audio recording
            segments: List of {"question": str, "answer": str, "timestamp": str} dicts
        
        Returns:
            Complete analysis with deception timeline
        """
        if not self.behavioral_analysis_enabled:
            return {"error": "Behavioral analysis not enabled"}
        
        interview = None
        for i in self.interviews:
            if i.interview_id == interview_id:
                interview = i
                break
        
        if not interview:
            return {"error": "Interview not found"}
        
        baseline = self.baselines.get(interview.suspect_id)
        
        # Analyze full interrogation
        analysis = self.deception_detector.analyze_full_interview(
            video_frames=video_frames,
            audio_data=audio_data,
            segments=segments,
            baseline=baseline,
            subject_type=SubjectType.SUSPECT
        )
        
        return {
            "interview_id": interview_id,
            "suspect_id": interview.suspect_id,
            "overall_deception_probability": analysis.overall_deception_probability,
            "high_risk_segments": [
                {
                    "segment_number": i,
                    "question": seg["question"],
                    "deception_probability": seg["deception_score"],
                    "key_markers": seg.get("markers", [])[:3]
                }
                for i, seg in enumerate(analysis.segment_analyses)
                if seg["deception_score"] > 0.7
            ],
            "deception_timeline": analysis.deception_timeline,
            "total_markers": sum(len(seg.get("markers", [])) for seg in analysis.segment_analyses),
            "recommended_follow_ups": analysis.recommended_follow_ups[:5],
            "baseline_quality": baseline.quality_score if baseline else None
        }


class StatementAnalyzer:
    """Analyze statements for consistency and credibility"""
    
    @staticmethod
    def analyze_consistency(
        statement1: str,
        statement2: str
    ) -> Dict[str, Any]:
        """Compare two statements for consistency"""
        # Simplified analysis - in practice would use NLP
        statement1_lower = statement1.lower()
        statement2_lower = statement2.lower()
        
        # Check for common keywords
        keywords1 = set(statement1_lower.split())
        keywords2 = set(statement2_lower.split())
        
        common = keywords1 & keywords2
        unique1 = keywords1 - keywords2
        unique2 = keywords2 - keywords1
        
        consistency_score = len(common) / max(len(keywords1), len(keywords2))
        
        return {
            "consistency_score": round(consistency_score, 2),
            "common_elements": len(common),
            "unique_to_statement1": len(unique1),
            "unique_to_statement2": len(unique2),
            "assessment": "consistent" if consistency_score > 0.6 else "inconsistent"
        }
    
    @staticmethod
    def extract_timeline(statement_text: str) -> List[Dict[str, str]]:
        """Extract timeline elements from statement"""
        timeline = []
        
        # Look for time indicators (simplified)
        time_indicators = ["morning", "afternoon", "evening", "night", "midnight", 
                          "am", "pm", "o'clock", "around", "approximately"]
        
        sentences = statement_text.split(".")
        for sentence in sentences:
            for indicator in time_indicators:
                if indicator in sentence.lower():
                    timeline.append({
                        "time_reference": indicator,
                        "event": sentence.strip()
                    })
                    break
        
        return timeline
    
    @staticmethod
    def identify_vague_language(statement_text: str) -> List[str]:
        """Identify vague or evasive language"""
        vague_phrases = [
            "i think", "maybe", "probably", "i guess", "i don't remember",
            "i'm not sure", "possibly", "perhaps", "kind of", "sort of",
            "i believe", "as far as i know", "to the best of my knowledge"
        ]
        
        found_vague = []
        statement_lower = statement_text.lower()
        
        for phrase in vague_phrases:
            if phrase in statement_lower:
                found_vague.append(phrase)
        
        return found_vague

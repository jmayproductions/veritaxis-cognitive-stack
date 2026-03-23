"""
Evidence Management Module
==========================

Chain of custody, interview tracking, document analysis,
witness management, and exhibit building for forensic investigations.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class EvidenceType(Enum):
    """Types of evidence"""
    DOCUMENT = "document"
    ELECTRONIC = "electronic"
    TESTIMONY = "testimony"
    PHYSICAL = "physical"
    PHOTOGRAPHIC = "photographic"
    AUDIO = "audio"
    VIDEO = "video"


class CustodyAction(Enum):
    """Chain of custody actions"""
    COLLECTED = "collected"
    TRANSFERRED = "transferred"
    ANALYZED = "analyzed"
    STORED = "stored"
    RETRIEVED = "retrieved"
    RETURNED = "returned"


@dataclass
class Evidence:
    """Evidence item"""
    evidence_id: str = field(default_factory=lambda: str(uuid4()))
    type: EvidenceType = EvidenceType.DOCUMENT
    description: str = ""
    collection_date: datetime = field(default_factory=datetime.now)
    collected_by: str = ""
    location: str = ""
    hash_value: str = ""  # For digital evidence integrity
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CustodyEntry:
    """Chain of custody entry"""
    timestamp: datetime = field(default_factory=datetime.now)
    action: CustodyAction = CustodyAction.COLLECTED
    person: str = ""
    location: str = ""
    notes: str = ""


@dataclass
class Interview:
    """Interview record with behavioral analysis support"""
    interview_id: str = field(default_factory=lambda: str(uuid4()))
    interviewee: str = ""
    interviewer: str = ""
    date: datetime = field(default_factory=datetime.now)
    location: str = ""
    transcript: str = ""
    key_statements: List[str] = field(default_factory=list)
    inconsistencies: List[str] = field(default_factory=list)
    
    # Behavioral analysis fields
    deception_probability: Optional[float] = None
    behavioral_markers: List[str] = field(default_factory=list)
    credibility_score: Optional[float] = None
    baseline_established: bool = False


class ChainOfCustody:
    """Manage chain of custody for evidence"""
    
    def __init__(self):
        self.evidence_custody: Dict[str, List[CustodyEntry]] = {}
        
    def record_action(
        self,
        evidence_id: str,
        action: CustodyAction,
        person: str,
        location: str = "",
        notes: str = ""
    ) -> None:
        """Record custody action"""
        if evidence_id not in self.evidence_custody:
            self.evidence_custody[evidence_id] = []
        
        entry = CustodyEntry(
            action=action,
            person=person,
            location=location,
            notes=notes
        )
        self.evidence_custody[evidence_id].append(entry)
    
    def get_chain(self, evidence_id: str) -> List[CustodyEntry]:
        """Get complete chain of custody"""
        return self.evidence_custody.get(evidence_id, [])
    
    def verify_chain(self, evidence_id: str) -> Dict[str, Any]:
        """Verify integrity of chain of custody"""
        chain = self.get_chain(evidence_id)
        
        if not chain:
            return {"valid": False, "reason": "No custody records"}
        
        # Check for gaps in custody
        gaps = []
        for i in range(len(chain) - 1):
            current = chain[i]
            next_entry = chain[i + 1]
            
            # If transferred, next action should be received
            if current.action == CustodyAction.TRANSFERRED:
                time_gap = (next_entry.timestamp - current.timestamp).total_seconds()
                if time_gap > 86400:  # > 24 hours
                    gaps.append(f"Gap of {time_gap/3600:.1f} hours between entries {i} and {i+1}")
        
        return {
            "valid": len(gaps) == 0,
            "entry_count": len(chain),
            "gaps": gaps,
            "first_custody": chain[0].person if chain else None,
            "current_custody": chain[-1].person if chain else None
        }


class InterviewTracker:
    """Track and analyze interviews with behavioral analysis"""
    
    def __init__(self, enable_behavioral_analysis: bool = True):
        self.interviews: Dict[str, Interview] = {}
        
        # Behavioral analysis integration
        try:
            from ..behavioral_analysis import (
                MultimodalDeceptionDetector,
                BaselineProfiler,
                SubjectType
            )
            self.behavioral_analysis_available = True
            if enable_behavioral_analysis:
                self.deception_detector = MultimodalDeceptionDetector()
                self.baseline_profiler = BaselineProfiler()
                self.baselines: Dict[str, Any] = {}
            else:
                self.deception_detector = None
                self.baseline_profiler = None
                self.baselines = {}
        except ImportError:
            self.behavioral_analysis_available = False
            self.deception_detector = None
            self.baseline_profiler = None
            self.baselines = {}
        
    def record_interview(
        self,
        interview: Interview,
        video_frames: Optional[List[Any]] = None,
        audio_data: Optional[Any] = None,
        subject_type: str = "employee"
    ) -> str:
        """Record interview with optional behavioral analysis"""
        self.interviews[interview.interview_id] = interview
        
        # Perform behavioral analysis if data available
        if self.deception_detector and video_frames and audio_data and interview.transcript:
            # Establish baseline if not already done
            if interview.interviewee not in self.baselines:
                baseline = self.baseline_profiler.create_baseline_from_session(
                    video_frames=video_frames[:300],
                    audio_segments=audio_data[:300],
                    transcripts=["initial casual conversation"],
                    subject_id=interview.interviewee
                )
                self.baselines[interview.interviewee] = baseline
                interview.baseline_established = True
            
            # Map subject type string to enum
            subject_type_map = {
                "employee": SubjectType.EMPLOYEE,
                "executive": SubjectType.EXECUTIVE,
                "witness": SubjectType.WITNESS,
                "suspect": SubjectType.SUSPECT,
                "informant": SubjectType.INFORMANT
            }
            
            from ..behavioral_analysis import SubjectType as ST
            subject_enum = subject_type_map.get(subject_type.lower(), ST.SUBJECT_OF_INTEREST)
            
            # Analyze interview
            baseline = self.baselines.get(interview.interviewee)
            deception_score = self.deception_detector.analyze_interview_segment(
                video_frames=video_frames,
                audio_data=audio_data,
                transcript=interview.transcript,
                question="",  # Full interview
                baseline=baseline,
                subject_type=subject_enum
            )
            
            interview.deception_probability = deception_score.overall_deception_probability
            interview.credibility_score = 1.0 - deception_score.overall_deception_probability
            interview.behavioral_markers = deception_score.behavioral_flags[:10]
            
            # Add high-risk markers to inconsistencies
            if deception_score.overall_deception_probability > 0.7:
                interview.inconsistencies.append(
                    f"HIGH DECEPTION RISK: {deception_score.overall_deception_probability:.1%} probability"
                )
        
        return interview.interview_id
    
    def analyze_statement_consistency(
        self,
        subject: str
    ) -> Dict[str, Any]:
        """Analyze consistency across multiple interviews of same person"""
        subject_interviews = [
            i for i in self.interviews.values()
            if i.interviewee == subject
        ]
        
        if len(subject_interviews) < 2:
            return {"sufficient_data": False}
        
        # Compare key statements
        all_statements = []
        for interview in subject_interviews:
            all_statements.extend(interview.key_statements)
        
        all_inconsistencies = []
        for interview in subject_interviews:
            all_inconsistencies.extend(interview.inconsistencies)
        
        return {
            "sufficient_data": True,
            "interview_count": len(subject_interviews),
            "total_statements": len(all_statements),
            "inconsistencies": all_inconsistencies,
            "consistency_score": 100 - (len(all_inconsistencies) * 10)
        }


class DocumentAnalyzer:
    """Analyze documents for evidence"""
    
    def __init__(self):
        self.documents: List[Evidence] = []
        
    def analyze_document(self, doc: Evidence) -> Dict[str, Any]:
        """Analyze document"""
        analysis = {
            "document_id": doc.evidence_id,
            "type": doc.type.value,
            "collection_date": doc.collection_date.isoformat(),
            "flags": []
        }
        
        # Check metadata for red flags
        if doc.metadata.get("modified_after_period_end"):
            analysis["flags"].append("Modified after period end")
        
        if doc.metadata.get("unsigned"):
            analysis["flags"].append("Missing signature")
        
        return analysis


class WitnessManager:
    """Manage witness information"""
    
    def __init__(self):
        self.witnesses: Dict[str, Dict[str, Any]] = {}
        
    def add_witness(
        self,
        name: str,
        contact: str,
        role: str,
        credibility_score: int = 5
    ) -> None:
        """Add witness"""
        self.witnesses[name] = {
            "name": name,
            "contact": contact,
            "role": role,
            "credibility_score": credibility_score,
            "interviews": [],
            "evidence_provided": []
        }


class ExhibitBuilder:
    """Build exhibits for reports/litigation"""
    
    def __init__(self):
        self.exhibits: List[Dict[str, Any]] = []
        
    def create_exhibit(
        self,
        exhibit_number: str,
        title: str,
        evidence_ids: List[str],
        description: str = ""
    ) -> Dict[str, Any]:
        """Create exhibit"""
        exhibit = {
            "exhibit_number": exhibit_number,
            "title": title,
            "description": description,
            "evidence_ids": evidence_ids,
            "created_date": datetime.now()
        }
        self.exhibits.append(exhibit)
        return exhibit


class EvidenceManager:
    """Main evidence management orchestrator"""
    
    def __init__(self):
        self.evidence_items: Dict[str, Evidence] = {}
        self.chain_of_custody = ChainOfCustody()
        self.interview_tracker = InterviewTracker()
        self.document_analyzer = DocumentAnalyzer()
        self.witness_manager = WitnessManager()
        self.exhibit_builder = ExhibitBuilder()
        
    def collect_evidence(
        self,
        evidence: Evidence,
        collected_by: str,
        location: str
    ) -> str:
        """Collect and register evidence"""
        self.evidence_items[evidence.evidence_id] = evidence
        
        # Record initial custody
        self.chain_of_custody.record_action(
            evidence.evidence_id,
            CustodyAction.COLLECTED,
            collected_by,
            location,
            f"Initial collection: {evidence.description}"
        )
        
        return evidence.evidence_id
    
    def transfer_evidence(
        self,
        evidence_id: str,
        to_person: str,
        location: str,
        reason: str = ""
    ) -> bool:
        """Transfer evidence custody"""
        if evidence_id not in self.evidence_items:
            return False
        
        self.chain_of_custody.record_action(
            evidence_id,
            CustodyAction.TRANSFERRED,
            to_person,
            location,
            reason
        )
        
        return True
    
    def generate_evidence_summary(self) -> Dict[str, Any]:
        """Generate summary of all evidence"""
        return {
            "total_evidence_items": len(self.evidence_items),
            "by_type": {
                etype.value: len([e for e in self.evidence_items.values() if e.type == etype])
                for etype in EvidenceType
            },
            "total_interviews": len(self.interview_tracker.interviews),
            "total_exhibits": len(self.exhibit_builder.exhibits),
            "chain_of_custody_verified": sum(
                1 for eid in self.evidence_items.keys()
                if self.chain_of_custody.verify_chain(eid)["valid"]
            )
        }

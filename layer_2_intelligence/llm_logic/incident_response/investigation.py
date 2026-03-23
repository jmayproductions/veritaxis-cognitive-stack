"""
Investigation Engine
===================

Incident investigation with evidence collection, timeline analysis,
and root cause determination.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field


class InvestigationStatus(Enum):
    """Investigation status"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    EVIDENCE_GATHERING = "evidence_gathering"
    ANALYSIS = "analysis"
    ROOT_CAUSE_FOUND = "root_cause_found"
    COMPLETED = "completed"
    SUSPENDED = "suspended"


class EvidenceType(Enum):
    """Types of evidence"""
    LOG_ENTRY = "log_entry"
    METRIC = "metric"
    TRACE = "trace"
    SCREENSHOT = "screenshot"
    NETWORK_CAPTURE = "network_capture"
    SYSTEM_STATE = "system_state"
    USER_REPORT = "user_report"
    MODEL_OUTPUT = "model_output"
    PROMPT_HISTORY = "prompt_history"
    ERROR_MESSAGE = "error_message"
    OTHER = "other"


@dataclass
class Evidence:
    """Investigation evidence"""
    evidence_id: str
    evidence_type: EvidenceType
    description: str
    data: Any
    collected_at: datetime = field(default_factory=datetime.now)
    collected_by: Optional[str] = None
    source: Optional[str] = None
    
    # Chain of custody
    custody_chain: List[str] = field(default_factory=list)
    
    # Metadata
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TimelineEvent:
    """Event in investigation timeline"""
    timestamp: datetime
    event_type: str
    description: str
    source: str
    details: Dict[str, Any] = field(default_factory=dict)
    related_events: List[str] = field(default_factory=list)


@dataclass
class Timeline:
    """Investigation timeline"""
    timeline_id: str
    events: List[TimelineEvent] = field(default_factory=list)
    
    def add_event(self, event: TimelineEvent):
        """Add event to timeline"""
        self.events.append(event)
        self.events.sort(key=lambda e: e.timestamp)
    
    def get_events_in_range(
        self,
        start: datetime,
        end: datetime
    ) -> List[TimelineEvent]:
        """Get events within time range"""
        return [e for e in self.events if start <= e.timestamp <= end]


@dataclass
class ImpactAssessment:
    """Assessment of incident impact"""
    affected_users: int = 0
    affected_systems: List[str] = field(default_factory=list)
    data_compromised: bool = False
    service_disrupted: bool = False
    financial_impact: Optional[float] = None
    reputational_impact: str = "unknown"  # low, medium, high, critical
    regulatory_impact: bool = False
    
    # Detailed metrics
    downtime_minutes: Optional[float] = None
    failed_requests: int = 0
    affected_transactions: int = 0
    
    notes: str = ""


@dataclass
class Investigation:
    """Investigation record"""
    investigation_id: str
    incident_id: str
    title: str
    status: InvestigationStatus = InvestigationStatus.OPEN
    
    # Team
    lead_investigator: Optional[str] = None
    team_members: List[str] = field(default_factory=list)
    
    # Evidence
    evidence: List[Evidence] = field(default_factory=list)
    
    # Timeline
    timeline: Timeline = None
    
    # Analysis
    hypotheses: List[str] = field(default_factory=list)
    findings: List[str] = field(default_factory=list)
    root_cause: Optional[str] = None
    contributing_factors: List[str] = field(default_factory=list)
    
    # Impact
    impact_assessment: Optional[ImpactAssessment] = None
    
    # Dates
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timeline is None:
            self.timeline = Timeline(timeline_id=f"{self.investigation_id}-timeline")


class RootCauseAnalyzer:
    """
    Root Cause Analysis Engine
    
    Uses 5 Whys, Fishbone, and other RCA techniques
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
    
    def five_whys(self, problem: str, depth: int = 5) -> List[str]:
        """
        5 Whys analysis
        
        In practice, would integrate with LLM to generate whys
        """
        whys = [problem]
        
        # Placeholder: In real implementation, use LLM to generate each why
        for i in range(depth - 1):
            whys.append(f"Why {i+1}: Analyzing... (LLM integration needed)")
        
        return whys
    
    def fishbone_analysis(
        self,
        problem: str,
        categories: Optional[List[str]] = None
    ) -> Dict[str, List[str]]:
        """
        Fishbone (Ishikawa) diagram analysis
        
        Categories: People, Process, Technology, Environment, etc.
        """
        if categories is None:
            categories = ['People', 'Process', 'Technology', 'Environment', 'Data']
        
        fishbone = {category: [] for category in categories}
        
        # Placeholder: In real implementation, LLM would analyze each category
        for category in categories:
            fishbone[category].append(f"Analyze {category} factors...")
        
        return fishbone
    
    def determine_root_cause(
        self,
        evidence: List[Evidence],
        timeline: Timeline
    ) -> Dict[str, Any]:
        """
        Determine root cause from evidence and timeline
        
        Uses multiple RCA techniques
        """
        # Analyze timeline for causal relationships
        events = timeline.events
        
        # Look for initiating events
        initiating_events = []
        if events:
            # First significant event
            initiating_events.append(events[0])
        
        # Analyze evidence patterns
        evidence_by_type = {}
        for e in evidence:
            t = e.evidence_type.value
            if t not in evidence_by_type:
                evidence_by_type[t] = []
            evidence_by_type[t].append(e)
        
        return {
            'root_cause_hypothesis': "Analysis in progress",
            'initiating_events': [e.description for e in initiating_events],
            'evidence_summary': {k: len(v) for k, v in evidence_by_type.items()},
            'timeline_span': {
                'start': events[0].timestamp.isoformat() if events else None,
                'end': events[-1].timestamp.isoformat() if events else None
            }
        }


class InvestigationEngine:
    """
    Comprehensive Investigation Engine
    
    Manages investigation lifecycle:
    - Evidence collection
    - Timeline reconstruction
    - Root cause analysis
    - Impact assessment
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.investigations: Dict[str, Investigation] = {}
        self.root_cause_analyzer = RootCauseAnalyzer(config)
    
    def create_investigation(
        self,
        incident_id: str,
        title: str,
        lead_investigator: Optional[str] = None
    ) -> Investigation:
        """Create new investigation"""
        inv_id = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        investigation = Investigation(
            investigation_id=inv_id,
            incident_id=incident_id,
            title=title,
            lead_investigator=lead_investigator
        )
        
        self.investigations[inv_id] = investigation
        return investigation
    
    def collect_evidence(
        self,
        investigation_id: str,
        evidence_type: EvidenceType,
        description: str,
        data: Any,
        source: Optional[str] = None
    ) -> Evidence:
        """Collect evidence for investigation"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        evidence = Evidence(
            evidence_id=f"{investigation_id}-EVD-{len(investigation.evidence)}",
            evidence_type=evidence_type,
            description=description,
            data=data,
            source=source
        )
        
        investigation.evidence.append(evidence)
        
        # Update status
        if investigation.status == InvestigationStatus.OPEN:
            investigation.status = InvestigationStatus.EVIDENCE_GATHERING
        
        return evidence
    
    def add_timeline_event(
        self,
        investigation_id: str,
        timestamp: datetime,
        event_type: str,
        description: str,
        source: str,
        details: Optional[Dict[str, Any]] = None
    ) -> TimelineEvent:
        """Add event to investigation timeline"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        event = TimelineEvent(
            timestamp=timestamp,
            event_type=event_type,
            description=description,
            source=source,
            details=details or {}
        )
        
        investigation.timeline.add_event(event)
        return event
    
    def add_hypothesis(self, investigation_id: str, hypothesis: str):
        """Add hypothesis to investigation"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        investigation.hypotheses.append(hypothesis)
    
    def add_finding(self, investigation_id: str, finding: str):
        """Add finding to investigation"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        investigation.findings.append(finding)
    
    def analyze_root_cause(self, investigation_id: str) -> Dict[str, Any]:
        """Perform root cause analysis"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        investigation.status = InvestigationStatus.ANALYSIS
        
        # Run RCA
        analysis = self.root_cause_analyzer.determine_root_cause(
            investigation.evidence,
            investigation.timeline
        )
        
        return analysis
    
    def assess_impact(
        self,
        investigation_id: str,
        **impact_data
    ) -> ImpactAssessment:
        """Assess incident impact"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        assessment = ImpactAssessment(**impact_data)
        investigation.impact_assessment = assessment
        
        return assessment
    
    def conclude_investigation(
        self,
        investigation_id: str,
        root_cause: str,
        contributing_factors: Optional[List[str]] = None
    ) -> Investigation:
        """Conclude investigation with findings"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        investigation.root_cause = root_cause
        if contributing_factors:
            investigation.contributing_factors = contributing_factors
        
        investigation.status = InvestigationStatus.COMPLETED
        investigation.completed_at = datetime.now()
        
        return investigation
    
    def generate_investigation_report(
        self,
        investigation_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive investigation report"""
        investigation = self.investigations.get(investigation_id)
        if not investigation:
            raise ValueError(f"Investigation {investigation_id} not found")
        
        duration = None
        if investigation.completed_at:
            duration = (investigation.completed_at - investigation.started_at).total_seconds() / 3600
        
        return {
            'investigation_id': investigation.investigation_id,
            'incident_id': investigation.incident_id,
            'title': investigation.title,
            'status': investigation.status.value,
            'lead_investigator': investigation.lead_investigator,
            'team_size': len(investigation.team_members),
            'duration_hours': duration,
            'evidence_collected': len(investigation.evidence),
            'evidence_by_type': self._summarize_evidence(investigation.evidence),
            'timeline_events': len(investigation.timeline.events),
            'hypotheses_tested': len(investigation.hypotheses),
            'findings': investigation.findings,
            'root_cause': investigation.root_cause,
            'contributing_factors': investigation.contributing_factors,
            'impact_assessment': self._format_impact(investigation.impact_assessment)
        }
    
    def _summarize_evidence(self, evidence: List[Evidence]) -> Dict[str, int]:
        """Summarize evidence by type"""
        summary = {}
        for e in evidence:
            t = e.evidence_type.value
            summary[t] = summary.get(t, 0) + 1
        return summary
    
    def _format_impact(
        self,
        assessment: Optional[ImpactAssessment]
    ) -> Optional[Dict[str, Any]]:
        """Format impact assessment for report"""
        if not assessment:
            return None
        
        return {
            'affected_users': assessment.affected_users,
            'affected_systems': assessment.affected_systems,
            'data_compromised': assessment.data_compromised,
            'service_disrupted': assessment.service_disrupted,
            'financial_impact': assessment.financial_impact,
            'reputational_impact': assessment.reputational_impact,
            'downtime_minutes': assessment.downtime_minutes,
            'failed_requests': assessment.failed_requests
        }

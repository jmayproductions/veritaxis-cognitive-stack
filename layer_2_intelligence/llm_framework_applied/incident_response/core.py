"""
Incident Response Core Module
=============================

Core incident response management following NIST SP 800-61 framework:
1. Preparation
2. Detection & Analysis
3. Containment, Eradication & Recovery
4. Post-Incident Activity
"""

from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field


class IncidentStatus(Enum):
    """Incident lifecycle status"""
    NEW = "new"
    DETECTED = "detected"
    INVESTIGATING = "investigating"
    CONTAINED = "contained"
    ERADICATING = "eradicating"
    RECOVERING = "recovering"
    RESOLVED = "resolved"
    CLOSED = "closed"


class IncidentSeverity(Enum):
    """Incident severity levels"""
    CRITICAL = "critical"  # System-wide impact, immediate action
    HIGH = "high"          # Major impact, urgent action
    MEDIUM = "medium"      # Moderate impact, scheduled action
    LOW = "low"            # Minor impact, routine handling
    INFO = "info"          # Informational only


class IncidentCategory(Enum):
    """Types of incidents"""
    SECURITY_BREACH = "security_breach"
    DATA_LEAK = "data_leak"
    SERVICE_DISRUPTION = "service_disruption"
    PERFORMANCE_DEGRADATION = "performance_degradation"
    MODEL_FAILURE = "model_failure"
    HALLUCINATION_OUTBREAK = "hallucination_outbreak"
    PROMPT_INJECTION = "prompt_injection"
    DATA_POISONING = "data_poisoning"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    COMPLIANCE_VIOLATION = "compliance_violation"
    SYSTEM_COMPROMISE = "system_compromise"
    OTHER = "other"


class IncidentPhase(Enum):
    """NIST incident response phases"""
    PREPARATION = "preparation"
    DETECTION_ANALYSIS = "detection_analysis"
    CONTAINMENT = "containment"
    ERADICATION = "eradication"
    RECOVERY = "recovery"
    POST_INCIDENT = "post_incident"


class ActionStatus(Enum):
    """Response action status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class ResponseAction:
    """Single response action"""
    action_id: str
    action_type: str
    description: str
    status: ActionStatus = ActionStatus.PENDING
    assigned_to: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@dataclass
class Incident:
    """Incident record"""
    incident_id: str
    category: IncidentCategory
    severity: IncidentSeverity
    title: str
    description: str
    status: IncidentStatus = IncidentStatus.NEW
    detected_at: datetime = field(default_factory=datetime.now)
    reported_by: Optional[str] = None
    assigned_to: Optional[str] = None
    
    # Affected resources
    affected_systems: List[str] = field(default_factory=list)
    affected_users: List[str] = field(default_factory=list)
    affected_data: List[str] = field(default_factory=list)
    
    # Response tracking
    current_phase: IncidentPhase = IncidentPhase.DETECTION_ANALYSIS
    actions: List[ResponseAction] = field(default_factory=list)
    
    # Timeline
    contained_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    
    # Analysis
    root_cause: Optional[str] = None
    impact_assessment: Optional[Dict[str, Any]] = None
    lessons_learned: List[str] = field(default_factory=list)
    
    # Metadata
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class IncidentResponseModule:
    """
    Core Incident Response Module
    
    Manages the complete incident response lifecycle:
    - Incident registration and tracking
    - Phase management (NIST framework)
    - Action orchestration
    - Metrics and reporting
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.incidents: Dict[str, Incident] = {}
        self.response_handlers: Dict[IncidentCategory, List[Callable]] = {}
        self.escalation_policies: Dict[IncidentSeverity, Dict[str, Any]] = {}
        self.playbooks: Dict[IncidentCategory, List[ResponseAction]] = {}
        
        # Statistics
        self.stats = {
            'total_incidents': 0,
            'by_category': {},
            'by_severity': {},
            'by_status': {},
            'mean_time_to_detect': 0.0,
            'mean_time_to_contain': 0.0,
            'mean_time_to_resolve': 0.0
        }
    
    def create_incident(
        self,
        category: IncidentCategory,
        severity: IncidentSeverity,
        title: str,
        description: str,
        **kwargs
    ) -> Incident:
        """Create and register a new incident"""
        incident_id = f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}-{len(self.incidents)}"
        
        incident = Incident(
            incident_id=incident_id,
            category=category,
            severity=severity,
            title=title,
            description=description,
            **kwargs
        )
        
        self.incidents[incident_id] = incident
        self._update_statistics(incident)
        
        # Auto-escalate if critical
        if severity == IncidentSeverity.CRITICAL:
            self._escalate_incident(incident)
        
        return incident
    
    def update_incident_status(
        self,
        incident_id: str,
        status: IncidentStatus,
        notes: Optional[str] = None
    ) -> Incident:
        """Update incident status with automatic phase tracking"""
        incident = self.incidents.get(incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found")
        
        old_status = incident.status
        incident.status = status
        
        # Update phase based on status
        phase_mapping = {
            IncidentStatus.DETECTED: IncidentPhase.DETECTION_ANALYSIS,
            IncidentStatus.INVESTIGATING: IncidentPhase.DETECTION_ANALYSIS,
            IncidentStatus.CONTAINED: IncidentPhase.CONTAINMENT,
            IncidentStatus.ERADICATING: IncidentPhase.ERADICATION,
            IncidentStatus.RECOVERING: IncidentPhase.RECOVERY,
            IncidentStatus.RESOLVED: IncidentPhase.POST_INCIDENT,
            IncidentStatus.CLOSED: IncidentPhase.POST_INCIDENT
        }
        
        if status in phase_mapping:
            incident.current_phase = phase_mapping[status]
        
        # Update timestamps
        if status == IncidentStatus.CONTAINED and not incident.contained_at:
            incident.contained_at = datetime.now()
        elif status == IncidentStatus.RESOLVED and not incident.resolved_at:
            incident.resolved_at = datetime.now()
        elif status == IncidentStatus.CLOSED and not incident.closed_at:
            incident.closed_at = datetime.now()
        
        self._update_statistics(incident)
        return incident
    
    def add_response_action(
        self,
        incident_id: str,
        action_type: str,
        description: str,
        assigned_to: Optional[str] = None
    ) -> ResponseAction:
        """Add a response action to an incident"""
        incident = self.incidents.get(incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found")
        
        action = ResponseAction(
            action_id=f"{incident_id}-ACT-{len(incident.actions)}",
            action_type=action_type,
            description=description,
            assigned_to=assigned_to
        )
        
        incident.actions.append(action)
        return action
    
    def execute_action(
        self,
        incident_id: str,
        action_id: str,
        executor: Callable[[ResponseAction], Dict[str, Any]]
    ) -> ResponseAction:
        """Execute a response action"""
        incident = self.incidents.get(incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found")
        
        action = next((a for a in incident.actions if a.action_id == action_id), None)
        if not action:
            raise ValueError(f"Action {action_id} not found")
        
        action.status = ActionStatus.IN_PROGRESS
        action.started_at = datetime.now()
        
        try:
            result = executor(action)
            action.result = result
            action.status = ActionStatus.COMPLETED
            action.completed_at = datetime.now()
        except Exception as e:
            action.error = str(e)
            action.status = ActionStatus.FAILED
            action.completed_at = datetime.now()
        
        return action
    
    def get_incident(self, incident_id: str) -> Optional[Incident]:
        """Retrieve incident by ID"""
        return self.incidents.get(incident_id)
    
    def list_incidents(
        self,
        category: Optional[IncidentCategory] = None,
        severity: Optional[IncidentSeverity] = None,
        status: Optional[IncidentStatus] = None
    ) -> List[Incident]:
        """List incidents with optional filtering"""
        incidents = list(self.incidents.values())
        
        if category:
            incidents = [i for i in incidents if i.category == category]
        if severity:
            incidents = [i for i in incidents if i.severity == severity]
        if status:
            incidents = [i for i in incidents if i.status == status]
        
        return sorted(incidents, key=lambda i: i.detected_at, reverse=True)
    
    def get_active_incidents(self) -> List[Incident]:
        """Get all active (unresolved) incidents"""
        active_statuses = {
            IncidentStatus.NEW,
            IncidentStatus.DETECTED,
            IncidentStatus.INVESTIGATING,
            IncidentStatus.CONTAINED,
            IncidentStatus.ERADICATING,
            IncidentStatus.RECOVERING
        }
        return [i for i in self.incidents.values() if i.status in active_statuses]
    
    def close_incident(
        self,
        incident_id: str,
        root_cause: str,
        lessons_learned: List[str]
    ) -> Incident:
        """Close an incident with post-incident analysis"""
        incident = self.incidents.get(incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found")
        
        incident.root_cause = root_cause
        incident.lessons_learned = lessons_learned
        incident.status = IncidentStatus.CLOSED
        incident.closed_at = datetime.now()
        incident.current_phase = IncidentPhase.POST_INCIDENT
        
        self._update_statistics(incident)
        return incident
    
    def register_response_handler(
        self,
        category: IncidentCategory,
        handler: Callable[[Incident], None]
    ):
        """Register automatic response handler for incident category"""
        if category not in self.response_handlers:
            self.response_handlers[category] = []
        self.response_handlers[category].append(handler)
    
    def set_escalation_policy(
        self,
        severity: IncidentSeverity,
        policy: Dict[str, Any]
    ):
        """Configure escalation policy for severity level"""
        self.escalation_policies[severity] = policy
    
    def _escalate_incident(self, incident: Incident):
        """Escalate incident based on severity"""
        policy = self.escalation_policies.get(incident.severity)
        if policy:
            # Notify escalation contacts
            contacts = policy.get('notify', [])
            timeout = policy.get('timeout_minutes', 60)
            
            incident.metadata['escalated'] = True
            incident.metadata['escalation_contacts'] = contacts
            incident.metadata['escalation_timeout'] = timeout
    
    def _update_statistics(self, incident: Incident):
        """Update incident statistics"""
        self.stats['total_incidents'] = len(self.incidents)
        
        # By category
        cat = incident.category.value
        self.stats['by_category'][cat] = self.stats['by_category'].get(cat, 0) + 1
        
        # By severity
        sev = incident.severity.value
        self.stats['by_severity'][sev] = self.stats['by_severity'].get(sev, 0) + 1
        
        # By status
        st = incident.status.value
        self.stats['by_status'][st] = self.stats['by_status'].get(st, 0) + 1
        
        # Calculate mean times
        self._calculate_mean_times()
    
    def _calculate_mean_times(self):
        """Calculate mean time metrics"""
        contained = [i for i in self.incidents.values() if i.contained_at]
        resolved = [i for i in self.incidents.values() if i.resolved_at]
        
        if contained:
            times = [(i.contained_at - i.detected_at).total_seconds() / 60 
                    for i in contained]
            self.stats['mean_time_to_contain'] = sum(times) / len(times)
        
        if resolved:
            times = [(i.resolved_at - i.detected_at).total_seconds() / 60 
                    for i in resolved]
            self.stats['mean_time_to_resolve'] = sum(times) / len(times)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get incident response statistics"""
        return self.stats.copy()
    
    def generate_incident_report(self, incident_id: str) -> Dict[str, Any]:
        """Generate comprehensive incident report"""
        incident = self.incidents.get(incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found")
        
        duration = None
        if incident.resolved_at:
            duration = (incident.resolved_at - incident.detected_at).total_seconds() / 60
        
        return {
            'incident_id': incident.incident_id,
            'title': incident.title,
            'category': incident.category.value,
            'severity': incident.severity.value,
            'status': incident.status.value,
            'detected_at': incident.detected_at.isoformat(),
            'resolved_at': incident.resolved_at.isoformat() if incident.resolved_at else None,
            'duration_minutes': duration,
            'affected_systems': incident.affected_systems,
            'affected_users': len(incident.affected_users),
            'total_actions': len(incident.actions),
            'completed_actions': sum(1 for a in incident.actions if a.status == ActionStatus.COMPLETED),
            'root_cause': incident.root_cause,
            'lessons_learned': incident.lessons_learned,
            'timeline': self._build_incident_timeline(incident)
        }
    
    def _build_incident_timeline(self, incident: Incident) -> List[Dict[str, Any]]:
        """Build incident timeline"""
        timeline = [
            {
                'timestamp': incident.detected_at.isoformat(),
                'event': 'Incident Detected',
                'details': incident.description
            }
        ]
        
        for action in incident.actions:
            if action.started_at:
                timeline.append({
                    'timestamp': action.started_at.isoformat(),
                    'event': f'Action Started: {action.action_type}',
                    'details': action.description
                })
            if action.completed_at:
                timeline.append({
                    'timestamp': action.completed_at.isoformat(),
                    'event': f'Action Completed: {action.action_type}',
                    'details': f"Status: {action.status.value}"
                })
        
        if incident.contained_at:
            timeline.append({
                'timestamp': incident.contained_at.isoformat(),
                'event': 'Incident Contained',
                'details': 'Threat contained'
            })
        
        if incident.resolved_at:
            timeline.append({
                'timestamp': incident.resolved_at.isoformat(),
                'event': 'Incident Resolved',
                'details': incident.root_cause or 'Resolved'
            })
        
        return sorted(timeline, key=lambda e: e['timestamp'])
    
    # Integration methods for other modules
    def integrate_with_forensic_evidence(self, evidence_module):
        """Integrate with Forensic Evidence module"""
        self.evidence_module = evidence_module
        return self
    
    def integrate_with_observability(self, observability_module):
        """Integrate with Observability module"""
        self.observability = observability_module
        return self
    
    def integrate_with_production_monitor(self, monitor_module):
        """Integrate with Production Monitor module"""
        self.monitor = monitor_module
        return self
    
    def integrate_with_guardrails(self, guardrails_module):
        """Integrate with Guardrails module"""
        self.guardrails = guardrails_module
        return self
    
    def integrate_with_forensic_validation(self, validation_module):
        """Integrate with Forensic Validation module"""
        self.validation = validation_module
        return self

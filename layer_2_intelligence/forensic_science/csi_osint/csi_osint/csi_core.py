"""
Core CSI Framework

Enhanced Crime Scene Investigation coordination and management system
integrating traditional CSI methodologies with modern OSINT capabilities.

Based on standard CSI practices and FBI forensic science protocols.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set, Tuple
from enum import Enum, auto
from datetime import datetime, timedelta
import uuid
import json


class CSI_Priority(Enum):
    """Crime scene investigation priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    ROUTINE = "routine"


class ResponseLevel(Enum):
    """CSI response level classifications"""
    FULL_TEAM = "full_team"
    SPECIALIST_UNIT = "specialist_unit"
    SENIOR_INVESTIGATOR = "senior_investigator"
    STANDARD_RESPONSE = "standard_response"
    MINIMAL_RESPONSE = "minimal_response"


class SpecialistType(Enum):
    """CSI specialist classifications"""
    CRIME_SCENE_ANALYST = "crime_scene_analyst"
    DIGITAL_FORENSICS = "digital_forensics"
    DNA_SPECIALIST = "dna_specialist"
    FINGERPRINT_EXAMINER = "fingerprint_examiner"
    BALLISTICS_EXPERT = "ballistics_expert"
    BLOOD_PATTERN_ANALYST = "blood_pattern_analyst"
    TRACE_EVIDENCE = "trace_evidence"
    PHOTOGRAPHY_SPECIALIST = "photography_specialist"
    DOCUMENTATION_SPECIALIST = "documentation_specialist"
    OSINT_ANALYST = "osint_analyst"


class CommandStructure(Enum):
    """Command structure hierarchy"""
    INCIDENT_COMMANDER = "incident_commander"
    CSI_SUPERVISOR = "csi_supervisor"
    LEAD_INVESTIGATOR = "lead_investigator"
    SPECIALIST_LEAD = "specialist_lead"
    FIELD_TECHNICIAN = "field_technician"


class CSI_Status(Enum):
    """CSI operation status tracking"""
    DISPATCHED = "dispatched"
    ON_SCENE = "on_scene"
    PROCESSING = "processing"
    EVIDENCE_COLLECTION = "evidence_collection"
    SCENE_CLEARED = "scene_cleared"
    ANALYSIS_PENDING = "analysis_pending"
    REPORT_PENDING = "report_pending"
    COMPLETED = "completed"


@dataclass
class CSI_Specialist:
    """Individual CSI specialist with capabilities and certifications"""
    specialist_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    badge_number: str = ""
    specialty_type: SpecialistType = SpecialistType.CRIME_SCENE_ANALYST
    certifications: List[str] = field(default_factory=list)
    experience_years: int = 0
    current_assignment: Optional[str] = None
    availability_status: str = "available"
    equipment_assigned: List[str] = field(default_factory=list)
    training_records: Dict[str, Any] = field(default_factory=dict)
    case_history: List[str] = field(default_factory=list)
    
    def assign_to_case(self, case_id: str, role: str) -> bool:
        """Assign specialist to specific case"""
        if self.availability_status == "available":
            self.current_assignment = case_id
            self.availability_status = "assigned"
            self.case_history.append(f"{case_id}:{role}:{datetime.now().isoformat()}")
            return True
        return False
    
    def complete_assignment(self) -> None:
        """Mark current assignment as complete"""
        self.current_assignment = None
        self.availability_status = "available"
    
    def add_certification(self, certification: str, date_earned: str) -> None:
        """Add new certification"""
        self.certifications.append(certification)
        self.training_records[certification] = {
            "date_earned": date_earned,
            "status": "active"
        }


@dataclass
class CSI_Team:
    """CSI team composition and coordination"""
    team_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    team_name: str = ""
    team_leader: str = ""
    specialists: List[CSI_Specialist] = field(default_factory=list)
    equipment_inventory: Dict[str, Any] = field(default_factory=dict)
    current_cases: Set[str] = field(default_factory=set)
    response_area: str = ""
    operational_status: str = "ready"
    
    def add_specialist(self, specialist: CSI_Specialist) -> None:
        """Add specialist to team"""
        self.specialists.append(specialist)
    
    def get_available_specialists(self) -> List[CSI_Specialist]:
        """Get list of available specialists"""
        return [s for s in self.specialists if s.availability_status == "available"]
    
    def assign_team_to_case(self, case_id: str) -> bool:
        """Assign team to case if available"""
        if self.operational_status == "ready":
            self.current_cases.add(case_id)
            self.operational_status = "deployed"
            return True
        return False
    
    def check_equipment_availability(self, required_equipment: List[str]) -> Dict[str, bool]:
        """Check availability of required equipment"""
        availability = {}
        for item in required_equipment:
            availability[item] = self.equipment_inventory.get(item, {}).get("available", False)
        return availability


@dataclass
class IncidentResponse:
    """Incident response coordination and tracking"""
    incident_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    incident_type: str = ""
    location: str = ""
    reported_time: datetime = field(default_factory=datetime.now)
    priority: CSI_Priority = CSI_Priority.MEDIUM
    response_level: ResponseLevel = ResponseLevel.STANDARD_RESPONSE
    assigned_team: Optional[str] = None
    status: CSI_Status = CSI_Status.DISPATCHED
    estimated_duration: Optional[timedelta] = None
    special_requirements: List[str] = field(default_factory=list)
    hazards_present: List[str] = field(default_factory=list)
    weather_conditions: str = ""
    
    def escalate_priority(self, new_priority: CSI_Priority, reason: str) -> None:
        """Escalate incident priority"""
        self.priority = new_priority
        # Log escalation reason
    
    def update_status(self, new_status: CSI_Status) -> None:
        """Update incident status"""
        self.status = new_status
    
    def add_special_requirement(self, requirement: str) -> None:
        """Add special requirement for response"""
        self.special_requirements.append(requirement)


@dataclass
class CrimeSceneProtocol:
    """Crime scene processing protocols and procedures"""
    protocol_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    protocol_name: str = ""
    crime_type: str = ""
    required_specialists: List[SpecialistType] = field(default_factory=list)
    processing_steps: List[Dict[str, Any]] = field(default_factory=list)
    evidence_priorities: List[str] = field(default_factory=list)
    safety_protocols: List[str] = field(default_factory=list)
    equipment_requirements: List[str] = field(default_factory=list)
    estimated_processing_time: Optional[timedelta] = None
    
    def add_processing_step(self, step_name: str, description: str, 
                          duration: timedelta, prerequisites: List[str] = None) -> None:
        """Add processing step to protocol"""
        step = {
            "name": step_name,
            "description": description,
            "duration": duration,
            "prerequisites": prerequisites or [],
            "completed": False
        }
        self.processing_steps.append(step)
    
    def get_next_step(self) -> Optional[Dict[str, Any]]:
        """Get next uncompleted processing step"""
        for step in self.processing_steps:
            if not step["completed"]:
                return step
        return None


@dataclass
class EvidenceCoordinator:
    """Evidence collection and coordination management"""
    coordinator_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_id: str = ""
    evidence_inventory: Dict[str, Any] = field(default_factory=dict)
    collection_priorities: List[str] = field(default_factory=list)
    processing_queue: List[str] = field(default_factory=list)
    chain_of_custody: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)
    quality_checkpoints: List[str] = field(default_factory=list)
    
    def register_evidence(self, evidence_id: str, evidence_type: str, 
                         location: str, collector: str) -> None:
        """Register new evidence item"""
        self.evidence_inventory[evidence_id] = {
            "type": evidence_type,
            "location": location,
            "collector": collector,
            "timestamp": datetime.now().isoformat(),
            "status": "collected"
        }
        
        # Initialize chain of custody
        self.chain_of_custody[evidence_id] = [{
            "action": "collected",
            "person": collector,
            "timestamp": datetime.now().isoformat(),
            "location": location
        }]
    
    def transfer_evidence(self, evidence_id: str, from_person: str, 
                         to_person: str, purpose: str) -> bool:
        """Transfer evidence custody"""
        if evidence_id in self.chain_of_custody:
            self.chain_of_custody[evidence_id].append({
                "action": "transferred",
                "from": from_person,
                "to": to_person,
                "purpose": purpose,
                "timestamp": datetime.now().isoformat()
            })
            return True
        return False
    
    def prioritize_evidence(self, evidence_id: str, priority_level: int) -> None:
        """Set evidence processing priority"""
        if evidence_id in self.evidence_inventory:
            self.evidence_inventory[evidence_id]["priority"] = priority_level
            # Resort processing queue based on priorities


@dataclass
class CSI_Commander:
    """Overall CSI operation command and control"""
    commander_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    rank: str = ""
    command_post_location: str = ""
    active_incidents: Dict[str, IncidentResponse] = field(default_factory=dict)
    available_teams: List[CSI_Team] = field(default_factory=list)
    resource_allocation: Dict[str, Any] = field(default_factory=dict)
    operational_metrics: Dict[str, Any] = field(default_factory=dict)
    
    def dispatch_team(self, incident_id: str, team_id: str) -> bool:
        """Dispatch CSI team to incident"""
        if incident_id in self.active_incidents:
            # Find available team
            for team in self.available_teams:
                if team.team_id == team_id and team.operational_status == "ready":
                    team.assign_team_to_case(incident_id)
                    self.active_incidents[incident_id].assigned_team = team_id
                    return True
        return False
    
    def assess_resource_needs(self, incident: IncidentResponse) -> Dict[str, Any]:
        """Assess resource requirements for incident"""
        requirements = {
            "specialists_needed": [],
            "equipment_needed": [],
            "estimated_duration": None,
            "special_considerations": []
        }
        
        # Analyze incident type and determine requirements
        # This would contain logic for different crime types
        
        return requirements
    
    def coordinate_multi_agency_response(self, incident_id: str, 
                                       agencies: List[str]) -> Dict[str, Any]:
        """Coordinate with other agencies"""
        coordination_plan = {
            "lead_agency": "CSI",
            "supporting_agencies": agencies,
            "communication_protocol": "primary",
            "resource_sharing": {},
            "jurisdiction_boundaries": {}
        }
        return coordination_plan
    
    def generate_operational_report(self) -> Dict[str, Any]:
        """Generate comprehensive operational status report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "active_incidents": len(self.active_incidents),
            "deployed_teams": len([t for t in self.available_teams if t.operational_status == "deployed"]),
            "available_teams": len([t for t in self.available_teams if t.operational_status == "ready"]),
            "resource_utilization": self.calculate_resource_utilization(),
            "performance_metrics": self.operational_metrics
        }
        return report
    
    def calculate_resource_utilization(self) -> Dict[str, float]:
        """Calculate current resource utilization percentages"""
        total_teams = len(self.available_teams)
        deployed_teams = len([t for t in self.available_teams if t.operational_status == "deployed"])
        
        utilization = {
            "team_utilization": (deployed_teams / total_teams * 100) if total_teams > 0 else 0,
            "specialist_utilization": 0,  # Calculate based on specialist assignments
            "equipment_utilization": 0   # Calculate based on equipment usage
        }
        
        return utilization


# Utility functions for CSI operations
def create_incident_response(incident_type: str, location: str, 
                           priority: CSI_Priority = CSI_Priority.MEDIUM) -> IncidentResponse:
    """Create new incident response"""
    return IncidentResponse(
        incident_type=incident_type,
        location=location,
        priority=priority,
        reported_time=datetime.now()
    )


def assign_optimal_team(commander: CSI_Commander, incident: IncidentResponse) -> Optional[str]:
    """Find and assign optimal team for incident"""
    available_teams = [t for t in commander.available_teams if t.operational_status == "ready"]
    
    if not available_teams:
        return None
    
    # Simple assignment logic - could be enhanced with AI optimization
    best_team = available_teams[0]
    
    # Assign team
    if commander.dispatch_team(incident.incident_id, best_team.team_id):
        return best_team.team_id
    
    return None


def calculate_response_time(incident: IncidentResponse, team: CSI_Team) -> timedelta:
    """Calculate estimated response time"""
    # Simplified calculation - would include traffic, distance, etc.
    base_time = timedelta(minutes=30)
    
    if incident.priority == CSI_Priority.CRITICAL:
        base_time = timedelta(minutes=15)
    elif incident.priority == CSI_Priority.HIGH:
        base_time = timedelta(minutes=20)
    
    return base_time


def validate_evidence_chain(coordinator: EvidenceCoordinator, evidence_id: str) -> bool:
    """Validate evidence chain of custody"""
    if evidence_id not in coordinator.chain_of_custody:
        return False
    
    chain = coordinator.chain_of_custody[evidence_id]
    
    # Check for gaps in chain
    for i in range(1, len(chain)):
        current_entry = chain[i]
        previous_entry = chain[i-1]
        
        # Validate timestamp sequence
        current_time = datetime.fromisoformat(current_entry["timestamp"])
        previous_time = datetime.fromisoformat(previous_entry["timestamp"])
        
        if current_time <= previous_time:
            return False
    
    return True
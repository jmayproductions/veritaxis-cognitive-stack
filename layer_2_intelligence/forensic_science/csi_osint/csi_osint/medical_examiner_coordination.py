"""
Medical Examiner Coordination Module
===================================

Module for coordinating with medical examiner offices, managing autopsy requests,
tracking medical-legal investigations, and facilitating communication between
death scene investigators and forensic pathologists.

Core Functions:
- Medical examiner case management
- Autopsy scheduling and coordination
- Forensic pathology consultation
- Toxicology request management
- Death certificate coordination
- Court testimony preparation
"""

import json
import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import uuid
import hashlib

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


class AutopsyType(Enum):
    """Types of autopsy examinations."""
    COMPLETE = "complete"
    LIMITED = "limited"
    EXTERNAL_ONLY = "external_only"
    TOXICOLOGY_ONLY = "toxicology_only"
    NEUROPATHOLOGY = "neuropathology"
    CARDIAC = "cardiac"
    MICROSCOPIC = "microscopic"


class AutopsyPriority(Enum):
    """Autopsy priority levels."""
    EMERGENCY = "emergency"
    URGENT = "urgent"
    ROUTINE = "routine"
    DEFERRED = "deferred"


class CaseJurisdiction(Enum):
    """Medical examiner case jurisdiction types."""
    NATURAL = "natural"
    ACCIDENTAL = "accidental"
    SUICIDE = "suicide"
    HOMICIDE = "homicide"
    UNDETERMINED = "undetermined"
    PENDING = "pending"


class ToxicologyAnalysis(Enum):
    """Types of toxicology analysis."""
    COMPREHENSIVE = "comprehensive"
    TARGETED_DRUGS = "targeted_drugs"
    ALCOHOL_ONLY = "alcohol_only"
    CARBON_MONOXIDE = "carbon_monoxide"
    HEAVY_METALS = "heavy_metals"
    PHARMACEUTICAL = "pharmaceutical"
    ILLICIT_DRUGS = "illicit_drugs"


@dataclass
class MedicalExaminerCase:
    """Medical examiner case information."""
    me_case_number: str
    death_scene_case_number: str
    deceased_name: str
    date_of_death: Optional[datetime] = None
    date_found: Optional[datetime] = None
    jurisdiction: CaseJurisdiction = CaseJurisdiction.PENDING
    autopsy_required: bool = True
    autopsy_type: AutopsyType = AutopsyType.COMPLETE
    priority: AutopsyPriority = AutopsyPriority.ROUTINE
    assigned_pathologist: str = ""
    requesting_agency: str = ""
    case_status: str = "received"
    preliminary_findings: str = ""
    final_findings: str = ""
    cause_of_death: str = "pending"
    manner_of_death: str = "pending"
    toxicology_requested: bool = False
    toxicology_type: List[ToxicologyAnalysis] = field(default_factory=list)
    special_studies: List[str] = field(default_factory=list)
    notification_requirements: List[str] = field(default_factory=list)


@dataclass
class AutopsyScheduling:
    """Autopsy scheduling information."""
    case_number: str
    scheduled_date: datetime
    scheduled_time: str
    pathologist: str
    estimated_duration: timedelta
    preparation_requirements: List[str]
    equipment_needed: List[str]
    photography_required: bool = True
    radiological_studies: List[str] = field(default_factory=list)
    witnesses_requested: List[str] = field(default_factory=list)
    special_procedures: List[str] = field(default_factory=list)
    family_notification: bool = False
    status: str = "scheduled"


@dataclass
class ToxicologyRequest:
    """Toxicology analysis request."""
    request_id: str
    case_number: str
    requesting_pathologist: str
    analysis_type: List[ToxicologyAnalysis]
    specimens_collected: List[Dict[str, Any]]
    priority: str = "routine"
    suspected_substances: List[str] = field(default_factory=list)
    clinical_history: str = ""
    scene_information: str = ""
    request_date: datetime = field(default_factory=datetime.now)
    expected_completion: Optional[datetime] = None
    status: str = "pending"
    results: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PathologyConsultation:
    """Pathology consultation request."""
    consultation_id: str
    case_number: str
    requesting_investigator: str
    consultation_type: str
    question_posed: str
    background_information: str
    materials_provided: List[str]
    consulting_pathologist: str = ""
    consultation_date: Optional[datetime] = None
    response: str = ""
    recommendations: List[str] = field(default_factory=list)
    status: str = "requested"


class MedicalExaminerCoordinator:
    """
    Central coordinator for medical examiner office interactions.
    """
    
    def __init__(self, office_name: str, primary_pathologist: str):
        self.office_name = office_name
        self.primary_pathologist = primary_pathologist
        self.logger = logging.getLogger(f'MECoordinator-{office_name}')
        self._setup_logging()
        
        # Case tracking
        self.active_cases: Dict[str, MedicalExaminerCase] = {}
        self.autopsy_schedule: Dict[str, AutopsyScheduling] = {}
        self.toxicology_requests: Dict[str, ToxicologyRequest] = {}
        self.consultations: Dict[str, PathologyConsultation] = {}
        
        # Office configuration
        self.autopsy_capacity: Dict[str, int] = {}  # daily capacity by pathologist
        self.equipment_inventory: List[str] = []
        self.standard_procedures: Dict[str, List[str]] = {}
        self.notification_protocols: Dict[str, List[str]] = {}
        
        # Performance tracking
        self.case_statistics: Dict[str, Any] = {}
        self.turnaround_times: Dict[str, List[float]] = {}
        
        self._initialize_standard_procedures()
    
    def _setup_logging(self):
        """Configure logging for ME coordinator."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_standard_procedures(self):
        """Initialize standard autopsy procedures."""
        self.standard_procedures = {
            'complete_autopsy': [
                'external_examination',
                'internal_examination',
                'organ_weights',
                'tissue_collection',
                'photography',
                'toxicology_specimens',
                'microscopic_examination'
            ],
            'limited_autopsy': [
                'external_examination',
                'targeted_internal_examination',
                'photography',
                'limited_tissue_collection'
            ],
            'external_only': [
                'external_examination',
                'photography',
                'external_injury_documentation',
                'identification_procedures'
            ]
        }
        
        self.notification_protocols = {
            'homicide': ['law_enforcement', 'district_attorney', 'next_of_kin'],
            'suicide': ['law_enforcement', 'next_of_kin', 'mental_health_services'],
            'accidental': ['law_enforcement', 'next_of_kin', 'safety_agencies'],
            'natural': ['attending_physician', 'next_of_kin'],
            'undetermined': ['law_enforcement', 'next_of_kin']
        }
    
    def submit_case(self, case_info: MedicalExaminerCase) -> bool:
        """Submit a new case to the medical examiner office."""
        try:
            # Generate ME case number if not provided
            if not case_info.me_case_number:
                case_info.me_case_number = self._generate_me_case_number()
            
            # Validate case information
            if not self._validate_case_submission(case_info):
                return False
            
            # Store case
            self.active_cases[case_info.me_case_number] = case_info
            
            # Determine autopsy requirements
            self._assess_autopsy_requirements(case_info)
            
            # Schedule autopsy if required
            if case_info.autopsy_required:
                self._schedule_autopsy(case_info)
            
            # Make required notifications
            self._make_case_notifications(case_info)
            
            self.logger.info(f"Case {case_info.me_case_number} submitted successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to submit case: {e}")
            return False
    
    def _generate_me_case_number(self) -> str:
        """Generate unique ME case number."""
        year = datetime.now().year
        case_count = len([c for c in self.active_cases.keys() if str(year) in c]) + 1
        return f"ME-{year}-{case_count:04d}"
    
    def _validate_case_submission(self, case_info: MedicalExaminerCase) -> bool:
        """Validate case submission requirements."""
        required_fields = ['deceased_name', 'death_scene_case_number', 'requesting_agency']
        
        for field in required_fields:
            if not getattr(case_info, field, None):
                self.logger.error(f"Missing required field: {field}")
                return False
        
        return True
    
    def _assess_autopsy_requirements(self, case_info: MedicalExaminerCase):
        """Assess whether autopsy is required based on case circumstances."""
        # Default autopsy requirements by jurisdiction
        autopsy_required_map = {
            CaseJurisdiction.HOMICIDE: True,
            CaseJurisdiction.SUICIDE: True,
            CaseJurisdiction.ACCIDENTAL: True,
            CaseJurisdiction.UNDETERMINED: True,
            CaseJurisdiction.NATURAL: False,  # May be required based on circumstances
            CaseJurisdiction.PENDING: True   # Default to required until determined
        }
        
        case_info.autopsy_required = autopsy_required_map.get(
            case_info.jurisdiction, True
        )
        
        # Set priority based on case type
        priority_map = {
            CaseJurisdiction.HOMICIDE: AutopsyPriority.URGENT,
            CaseJurisdiction.SUICIDE: AutopsyPriority.ROUTINE,
            CaseJurisdiction.ACCIDENTAL: AutopsyPriority.ROUTINE,
            CaseJurisdiction.UNDETERMINED: AutopsyPriority.URGENT,
            CaseJurisdiction.NATURAL: AutopsyPriority.ROUTINE
        }
        
        case_info.priority = priority_map.get(
            case_info.jurisdiction, AutopsyPriority.ROUTINE
        )
    
    def _schedule_autopsy(self, case_info: MedicalExaminerCase) -> bool:
        """Schedule autopsy examination."""
        try:
            # Determine scheduling priority
            days_offset = {
                AutopsyPriority.EMERGENCY: 0,
                AutopsyPriority.URGENT: 1,
                AutopsyPriority.ROUTINE: 3,
                AutopsyPriority.DEFERRED: 7
            }.get(case_info.priority, 3)
            
            scheduled_date = datetime.now() + timedelta(days=days_offset)
            
            # Find available pathologist
            pathologist = self._find_available_pathologist(scheduled_date)
            if not pathologist:
                pathologist = self.primary_pathologist
            
            # Create scheduling entry
            scheduling = AutopsyScheduling(
                case_number=case_info.me_case_number,
                scheduled_date=scheduled_date,
                scheduled_time="09:00",
                pathologist=pathologist,
                estimated_duration=self._estimate_autopsy_duration(case_info.autopsy_type),
                preparation_requirements=self._get_preparation_requirements(case_info),
                equipment_needed=self._get_equipment_requirements(case_info),
                photography_required=True,
                radiological_studies=self._get_radiological_requirements(case_info)
            )
            
            self.autopsy_schedule[case_info.me_case_number] = scheduling
            case_info.assigned_pathologist = pathologist
            
            self.logger.info(f"Autopsy scheduled for case {case_info.me_case_number} on {scheduled_date}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to schedule autopsy: {e}")
            return False
    
    def _find_available_pathologist(self, target_date: datetime) -> str:
        """Find available pathologist for target date."""
        # Simplified scheduling - would integrate with actual calendar system
        available_pathologists = [self.primary_pathologist, "Dr. Secondary", "Dr. Backup"]
        
        # Check existing schedule
        date_str = target_date.strftime('%Y-%m-%d')
        scheduled_cases = [
            s for s in self.autopsy_schedule.values() 
            if s.scheduled_date.strftime('%Y-%m-%d') == date_str
        ]
        
        pathologist_workload = {}
        for case in scheduled_cases:
            pathologist_workload[case.pathologist] = pathologist_workload.get(case.pathologist, 0) + 1
        
        # Return least loaded pathologist
        return min(available_pathologists, key=lambda p: pathologist_workload.get(p, 0))
    
    def _estimate_autopsy_duration(self, autopsy_type: AutopsyType) -> timedelta:
        """Estimate autopsy duration based on type."""
        duration_map = {
            AutopsyType.COMPLETE: timedelta(hours=4),
            AutopsyType.LIMITED: timedelta(hours=2),
            AutopsyType.EXTERNAL_ONLY: timedelta(hours=1),
            AutopsyType.TOXICOLOGY_ONLY: timedelta(minutes=30),
            AutopsyType.NEUROPATHOLOGY: timedelta(hours=6),
            AutopsyType.CARDIAC: timedelta(hours=3),
            AutopsyType.MICROSCOPIC: timedelta(hours=2)
        }
        
        return duration_map.get(autopsy_type, timedelta(hours=3))
    
    def _get_preparation_requirements(self, case_info: MedicalExaminerCase) -> List[str]:
        """Get autopsy preparation requirements."""
        requirements = ['body_identification', 'evidence_inventory', 'photography_setup']
        
        if case_info.jurisdiction == CaseJurisdiction.HOMICIDE:
            requirements.extend(['law_enforcement_notification', 'evidence_chain_custody'])
        
        if case_info.toxicology_requested:
            requirements.append('toxicology_specimens_setup')
        
        return requirements
    
    def _get_equipment_requirements(self, case_info: MedicalExaminerCase) -> List[str]:
        """Get equipment requirements for autopsy."""
        basic_equipment = ['autopsy_table', 'scales', 'photography_equipment', 'basic_instruments']
        
        if case_info.autopsy_type == AutopsyType.NEUROPATHOLOGY:
            basic_equipment.extend(['brain_cutting_board', 'vibratome', 'microscopy_equipment'])
        
        if case_info.jurisdiction == CaseJurisdiction.HOMICIDE:
            basic_equipment.extend(['trace_evidence_collection', 'alternative_light_source'])
        
        return basic_equipment
    
    def _get_radiological_requirements(self, case_info: MedicalExaminerCase) -> List[str]:
        """Get radiological study requirements."""
        studies = []
        
        if case_info.jurisdiction in [CaseJurisdiction.HOMICIDE, CaseJurisdiction.ACCIDENTAL]:
            studies.append('full_body_xray')
        
        if case_info.autopsy_type == AutopsyType.COMPLETE:
            studies.append('chest_xray')
        
        return studies
    
    def _make_case_notifications(self, case_info: MedicalExaminerCase):
        """Make required case notifications."""
        try:
            jurisdiction_key = case_info.jurisdiction.value
            required_notifications = self.notification_protocols.get(jurisdiction_key, [])
            
            for notification_type in required_notifications:
                case_info.notification_requirements.append(notification_type)
            
            self.logger.info(f"Notifications required for case {case_info.me_case_number}: {required_notifications}")
            
        except Exception as e:
            self.logger.error(f"Failed to determine notifications: {e}")
    
    def request_toxicology(self, request: ToxicologyRequest) -> bool:
        """Submit toxicology analysis request."""
        try:
            # Generate request ID if not provided
            if not request.request_id:
                request.request_id = f"TOX-{datetime.now().strftime('%Y%m%d')}-{len(self.toxicology_requests)+1:03d}"
            
            # Validate specimens
            if not request.specimens_collected:
                self.logger.error("No specimens provided for toxicology analysis")
                return False
            
            # Set expected completion time
            completion_days = {
                'emergency': 1,
                'urgent': 3,
                'routine': 14,
                'comprehensive': 21
            }.get(request.priority, 14)
            
            request.expected_completion = datetime.now() + timedelta(days=completion_days)
            
            # Store request
            self.toxicology_requests[request.request_id] = request
            
            # Update case record
            if request.case_number in self.active_cases:
                case = self.active_cases[request.case_number]
                case.toxicology_requested = True
                case.toxicology_type = request.analysis_type
            
            self.logger.info(f"Toxicology request {request.request_id} submitted")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to submit toxicology request: {e}")
            return False
    
    def request_pathology_consultation(self, consultation: PathologyConsultation) -> bool:
        """Request pathology consultation."""
        try:
            # Generate consultation ID if not provided
            if not consultation.consultation_id:
                consultation.consultation_id = f"CONSULT-{datetime.now().strftime('%Y%m%d')}-{len(self.consultations)+1:03d}"
            
            # Assign consulting pathologist
            if not consultation.consulting_pathologist:
                consultation.consulting_pathologist = self.primary_pathologist
            
            # Store consultation
            self.consultations[consultation.consultation_id] = consultation
            
            self.logger.info(f"Pathology consultation {consultation.consultation_id} requested")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to request consultation: {e}")
            return False
    
    def update_case_status(self, case_number: str, status: str, findings: str = "") -> bool:
        """Update case status and findings."""
        try:
            if case_number not in self.active_cases:
                self.logger.error(f"Case {case_number} not found")
                return False
            
            case = self.active_cases[case_number]
            case.case_status = status
            
            if findings:
                if status == "preliminary":
                    case.preliminary_findings = findings
                elif status == "final":
                    case.final_findings = findings
            
            self.logger.info(f"Case {case_number} status updated to {status}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update case status: {e}")
            return False
    
    def complete_autopsy(self, case_number: str, findings: Dict[str, Any]) -> bool:
        """Complete autopsy examination with findings."""
        try:
            if case_number not in self.active_cases:
                self.logger.error(f"Case {case_number} not found")
                return False
            
            case = self.active_cases[case_number]
            
            # Update case findings
            case.cause_of_death = findings.get('cause_of_death', 'undetermined')
            case.manner_of_death = findings.get('manner_of_death', 'undetermined')
            case.final_findings = findings.get('summary', '')
            case.case_status = 'autopsy_complete'
            
            # Update scheduling
            if case_number in self.autopsy_schedule:
                self.autopsy_schedule[case_number].status = 'completed'
            
            self.logger.info(f"Autopsy completed for case {case_number}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to complete autopsy: {e}")
            return False
    
    def get_case_status(self, case_number: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive case status."""
        try:
            if case_number not in self.active_cases:
                return None
            
            case = self.active_cases[case_number]
            
            status_info = {
                'case_information': case.__dict__,
                'autopsy_schedule': None,
                'toxicology_requests': [],
                'consultations': [],
                'case_timeline': []
            }
            
            # Add autopsy scheduling info
            if case_number in self.autopsy_schedule:
                status_info['autopsy_schedule'] = self.autopsy_schedule[case_number].__dict__
            
            # Add toxicology requests
            tox_requests = [req for req in self.toxicology_requests.values() if req.case_number == case_number]
            status_info['toxicology_requests'] = [req.__dict__ for req in tox_requests]
            
            # Add consultations
            consultations = [consult for consult in self.consultations.values() if consult.case_number == case_number]
            status_info['consultations'] = [consult.__dict__ for consult in consultations]
            
            return status_info
            
        except Exception as e:
            self.logger.error(f"Failed to get case status: {e}")
            return None
    
    def generate_autopsy_report(self, case_number: str) -> str:
        """Generate standardized autopsy report."""
        try:
            if case_number not in self.active_cases:
                return "Case not found"
            
            case = self.active_cases[case_number]
            
            report = f"""
AUTOPSY REPORT
Medical Examiner Office: {self.office_name}

CASE INFORMATION:
ME Case Number: {case.me_case_number}
Death Scene Case Number: {case.death_scene_case_number}
Deceased: {case.deceased_name}
Date of Death: {case.date_of_death or 'Unknown'}
Date Found: {case.date_found or 'Unknown'}

JURISDICTION: {case.jurisdiction.value.upper()}
AUTOPSY TYPE: {case.autopsy_type.value.upper()}
PATHOLOGIST: {case.assigned_pathologist}

CAUSE OF DEATH: {case.cause_of_death.upper()}
MANNER OF DEATH: {case.manner_of_death.upper()}

PRELIMINARY FINDINGS:
{case.preliminary_findings or 'None documented'}

FINAL AUTOPSY FINDINGS:
{case.final_findings or 'Pending completion'}

TOXICOLOGY:
{'Requested' if case.toxicology_requested else 'Not requested'}
{f"Analysis types: {', '.join([t.value for t in case.toxicology_type])}" if case.toxicology_type else ''}

SPECIAL STUDIES:
{', '.join(case.special_studies) if case.special_studies else 'None'}

CASE STATUS: {case.case_status.upper()}

Report generated on {datetime.now().strftime('%Y-%m-%d at %H:%M:%S')}
Reporting Pathologist: {case.assigned_pathologist}
            """
            
            return report.strip()
            
        except Exception as e:
            self.logger.error(f"Failed to generate autopsy report: {e}")
            return f"Error generating report: {e}"
    
    def get_office_statistics(self) -> Dict[str, Any]:
        """Get medical examiner office performance statistics."""
        try:
            total_cases = len(self.active_cases)
            completed_cases = len([c for c in self.active_cases.values() if 'complete' in c.case_status])
            
            # Case distribution by jurisdiction
            jurisdiction_counts = {}
            for case in self.active_cases.values():
                jurisdiction_counts[case.jurisdiction.value] = jurisdiction_counts.get(case.jurisdiction.value, 0) + 1
            
            # Autopsy scheduling stats
            scheduled_autopsies = len(self.autopsy_schedule)
            completed_autopsies = len([s for s in self.autopsy_schedule.values() if s.status == 'completed'])
            
            # Toxicology stats
            tox_requests = len(self.toxicology_requests)
            completed_tox = len([t for t in self.toxicology_requests.values() if t.status == 'completed'])
            
            return {
                'office_name': self.office_name,
                'primary_pathologist': self.primary_pathologist,
                'total_cases': total_cases,
                'completed_cases': completed_cases,
                'completion_rate': (completed_cases / total_cases * 100) if total_cases > 0 else 0,
                'jurisdiction_distribution': jurisdiction_counts,
                'autopsy_statistics': {
                    'scheduled': scheduled_autopsies,
                    'completed': completed_autopsies,
                    'completion_rate': (completed_autopsies / scheduled_autopsies * 100) if scheduled_autopsies > 0 else 0
                },
                'toxicology_statistics': {
                    'requested': tox_requests,
                    'completed': completed_tox,
                    'completion_rate': (completed_tox / tox_requests * 100) if tox_requests > 0 else 0
                },
                'active_consultations': len(self.consultations)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to generate statistics: {e}")
            return {}


# Example usage and demonstration

def demo_medical_examiner_coordination():
    """Demonstrate medical examiner coordination capabilities."""
    print("=== Medical Examiner Coordination Module Demo ===\n")
    
    # Create ME coordinator
    coordinator = MedicalExaminerCoordinator("City Medical Examiner Office", "Dr. Sarah Johnson")
    
    print(f"Office: {coordinator.office_name}")
    print(f"Primary Pathologist: {coordinator.primary_pathologist}")
    
    # Demo 1: Case Submission
    print("\n1. Case Submission")
    
    me_case = MedicalExaminerCase(
        me_case_number="",  # Will be auto-generated
        death_scene_case_number="DSI-2024-001",
        deceased_name="John Doe",
        date_of_death=datetime.now() - timedelta(hours=8),
        date_found=datetime.now() - timedelta(hours=2),
        jurisdiction=CaseJurisdiction.HOMICIDE,
        autopsy_type=AutopsyType.COMPLETE,
        requesting_agency="Metro Police Department"
    )
    
    success = coordinator.submit_case(me_case)
    print(f"✓ Case submitted: {success}")
    print(f"  ME Case Number: {me_case.me_case_number}")
    print(f"  Jurisdiction: {me_case.jurisdiction.value}")
    print(f"  Autopsy Required: {me_case.autopsy_required}")
    print(f"  Priority: {me_case.priority.value}")
    
    # Demo 2: Autopsy Scheduling
    print("\n2. Autopsy Scheduling")
    
    if me_case.me_case_number in coordinator.autopsy_schedule:
        schedule = coordinator.autopsy_schedule[me_case.me_case_number]
        print(f"✓ Autopsy scheduled")
        print(f"  Date: {schedule.scheduled_date.strftime('%Y-%m-%d')}")
        print(f"  Time: {schedule.scheduled_time}")
        print(f"  Pathologist: {schedule.pathologist}")
        print(f"  Duration: {schedule.estimated_duration}")
        print(f"  Equipment needed: {len(schedule.equipment_needed)} items")
    
    # Demo 3: Toxicology Request
    print("\n3. Toxicology Request")
    
    tox_request = ToxicologyRequest(
        request_id="",
        case_number=me_case.me_case_number,
        requesting_pathologist="Dr. Sarah Johnson",
        analysis_type=[ToxicologyAnalysis.COMPREHENSIVE, ToxicologyAnalysis.ILLICIT_DRUGS],
        specimens_collected=[
            {'type': 'blood', 'volume': '10ml', 'collection_site': 'heart'},
            {'type': 'urine', 'volume': '50ml', 'collection_site': 'bladder'},
            {'type': 'liver_tissue', 'weight': '25g', 'collection_site': 'right_lobe'}
        ],
        priority="urgent",
        suspected_substances=["cocaine", "alcohol"],
        clinical_history="History of substance abuse",
        scene_information="Drug paraphernalia found at scene"
    )
    
    tox_success = coordinator.request_toxicology(tox_request)
    print(f"✓ Toxicology requested: {tox_success}")
    print(f"  Request ID: {tox_request.request_id}")
    print(f"  Analysis types: {len(tox_request.analysis_type)}")
    print(f"  Specimens: {len(tox_request.specimens_collected)}")
    print(f"  Expected completion: {tox_request.expected_completion}")
    
    # Demo 4: Pathology Consultation
    print("\n4. Pathology Consultation")
    
    consultation = PathologyConsultation(
        consultation_id="",
        case_number=me_case.me_case_number,
        requesting_investigator="Detective Smith",
        consultation_type="injury_pattern_analysis",
        question_posed="Are the injury patterns consistent with the suspected weapon?",
        background_information="Multiple stab wounds found on victim",
        materials_provided=["crime_scene_photos", "weapon_photos", "preliminary_examination_notes"]
    )
    
    consult_success = coordinator.request_pathology_consultation(consultation)
    print(f"✓ Consultation requested: {consult_success}")
    print(f"  Consultation ID: {consultation.consultation_id}")
    print(f"  Type: {consultation.consultation_type}")
    print(f"  Question: {consultation.question_posed}")
    print(f"  Materials: {len(consultation.materials_provided)} items")
    
    # Demo 5: Case Status Updates
    print("\n5. Case Status Updates")
    
    # Update to preliminary findings
    prelim_success = coordinator.update_case_status(
        me_case.me_case_number,
        "preliminary",
        "Multiple sharp force injuries to chest and abdomen. Cause of death: multiple stab wounds. Manner: homicide."
    )
    print(f"✓ Preliminary findings updated: {prelim_success}")
    
    # Complete autopsy
    autopsy_findings = {
        'cause_of_death': 'multiple sharp force injuries',
        'manner_of_death': 'homicide',
        'summary': 'Complete autopsy revealed 7 stab wounds to chest and abdomen. Primary cause of death was penetrating injury to heart with hemopericardium.'
    }
    
    complete_success = coordinator.complete_autopsy(me_case.me_case_number, autopsy_findings)
    print(f"✓ Autopsy completed: {complete_success}")
    
    # Demo 6: Case Status Inquiry
    print("\n6. Case Status Inquiry")
    
    case_status = coordinator.get_case_status(me_case.me_case_number)
    if case_status:
        print(f"✓ Case status retrieved")
        print(f"  Current status: {case_status['case_information']['case_status']}")
        print(f"  Cause of death: {case_status['case_information']['cause_of_death']}")
        print(f"  Manner of death: {case_status['case_information']['manner_of_death']}")
        print(f"  Toxicology requests: {len(case_status['toxicology_requests'])}")
        print(f"  Consultations: {len(case_status['consultations'])}")
    
    # Demo 7: Report Generation
    print("\n7. Report Generation")
    
    autopsy_report = coordinator.generate_autopsy_report(me_case.me_case_number)
    print(f"✓ Autopsy report generated ({len(autopsy_report)} characters)")
    
    # Show excerpt
    report_lines = autopsy_report.split('\n')[:15]
    print("  Report excerpt:")
    for line in report_lines:
        print(f"    {line}")
    print("    [... report continues ...]")
    
    # Demo 8: Office Statistics
    print("\n8. Office Statistics")
    
    stats = coordinator.get_office_statistics()
    print(f"✓ Statistics generated")
    print(f"  Total cases: {stats['total_cases']}")
    print(f"  Completed cases: {stats['completed_cases']}")
    print(f"  Completion rate: {stats['completion_rate']:.1f}%")
    print(f"  Autopsy completion rate: {stats['autopsy_statistics']['completion_rate']:.1f}%")
    print(f"  Toxicology completion rate: {stats['toxicology_statistics']['completion_rate']:.1f}%")
    
    print("\n✓ Medical examiner coordination demo completed successfully")
    print("\nCoordination module provides:")
    print("  • Seamless case submission and tracking")
    print("  • Automated autopsy scheduling")
    print("  • Toxicology request management")
    print("  • Pathology consultation coordination")
    print("  • Comprehensive status tracking")
    print("  • Standardized report generation")
    print("  • Performance analytics and statistics")


if __name__ == "__main__":
    demo_medical_examiner_coordination()
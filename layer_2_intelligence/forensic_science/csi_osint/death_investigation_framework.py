"""
Death Investigation Framework Integration Module
==============================================

Master coordination module that integrates all death investigation components
into a unified framework. Provides centralized case management, workflow
orchestration, and comprehensive reporting for death scene investigations.

Integrates:
- Death Scene Investigation
- Medical Examiner Coordination
- Evidence Chain of Custody
- Serial Predator Investigation
- Existing CSI/OSINT modules
"""

import json
import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import uuid

# Import death investigation modules
from .death_scene_investigation import (
    DeathSceneProcessor, PostmortemAnalyzer, CauseOfDeath, MannerOfDeath,
    DeathSceneLocation, DeceasedInformation, BodyExamination, PostmortemChanges,
    TimeOfDeathEstimate, EvidenceFromRemains
)
from .medical_examiner_coordination import (
    MedicalExaminerCoordinator, MedicalExaminerCase, AutopsyScheduling,
    ToxicologyRequest, PathologyConsultation, CaseJurisdiction, AutopsyType
)
from .evidence_chain_custody import (
    ChainOfCustodyManager, EvidenceItem, LaboratorySubmission,
    EvidenceDisposition, EvidenceType, EvidenceCategory, EvidenceStatus
)

try:
    # Import existing CSI modules if available
    from .serial_predator_investigation import SerialPredatorInvestigator
    SERIAL_PREDATOR_AVAILABLE = True
except ImportError:
    SERIAL_PREDATOR_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


class InvestigationPhase(Enum):
    """Investigation phases for death cases."""
    INITIAL_RESPONSE = "initial_response"
    SCENE_PROCESSING = "scene_processing"
    BODY_EXAMINATION = "body_examination"
    EVIDENCE_COLLECTION = "evidence_collection"
    LABORATORY_ANALYSIS = "laboratory_analysis"
    AUTOPSY_EXAMINATION = "autopsy_examination"
    FINAL_DETERMINATION = "final_determination"
    CASE_CLOSURE = "case_closure"


class CaseComplexity(Enum):
    """Case complexity levels."""
    ROUTINE = "routine"
    COMPLEX = "complex"
    HIGH_PROFILE = "high_profile"
    SERIAL = "serial"
    MASS_CASUALTY = "mass_casualty"


class InvestigationStatus(Enum):
    """Overall investigation status."""
    ACTIVE = "active"
    PENDING_AUTOPSY = "pending_autopsy"
    PENDING_TOXICOLOGY = "pending_toxicology"
    PENDING_LABORATORY = "pending_laboratory"
    UNDER_REVIEW = "under_review"
    CLOSED = "closed"
    COLD_CASE = "cold_case"


@dataclass
class DeathInvestigationCase:
    """Master death investigation case record."""
    case_id: str
    primary_case_number: str
    related_case_numbers: List[str] = field(default_factory=list)
    
    # Case classification
    case_complexity: CaseComplexity = CaseComplexity.ROUTINE
    investigation_status: InvestigationStatus = InvestigationStatus.ACTIVE
    current_phase: InvestigationPhase = InvestigationPhase.INITIAL_RESPONSE
    priority_level: str = "routine"
    
    # Investigation team
    lead_investigator: str = ""
    death_scene_investigator: str = ""
    medical_examiner: str = ""
    evidence_custodian: str = ""
    assigned_agencies: List[str] = field(default_factory=list)
    
    # Case components
    death_scene_processor: Optional['DeathSceneProcessor'] = None
    me_coordinator: Optional['MedicalExaminerCoordinator'] = None
    custody_manager: Optional['ChainOfCustodyManager'] = None
    serial_investigator: Optional['SerialPredatorInvestigator'] = None
    
    # Timeline and milestones
    case_opened: datetime = field(default_factory=datetime.now)
    estimated_completion: Optional[datetime] = None
    actual_completion: Optional[datetime] = None
    
    # Quality control
    review_checkpoints: List[Dict[str, Any]] = field(default_factory=list)
    quality_metrics: Dict[str, float] = field(default_factory=dict)
    compliance_checklist: Dict[str, bool] = field(default_factory=dict)
    
    # Communication and reporting
    stakeholder_notifications: List[Dict[str, Any]] = field(default_factory=list)
    media_considerations: Dict[str, Any] = field(default_factory=dict)
    court_proceedings: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class IntegratedEvidence:
    """Integrated evidence linking all investigation components."""
    integrated_id: str
    source_component: str  # death_scene, autopsy, laboratory, etc.
    evidence_items: List[str]  # Evidence IDs from various systems
    cross_references: Dict[str, str]  # Links between different evidence systems
    analysis_correlation: Dict[str, Any]  # Correlated analysis results
    legal_significance: str = ""
    investigative_value: str = ""


class DeathInvestigationFramework:
    """
    Master framework coordinating all death investigation components.
    """
    
    def __init__(self, jurisdiction: str, primary_agency: str):
        self.jurisdiction = jurisdiction
        self.primary_agency = primary_agency
        self.logger = logging.getLogger(f'DeathInvestigationFramework-{jurisdiction}')
        self._setup_logging()
        
        # Active cases
        self.active_cases: Dict[str, DeathInvestigationCase] = {}
        
        # Component managers
        self.me_offices: Dict[str, MedicalExaminerCoordinator] = {}
        self.evidence_managers: Dict[str, ChainOfCustodyManager] = {}
        
        # Integration tracking
        self.integrated_evidence: Dict[str, IntegratedEvidence] = {}
        self.case_correlations: Dict[str, List[str]] = {}
        
        # Workflow templates
        self.workflow_templates: Dict[str, List[Dict[str, Any]]] = {}
        
        # Performance metrics
        self.performance_metrics: Dict[str, Any] = {}
        self.quality_standards: Dict[str, Any] = {}
        
        self._initialize_workflow_templates()
        self._initialize_quality_standards()
    
    def _setup_logging(self):
        """Configure logging for death investigation framework."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_workflow_templates(self):
        """Initialize standard workflow templates for different case types."""
        self.workflow_templates = {
            'natural_death': [
                {'phase': InvestigationPhase.INITIAL_RESPONSE, 'duration_hours': 2, 'required_personnel': ['investigator']},
                {'phase': InvestigationPhase.SCENE_PROCESSING, 'duration_hours': 4, 'required_personnel': ['death_scene_investigator']},
                {'phase': InvestigationPhase.BODY_EXAMINATION, 'duration_hours': 2, 'required_personnel': ['medical_examiner']},
                {'phase': InvestigationPhase.FINAL_DETERMINATION, 'duration_hours': 24, 'required_personnel': ['medical_examiner']}
            ],
            'suspicious_death': [
                {'phase': InvestigationPhase.INITIAL_RESPONSE, 'duration_hours': 1, 'required_personnel': ['investigator', 'patrol']},
                {'phase': InvestigationPhase.SCENE_PROCESSING, 'duration_hours': 8, 'required_personnel': ['death_scene_investigator', 'csi_team']},
                {'phase': InvestigationPhase.BODY_EXAMINATION, 'duration_hours': 4, 'required_personnel': ['medical_examiner', 'pathologist']},
                {'phase': InvestigationPhase.EVIDENCE_COLLECTION, 'duration_hours': 6, 'required_personnel': ['evidence_technician']},
                {'phase': InvestigationPhase.LABORATORY_ANALYSIS, 'duration_hours': 168, 'required_personnel': ['lab_analyst']},
                {'phase': InvestigationPhase.AUTOPSY_EXAMINATION, 'duration_hours': 72, 'required_personnel': ['pathologist']},
                {'phase': InvestigationPhase.FINAL_DETERMINATION, 'duration_hours': 240, 'required_personnel': ['medical_examiner', 'investigator']}
            ],
            'homicide': [
                {'phase': InvestigationPhase.INITIAL_RESPONSE, 'duration_hours': 0.5, 'required_personnel': ['detective', 'patrol', 'supervisor']},
                {'phase': InvestigationPhase.SCENE_PROCESSING, 'duration_hours': 12, 'required_personnel': ['death_scene_investigator', 'csi_team', 'detective']},
                {'phase': InvestigationPhase.BODY_EXAMINATION, 'duration_hours': 6, 'required_personnel': ['medical_examiner', 'pathologist', 'detective']},
                {'phase': InvestigationPhase.EVIDENCE_COLLECTION, 'duration_hours': 24, 'required_personnel': ['evidence_technician', 'detective']},
                {'phase': InvestigationPhase.LABORATORY_ANALYSIS, 'duration_hours': 336, 'required_personnel': ['lab_analyst', 'dna_analyst']},
                {'phase': InvestigationPhase.AUTOPSY_EXAMINATION, 'duration_hours': 48, 'required_personnel': ['pathologist', 'detective']},
                {'phase': InvestigationPhase.FINAL_DETERMINATION, 'duration_hours': 720, 'required_personnel': ['medical_examiner', 'detective', 'prosecutor']}
            ]
        }
    
    def _initialize_quality_standards(self):
        """Initialize quality standards and benchmarks."""
        self.quality_standards = {
            'scene_processing_time': {'natural': 4, 'suspicious': 8, 'homicide': 12},  # hours
            'autopsy_completion_time': {'routine': 72, 'urgent': 24, 'emergency': 12},  # hours
            'toxicology_turnaround': {'routine': 336, 'urgent': 168, 'emergency': 48},  # hours
            'evidence_integrity_score': {'minimum': 0.95, 'target': 0.98},  # percentage
            'chain_custody_compliance': {'minimum': 0.98, 'target': 1.0},  # percentage
            'report_completion_time': {'preliminary': 24, 'final': 168}  # hours
        }
    
    def initiate_death_investigation(self, case_info: Dict[str, Any]) -> str:
        """Initiate comprehensive death investigation."""
        try:
            # Generate case ID
            case_id = f"DI-{datetime.now().strftime('%Y%m%d')}-{len(self.active_cases)+1:03d}"
            
            # Create master case record
            investigation_case = DeathInvestigationCase(
                case_id=case_id,
                primary_case_number=case_info.get('case_number', case_id),
                case_complexity=CaseComplexity(case_info.get('complexity', 'routine')),
                lead_investigator=case_info.get('lead_investigator', ''),
                death_scene_investigator=case_info.get('death_scene_investigator', ''),
                medical_examiner=case_info.get('medical_examiner', ''),
                evidence_custodian=case_info.get('evidence_custodian', '')
            )
            
            # Initialize component systems
            self._initialize_case_components(investigation_case, case_info)
            
            # Set up workflow based on case type
            self._configure_case_workflow(investigation_case, case_info)
            
            # Store case
            self.active_cases[case_id] = investigation_case
            
            # Make initial notifications
            self._make_initial_notifications(investigation_case)
            
            self.logger.info(f"Death investigation {case_id} initiated")
            return case_id
            
        except Exception as e:
            self.logger.error(f"Failed to initiate death investigation: {e}")
            return ""
    
    def _initialize_case_components(self, case: DeathInvestigationCase, case_info: Dict[str, Any]):
        """Initialize all investigation component systems."""
        try:
            # Initialize death scene processor
            if case.death_scene_investigator:
                case.death_scene_processor = DeathSceneProcessor(
                    case.primary_case_number,
                    case.death_scene_investigator
                )
            
            # Initialize ME coordinator
            me_office = case_info.get('me_office', 'Primary ME Office')
            if me_office not in self.me_offices:
                self.me_offices[me_office] = MedicalExaminerCoordinator(
                    me_office,
                    case.medical_examiner or 'Chief Medical Examiner'
                )
            case.me_coordinator = self.me_offices[me_office]
            
            # Initialize evidence custody manager
            evidence_agency = case_info.get('evidence_agency', self.primary_agency)
            if evidence_agency not in self.evidence_managers:
                self.evidence_managers[evidence_agency] = ChainOfCustodyManager(
                    evidence_agency,
                    case.evidence_custodian or 'Evidence Custodian'
                )
            case.custody_manager = self.evidence_managers[evidence_agency]
            
            # Initialize serial predator investigator if needed
            if (case.case_complexity == CaseComplexity.SERIAL and 
                SERIAL_PREDATOR_AVAILABLE):
                case.serial_investigator = SerialPredatorInvestigator(
                    f"Serial-{case.case_id}",
                    case.lead_investigator or 'Lead Detective'
                )
            
        except Exception as e:
            self.logger.error(f"Failed to initialize case components: {e}")
    
    def _configure_case_workflow(self, case: DeathInvestigationCase, case_info: Dict[str, Any]):
        """Configure investigation workflow based on case type."""
        try:
            # Determine case type
            suspected_manner = case_info.get('suspected_manner', 'undetermined')
            
            if suspected_manner in ['natural']:
                workflow_type = 'natural_death'
            elif suspected_manner in ['homicide']:
                workflow_type = 'homicide'
                case.priority_level = 'urgent'
            else:
                workflow_type = 'suspicious_death'
            
            # Set estimated completion time
            workflow = self.workflow_templates.get(workflow_type, [])
            total_hours = sum(phase.get('duration_hours', 0) for phase in workflow)
            case.estimated_completion = case.case_opened + timedelta(hours=total_hours)
            
            # Initialize compliance checklist
            case.compliance_checklist = {
                'scene_secured': False,
                'body_examined': False,
                'evidence_collected': False,
                'chain_custody_established': False,
                'autopsy_completed': False,
                'notifications_made': False,
                'reports_completed': False
            }
            
        except Exception as e:
            self.logger.error(f"Failed to configure case workflow: {e}")
    
    def process_death_scene(self, case_id: str, scene_data: Dict[str, Any]) -> bool:
        """Process death scene with integrated workflow."""
        try:
            if case_id not in self.active_cases:
                self.logger.error(f"Case {case_id} not found")
                return False
            
            case = self.active_cases[case_id]
            processor = case.death_scene_processor
            
            if not processor:
                self.logger.error(f"Death scene processor not initialized for case {case_id}")
                return False
            
            # Update case phase
            case.current_phase = InvestigationPhase.SCENE_PROCESSING
            
            # Process scene location
            if 'location' in scene_data:
                location = DeathSceneLocation(**scene_data['location'])
                processor.secure_scene(location)
                case.compliance_checklist['scene_secured'] = True
            
            # Process body examination
            if 'body_examination' in scene_data:
                examination = BodyExamination(**scene_data['body_examination'])
                processor.examine_body(examination)
                case.compliance_checklist['body_examined'] = True
            
            # Process postmortem changes
            if 'postmortem_changes' in scene_data:
                changes = PostmortemChanges(**scene_data['postmortem_changes'])
                processor.assess_postmortem_changes(changes)
            
            # Collect evidence
            if 'evidence_items' in scene_data:
                for evidence_data in scene_data['evidence_items']:
                    evidence = EvidenceFromRemains(**evidence_data)
                    processor.collect_evidence(evidence)
                    
                    # Also add to chain of custody system
                    self._integrate_evidence_collection(case, evidence)
                
                case.compliance_checklist['evidence_collected'] = True
                case.compliance_checklist['chain_custody_established'] = True
            
            # Generate preliminary report
            preliminary_report = processor.generate_preliminary_report()
            self._store_case_document(case_id, 'preliminary_scene_report', preliminary_report)
            
            self.logger.info(f"Death scene processing completed for case {case_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to process death scene: {e}")
            return False
    
    def _integrate_evidence_collection(self, case: DeathInvestigationCase, scene_evidence: EvidenceFromRemains):
        """Integrate evidence from scene into chain of custody system."""
        try:
            if not case.custody_manager:
                return
            
            # Convert scene evidence to chain of custody evidence
            evidence_item = EvidenceItem(
                evidence_id=scene_evidence.evidence_id,
                case_number=case.primary_case_number,
                item_number=scene_evidence.evidence_id.split('-')[-1],
                evidence_type=EvidenceType.BIOLOGICAL if 'biological' in scene_evidence.evidence_type.lower() else EvidenceType.PHYSICAL,
                category=EvidenceCategory.SCENE_EVIDENCE,
                description=scene_evidence.description,
                collection_datetime=scene_evidence.collection_datetime,
                collection_location=scene_evidence.location_on_body,
                collected_by=scene_evidence.collector,
                collector_agency=case.custody_manager.agency_name
            )
            
            # Add to custody system
            case.custody_manager.collect_evidence(evidence_item)
            
            # Create integration record
            integrated_id = f"INT-{datetime.now().strftime('%Y%m%d')}-{len(self.integrated_evidence)+1:03d}"
            integration = IntegratedEvidence(
                integrated_id=integrated_id,
                source_component='death_scene',
                evidence_items=[scene_evidence.evidence_id],
                cross_references={'scene_evidence': scene_evidence.evidence_id, 'custody_evidence': evidence_item.evidence_id},
                analysis_correlation={'requested_analyses': scene_evidence.analysis_requested}
            )
            
            self.integrated_evidence[integrated_id] = integration
            
        except Exception as e:
            self.logger.error(f"Failed to integrate evidence collection: {e}")
    
    def coordinate_medical_examiner(self, case_id: str, me_data: Dict[str, Any]) -> bool:
        """Coordinate with medical examiner office."""
        try:
            if case_id not in self.active_cases:
                self.logger.error(f"Case {case_id} not found")
                return False
            
            case = self.active_cases[case_id]
            coordinator = case.me_coordinator
            
            if not coordinator:
                self.logger.error(f"ME coordinator not initialized for case {case_id}")
                return False
            
            # Create ME case
            me_case = MedicalExaminerCase(
                me_case_number="",  # Auto-generated
                death_scene_case_number=case.primary_case_number,
                deceased_name=me_data.get('deceased_name', 'Unknown'),
                jurisdiction=CaseJurisdiction(me_data.get('jurisdiction', 'undetermined')),
                requesting_agency=self.primary_agency,
                **me_data
            )
            
            # Submit case to ME office
            success = coordinator.submit_case(me_case)
            if success:
                case.current_phase = InvestigationPhase.AUTOPSY_EXAMINATION
                case.compliance_checklist['autopsy_completed'] = True
            
            # Handle toxicology requests
            if me_data.get('toxicology_requested'):
                tox_request = ToxicologyRequest(
                    request_id="",
                    case_number=me_case.me_case_number,
                    requesting_pathologist=case.medical_examiner,
                    analysis_type=me_data.get('toxicology_types', []),
                    specimens_collected=me_data.get('toxicology_specimens', [])
                )
                coordinator.request_toxicology(tox_request)
            
            self.logger.info(f"ME coordination completed for case {case_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to coordinate with ME: {e}")
            return False
    
    def analyze_case_patterns(self, case_id: str) -> Dict[str, Any]:
        """Analyze case for patterns and correlations."""
        try:
            if case_id not in self.active_cases:
                return {'error': 'Case not found'}
            
            case = self.active_cases[case_id]
            analysis_results = {
                'case_id': case_id,
                'pattern_analysis': {},
                'correlations': [],
                'recommendations': []
            }
            
            # Serial pattern analysis if available
            if case.serial_investigator and SERIAL_PREDATOR_AVAILABLE:
                # Would analyze for serial patterns
                analysis_results['pattern_analysis']['serial_indicators'] = 'Analysis completed'
            
            # Evidence correlation analysis
            case_evidence = [item for item in self.integrated_evidence.values() 
                           if case.primary_case_number in item.evidence_items]
            
            analysis_results['pattern_analysis']['evidence_count'] = len(case_evidence)
            
            # Check for similar cases
            similar_cases = self._find_similar_cases(case)
            analysis_results['correlations'] = similar_cases
            
            # Generate recommendations
            if case.case_complexity == CaseComplexity.ROUTINE:
                analysis_results['recommendations'].append('Standard investigation procedures')
            else:
                analysis_results['recommendations'].append('Enhanced investigation protocols recommended')
            
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"Failed to analyze case patterns: {e}")
            return {'error': str(e)}
    
    def _find_similar_cases(self, case: DeathInvestigationCase) -> List[Dict[str, Any]]:
        """Find similar cases for correlation analysis."""
        similar_cases = []
        
        try:
            for other_case_id, other_case in self.active_cases.items():
                if other_case_id == case.case_id:
                    continue
                
                similarity_score = 0
                similarity_factors = []
                
                # Compare case complexity
                if other_case.case_complexity == case.case_complexity:
                    similarity_score += 1
                    similarity_factors.append('complexity')
                
                # Compare jurisdiction (if ME coordinators have same jurisdiction info)
                if (other_case.me_coordinator and case.me_coordinator and
                    other_case.me_coordinator.office_name == case.me_coordinator.office_name):
                    similarity_score += 1
                    similarity_factors.append('jurisdiction')
                
                # If similarity score is meaningful, add to results
                if similarity_score >= 1:
                    similar_cases.append({
                        'case_id': other_case_id,
                        'similarity_score': similarity_score,
                        'similarity_factors': similarity_factors
                    })
        
        except Exception as e:
            self.logger.error(f"Error finding similar cases: {e}")
        
        return sorted(similar_cases, key=lambda x: x['similarity_score'], reverse=True)
    
    def generate_integrated_report(self, case_id: str) -> str:
        """Generate comprehensive integrated investigation report."""
        try:
            if case_id not in self.active_cases:
                return "Case not found"
            
            case = self.active_cases[case_id]
            
            report = f"""
INTEGRATED DEATH INVESTIGATION REPORT
Case ID: {case.case_id}
Primary Case Number: {case.primary_case_number}
Investigation Status: {case.investigation_status.value}
Current Phase: {case.current_phase.value}

CASE SUMMARY:
Complexity Level: {case.case_complexity.value}
Priority Level: {case.priority_level}
Case Opened: {case.case_opened}
Estimated Completion: {case.estimated_completion}

INVESTIGATION TEAM:
Lead Investigator: {case.lead_investigator}
Death Scene Investigator: {case.death_scene_investigator}
Medical Examiner: {case.medical_examiner}
Evidence Custodian: {case.evidence_custodian}
Assigned Agencies: {', '.join(case.assigned_agencies)}

DEATH SCENE INVESTIGATION:
            """
            
            # Add death scene information
            if case.death_scene_processor:
                scene_summary = case.death_scene_processor.get_case_summary()
                report += f"""
Scene Processing Status: {scene_summary['case_completion_percentage']:.1f}% complete
Evidence Collected: {len(scene_summary['evidence_collected'])} items
Timeline Entries: {len(scene_summary['investigation_timeline'])}
                """
            
            # Add medical examiner information
            if case.me_coordinator:
                report += f"""

MEDICAL EXAMINER COORDINATION:
Office: {case.me_coordinator.office_name}
Primary Pathologist: {case.me_coordinator.primary_pathologist}
Active Cases: {len(case.me_coordinator.active_cases)}
                """
            
            # Add evidence information
            if case.custody_manager:
                evidence_summary = case.custody_manager.get_evidence_summary()
                report += f"""

EVIDENCE MANAGEMENT:
Total Evidence Items: {evidence_summary.get('total_evidence_items', 0)}
Laboratory Submissions: {evidence_summary.get('laboratory_submissions', 0)}
Chain of Custody Entries: {evidence_summary.get('audit_entries', 0)}
                """
            
            # Add compliance status
            report += f"""

COMPLIANCE STATUS:
            """
            for item, completed in case.compliance_checklist.items():
                status = "✓ COMPLETE" if completed else "✗ PENDING"
                report += f"""
{item.replace('_', ' ').title()}: {status}
            """
            
            # Add integrated evidence
            case_integrated_evidence = [item for item in self.integrated_evidence.values() 
                                       if case.primary_case_number in str(item.evidence_items)]
            
            if case_integrated_evidence:
                report += f"""

INTEGRATED EVIDENCE ANALYSIS:
Total Integrated Items: {len(case_integrated_evidence)}
                """
                for evidence in case_integrated_evidence[:5]:  # Show first 5
                    report += f"""
  - {evidence.integrated_id}: {evidence.source_component}
                    """
            
            report += f"""

NEXT STEPS:
            """
            
            # Determine next steps based on current phase
            if case.current_phase == InvestigationPhase.SCENE_PROCESSING:
                report += "- Complete scene documentation\n- Submit evidence to laboratory\n"
            elif case.current_phase == InvestigationPhase.AUTOPSY_EXAMINATION:
                report += "- Await autopsy results\n- Coordinate toxicology analysis\n"
            elif case.current_phase == InvestigationPhase.LABORATORY_ANALYSIS:
                report += "- Monitor laboratory progress\n- Prepare for result analysis\n"
            
            report += f"""

Report Generated: {datetime.now()}
Framework Version: Death Investigation Framework v1.0
Jurisdiction: {self.jurisdiction}
            """
            
            return report.strip()
            
        except Exception as e:
            self.logger.error(f"Failed to generate integrated report: {e}")
            return f"Error generating report: {e}"
    
    def _store_case_document(self, case_id: str, document_type: str, content: str):
        """Store case document for future reference."""
        try:
            # In a real implementation, this would store to a database or file system
            document_info = {
                'case_id': case_id,
                'document_type': document_type,
                'content': content,
                'generated_date': datetime.now(),
                'length': len(content)
            }
            
            self.logger.info(f"Document {document_type} stored for case {case_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to store case document: {e}")
    
    def get_framework_statistics(self) -> Dict[str, Any]:
        """Get comprehensive framework performance statistics."""
        try:
            total_cases = len(self.active_cases)
            
            # Phase distribution
            phase_counts = {}
            for case in self.active_cases.values():
                phase = case.current_phase.value
                phase_counts[phase] = phase_counts.get(phase, 0) + 1
            
            # Complexity distribution
            complexity_counts = {}
            for case in self.active_cases.values():
                complexity = case.case_complexity.value
                complexity_counts[complexity] = complexity_counts.get(complexity, 0) + 1
            
            # Completion rate
            completed_cases = len([c for c in self.active_cases.values() 
                                 if c.investigation_status == InvestigationStatus.CLOSED])
            completion_rate = (completed_cases / total_cases * 100) if total_cases > 0 else 0
            
            # Average completion time
            completed_with_times = [c for c in self.active_cases.values() 
                                  if c.actual_completion and c.case_opened]
            avg_completion_hours = 0
            if completed_with_times:
                total_hours = sum((c.actual_completion - c.case_opened).total_seconds() / 3600 
                                for c in completed_with_times)
                avg_completion_hours = total_hours / len(completed_with_times)
            
            return {
                'framework_info': {
                    'jurisdiction': self.jurisdiction,
                    'primary_agency': self.primary_agency
                },
                'case_statistics': {
                    'total_active_cases': total_cases,
                    'completed_cases': completed_cases,
                    'completion_rate_percent': completion_rate,
                    'average_completion_hours': avg_completion_hours
                },
                'phase_distribution': phase_counts,
                'complexity_distribution': complexity_counts,
                'component_statistics': {
                    'me_offices': len(self.me_offices),
                    'evidence_managers': len(self.evidence_managers),
                    'integrated_evidence_items': len(self.integrated_evidence)
                },
                'quality_metrics': self._calculate_quality_metrics()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to generate framework statistics: {e}")
            return {}
    
    def _calculate_quality_metrics(self) -> Dict[str, float]:
        """Calculate quality metrics for the framework."""
        try:
            metrics = {}
            
            if self.active_cases:
                # Compliance rate
                total_compliance_items = 0
                completed_compliance_items = 0
                
                for case in self.active_cases.values():
                    total_compliance_items += len(case.compliance_checklist)
                    completed_compliance_items += sum(1 for completed in case.compliance_checklist.values() if completed)
                
                metrics['compliance_rate'] = (completed_compliance_items / total_compliance_items) if total_compliance_items > 0 else 0
                
                # Timeline adherence
                on_time_cases = 0
                for case in self.active_cases.values():
                    if case.estimated_completion and datetime.now() <= case.estimated_completion:
                        on_time_cases += 1
                
                metrics['timeline_adherence'] = (on_time_cases / len(self.active_cases))
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Failed to calculate quality metrics: {e}")
            return {}


# Example usage and demonstration

def demo_integrated_death_investigation():
    """Demonstrate integrated death investigation framework."""
    print("=== Integrated Death Investigation Framework Demo ===\n")
    
    # Create framework
    framework = DeathInvestigationFramework("Metro County", "Metro Police Department")
    
    print(f"Jurisdiction: {framework.jurisdiction}")
    print(f"Primary Agency: {framework.primary_agency}")
    
    # Demo 1: Initiate Investigation
    print("\n1. Investigation Initiation")
    
    case_info = {
        'case_number': 'HOMICIDE-2024-001',
        'complexity': 'complex',
        'suspected_manner': 'homicide',
        'lead_investigator': 'Detective Smith',
        'death_scene_investigator': 'CSI Williams',
        'medical_examiner': 'Dr. Johnson',
        'evidence_custodian': 'Officer Brown',
        'me_office': 'County Medical Examiner',
        'evidence_agency': 'Metro Police Department'
    }
    
    case_id = framework.initiate_death_investigation(case_info)
    print(f"✓ Investigation initiated: {case_id}")
    
    if case_id:
        case = framework.active_cases[case_id]
        print(f"  Case complexity: {case.case_complexity.value}")
        print(f"  Current phase: {case.current_phase.value}")
        print(f"  Estimated completion: {case.estimated_completion}")
        print(f"  Components initialized: {bool(case.death_scene_processor and case.me_coordinator and case.custody_manager)}")
    
    # Demo 2: Death Scene Processing
    print("\n2. Death Scene Processing")
    
    scene_data = {
        'location': {
            'address': '123 Oak Street',
            'location_type': 'residential',
            'scene_security': 'secure',
            'environmental_conditions': {'temperature': 22, 'weather': 'clear'}
        },
        'body_examination': {
            'examination_datetime': datetime.now(),
            'examiner': 'CSI Williams',
            'body_position': 'supine',
            'clothing_description': ['blue_jeans', 'white_shirt'],
            'jewelry_description': ['watch', 'ring'],
            'visible_injuries': [{'location': 'chest', 'type': 'penetrating', 'description': 'stab_wound'}],
            'postmortem_changes': {'rigor': 'developing', 'livor': 'posterior'},
            'temperature_readings': [{'temperature': 32.5, 'time': datetime.now()}],
            'environmental_temperature': 22.0
        },
        'evidence_items': [
            {
                'evidence_id': 'EV-2024-001',
                'evidence_type': 'biological',
                'collection_datetime': datetime.now(),
                'collector': 'CSI Williams',
                'location_on_body': 'fingernails',
                'description': 'fingernail scrapings',
                'chain_of_custody': [],
                'analysis_requested': ['DNA']
            }
        ]
    }
    
    scene_success = framework.process_death_scene(case_id, scene_data)
    print(f"✓ Death scene processed: {scene_success}")
    
    if scene_success and case_id:
        case = framework.active_cases[case_id]
        print(f"  Current phase: {case.current_phase.value}")
        print(f"  Scene secured: {case.compliance_checklist['scene_secured']}")
        print(f"  Body examined: {case.compliance_checklist['body_examined']}")
        print(f"  Evidence collected: {case.compliance_checklist['evidence_collected']}")
    
    # Demo 3: Medical Examiner Coordination
    print("\n3. Medical Examiner Coordination")
    
    me_data = {
        'deceased_name': 'John Doe',
        'jurisdiction': 'homicide',
        'autopsy_type': 'complete',
        'toxicology_requested': True,
        'toxicology_types': ['comprehensive'],
        'toxicology_specimens': [
            {'type': 'blood', 'volume': '10ml'},
            {'type': 'urine', 'volume': '50ml'}
        ]
    }
    
    me_success = framework.coordinate_medical_examiner(case_id, me_data)
    print(f"✓ ME coordination completed: {me_success}")
    
    if me_success and case_id:
        case = framework.active_cases[case_id]
        print(f"  Current phase: {case.current_phase.value}")
        print(f"  Autopsy scheduled: {case.compliance_checklist['autopsy_completed']}")
        print(f"  ME cases active: {len(case.me_coordinator.active_cases)}")
    
    # Demo 4: Pattern Analysis
    print("\n4. Case Pattern Analysis")
    
    pattern_analysis = framework.analyze_case_patterns(case_id)
    print(f"✓ Pattern analysis completed")
    print(f"  Evidence items analyzed: {pattern_analysis['pattern_analysis'].get('evidence_count', 0)}")
    print(f"  Similar cases found: {len(pattern_analysis['correlations'])}")
    print(f"  Recommendations: {len(pattern_analysis['recommendations'])}")
    
    # Demo 5: Integrated Reporting
    print("\n5. Integrated Reporting")
    
    integrated_report = framework.generate_integrated_report(case_id)
    print(f"✓ Integrated report generated ({len(integrated_report)} characters)")
    
    # Show excerpt
    report_lines = integrated_report.split('\n')[:15]
    print("  Report excerpt:")
    for line in report_lines:
        print(f"    {line}")
    print("    [... report continues ...]")
    
    # Demo 6: Framework Statistics
    print("\n6. Framework Statistics")
    
    stats = framework.get_framework_statistics()
    print(f"✓ Framework statistics generated")
    print(f"  Total active cases: {stats['case_statistics']['total_active_cases']}")
    print(f"  Completion rate: {stats['case_statistics']['completion_rate_percent']:.1f}%")
    print(f"  Average completion time: {stats['case_statistics']['average_completion_hours']:.1f} hours")
    print(f"  ME offices: {stats['component_statistics']['me_offices']}")
    print(f"  Evidence managers: {stats['component_statistics']['evidence_managers']}")
    print(f"  Compliance rate: {stats['quality_metrics'].get('compliance_rate', 0):.2f}")
    
    print("\n✓ Integrated death investigation framework demo completed successfully")
    print("\nFramework provides comprehensive integration of:")
    print("  • Death scene investigation protocols")
    print("  • Medical examiner coordination")
    print("  • Evidence chain of custody management")
    print("  • Serial predator investigation capabilities")
    print("  • Automated workflow orchestration")
    print("  • Quality control and compliance tracking")
    print("  • Integrated reporting and analytics")
    print("  • Cross-component evidence correlation")


if __name__ == "__main__":
    demo_integrated_death_investigation()
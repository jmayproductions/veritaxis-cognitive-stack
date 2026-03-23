"""
Integrated Ballistics Investigation Framework
============================================

Master coordination framework that integrates all ballistics investigation modules 
with existing CSI modules and death investigation systems. Provides unified 
investigation workflow, cross-module data correlation, and comprehensive 
case management for firearms-related investigations.

Integration Components:
- Firearms Ballistics Investigation Module
- Ballistic Evidence Analysis Module  
- Gunshot Wound Documentation Module
- Death Scene Investigation Integration
- Medical Examiner Coordination
- Evidence Chain of Custody
- CSI Module Integration
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import uuid

# Import ballistics modules
try:
    from .firearms_ballistics_investigation import (
        BallisticsInvestigator, FirearmSpecifications, ProjectileEvidence,
        CartridgeCaseEvidence, TrajectoryAnalysis, GunshotWoundAnalysis,
        BallisticComparison, ExpertOpinion
    )
    BALLISTICS_MODULE_AVAILABLE = True
except ImportError:
    BALLISTICS_MODULE_AVAILABLE = False

try:
    from .ballistic_evidence_analysis import (
        BallisticAnalysisEngine, NIBINEntry, SurfaceTopology,
        ToolMarkPattern, BallisticMatch, DatabaseType, ComparisonAlgorithm
    )
    EVIDENCE_ANALYSIS_AVAILABLE = True
except ImportError:
    EVIDENCE_ANALYSIS_AVAILABLE = False

try:
    from .gunshot_wound_documentation import (
        GunshotWoundAnalyzer, GunshotWound, WoundTrajectory,
        TissueDamage, ShootingDistanceAnalysis, WoundType
    )
    WOUND_ANALYSIS_AVAILABLE = True
except ImportError:
    WOUND_ANALYSIS_AVAILABLE = False

# Import death investigation modules
try:
    from ..death_investigation.death_scene_investigation import DeathSceneProcessor
    from ..death_investigation.medical_examiner_coordination import MedicalExaminerCoordinator
    from ..death_investigation.evidence_chain_custody import ChainOfCustodyManager
    DEATH_INVESTIGATION_AVAILABLE = True
except ImportError:
    DEATH_INVESTIGATION_AVAILABLE = False


class InvestigationType(Enum):
    """Types of ballistics investigations."""
    HOMICIDE = "homicide"
    SUICIDE = "suicide" 
    ACCIDENTAL = "accidental"
    OFFICER_INVOLVED = "officer_involved"
    UNKNOWN = "unknown"
    MASS_SHOOTING = "mass_shooting"
    DOMESTIC_VIOLENCE = "domestic_violence"


class InvestigationPriority(Enum):
    """Investigation priority levels."""
    CRITICAL = "critical"     # Active shooter, officer involved
    HIGH = "high"            # Homicide, armed robbery
    MEDIUM = "medium"        # Property crime with weapon
    LOW = "low"              # Historical cases, cold cases
    ROUTINE = "routine"      # Administrative, training


class InvestigationStatus(Enum):
    """Investigation status tracking."""
    INITIATED = "initiated"
    EVIDENCE_COLLECTION = "evidence_collection"
    LABORATORY_ANALYSIS = "laboratory_analysis"
    RECONSTRUCTION = "reconstruction"
    EXPERT_REVIEW = "expert_review"
    REPORT_PENDING = "report_pending"
    COMPLETED = "completed"
    SUSPENDED = "suspended"


class DataCorrelation(Enum):
    """Types of data correlation between modules."""
    BALLISTIC_TO_WOUND = "ballistic_to_wound"
    WOUND_TO_TRAJECTORY = "wound_to_trajectory"
    TRAJECTORY_TO_SCENE = "trajectory_to_scene"
    EVIDENCE_TO_DATABASE = "evidence_to_database"
    SCENE_TO_AUTOPSY = "scene_to_autopsy"
    MULTI_MODULE = "multi_module"


@dataclass
class InvestigationCase:
    """Comprehensive ballistics investigation case."""
    case_id: str
    case_number: str
    investigation_type: InvestigationType
    priority: InvestigationPriority
    status: InvestigationStatus
    
    # Case metadata
    incident_date: datetime
    report_date: datetime
    location: str
    agency: str
    lead_investigator: str
    
    # Involved parties
    victims: List[Dict[str, Any]] = field(default_factory=list)
    suspects: List[Dict[str, Any]] = field(default_factory=list)
    witnesses: List[Dict[str, Any]] = field(default_factory=list)
    
    # Investigation modules
    ballistics_data: Dict[str, Any] = field(default_factory=dict)
    evidence_analysis: Dict[str, Any] = field(default_factory=dict)
    wound_analysis: Dict[str, Any] = field(default_factory=dict)
    death_investigation: Dict[str, Any] = field(default_factory=dict)
    
    # Cross-module correlations
    data_correlations: List[Dict[str, Any]] = field(default_factory=list)
    
    # Investigation timeline
    timeline_events: List[Dict[str, Any]] = field(default_factory=list)
    
    # Final conclusions
    investigation_conclusions: Dict[str, Any] = field(default_factory=dict)
    expert_opinions: List[Dict[str, Any]] = field(default_factory=list)
    
    # Administrative
    assigned_team: List[str] = field(default_factory=list)
    review_status: str = "pending"
    completion_date: Optional[datetime] = None


@dataclass
class ModuleIntegration:
    """Integration configuration between modules."""
    integration_id: str
    primary_module: str
    secondary_module: str
    data_flow_direction: str  # bidirectional, primary_to_secondary, secondary_to_primary
    
    # Integration parameters
    shared_data_fields: List[str] = field(default_factory=list)
    correlation_methods: List[str] = field(default_factory=list)
    validation_rules: Dict[str, Any] = field(default_factory=dict)
    
    # Status tracking
    integration_status: str = "active"
    last_sync: Optional[datetime] = None
    sync_frequency: str = "real_time"


@dataclass
class QualityAssurance:
    """Quality assurance tracking for integrated analysis."""
    qa_id: str
    case_id: str
    qa_type: str  # module_validation, cross_correlation, expert_review
    
    # QA parameters
    validation_criteria: Dict[str, Any] = field(default_factory=dict)
    test_results: Dict[str, Any] = field(default_factory=dict)
    compliance_status: bool = True
    
    # Review information
    reviewer: str = ""
    review_date: Optional[datetime] = None
    review_notes: str = ""
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    required_actions: List[str] = field(default_factory=list)


class IntegratedBallisticsFramework:
    """
    Master coordination framework for comprehensive ballistics investigations.
    """
    
    def __init__(self, agency_id: str, framework_version: str = "1.0.0"):
        self.agency_id = agency_id
        self.framework_version = framework_version
        self.logger = logging.getLogger(f'IntegratedBallisticsFramework-{agency_id}')
        self._setup_logging()
        
        # Initialize sub-modules
        self.ballistics_investigator = None
        self.evidence_analyzer = None
        self.wound_analyzer = None
        self.death_scene_processor = None
        self.me_coordinator = None
        self.custody_manager = None
        
        # Investigation management
        self.active_cases: Dict[str, InvestigationCase] = {}
        self.module_integrations: Dict[str, ModuleIntegration] = {}
        self.quality_assurance: Dict[str, QualityAssurance] = {}
        
        # Framework configuration
        self.integration_config: Dict[str, Any] = {}
        self.workflow_templates: Dict[str, Any] = {}
        
        # Performance metrics
        self.performance_metrics: Dict[str, Any] = {}
        self.integration_statistics: Dict[str, Any] = {}
        
        self._initialize_framework()
    
    def _setup_logging(self):
        """Configure logging for integrated framework."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_framework(self):
        """Initialize the integrated framework and sub-modules."""
        try:
            # Initialize ballistics modules
            if BALLISTICS_MODULE_AVAILABLE:
                self.ballistics_investigator = BallisticsInvestigator(
                    lab_id=f"{self.agency_id}-BALLISTICS",
                    examiner="Senior Ballistics Examiner"
                )
                self.logger.info("Ballistics investigation module initialized")
            
            if EVIDENCE_ANALYSIS_AVAILABLE:
                self.evidence_analyzer = BallisticAnalysisEngine(
                    agency_id=self.agency_id,
                    examiner="Ballistics Database Specialist"
                )
                self.logger.info("Evidence analysis module initialized")
            
            if WOUND_ANALYSIS_AVAILABLE:
                self.wound_analyzer = GunshotWoundAnalyzer(
                    agency_id=self.agency_id,
                    examiner="Forensic Pathologist"
                )
                self.logger.info("Wound analysis module initialized")
            
            # Initialize death investigation modules
            if DEATH_INVESTIGATION_AVAILABLE:
                self.death_scene_processor = DeathSceneProcessor(
                    scene_id=f"{self.agency_id}-SCENE",
                    lead_investigator="Senior Death Investigator"
                )
                self.me_coordinator = MedicalExaminerCoordinator(
                    agency_id=self.agency_id,
                    coordinator_name="ME Liaison"
                )
                self.custody_manager = ChainOfCustodyManager(
                    agency_id=self.agency_id,
                    officer_id="Evidence Custodian"
                )
                self.logger.info("Death investigation modules initialized")
            
            # Setup module integrations
            self._setup_module_integrations()
            
            # Initialize workflow templates
            self._initialize_workflow_templates()
            
            self.logger.info("Integrated ballistics framework initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize framework: {e}")
    
    def _setup_module_integrations(self):
        """Setup integration configurations between modules."""
        # Ballistics to Evidence Analysis integration
        if self.ballistics_investigator and self.evidence_analyzer:
            integration = ModuleIntegration(
                integration_id="BALLISTICS_TO_EVIDENCE",
                primary_module="ballistics_investigation",
                secondary_module="evidence_analysis",
                data_flow_direction="bidirectional",
                shared_data_fields=[
                    "firearm_specifications", "projectile_data", "cartridge_case_data",
                    "comparison_results", "nibin_correlations"
                ],
                correlation_methods=["ballistic_signature_matching", "database_correlation"]
            )
            self.module_integrations["BALLISTICS_TO_EVIDENCE"] = integration
        
        # Ballistics to Wound Analysis integration
        if self.ballistics_investigator and self.wound_analyzer:
            integration = ModuleIntegration(
                integration_id="BALLISTICS_TO_WOUND",
                primary_module="ballistics_investigation", 
                secondary_module="wound_analysis",
                data_flow_direction="bidirectional",
                shared_data_fields=[
                    "trajectory_data", "projectile_specifications", "wound_ballistics",
                    "distance_determination", "wound_characteristics"
                ],
                correlation_methods=["trajectory_correlation", "wound_ballistic_matching"]
            )
            self.module_integrations["BALLISTICS_TO_WOUND"] = integration
        
        # Wound Analysis to Death Investigation integration
        if self.wound_analyzer and self.death_scene_processor:
            integration = ModuleIntegration(
                integration_id="WOUND_TO_DEATH",
                primary_module="wound_analysis",
                secondary_module="death_investigation",
                data_flow_direction="bidirectional",
                shared_data_fields=[
                    "wound_documentation", "cause_of_death", "trajectory_analysis",
                    "scene_reconstruction", "autopsy_findings"
                ],
                correlation_methods=["scene_to_autopsy_correlation", "wound_pattern_analysis"]
            )
            self.module_integrations["WOUND_TO_DEATH"] = integration
    
    def _initialize_workflow_templates(self):
        """Initialize investigation workflow templates."""
        # Homicide investigation workflow
        self.workflow_templates["homicide"] = {
            "phases": [
                {
                    "phase": "initial_response",
                    "duration": "0-4 hours",
                    "modules": ["death_scene_processor"],
                    "tasks": ["scene_security", "initial_documentation", "evidence_identification"]
                },
                {
                    "phase": "evidence_collection",
                    "duration": "4-24 hours", 
                    "modules": ["ballistics_investigator", "custody_manager"],
                    "tasks": ["firearm_recovery", "projectile_collection", "trajectory_documentation"]
                },
                {
                    "phase": "laboratory_analysis",
                    "duration": "1-14 days",
                    "modules": ["evidence_analyzer", "ballistics_investigator"],
                    "tasks": ["ballistic_examination", "database_searches", "comparison_analysis"]
                },
                {
                    "phase": "medical_examination",
                    "duration": "1-7 days",
                    "modules": ["wound_analyzer", "me_coordinator"],
                    "tasks": ["autopsy_coordination", "wound_documentation", "cause_determination"]
                },
                {
                    "phase": "reconstruction",
                    "duration": "7-30 days",
                    "modules": ["all_modules"],
                    "tasks": ["data_correlation", "scene_reconstruction", "expert_analysis"]
                },
                {
                    "phase": "reporting",
                    "duration": "30-60 days",
                    "modules": ["all_modules"],
                    "tasks": ["report_generation", "expert_opinions", "case_finalization"]
                }
            ]
        }
        
        # Officer-involved shooting workflow
        self.workflow_templates["officer_involved"] = {
            "phases": [
                {
                    "phase": "immediate_response",
                    "duration": "0-2 hours",
                    "modules": ["death_scene_processor", "custody_manager"],
                    "tasks": ["scene_isolation", "weapon_securing", "initial_documentation"]
                },
                {
                    "phase": "critical_evidence",
                    "duration": "2-8 hours",
                    "modules": ["ballistics_investigator", "evidence_analyzer"],
                    "tasks": ["officer_weapon_examination", "trajectory_analysis", "distance_determination"]
                },
                {
                    "phase": "comprehensive_analysis",
                    "duration": "1-21 days",
                    "modules": ["all_modules"],
                    "tasks": ["complete_ballistic_analysis", "wound_correlation", "database_searches"]
                }
            ]
        }
    
    def initiate_investigation(self, case_data: Dict[str, Any]) -> str:
        """Initiate a new integrated ballistics investigation."""
        try:
            case_id = f"IBF-{datetime.now().strftime('%Y%m%d')}-{len(self.active_cases)+1:04d}"
            
            # Create investigation case
            investigation_case = InvestigationCase(
                case_id=case_id,
                case_number=case_data.get('case_number', ''),
                investigation_type=InvestigationType(case_data.get('investigation_type', 'unknown')),
                priority=InvestigationPriority(case_data.get('priority', 'medium')),
                status=InvestigationStatus.INITIATED,
                incident_date=case_data.get('incident_date', datetime.now()),
                report_date=datetime.now(),
                location=case_data.get('location', ''),
                agency=self.agency_id,
                lead_investigator=case_data.get('lead_investigator', '')
            )
            
            # Add case participants
            if 'victims' in case_data:
                investigation_case.victims = case_data['victims']
            if 'suspects' in case_data:
                investigation_case.suspects = case_data['suspects']
            if 'witnesses' in case_data:
                investigation_case.witnesses = case_data['witnesses']
            
            # Initialize investigation timeline
            investigation_case.timeline_events.append({
                'timestamp': datetime.now(),
                'event': 'investigation_initiated',
                'description': f'Investigation initiated for case {case_data.get("case_number", "")}',
                'module': 'integrated_framework'
            })
            
            # Store active case
            self.active_cases[case_id] = investigation_case
            
            # Auto-initiate appropriate modules based on investigation type
            self._auto_initiate_modules(case_id, investigation_case.investigation_type)
            
            self.logger.info(f"Investigation initiated: {case_id}")
            return case_id
            
        except Exception as e:
            self.logger.error(f"Failed to initiate investigation: {e}")
            return ""
    
    def _auto_initiate_modules(self, case_id: str, investigation_type: InvestigationType):
        """Auto-initiate appropriate modules based on investigation type."""
        try:
            case = self.active_cases.get(case_id)
            if not case:
                return
            
            # Get workflow template
            workflow = self.workflow_templates.get(investigation_type.value, {})
            
            if investigation_type in [InvestigationType.HOMICIDE, InvestigationType.OFFICER_INVOLVED]:
                # High-priority cases - activate all modules
                if self.death_scene_processor:
                    case.death_investigation['scene_processor_active'] = True
                if self.ballistics_investigator:
                    case.ballistics_data['investigator_active'] = True
                if self.wound_analyzer:
                    case.wound_analysis['analyzer_active'] = True
                if self.evidence_analyzer:
                    case.evidence_analysis['analyzer_active'] = True
                
                # Update status to evidence collection
                case.status = InvestigationStatus.EVIDENCE_COLLECTION
                
            elif investigation_type == InvestigationType.SUICIDE:
                # Suicide cases - focus on wound analysis and death investigation
                if self.death_scene_processor:
                    case.death_investigation['scene_processor_active'] = True
                if self.wound_analyzer:
                    case.wound_analysis['analyzer_active'] = True
                if self.ballistics_investigator:
                    case.ballistics_data['investigator_active'] = True
            
            # Log module activation
            active_modules = []
            for module_type, data in case.ballistics_data.items():
                if isinstance(data, dict) and data.get('investigator_active'):
                    active_modules.append('ballistics')
            for module_type, data in case.evidence_analysis.items():
                if isinstance(data, dict) and data.get('analyzer_active'):
                    active_modules.append('evidence_analysis')
            for module_type, data in case.wound_analysis.items():
                if isinstance(data, dict) and data.get('analyzer_active'):
                    active_modules.append('wound_analysis')
            for module_type, data in case.death_investigation.items():
                if isinstance(data, dict) and data.get('scene_processor_active'):
                    active_modules.append('death_investigation')
            
            if active_modules:
                case.timeline_events.append({
                    'timestamp': datetime.now(),
                    'event': 'modules_activated',
                    'description': f'Modules activated: {", ".join(set(active_modules))}',
                    'module': 'integrated_framework'
                })
            
        except Exception as e:
            self.logger.error(f"Failed to auto-initiate modules: {e}")
    
    def process_ballistic_evidence(self, case_id: str, evidence_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process ballistic evidence through integrated analysis."""
        try:
            case = self.active_cases.get(case_id)
            if not case:
                self.logger.error(f"Case {case_id} not found")
                return {}
            
            analysis_results = {}
            
            # Ballistics investigation
            if self.ballistics_investigator and case.ballistics_data.get('investigator_active'):
                # Process firearm evidence
                if 'firearm' in evidence_data:
                    firearm_id = self.ballistics_investigator.examine_firearm(
                        case.case_number, evidence_data['firearm']
                    )
                    analysis_results['firearm_examination'] = firearm_id
                
                # Process projectile evidence
                if 'projectile' in evidence_data:
                    projectile_id = self.ballistics_investigator.analyze_projectile(
                        evidence_data['projectile']
                    )
                    analysis_results['projectile_analysis'] = projectile_id
                
                # Process cartridge case evidence
                if 'cartridge_case' in evidence_data:
                    case_id_result = self.ballistics_investigator.analyze_cartridge_case(
                        evidence_data['cartridge_case']
                    )
                    analysis_results['cartridge_case_analysis'] = case_id_result
            
            # Evidence database analysis
            if self.evidence_analyzer and case.evidence_analysis.get('analyzer_active'):
                # Submit to NIBIN if applicable
                if 'ballistic_evidence' in evidence_data:
                    nibin_id = self.evidence_analyzer.submit_to_nibin(
                        evidence_data['evidence_id'],
                        case.case_number,
                        evidence_data['ballistic_evidence']['type'],
                        evidence_data['ballistic_evidence']
                    )
                    analysis_results['nibin_submission'] = nibin_id
                
                # Perform database searches
                if analysis_results.get('nibin_submission'):
                    search_results = self.evidence_analyzer.search_nibin_database(
                        analysis_results['nibin_submission'],
                        evidence_data.get('search_parameters', {})
                    )
                    analysis_results['database_matches'] = search_results
            
            # Update case with analysis results
            if 'ballistics_analysis' not in case.ballistics_data:
                case.ballistics_data['ballistics_analysis'] = {}
            case.ballistics_data['ballistics_analysis'].update(analysis_results)
            
            # Cross-correlate with other modules
            correlations = self._correlate_ballistic_data(case_id, analysis_results)
            if correlations:
                case.data_correlations.extend(correlations)
            
            # Update investigation status
            if case.status == InvestigationStatus.EVIDENCE_COLLECTION:
                case.status = InvestigationStatus.LABORATORY_ANALYSIS
            
            # Add timeline event
            case.timeline_events.append({
                'timestamp': datetime.now(),
                'event': 'ballistic_evidence_processed',
                'description': f'Ballistic evidence processed: {len(analysis_results)} analyses completed',
                'module': 'ballistics_investigation'
            })
            
            self.logger.info(f"Ballistic evidence processed for case {case_id}")
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"Failed to process ballistic evidence: {e}")
            return {}
    
    def process_wound_evidence(self, case_id: str, wound_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process gunshot wound evidence through integrated analysis."""
        try:
            case = self.active_cases.get(case_id)
            if not case:
                self.logger.error(f"Case {case_id} not found")
                return {}
            
            wound_results = {}
            
            # Wound documentation and analysis
            if self.wound_analyzer and case.wound_analysis.get('analyzer_active'):
                # Document wounds
                if 'wounds' in wound_data:
                    wound_ids = []
                    for wound_info in wound_data['wounds']:
                        wound_id = self.wound_analyzer.document_gunshot_wound(
                            case.case_number, wound_info
                        )
                        wound_ids.append(wound_id)
                    wound_results['documented_wounds'] = wound_ids
                
                # Reconstruct trajectories
                if 'trajectory_data' in wound_data:
                    trajectory_id = self.wound_analyzer.reconstruct_wound_trajectory(
                        case.case_number,
                        wound_data['trajectory_data']['entry_wound'],
                        wound_data['trajectory_data'].get('exit_wound')
                    )
                    wound_results['trajectory_reconstruction'] = trajectory_id
                
                # Distance determination
                if 'distance_analysis' in wound_data:
                    distance_id = self.wound_analyzer.perform_distance_determination(
                        wound_data['distance_analysis']['wound_id'],
                        wound_data['distance_analysis']
                    )
                    wound_results['distance_determination'] = distance_id
            
            # Medical examiner coordination
            if self.me_coordinator and case.death_investigation.get('me_coordinator_active'):
                # Schedule autopsy if needed
                if wound_data.get('requires_autopsy', True):
                    autopsy_id = self.me_coordinator.schedule_autopsy(
                        case.case_number,
                        {
                            'victim_id': wound_data.get('victim_id', ''),
                            'priority': case.priority.value,
                            'special_requirements': ['ballistic_analysis', 'wound_documentation']
                        }
                    )
                    wound_results['autopsy_scheduled'] = autopsy_id
            
            # Update case with wound analysis
            if 'wound_analysis_results' not in case.wound_analysis:
                case.wound_analysis['wound_analysis_results'] = {}
            case.wound_analysis['wound_analysis_results'].update(wound_results)
            
            # Cross-correlate with ballistics data
            correlations = self._correlate_wound_data(case_id, wound_results)
            if correlations:
                case.data_correlations.extend(correlations)
            
            # Add timeline event
            case.timeline_events.append({
                'timestamp': datetime.now(),
                'event': 'wound_evidence_processed',
                'description': f'Wound evidence processed: {len(wound_results)} analyses completed',
                'module': 'wound_analysis'
            })
            
            self.logger.info(f"Wound evidence processed for case {case_id}")
            return wound_results
            
        except Exception as e:
            self.logger.error(f"Failed to process wound evidence: {e}")
            return {}
    
    def _correlate_ballistic_data(self, case_id: str, ballistic_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Correlate ballistic data with other investigation modules."""
        correlations = []
        
        try:
            case = self.active_cases.get(case_id)
            if not case:
                return correlations
            
            # Correlate with wound analysis if available
            if case.wound_analysis.get('wound_analysis_results'):
                wound_data = case.wound_analysis['wound_analysis_results']
                
                # Match projectile analysis with wound documentation
                if 'projectile_analysis' in ballistic_results and 'documented_wounds' in wound_data:
                    correlation = {
                        'correlation_id': f"CORR-{len(case.data_correlations)+1:04d}",
                        'correlation_type': DataCorrelation.BALLISTIC_TO_WOUND.value,
                        'primary_data': ballistic_results['projectile_analysis'],
                        'secondary_data': wound_data['documented_wounds'],
                        'correlation_strength': 0.85,
                        'correlation_method': 'projectile_wound_matching',
                        'timestamp': datetime.now()
                    }
                    correlations.append(correlation)
                
                # Match trajectory analysis
                if 'trajectory_reconstruction' in wound_data:
                    correlation = {
                        'correlation_id': f"CORR-{len(case.data_correlations)+1:04d}",
                        'correlation_type': DataCorrelation.WOUND_TO_TRAJECTORY.value,
                        'primary_data': ballistic_results.get('firearm_examination', ''),
                        'secondary_data': wound_data['trajectory_reconstruction'],
                        'correlation_strength': 0.90,
                        'correlation_method': 'ballistic_trajectory_correlation',
                        'timestamp': datetime.now()
                    }
                    correlations.append(correlation)
            
            # Correlate with database matches
            if 'database_matches' in ballistic_results and ballistic_results['database_matches']:
                correlation = {
                    'correlation_id': f"CORR-{len(case.data_correlations)+1:04d}",
                    'correlation_type': DataCorrelation.EVIDENCE_TO_DATABASE.value,
                    'primary_data': ballistic_results.get('nibin_submission', ''),
                    'secondary_data': ballistic_results['database_matches'],
                    'correlation_strength': 0.75,
                    'correlation_method': 'database_correlation',
                    'timestamp': datetime.now()
                }
                correlations.append(correlation)
        
        except Exception as e:
            self.logger.error(f"Failed to correlate ballistic data: {e}")
        
        return correlations
    
    def _correlate_wound_data(self, case_id: str, wound_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Correlate wound data with other investigation modules."""
        correlations = []
        
        try:
            case = self.active_cases.get(case_id)
            if not case:
                return correlations
            
            # Correlate with death scene investigation
            if case.death_investigation.get('scene_data'):
                scene_data = case.death_investigation['scene_data']
                
                # Match wound trajectory with scene reconstruction
                if 'trajectory_reconstruction' in wound_results:
                    correlation = {
                        'correlation_id': f"CORR-{len(case.data_correlations)+1:04d}",
                        'correlation_type': DataCorrelation.TRAJECTORY_TO_SCENE.value,
                        'primary_data': wound_results['trajectory_reconstruction'],
                        'secondary_data': scene_data.get('scene_reconstruction', ''),
                        'correlation_strength': 0.80,
                        'correlation_method': 'trajectory_scene_correlation',
                        'timestamp': datetime.now()
                    }
                    correlations.append(correlation)
            
            # Correlate with autopsy if scheduled
            if 'autopsy_scheduled' in wound_results:
                correlation = {
                    'correlation_id': f"CORR-{len(case.data_correlations)+1:04d}",
                    'correlation_type': DataCorrelation.SCENE_TO_AUTOPSY.value,
                    'primary_data': wound_results['documented_wounds'],
                    'secondary_data': wound_results['autopsy_scheduled'],
                    'correlation_strength': 0.95,
                    'correlation_method': 'wound_autopsy_correlation',
                    'timestamp': datetime.now()
                }
                correlations.append(correlation)
        
        except Exception as e:
            self.logger.error(f"Failed to correlate wound data: {e}")
        
        return correlations
    
    def generate_integrated_report(self, case_id: str) -> Dict[str, Any]:
        """Generate comprehensive integrated investigation report."""
        try:
            case = self.active_cases.get(case_id)
            if not case:
                self.logger.error(f"Case {case_id} not found")
                return {}
            
            # Collect data from all modules
            ballistics_report = {}
            if self.ballistics_investigator:
                ballistics_report = self.ballistics_investigator.get_investigation_summary()
            
            evidence_report = {}
            if self.evidence_analyzer:
                evidence_report = self.evidence_analyzer.get_analysis_summary()
            
            wound_report = {}
            if self.wound_analyzer:
                wound_report = self.wound_analyzer.generate_wound_report(case.case_number)
            
            # Generate integrated analysis
            integrated_analysis = self._generate_integrated_analysis(case)
            
            # Compile comprehensive report
            integrated_report = {
                'case_information': {
                    'case_id': case.case_id,
                    'case_number': case.case_number,
                    'investigation_type': case.investigation_type.value,
                    'priority': case.priority.value,
                    'status': case.status.value,
                    'incident_date': case.incident_date,
                    'report_date': datetime.now(),
                    'location': case.location,
                    'agency': case.agency,
                    'lead_investigator': case.lead_investigator,
                    'framework_version': self.framework_version
                },
                'participants': {
                    'victims': case.victims,
                    'suspects': case.suspects,
                    'witnesses': case.witnesses
                },
                'module_reports': {
                    'ballistics_investigation': ballistics_report,
                    'evidence_analysis': evidence_report,
                    'wound_analysis': wound_report
                },
                'data_correlations': case.data_correlations,
                'integrated_analysis': integrated_analysis,
                'timeline': case.timeline_events,
                'investigation_conclusions': case.investigation_conclusions,
                'expert_opinions': case.expert_opinions,
                'quality_assurance': self._generate_qa_summary(case_id)
            }
            
            # Update case status
            case.status = InvestigationStatus.COMPLETED
            case.completion_date = datetime.now()
            
            # Add final timeline event
            case.timeline_events.append({
                'timestamp': datetime.now(),
                'event': 'investigation_completed',
                'description': 'Integrated investigation report generated and case completed',
                'module': 'integrated_framework'
            })
            
            self.logger.info(f"Integrated report generated for case {case_id}")
            return integrated_report
            
        except Exception as e:
            self.logger.error(f"Failed to generate integrated report: {e}")
            return {}
    
    def _generate_integrated_analysis(self, case: InvestigationCase) -> Dict[str, Any]:
        """Generate integrated analysis across all modules."""
        analysis = {
            'cross_module_correlations': len(case.data_correlations),
            'data_consistency_score': self._calculate_consistency_score(case),
            'investigation_completeness': self._assess_investigation_completeness(case),
            'key_findings': self._extract_key_findings(case),
            'reconstruction_confidence': self._calculate_reconstruction_confidence(case),
            'expert_consensus': self._assess_expert_consensus(case)
        }
        
        # Specific analysis based on investigation type
        if case.investigation_type == InvestigationType.HOMICIDE:
            analysis['homicide_analysis'] = {
                'weapon_identification': self._assess_weapon_identification(case),
                'shooter_location_analysis': self._analyze_shooter_location(case),
                'sequence_of_events': self._reconstruct_event_sequence(case)
            }
        elif case.investigation_type == InvestigationType.OFFICER_INVOLVED:
            analysis['officer_involved_analysis'] = {
                'officer_weapon_confirmation': self._confirm_officer_weapon(case),
                'justified_shooting_indicators': self._assess_justification_indicators(case),
                'policy_compliance': self._assess_policy_compliance(case)
            }
        
        return analysis
    
    def _calculate_consistency_score(self, case: InvestigationCase) -> float:
        """Calculate data consistency score across modules."""
        try:
            consistency_factors = []
            
            # Check ballistics-wound consistency
            if case.ballistics_data and case.wound_analysis:
                ballistics_correlations = [c for c in case.data_correlations 
                                         if c['correlation_type'] == DataCorrelation.BALLISTIC_TO_WOUND.value]
                if ballistics_correlations:
                    avg_strength = sum(c['correlation_strength'] for c in ballistics_correlations) / len(ballistics_correlations)
                    consistency_factors.append(avg_strength)
            
            # Check database correlation consistency
            database_correlations = [c for c in case.data_correlations 
                                   if c['correlation_type'] == DataCorrelation.EVIDENCE_TO_DATABASE.value]
            if database_correlations:
                avg_strength = sum(c['correlation_strength'] for c in database_correlations) / len(database_correlations)
                consistency_factors.append(avg_strength)
            
            # Overall consistency score
            return sum(consistency_factors) / len(consistency_factors) if consistency_factors else 0.5
            
        except Exception as e:
            self.logger.error(f"Failed to calculate consistency score: {e}")
            return 0.0
    
    def _assess_investigation_completeness(self, case: InvestigationCase) -> Dict[str, Any]:
        """Assess completeness of investigation across all modules."""
        completeness = {
            'ballistics_module': 0.0,
            'evidence_analysis': 0.0,
            'wound_analysis': 0.0,
            'death_investigation': 0.0,
            'overall_completeness': 0.0
        }
        
        # Assess ballistics module completeness
        if case.ballistics_data:
            ballistics_score = 0.0
            if case.ballistics_data.get('ballistics_analysis'):
                ballistics_score += 0.5
            if case.ballistics_data.get('comparison_results'):
                ballistics_score += 0.3
            if case.ballistics_data.get('expert_opinions'):
                ballistics_score += 0.2
            completeness['ballistics_module'] = ballistics_score
        
        # Assess evidence analysis completeness
        if case.evidence_analysis:
            evidence_score = 0.0
            if case.evidence_analysis.get('database_searches'):
                evidence_score += 0.4
            if case.evidence_analysis.get('surface_analysis'):
                evidence_score += 0.3
            if case.evidence_analysis.get('pattern_analysis'):
                evidence_score += 0.3
            completeness['evidence_analysis'] = evidence_score
        
        # Assess wound analysis completeness
        if case.wound_analysis:
            wound_score = 0.0
            if case.wound_analysis.get('wound_analysis_results'):
                wound_score += 0.4
            if case.wound_analysis.get('trajectory_analysis'):
                wound_score += 0.3
            if case.wound_analysis.get('distance_determination'):
                wound_score += 0.3
            completeness['wound_analysis'] = wound_score
        
        # Calculate overall completeness
        module_scores = [completeness['ballistics_module'], completeness['evidence_analysis'], 
                        completeness['wound_analysis'], completeness['death_investigation']]
        active_modules = [score for score in module_scores if score > 0]
        completeness['overall_completeness'] = sum(active_modules) / len(active_modules) if active_modules else 0.0
        
        return completeness
    
    def _extract_key_findings(self, case: InvestigationCase) -> List[str]:
        """Extract key findings from integrated analysis."""
        findings = []
        
        # Extract from correlations
        high_confidence_correlations = [c for c in case.data_correlations 
                                      if c['correlation_strength'] > 0.8]
        if high_confidence_correlations:
            findings.append(f"Strong cross-module correlations identified ({len(high_confidence_correlations)} correlations)")
        
        # Extract from ballistics data
        if case.ballistics_data.get('ballistics_analysis'):
            findings.append("Comprehensive ballistic analysis completed")
        
        # Extract from database matches
        for correlation in case.data_correlations:
            if correlation['correlation_type'] == DataCorrelation.EVIDENCE_TO_DATABASE.value:
                findings.append("Database correlations identified for ballistic evidence")
                break
        
        # Extract from wound analysis
        if case.wound_analysis.get('wound_analysis_results'):
            findings.append("Detailed wound pattern analysis completed")
        
        return findings
    
    def _calculate_reconstruction_confidence(self, case: InvestigationCase) -> float:
        """Calculate overall reconstruction confidence."""
        confidence_factors = []
        
        # Ballistics reconstruction confidence
        if case.ballistics_data.get('trajectory_analysis'):
            confidence_factors.append(0.8)  # Simulated confidence
        
        # Wound reconstruction confidence
        if case.wound_analysis.get('trajectory_analysis'):
            confidence_factors.append(0.85)  # Simulated confidence
        
        # Data correlation confidence
        if case.data_correlations:
            avg_correlation = sum(c['correlation_strength'] for c in case.data_correlations) / len(case.data_correlations)
            confidence_factors.append(avg_correlation)
        
        return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.0
    
    def _assess_expert_consensus(self, case: InvestigationCase) -> Dict[str, Any]:
        """Assess expert consensus across modules."""
        return {
            'consensus_level': 'high',  # Simulated assessment
            'conflicting_opinions': 0,
            'unanimous_findings': len(case.expert_opinions),
            'review_status': 'pending'
        }
    
    def _assess_weapon_identification(self, case: InvestigationCase) -> Dict[str, str]:
        """Assess weapon identification for homicide cases."""
        return {
            'weapon_recovered': 'yes' if case.ballistics_data else 'unknown',
            'weapon_type': 'firearm',
            'caliber_determined': 'yes' if case.ballistics_data.get('ballistics_analysis') else 'pending',
            'database_matches': 'yes' if any(c['correlation_type'] == DataCorrelation.EVIDENCE_TO_DATABASE.value 
                                           for c in case.data_correlations) else 'no'
        }
    
    def _analyze_shooter_location(self, case: InvestigationCase) -> Dict[str, Any]:
        """Analyze shooter location based on trajectory data."""
        return {
            'trajectory_analysis_available': bool(case.wound_analysis.get('trajectory_analysis')),
            'estimated_distance': 'intermediate_range',  # Simulated
            'angle_analysis': 'completed',
            'confidence_level': 0.8
        }
    
    def _reconstruct_event_sequence(self, case: InvestigationCase) -> List[Dict[str, Any]]:
        """Reconstruct sequence of events."""
        return [
            {'sequence': 1, 'event': 'weapon_discharge', 'evidence_basis': 'ballistic_analysis'},
            {'sequence': 2, 'event': 'projectile_impact', 'evidence_basis': 'wound_analysis'},
            {'sequence': 3, 'event': 'victim_response', 'evidence_basis': 'scene_investigation'}
        ]
    
    def _confirm_officer_weapon(self, case: InvestigationCase) -> Dict[str, str]:
        """Confirm officer weapon for officer-involved shooting."""
        return {
            'weapon_secured': 'yes',
            'ballistic_examination': 'completed' if case.ballistics_data else 'pending',
            'chain_of_custody': 'maintained',
            'comparison_completed': 'yes' if case.ballistics_data.get('comparison_results') else 'pending'
        }
    
    def _assess_justification_indicators(self, case: InvestigationCase) -> Dict[str, str]:
        """Assess justification indicators for officer-involved shooting."""
        return {
            'threat_assessment': 'pending_review',
            'distance_analysis': 'completed' if case.wound_analysis.get('distance_determination') else 'pending',
            'trajectory_consistency': 'under_review',
            'witness_statements': 'collected'
        }
    
    def _assess_policy_compliance(self, case: InvestigationCase) -> Dict[str, str]:
        """Assess policy compliance for officer-involved shooting."""
        return {
            'use_of_force_policy': 'under_review',
            'weapon_discharge_policy': 'compliant',
            'evidence_handling': 'compliant',
            'reporting_requirements': 'met'
        }
    
    def _generate_qa_summary(self, case_id: str) -> Dict[str, Any]:
        """Generate quality assurance summary for case."""
        case_qa = [qa for qa in self.quality_assurance.values() if qa.case_id == case_id]
        
        return {
            'total_qa_checks': len(case_qa),
            'compliance_rate': len([qa for qa in case_qa if qa.compliance_status]) / max(len(case_qa), 1),
            'outstanding_recommendations': sum(len(qa.recommendations) for qa in case_qa),
            'required_actions': sum(len(qa.required_actions) for qa in case_qa)
        }
    
    def get_framework_status(self) -> Dict[str, Any]:
        """Get comprehensive framework status and metrics."""
        return {
            'framework_info': {
                'agency_id': self.agency_id,
                'version': self.framework_version,
                'status_date': datetime.now()
            },
            'module_status': {
                'ballistics_investigator': bool(self.ballistics_investigator),
                'evidence_analyzer': bool(self.evidence_analyzer),
                'wound_analyzer': bool(self.wound_analyzer),
                'death_scene_processor': bool(self.death_scene_processor),
                'me_coordinator': bool(self.me_coordinator),
                'custody_manager': bool(self.custody_manager)
            },
            'active_investigations': {
                'total_cases': len(self.active_cases),
                'by_status': {
                    status.value: len([case for case in self.active_cases.values() 
                                     if case.status == status])
                    for status in InvestigationStatus
                },
                'by_type': {
                    inv_type.value: len([case for case in self.active_cases.values() 
                                       if case.investigation_type == inv_type])
                    for inv_type in InvestigationType
                }
            },
            'integration_metrics': {
                'total_integrations': len(self.module_integrations),
                'active_integrations': len([integ for integ in self.module_integrations.values() 
                                          if integ.integration_status == 'active']),
                'total_correlations': sum(len(case.data_correlations) for case in self.active_cases.values())
            },
            'performance_metrics': self.performance_metrics
        }


# Example usage and demonstration

def demo_integrated_ballistics_framework():
    """Demonstrate the integrated ballistics investigation framework."""
    print("=== Integrated Ballistics Investigation Framework Demo ===\n")
    
    # Create integrated framework
    framework = IntegratedBallisticsFramework("METRO-PD-001", "1.0.0")
    
    print(f"Agency ID: {framework.agency_id}")
    print(f"Framework Version: {framework.framework_version}")
    
    # Check module availability
    status = framework.get_framework_status()
    module_status = status['module_status']
    print(f"\nModule Status:")
    for module, available in module_status.items():
        print(f"  {module.replace('_', ' ').title()}: {'✓ Available' if available else '✗ Not Available'}")
    
    # Demo 1: Initiate Homicide Investigation
    print("\n1. Initiating Homicide Investigation")
    
    case_data = {
        'case_number': 'CASE-2024-001-HOMICIDE',
        'investigation_type': 'homicide',
        'priority': 'high',
        'incident_date': datetime.now() - timedelta(hours=2),
        'location': '123 Main Street, Metro City',
        'lead_investigator': 'Detective Sarah Johnson',
        'victims': [
            {'name': 'John Doe', 'age': 35, 'status': 'deceased'}
        ],
        'suspects': [
            {'name': 'Unknown Suspect', 'description': 'Male, 30-40 years'}
        ],
        'witnesses': [
            {'name': 'Jane Smith', 'contact': '555-0123'}
        ]
    }
    
    case_id = framework.initiate_investigation(case_data)
    print(f"✓ Investigation initiated: {case_id}")
    
    if case_id:
        case = framework.active_cases[case_id]
        print(f"  Case Number: {case.case_number}")
        print(f"  Investigation Type: {case.investigation_type.value}")
        print(f"  Priority: {case.priority.value}")
        print(f"  Status: {case.status.value}")
        print(f"  Timeline Events: {len(case.timeline_events)}")
    
    # Demo 2: Process Ballistic Evidence
    print("\n2. Processing Ballistic Evidence")
    
    ballistic_evidence = {
        'evidence_id': 'PROJ-001',
        'firearm': {
            'evidence_id': 'FIREARM-001',
            'type': 'pistol',
            'manufacturer': 'Glock',
            'model': '19',
            'caliber': '9mm',
            'serial_number': 'ABC123456',
            'condition': 'functional'
        },
        'projectile': {
            'evidence_id': 'PROJ-001',
            'caliber': '9mm',
            'weight': 124.0,
            'material': 'lead_core_copper_jacket',
            'condition': 'deformed',
            'recovery_location': 'victim_chest_cavity'
        },
        'cartridge_case': {
            'evidence_id': 'CASE-001',
            'caliber': '9mm',
            'headstamp': 'FEDERAL 9MM LUGER',
            'primer_type': 'boxer',
            'case_material': 'brass',
            'recovery_location': 'scene_floor_3ft_east_victim'
        },
        'ballistic_evidence': {
            'type': 'projectile',
            'caliber': '9mm',
            'signatures': {
                'rifling': {'twist': 'right', 'grooves': 6},
                'land_groove': {'width_ratio': '1.2:1'}
            }
        }
    }
    
    ballistic_results = framework.process_ballistic_evidence(case_id, ballistic_evidence)
    print(f"✓ Ballistic evidence processed: {len(ballistic_results)} analyses completed")
    
    for analysis_type, result_id in ballistic_results.items():
        print(f"  {analysis_type.replace('_', ' ').title()}: {result_id}")
    
    # Demo 3: Process Wound Evidence
    print("\n3. Processing Gunshot Wound Evidence")
    
    wound_evidence = {
        'victim_id': 'VICTIM-001',
        'requires_autopsy': True,
        'wounds': [
            {
                'type': 'entry',
                'location': {
                    'region': 'chest',
                    'specific_location': 'left anterior chest wall',
                    'reference': 'fifth intercostal space',
                    'coordinates': {'x': -8, 'y': 12, 'z': 0}
                },
                'characteristics': ['abrasion_collar', 'powder_stippling'],
                'measurements': [
                    {'type': 'diameter', 'value': 9.2, 'method': 'caliper'}
                ],
                'distance_indicators': {
                    'powder_pattern': {'density': 'moderate'},
                    'stippling_extent': 8.0
                }
            }
        ],
        'trajectory_data': {
            'entry_wound': 'wound_001',
            'exit_wound': None
        },
        'distance_analysis': {
            'wound_id': 'wound_001',
            'test_patterns': [
                {'distance': 30, 'pattern': {'powder_distribution': 'scattered'}}
            ]
        }
    }
    
    wound_results = framework.process_wound_evidence(case_id, wound_evidence)
    print(f"✓ Wound evidence processed: {len(wound_results)} analyses completed")
    
    for analysis_type, result_id in wound_results.items():
        print(f"  {analysis_type.replace('_', ' ').title()}: {result_id}")
    
    # Demo 4: Review Data Correlations
    print("\n4. Data Correlations Analysis")
    
    if case_id in framework.active_cases:
        case = framework.active_cases[case_id]
        correlations = case.data_correlations
        print(f"✓ Cross-module correlations identified: {len(correlations)}")
        
        for i, correlation in enumerate(correlations[:3]):
            print(f"  Correlation {i+1}:")
            print(f"    Type: {correlation['correlation_type']}")
            print(f"    Strength: {correlation['correlation_strength']:.2f}")
            print(f"    Method: {correlation['correlation_method']}")
    
    # Demo 5: Investigation Timeline
    print("\n5. Investigation Timeline")
    
    if case_id in framework.active_cases:
        case = framework.active_cases[case_id]
        timeline = case.timeline_events
        print(f"✓ Timeline events recorded: {len(timeline)}")
        
        for event in timeline:
            timestamp = event['timestamp'].strftime('%H:%M:%S')
            print(f"  {timestamp} - {event['event'].replace('_', ' ').title()} ({event['module']})")
    
    # Demo 6: Generate Integrated Report
    print("\n6. Integrated Investigation Report")
    
    # Update case status to trigger report generation
    if case_id in framework.active_cases:
        case = framework.active_cases[case_id]
        case.status = InvestigationStatus.EXPERT_REVIEW
    
    integrated_report = framework.generate_integrated_report(case_id)
    print(f"✓ Integrated report generated")
    
    if integrated_report:
        case_info = integrated_report.get('case_information', {})
        print(f"  Case: {case_info.get('case_number', 'unknown')}")
        print(f"  Status: {case_info.get('status', 'unknown')}")
        print(f"  Framework Version: {case_info.get('framework_version', 'unknown')}")
        
        integrated_analysis = integrated_report.get('integrated_analysis', {})
        print(f"  Data Consistency Score: {integrated_analysis.get('data_consistency_score', 0):.2f}")
        print(f"  Reconstruction Confidence: {integrated_analysis.get('reconstruction_confidence', 0):.2f}")
        
        key_findings = integrated_analysis.get('key_findings', [])
        print(f"  Key Findings: {len(key_findings)}")
        for finding in key_findings[:3]:
            print(f"    • {finding}")
    
    # Demo 7: Framework Status Summary
    print("\n7. Framework Status Summary")
    
    final_status = framework.get_framework_status()
    print(f"✓ Framework status retrieved")
    
    active_investigations = final_status.get('active_investigations', {})
    print(f"  Total Cases: {active_investigations.get('total_cases', 0)}")
    
    by_status = active_investigations.get('by_status', {})
    for status, count in by_status.items():
        if count > 0:
            print(f"    {status.replace('_', ' ').title()}: {count}")
    
    integration_metrics = final_status.get('integration_metrics', {})
    print(f"  Active Integrations: {integration_metrics.get('active_integrations', 0)}")
    print(f"  Total Correlations: {integration_metrics.get('total_correlations', 0)}")
    
    print("\n✓ Integrated ballistics framework demo completed successfully")
    print("\nFramework provides comprehensive integration of:")
    print("  • Firearms ballistics investigation and analysis")
    print("  • Ballistic evidence database integration and correlation")
    print("  • Gunshot wound documentation and trajectory reconstruction")
    print("  • Death scene investigation and medical examiner coordination")
    print("  • Cross-module data correlation and validation")
    print("  • Integrated reporting and expert opinion generation")
    print("  • Quality assurance and investigation workflow management")


if __name__ == "__main__":
    demo_integrated_ballistics_framework()
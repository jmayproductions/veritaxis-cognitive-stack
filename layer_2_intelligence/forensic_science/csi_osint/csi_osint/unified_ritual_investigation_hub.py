"""
Unified Ritual Investigation Hub
=================================

Master integration system coordinating ritual crime investigation capabilities
with existing CSI/OSINT modules. Provides unified interface for ritual murder
investigations leveraging homicide investigation, serial predator analysis,
psychological reasoning, and specialized ritual crime frameworks.

Integration Architecture:
- Ritual Crime Investigation Core
- Occult Behavioral Analysis
- Homicide Investigation (Modules 137-140)
- Serial Predator Investigation
- Death Investigation Framework
- Psychological Reasoning (CSI Integration)
- Evidence Analysis Systems
- Witness Interrogation

Core Capabilities:
- Unified case management for ritual crimes
- Cross-module evidence correlation
- Integrated behavioral profiling
- Comprehensive threat assessment
- Multi-disciplinary investigation coordination
- Expert consultation management
- Specialized reporting and documentation

Author: Veritaxis Framework
Date: November 4, 2025
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import json

# Import ritual investigation modules
from .ritual_crime_investigation_core import (
    RitualCrimeInvestigator,
    RitualCrimeType,
    RitualEvidenceType,
    SymbolicSystem,
    RitualInvestigationPhase
)

from .occult_behavioral_analysis import (
    OccultBehavioralAnalyzer,
    CultLeadershipType,
    RadicalizationStage,
    MotivationalDriver
)

# Import existing investigation modules
try:
    from ..homicide_investigation import (
        HomicideInvestigation,
        create_homicide_investigation,
        MannerOfDeath,
        CauseOfDeath
    )
    HOMICIDE_AVAILABLE = True
except ImportError:
    HOMICIDE_AVAILABLE = False

try:
    from .serial_predator_investigation import SerialPredatorInvestigator
    SERIAL_PREDATOR_AVAILABLE = True
except ImportError:
    SERIAL_PREDATOR_AVAILABLE = False

try:
    from .death_investigation_framework import DeathInvestigationFramework
    DEATH_INVESTIGATION_AVAILABLE = True
except ImportError:
    DEATH_INVESTIGATION_AVAILABLE = False

try:
    from .psychological_reasoning import PsychologicalProfile
    PSYCHOLOGICAL_REASONING_AVAILABLE = True
except ImportError:
    PSYCHOLOGICAL_REASONING_AVAILABLE = False


# ============================================================================
# ENUMERATIONS
# ============================================================================

class InvestigationComplexity(Enum):
    """Complexity levels for ritual investigations"""
    SIMPLE_ISOLATED = "simple_isolated"
    MODERATE_NETWORKED = "moderate_networked"
    COMPLEX_SERIAL = "complex_serial"
    EXTREME_MASS_CASUALTY = "extreme_mass_casualty"


class IntegrationStatus(Enum):
    """Status of cross-module integration"""
    NOT_INTEGRATED = "not_integrated"
    PARTIAL_INTEGRATION = "partial_integration"
    FULL_INTEGRATION = "full_integration"


class CollaborationLevel(Enum):
    """Level of multi-agency collaboration"""
    SINGLE_AGENCY = "single_agency"
    LOCAL_COORDINATION = "local_coordination"
    REGIONAL_TASKFORCE = "regional_taskforce"
    NATIONAL_COORDINATION = "national_coordination"
    INTERNATIONAL_COOPERATION = "international_cooperation"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class UnifiedRitualCase:
    """Unified case management for ritual investigations"""
    unified_case_id: str
    primary_case_number: str
    
    # Case classification
    crime_type: RitualCrimeType
    complexity_level: InvestigationComplexity
    collaboration_level: CollaborationLevel
    
    # Module integration tracking
    ritual_investigation_id: Optional[str] = None
    homicide_investigation_id: Optional[str] = None
    serial_predator_investigation_id: Optional[str] = None
    death_investigation_id: Optional[str] = None
    
    # Integration status
    integration_status: IntegrationStatus = IntegrationStatus.NOT_INTEGRATED
    active_modules: List[str] = field(default_factory=list)
    
    # Investigation team
    lead_investigator: str = ""
    behavioral_analyst: str = ""
    forensic_pathologist: str = ""
    religious_expert: str = ""
    cultural_consultant: str = ""
    
    # Timeline
    case_opened: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    
    # Evidence correlation
    correlated_evidence_ids: List[str] = field(default_factory=list)
    cross_module_linkages: Dict[str, List[str]] = field(default_factory=dict)
    
    # Integrated findings
    unified_findings: List[Dict[str, Any]] = field(default_factory=list)
    threat_assessments: List[Dict[str, Any]] = field(default_factory=list)
    behavioral_profiles: List[Dict[str, Any]] = field(default_factory=list)
    
    # Recommendations
    investigation_priorities: List[str] = field(default_factory=list)
    resource_requirements: List[str] = field(default_factory=list)
    expert_consultations_needed: List[str] = field(default_factory=list)


@dataclass
class CrossModuleEvidence:
    """Evidence linking across multiple investigation modules"""
    cross_evidence_id: str
    unified_case_id: str
    
    # Source modules
    source_modules: List[str] = field(default_factory=list)
    evidence_ids_by_module: Dict[str, str] = field(default_factory=dict)
    
    # Evidence type mapping
    ritual_evidence_type: Optional[str] = None
    homicide_evidence_type: Optional[str] = None
    forensic_evidence_type: Optional[str] = None
    
    # Analysis correlation
    symbolic_significance: str = ""
    forensic_findings: str = ""
    behavioral_implications: str = ""
    
    # Integration value
    correlation_confidence: float = 0.0  # 0.0-1.0
    investigative_priority: str = ""  # low, medium, high, critical


@dataclass
class IntegratedBehavioralProfile:
    """Integrated behavioral profile combining multiple analysis systems"""
    profile_id: str
    subject_id: str
    unified_case_id: str
    
    # Component profiles
    ritual_motivation_profile: Optional[Dict[str, Any]] = None
    psychological_reasoning_profile: Optional[Dict[str, Any]] = None
    serial_predator_profile: Optional[Dict[str, Any]] = None
    radicalization_assessment: Optional[Dict[str, Any]] = None
    
    # Integrated assessment
    composite_threat_score: float = 0.0  # 0.0-1.0
    primary_behavioral_drivers: List[str] = field(default_factory=list)
    intervention_strategies: List[str] = field(default_factory=list)
    
    # Prediction modeling
    violence_likelihood: float = 0.0  # 0.0-1.0
    recidivism_risk: float = 0.0  # 0.0-1.0
    escalation_trajectory: str = ""
    
    # Recommendations
    investigative_approach: List[str] = field(default_factory=list)
    interview_strategies: List[str] = field(default_factory=list)
    monitoring_requirements: List[str] = field(default_factory=list)


@dataclass
class ExpertConsultation:
    """Expert consultation tracking"""
    consultation_id: str
    unified_case_id: str
    
    # Expert information
    expert_name: str
    expert_specialization: str
    expert_credentials: str = ""
    
    # Consultation details
    consultation_date: datetime = field(default_factory=datetime.now)
    consultation_type: str = ""  # symbolic analysis, cultural context, forensic pathology
    questions_posed: List[str] = field(default_factory=list)
    
    # Expert findings
    analysis_provided: str = ""
    symbolic_interpretations: List[Dict[str, str]] = field(default_factory=list)
    cultural_context: str = ""
    recommendations: List[str] = field(default_factory=list)
    
    # References
    academic_references: List[str] = field(default_factory=list)
    case_precedents: List[str] = field(default_factory=list)
    
    # Follow-up
    follow_up_required: bool = False
    follow_up_questions: List[str] = field(default_factory=list)


# ============================================================================
# UNIFIED INVESTIGATION HUB
# ============================================================================

class UnifiedRitualInvestigationHub:
    """
    Master coordination system for ritual crime investigations
    
    Integrates specialized ritual investigation capabilities with existing
    CSI/OSINT modules to provide comprehensive investigation management.
    """
    
    def __init__(self, jurisdiction: str = "Multi-Jurisdictional"):
        self.jurisdiction = jurisdiction
        self.unified_cases: Dict[str, UnifiedRitualCase] = {}
        self.cross_module_evidence: Dict[str, CrossModuleEvidence] = {}
        self.integrated_profiles: Dict[str, IntegratedBehavioralProfile] = {}
        self.expert_consultations: Dict[str, ExpertConsultation] = {}
        
        # Initialize component systems
        self.ritual_investigator = RitualCrimeInvestigator()
        self.behavioral_analyzer = OccultBehavioralAnalyzer()
        
        # Optional module instances
        self.homicide_investigator = None
        self.serial_predator_investigator = None
        self.death_investigator = None
        
        self.logger = logging.getLogger('UnifiedRitualInvestigationHub')
        self._initialize_integration_capabilities()
    
    def _initialize_integration_capabilities(self):
        """Initialize integration with available modules"""
        self.available_integrations = {
            'ritual_investigation': True,
            'behavioral_analysis': True,
            'homicide_investigation': HOMICIDE_AVAILABLE,
            'serial_predator': SERIAL_PREDATOR_AVAILABLE,
            'death_investigation': DEATH_INVESTIGATION_AVAILABLE,
            'psychological_reasoning': PSYCHOLOGICAL_REASONING_AVAILABLE
        }
        
        active_count = sum(1 for v in self.available_integrations.values() if v)
        self.logger.info(f"Initialized with {active_count}/6 modules available")
    
    def create_unified_investigation(
        self,
        case_number: str,
        crime_type: RitualCrimeType,
        lead_investigator: str,
        complexity_level: InvestigationComplexity
    ) -> UnifiedRitualCase:
        """Create unified ritual crime investigation"""
        
        unified_case_id = f"UNIFIED-RITUAL-{datetime.now().strftime('%Y%m%d')}-{len(self.unified_cases) + 1:04d}"
        
        unified_case = UnifiedRitualCase(
            unified_case_id=unified_case_id,
            primary_case_number=case_number,
            crime_type=crime_type,
            complexity_level=complexity_level,
            collaboration_level=CollaborationLevel.SINGLE_AGENCY,
            lead_investigator=lead_investigator
        )
        
        # Create ritual investigation
        ritual_investigation = self.ritual_investigator.create_investigation(
            case_number=case_number,
            crime_type=crime_type,
            lead_investigator=lead_investigator
        )
        
        unified_case.ritual_investigation_id = ritual_investigation.case_id
        unified_case.active_modules.append('ritual_investigation')
        
        # Create homicide investigation if available and applicable
        if HOMICIDE_AVAILABLE and crime_type in [
            RitualCrimeType.SACRIFICIAL_HOMICIDE,
            RitualCrimeType.OCCULT_MURDER,
            RitualCrimeType.CULT_VIOLENCE
        ]:
            # Note: Would create homicide investigation here
            unified_case.active_modules.append('homicide_investigation')
        
        # Determine integration status
        if len(unified_case.active_modules) >= 3:
            unified_case.integration_status = IntegrationStatus.FULL_INTEGRATION
        elif len(unified_case.active_modules) >= 2:
            unified_case.integration_status = IntegrationStatus.PARTIAL_INTEGRATION
        
        self.unified_cases[unified_case_id] = unified_case
        self.logger.info(f"Created unified ritual investigation: {unified_case_id}")
        
        return unified_case
    
    def add_cross_module_evidence(
        self,
        unified_case_id: str,
        evidence_description: str,
        source_modules: List[str],
        evidence_mappings: Dict[str, str]
    ) -> CrossModuleEvidence:
        """Add evidence that spans multiple investigation modules"""
        
        if unified_case_id not in self.unified_cases:
            raise ValueError(f"Unified case {unified_case_id} not found")
        
        cross_evidence_id = f"CROSS-EV-{datetime.now().strftime('%Y%m%d%H%M%S')}-{len(self.cross_module_evidence) + 1:04d}"
        
        cross_evidence = CrossModuleEvidence(
            cross_evidence_id=cross_evidence_id,
            unified_case_id=unified_case_id,
            source_modules=source_modules,
            evidence_ids_by_module=evidence_mappings
        )
        
        # Calculate correlation confidence based on number of corroborating sources
        cross_evidence.correlation_confidence = min(1.0, len(source_modules) * 0.25)
        
        self.cross_module_evidence[cross_evidence_id] = cross_evidence
        self.unified_cases[unified_case_id].correlated_evidence_ids.append(cross_evidence_id)
        
        self.logger.info(f"Added cross-module evidence {cross_evidence_id} to case {unified_case_id}")
        
        return cross_evidence
    
    def create_integrated_behavioral_profile(
        self,
        unified_case_id: str,
        subject_id: str,
        profile_components: Dict[str, Any]
    ) -> IntegratedBehavioralProfile:
        """Create integrated behavioral profile combining multiple analysis systems"""
        
        if unified_case_id not in self.unified_cases:
            raise ValueError(f"Unified case {unified_case_id} not found")
        
        profile_id = f"INTEG-PROF-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        profile = IntegratedBehavioralProfile(
            profile_id=profile_id,
            subject_id=subject_id,
            unified_case_id=unified_case_id
        )
        
        # Integrate component profiles
        profile.ritual_motivation_profile = profile_components.get('ritual_motivation')
        profile.psychological_reasoning_profile = profile_components.get('psychological')
        profile.radicalization_assessment = profile_components.get('radicalization')
        
        # Calculate composite threat score
        threat_scores = []
        
        if profile.ritual_motivation_profile:
            threat_scores.append(profile.ritual_motivation_profile.get('violence_likelihood', 0.5))
        
        if profile.radicalization_assessment:
            threat_scores.append(profile.radicalization_assessment.get('violence_risk', 0.5))
        
        if threat_scores:
            profile.composite_threat_score = sum(threat_scores) / len(threat_scores)
        
        # Generate recommendations
        if profile.composite_threat_score >= 0.7:
            profile.investigative_approach.append("High-priority surveillance")
            profile.investigative_approach.append("Immediate threat assessment")
            profile.monitoring_requirements.append("24/7 monitoring required")
        
        self.integrated_profiles[profile_id] = profile
        self.unified_cases[unified_case_id].behavioral_profiles.append({
            'profile_id': profile_id,
            'subject_id': subject_id,
            'threat_score': profile.composite_threat_score
        })
        
        self.logger.info(f"Created integrated behavioral profile {profile_id}")
        
        return profile
    
    def request_expert_consultation(
        self,
        unified_case_id: str,
        expert_name: str,
        expert_specialization: str,
        consultation_type: str,
        questions: List[str]
    ) -> ExpertConsultation:
        """Request expert consultation for case"""
        
        if unified_case_id not in self.unified_cases:
            raise ValueError(f"Unified case {unified_case_id} not found")
        
        consultation_id = f"CONSULT-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        consultation = ExpertConsultation(
            consultation_id=consultation_id,
            unified_case_id=unified_case_id,
            expert_name=expert_name,
            expert_specialization=expert_specialization,
            consultation_type=consultation_type,
            questions_posed=questions
        )
        
        self.expert_consultations[consultation_id] = consultation
        self.unified_cases[unified_case_id].expert_consultations_needed.append(consultation_type)
        
        self.logger.info(f"Requested expert consultation {consultation_id} for case {unified_case_id}")
        
        return consultation
    
    def correlate_investigation_findings(
        self,
        unified_case_id: str
    ) -> Dict[str, Any]:
        """Correlate findings across all active investigation modules"""
        
        if unified_case_id not in self.unified_cases:
            raise ValueError(f"Unified case {unified_case_id} not found")
        
        unified_case = self.unified_cases[unified_case_id]
        
        correlation = {
            'unified_case_id': unified_case_id,
            'active_modules': unified_case.active_modules,
            'integration_status': unified_case.integration_status.value,
            'findings_by_module': {},
            'correlated_findings': [],
            'threat_assessment': {},
            'recommendations': []
        }
        
        # Gather findings from ritual investigation
        if unified_case.ritual_investigation_id:
            ritual_report = self.ritual_investigator.generate_investigation_report(
                unified_case.ritual_investigation_id
            )
            correlation['findings_by_module']['ritual_investigation'] = ritual_report
        
        # Gather behavioral analysis findings
        behavioral_profiles = [
            self.behavioral_analyzer.generate_behavioral_assessment_report(bp['subject_id'])
            for bp in unified_case.behavioral_profiles
        ]
        
        if behavioral_profiles:
            correlation['findings_by_module']['behavioral_analysis'] = behavioral_profiles
        
        # Cross-correlate findings
        if unified_case.cross_module_linkages:
            correlation['correlated_findings'] = [
                {
                    'evidence_id': cev_id,
                    'correlation': self.cross_module_evidence[cev_id].__dict__
                }
                for cev_id in unified_case.correlated_evidence_ids
                if cev_id in self.cross_module_evidence
            ]
        
        # Aggregate threat assessment
        threat_scores = [bp['threat_score'] for bp in unified_case.behavioral_profiles]
        if threat_scores:
            correlation['threat_assessment'] = {
                'average_threat_score': sum(threat_scores) / len(threat_scores),
                'maximum_threat_score': max(threat_scores),
                'threat_distribution': {
                    'extreme': sum(1 for s in threat_scores if s >= 0.8),
                    'high': sum(1 for s in threat_scores if 0.6 <= s < 0.8),
                    'moderate': sum(1 for s in threat_scores if 0.4 <= s < 0.6),
                    'low': sum(1 for s in threat_scores if s < 0.4)
                }
            }
        
        # Generate integrated recommendations
        if correlation['threat_assessment'].get('average_threat_score', 0) >= 0.7:
            correlation['recommendations'].extend([
                "Implement enhanced surveillance protocols",
                "Coordinate with federal law enforcement",
                "Prepare mass casualty prevention measures",
                "Activate crisis intervention team"
            ])
        
        return correlation
    
    def generate_unified_investigation_report(
        self,
        unified_case_id: str,
        include_expert_consultations: bool = True
    ) -> Dict[str, Any]:
        """Generate comprehensive unified investigation report"""
        
        if unified_case_id not in self.unified_cases:
            raise ValueError(f"Unified case {unified_case_id} not found")
        
        unified_case = self.unified_cases[unified_case_id]
        
        report = {
            'report_generated': datetime.now().isoformat(),
            'unified_case_id': unified_case_id,
            'primary_case_number': unified_case.primary_case_number,
            
            'case_classification': {
                'crime_type': unified_case.crime_type.value,
                'complexity_level': unified_case.complexity_level.value,
                'collaboration_level': unified_case.collaboration_level.value
            },
            
            'investigation_team': {
                'lead_investigator': unified_case.lead_investigator,
                'behavioral_analyst': unified_case.behavioral_analyst,
                'forensic_pathologist': unified_case.forensic_pathologist,
                'religious_expert': unified_case.religious_expert,
                'cultural_consultant': unified_case.cultural_consultant
            },
            
            'integration_status': {
                'status': unified_case.integration_status.value,
                'active_modules': unified_case.active_modules,
                'available_integrations': self.available_integrations
            },
            
            'timeline': {
                'case_opened': unified_case.case_opened.isoformat(),
                'last_updated': unified_case.last_updated.isoformat(),
                'investigation_duration': str(datetime.now() - unified_case.case_opened)
            },
            
            'evidence_correlation': {
                'total_correlated_evidence': len(unified_case.correlated_evidence_ids),
                'cross_module_linkages': unified_case.cross_module_linkages
            },
            
            'behavioral_assessment': {
                'profiles_created': len(unified_case.behavioral_profiles),
                'threat_assessments': unified_case.threat_assessments
            },
            
            'investigation_priorities': unified_case.investigation_priorities,
            'resource_requirements': unified_case.resource_requirements
        }
        
        # Include expert consultations if requested
        if include_expert_consultations:
            relevant_consultations = [
                {
                    'consultation_id': cons_id,
                    'expert': cons.expert_name,
                    'specialization': cons.expert_specialization,
                    'date': cons.consultation_date.isoformat(),
                    'type': cons.consultation_type,
                    'recommendations': cons.recommendations
                }
                for cons_id, cons in self.expert_consultations.items()
                if cons.unified_case_id == unified_case_id
            ]
            
            report['expert_consultations'] = relevant_consultations
        
        # Include correlated findings
        report['correlated_findings'] = self.correlate_investigation_findings(unified_case_id)
        
        return report
    
    def export_case_data(
        self,
        unified_case_id: str,
        output_path: Path
    ) -> bool:
        """Export complete case data for archival/sharing"""
        
        try:
            report = self.generate_unified_investigation_report(
                unified_case_id,
                include_expert_consultations=True
            )
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, default=str)
            
            self.logger.info(f"Exported case {unified_case_id} to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to export case {unified_case_id}: {e}")
            return False


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_unified_ritual_investigation(
    case_number: str,
    crime_type: RitualCrimeType,
    lead_investigator: str,
    complexity_level: InvestigationComplexity = InvestigationComplexity.MODERATE_NETWORKED,
    jurisdiction: str = "Multi-Jurisdictional"
) -> Tuple[UnifiedRitualInvestigationHub, UnifiedRitualCase]:
    """Helper function to create unified ritual investigation"""
    
    hub = UnifiedRitualInvestigationHub(jurisdiction=jurisdiction)
    unified_case = hub.create_unified_investigation(
        case_number=case_number,
        crime_type=crime_type,
        lead_investigator=lead_investigator,
        complexity_level=complexity_level
    )
    
    return hub, unified_case


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    # Enumerations
    'InvestigationComplexity',
    'IntegrationStatus',
    'CollaborationLevel',
    
    # Data Classes
    'UnifiedRitualCase',
    'CrossModuleEvidence',
    'IntegratedBehavioralProfile',
    'ExpertConsultation',
    
    # Core System
    'UnifiedRitualInvestigationHub',
    
    # Helper Functions
    'create_unified_ritual_investigation'
]

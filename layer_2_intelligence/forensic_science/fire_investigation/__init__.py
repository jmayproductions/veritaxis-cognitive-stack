"""
Fire Investigation Module System
==================================

Comprehensive fire and arson investigation framework based on NFPA 921 standards.

Modules (9):
1. investigation_core - Fire investigation framework and case management
2. fire_science - Fire dynamics, burn patterns, heat flow analysis
3. arson_indicators - Arson detection, accelerants, incendiary devices
4. evidence_analysis - Evidence management, lab analysis, chain of custody
5. witness_interview - Witness management, statement analysis, timeline validation
6. electrical_mechanical - Electrical failures, appliances, HVAC analysis
7. scene_documentation - Photography, diagrams, report generation
8. insurance_fraud - Fraud detection, claim analysis, financial motive
9. explosion_bombing - Explosion investigation, blast analysis, IED examination

Standards Compliance:
- NFPA 921: Guide for Fire and Explosion Investigations
- NFPA 1033: Standard for Professional Qualifications for Fire Investigator
- ASTM E1618: Standard Test Method for Ignitable Liquid Residues
- NIJ: Guide for Explosion and Bombing Scene Investigation
- ATF: Arson and Explosives Incidents

Author: Veritaxis Framework
Date: November 2, 2025
"""

# Core investigation framework
from .investigation_core import (
    FireInvestigation,
    FireScene,
    SceneManager,
    OriginCause,
    AreaOfOrigin,
    PointOfOrigin,
    InvestigationStatus,
    FireClassification,
    OccupancyType,
    CauseCategory,
    create_structure_fire_investigation,
    create_vehicle_fire_investigation
)

# Fire science and dynamics
from .fire_science import (
    BurnPatternAnalyzer,
    FlameSpreadAnalyzer,
    HeatFlowAnalyzer,
    VentilationAnalyzer,
    FireDynamicsCalculator,
    BurnPattern,
    BurnPatternType,
    FlameSpreadMode,
    VentilationCondition
)

# Arson indicators and detection
from .arson_indicators import (
    ArsonIndicatorDetector,
    AccelerantDetector,
    IncendiaryDeviceAnalyzer,
    MotiveAnalyzer,
    ArsonIndicator,
    AccelerantPattern,
    IncendiaryDevice,
    IndicatorType,
    AccelerantType,
    MotiveCategory
)

# Evidence management and analysis
from .evidence_analysis import (
    FireEvidenceManager,
    PhysicalEvidence,
    AccelerantSample,
    LabAnalysisRequest,
    AccelerantAnalysis,
    ChainOfCustody,
    EvidenceType,
    AnalysisType,
    EvidenceStatus
)

# Witness interviews and statements
from .witness_interview import (
    WitnessManager,
    Witness,
    WitnessStatement,
    InterviewAnalyzer,
    StatementConsistencyChecker,
    TimelineValidator,
    TimelineEvent,
    WitnessType,
    StatementReliability
)

# Electrical and mechanical analysis
from .electrical_mechanical import (
    ElectricalFailureAnalyzer,
    ApplianceAnalyzer,
    HVACAnalyzer,
    WiringInspector,
    ElectricalComponent,
    WiringSegment,
    FailureMode,
    WiringType,
    ApplianceType
)

# Scene documentation
from .scene_documentation import (
    SceneDocumentor,
    PhotoDocumentation,
    DiagramGenerator,
    ReportGenerator,
    Photograph,
    SceneDiagram,
    PhotoType,
    DiagramType,
    ReportSection
)

# Insurance fraud detection
from .insurance_fraud import (
    InsuranceFraudDetector,
    ClaimAnalyzer,
    FinancialMotiveAnalyzer,
    InsurancePolicy,
    InsuranceClaim,
    FraudIndicator,
    FraudIndicatorType,
    ClaimStatus
)

# Explosion and bombing investigation
from .explosion_bombing import (
    ExplosionSceneAnalyzer,
    FragmentationAnalyzer,
    IEDExaminer,
    PostBlastInvestigation,
    BlastSeat,
    BlastPattern,
    ExplosiveResidue,
    IEDAnalysis,
    ExplosionType,
    ExplosiveMaterial,
    BlastEffect,
    IEDComponent
)


__all__ = [
    # Core
    "FireInvestigation",
    "FireScene",
    "SceneManager",
    "OriginCause",
    "AreaOfOrigin",
    "PointOfOrigin",
    "InvestigationStatus",
    "FireClassification",
    "OccupancyType",
    "CauseCategory",
    "create_structure_fire_investigation",
    "create_vehicle_fire_investigation",
    
    # Fire Science
    "BurnPatternAnalyzer",
    "FlameSpreadAnalyzer",
    "HeatFlowAnalyzer",
    "VentilationAnalyzer",
    "FireDynamicsCalculator",
    "BurnPattern",
    "BurnPatternType",
    "FlameSpreadMode",
    "VentilationCondition",
    
    # Arson
    "ArsonIndicatorDetector",
    "AccelerantDetector",
    "IncendiaryDeviceAnalyzer",
    "MotiveAnalyzer",
    "ArsonIndicator",
    "AccelerantPattern",
    "IncendiaryDevice",
    "IndicatorType",
    "AccelerantType",
    "MotiveCategory",
    
    # Evidence
    "FireEvidenceManager",
    "PhysicalEvidence",
    "AccelerantSample",
    "LabAnalysisRequest",
    "AccelerantAnalysis",
    "ChainOfCustody",
    "EvidenceType",
    "AnalysisType",
    "EvidenceStatus",
    
    # Witnesses
    "WitnessManager",
    "Witness",
    "WitnessStatement",
    "InterviewAnalyzer",
    "StatementConsistencyChecker",
    "TimelineValidator",
    "TimelineEvent",
    "WitnessType",
    "StatementReliability",
    
    # Electrical/Mechanical
    "ElectricalFailureAnalyzer",
    "ApplianceAnalyzer",
    "HVACAnalyzer",
    "WiringInspector",
    "ElectricalComponent",
    "WiringSegment",
    "FailureMode",
    "WiringType",
    "ApplianceType",
    
    # Documentation
    "SceneDocumentor",
    "PhotoDocumentation",
    "DiagramGenerator",
    "ReportGenerator",
    "Photograph",
    "SceneDiagram",
    "PhotoType",
    "DiagramType",
    "ReportSection",
    
    # Insurance Fraud
    "InsuranceFraudDetector",
    "ClaimAnalyzer",
    "FinancialMotiveAnalyzer",
    "InsurancePolicy",
    "InsuranceClaim",
    "FraudIndicator",
    "FraudIndicatorType",
    
    # Explosion and Bombing Investigation
    "ExplosionSceneAnalyzer",
    "FragmentationAnalyzer",
    "IEDExaminer",
    "PostBlastInvestigation",
    "BlastSeat",
    "BlastPattern",
    "ExplosiveResidue",
    "IEDAnalysis",
    "ExplosionType",
    "ExplosiveMaterial",
    "BlastEffect",
    "IEDComponent",
    "ClaimStatus",
]

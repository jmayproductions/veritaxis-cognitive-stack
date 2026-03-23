"""
CSI OSINT Integration Framework

Comprehensive Crime Scene Investigation and Open Source Intelligence Integration
Based on standard CSI practices from "Practice of CSI" and other forensic methodologies.

This module integrates traditional crime scene investigation techniques with modern
OSINT capabilities for comprehensive digital and physical evidence analysis.

Modules:
    - csi_core: Enhanced CSI coordination and management
    - digital_evidence: Digital forensics and cyber evidence collection
    - osint_integration: Social media, public records, digital footprint analysis
    - advanced_documentation: AI-enhanced documentation and reporting
    - evidence_correlation: Cross-platform evidence correlation and analysis
    - case_intelligence: Automated case building and intelligence analysis
    - legal_compliance: Chain of custody and legal documentation systems
    - fingerprint_analysis: Comprehensive fingerprint analysis with ACE-V methodology
    - private_investigation: Professional private investigation framework with surveillance,
      background checks, digital investigation, legal compliance, case management, and
      interview techniques
    - psychological_reasoning: Comprehensive psychological reasoning framework based on
      "Reasoning in Psychopathology" by Cardella & Gangemi (2024) for behavioral analysis,
      credibility assessment, and investigative psychology
    - death_scene_investigation: Systematic death scene processing and body examination
    - medical_examiner_coordination: ME office integration and autopsy management
    - evidence_chain_custody: Complete evidence tracking and legal compliance
    - death_investigation_framework: Master coordination and workflow orchestration

Total Components: 400+ specialized CSI-OSINT tools including advanced fingerprint analysis,
comprehensive private investigation capabilities, psychological reasoning framework, and
complete death investigation system based on "Handbook For Death Scene Investigators"
"""

# Core CSI Framework
from .csi_core import (
    CSI_Commander,
    CSI_Team,
    CSI_Specialist,
    IncidentResponse,
    CrimeSceneProtocol,
    EvidenceCoordinator,
    CSI_Priority,
    ResponseLevel,
    SpecialistType,
    CommandStructure,
    CSI_Status
)

# Digital Evidence Collection
from .digital_evidence import (
    DigitalForensicsUnit,
    MobileDeviceAnalyzer,
    ComputerForensics,
    NetworkForensics,
    MemoryForensics,
    CloudForensics,
    CryptographicAnalysis,
    DigitalEvidenceType,
    ForensicTool,
    ExtractionMethod,
    AnalysisDepth,
    DataIntegrity,
    acquire_digital_evidence,
    analyze_mobile_device,
    extract_network_traffic
)

# OSINT Integration
from .osint_integration import (
    OSINT_Collector,
    SocialMediaAnalyzer,
    PublicRecordsSearch,
    GeolocationAnalysis,
    DigitalFootprintTracker,
    OpenSourceValidator,
    IntelligenceCorrelator,
    OSINT_Source,
    SocialPlatform,
    RecordType,
    GeospatialData,
    FootprintType,
    ValidationLevel,
    CorrelationMethod,
    collect_social_intelligence,
    analyze_digital_footprint,
    correlate_osint_evidence
)

# Advanced Documentation
from .advanced_documentation import (
    AI_DocumentationAssistant,
    SmartPhotoAnalysis,
    AutomaticReportGeneration,
    EvidenceTimeline,
    SceneReconstructor3D,
    VoiceTranscription,
    MultimodalAnalysis,
    DocumentationType,
    AnalysisConfidence,
    TimelineEvent,
    ReconstructionMethod,
    TranscriptionQuality,
    AnalysisType,
    generate_smart_report,
    create_3d_reconstruction,
    transcribe_interviews
)

# Evidence Correlation
from .evidence_correlation import (
    # Main correlation classes (5 exports)
    EvidenceCorrelation, PatternDetection, CrossPlatformLink, EvidenceCorrelator,
    CrossPlatformAnalyzer, PatternRecognition,
    
    # Enums (7 exports)
    CorrelationType, LinkStrength, PatternType, AnalysisScope,
    ConfidenceScore, SemanticSimilarity,
    
    # Utility functions (3 exports)
    correlate_evidence_sources, identify_patterns, analyze_relationships
)

# Case Intelligence
from .case_intelligence import (
    # Main intelligence classes (4 exports)
    ThreatAssessment, BehavioralAnalysis, IntelligenceAnalysis, CaseBuilder,
    
    # Enums (9 exports)
    ThreatLevel, IntelligenceType, AnalysisConfidence, CaseCategory,
    BehaviorPattern, IntelligenceGap, CasePriority,
    
    # Utility functions (4 exports)
    assess_threat_level, analyze_behavioral_patterns, 
    conduct_intelligence_analysis, build_case_package
)

# Legal Compliance
from .legal_compliance import (
    # Enums (7 exports)
    EvidenceState, LegalStandard, AdmissibilityFactor, ComplianceStatus,
    CourtReadiness, LegalJurisdiction,
    
    # Main compliance classes (5 exports)
    ChainOfCustodyEntry, ChainOfCustody, LegalDocumentation, CourtPreparation,
    ComplianceMonitor,
    
    # Utility functions (4 exports)
    create_chain_of_custody, assess_evidence_admissibility, 
    prepare_court_presentation, monitor_case_compliance
)

# Fingerprint Analysis Integration (103 exports total)
from .fingerprint_analysis import (
    # Ridge analysis components (18 exports)
    FingerprintCore, RidgePattern, Minutiae, SingularPoint, RidgeSegment, QualityMetrics,
    RidgeAnalyzer, PatternClassifier, MinutiaeExtractor, QualityAssessment,
    PatternType, MinutiaeType, QualityLevel, RidgeType, ExtractionMethod, AnalysisLevel,
    analyze_ridge_pattern, extract_minutiae, classify_pattern, assess_quality,
    
    # Fingerprint matching components (14 exports)  
    FingerprintMatcher, MatchResult, MinutiaeComparison, PatternMatcher, BiometricDatabase, MatchingEngine,
    FingerprintDatabase, DatabaseQuery, SearchResult,
    MatchingAlgorithm, MatchType, DatabaseType, SearchMode,
    compare_fingerprints, search_database, calculate_match_score, validate_match,
    
    # AFIS integration components (12 exports)
    AFIS_Connector, AutomatedSearch, CandidateList, MatchVerification,
    SearchTransaction, SubmissionRecord, ResponseHandler, 
    AFIS_Type, SearchType, ResponseStatus, VerificationLevel,
    submit_to_afis, process_afis_response, verify_afis_match, format_afis_query,
    
    # Pattern analysis components (13 exports)
    # Note: SingularPoint imported above, using different alias for pattern analysis
    RidgeCounter, FlowDirection, GeometricAnalysis, PatternAnalyzer,
    SingularType, CountingMethod, FlowType, GeometryType, PatternComplexity,
    analyze_patterns, detect_singular_points, count_ridges,
    
    # Image enhancement components (15 exports)
    EnhancementParameters, EnhancementResult, NoiseReducer, ContrastEnhancer, 
    RidgeClarifier, QualityAssessor, ImageEnhancer,
    EnhancementType, FilterType, QualityMetric, EnhancementLevel, ProcessingStage,
    enhance_fingerprint, reduce_noise, enhance_contrast, clarify_ridges, assess_image_quality,
    
    # Latent processing components (16 exports)
    LatentMetadata, LatentAssessment, LatentDetector, LatentIsolator, LatentProcessor,
    LatentType, SurfaceType, DetectionMethod, CompletionLevel,
    process_latent_prints, detect_latent_prints, isolate_latent_print, assess_latent_quality,
    
    # Expert analysis components (15 exports)
    ExaminerCredentials, AnalysisDocumentation, ComparisonResult, ExpertConclusion, 
    ExpertAnalyzer, ExpertReport,
    ACEVStage, ConclusionType, ConfidenceLevel, ExpertiseLevel, ReportType, QualityStandard,
    conduct_expert_examination, generate_expert_report, verify_expert_conclusion
)

# Private Investigation Framework (110 exports total)
from .private_investigation import (
    # Surveillance Operations (23 exports)
    SurveillanceTeam, SurveillanceOperation, PhysicalSurveillance, VehicleSurveillance,
    FootSurveillance, StaticSurveillance, MobileSurveillance, TechnicalSurveillance,
    CounterSurveillanceDetection, OperationalSecurity, SurveillanceEquipment,
    CommunicationSecurity, TeamCoordination, SurveillanceTarget, ObservationPost,
    SurveillanceRoute, CoverIdentity, SurveillanceLog, TargetProfile, EquipmentManager,
    SecurityProtocol, ThreatAssessment, FieldOperations,
    
    # Background Checks (25 exports)
    BackgroundInvestigation, EmploymentVerification, EducationVerification, CriminalHistory,
    CivilLitigation, FinancialInvestigation, CreditAnalysis, AssetSearch, SocialMediaIntelligence,
    PublicRecordsSearch, ProfessionalLicenseCheck, ReferenceVerification, IdentityVerification,
    ResidenceHistory, VehicleRegistration, PropertyOwnership, CorporateInvestigation,
    ReputationAnalysis, PersonalAssociates, OnlinePresenceAnalysis, DebtAnalysis,
    BankruptcySearch, LienSearch, JudgmentSearch, ComprehensiveProfile,
    
    # Digital Investigation (29 exports)
    ComputerForensics, HardDriveAnalysis, FileRecovery, MetadataAnalysis, TimelineAnalysis,
    DigitalEvidence, MobileForensics, PhoneExtraction, TextMessageAnalysis, CallLogAnalysis,
    LocationHistory, AppAnalysis, NetworkForensics, InternetHistory, EmailAnalysis,
    NetworkTrafficAnalysis, IPTracing, OnlineActivity, SocialMediaForensics, ProfileAnalysis,
    ConnectionMapping, ContentAnalysis, GeolocationAnalysis, ActivityPattern,
    CyberInvestigation, HackingAnalysis, MalwareAnalysis, PhishingInvestigation, CybercrimeDetection,
    
    # Legal Compliance (9 exports)
    LicensingRequirements, LegalBoundaries, EvidenceAdmissibility, PrivacyLawCompliance,
    EthicalGuidelines, DocumentationRequirements, ClientConfidentiality, RegulatoryCompliance,
    LegalRequirement,
    
    # Case Management (14 exports)
    CaseManager, ClientManager, TaskManager, BillingSystem, ProgressTracking, ReportGenerator,
    DocumentManager, QualityAssurance, CaseFile, Client, CaseStatus, CasePriority, ClientType,
    BillingMethod,
    
    # Interview Techniques (10 exports)
    InterviewPreparation, WitnessInterviewing, SubjectInterrogation, StatementAnalysis,
    BehavioralAnalysis, NonVerbalCommunication, DocumentationProtocols, EthicalInterviewPractices,
    InterviewSubject, InterviewRecord
)

# Psychological Reasoning Framework (30 exports total)
from .psychological_reasoning import (
    # Core Framework Components (10 exports)
    ReasoningStrategy, EmotionalState, CognitiveGoal, ReasoningContext, ReasoningPattern,
    PragmaticRationality, ReasoningStrategyAnalyzer, DisorderSpecificReasoning,
    AdvancedReasoningAnalyzer, TherapeuticReasoningMonitor,
    
    # Assessment Framework (5 exports)
    CognitiveProfile, AssessmentTask, AssessmentResult, CognitiveAssessmentBattery,
    CognitiveProfileBuilder,
    
    # Disorder-Specific Analysis (7 exports)
    DisorderProfile, AnxietyDisorderAnalyzer, OCDAnalyzer, DepressionAnalyzer,
    ParanoiaAnalyzer, DisorderAnalysisSystem, DisorderSpecificAnalyzer,
    
    # Social and Therapeutic (4 exports)
    SocialCognitionProfile, TherapeuticIntervention, SocialCognitionAnalyzer,
    TherapeuticReasoningSystem,
    
    # CSI OSINT Integration (4 exports)  
    PsychologicalProfile, CommunicationAnalysis, InvestigativePsychologySystem,
    create_csi_psychology_integration
)

__all__ = [
    # Core CSI (11)
    "CSI_Commander",
    "CSI_Team", 
    "CSI_Specialist",
    "IncidentResponse",
    "CrimeSceneProtocol",
    "EvidenceCoordinator",
    "CSI_Priority",
    "ResponseLevel",
    "SpecialistType", 
    "CommandStructure",
    "CSI_Status",
    
    # Digital Evidence (16)
    "DigitalForensicsUnit",
    "MobileDeviceAnalyzer",
    "ComputerForensics",
    "NetworkForensics",
    "MemoryForensics",
    "CloudForensics",
    "CryptographicAnalysis",
    "DigitalEvidenceType",
    "ForensicTool",
    "ExtractionMethod",
    "AnalysisDepth",
    "DataIntegrity",
    "acquire_digital_evidence",
    "analyze_mobile_device",
    "extract_network_traffic",
    
    # OSINT Integration (16)
    "OSINT_Collector",
    "SocialMediaAnalyzer",
    "PublicRecordsSearch",
    "GeolocationAnalysis",
    "DigitalFootprintTracker",
    "OpenSourceValidator",
    "IntelligenceCorrelator",
    "OSINT_Source",
    "SocialPlatform",
    "RecordType",
    "GeospatialData",
    "FootprintType",
    "ValidationLevel",
    "CorrelationMethod",
    "collect_social_intelligence",
    "analyze_digital_footprint",
    "correlate_osint_evidence",
    
    # Advanced Documentation (16)
    "AI_DocumentationAssistant",
    "SmartPhotoAnalysis",
    "AutomaticReportGeneration",
    "EvidenceTimeline",
    "SceneReconstructor3D",
    "VoiceTranscription",
    "MultimodalAnalysis",
    "DocumentationType",
    "AnalysisConfidence",
    "TimelineEvent",
    "ReconstructionMethod",
    "TranscriptionQuality",
    "AnalysisType",
    "generate_smart_report",
    "create_3d_reconstruction",
    "transcribe_interviews",
    
    # Evidence Correlation (16)
    "EvidenceCorrelator",
    "CrossPlatformAnalyzer",
    "PatternRecognition",
    "LinkAnalysis",
    "TemporalCorrelation",
    "GeospatialCorrelation",
    "SemanticAnalysis",
    "CorrelationType",
    "LinkStrength",
    "PatternType",
    "AnalysisScope",
    "ConfidenceScore",
    "SemanticSimilarity",
    "correlate_evidence_sources",
    "identify_patterns",
    "analyze_relationships",
    
    # Case Intelligence (16)
    "CaseBuilder",
    "IntelligenceAnalyst",
    "ThreatAssessment",
    "BehavioralAnalysis",
    "PredictiveAnalytics",
    "CaseTimeline",
    "EvidenceMatrix",
    "IntelligenceType",
    "ThreatLevel",
    "BehaviorPattern",
    "PredictionConfidence",
    "TimelineAccuracy",
    "MatrixWeight",
    "build_case_profile",
    "assess_threats",
    "predict_behavior",
    
    # Legal Compliance (16)
    "ChainOfCustodyManager",
    "LegalDocumentGenerator",
    "CourtReadyEvidence",
    "ExpertWitnessPrep",
    "ComplianceChecker",
    "AuditTrail",
    "LegalStandard",
    "CustodyEvent",
    "DocumentTemplate",
    "EvidenceAdmissibility",
    "ExpertiseArea",
    "ComplianceRule",
    "AuditLevel",
    "validate_chain_of_custody",
    "generate_court_documentation",
    "prepare_expert_testimony",
    
    # Fingerprint Analysis (103 total exports)
    # Ridge analysis components (18 exports)
    "FingerprintCore", "RidgePattern", "Minutiae", "SingularPoint", "RidgeSegment", "QualityMetrics",
    "RidgeAnalyzer", "PatternClassifier", "MinutiaeExtractor", "QualityAssessment",
    "PatternType", "MinutiaeType", "QualityLevel", "RidgeType", "ExtractionMethod", "AnalysisLevel",
    "analyze_ridge_pattern", "extract_minutiae", "classify_pattern", "assess_quality",
    
    # Fingerprint matching components (14 exports)  
    "FingerprintMatcher", "MatchResult", "MinutiaeComparison", "PatternMatcher", "BiometricDatabase", "MatchingEngine",
    "FingerprintDatabase", "DatabaseQuery", "SearchResult",
    "MatchingAlgorithm", "MatchType", "DatabaseType", "SearchMode",
    "compare_fingerprints", "search_database", "calculate_match_score", "validate_match",
    
    # AFIS integration components (12 exports)
    "AFIS_Connector", "AutomatedSearch", "CandidateList", "MatchVerification",
    "SearchTransaction", "SubmissionRecord", "ResponseHandler", 
    "AFIS_Type", "SearchType", "ResponseStatus", "VerificationLevel",
    "submit_to_afis", "process_afis_response", "verify_afis_match", "format_afis_query",
    
    # Pattern analysis components (13 exports)
    "RidgeCounter", "FlowDirection", "GeometricAnalysis", "PatternAnalyzer",
    "SingularType", "CountingMethod", "FlowType", "GeometryType", "PatternComplexity",
    "analyze_patterns", "detect_singular_points", "count_ridges",
    
    # Image enhancement components (15 exports)
    "EnhancementParameters", "EnhancementResult", "NoiseReducer", "ContrastEnhancer", 
    "RidgeClarifier", "QualityAssessor", "ImageEnhancer",
    "EnhancementType", "FilterType", "QualityMetric", "EnhancementLevel", "ProcessingStage",
    "enhance_fingerprint", "reduce_noise", "enhance_contrast", "clarify_ridges", "assess_image_quality",
    
    # Latent processing components (16 exports)
    "LatentMetadata", "LatentAssessment", "LatentDetector", "LatentIsolator", "LatentProcessor",
    "LatentType", "SurfaceType", "DetectionMethod", "CompletionLevel",
    "process_latent_prints", "detect_latent_prints", "isolate_latent_print", "assess_latent_quality",
    
    # Expert analysis components (15 exports)
    "ExaminerCredentials", "AnalysisDocumentation", "ComparisonResult", "ExpertConclusion", 
    "ExpertAnalyzer", "ExpertReport",
    "ACEVStage", "ConclusionType", "ConfidenceLevel", "ExpertiseLevel", "ReportType", "QualityStandard",
    "conduct_expert_examination", "generate_expert_report", "verify_expert_conclusion",
    
    # Private Investigation Framework (110 exports)
    # Surveillance Operations (23 exports)
    "SurveillanceTeam", "SurveillanceOperation", "PhysicalSurveillance", "VehicleSurveillance",
    "FootSurveillance", "StaticSurveillance", "MobileSurveillance", "TechnicalSurveillance",
    "CounterSurveillanceDetection", "OperationalSecurity", "SurveillanceEquipment",
    "CommunicationSecurity", "TeamCoordination", "SurveillanceTarget", "ObservationPost",
    "SurveillanceRoute", "CoverIdentity", "SurveillanceLog", "TargetProfile", "EquipmentManager",
    "SecurityProtocol", "ThreatAssessment", "FieldOperations",
    
    # Background Checks (25 exports)
    "BackgroundInvestigation", "EmploymentVerification", "EducationVerification", "CriminalHistory",
    "CivilLitigation", "FinancialInvestigation", "CreditAnalysis", "AssetSearch", "SocialMediaIntelligence",
    "PublicRecordsSearch", "ProfessionalLicenseCheck", "ReferenceVerification", "IdentityVerification",
    "ResidenceHistory", "VehicleRegistration", "PropertyOwnership", "CorporateInvestigation",
    "ReputationAnalysis", "PersonalAssociates", "OnlinePresenceAnalysis", "DebtAnalysis",
    "BankruptcySearch", "LienSearch", "JudgmentSearch", "ComprehensiveProfile",
    
    # Digital Investigation (29 exports)
    "ComputerForensics", "HardDriveAnalysis", "FileRecovery", "MetadataAnalysis", "TimelineAnalysis",
    "DigitalEvidence", "MobileForensics", "PhoneExtraction", "TextMessageAnalysis", "CallLogAnalysis",
    "LocationHistory", "AppAnalysis", "NetworkForensics", "InternetHistory", "EmailAnalysis",
    "NetworkTrafficAnalysis", "IPTracing", "OnlineActivity", "SocialMediaForensics", "ProfileAnalysis",
    "ConnectionMapping", "ContentAnalysis", "GeolocationAnalysis", "ActivityPattern",
    "CyberInvestigation", "HackingAnalysis", "MalwareAnalysis", "PhishingInvestigation", "CybercrimeDetection",
    
    # Legal Compliance (9 exports)
    "LicensingRequirements", "LegalBoundaries", "EvidenceAdmissibility", "PrivacyLawCompliance",
    "EthicalGuidelines", "DocumentationRequirements", "ClientConfidentiality", "RegulatoryCompliance",
    "LegalRequirement",
    
    # Case Management (14 exports)
    "CaseManager", "ClientManager", "TaskManager", "BillingSystem", "ProgressTracking", "ReportGenerator",
    "DocumentManager", "QualityAssurance", "CaseFile", "Client", "CaseStatus", "CasePriority", "ClientType",
    "BillingMethod",
    
    # Interview Techniques (10 exports)
    "InterviewPreparation", "WitnessInterviewing", "SubjectInterrogation", "StatementAnalysis",
    "BehavioralAnalysis", "NonVerbalCommunication", "DocumentationProtocols", "EthicalInterviewPractices",
    "InterviewSubject", "InterviewRecord",
    
    # Psychological Reasoning Framework (30 exports)
    # Core Framework Components (10 exports)
    "ReasoningStrategy", "EmotionalState", "CognitiveGoal", "ReasoningContext", "ReasoningPattern",
    "PragmaticRationality", "ReasoningStrategyAnalyzer", "DisorderSpecificReasoning",
    "AdvancedReasoningAnalyzer", "TherapeuticReasoningMonitor",
    
    # Assessment Framework (5 exports)
    "CognitiveProfile", "AssessmentTask", "AssessmentResult", "CognitiveAssessmentBattery",
    "CognitiveProfileBuilder",
    
    # Disorder-Specific Analysis (7 exports)
    "DisorderProfile", "AnxietyDisorderAnalyzer", "OCDAnalyzer", "DepressionAnalyzer",
    "ParanoiaAnalyzer", "DisorderAnalysisSystem", "DisorderSpecificAnalyzer",
    
    # Social and Therapeutic (4 exports)
    "SocialCognitionProfile", "TherapeuticIntervention", "SocialCognitionAnalyzer",
    "TherapeuticReasoningSystem",
    
    # Death Investigation Framework (25+ exports)
    "DeathSceneProcessor", "PostmortemAnalyzer", "MedicalExaminerCoordinator",
    "ChainOfCustodyManager", "DeathInvestigationFramework", "DeathInvestigationSystem",
    "DeathSceneLocation", "DeceasedInformation", "BodyExamination", "PostmortemChanges",
    "TimeOfDeathEstimate", "EvidenceFromRemains", "MedicalExaminerCase", "AutopsyScheduling",
    "ToxicologyRequest", "PathologyConsultation", "EvidenceItem", "LaboratorySubmission",
    "EvidenceDisposition", "ChainOfCustodyEntry", "DeathInvestigationCase", "IntegratedEvidence",
    "CauseOfDeath", "MannerOfDeath", "PostmortemStage", "BodyPosition", "CaseJurisdiction",
    "AutopsyType", "EvidenceType", "EvidenceCategory", "InvestigationPhase", "CaseComplexity"
]

# Death Investigation Framework Imports
try:
    from .death_scene_investigation import (
        DeathSceneProcessor, PostmortemAnalyzer, CauseOfDeath, MannerOfDeath,
        DeathSceneLocation, DeceasedInformation, BodyExamination, PostmortemChanges,
        TimeOfDeathEstimate, EvidenceFromRemains, PostmortemStage, BodyPosition,
        demo_death_scene_investigation
    )
    
    from .medical_examiner_coordination import (
        MedicalExaminerCoordinator, MedicalExaminerCase, AutopsyScheduling,
        ToxicologyRequest, PathologyConsultation, CaseJurisdiction, AutopsyType,
        AutopsyPriority, ToxicologyAnalysis, demo_medical_examiner_coordination
    )
    
    from .evidence_chain_custody import (
        ChainOfCustodyManager, EvidenceItem, LaboratorySubmission,
        EvidenceDisposition, EvidenceType, EvidenceCategory, EvidenceStatus,
        AnalysisType, StorageRequirement, ChainOfCustodyEntry, demo_chain_of_custody
    )
    
    from .death_investigation_framework import (
        DeathInvestigationFramework, DeathInvestigationCase, IntegratedEvidence,
        InvestigationPhase, CaseComplexity, InvestigationStatus,
        demo_integrated_death_investigation
    )
    
    # Import the master system class and utilities
    from . import DeathInvestigationSystem, get_framework_info, demo_complete_framework
    
    print("✓ Death Investigation Framework loaded successfully")
    print("  - Death Scene Investigation: Complete postmortem analysis system")
    print("  - Medical Examiner Coordination: Autopsy and toxicology management") 
    print("  - Evidence Chain of Custody: Legal compliance and tracking")
    print("  - Integrated Framework: Master workflow orchestration")
    
except ImportError as e:
    print(f"Warning: Death Investigation Framework not fully available: {e}")

# Framework version and info
FRAMEWORK_VERSION = "1.1.0"
DEATH_INVESTIGATION_MODULES = [
    "death_scene_investigation",
    "medical_examiner_coordination", 
    "evidence_chain_custody",
    "death_investigation_framework"
]

def get_death_investigation_status():
    """Get status of death investigation framework components."""
    status = {}
    for module in DEATH_INVESTIGATION_MODULES:
        try:
            __import__(f".{module}", package=__name__)
            status[module] = "available"
        except ImportError:
            status[module] = "not_available"
    return status

def demo_all_death_investigation():
    """Run demonstrations for all death investigation components."""
    print("=== Complete Death Investigation Framework Demonstration ===\n")
    
    try:
        # Demo death scene investigation
        print("1. Death Scene Investigation Demo")
        demo_death_scene_investigation()
        print("\n" + "="*70 + "\n")
        
        # Demo medical examiner coordination
        print("2. Medical Examiner Coordination Demo")
        demo_medical_examiner_coordination()
        print("\n" + "="*70 + "\n")
        
        # Demo evidence chain of custody
        print("3. Evidence Chain of Custody Demo")
        demo_chain_of_custody()
        print("\n" + "="*70 + "\n")
        
        # Demo integrated framework
        print("4. Integrated Death Investigation Demo")
        demo_integrated_death_investigation()
        print("\n" + "="*70 + "\n")
        
        # Demo complete framework
        print("5. Complete Framework Demo")
        demo_complete_framework()
        
        print(f"\n✓ All death investigation demonstrations completed successfully")
        print(f"✓ Framework version: {FRAMEWORK_VERSION}")
        
    except Exception as e:
        print(f"Demo error: {e}")
        print("Some components may not be available for demonstration")
    
    # CSI OSINT Integration (4 exports)  
    "PsychologicalProfile", "CommunicationAnalysis", "InvestigativePsychologySystem",
    "create_csi_psychology_integration"
]
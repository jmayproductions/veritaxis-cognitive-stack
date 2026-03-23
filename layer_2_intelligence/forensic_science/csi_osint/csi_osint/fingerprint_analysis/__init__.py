"""
Fingerprint Analysis Module

Comprehensive fingerprint analysis system providing:
- Ridge pattern analysis and minutiae extraction
- Fingerprint matching and comparison algorithms  
- AFIS integration and database search capabilities
- Pattern analysis with singular point detection
- Image enhancement and quality improvement
- Latent print processing for crime scene evidence
- Expert analysis following ACE-V methodology

Supports multiple fingerprint types, quality levels, and analysis workflows.
Implements industry standards for forensic fingerprint examination.
"""

# Ridge analysis components
from .ridge_analysis import (
    # Core classes
    FingerprintCore,
    RidgePattern,
    Minutiae,
    SingularPoint,
    RidgeSegment,
    QualityMetrics,
    
    # Analysis classes
    RidgeAnalyzer,
    PatternClassifier,
    MinutiaeExtractor,
    QualityAssessment,
    
    # Enums
    PatternType,
    MinutiaeType,
    QualityLevel,
    RidgeType,
    ExtractionMethod,
    AnalysisLevel,
    
    # Utility functions
    analyze_ridge_pattern,
    extract_minutiae,
    classify_pattern,
    assess_quality
)

# Fingerprint matching components
from .fingerprint_matching import (
    # Core classes
    FingerprintMatcher,
    MatchResult,
    MinutiaeComparison,
    PatternMatcher,
    BiometricDatabase,
    MatchingEngine,
    
    # Database classes
    FingerprintDatabase,
    DatabaseQuery,
    SearchResult,
    
    # Enums
    MatchingAlgorithm,
    MatchType,
    DatabaseType,
    SearchMode,
    
    # Utility functions
    compare_fingerprints,
    search_database,
    calculate_match_score,
    validate_match
)

# AFIS integration components
from .afis_integration import (
    # Core classes
    AFIS_Connector,
    AutomatedSearch,
    CandidateList,
    MatchVerification,
    
    # Transaction classes
    SearchTransaction,
    SubmissionRecord,
    ResponseHandler,
    
    # Enums
    AFIS_Type,
    SearchType,
    ResponseStatus,
    VerificationLevel,
    
    # Utility functions
    submit_to_afis,
    process_afis_response,
    verify_afis_match,
    format_afis_query
)

# Pattern analysis components
from .pattern_analysis import (
    # Core classes
    SingularPoint,
    RidgeCounter,
    FlowDirection,
    GeometricAnalysis,
    PatternAnalyzer,
    
    # Enums
    SingularType,
    CountingMethod,
    FlowType,
    GeometryType,
    AnalysisLevel,
    PatternComplexity,
    
    # Utility functions
    analyze_patterns,
    detect_singular_points,
    count_ridges
)

# Image enhancement components
from .image_enhancement import (
    # Core classes
    EnhancementParameters,
    EnhancementResult,
    NoiseReducer,
    ContrastEnhancer,
    RidgeClarifier,
    QualityAssessor,
    ImageEnhancer,
    
    # Enums
    EnhancementType,
    FilterType,
    QualityMetric,
    EnhancementLevel,
    ProcessingStage,
    
    # Utility functions
    enhance_fingerprint,
    reduce_noise,
    enhance_contrast,
    clarify_ridges,
    assess_image_quality
)

# Latent processing components
from .latent_processing import (
    # Core classes
    LatentMetadata,
    LatentAssessment,
    LatentDetector,
    LatentIsolator,
    LatentProcessor,
    
    # Enums
    LatentType,
    SurfaceType,
    DetectionMethod,
    ProcessingStage,
    QualityLevel,
    CompletionLevel,
    
    # Utility functions
    process_latent_prints,
    detect_latent_prints,
    isolate_latent_print,
    assess_latent_quality
)

# Expert analysis components
from .expert_analysis import (
    # Core classes
    ExaminerCredentials,
    AnalysisDocumentation,
    ComparisonResult,
    ExpertConclusion,
    ExpertAnalyzer,
    ExpertReport,
    
    # Enums
    ACEVStage,
    ConclusionType,
    ConfidenceLevel,
    ExpertiseLevel,
    ReportType,
    QualityStandard,
    
    # Utility functions
    conduct_expert_examination,
    generate_expert_report,
    verify_expert_conclusion
)

__all__ = [
    # Ridge analysis exports (18 total)
    "FingerprintCore", "RidgePattern", "Minutiae", "SingularPoint", "RidgeSegment", "QualityMetrics",
    "RidgeAnalyzer", "PatternClassifier", "MinutiaeExtractor", "QualityAssessment",
    "PatternType", "MinutiaeType", "QualityLevel", "RidgeType", "ExtractionMethod", "AnalysisLevel",
    "analyze_ridge_pattern", "extract_minutiae", "classify_pattern", "assess_quality",
    
    # Fingerprint matching exports (14 total)  
    "FingerprintMatcher", "MatchResult", "MinutiaeComparison", "PatternMatcher", "BiometricDatabase", "MatchingEngine",
    "FingerprintDatabase", "DatabaseQuery", "SearchResult",
    "MatchingAlgorithm", "MatchType", "DatabaseType", "SearchMode",
    "compare_fingerprints", "search_database", "calculate_match_score", "validate_match",
    
    # AFIS integration exports (12 total)
    "AFIS_Connector", "AutomatedSearch", "CandidateList", "MatchVerification",
    "SearchTransaction", "SubmissionRecord", "ResponseHandler", 
    "AFIS_Type", "SearchType", "ResponseStatus", "VerificationLevel",
    "submit_to_afis", "process_afis_response", "verify_afis_match", "format_afis_query",
    
    # Pattern analysis exports (13 total)
    "SingularPoint", "RidgeCounter", "FlowDirection", "GeometricAnalysis", "PatternAnalyzer",
    "SingularType", "CountingMethod", "FlowType", "GeometryType", "PatternComplexity",
    "analyze_patterns", "detect_singular_points", "count_ridges",
    
    # Image enhancement exports (15 total)
    "EnhancementParameters", "EnhancementResult", "NoiseReducer", "ContrastEnhancer", 
    "RidgeClarifier", "QualityAssessor", "ImageEnhancer",
    "EnhancementType", "FilterType", "QualityMetric", "EnhancementLevel", "ProcessingStage",
    "enhance_fingerprint", "reduce_noise", "enhance_contrast", "clarify_ridges", "assess_image_quality",
    
    # Latent processing exports (16 total)
    "LatentMetadata", "LatentAssessment", "LatentDetector", "LatentIsolator", "LatentProcessor",
    "LatentType", "SurfaceType", "DetectionMethod", "QualityLevel", "CompletionLevel",
    "process_latent_prints", "detect_latent_prints", "isolate_latent_print", "assess_latent_quality",
    
    # Expert analysis exports (15 total)
    "ExaminerCredentials", "AnalysisDocumentation", "ComparisonResult", "ExpertConclusion", 
    "ExpertAnalyzer", "ExpertReport",
    "ACEVStage", "ConclusionType", "ConfidenceLevel", "ExpertiseLevel", "ReportType", "QualityStandard",
    "conduct_expert_examination", "generate_expert_report", "verify_expert_conclusion"
]

# Total exports: 103 across 6 specialized fingerprint analysis modules
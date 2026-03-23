"""
DeterministicDatasetCICDMode Package

Production-grade deterministic dataset generation for Blender.

Philosophy:
- Datasets are build artifacts, not creative outputs
- Reproducibility > speed
- Git-like versioning
- CI/CD native

Author: MaySkull Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "MaySkull Team"

# ============================================================================
# SCHEMAS
# ============================================================================

from .dataset_schemas import (
    # Enums
    DeterminismLevel,
    TargetEngine,
    AssetType,
    OutputFormat,
    StorageType,
    RegressionSeverity,
    RegressionType,
    LineageRelationship,
    BuildStatus,
    
    # Input contracts
    SourceAsset,
    PipelineStep,
    CIPolicyProfile,
    StorageTarget,
    RegressionThresholds,
    DatasetSpec,
    
    # Output contracts
    DeterminismVerification,
    OutputFile,
    ResourceUsage,
    RegressionIssue,
    RegressionComparison,
    DatasetManifest,
    
    # Lineage
    LineageLink,
    ConsumerRecord,
    LineageRecord,
    
    # Helpers
    compute_file_hash,
    compute_directory_hash,
    validate_spec_schema,
    validate_manifest_schema,
)

# ============================================================================
# DETERMINISM ENFORCEMENT
# ============================================================================

from .determinism_enforcer import (
    DeterminismViolation,
    NonDeterministicFeatureError,
    BlenderRenderSettings,
    CameraSettings,
    SeedManager,
    BlenderDeterminismEnforcer,
    DeterministicFileWriter,
    OutputVerifier,
    DeterminismEnforcer,
    enforce_determinism,
    verify_deterministic_build,
)

# ============================================================================
# VERSIONING & LINEAGE
# ============================================================================

from .dataset_versioner import (
    VersionConflictError,
    DatasetNotFoundError,
    LineageCycleError,
    VersionChange,
    SemanticVersioner,
    LineageDatabase,
    DatasetVersioner,
)

# ============================================================================
# REGRESSION DETECTION
# ============================================================================

from .regression_detector import (
    FrameCountDetector,
    CameraDriftDetector,
    PoseDriftDetector,
    PixelVarianceDetector,
    MetadataSchemaDetector,
    PerformanceRegressionDetector,
    RegressionDetector,
    quick_regression_check,
)

# ============================================================================
# CI/CD EXECUTION
# ============================================================================

from .cicd_executor import (
    EXIT_SUCCESS,
    EXIT_SPEC_INVALID,
    EXIT_DETERMINISM_VIOLATION,
    EXIT_REGRESSION_DETECTED,
    EXIT_BUDGET_EXCEEDED,
    EXIT_BUILD_FAILED,
    EXIT_VERIFICATION_FAILED,
    EXIT_ARTIFACT_PUBLISH_FAILED,
    ResourceMonitor,
    BudgetEnforcer,
    ArtifactCollector,
    ArtifactPublisher,
    CICDExecutor,
)

# ============================================================================
# MAIN MODE
# ============================================================================

from .dataset_mode import (
    DeterministicDatasetCICDMode,
    quick_build,
    quick_verify,
    quick_rebuild,
)

# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    # Main API
    "DeterministicDatasetCICDMode",
    "quick_build",
    "quick_verify",
    "quick_rebuild",
    
    # Schemas
    "DatasetSpec",
    "DatasetManifest",
    "LineageRecord",
    "DeterminismLevel",
    "TargetEngine",
    "BuildStatus",
    
    # Enforcement
    "DeterminismEnforcer",
    "enforce_determinism",
    
    # Versioning
    "DatasetVersioner",
    "SemanticVersioner",
    
    # Regression
    "RegressionDetector",
    "quick_regression_check",
    
    # CI/CD
    "CICDExecutor",
    "EXIT_SUCCESS",
    "EXIT_DETERMINISM_VIOLATION",
    "EXIT_REGRESSION_DETECTED",
]

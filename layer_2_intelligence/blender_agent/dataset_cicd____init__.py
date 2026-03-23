"""
DeterministicDatasetCICDMode
==============================

Production-grade deterministic dataset generation system for Blender.

This package transforms Blender into a deterministic data factory with:
- Reproducible dataset builds (bit-for-bit)
- Git-like versioning and lineage tracking
- CI/CD pipeline integration
- Regression detection
- Multi-engine dataset targeting

Core Philosophy:
    "If a dataset cannot be rebuilt bit-for-bit, it is invalid."

Modules:
    - determinism_enforcer: Validates and enforces deterministic execution
    - cicd_pipeline: CI/CD orchestration and build management
    - regression_detector: Multi-dimensional regression analysis
    - lineage_tracker: Dataset versioning and lineage tracking

Usage:
    from dataset_cicd import DeterministicDatasetCICDMode
    from dataset_cicd.cicd_pipeline import DatasetCICDPipeline
    from dataset_cicd.lineage_tracker import LineageTracker

Example:
    # Build a dataset
    pipeline = DatasetCICDPipeline(
        spec_path=Path("dataset_spec.json"),
        output_dir=Path("./output"),
        ci_mode=True
    )
    exit_code = pipeline.run()

    # Track lineage
    tracker = LineageTracker(Path("registry.db"))
    version = tracker.get_version(dataset_id)
    ancestors = tracker.get_ancestors(dataset_id)

Author: MaySkull ML Infrastructure Team
Version: 1.0.0
License: MIT
"""

__version__ = "1.0.0"
__author__ = "MaySkull ML Infrastructure Team"
__license__ = "MIT"

# Core exports
from .determinism_enforcer import (
    DeterminismEnforcer,
    DeterminismLevel,
    DeterminismViolation,
    DeterminismViolationError,
    RandomSeeds,
    create_enforcer_from_spec,
)

from .cicd_pipeline import (
    DatasetCICDPipeline,
    BuildStatus,
    BuildContext,
    BudgetExceededError,
)

from .regression_detector import (
    DatasetDiff,
    RegressionRule,
    RegressionCategory,
    RegressionStatus,
    RegressionViolation,
    DEFAULT_REGRESSION_RULES,
    load_rules_from_spec,
)

from .lineage_tracker import (
    LineageTracker,
    DatasetVersion,
    DatasetStatus,
    RelationshipType,
)

__all__ = [
    # Determinism
    "DeterminismEnforcer",
    "DeterminismLevel",
    "DeterminismViolation",
    "DeterminismViolationError",
    "RandomSeeds",
    "create_enforcer_from_spec",
    
    # CI/CD Pipeline
    "DatasetCICDPipeline",
    "BuildStatus",
    "BuildContext",
    "BudgetExceededError",
    
    # Regression Detection
    "DatasetDiff",
    "RegressionRule",
    "RegressionCategory",
    "RegressionStatus",
    "RegressionViolation",
    "DEFAULT_REGRESSION_RULES",
    "load_rules_from_spec",
    
    # Lineage Tracking
    "LineageTracker",
    "DatasetVersion",
    "DatasetStatus",
    "RelationshipType",
]


# Module metadata
__module_type__ = "dataset_cicd"
__determinism_modes__ = ["strict", "reproducible", "relaxed"]
__supported_blender_versions__ = ["3.6.x", "4.0.x", "4.1.x"]
__supported_render_engines__ = ["CYCLES"]  # Eevee is non-deterministic


def get_version():
    """Get package version"""
    return __version__


def get_supported_engines():
    """Get list of supported render engines"""
    return __supported_render_engines__


def validate_blender_version():
    """Check if current Blender version is supported"""
    try:
        import bpy
        version = bpy.app.version_string
        major_minor = f"{bpy.app.version[0]}.{bpy.app.version[1]}.x"
        
        if major_minor in __supported_blender_versions__:
            return True, version
        else:
            return False, version
    except ImportError:
        return None, "Blender not available"


# Package initialization
def init():
    """Initialize the dataset CICD system"""
    print(f"[DeterministicDatasetCICDMode] Version {__version__}")
    print(f"[DeterministicDatasetCICDMode] Determinism modes: {', '.join(__determinism_modes__)}")
    
    valid, version = validate_blender_version()
    
    if valid is None:
        print("[DeterministicDatasetCICDMode] ⚠ Blender not detected (standalone mode)")
    elif valid:
        print(f"[DeterministicDatasetCICDMode] ✓ Blender {version} supported")
    else:
        print(f"[DeterministicDatasetCICDMode] ⚠ Blender {version} not officially supported")
        print(f"[DeterministicDatasetCICDMode]   Supported: {', '.join(__supported_blender_versions__)}")


# Auto-initialize on import (optional)
# Uncomment to enable auto-init
# init()

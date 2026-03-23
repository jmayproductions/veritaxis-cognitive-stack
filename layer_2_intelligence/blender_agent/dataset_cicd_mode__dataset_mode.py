"""
DeterministicDatasetCICDMode - Main Controller

High-level API for deterministic dataset generation.

Author: MaySkull Team
Version: 1.0.0
"""

from typing import Dict, Any, Optional, Callable
from pathlib import Path

from .dataset_schemas import DatasetSpec, DatasetManifest
from .determinism_enforcer import DeterminismEnforcer
from .dataset_versioner import DatasetVersioner, VersionChange
from .regression_detector import RegressionDetector
from .cicd_executor import CICDExecutor, EXIT_SUCCESS


# ============================================================================
# MAIN MODE CONTROLLER
# ============================================================================

class DeterministicDatasetCICDMode:
    """
    Production-grade deterministic dataset generation mode.
    
    Philosophy:
    - Datasets are build artifacts, not creative outputs
    - Reproducibility > speed
    - Git-like versioning
    - CI/CD native
    
    Usage:
        mode = DeterministicDatasetCICDMode()
        
        # Build dataset
        manifest, exit_code = mode.build_dataset(
            spec_path="pixel_chars_spec.json",
            output_dir="./outputs"
        )
        
        # Verify existing
        passed = mode.verify_dataset(
            spec_path="pixel_chars_spec.json",
            dataset_dir="./existing"
        )
        
        # Rebuild version
        manifest = mode.rebuild_dataset(
            dataset_id="pixel_chars_v1.0.0",
            output_dir="./rebuild"
        )
    """
    
    def __init__(
        self,
        lineage_db_path: str = "./lineage.db",
        orchestrator_callable: Optional[Callable] = None
    ):
        """
        Initialize mode.
        
        Args:
            lineage_db_path: Path to lineage database
            orchestrator_callable: Function to execute pipeline
                Signature: (spec: DatasetSpec, output_dir: str) -> dict
        """
        self.versioner = DatasetVersioner(lineage_db_path)
        self.regression_detector = RegressionDetector()
        self.executor = CICDExecutor(self.versioner, self.regression_detector)
        self.orchestrator_callable = orchestrator_callable
    
    # ========================================================================
    # BUILD OPERATIONS
    # ========================================================================
    
    def build_dataset(
        self,
        spec_path: str,
        output_dir: str
    ) -> tuple[Optional[DatasetManifest], int]:
        """
        Build dataset from specification.
        
        Args:
            spec_path: Path to dataset spec JSON
            output_dir: Output directory
        
        Returns:
            (manifest, exit_code)
        """
        # Load spec
        spec = DatasetSpec.from_file(spec_path)
        
        # Build
        return self.executor.build(
            spec=spec,
            output_dir=output_dir,
            orchestrator_callable=self.orchestrator_callable
        )
    
    def verify_dataset(
        self,
        spec_path: str,
        dataset_dir: str
    ) -> bool:
        """
        Verify existing dataset matches spec.
        
        Args:
            spec_path: Path to dataset spec JSON
            dataset_dir: Existing dataset directory
        
        Returns:
            True if verified, False otherwise
        """
        spec = DatasetSpec.from_file(spec_path)
        passed, _ = self.executor.verify(spec, dataset_dir)
        return passed
    
    def rebuild_dataset(
        self,
        dataset_id: str,
        output_dir: str
    ) -> Optional[DatasetManifest]:
        """
        Rebuild specific dataset version.
        
        Args:
            dataset_id: Dataset to rebuild (e.g., "pixel_chars_v1.0.0")
            output_dir: Output directory
        
        Returns:
            Manifest if successful, None otherwise
        """
        manifest, exit_code = self.executor.rebuild(
            dataset_id=dataset_id,
            output_dir=output_dir,
            orchestrator_callable=self.orchestrator_callable
        )
        
        return manifest if exit_code == EXIT_SUCCESS else None
    
    # ========================================================================
    # VERSIONING OPERATIONS
    # ========================================================================
    
    def suggest_next_version(
        self,
        dataset_name: str,
        change_description: str,
        breaking: bool = False
    ) -> str:
        """
        Suggest next version number.
        
        Args:
            dataset_name: Dataset name
            change_description: What changed
            breaking: Is this a breaking change?
        
        Returns:
            Suggested version (e.g., "v1.2.0")
        """
        change = VersionChange(
            change_type="major" if breaking else "minor",
            description=change_description,
            breaking=breaking
        )
        
        return self.versioner.suggest_next_version(dataset_name, change)
    
    def get_lineage(self, dataset_id: str) -> Dict[str, Any]:
        """Get lineage graph for dataset"""
        return self.versioner.get_lineage_graph(dataset_id)
    
    def get_all_versions(self, dataset_name: str) -> list[str]:
        """Get all versions of a dataset"""
        return self.versioner.db.get_all_versions(dataset_name)
    
    # ========================================================================
    # REGRESSION OPERATIONS
    # ========================================================================
    
    def compare_datasets(
        self,
        dataset_a_id: str,
        dataset_b_id: str
    ) -> Dict[str, Any]:
        """
        Compare two dataset versions.
        
        Args:
            dataset_a_id: First dataset
            dataset_b_id: Second dataset
        
        Returns:
            Comparison report
        """
        # Load manifests
        record_a = self.versioner.get_version(dataset_a_id)
        record_b = self.versioner.get_version(dataset_b_id)
        
        if not record_a or not record_b:
            return {"error": "Dataset not found"}
        
        manifest_a = DatasetManifest.from_dict(record_a.spec_snapshot)
        manifest_b = DatasetManifest.from_dict(record_b.spec_snapshot)
        
        # Detect regressions
        comparison = self.regression_detector.detect(manifest_a, manifest_b)
        
        return comparison.to_dict()
    
    # ========================================================================
    # UTILITY METHODS
    # ========================================================================
    
    def close(self):
        """Close database connections"""
        self.versioner.close()


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def quick_build(
    spec_path: str,
    output_dir: str,
    lineage_db: str = "./lineage.db"
) -> tuple[Optional[DatasetManifest], int]:
    """
    Quick helper for building a dataset.
    
    Usage:
        manifest, exit_code = quick_build(
            spec_path="dataset_spec.json",
            output_dir="./outputs"
        )
    """
    mode = DeterministicDatasetCICDMode(lineage_db_path=lineage_db)
    try:
        return mode.build_dataset(spec_path, output_dir)
    finally:
        mode.close()


def quick_verify(
    spec_path: str,
    dataset_dir: str
) -> bool:
    """
    Quick helper for verifying a dataset.
    
    Usage:
        passed = quick_verify(
            spec_path="dataset_spec.json",
            dataset_dir="./existing_dataset"
        )
    """
    mode = DeterministicDatasetCICDMode()
    try:
        return mode.verify_dataset(spec_path, dataset_dir)
    finally:
        mode.close()


def quick_rebuild(
    dataset_id: str,
    output_dir: str,
    lineage_db: str = "./lineage.db"
) -> Optional[DatasetManifest]:
    """
    Quick helper for rebuilding a dataset.
    
    Usage:
        manifest = quick_rebuild(
            dataset_id="pixel_chars_v1.0.0",
            output_dir="./rebuild"
        )
    """
    mode = DeterministicDatasetCICDMode(lineage_db_path=lineage_db)
    try:
        return mode.rebuild_dataset(dataset_id, output_dir)
    finally:
        mode.close()


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    "DeterministicDatasetCICDMode",
    "quick_build",
    "quick_verify",
    "quick_rebuild",
]

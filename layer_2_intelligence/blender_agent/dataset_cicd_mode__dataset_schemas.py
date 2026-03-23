"""
DeterministicDatasetCICDMode - JSON Schema Definitions

This module defines all JSON contracts for dataset generation:
- DatasetSpec: Input specification for dataset builds
- DatasetManifest: Output metadata and verification
- LineageRecord: Parent/child dataset relationships
- RegressionReport: Comparison between dataset versions
- DeterminismVerification: Reproducibility proof

All schemas support JSON serialization for CI/CD integration.

Author: MaySkull Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime
import json
import hashlib
from pathlib import Path


# ============================================================================
# ENUMS
# ============================================================================

class DeterminismLevel(Enum):
    """Determinism enforcement level"""
    STRICT = "strict"      # Any variance = failure
    RELAXED = "relaxed"    # Minor floating point variance allowed
    
    def to_dict(self) -> str:
        return self.value


class TargetEngine(Enum):
    """Target engine/consumer for dataset"""
    ML = "ML"                    # Machine learning training
    UNITY = "Unity"              # Unity game engine
    GODOT = "Godot"              # Godot game engine
    GAMEMAKER = "GameMaker"      # GameMaker Studio
    UNREAL = "Unreal"            # Unreal Engine
    MARKETPLACE = "Marketplace"  # Asset marketplace distribution
    
    def to_dict(self) -> str:
        return self.value


class AssetType(Enum):
    """Type of input asset"""
    MESH = "mesh"
    TEXTURE = "texture"
    ARMATURE = "armature"
    ANIMATION = "animation"
    MATERIAL = "material"
    
    def to_dict(self) -> str:
        return self.value


class OutputFormat(Enum):
    """Dataset output format"""
    PNG = "png"      # Raster images
    EXR = "exr"      # High dynamic range images
    JSON = "json"    # Metadata/annotations
    FBX = "fbx"      # Autodesk FBX mesh format
    GLB = "glb"      # glTF binary format
    NPZ = "npz"      # NumPy compressed array
    
    def to_dict(self) -> str:
        return self.value


class StorageType(Enum):
    """Storage backend type"""
    LOCAL = "local"
    S3 = "s3"
    GCS = "gcs"
    ARTIFACTORY = "artifactory"
    
    def to_dict(self) -> str:
        return self.value


class RegressionSeverity(Enum):
    """Regression severity level"""
    INFO = "info"          # Informational only
    WARNING = "warning"    # Non-blocking warning
    BLOCKING = "blocking"  # Hard failure
    
    def to_dict(self) -> str:
        return self.value


class RegressionType(Enum):
    """Type of regression detected"""
    FRAME_COUNT = "frame_count"
    CAMERA_DRIFT = "camera_drift"
    POSE_DRIFT = "pose_drift"
    PIXEL_VARIANCE = "pixel_variance"
    METADATA_SCHEMA = "metadata_schema"
    PERFORMANCE = "performance"
    
    def to_dict(self) -> str:
        return self.value


class LineageRelationship(Enum):
    """Relationship between datasets"""
    DERIVED_FROM = "derived_from"          # Direct transformation
    AUGMENTED_FROM = "augmented_from"      # With augmentation
    MERGED_FROM = "merged_from"            # Combined datasets
    USED_TO_PRODUCE = "used_to_produce"    # Output dataset
    CONTRIBUTED_TO = "contributed_to"      # Partial contribution
    
    def to_dict(self) -> str:
        return self.value


class BuildStatus(Enum):
    """Dataset build status"""
    PENDING = "pending"
    BUILDING = "building"
    VERIFYING = "verifying"
    COMPLETED = "completed"
    FAILED = "failed"
    REGRESSION_DETECTED = "regression_detected"
    
    def to_dict(self) -> str:
        return self.value


# ============================================================================
# DATA CLASSES - INPUT CONTRACTS
# ============================================================================

@dataclass
class SourceAsset:
    """Input asset with fingerprint"""
    asset_path: str
    asset_type: AssetType
    fingerprint: str  # sha256:...
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "asset_path": self.asset_path,
            "asset_type": self.asset_type.to_dict(),
            "fingerprint": self.fingerprint,
            "metadata": self.metadata
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'SourceAsset':
        return SourceAsset(
            asset_path=data["asset_path"],
            asset_type=AssetType(data["asset_type"]),
            fingerprint=data["fingerprint"],
            metadata=data.get("metadata", {})
        )


@dataclass
class PipelineStep:
    """Module execution step"""
    module: str
    config: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "module": self.module,
            "config": self.config
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'PipelineStep':
        return PipelineStep(
            module=data["module"],
            config=data.get("config", {})
        )


@dataclass
class CIPolicyProfile:
    """Resource budget policies"""
    max_build_time_seconds: int = 3600
    max_memory_mb: int = 16384
    max_output_size_gb: int = 100
    warning_threshold_pct: float = 80.0  # Warn at 80% of budget
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "max_build_time_seconds": self.max_build_time_seconds,
            "max_memory_mb": self.max_memory_mb,
            "max_output_size_gb": self.max_output_size_gb,
            "warning_threshold_pct": self.warning_threshold_pct
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'CIPolicyProfile':
        return CIPolicyProfile(
            max_build_time_seconds=data.get("max_build_time_seconds", 3600),
            max_memory_mb=data.get("max_memory_mb", 16384),
            max_output_size_gb=data.get("max_output_size_gb", 100),
            warning_threshold_pct=data.get("warning_threshold_pct", 80.0)
        )


@dataclass
class StorageTarget:
    """Output storage location"""
    type: StorageType
    path: str
    credentials: Optional[Dict[str, str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            "type": self.type.to_dict(),
            "path": self.path
        }
        if self.credentials:
            result["credentials"] = self.credentials
        return result
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'StorageTarget':
        return StorageTarget(
            type=StorageType(data["type"]),
            path=data["path"],
            credentials=data.get("credentials")
        )


@dataclass
class RegressionThresholds:
    """Configurable regression detection thresholds"""
    frame_count_variance: float = 0.0         # Must be exact
    camera_matrix_epsilon: float = 1e-6       # Floating point tolerance
    pose_joint_variance_deg: float = 0.1      # Max joint angle drift
    pixel_mse_threshold: float = 0.001        # Mean squared error threshold
    metadata_schema_strict: bool = True       # No schema changes
    build_time_regression_pct: float = 20.0   # Performance regression %
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "frame_count_variance": self.frame_count_variance,
            "camera_matrix_epsilon": self.camera_matrix_epsilon,
            "pose_joint_variance_deg": self.pose_joint_variance_deg,
            "pixel_mse_threshold": self.pixel_mse_threshold,
            "metadata_schema_strict": self.metadata_schema_strict,
            "build_time_regression_pct": self.build_time_regression_pct
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'RegressionThresholds':
        return RegressionThresholds(
            frame_count_variance=data.get("frame_count_variance", 0.0),
            camera_matrix_epsilon=data.get("camera_matrix_epsilon", 1e-6),
            pose_joint_variance_deg=data.get("pose_joint_variance_deg", 0.1),
            pixel_mse_threshold=data.get("pixel_mse_threshold", 0.001),
            metadata_schema_strict=data.get("metadata_schema_strict", True),
            build_time_regression_pct=data.get("build_time_regression_pct", 20.0)
        )


@dataclass
class DatasetSpec:
    """
    Complete specification for deterministic dataset build.
    
    This is the INPUT CONTRACT for dataset generation.
    All fields required for reproducible build.
    """
    # Identity
    dataset_name: str                           # e.g., "pixel_chars"
    dataset_version: str                        # e.g., "v1.0.0"
    intent: str                                 # Human-readable purpose
    
    # Targets
    target_engines: List[TargetEngine]          # Who will consume this?
    
    # Inputs
    source_assets: List[SourceAsset]            # Assets with fingerprints
    
    # Pipeline
    pipeline_steps: List[PipelineStep]          # Module execution order
    
    # Determinism
    determinism_level: DeterminismLevel = DeterminismLevel.STRICT
    determinism_seed: int = 42                  # Global seed
    
    # CI/CD
    ci_policy_profile: CIPolicyProfile = field(default_factory=CIPolicyProfile)
    
    # Outputs
    output_formats: List[OutputFormat] = field(default_factory=list)
    storage_targets: List[StorageTarget] = field(default_factory=list)
    
    # Regression
    regression_thresholds: RegressionThresholds = field(default_factory=RegressionThresholds)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_name": self.dataset_name,
            "dataset_version": self.dataset_version,
            "intent": self.intent,
            "target_engines": [e.to_dict() for e in self.target_engines],
            "source_assets": [a.to_dict() for a in self.source_assets],
            "pipeline_steps": [s.to_dict() for s in self.pipeline_steps],
            "determinism_level": self.determinism_level.to_dict(),
            "determinism_seed": self.determinism_seed,
            "ci_policy_profile": self.ci_policy_profile.to_dict(),
            "output_formats": [f.to_dict() for f in self.output_formats],
            "storage_targets": [t.to_dict() for t in self.storage_targets],
            "regression_thresholds": self.regression_thresholds.to_dict(),
            "metadata": self.metadata
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'DatasetSpec':
        return DatasetSpec(
            dataset_name=data["dataset_name"],
            dataset_version=data["dataset_version"],
            intent=data["intent"],
            target_engines=[TargetEngine(e) for e in data["target_engines"]],
            source_assets=[SourceAsset.from_dict(a) for a in data["source_assets"]],
            pipeline_steps=[PipelineStep.from_dict(s) for s in data["pipeline_steps"]],
            determinism_level=DeterminismLevel(data.get("determinism_level", "strict")),
            determinism_seed=data.get("determinism_seed", 42),
            ci_policy_profile=CIPolicyProfile.from_dict(data.get("ci_policy_profile", {})),
            output_formats=[OutputFormat(f) for f in data.get("output_formats", [])],
            storage_targets=[StorageTarget.from_dict(t) for t in data.get("storage_targets", [])],
            regression_thresholds=RegressionThresholds.from_dict(data.get("regression_thresholds", {})),
            metadata=data.get("metadata", {})
        )
    
    @staticmethod
    def from_json(json_str: str) -> 'DatasetSpec':
        return DatasetSpec.from_dict(json.loads(json_str))
    
    @staticmethod
    def from_file(filepath: str) -> 'DatasetSpec':
        with open(filepath, 'r') as f:
            return DatasetSpec.from_json(f.read())
    
    def compute_fingerprint(self) -> str:
        """
        Compute deterministic fingerprint of this spec.
        Identical specs → identical fingerprints.
        """
        # Sort keys for determinism
        spec_json = json.dumps(self.to_dict(), sort_keys=True)
        hash_obj = hashlib.sha256(spec_json.encode('utf-8'))
        return f"sha256:{hash_obj.hexdigest()}"


# ============================================================================
# DATA CLASSES - OUTPUT CONTRACTS
# ============================================================================

@dataclass
class DeterminismVerification:
    """Proof of reproducibility"""
    passed: bool
    seed_used: int
    expected_hash: Optional[str] = None      # From previous build
    actual_hash: Optional[str] = None        # This build
    violations: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "passed": self.passed,
            "seed_used": self.seed_used,
            "expected_hash": self.expected_hash,
            "actual_hash": self.actual_hash,
            "violations": self.violations,
            "timestamp": self.timestamp
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'DeterminismVerification':
        return DeterminismVerification(
            passed=data["passed"],
            seed_used=data["seed_used"],
            expected_hash=data.get("expected_hash"),
            actual_hash=data.get("actual_hash"),
            violations=data.get("violations", []),
            timestamp=data.get("timestamp", datetime.now().isoformat())
        )


@dataclass
class OutputFile:
    """Single output file metadata"""
    filepath: str
    filetype: str
    size_bytes: int
    hash: str  # sha256:...
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "filepath": self.filepath,
            "filetype": self.filetype,
            "size_bytes": self.size_bytes,
            "hash": self.hash
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'OutputFile':
        return OutputFile(
            filepath=data["filepath"],
            filetype=data["filetype"],
            size_bytes=data["size_bytes"],
            hash=data["hash"]
        )


@dataclass
class ResourceUsage:
    """Build resource consumption"""
    peak_memory_mb: float
    total_cpu_seconds: float
    disk_usage_gb: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "peak_memory_mb": self.peak_memory_mb,
            "total_cpu_seconds": self.total_cpu_seconds,
            "disk_usage_gb": self.disk_usage_gb
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'ResourceUsage':
        return ResourceUsage(
            peak_memory_mb=data["peak_memory_mb"],
            total_cpu_seconds=data["total_cpu_seconds"],
            disk_usage_gb=data["disk_usage_gb"]
        )


@dataclass
class RegressionIssue:
    """Single regression detected"""
    type: RegressionType
    severity: RegressionSeverity
    description: str
    details: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type.to_dict(),
            "severity": self.severity.to_dict(),
            "description": self.description,
            "details": self.details
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'RegressionIssue':
        return RegressionIssue(
            type=RegressionType(data["type"]),
            severity=RegressionSeverity(data["severity"]),
            description=data["description"],
            details=data.get("details", {})
        )


@dataclass
class RegressionComparison:
    """Comparison with previous dataset version"""
    compared_with: str                               # Previous dataset_id
    regressions_detected: List[RegressionIssue]
    blocking_issues: List[RegressionIssue]
    passed: bool                                     # True if no blocking issues
    recommended_action: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "compared_with": self.compared_with,
            "regressions_detected": [r.to_dict() for r in self.regressions_detected],
            "blocking_issues": [r.to_dict() for r in self.blocking_issues],
            "passed": self.passed,
            "recommended_action": self.recommended_action
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'RegressionComparison':
        return RegressionComparison(
            compared_with=data["compared_with"],
            regressions_detected=[RegressionIssue.from_dict(r) for r in data["regressions_detected"]],
            blocking_issues=[RegressionIssue.from_dict(r) for r in data["blocking_issues"]],
            passed=data["passed"],
            recommended_action=data.get("recommended_action", "")
        )


@dataclass
class DatasetManifest:
    """
    Complete metadata for a built dataset.
    
    This is the OUTPUT CONTRACT after dataset generation.
    Contains all info needed to verify, reproduce, and consume dataset.
    """
    # Identity
    dataset_id: str                                      # "{name}_{version}"
    version: str                                         # "v1.0.0"
    fingerprint: str                                     # sha256:...
    
    # Build Info
    build_timestamp: str
    build_duration_seconds: float
    build_status: BuildStatus
    
    # Provenance
    spec_hash: str                                       # Fingerprint of DatasetSpec
    input_asset_fingerprints: List[str]
    module_versions: Dict[str, str]
    blender_version: str
    execution_plan_hash: str
    
    # Verification
    determinism_verification: DeterminismVerification
    regression_comparison: Optional[RegressionComparison] = None
    
    # Outputs
    output_inventory: List[OutputFile] = field(default_factory=list)
    
    # Lineage
    parent_datasets: List[str] = field(default_factory=list)
    child_datasets: List[str] = field(default_factory=list)
    consumers: List[str] = field(default_factory=list)
    
    # Resources
    resource_usage: Optional[ResourceUsage] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            "dataset_id": self.dataset_id,
            "version": self.version,
            "fingerprint": self.fingerprint,
            "build_timestamp": self.build_timestamp,
            "build_duration_seconds": self.build_duration_seconds,
            "build_status": self.build_status.to_dict(),
            "spec_hash": self.spec_hash,
            "input_asset_fingerprints": self.input_asset_fingerprints,
            "module_versions": self.module_versions,
            "blender_version": self.blender_version,
            "execution_plan_hash": self.execution_plan_hash,
            "determinism_verification": self.determinism_verification.to_dict(),
            "output_inventory": [f.to_dict() for f in self.output_inventory],
            "parent_datasets": self.parent_datasets,
            "child_datasets": self.child_datasets,
            "consumers": self.consumers,
            "metadata": self.metadata
        }
        
        if self.regression_comparison:
            result["regression_comparison"] = self.regression_comparison.to_dict()
        
        if self.resource_usage:
            result["resource_usage"] = self.resource_usage.to_dict()
        
        return result
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'DatasetManifest':
        return DatasetManifest(
            dataset_id=data["dataset_id"],
            version=data["version"],
            fingerprint=data["fingerprint"],
            build_timestamp=data["build_timestamp"],
            build_duration_seconds=data["build_duration_seconds"],
            build_status=BuildStatus(data["build_status"]),
            spec_hash=data["spec_hash"],
            input_asset_fingerprints=data["input_asset_fingerprints"],
            module_versions=data["module_versions"],
            blender_version=data["blender_version"],
            execution_plan_hash=data["execution_plan_hash"],
            determinism_verification=DeterminismVerification.from_dict(data["determinism_verification"]),
            regression_comparison=RegressionComparison.from_dict(data["regression_comparison"]) if data.get("regression_comparison") else None,
            output_inventory=[OutputFile.from_dict(f) for f in data.get("output_inventory", [])],
            parent_datasets=data.get("parent_datasets", []),
            child_datasets=data.get("child_datasets", []),
            consumers=data.get("consumers", []),
            resource_usage=ResourceUsage.from_dict(data["resource_usage"]) if data.get("resource_usage") else None,
            metadata=data.get("metadata", {})
        )
    
    @staticmethod
    def from_json(json_str: str) -> 'DatasetManifest':
        return DatasetManifest.from_dict(json.loads(json_str))
    
    @staticmethod
    def from_file(filepath: str) -> 'DatasetManifest':
        with open(filepath, 'r') as f:
            return DatasetManifest.from_json(f.read())
    
    def save(self, filepath: str):
        """Save manifest to JSON file"""
        with open(filepath, 'w') as f:
            f.write(self.to_json())


# ============================================================================
# DATA CLASSES - LINEAGE TRACKING
# ============================================================================

@dataclass
class LineageLink:
    """Parent or child dataset relationship"""
    dataset_id: str
    fingerprint: str
    relationship: LineageRelationship
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "fingerprint": self.fingerprint,
            "relationship": self.relationship.to_dict(),
            "timestamp": self.timestamp
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'LineageLink':
        return LineageLink(
            dataset_id=data["dataset_id"],
            fingerprint=data["fingerprint"],
            relationship=LineageRelationship(data["relationship"]),
            timestamp=data.get("timestamp", datetime.now().isoformat())
        )


@dataclass
class ConsumerRecord:
    """Record of dataset consumption"""
    type: TargetEngine
    project_id: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type.to_dict(),
            "project_id": self.project_id,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'ConsumerRecord':
        return ConsumerRecord(
            type=TargetEngine(data["type"]),
            project_id=data["project_id"],
            timestamp=data.get("timestamp", datetime.now().isoformat()),
            metadata=data.get("metadata", {})
        )


@dataclass
class LineageRecord:
    """
    Complete lineage tracking for a dataset.
    
    Stores parent/child relationships and consumer history.
    Forms a directed acyclic graph (DAG) of dataset evolution.
    """
    # Identity
    dataset_id: str
    version: str
    fingerprint: str
    build_timestamp: str
    
    # Spec snapshot (for rebuild)
    spec_snapshot: Dict[str, Any]
    
    # Relationships
    parents: List[LineageLink] = field(default_factory=list)
    children: List[LineageLink] = field(default_factory=list)
    consumers: List[ConsumerRecord] = field(default_factory=list)
    
    # History
    rebuild_count: int = 0
    last_verified: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "version": self.version,
            "fingerprint": self.fingerprint,
            "build_timestamp": self.build_timestamp,
            "spec_snapshot": self.spec_snapshot,
            "parents": [p.to_dict() for p in self.parents],
            "children": [c.to_dict() for c in self.children],
            "consumers": [c.to_dict() for c in self.consumers],
            "rebuild_count": self.rebuild_count,
            "last_verified": self.last_verified
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'LineageRecord':
        return LineageRecord(
            dataset_id=data["dataset_id"],
            version=data["version"],
            fingerprint=data["fingerprint"],
            build_timestamp=data["build_timestamp"],
            spec_snapshot=data["spec_snapshot"],
            parents=[LineageLink.from_dict(p) for p in data.get("parents", [])],
            children=[LineageLink.from_dict(c) for c in data.get("children", [])],
            consumers=[ConsumerRecord.from_dict(c) for c in data.get("consumers", [])],
            rebuild_count=data.get("rebuild_count", 0),
            last_verified=data.get("last_verified")
        )
    
    @staticmethod
    def from_json(json_str: str) -> 'LineageRecord':
        return LineageRecord.from_dict(json.loads(json_str))
    
    @staticmethod
    def from_file(filepath: str) -> 'LineageRecord':
        with open(filepath, 'r') as f:
            return LineageRecord.from_json(f.read())
    
    def save(self, filepath: str):
        """Save lineage to JSON file"""
        with open(filepath, 'w') as f:
            f.write(self.to_json())
    
    def add_parent(self, dataset_id: str, fingerprint: str, relationship: LineageRelationship):
        """Add parent dataset"""
        self.parents.append(LineageLink(
            dataset_id=dataset_id,
            fingerprint=fingerprint,
            relationship=relationship
        ))
    
    def add_child(self, dataset_id: str, fingerprint: str, relationship: LineageRelationship):
        """Add child dataset"""
        self.children.append(LineageLink(
            dataset_id=dataset_id,
            fingerprint=fingerprint,
            relationship=relationship
        ))
    
    def add_consumer(self, engine: TargetEngine, project_id: str, metadata: Dict[str, Any] = None):
        """Record dataset consumption"""
        self.consumers.append(ConsumerRecord(
            type=engine,
            project_id=project_id,
            metadata=metadata or {}
        ))


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def compute_file_hash(filepath: str) -> str:
    """Compute SHA256 hash of a file"""
    hash_obj = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            hash_obj.update(chunk)
    return f"sha256:{hash_obj.hexdigest()}"


def compute_directory_hash(directory: str, extensions: List[str] = None) -> str:
    """
    Compute deterministic hash of directory contents.
    
    Args:
        directory: Directory path
        extensions: Filter by file extensions (e.g., ['.png', '.json'])
    
    Returns:
        sha256:... hash of sorted file contents
    """
    hash_obj = hashlib.sha256()
    
    # Collect all files
    dirpath = Path(directory)
    files = []
    for filepath in dirpath.rglob('*'):
        if filepath.is_file():
            if extensions is None or filepath.suffix in extensions:
                files.append(filepath)
    
    # Sort for determinism
    files = sorted(files)
    
    # Hash each file
    for filepath in files:
        # Hash filename (relative path)
        rel_path = filepath.relative_to(dirpath)
        hash_obj.update(str(rel_path).encode('utf-8'))
        
        # Hash file contents
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_obj.update(chunk)
    
    return f"sha256:{hash_obj.hexdigest()}"


def validate_spec_schema(spec_dict: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate dataset spec against schema.
    
    Returns:
        (is_valid, errors)
    """
    errors = []
    
    # Required fields
    required = ["dataset_name", "dataset_version", "intent", "target_engines", 
                "source_assets", "pipeline_steps"]
    for field in required:
        if field not in spec_dict:
            errors.append(f"Missing required field: {field}")
    
    # Version format
    if "dataset_version" in spec_dict:
        version = spec_dict["dataset_version"]
        if not version.startswith("v") or version.count(".") != 2:
            errors.append(f"Invalid version format: {version} (expected v1.0.0)")
    
    # Dataset name format
    if "dataset_name" in spec_dict:
        name = spec_dict["dataset_name"]
        if not name.replace("_", "").isalnum():
            errors.append(f"Invalid dataset_name: {name} (use [a-z0-9_])")
    
    return (len(errors) == 0, errors)


def validate_manifest_schema(manifest_dict: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate dataset manifest against schema.
    
    Returns:
        (is_valid, errors)
    """
    errors = []
    
    # Required fields
    required = ["dataset_id", "version", "fingerprint", "build_timestamp",
                "spec_hash", "determinism_verification"]
    for field in required:
        if field not in manifest_dict:
            errors.append(f"Missing required field: {field}")
    
    # Fingerprint format
    if "fingerprint" in manifest_dict:
        fp = manifest_dict["fingerprint"]
        if not fp.startswith("sha256:"):
            errors.append(f"Invalid fingerprint format: {fp}")
    
    return (len(errors) == 0, errors)


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    # Enums
    "DeterminismLevel",
    "TargetEngine",
    "AssetType",
    "OutputFormat",
    "StorageType",
    "RegressionSeverity",
    "RegressionType",
    "LineageRelationship",
    "BuildStatus",
    
    # Input contracts
    "SourceAsset",
    "PipelineStep",
    "CIPolicyProfile",
    "StorageTarget",
    "RegressionThresholds",
    "DatasetSpec",
    
    # Output contracts
    "DeterminismVerification",
    "OutputFile",
    "ResourceUsage",
    "RegressionIssue",
    "RegressionComparison",
    "DatasetManifest",
    
    # Lineage
    "LineageLink",
    "ConsumerRecord",
    "LineageRecord",
    
    # Helpers
    "compute_file_hash",
    "compute_directory_hash",
    "validate_spec_schema",
    "validate_manifest_schema",
]

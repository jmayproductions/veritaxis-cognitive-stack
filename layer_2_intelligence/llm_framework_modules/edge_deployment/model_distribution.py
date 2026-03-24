"""
Model Distribution System
=========================

Hub-spoke model distribution with integrity verification and version control.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import hashlib


class DistributionStrategy(Enum):
    """Model distribution strategies."""
    PUSH = "push"  # Server pushes to devices
    PULL = "pull"  # Devices pull when needed
    HYBRID = "hybrid"  # Combination of push and pull
    PEER_TO_PEER = "peer_to_peer"  # Devices share models


@dataclass
class VersionCheck:
    """Version compatibility check result."""
    is_compatible: bool
    current_version: str
    required_version: str
    reason: Optional[str] = None
    can_upgrade: bool = True
    upgrade_path: List[str] = field(default_factory=list)


@dataclass
class ModelPackage:
    """
    Represents a model package for distribution.
    """
    model_id: str
    version: str
    format: str  # gguf, onnx, tensorrt
    
    # File info
    file_path: str
    size_bytes: int
    checksum_sha256: str
    
    # Metadata
    created_at: datetime
    description: str = ""
    min_device_spec: Dict[str, Any] = field(default_factory=dict)
    
    # Compatibility
    requires_gpu: bool = False
    min_memory_mb: int = 1024
    min_storage_mb: int = 100
    supported_platforms: List[str] = field(default_factory=list)
    
    # Dependencies
    dependencies: List[str] = field(default_factory=list)
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def verify_integrity(self) -> bool:
        """Verify package integrity using checksum."""
        # Placeholder: would actually compute file hash
        return True
    
    def is_compatible_with(self, device_spec: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Check if model is compatible with device."""
        
        # Check memory
        if device_spec.get("memory_mb", 0) < self.min_memory_mb:
            return False, f"Insufficient memory: {device_spec.get('memory_mb')}MB < {self.min_memory_mb}MB"
        
        # Check storage
        if device_spec.get("storage_mb", 0) < self.min_storage_mb:
            return False, f"Insufficient storage: {device_spec.get('storage_mb')}MB < {self.min_storage_mb}MB"
        
        # Check GPU requirement
        if self.requires_gpu and not device_spec.get("has_gpu", False):
            return False, "GPU required but not available"
        
        # Check platform
        if self.supported_platforms:
            device_platform = device_spec.get("platform", "unknown")
            if device_platform not in self.supported_platforms:
                return False, f"Platform {device_platform} not supported"
        
        return True, None


class IntegrityVerifier:
    """
    Verifies model package integrity and authenticity.
    """
    
    def __init__(self, enable_signature_check: bool = True):
        self.enable_signature_check = enable_signature_check
        self.trusted_signatures: List[str] = []
    
    def compute_checksum(self, file_path: str, algorithm: str = "sha256") -> str:
        """Compute file checksum."""
        # Placeholder: would actually read file and compute hash
        return hashlib.sha256(b"placeholder").hexdigest()
    
    def verify_checksum(
        self,
        file_path: str,
        expected_checksum: str,
        algorithm: str = "sha256"
    ) -> bool:
        """Verify file matches expected checksum."""
        computed = self.compute_checksum(file_path, algorithm)
        return computed == expected_checksum
    
    def verify_signature(self, file_path: str, signature: str) -> bool:
        """Verify digital signature."""
        # Placeholder: would use cryptographic signature verification
        return signature in self.trusted_signatures if self.enable_signature_check else True
    
    def verify_package(self, package: ModelPackage) -> Dict[str, Any]:
        """Comprehensive package verification."""
        
        results = {
            "valid": True,
            "checks": {}
        }
        
        # Checksum verification
        checksum_valid = self.verify_checksum(package.file_path, package.checksum_sha256)
        results["checks"]["checksum"] = checksum_valid
        if not checksum_valid:
            results["valid"] = False
        
        # Size verification
        # Placeholder: would check actual file size
        results["checks"]["size"] = True
        
        # Signature verification (if enabled)
        if self.enable_signature_check:
            signature = package.metadata.get("signature")
            if signature:
                signature_valid = self.verify_signature(package.file_path, signature)
                results["checks"]["signature"] = signature_valid
                if not signature_valid:
                    results["valid"] = False
        
        return results


@dataclass
class DeploymentPipeline:
    """
    Manages model deployment pipeline stages.
    """
    pipeline_id: str
    model_package: ModelPackage
    target_devices: List[str]
    
    # Pipeline stages
    stages: List[str] = field(default_factory=lambda: [
        "validation",
        "integrity_check",
        "compatibility_check",
        "distribution",
        "installation",
        "verification"
    ])
    
    current_stage: int = 0
    completed_stages: List[str] = field(default_factory=list)
    failed_stages: List[str] = field(default_factory=list)
    
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    status: str = "pending"  # pending, in_progress, completed, failed
    
    def start(self):
        """Start deployment pipeline."""
        self.started_at = datetime.now()
        self.status = "in_progress"
    
    def advance_stage(self) -> bool:
        """Advance to next pipeline stage."""
        if self.current_stage < len(self.stages):
            self.completed_stages.append(self.stages[self.current_stage])
            self.current_stage += 1
            return True
        return False
    
    def fail_stage(self, stage_name: str, reason: str):
        """Mark stage as failed."""
        self.failed_stages.append(f"{stage_name}: {reason}")
        self.status = "failed"
    
    def complete(self):
        """Mark pipeline as completed."""
        self.completed_at = datetime.now()
        self.status = "completed"
    
    def get_progress(self) -> Dict[str, Any]:
        """Get deployment progress."""
        return {
            "pipeline_id": self.pipeline_id,
            "status": self.status,
            "current_stage": self.stages[self.current_stage] if self.current_stage < len(self.stages) else "completed",
            "progress_percent": (len(self.completed_stages) / len(self.stages)) * 100,
            "completed_stages": self.completed_stages,
            "failed_stages": self.failed_stages,
            "started_at": self.started_at,
            "completed_at": self.completed_at
        }


class ModelDistributor:
    """
    Distributes models to edge devices using hub-spoke architecture.
    
    Features:
    - Version management
    - Integrity verification
    - Compatibility checking
    - Rollback support
    - Bandwidth optimization
    """
    
    def __init__(
        self,
        strategy: DistributionStrategy = DistributionStrategy.HYBRID,
        enable_integrity_check: bool = True
    ):
        self.strategy = strategy
        self.verifier = IntegrityVerifier(enable_signature_check=enable_integrity_check)
        
        # Model registry
        self.available_models: Dict[str, ModelPackage] = {}
        self.deployed_models: Dict[str, Dict[str, str]] = {}  # device_id -> {model_id: version}
        
        # Deployment tracking
        self.active_deployments: Dict[str, DeploymentPipeline] = {}
        
        # Statistics
        self.total_deployments = 0
        self.successful_deployments = 0
        self.failed_deployments = 0
    
    def register_model(self, package: ModelPackage) -> bool:
        """Register new model package."""
        # Verify integrity first
        verification = self.verifier.verify_package(package)
        if not verification["valid"]:
            return False
        
        self.available_models[package.model_id] = package
        return True
    
    def check_version_compatibility(
        self,
        model_id: str,
        device_version: str
    ) -> VersionCheck:
        """Check if model version is compatible with device."""
        
        package = self.available_models.get(model_id)
        if not package:
            return VersionCheck(
                is_compatible=False,
                current_version=device_version,
                required_version="unknown",
                reason="Model not found"
            )
        
        # Simplified version check
        # Real implementation would use semver parsing
        if package.version == device_version:
            return VersionCheck(
                is_compatible=True,
                current_version=device_version,
                required_version=package.version,
                can_upgrade=False
            )
        
        return VersionCheck(
            is_compatible=True,
            current_version=device_version,
            required_version=package.version,
            can_upgrade=True,
            upgrade_path=[device_version, package.version]
        )
    
    def create_deployment(
        self,
        model_id: str,
        target_devices: List[str]
    ) -> Optional[DeploymentPipeline]:
        """Create new deployment pipeline."""
        
        package = self.available_models.get(model_id)
        if not package:
            return None
        
        pipeline_id = f"deploy_{model_id}_{datetime.now().timestamp()}"
        
        pipeline = DeploymentPipeline(
            pipeline_id=pipeline_id,
            model_package=package,
            target_devices=target_devices
        )
        
        self.active_deployments[pipeline_id] = pipeline
        return pipeline
    
    def execute_deployment(
        self,
        pipeline_id: str,
        device_specs: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Execute deployment pipeline."""
        
        pipeline = self.active_deployments.get(pipeline_id)
        if not pipeline:
            return {"success": False, "reason": "Pipeline not found"}
        
        pipeline.start()
        results = {
            "pipeline_id": pipeline_id,
            "devices": {},
            "overall_success": True
        }
        
        # Stage 1: Validation
        if not pipeline.model_package.verify_integrity():
            pipeline.fail_stage("validation", "Package integrity check failed")
            return {"success": False, "reason": "Integrity check failed"}
        pipeline.advance_stage()
        
        # Stage 2: Compatibility check
        for device_id in pipeline.target_devices:
            device_spec = device_specs.get(device_id, {})
            compatible, reason = pipeline.model_package.is_compatible_with(device_spec)
            
            if not compatible:
                results["devices"][device_id] = {
                    "success": False,
                    "reason": reason,
                    "stage": "compatibility_check"
                }
                results["overall_success"] = False
            else:
                results["devices"][device_id] = {
                    "success": True,
                    "stage": "ready"
                }
        
        pipeline.advance_stage()
        
        # Stage 3: Distribution (placeholder)
        # Real implementation would handle file transfer
        pipeline.advance_stage()
        
        # Stage 4: Installation (placeholder)
        for device_id in pipeline.target_devices:
            if results["devices"][device_id]["success"]:
                # Track deployment
                if device_id not in self.deployed_models:
                    self.deployed_models[device_id] = {}
                self.deployed_models[device_id][pipeline.model_package.model_id] = pipeline.model_package.version
        
        pipeline.advance_stage()
        
        # Complete pipeline
        pipeline.complete()
        self.total_deployments += 1
        if results["overall_success"]:
            self.successful_deployments += 1
        else:
            self.failed_deployments += 1
        
        return results
    
    def rollback_deployment(
        self,
        device_id: str,
        model_id: str,
        target_version: str
    ) -> bool:
        """Rollback to previous model version."""
        
        if device_id not in self.deployed_models:
            return False
        
        # Simplified rollback
        self.deployed_models[device_id][model_id] = target_version
        return True
    
    def get_deployment_status(self, pipeline_id: str) -> Optional[Dict[str, Any]]:
        """Get deployment pipeline status."""
        pipeline = self.active_deployments.get(pipeline_id)
        if not pipeline:
            return None
        
        return pipeline.get_progress()
    
    def get_device_models(self, device_id: str) -> Dict[str, str]:
        """Get models deployed to device."""
        return self.deployed_models.get(device_id, {})
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get distribution statistics."""
        return {
            "strategy": self.strategy.value,
            "total_models": len(self.available_models),
            "total_deployments": self.total_deployments,
            "successful_deployments": self.successful_deployments,
            "failed_deployments": self.failed_deployments,
            "success_rate": (
                self.successful_deployments / self.total_deployments * 100
                if self.total_deployments > 0 else 0
            ),
            "active_pipelines": len(self.active_deployments)
        }

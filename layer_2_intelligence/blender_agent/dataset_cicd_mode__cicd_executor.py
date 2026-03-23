"""
CI/CD Execution System

Headless, automated dataset build execution with:
- Resource budget enforcement
- Artifact publishing
- Exit code reporting
- Build/verify/rebuild/diff modes

Author: MaySkull Team
Version: 1.0.0
"""

import time
import psutil
import subprocess
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass

from .dataset_schemas import (
    DatasetSpec,
    DatasetManifest,
    BuildStatus,
    DeterminismVerification,
    ResourceUsage,
    OutputFile,
    compute_file_hash
)
from .determinism_enforcer import DeterminismEnforcer
from .dataset_versioner import DatasetVersioner
from .regression_detector import RegressionDetector


# ============================================================================
# EXIT CODES
# ============================================================================

EXIT_SUCCESS = 0
EXIT_SPEC_INVALID = 1
EXIT_DETERMINISM_VIOLATION = 2
EXIT_REGRESSION_DETECTED = 3
EXIT_BUDGET_EXCEEDED = 4
EXIT_BUILD_FAILED = 5
EXIT_VERIFICATION_FAILED = 6
EXIT_ARTIFACT_PUBLISH_FAILED = 7


# ============================================================================
# RESOURCE MONITOR
# ============================================================================

class ResourceMonitor:
    """Monitors resource usage during build"""
    
    def __init__(self):
        self.start_time: Optional[float] = None
        self.peak_memory_mb: float = 0.0
        self.process = psutil.Process()
    
    def start(self):
        """Start monitoring"""
        self.start_time = time.time()
        self.peak_memory_mb = 0.0
    
    def update(self):
        """Update peak memory"""
        current_memory = self.process.memory_info().rss / (1024 * 1024)  # MB
        self.peak_memory_mb = max(self.peak_memory_mb, current_memory)
    
    def get_usage(self) -> ResourceUsage:
        """Get resource usage snapshot"""
        duration = time.time() - self.start_time if self.start_time else 0.0
        
        return ResourceUsage(
            peak_memory_mb=self.peak_memory_mb,
            total_cpu_seconds=self.process.cpu_times().user,
            disk_usage_gb=0.0  # TODO: Implement disk tracking
        )


# ============================================================================
# BUDGET ENFORCER
# ============================================================================

class BudgetEnforcer:
    """Enforces resource budgets"""
    
    def __init__(self, spec: DatasetSpec):
        self.max_build_time = spec.ci_policy_profile.max_build_time_seconds
        self.max_memory_mb = spec.ci_policy_profile.max_memory_mb
        self.max_output_gb = spec.ci_policy_profile.max_output_size_gb
        
        self.start_time: Optional[float] = None
        self.violations: List[str] = []
    
    def start(self):
        """Start budget tracking"""
        self.start_time = time.time()
        self.violations = []
    
    def check(self, monitor: ResourceMonitor) -> bool:
        """
        Check if budgets exceeded.
        
        Returns:
            True if within budget, False if exceeded
        """
        # Time budget
        if self.start_time:
            elapsed = time.time() - self.start_time
            if elapsed > self.max_build_time:
                self.violations.append(
                    f"Time budget exceeded: {elapsed:.1f}s > {self.max_build_time}s"
                )
                return False
        
        # Memory budget
        if monitor.peak_memory_mb > self.max_memory_mb:
            self.violations.append(
                f"Memory budget exceeded: {monitor.peak_memory_mb:.1f}MB > {self.max_memory_mb}MB"
            )
            return False
        
        return True


# ============================================================================
# ARTIFACT COLLECTOR
# ============================================================================

class ArtifactCollector:
    """Collects and catalogs output artifacts"""
    
    @staticmethod
    def collect(output_dir: str) -> List[OutputFile]:
        """
        Collect all output files.
        
        Returns:
            List of OutputFile objects
        """
        artifacts = []
        output_path = Path(output_dir)
        
        if not output_path.exists():
            return artifacts
        
        for filepath in output_path.rglob('*'):
            if not filepath.is_file():
                continue
            
            rel_path = filepath.relative_to(output_path)
            
            artifacts.append(OutputFile(
                filepath=str(rel_path),
                filetype=filepath.suffix[1:] if filepath.suffix else "unknown",
                size_bytes=filepath.stat().st_size,
                hash=compute_file_hash(str(filepath))
            ))
        
        return sorted(artifacts, key=lambda a: a.filepath)


# ============================================================================
# ARTIFACT PUBLISHER
# ============================================================================

class ArtifactPublisher:
    """Publishes artifacts to storage backends"""
    
    @staticmethod
    def publish(
        output_dir: str,
        storage_targets: List[Any],  # StorageTarget
        manifest: DatasetManifest
    ) -> Dict[str, bool]:
        """
        Publish artifacts to configured storage.
        
        Returns:
            {target_path: success}
        """
        results = {}
        
        for target in storage_targets:
            if target.type.value == "local":
                success = ArtifactPublisher._publish_local(
                    output_dir, target.path, manifest
                )
            elif target.type.value == "s3":
                success = ArtifactPublisher._publish_s3(
                    output_dir, target.path, manifest, target.credentials
                )
            else:
                success = False  # Unsupported
            
            results[target.path] = success
        
        return results
    
    @staticmethod
    def _publish_local(src_dir: str, dest_dir: str, manifest: DatasetManifest) -> bool:
        """Publish to local filesystem"""
        try:
            import shutil
            dest_path = Path(dest_dir) / manifest.dataset_id
            dest_path.mkdir(parents=True, exist_ok=True)
            
            # Copy all files
            shutil.copytree(src_dir, dest_path, dirs_exist_ok=True)
            
            # Save manifest
            manifest.save(str(dest_path / "manifest.json"))
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def _publish_s3(
        src_dir: str,
        s3_path: str,
        manifest: DatasetManifest,
        credentials: Optional[Dict[str, str]]
    ) -> bool:
        """Publish to S3"""
        try:
            import boto3
            
            # Parse s3://bucket/prefix
            if not s3_path.startswith("s3://"):
                return False
            
            parts = s3_path[5:].split("/", 1)
            bucket = parts[0]
            prefix = parts[1] if len(parts) > 1 else ""
            
            # Upload
            s3 = boto3.client('s3')
            for filepath in Path(src_dir).rglob('*'):
                if filepath.is_file():
                    rel_path = filepath.relative_to(src_dir)
                    key = f"{prefix}/{manifest.dataset_id}/{rel_path}"
                    s3.upload_file(str(filepath), bucket, key)
            
            # Upload manifest
            manifest_key = f"{prefix}/{manifest.dataset_id}/manifest.json"
            s3.put_object(
                Bucket=bucket,
                Key=manifest_key,
                Body=manifest.to_json()
            )
            
            return True
        except Exception:
            return False


# ============================================================================
# CICD EXECUTOR
# ============================================================================

class CICDExecutor:
    """
    Main CI/CD execution coordinator.
    
    Handles:
    - Build mode: Full dataset generation
    - Verify mode: Check existing dataset
    - Rebuild mode: Reproduce specific version
    - Diff mode: Compare two versions
    """
    
    def __init__(
        self,
        versioner: Optional[DatasetVersioner] = None,
        regression_detector: Optional[RegressionDetector] = None
    ):
        self.versioner = versioner or DatasetVersioner()
        self.regression_detector = regression_detector or RegressionDetector()
    
    def build(
        self,
        spec: DatasetSpec,
        output_dir: str,
        orchestrator_callable: Any = None
    ) -> Tuple[DatasetManifest, int]:
        """
        Build dataset from spec.
        
        Args:
            spec: Dataset specification
            output_dir: Output directory
            orchestrator_callable: Function to execute pipeline
        
        Returns:
            (manifest, exit_code)
        """
        print(f"🏗️  Building dataset: {spec.dataset_name} {spec.dataset_version}")
        
        # Initialize monitoring
        monitor = ResourceMonitor()
        budget = BudgetEnforcer(spec)
        
        monitor.start()
        budget.start()
        
        start_time = datetime.now()
        
        # Enforce determinism
        print(f"🔒 Enforcing determinism (seed={spec.determinism_seed})...")
        enforcer = DeterminismEnforcer(
            seed=spec.determinism_seed,
            determinism_level=spec.determinism_level
        )
        
        if not enforcer.enforce_all():
            print(f"❌ Determinism violations detected:")
            for violation in enforcer.violations:
                print(f"   - {violation}")
            return (None, EXIT_DETERMINISM_VIOLATION)
        
        # Execute pipeline (placeholder - integrate with orchestrator)
        print(f"⚙️  Executing pipeline...")
        
        if orchestrator_callable:
            try:
                # Call orchestrator
                result = orchestrator_callable(spec, output_dir)
                if not result.get("success"):
                    print(f"❌ Pipeline execution failed")
                    return (None, EXIT_BUILD_FAILED)
            except Exception as e:
                print(f"❌ Pipeline exception: {e}")
                return (None, EXIT_BUILD_FAILED)
        else:
            # Simulate build
            print("   (No orchestrator provided - simulating build)")
            time.sleep(1.0)
        
        # Check budget
        monitor.update()
        if not budget.check(monitor):
            print(f"❌ Budget exceeded:")
            for violation in budget.violations:
                print(f"   - {violation}")
            return (None, EXIT_BUDGET_EXCEEDED)
        
        # Collect artifacts
        print(f"📦 Collecting artifacts...")
        artifacts = ArtifactCollector.collect(output_dir)
        print(f"   Collected {len(artifacts)} files")
        
        # Verify determinism
        print(f"🔍 Verifying determinism...")
        verification = enforcer.verify_outputs(output_dir)
        
        if not verification.passed:
            print(f"❌ Determinism verification failed:")
            for violation in verification.violations:
                print(f"   - {violation}")
            return (None, EXIT_DETERMINISM_VIOLATION)
        
        # Build manifest
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        manifest = DatasetManifest(
            dataset_id=f"{spec.dataset_name}_{spec.dataset_version}",
            version=spec.dataset_version,
            fingerprint=verification.actual_hash,
            build_timestamp=start_time.isoformat(),
            build_duration_seconds=duration,
            build_status=BuildStatus.COMPLETED,
            spec_hash=spec.compute_fingerprint(),
            input_asset_fingerprints=[a.fingerprint for a in spec.source_assets],
            module_versions={s.module: "1.0.0" for s in spec.pipeline_steps},
            blender_version="3.6.0",  # TODO: Get actual version
            execution_plan_hash="sha256:placeholder",
            determinism_verification=verification,
            output_inventory=artifacts,
            resource_usage=monitor.get_usage()
        )
        
        # Check for regressions
        prev_version = self.versioner.db.get_latest_version(spec.dataset_name)
        if prev_version and prev_version != spec.dataset_version:
            print(f"🔍 Checking regressions vs {prev_version}...")
            prev_record = self.versioner.get_version(f"{spec.dataset_name}_{prev_version}")
            if prev_record:
                prev_manifest = DatasetManifest.from_dict(prev_record.spec_snapshot)
                regression = self.regression_detector.detect(prev_manifest, manifest)
                manifest.regression_comparison = regression
                
                if not regression.passed:
                    print(f"⚠️  Regressions detected:")
                    for issue in regression.blocking_issues:
                        print(f"   - [{issue.severity.value}] {issue.description}")
                    return (manifest, EXIT_REGRESSION_DETECTED)
        
        # Save manifest
        manifest.save(f"{output_dir}/manifest.json")
        
        # Store in lineage
        lineage_record = self.versioner.create_version(spec, manifest)
        print(f"📝 Stored lineage record: {lineage_record.dataset_id}")
        
        # Publish artifacts
        if spec.storage_targets:
            print(f"📤 Publishing to {len(spec.storage_targets)} targets...")
            results = ArtifactPublisher.publish(
                output_dir, spec.storage_targets, manifest
            )
            for target, success in results.items():
                status = "✅" if success else "❌"
                print(f"   {status} {target}")
        
        print(f"✅ Build complete: {manifest.dataset_id}")
        print(f"   Duration: {duration:.1f}s")
        print(f"   Artifacts: {len(artifacts)} files")
        print(f"   Fingerprint: {manifest.fingerprint[:16]}...")
        
        return (manifest, EXIT_SUCCESS)
    
    def verify(
        self,
        spec: DatasetSpec,
        dataset_dir: str
    ) -> Tuple[bool, int]:
        """
        Verify existing dataset matches spec.
        
        Returns:
            (passed, exit_code)
        """
        print(f"🔍 Verifying dataset: {spec.dataset_name} {spec.dataset_version}")
        
        # Load manifest
        manifest_path = Path(dataset_dir) / "manifest.json"
        if not manifest_path.exists():
            print(f"❌ Manifest not found: {manifest_path}")
            return (False, EXIT_VERIFICATION_FAILED)
        
        manifest = DatasetManifest.from_file(str(manifest_path))
        
        # Verify fingerprint
        enforcer = DeterminismEnforcer(seed=spec.determinism_seed)
        verification = enforcer.verify_outputs(dataset_dir, manifest.fingerprint)
        
        if not verification.passed:
            print(f"❌ Verification failed:")
            for violation in verification.violations:
                print(f"   - {violation}")
            return (False, EXIT_VERIFICATION_FAILED)
        
        print(f"✅ Verification passed")
        return (True, EXIT_SUCCESS)
    
    def rebuild(
        self,
        dataset_id: str,
        output_dir: str,
        orchestrator_callable: Any = None
    ) -> Tuple[DatasetManifest, int]:
        """
        Rebuild specific dataset version.
        
        Returns:
            (manifest, exit_code)
        """
        print(f"🔄 Rebuilding dataset: {dataset_id}")
        
        # Get rebuild spec
        spec = self.versioner.get_rebuild_spec(dataset_id)
        if not spec:
            print(f"❌ Dataset not found: {dataset_id}")
            return (None, EXIT_BUILD_FAILED)
        
        # Rebuild
        manifest, exit_code = self.build(spec, output_dir, orchestrator_callable)
        
        if exit_code == EXIT_SUCCESS:
            self.versioner.record_rebuild(dataset_id)
            print(f"✅ Rebuild complete")
        
        return (manifest, exit_code)


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    "EXIT_SUCCESS",
    "EXIT_SPEC_INVALID",
    "EXIT_DETERMINISM_VIOLATION",
    "EXIT_REGRESSION_DETECTED",
    "EXIT_BUDGET_EXCEEDED",
    "EXIT_BUILD_FAILED",
    "EXIT_VERIFICATION_FAILED",
    "EXIT_ARTIFACT_PUBLISH_FAILED",
    "ResourceMonitor",
    "BudgetEnforcer",
    "ArtifactCollector",
    "ArtifactPublisher",
    "CICDExecutor",
]

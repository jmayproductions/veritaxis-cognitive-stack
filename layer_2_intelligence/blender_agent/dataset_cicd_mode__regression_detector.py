"""
Regression Detection System

Detects unintended changes between dataset builds:
- Frame count changes
- Camera matrix drift
- Pose/joint angle variance
- Pixel-level changes
- Metadata schema drift
- Performance regressions

Author: MaySkull Team
Version: 1.0.0
"""

import json
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass

from .dataset_schemas import (
    DatasetManifest,
    RegressionThresholds,
    RegressionIssue,
    RegressionComparison,
    RegressionType,
    RegressionSeverity
)


# ============================================================================
# FRAME COUNT DETECTOR
# ============================================================================

class FrameCountDetector:
    """Detects frame count changes"""
    
    @staticmethod
    def detect(
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        thresholds: RegressionThresholds
    ) -> List[RegressionIssue]:
        """
        Detect frame count regression.
        
        Returns:
            List of regression issues (empty if no regression)
        """
        issues = []
        
        prev_count = prev_manifest.metadata.get("frame_count", 0)
        curr_count = curr_manifest.metadata.get("frame_count", 0)
        
        if prev_count != curr_count:
            issues.append(RegressionIssue(
                type=RegressionType.FRAME_COUNT,
                severity=RegressionSeverity.BLOCKING,
                description=f"Frame count changed: {prev_count} → {curr_count}",
                details={
                    "previous_count": prev_count,
                    "current_count": curr_count,
                    "difference": curr_count - prev_count
                }
            ))
        
        return issues


# ============================================================================
# CAMERA DRIFT DETECTOR
# ============================================================================

class CameraDriftDetector:
    """Detects camera transform drift"""
    
    @staticmethod
    def detect(
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        thresholds: RegressionThresholds
    ) -> List[RegressionIssue]:
        """
        Detect camera matrix drift.
        
        Returns:
            List of regression issues
        """
        issues = []
        
        prev_camera = prev_manifest.metadata.get("camera_matrix")
        curr_camera = curr_manifest.metadata.get("camera_matrix")
        
        if prev_camera is None or curr_camera is None:
            return issues
        
        # Convert to numpy arrays
        prev_matrix = np.array(prev_camera)
        curr_matrix = np.array(curr_camera)
        
        # Compute element-wise difference
        diff = np.abs(prev_matrix - curr_matrix)
        max_diff = np.max(diff)
        
        if max_diff > thresholds.camera_matrix_epsilon:
            severity = (
                RegressionSeverity.BLOCKING 
                if max_diff > thresholds.camera_matrix_epsilon * 10
                else RegressionSeverity.WARNING
            )
            
            issues.append(RegressionIssue(
                type=RegressionType.CAMERA_DRIFT,
                severity=severity,
                description=f"Camera matrix drift detected: max diff {max_diff:.2e}",
                details={
                    "max_difference": float(max_diff),
                    "threshold": thresholds.camera_matrix_epsilon,
                    "previous_matrix": prev_camera,
                    "current_matrix": curr_camera
                }
            ))
        
        return issues


# ============================================================================
# POSE DRIFT DETECTOR
# ============================================================================

class PoseDriftDetector:
    """Detects character pose/joint angle drift"""
    
    @staticmethod
    def detect(
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        thresholds: RegressionThresholds
    ) -> List[RegressionIssue]:
        """
        Detect pose drift across frames.
        
        Returns:
            List of regression issues
        """
        issues = []
        
        prev_poses = prev_manifest.metadata.get("poses", [])
        curr_poses = curr_manifest.metadata.get("poses", [])
        
        if not prev_poses or not curr_poses:
            return issues
        
        if len(prev_poses) != len(curr_poses):
            issues.append(RegressionIssue(
                type=RegressionType.POSE_DRIFT,
                severity=RegressionSeverity.BLOCKING,
                description=f"Pose count mismatch: {len(prev_poses)} vs {len(curr_poses)}",
                details={
                    "previous_count": len(prev_poses),
                    "current_count": len(curr_poses)
                }
            ))
            return issues
        
        # Check joint variance per frame
        affected_frames = []
        max_variance = 0.0
        
        for frame_idx in range(min(len(prev_poses), len(curr_poses))):
            prev_joints = prev_poses[frame_idx]
            curr_joints = curr_poses[frame_idx]
            
            if len(prev_joints) != len(curr_joints):
                continue
            
            # Compute variance (degrees)
            variance = PoseDriftDetector._compute_joint_variance(
                prev_joints, curr_joints
            )
            
            if variance > thresholds.pose_joint_variance_deg:
                affected_frames.append(frame_idx)
                max_variance = max(max_variance, variance)
        
        if affected_frames:
            severity = (
                RegressionSeverity.BLOCKING 
                if max_variance > 1.0  # > 1 degree = blocking
                else RegressionSeverity.WARNING
            )
            
            issues.append(RegressionIssue(
                type=RegressionType.POSE_DRIFT,
                severity=severity,
                description=f"Pose drift in {len(affected_frames)} frames, max {max_variance:.3f}°",
                details={
                    "affected_frames": affected_frames[:10],  # First 10
                    "max_variance_deg": max_variance,
                    "threshold": thresholds.pose_joint_variance_deg,
                    "total_affected": len(affected_frames)
                }
            ))
        
        return issues
    
    @staticmethod
    def _compute_joint_variance(joints1: List[float], joints2: List[float]) -> float:
        """
        Compute joint angle variance in degrees.
        
        Args:
            joints1, joints2: Lists of joint angles
        
        Returns:
            Max variance in degrees
        """
        if len(joints1) != len(joints2):
            return float('inf')
        
        diffs = [abs(j1 - j2) for j1, j2 in zip(joints1, joints2)]
        return max(diffs) if diffs else 0.0


# ============================================================================
# PIXEL VARIANCE DETECTOR
# ============================================================================

class PixelVarianceDetector:
    """Detects pixel-level changes in rendered images"""
    
    @staticmethod
    def detect(
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        thresholds: RegressionThresholds,
        prev_dir: Optional[str] = None,
        curr_dir: Optional[str] = None
    ) -> List[RegressionIssue]:
        """
        Detect pixel variance.
        
        If image directories provided, computes actual MSE.
        Otherwise, uses metadata hashes.
        
        Returns:
            List of regression issues
        """
        issues = []
        
        # If actual images available, compute MSE
        if prev_dir and curr_dir:
            issues.extend(
                PixelVarianceDetector._detect_from_images(
                    prev_dir, curr_dir, thresholds
                )
            )
        else:
            # Fall back to hash comparison
            issues.extend(
                PixelVarianceDetector._detect_from_hashes(
                    prev_manifest, curr_manifest, thresholds
                )
            )
        
        return issues
    
    @staticmethod
    def _detect_from_images(
        prev_dir: str,
        curr_dir: str,
        thresholds: RegressionThresholds
    ) -> List[RegressionIssue]:
        """Detect variance by comparing actual images"""
        try:
            from PIL import Image
        except ImportError:
            # PIL not available - skip image comparison
            return []
        
        prev_path = Path(prev_dir)
        curr_path = Path(curr_dir)
        
        # Find matching images
        prev_images = sorted(prev_path.glob("*.png"))
        curr_images = sorted(curr_path.glob("*.png"))
        
        if len(prev_images) != len(curr_images):
            return [RegressionIssue(
                type=RegressionType.PIXEL_VARIANCE,
                severity=RegressionSeverity.BLOCKING,
                description=f"Image count mismatch: {len(prev_images)} vs {len(curr_images)}",
                details={}
            )]
        
        affected_frames = []
        max_mse = 0.0
        
        for prev_img_path, curr_img_path in zip(prev_images, curr_images):
            prev_img = np.array(Image.open(prev_img_path))
            curr_img = np.array(Image.open(curr_img_path))
            
            if prev_img.shape != curr_img.shape:
                continue
            
            # Compute MSE
            mse = np.mean((prev_img - curr_img) ** 2)
            
            if mse > thresholds.pixel_mse_threshold:
                affected_frames.append(prev_img_path.stem)
                max_mse = max(max_mse, mse)
        
        if affected_frames:
            severity = (
                RegressionSeverity.BLOCKING 
                if max_mse > 0.01  # Significant variance
                else RegressionSeverity.WARNING
            )
            
            return [RegressionIssue(
                type=RegressionType.PIXEL_VARIANCE,
                severity=severity,
                description=f"Pixel variance in {len(affected_frames)} frames, max MSE {max_mse:.6f}",
                details={
                    "affected_frames": affected_frames[:10],
                    "max_mse": max_mse,
                    "threshold": thresholds.pixel_mse_threshold,
                    "total_affected": len(affected_frames)
                }
            )]
        
        return []
    
    @staticmethod
    def _detect_from_hashes(
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        thresholds: RegressionThresholds
    ) -> List[RegressionIssue]:
        """Detect variance by comparing file hashes"""
        prev_hashes = {
            f.filepath: f.hash 
            for f in prev_manifest.output_inventory
            if f.filetype == "png"
        }
        
        curr_hashes = {
            f.filepath: f.hash
            for f in curr_manifest.output_inventory
            if f.filetype == "png"
        }
        
        # Find mismatches
        mismatches = []
        for filepath in prev_hashes:
            if filepath not in curr_hashes:
                mismatches.append(filepath)
            elif prev_hashes[filepath] != curr_hashes[filepath]:
                mismatches.append(filepath)
        
        if mismatches:
            return [RegressionIssue(
                type=RegressionType.PIXEL_VARIANCE,
                severity=RegressionSeverity.WARNING,
                description=f"Hash mismatch in {len(mismatches)} images",
                details={
                    "mismatched_files": mismatches[:10],
                    "total_mismatches": len(mismatches)
                }
            )]
        
        return []


# ============================================================================
# METADATA SCHEMA DETECTOR
# ============================================================================

class MetadataSchemaDetector:
    """Detects metadata schema changes"""
    
    @staticmethod
    def detect(
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        thresholds: RegressionThresholds
    ) -> List[RegressionIssue]:
        """
        Detect schema drift.
        
        Returns:
            List of regression issues
        """
        if not thresholds.metadata_schema_strict:
            return []  # Schema drift allowed
        
        issues = []
        
        prev_schema = MetadataSchemaDetector._extract_schema(
            prev_manifest.metadata
        )
        curr_schema = MetadataSchemaDetector._extract_schema(
            curr_manifest.metadata
        )
        
        # Find added/removed/changed fields
        added = set(curr_schema.keys()) - set(prev_schema.keys())
        removed = set(prev_schema.keys()) - set(curr_schema.keys())
        changed = []
        
        for key in set(prev_schema.keys()) & set(curr_schema.keys()):
            if prev_schema[key] != curr_schema[key]:
                changed.append(key)
        
        if added or removed or changed:
            issues.append(RegressionIssue(
                type=RegressionType.METADATA_SCHEMA,
                severity=RegressionSeverity.BLOCKING,
                description="Metadata schema changed",
                details={
                    "added_fields": list(added),
                    "removed_fields": list(removed),
                    "changed_fields": changed
                }
            ))
        
        return issues
    
    @staticmethod
    def _extract_schema(metadata: Dict[str, Any]) -> Dict[str, str]:
        """Extract schema (field names + types)"""
        schema = {}
        for key, value in metadata.items():
            schema[key] = type(value).__name__
        return schema


# ============================================================================
# PERFORMANCE REGRESSION DETECTOR
# ============================================================================

class PerformanceRegressionDetector:
    """Detects performance regressions"""
    
    @staticmethod
    def detect(
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        thresholds: RegressionThresholds
    ) -> List[RegressionIssue]:
        """
        Detect build time regression.
        
        Returns:
            List of regression issues
        """
        issues = []
        
        prev_time = prev_manifest.build_duration_seconds
        curr_time = curr_manifest.build_duration_seconds
        
        if prev_time == 0:
            return issues  # Can't compare
        
        # Compute regression percentage
        regression_pct = ((curr_time - prev_time) / prev_time) * 100
        
        if regression_pct > thresholds.build_time_regression_pct:
            severity = (
                RegressionSeverity.BLOCKING
                if regression_pct > thresholds.build_time_regression_pct * 2
                else RegressionSeverity.WARNING
            )
            
            issues.append(RegressionIssue(
                type=RegressionType.PERFORMANCE,
                severity=severity,
                description=f"Build time increased {regression_pct:.1f}%",
                details={
                    "previous_time_seconds": prev_time,
                    "current_time_seconds": curr_time,
                    "regression_percent": regression_pct,
                    "threshold": thresholds.build_time_regression_pct
                }
            ))
        
        return issues


# ============================================================================
# MAIN REGRESSION DETECTOR
# ============================================================================

class RegressionDetector:
    """
    Main regression detection coordinator.
    
    Runs all detection modules and aggregates results.
    """
    
    def __init__(self, thresholds: Optional[RegressionThresholds] = None):
        self.thresholds = thresholds or RegressionThresholds()
        
        self.detectors = [
            FrameCountDetector(),
            CameraDriftDetector(),
            PoseDriftDetector(),
            PixelVarianceDetector(),
            MetadataSchemaDetector(),
            PerformanceRegressionDetector()
        ]
    
    def detect(
        self,
        prev_manifest: DatasetManifest,
        curr_manifest: DatasetManifest,
        prev_dir: Optional[str] = None,
        curr_dir: Optional[str] = None
    ) -> RegressionComparison:
        """
        Run full regression detection.
        
        Args:
            prev_manifest: Previous build manifest
            curr_manifest: Current build manifest
            prev_dir: Previous output directory (for image comparison)
            curr_dir: Current output directory
        
        Returns:
            RegressionComparison with all detected issues
        """
        all_issues: List[RegressionIssue] = []
        
        # Run all detectors
        for detector in self.detectors:
            if isinstance(detector, PixelVarianceDetector):
                # Special handling for pixel detector
                issues = detector.detect(
                    prev_manifest, curr_manifest, self.thresholds,
                    prev_dir, curr_dir
                )
            else:
                issues = detector.detect(
                    prev_manifest, curr_manifest, self.thresholds
                )
            
            all_issues.extend(issues)
        
        # Separate blocking vs non-blocking
        blocking_issues = [
            issue for issue in all_issues
            if issue.severity == RegressionSeverity.BLOCKING
        ]
        
        # Generate recommended action
        recommended_action = self._generate_recommendation(all_issues)
        
        return RegressionComparison(
            compared_with=prev_manifest.dataset_id,
            regressions_detected=all_issues,
            blocking_issues=blocking_issues,
            passed=len(blocking_issues) == 0,
            recommended_action=recommended_action
        )
    
    def _generate_recommendation(
        self,
        issues: List[RegressionIssue]
    ) -> str:
        """Generate human-readable recommendation"""
        if not issues:
            return "No regressions detected. Build passed."
        
        blocking = [i for i in issues if i.severity == RegressionSeverity.BLOCKING]
        warnings = [i for i in issues if i.severity == RegressionSeverity.WARNING]
        
        if blocking:
            # Focus on most critical issue
            critical = blocking[0]
            
            if critical.type == RegressionType.FRAME_COUNT:
                return "Frame count changed - verify this was intentional. If so, bump major version."
            elif critical.type == RegressionType.CAMERA_DRIFT:
                return "Camera matrix drifted - check determinism enforcement and seed consistency."
            elif critical.type == RegressionType.POSE_DRIFT:
                return f"Pose drift detected in {len(critical.details.get('affected_frames', []))} frames. Review pose generation logic."
            elif critical.type == RegressionType.METADATA_SCHEMA:
                return "Metadata schema changed - this is a breaking change. Bump major version."
            elif critical.type == RegressionType.PIXEL_VARIANCE:
                return "Significant pixel variance detected. Verify determinism settings and lighting."
            else:
                return "Blocking regression detected. Review changes before proceeding."
        
        elif warnings:
            return f"{len(warnings)} warnings detected. Review before production deployment."
        
        return "All checks passed."


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def quick_regression_check(
    prev_manifest_path: str,
    curr_manifest_path: str
) -> bool:
    """
    Quick helper for regression check.
    
    Returns:
        True if no blocking regressions, False otherwise
    """
    prev_manifest = DatasetManifest.from_file(prev_manifest_path)
    curr_manifest = DatasetManifest.from_file(curr_manifest_path)
    
    detector = RegressionDetector()
    comparison = detector.detect(prev_manifest, curr_manifest)
    
    return comparison.passed


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    "FrameCountDetector",
    "CameraDriftDetector",
    "PoseDriftDetector",
    "PixelVarianceDetector",
    "MetadataSchemaDetector",
    "PerformanceRegressionDetector",
    "RegressionDetector",
    "quick_regression_check",
]

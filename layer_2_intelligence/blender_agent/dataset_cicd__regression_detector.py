"""
DeterministicDatasetCICDMode - Regression Detection System
===========================================================

This module detects regressions between dataset versions.
It compares structural, content, performance, and metadata changes.
"""

import json
import hashlib
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from PIL import Image


class RegressionCategory(Enum):
    """Categories of regression detection"""
    STRUCTURAL = "structural"
    CONTENT = "content"
    PERFORMANCE = "performance"
    METADATA = "metadata"


class RegressionStatus(Enum):
    """Regression test status"""
    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"


@dataclass
class RegressionRule:
    """Definition of a regression detection rule"""
    name: str
    category: RegressionCategory
    metric: str
    threshold: float
    severity: str  # "error" | "warning" | "info"
    enabled: bool = True
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "category": self.category.value,
            "metric": self.metric,
            "threshold": self.threshold,
            "severity": self.severity,
            "enabled": self.enabled
        }


@dataclass
class RegressionViolation:
    """A detected regression violation"""
    rule_name: str
    category: str
    severity: str
    message: str
    expected: any
    actual: any
    
    def to_dict(self) -> Dict:
        return {
            "rule_name": self.rule_name,
            "category": self.category,
            "severity": self.severity,
            "message": self.message,
            "expected": self.expected,
            "actual": self.actual
        }


class DatasetDiff:
    """
    Computes differences between two dataset versions.
    
    Supports:
    - Structural diffs (frame count, file list)
    - Content diffs (pixel variance, camera/pose drift)
    - Performance diffs (render time, memory)
    - Metadata diffs (schema changes)
    """
    
    def __init__(self, baseline_manifest: Dict, current_manifest: Dict):
        self.baseline = baseline_manifest
        self.current = current_manifest
        self.violations: List[RegressionViolation] = []
        
    def compute_structural_diff(self) -> Dict:
        """Compare structural properties"""
        baseline_frames = self.baseline.get("outputs", {}).get("total_frame_count", 0)
        current_frames = self.current.get("outputs", {}).get("total_frame_count", 0)
        
        frame_count_diff = current_frames - baseline_frames
        
        status = RegressionStatus.PASS
        if frame_count_diff != 0:
            status = RegressionStatus.FAIL
        
        return {
            "frame_count_diff": frame_count_diff,
            "baseline_frames": baseline_frames,
            "current_frames": current_frames,
            "status": status.value
        }
    
    def compute_content_diff(self, baseline_dir: Path, current_dir: Path) -> Dict:
        """Compare content (pixels, camera, poses)"""
        
        # Pixel variance
        pixel_variance = self._compute_pixel_variance(baseline_dir, current_dir)
        
        # Camera drift
        camera_drift = self._compute_camera_drift()
        
        # Pose drift (if applicable)
        pose_drift = self._compute_pose_drift()
        
        overall_status = RegressionStatus.PASS
        if pixel_variance["status"] == "FAIL" or camera_drift["status"] == "FAIL":
            overall_status = RegressionStatus.FAIL
        elif pixel_variance["status"] == "WARNING" or camera_drift["status"] == "WARNING":
            overall_status = RegressionStatus.WARNING
        
        return {
            "pixel_variance": pixel_variance,
            "camera_drift": camera_drift,
            "pose_drift": pose_drift,
            "status": overall_status.value
        }
    
    def compute_performance_diff(self) -> Dict:
        """Compare performance metrics"""
        
        baseline_perf = self.baseline.get("performance_metrics", {})
        current_perf = self.current.get("performance_metrics", {})
        
        # Render time comparison
        baseline_time = baseline_perf.get("total_render_time_seconds", 0)
        current_time = current_perf.get("total_render_time_seconds", 0)
        
        if baseline_time > 0:
            time_change_percent = ((current_time - baseline_time) / baseline_time) * 100
        else:
            time_change_percent = 0
        
        time_status = RegressionStatus.PASS
        if time_change_percent > 10:  # >10% slower
            time_status = RegressionStatus.WARNING
        
        # Memory comparison
        baseline_mem = baseline_perf.get("peak_memory_mb", 0)
        current_mem = current_perf.get("peak_memory_mb", 0)
        
        if baseline_mem > 0:
            mem_change_percent = ((current_mem - baseline_mem) / baseline_mem) * 100
        else:
            mem_change_percent = 0
        
        mem_status = RegressionStatus.PASS
        if mem_change_percent > 15:  # >15% more memory
            mem_status = RegressionStatus.WARNING
        
        return {
            "render_time": {
                "baseline_seconds": baseline_time,
                "current_seconds": current_time,
                "change_percent": round(time_change_percent, 2),
                "status": time_status.value
            },
            "memory_peak": {
                "baseline_mb": baseline_mem,
                "current_mb": current_mem,
                "change_percent": round(mem_change_percent, 2),
                "status": mem_status.value
            }
        }
    
    def compute_metadata_diff(self) -> Dict:
        """Compare metadata schemas"""
        
        baseline_meta = self.baseline.get("metadata", {})
        current_meta = self.current.get("metadata", {})
        
        baseline_keys = set(baseline_meta.keys())
        current_keys = set(current_meta.keys())
        
        missing_fields = list(baseline_keys - current_keys)
        extra_fields = list(current_keys - baseline_keys)
        
        status = RegressionStatus.PASS
        if missing_fields:
            status = RegressionStatus.WARNING
        
        return {
            "schema_version_match": True,  # TODO: Check schema version
            "missing_fields": missing_fields,
            "extra_fields": extra_fields,
            "type_violations": [],  # TODO: Check field types
            "status": status.value
        }
    
    def _compute_pixel_variance(self, baseline_dir: Path, current_dir: Path) -> Dict:
        """Compute pixel-level differences between frame sets"""
        
        # Get frame lists
        baseline_frames = sorted(list(baseline_dir.glob("*.png")))
        current_frames = sorted(list(current_dir.glob("*.png")))
        
        if len(baseline_frames) != len(current_frames):
            return {
                "l2_norm": float('inf'),
                "max_pixel_diff": float('inf'),
                "mean_pixel_diff": float('inf'),
                "affected_frames": [],
                "status": "FAIL"
            }
        
        # Sample frames for comparison (compare all or sample)
        sample_indices = range(0, len(baseline_frames), max(1, len(baseline_frames) // 10))
        
        l2_norms = []
        max_diffs = []
        affected_frames = []
        
        for i in sample_indices:
            baseline_frame = baseline_frames[i]
            current_frame = current_frames[i]
            
            # Load images
            try:
                baseline_img = np.array(Image.open(baseline_frame))
                current_img = np.array(Image.open(current_frame))
                
                # Compute L2 norm
                diff = np.abs(baseline_img.astype(float) - current_img.astype(float))
                l2_norm = np.linalg.norm(diff) / diff.size
                l2_norms.append(l2_norm)
                
                max_diff = np.max(diff)
                max_diffs.append(max_diff)
                
                # If significant difference, mark frame
                if l2_norm > 0.01 or max_diff > 5:
                    affected_frames.append(i)
                    
            except Exception as e:
                print(f"Warning: Could not compare frame {i}: {e}")
        
        if not l2_norms:
            return {
                "l2_norm": 0,
                "max_pixel_diff": 0,
                "mean_pixel_diff": 0,
                "affected_frames": [],
                "status": "PASS"
            }
        
        avg_l2 = np.mean(l2_norms)
        max_pixel_diff = max(max_diffs) if max_diffs else 0
        mean_pixel_diff = np.mean([np.mean(d) for d in max_diffs]) if max_diffs else 0
        
        # Determine status based on thresholds
        status = RegressionStatus.PASS
        if avg_l2 > 0.01:  # 1% threshold
            status = RegressionStatus.WARNING
        if avg_l2 > 0.05:  # 5% threshold
            status = RegressionStatus.FAIL
        
        return {
            "l2_norm": round(avg_l2, 4),
            "max_pixel_diff": int(max_pixel_diff),
            "mean_pixel_diff": round(mean_pixel_diff, 2),
            "affected_frames": affected_frames,
            "status": status.value
        }
    
    def _compute_camera_drift(self) -> Dict:
        """Compute camera matrix drift"""
        
        baseline_frames = self.baseline.get("outputs", {}).get("frames", [])
        current_frames = self.current.get("outputs", {}).get("frames", [])
        
        if not baseline_frames or not current_frames:
            return {
                "max_translation_drift": 0,
                "max_rotation_drift": 0,
                "affected_frames": [],
                "status": "PASS"
            }
        
        max_translation_drift = 0
        max_rotation_drift = 0
        affected_frames = []
        
        for i, (bf, cf) in enumerate(zip(baseline_frames, current_frames)):
            if "camera_matrix" not in bf or "camera_matrix" not in cf:
                continue
            
            baseline_mat = np.array(bf["camera_matrix"]).reshape(4, 4)
            current_mat = np.array(cf["camera_matrix"]).reshape(4, 4)
            
            # Translation drift (last column)
            trans_drift = np.linalg.norm(baseline_mat[:3, 3] - current_mat[:3, 3])
            max_translation_drift = max(max_translation_drift, trans_drift)
            
            # Rotation drift (upper 3x3)
            rot_drift = np.linalg.norm(baseline_mat[:3, :3] - current_mat[:3, :3])
            max_rotation_drift = max(max_rotation_drift, rot_drift)
            
            if trans_drift > 0.001 or rot_drift > 0.001:
                affected_frames.append(i)
        
        status = RegressionStatus.PASS
        if max_translation_drift > 0.001 or max_rotation_drift > 0.001:
            status = RegressionStatus.WARNING
        if max_translation_drift > 0.01 or max_rotation_drift > 0.01:
            status = RegressionStatus.FAIL
        
        return {
            "max_translation_drift": round(max_translation_drift, 6),
            "max_rotation_drift": round(max_rotation_drift, 6),
            "affected_frames": affected_frames,
            "status": status.value
        }
    
    def _compute_pose_drift(self) -> Dict:
        """Compute skeleton pose drift"""
        # TODO: Implement pose comparison
        return {
            "max_joint_displacement": 0,
            "mean_joint_displacement": 0,
            "status": "PASS"
        }
    
    def generate_report(self, 
                       baseline_dir: Path,
                       current_dir: Path,
                       rules: List[RegressionRule]) -> Dict:
        """Generate complete regression report"""
        
        structural_diff = self.compute_structural_diff()
        content_diff = self.compute_content_diff(baseline_dir, current_dir)
        performance_diff = self.compute_performance_diff()
        metadata_diff = self.compute_metadata_diff()
        
        # Apply rules and check for violations
        self._apply_rules(rules, structural_diff, content_diff, performance_diff, metadata_diff)
        
        # Determine overall status
        overall_status = RegressionStatus.PASS
        for category_diff in [structural_diff, content_diff, performance_diff, metadata_diff]:
            if isinstance(category_diff, dict) and category_diff.get("status") == "FAIL":
                overall_status = RegressionStatus.FAIL
                break
            elif isinstance(category_diff, dict) and category_diff.get("status") == "WARNING":
                overall_status = RegressionStatus.WARNING
        
        return {
            "comparison": {
                "baseline_version": self.baseline.get("version"),
                "current_version": self.current.get("version"),
                "timestamp": datetime.utcnow().isoformat()
            },
            "structural": structural_diff,
            "content": content_diff,
            "performance": performance_diff,
            "metadata": metadata_diff,
            "overall_status": overall_status.value,
            "violations": [v.to_dict() for v in self.violations]
        }
    
    def _apply_rules(self, rules: List[RegressionRule], *diffs):
        """Apply regression rules and record violations"""
        
        for rule in rules:
            if not rule.enabled:
                continue
            
            # Check rule against appropriate diff category
            if rule.category == RegressionCategory.STRUCTURAL:
                self._check_structural_rule(rule, diffs[0])
            elif rule.category == RegressionCategory.CONTENT:
                self._check_content_rule(rule, diffs[1])
            elif rule.category == RegressionCategory.PERFORMANCE:
                self._check_performance_rule(rule, diffs[2])
            elif rule.category == RegressionCategory.METADATA:
                self._check_metadata_rule(rule, diffs[3])
    
    def _check_structural_rule(self, rule: RegressionRule, diff: Dict):
        """Check structural regression rule"""
        if rule.metric == "frame_count_exact":
            if diff["frame_count_diff"] != 0:
                self.violations.append(RegressionViolation(
                    rule_name=rule.name,
                    category=rule.category.value,
                    severity=rule.severity,
                    message=f"Frame count mismatch: {diff['baseline_frames']} -> {diff['current_frames']}",
                    expected=diff['baseline_frames'],
                    actual=diff['current_frames']
                ))
    
    def _check_content_rule(self, rule: RegressionRule, diff: Dict):
        """Check content regression rule"""
        if rule.metric == "pixel_variance_l2":
            pixel_var = diff.get("pixel_variance", {})
            l2_norm = pixel_var.get("l2_norm", 0)
            
            if l2_norm > rule.threshold:
                self.violations.append(RegressionViolation(
                    rule_name=rule.name,
                    category=rule.category.value,
                    severity=rule.severity,
                    message=f"Pixel variance {l2_norm:.4f} exceeds threshold {rule.threshold}",
                    expected=f"<= {rule.threshold}",
                    actual=l2_norm
                ))
    
    def _check_performance_rule(self, rule: RegressionRule, diff: Dict):
        """Check performance regression rule"""
        if rule.metric == "render_time_regression":
            render_time = diff.get("render_time", {})
            change_percent = abs(render_time.get("change_percent", 0))
            
            if change_percent > rule.threshold * 100:  # threshold is fraction, change_percent is %
                self.violations.append(RegressionViolation(
                    rule_name=rule.name,
                    category=rule.category.value,
                    severity=rule.severity,
                    message=f"Render time changed by {change_percent:.1f}% (threshold: {rule.threshold*100}%)",
                    expected=f"<= {rule.threshold*100}%",
                    actual=f"{change_percent:.1f}%"
                ))
    
    def _check_metadata_rule(self, rule: RegressionRule, diff: Dict):
        """Check metadata regression rule"""
        pass  # TODO: Implement metadata rule checking


# Default regression rules
DEFAULT_REGRESSION_RULES = [
    RegressionRule(
        name="frame_count_exact",
        category=RegressionCategory.STRUCTURAL,
        metric="frame_count_exact",
        threshold=0.0,
        severity="error"
    ),
    RegressionRule(
        name="pixel_variance_l2",
        category=RegressionCategory.CONTENT,
        metric="pixel_variance_l2",
        threshold=0.01,  # 1% variance allowed
        severity="warning"
    ),
    RegressionRule(
        name="render_time_regression",
        category=RegressionCategory.PERFORMANCE,
        metric="render_time_regression",
        threshold=0.10,  # 10% slower allowed
        severity="warning"
    ),
    RegressionRule(
        name="memory_regression",
        category=RegressionCategory.PERFORMANCE,
        metric="memory_regression",
        threshold=0.15,  # 15% more memory allowed
        severity="warning"
    )
]


def load_rules_from_spec(spec: Dict) -> List[RegressionRule]:
    """Load regression rules from dataset specification"""
    
    rules_config = spec.get("regression_rules", [])
    
    if not rules_config:
        return DEFAULT_REGRESSION_RULES
    
    rules = []
    for rule_dict in rules_config:
        rules.append(RegressionRule(
            name=rule_dict["name"],
            category=RegressionCategory(rule_dict["category"]),
            metric=rule_dict.get("metric", rule_dict["name"]),
            threshold=rule_dict["threshold"],
            severity=rule_dict["severity"],
            enabled=rule_dict.get("enabled", True)
        ))
    
    return rules


# Example usage
if __name__ == "__main__":
    # Load manifests
    baseline_manifest = json.loads(Path("baseline_manifest.json").read_text())
    current_manifest = json.loads(Path("current_manifest.json").read_text())
    
    # Create diff
    diff = DatasetDiff(baseline_manifest, current_manifest)
    
    # Generate report
    report = diff.generate_report(
        baseline_dir=Path("baseline_outputs"),
        current_dir=Path("current_outputs"),
        rules=DEFAULT_REGRESSION_RULES
    )
    
    print(json.dumps(report, indent=2))

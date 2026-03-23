"""
DeterministicDatasetCICDMode - Determinism Enforcement Module
================================================================

This module enforces deterministic execution of Blender-based dataset generation.
It validates settings, locks random sources, and detects violations.

Philosophy: If a dataset cannot be rebuilt bit-for-bit, it is INVALID.
"""

import bpy
import random
import numpy as np
import hashlib
import json
from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


class DeterminismLevel(Enum):
    """Levels of determinism enforcement"""
    STRICT = "strict"            # Bit-for-bit reproducibility required
    REPRODUCIBLE = "reproducible"  # Statistical equivalence
    RELAXED = "relaxed"          # Best-effort determinism


class ViolationSeverity(Enum):
    """Severity levels for determinism violations"""
    BLOCKER = "blocker"    # Must fix, build fails
    ERROR = "error"        # Should fix, build fails in strict mode
    WARNING = "warning"    # Should review, build continues
    INFO = "info"          # Informational only


@dataclass
class DeterminismViolation:
    """Record of a determinism violation"""
    type: str
    message: str
    severity: ViolationSeverity
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    context: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "type": self.type,
            "message": self.message,
            "severity": self.severity.value,
            "timestamp": self.timestamp,
            "context": self.context
        }


@dataclass
class RandomSeeds:
    """Container for all random seeds"""
    global_seed: int = 42
    blender_seed: int = 42
    python_seed: int = 42
    numpy_seed: int = 42
    module_seeds: Dict[str, int] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "global_seed": self.global_seed,
            "blender_seed": self.blender_seed,
            "python_seed": self.python_seed,
            "numpy_seed": self.numpy_seed,
            "module_seeds": self.module_seeds
        }


class DeterminismEnforcer:
    """
    Core enforcement engine for deterministic dataset generation.
    
    Responsibilities:
    - Validate Blender scene settings
    - Lock all random sources
    - Detect non-deterministic features
    - Block unsafe operations
    - Generate determinism reports
    """
    
    def __init__(self, level: DeterminismLevel, seeds: RandomSeeds):
        self.level = level
        self.seeds = seeds
        self.violations: List[DeterminismViolation] = []
        self.validated = False
        
    def enforce(self, scene: bpy.types.Scene) -> bool:
        """
        Main enforcement method. Returns True if scene is deterministic.
        Raises exception in STRICT mode if violations found.
        """
        print(f"[DeterminismEnforcer] Enforcing {self.level.value} determinism...")
        
        # Step 1: Lock random sources
        self._lock_randomness()
        
        # Step 2: Validate Blender settings
        self._validate_blender_settings(scene)
        
        # Step 3: Validate render settings
        self._validate_render_settings(scene)
        
        # Step 4: Check for non-deterministic features
        self._check_non_deterministic_features(scene)
        
        # Step 5: Determine if validated
        self.validated = self._compute_validation_status()
        
        # Step 6: Handle violations based on level
        if not self.validated:
            self._handle_violations()
        
        print(f"[DeterminismEnforcer] Validation: {'PASS' if self.validated else 'FAIL'}")
        return self.validated
    
    def _lock_randomness(self):
        """Lock all random number generators"""
        print(f"[DeterminismEnforcer] Locking random seeds...")
        
        # Python random module
        random.seed(self.seeds.python_seed)
        
        # NumPy random
        np.random.seed(self.seeds.numpy_seed)
        
        # Blender Cycles seed
        for scene in bpy.data.scenes:
            scene.cycles.seed = self.seeds.blender_seed
            
        print(f"[DeterminismEnforcer] Seeds locked: "
              f"Python={self.seeds.python_seed}, "
              f"NumPy={self.seeds.numpy_seed}, "
              f"Blender={self.seeds.blender_seed}")
    
    def _validate_blender_settings(self, scene: bpy.types.Scene):
        """Validate core Blender settings"""
        
        # Check render engine
        if scene.render.engine == 'BLENDER_EEVEE':
            self.violations.append(DeterminismViolation(
                type="render_engine_non_deterministic",
                message="Eevee render engine is non-deterministic. Use Cycles only.",
                severity=ViolationSeverity.BLOCKER,
                context={"engine": scene.render.engine}
            ))
        
        # Check device type (STRICT mode only allows CPU)
        if self.level == DeterminismLevel.STRICT:
            if scene.cycles.device != 'CPU':
                self.violations.append(DeterminismViolation(
                    type="gpu_rendering_non_deterministic",
                    message="GPU rendering has hardware variance. CPU only in STRICT mode.",
                    severity=ViolationSeverity.BLOCKER,
                    context={"device": scene.cycles.device}
                ))
    
    def _validate_render_settings(self, scene: bpy.types.Scene):
        """Validate Cycles render settings"""
        
        if scene.render.engine != 'CYCLES':
            return  # Already flagged in _validate_blender_settings
        
        # Adaptive sampling is non-deterministic
        if scene.cycles.use_adaptive_sampling:
            self.violations.append(DeterminismViolation(
                type="adaptive_sampling_enabled",
                message="Adaptive sampling is non-deterministic. Disable in STRICT mode.",
                severity=ViolationSeverity.BLOCKER if self.level == DeterminismLevel.STRICT else ViolationSeverity.WARNING,
                context={"use_adaptive_sampling": True}
            ))
        
        # Denoising can be non-deterministic
        if scene.cycles.use_denoising:
            severity = ViolationSeverity.BLOCKER if self.level == DeterminismLevel.STRICT else ViolationSeverity.WARNING
            self.violations.append(DeterminismViolation(
                type="denoising_enabled",
                message="Denoising may be non-deterministic (especially GPU denoising).",
                severity=severity,
                context={"use_denoising": True}
            ))
        
        # Check sample count is fixed
        if scene.cycles.samples <= 0:
            self.violations.append(DeterminismViolation(
                type="invalid_sample_count",
                message="Sample count must be > 0 and fixed.",
                severity=ViolationSeverity.ERROR,
                context={"samples": scene.cycles.samples}
            ))
    
    def _check_non_deterministic_features(self, scene: bpy.types.Scene):
        """Check for other non-deterministic Blender features"""
        
        # Light tree (acceleration structure, can have variance)
        if hasattr(scene.cycles, 'use_light_tree'):
            if scene.cycles.use_light_tree:
                self.violations.append(DeterminismViolation(
                    type="light_tree_enabled",
                    message="Light tree acceleration may introduce variance.",
                    severity=ViolationSeverity.WARNING,
                    context={"use_light_tree": True}
                ))
        
        # Check for dynamic modifiers (simulation, particles)
        for obj in scene.objects:
            for mod in obj.modifiers:
                if mod.type in ['DYNAMIC_PAINT', 'FLUID', 'SOFT_BODY', 'CLOTH']:
                    self.violations.append(DeterminismViolation(
                        type="physics_simulation_modifier",
                        message=f"Physics modifier '{mod.type}' may be non-deterministic. "
                                f"Use baked simulation cache.",
                        severity=ViolationSeverity.WARNING,
                        context={
                            "object": obj.name,
                            "modifier_type": mod.type
                        }
                    ))
    
    def _compute_validation_status(self) -> bool:
        """Determine if validation passed based on severity of violations"""
        if not self.violations:
            return True
        
        # In STRICT mode, any BLOCKER or ERROR fails validation
        if self.level == DeterminismLevel.STRICT:
            for v in self.violations:
                if v.severity in [ViolationSeverity.BLOCKER, ViolationSeverity.ERROR]:
                    return False
        
        # In REPRODUCIBLE mode, only BLOCKER fails
        elif self.level == DeterminismLevel.REPRODUCIBLE:
            for v in self.violations:
                if v.severity == ViolationSeverity.BLOCKER:
                    return False
        
        # RELAXED mode passes unless explicit blocker
        return True
    
    def _handle_violations(self):
        """Handle violations based on determinism level"""
        if self.level == DeterminismLevel.STRICT:
            print("\n[DETERMINISM VIOLATIONS DETECTED]\n")
            for v in self.violations:
                print(f"  {v.severity.value.upper()}: {v.message}")
                if v.context:
                    print(f"    Context: {v.context}")
            
            # Raise exception to abort build
            raise DeterminismViolationError(
                f"Determinism validation failed with {len(self.violations)} violation(s). "
                f"Fix violations or use REPRODUCIBLE mode."
            )
        
        elif self.level == DeterminismLevel.REPRODUCIBLE:
            print("\n[DETERMINISM WARNINGS]\n")
            for v in self.violations:
                if v.severity != ViolationSeverity.INFO:
                    print(f"  {v.severity.value.upper()}: {v.message}")
        
        # RELAXED mode just logs
        else:
            print(f"[DeterminismEnforcer] {len(self.violations)} informational notice(s)")
    
    def get_report(self) -> Dict:
        """Generate determinism validation report"""
        return {
            "level": self.level.value,
            "validated": self.validated,
            "violations": [v.to_dict() for v in self.violations],
            "random_seeds": self.seeds.to_dict(),
            "blender_settings_snapshot": self._get_blender_settings_snapshot()
        }
    
    def _get_blender_settings_snapshot(self) -> Dict:
        """Capture critical Blender settings for report"""
        scene = bpy.context.scene
        
        snapshot = {
            "render_engine": scene.render.engine,
            "blender_version": bpy.app.version_string,
        }
        
        if scene.render.engine == 'CYCLES':
            snapshot.update({
                "device_type": scene.cycles.device,
                "samples": scene.cycles.samples,
                "use_denoising": scene.cycles.use_denoising,
                "use_adaptive_sampling": scene.cycles.use_adaptive_sampling,
                "seed": scene.cycles.seed,
            })
        
        return snapshot
    
    def compute_reproducibility_hash(self, output_files: List[Path]) -> str:
        """
        Compute composite hash of all output files.
        Used for rebuild verification.
        """
        print(f"[DeterminismEnforcer] Computing reproducibility hash for {len(output_files)} files...")
        
        # Sort files for deterministic ordering
        sorted_files = sorted(output_files, key=lambda p: str(p))
        
        # Compute SHA-256 of concatenated hashes
        hasher = hashlib.sha256()
        
        for file_path in sorted_files:
            if file_path.exists():
                file_hash = self._hash_file(file_path)
                hasher.update(file_hash.encode('utf-8'))
        
        composite_hash = hasher.hexdigest()
        print(f"[DeterminismEnforcer] Reproducibility hash: {composite_hash}")
        
        return composite_hash
    
    @staticmethod
    def _hash_file(file_path: Path) -> str:
        """Compute SHA-256 hash of a file"""
        sha256 = hashlib.sha256()
        
        with open(file_path, 'rb') as f:
            # Read in chunks for memory efficiency
            for chunk in iter(lambda: f.read(65536), b''):
                sha256.update(chunk)
        
        return sha256.hexdigest()


class DeterminismViolationError(Exception):
    """Raised when determinism violations prevent build"""
    pass


def create_enforcer_from_spec(dataset_spec: Dict) -> DeterminismEnforcer:
    """Factory function to create enforcer from dataset specification"""
    
    # Parse determinism level
    level_str = dataset_spec.get("determinism_level", "strict")
    level = DeterminismLevel(level_str)
    
    # Parse random seeds
    seeds_config = dataset_spec.get("random_seeds", {})
    seeds = RandomSeeds(
        global_seed=seeds_config.get("global_seed", 42),
        blender_seed=seeds_config.get("blender_seed", 42),
        python_seed=seeds_config.get("python_seed", 42),
        numpy_seed=seeds_config.get("numpy_seed", 42),
        module_seeds=seeds_config.get("module_seeds", {})
    )
    
    return DeterminismEnforcer(level=level, seeds=seeds)


# Example usage
if __name__ == "__main__":
    # Example: Enforce strict determinism
    seeds = RandomSeeds(
        global_seed=42,
        blender_seed=42,
        python_seed=42,
        numpy_seed=42
    )
    
    enforcer = DeterminismEnforcer(
        level=DeterminismLevel.STRICT,
        seeds=seeds
    )
    
    # Validate current scene
    try:
        scene = bpy.context.scene
        is_valid = enforcer.enforce(scene)
        
        if is_valid:
            print("✓ Scene is deterministic")
        else:
            print("✗ Scene has determinism issues")
        
        # Get report
        report = enforcer.get_report()
        print(json.dumps(report, indent=2))
        
    except DeterminismViolationError as e:
        print(f"Build aborted: {e}")

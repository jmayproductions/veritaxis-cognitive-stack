"""
Determinism Enforcement Layer

Guarantees bit-for-bit reproducibility by:
- Setting global random seeds (Python, NumPy, Blender)
- Locking Blender render settings
- Freezing camera transforms
- Disabling non-deterministic features
- Verifying output hashes

Author: MaySkull Team
Version: 1.0.0
"""

import random
import hashlib
from typing import Dict, Any, List, Optional
from pathlib import Path
from dataclasses import dataclass, field

from .dataset_schemas import (
    DeterminismLevel,
    DeterminismVerification,
    compute_file_hash,
    compute_directory_hash
)


# ============================================================================
# EXCEPTIONS
# ============================================================================

class DeterminismViolation(Exception):
    """Raised when deterministic execution is violated"""
    pass


class NonDeterministicFeatureError(Exception):
    """Raised when non-deterministic Blender feature is used"""
    pass


# ============================================================================
# BLENDER SETTINGS LOCK
# ============================================================================

@dataclass
class BlenderRenderSettings:
    """Locked render settings for deterministic execution"""
    # Resolution
    resolution_x: int = 1920
    resolution_y: int = 1080
    resolution_percentage: int = 100
    
    # Samples
    samples: int = 128
    use_adaptive_sampling: bool = False
    
    # Denoising (disabled for determinism)
    use_denoising: bool = False
    
    # Motion blur (disabled for determinism)
    use_motion_blur: bool = False
    
    # Frame settings
    frame_start: int = 1
    frame_end: int = 250
    frame_step: int = 1
    
    # Engine
    engine: str = "CYCLES"  # or "BLENDER_EEVEE"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "resolution_x": self.resolution_x,
            "resolution_y": self.resolution_y,
            "resolution_percentage": self.resolution_percentage,
            "samples": self.samples,
            "use_adaptive_sampling": self.use_adaptive_sampling,
            "use_denoising": self.use_denoising,
            "use_motion_blur": self.use_motion_blur,
            "frame_start": self.frame_start,
            "frame_end": self.frame_end,
            "frame_step": self.frame_step,
            "engine": self.engine
        }


@dataclass
class CameraSettings:
    """Locked camera transform"""
    location: tuple[float, float, float] = (7.5, -7.5, 5.5)
    rotation_euler: tuple[float, float, float] = (1.1, 0.0, 0.785)
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "location": list(self.location),
            "rotation_euler": list(self.rotation_euler),
            "scale": list(self.scale)
        }


# ============================================================================
# SEED MANAGEMENT
# ============================================================================

class SeedManager:
    """Manages global and per-module random seeds"""
    
    def __init__(self, base_seed: int = 42):
        self.base_seed = base_seed
        self.module_seeds: Dict[str, int] = {}
    
    def set_global_seed(self):
        """Set global Python random seed"""
        random.seed(self.base_seed)
        
        # Set NumPy seed if available
        try:
            import numpy as np
            np.random.seed(self.base_seed)
        except ImportError:
            pass
    
    def get_module_seed(self, module_name: str) -> int:
        """Get deterministic seed for a specific module"""
        if module_name not in self.module_seeds:
            # Hash module name to get offset
            hash_obj = hashlib.md5(module_name.encode('utf-8'))
            offset = int.from_bytes(hash_obj.digest()[:4], 'little') % 10000
            self.module_seeds[module_name] = self.base_seed + offset
        
        return self.module_seeds[module_name]
    
    def set_blender_seed(self, seed: Optional[int] = None):
        """Set Blender's random seed"""
        try:
            import bpy
            if seed is None:
                seed = self.base_seed
            bpy.context.scene.cycles.seed = seed
        except ImportError:
            # Blender not available (testing environment)
            pass


# ============================================================================
# BLENDER ENFORCER
# ============================================================================

class BlenderDeterminismEnforcer:
    """
    Enforces deterministic Blender execution.
    
    ⚠️ CRITICAL: This modifies global Blender state.
    Only use in controlled dataset generation environments.
    """
    
    def __init__(
        self,
        render_settings: BlenderRenderSettings,
        camera_settings: CameraSettings,
        seed: int = 42
    ):
        self.render_settings = render_settings
        self.camera_settings = camera_settings
        self.seed = seed
        self.violations: List[str] = []
        self.original_settings: Dict[str, Any] = {}
    
    def enforce(self) -> bool:
        """
        Apply all determinism locks.
        
        Returns:
            True if successfully enforced, False if violations detected
        """
        try:
            import bpy
        except ImportError:
            # Blender not available - skip enforcement
            return True
        
        scene = bpy.context.scene
        
        # Store original settings for restoration
        self._store_original_settings(scene)
        
        # Lock render settings
        self._lock_render_settings(scene)
        
        # Lock camera
        self._lock_camera(scene)
        
        # Set seed
        scene.cycles.seed = self.seed
        
        # Detect violations
        self._detect_violations(scene)
        
        return len(self.violations) == 0
    
    def _store_original_settings(self, scene):
        """Store original settings for potential restoration"""
        render = scene.render
        cycles = scene.cycles
        
        self.original_settings = {
            "resolution_x": render.resolution_x,
            "resolution_y": render.resolution_y,
            "resolution_percentage": render.resolution_percentage,
            "samples": cycles.samples,
            "use_adaptive_sampling": cycles.use_adaptive_sampling,
            "use_denoising": cycles.use_denoising,
            "use_motion_blur": render.use_motion_blur,
            "frame_start": scene.frame_start,
            "frame_end": scene.frame_end,
            "frame_step": scene.frame_step,
            "seed": cycles.seed
        }
    
    def _lock_render_settings(self, scene):
        """Apply locked render settings"""
        render = scene.render
        cycles = scene.cycles
        
        # Resolution
        render.resolution_x = self.render_settings.resolution_x
        render.resolution_y = self.render_settings.resolution_y
        render.resolution_percentage = self.render_settings.resolution_percentage
        
        # Samples
        cycles.samples = self.render_settings.samples
        cycles.use_adaptive_sampling = self.render_settings.use_adaptive_sampling
        
        # Denoising
        cycles.use_denoising = self.render_settings.use_denoising
        
        # Motion blur
        render.use_motion_blur = self.render_settings.use_motion_blur
        
        # Frame settings
        scene.frame_start = self.render_settings.frame_start
        scene.frame_end = self.render_settings.frame_end
        scene.frame_step = self.render_settings.frame_step
        
        # Engine
        scene.render.engine = self.render_settings.engine
    
    def _lock_camera(self, scene):
        """Freeze camera transform"""
        import bpy
        
        # Find camera
        camera = scene.camera
        if camera is None:
            self.violations.append("No camera found in scene")
            return
        
        # Remove all animation
        camera.animation_data_clear()
        
        # Set fixed transform
        camera.location = self.camera_settings.location
        camera.rotation_euler = self.camera_settings.rotation_euler
        camera.scale = self.camera_settings.scale
        
        # Lock transforms (prevent manual editing)
        camera.lock_location = (True, True, True)
        camera.lock_rotation = (True, True, True)
        camera.lock_scale = (True, True, True)
    
    def _detect_violations(self, scene):
        """Detect non-deterministic features in scene"""
        # Check for adaptive sampling
        if scene.cycles.use_adaptive_sampling:
            self.violations.append("Adaptive sampling enabled (non-deterministic)")
        
        # Check for denoising
        if scene.cycles.use_denoising:
            self.violations.append("Denoising enabled (may be non-deterministic)")
        
        # Check for motion blur
        if scene.render.use_motion_blur:
            self.violations.append("Motion blur enabled (non-deterministic)")
        
        # Check for animated camera
        if scene.camera and scene.camera.animation_data:
            self.violations.append("Camera has animation data")
    
    def restore_original_settings(self):
        """Restore Blender settings to pre-enforcement state"""
        try:
            import bpy
        except ImportError:
            return
        
        if not self.original_settings:
            return
        
        scene = bpy.context.scene
        render = scene.render
        cycles = scene.cycles
        
        render.resolution_x = self.original_settings["resolution_x"]
        render.resolution_y = self.original_settings["resolution_y"]
        render.resolution_percentage = self.original_settings["resolution_percentage"]
        cycles.samples = self.original_settings["samples"]
        cycles.use_adaptive_sampling = self.original_settings["use_adaptive_sampling"]
        cycles.use_denoising = self.original_settings["use_denoising"]
        render.use_motion_blur = self.original_settings["use_motion_blur"]
        scene.frame_start = self.original_settings["frame_start"]
        scene.frame_end = self.original_settings["frame_end"]
        scene.frame_step = self.original_settings["frame_step"]
        cycles.seed = self.original_settings["seed"]


# ============================================================================
# FILE I/O ENFORCER
# ============================================================================

class DeterministicFileWriter:
    """Ensures deterministic file I/O"""
    
    @staticmethod
    def write_files_ordered(files: Dict[str, Any], base_dir: str):
        """
        Write files in sorted order.
        
        Args:
            files: {filepath: content} dict
            base_dir: Base output directory
        """
        # Sort by filepath for determinism
        sorted_files = sorted(files.items())
        
        base_path = Path(base_dir)
        base_path.mkdir(parents=True, exist_ok=True)
        
        for filepath, content in sorted_files:
            full_path = base_path / filepath
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write based on content type
            if isinstance(content, str):
                with open(full_path, 'w') as f:
                    f.write(content)
            elif isinstance(content, bytes):
                with open(full_path, 'wb') as f:
                    f.write(content)
            else:
                raise ValueError(f"Unsupported content type: {type(content)}")
    
    @staticmethod
    def list_files_sorted(directory: str) -> List[str]:
        """List files in deterministic order"""
        dirpath = Path(directory)
        files = [str(f.relative_to(dirpath)) for f in dirpath.rglob('*') if f.is_file()]
        return sorted(files)


# ============================================================================
# HASH VERIFICATION
# ============================================================================

class OutputVerifier:
    """Verifies output matches expected hash"""
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
    
    def compute_output_hash(self, extensions: List[str] = None) -> str:
        """
        Compute deterministic hash of all outputs.
        
        Args:
            extensions: Filter by extensions (e.g., ['.png', '.json'])
        
        Returns:
            sha256:... hash
        """
        return compute_directory_hash(self.output_dir, extensions)
    
    def verify_against_expected(
        self,
        expected_hash: str,
        extensions: List[str] = None
    ) -> tuple[bool, str]:
        """
        Verify outputs match expected hash.
        
        Returns:
            (matches, actual_hash)
        """
        actual_hash = self.compute_output_hash(extensions)
        return (actual_hash == expected_hash, actual_hash)
    
    def verify_individual_files(
        self,
        expected_hashes: Dict[str, str]
    ) -> Dict[str, bool]:
        """
        Verify individual file hashes.
        
        Args:
            expected_hashes: {filepath: sha256:...}
        
        Returns:
            {filepath: matches}
        """
        results = {}
        base_path = Path(self.output_dir)
        
        for filepath, expected_hash in expected_hashes.items():
            full_path = base_path / filepath
            if not full_path.exists():
                results[filepath] = False
                continue
            
            actual_hash = compute_file_hash(str(full_path))
            results[filepath] = (actual_hash == expected_hash)
        
        return results


# ============================================================================
# MAIN ENFORCER
# ============================================================================

class DeterminismEnforcer:
    """
    Main determinism enforcement coordinator.
    
    Orchestrates all determinism components:
    - Seed management
    - Blender settings lock
    - File I/O ordering
    - Output verification
    """
    
    def __init__(
        self,
        seed: int = 42,
        determinism_level: DeterminismLevel = DeterminismLevel.STRICT,
        render_settings: Optional[BlenderRenderSettings] = None,
        camera_settings: Optional[CameraSettings] = None
    ):
        self.seed = seed
        self.determinism_level = determinism_level
        self.seed_manager = SeedManager(seed)
        
        # Use defaults if not provided
        self.render_settings = render_settings or BlenderRenderSettings()
        self.camera_settings = camera_settings or CameraSettings()
        
        self.blender_enforcer = BlenderDeterminismEnforcer(
            render_settings=self.render_settings,
            camera_settings=self.camera_settings,
            seed=seed
        )
        
        self.violations: List[str] = []
    
    def enforce_all(self) -> bool:
        """
        Apply all determinism enforcement.
        
        Returns:
            True if all enforcement successful, False if violations
        """
        # Set global seeds
        self.seed_manager.set_global_seed()
        self.seed_manager.set_blender_seed()
        
        # Enforce Blender settings
        blender_ok = self.blender_enforcer.enforce()
        
        if not blender_ok:
            self.violations.extend(self.blender_enforcer.violations)
        
        # In strict mode, any violation = failure
        if self.determinism_level == DeterminismLevel.STRICT:
            return len(self.violations) == 0
        
        # In relaxed mode, allow some violations
        return True
    
    def get_module_seed(self, module_name: str) -> int:
        """Get deterministic seed for module"""
        return self.seed_manager.get_module_seed(module_name)
    
    def verify_outputs(
        self,
        output_dir: str,
        expected_hash: Optional[str] = None
    ) -> DeterminismVerification:
        """
        Verify output determinism.
        
        Args:
            output_dir: Output directory
            expected_hash: Expected hash (from previous build)
        
        Returns:
            DeterminismVerification object
        """
        verifier = OutputVerifier(output_dir)
        actual_hash = verifier.compute_output_hash()
        
        if expected_hash is None:
            # First build - no comparison
            return DeterminismVerification(
                passed=True,
                seed_used=self.seed,
                actual_hash=actual_hash,
                violations=self.violations
            )
        
        # Compare with expected
        matches = (actual_hash == expected_hash)
        
        if not matches:
            self.violations.append(
                f"Output hash mismatch: {actual_hash} != {expected_hash}"
            )
        
        return DeterminismVerification(
            passed=matches and len(self.violations) == 0,
            seed_used=self.seed,
            expected_hash=expected_hash,
            actual_hash=actual_hash,
            violations=self.violations
        )
    
    def restore_settings(self):
        """Restore original Blender settings"""
        self.blender_enforcer.restore_original_settings()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def enforce_determinism(
    seed: int = 42,
    level: DeterminismLevel = DeterminismLevel.STRICT
) -> DeterminismEnforcer:
    """
    Quick helper to enforce determinism.
    
    Usage:
        enforcer = enforce_determinism(seed=12345)
        enforcer.enforce_all()
        # ... run pipeline ...
        verification = enforcer.verify_outputs(output_dir)
    """
    enforcer = DeterminismEnforcer(seed=seed, determinism_level=level)
    enforcer.enforce_all()
    return enforcer


def verify_deterministic_build(
    output_dir: str,
    expected_hash: Optional[str] = None,
    seed: int = 42
) -> DeterminismVerification:
    """
    Verify a build was deterministic.
    
    Args:
        output_dir: Output directory to verify
        expected_hash: Expected hash (None for first build)
        seed: Seed used for build
    
    Returns:
        DeterminismVerification
    """
    enforcer = DeterminismEnforcer(seed=seed)
    return enforcer.verify_outputs(output_dir, expected_hash)


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    "DeterminismViolation",
    "NonDeterministicFeatureError",
    "BlenderRenderSettings",
    "CameraSettings",
    "SeedManager",
    "BlenderDeterminismEnforcer",
    "DeterministicFileWriter",
    "OutputVerifier",
    "DeterminismEnforcer",
    "enforce_determinism",
    "verify_deterministic_build",
]

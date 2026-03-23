"""
MLFORGE DATASETS
================

ML training dataset generation from Blender scenes.

Modules used:
- dataset_capture: Multi-modal capture
- ground_truth_emitter: Per-frame ground truth
- ground_truth_export: Batch export formats
- pose_library: Canonical pose storage
- synthetic_actor: Procedural actors

Usage:
    from blender_agent.products.mlforge import MLDatasetPipeline
    
    pipeline = MLDatasetPipeline()
    pipeline.capture_dataset(
        scene="training_scene.blend",
        frames=1000,
        outputs=["rgb", "depth", "segmentation"],
        format="coco"
    )
"""

from typing import List, Dict, Any, Optional
from pathlib import Path


class MLDatasetPipeline:
    """
    High-level API for ML dataset generation.
    
    Supports:
    - COCO format (object detection, segmentation)
    - Pascal VOC format
    - Custom JSON format
    - Multi-modal outputs (RGB, depth, normals, segmentation)
    """
    
    REQUIRED_MODULES = [
        "dataset_capture",
        "ground_truth_emitter",
        "ground_truth_export",
        "pose_library",
        "scene",
        "lighting",
        "render",
        "camera_array"
    ]
    
    OUTPUT_TYPES = [
        "rgb",           # Standard rendered image
        "depth",         # Depth map (EXR)
        "normals",       # World-space normals
        "segmentation",  # Instance/semantic segmentation
        "flow",          # Optical flow
        "albedo",        # Base color without lighting
        "ao"             # Ambient occlusion
    ]
    
    FORMATS = ["coco", "pascal_voc", "yolo", "custom"]
    
    def __init__(self, registry=None):
        """
        Initialize ML Dataset pipeline.
        
        Args:
            registry: Optional ModuleRegistry. If None, creates default.
        """
        self.registry = registry
        self._initialized = False
    
    def capture_dataset(
        self,
        scene: str,
        frames: int = 100,
        outputs: Optional[List[str]] = None,
        format: str = "coco",
        output_dir: str = "./dataset",
        seed: int = 42
    ) -> Dict[str, Any]:
        """
        Capture ML training dataset from scene.
        
        Args:
            scene: Path to .blend scene file
            frames: Number of frames to capture
            outputs: List of output types (rgb, depth, etc.)
            format: Export format (coco, pascal_voc, yolo)
            output_dir: Output directory
            seed: Random seed for determinism
            
        Returns:
            Dataset capture result with paths
        """
        outputs = outputs or ["rgb", "depth", "segmentation"]
        
        return {
            "scene": scene,
            "frames": frames,
            "outputs": outputs,
            "format": format,
            "output_dir": output_dir,
            "seed": seed,
            "structure": {
                "images": f"{output_dir}/images/",
                "annotations": f"{output_dir}/annotations/",
                "depth": f"{output_dir}/depth/" if "depth" in outputs else None,
                "segmentation": f"{output_dir}/segmentation/" if "segmentation" in outputs else None
            },
            "status": "planned"
        }
    
    def configure_ground_truth(
        self,
        include_bounding_boxes: bool = True,
        include_keypoints: bool = False,
        include_3d_poses: bool = False,
        camera_intrinsics: bool = True
    ) -> Dict[str, Any]:
        """Configure ground truth output settings."""
        return {
            "bounding_boxes": include_bounding_boxes,
            "keypoints": include_keypoints,
            "3d_poses": include_3d_poses,
            "camera_intrinsics": camera_intrinsics,
            "per_frame_json": True,
            "consolidated_json": True
        }
    
    def setup_domain_randomization(
        self,
        randomize_lighting: bool = True,
        randomize_materials: bool = True,
        randomize_camera: bool = False,
        randomize_background: bool = True
    ) -> Dict[str, Any]:
        """Configure domain randomization for training robustness."""
        return {
            "lighting": {
                "enabled": randomize_lighting,
                "hdri_pool": "default",
                "intensity_range": [0.5, 2.0]
            },
            "materials": {
                "enabled": randomize_materials,
                "color_jitter": 0.2,
                "roughness_jitter": 0.1
            },
            "camera": {
                "enabled": randomize_camera,
                "position_jitter": 0.1,
                "rotation_jitter": 5.0
            },
            "background": {
                "enabled": randomize_background,
                "use_hdri": True
            }
        }
    
    def validate_dataset(
        self,
        dataset_path: str,
        format: str = "coco"
    ) -> Dict[str, Any]:
        """Validate generated dataset for completeness and correctness."""
        return {
            "path": dataset_path,
            "format": format,
            "checks": [
                {"name": "image_count", "status": "pending"},
                {"name": "annotation_count", "status": "pending"},
                {"name": "format_compliance", "status": "pending"},
                {"name": "no_empty_annotations", "status": "pending"},
                {"name": "determinism_hash", "status": "pending"}
            ],
            "status": "pending"
        }


# Convenience function
def create_pipeline(**kwargs) -> MLDatasetPipeline:
    """Create an MLForge pipeline instance."""
    return MLDatasetPipeline(**kwargs)


__all__ = ["MLDatasetPipeline", "create_pipeline"]

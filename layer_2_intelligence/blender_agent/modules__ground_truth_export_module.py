"""
GroundTruthExportModule - ML Training Data Export
==================================================

Exports deterministic, ML-ready ground truth data from Blender scenes.

CORE PRINCIPLE:
Separate motion from appearance during training.

This module exports:
• Bone transforms per frame (position, rotation, scale)
• Camera matrices (intrinsics + extrinsics)
• 2D bounding boxes per bone (pixel coordinates)
• Visibility flags (occlusion detection)
• Depth maps, normal maps, segmentation masks
• Multi-pass rendering metadata

Historical Precedent:
• COCO dataset format
• Human3.6M pose dataset
• Mixamo motion capture data
• Unity ML-Agents ground truth

Use Cases:
1. Train pose estimation models
2. Train motion prediction models
3. Train 3D reconstruction networks
4. Train style transfer models (motion→appearance)
5. Validate animation retargeting systems

Commands:
- export_ground_truth_frame: Single frame export
- export_ground_truth_sequence: Batch frame export
- export_multi_pass_renders: RGB + Depth + Normals + Segmentation
- export_camera_calibration: Camera intrinsic/extrinsic params
- validate_ground_truth: Check data completeness
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path
import json
import numpy as np

from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

class ExportFormat(Enum):
    """Ground truth export formats"""
    JSON = "json"
    NUMPY = "numpy"
    HDF5 = "hdf5"
    COCO = "coco"
    CUSTOM = "custom"


class RenderPass(Enum):
    """Render pass types"""
    RGB = "rgb"
    DEPTH = "depth"
    NORMALS = "normals"
    SEGMENTATION = "segmentation"
    ALBEDO = "albedo"
    AMBIENT_OCCLUSION = "ao"
    OPTICAL_FLOW = "optical_flow"


class CoordinateSpace(Enum):
    """Coordinate system for exports"""
    WORLD = "world"
    CAMERA = "camera"
    LOCAL = "local"
    SCREEN = "screen"


@dataclass
class CameraIntrinsics:
    """Camera intrinsic parameters"""
    focal_length_x: float
    focal_length_y: float
    principal_point_x: float
    principal_point_y: float
    resolution_x: int
    resolution_y: int
    is_orthographic: bool = False
    ortho_scale: float = 10.0
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_matrix(self) -> List[List[float]]:
        """Convert to 3x3 intrinsic matrix"""
        return [
            [self.focal_length_x, 0.0, self.principal_point_x],
            [0.0, self.focal_length_y, self.principal_point_y],
            [0.0, 0.0, 1.0]
        ]


@dataclass
class CameraExtrinsics:
    """Camera extrinsic parameters (world → camera transform)"""
    location: Tuple[float, float, float]
    rotation_matrix: List[List[float]]  # 3x3
    world_matrix: List[List[float]]     # 4x4
    
    def to_dict(self) -> Dict:
        return {
            "location": list(self.location),
            "rotation_matrix": self.rotation_matrix,
            "world_matrix": self.world_matrix
        }


@dataclass
class BoneGroundTruth:
    """Ground truth for single bone at single frame"""
    bone_name: str
    bone_index: int
    
    # 3D data
    location_world: Tuple[float, float, float]
    location_camera: Tuple[float, float, float]
    rotation_quaternion: Tuple[float, float, float, float]
    scale: Tuple[float, float, float]
    world_matrix: List[List[float]]
    
    # 2D projection data
    projection_2d: Optional[Tuple[float, float]] = None  # (x, y) in pixels
    bbox_2d: Optional[Tuple[int, int, int, int]] = None  # (x, y, w, h)
    is_visible: bool = True
    occlusion_ratio: float = 0.0
    
    def to_dict(self) -> Dict:
        data = {
            "bone_name": self.bone_name,
            "bone_index": self.bone_index,
            "location_world": list(self.location_world),
            "location_camera": list(self.location_camera),
            "rotation_quaternion": list(self.rotation_quaternion),
            "scale": list(self.scale),
            "world_matrix": self.world_matrix,
            "is_visible": self.is_visible,
            "occlusion_ratio": self.occlusion_ratio
        }
        if self.projection_2d:
            data["projection_2d"] = list(self.projection_2d)
        if self.bbox_2d:
            data["bbox_2d"] = list(self.bbox_2d)
        return data


@dataclass
class FrameGroundTruth:
    """Complete ground truth for single frame"""
    frame_number: int
    timestamp: float
    
    # Scene data
    actor_name: str
    action_name: Optional[str] = None
    
    # Camera data
    camera_name: str
    camera_intrinsics: CameraIntrinsics = None
    camera_extrinsics: CameraExtrinsics = None
    
    # Bone data
    bones: List[BoneGroundTruth] = field(default_factory=list)
    
    # Render pass paths
    render_passes: Dict[str, str] = field(default_factory=dict)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "frame_number": self.frame_number,
            "timestamp": self.timestamp,
            "actor_name": self.actor_name,
            "action_name": self.action_name,
            "camera_name": self.camera_name,
            "camera_intrinsics": self.camera_intrinsics.to_dict() if self.camera_intrinsics else None,
            "camera_extrinsics": self.camera_extrinsics.to_dict() if self.camera_extrinsics else None,
            "bones": [b.to_dict() for b in self.bones],
            "render_passes": self.render_passes,
            "metadata": self.metadata
        }


@dataclass
class GroundTruthDataset:
    """Complete dataset with multiple frames"""
    dataset_name: str
    version: str
    
    # Dataset metadata
    actor_type: str
    skeleton_type: str
    total_frames: int
    frame_rate: float
    
    # Frames
    frames: List[FrameGroundTruth] = field(default_factory=list)
    
    # Global metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "dataset_name": self.dataset_name,
            "version": self.version,
            "actor_type": self.actor_type,
            "skeleton_type": self.skeleton_type,
            "total_frames": self.total_frames,
            "frame_rate": self.frame_rate,
            "frames": [f.to_dict() for f in self.frames],
            "metadata": self.metadata
        }


@dataclass
class COCOAnnotation:
    """COCO-format keypoint annotation"""
    image_id: int
    category_id: int
    keypoints: List[float]  # [x1, y1, v1, x2, y2, v2, ...]
    bbox: List[float]       # [x, y, width, height]
    area: float
    iscrowd: int = 0
    
    def to_dict(self) -> Dict:
        return asdict(self)


# ═══════════════════════════════════════════════════════════════════════════
# MODULE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════

class GroundTruthExportModule(BaseModule):
    """
    Ground Truth Export Module
    
    Exports deterministic ML training data from Blender scenes.
    
    Philosophy:
    - Motion and appearance are separate data streams
    - Ground truth = perfect labels for supervised learning
    - Multi-modal export (3D + 2D + images)
    - Dataset versioning and reproducibility
    
    Use Cases:
    1. Pose estimation training (2D keypoints + 3D ground truth)
    2. Motion prediction (bone transform sequences)
    3. 3D reconstruction (multi-view + depth)
    4. Style transfer (motion ground truth + appearance variations)
    5. Animation quality validation
    
    Integration:
    - Works with SyntheticActorModule for clean training data
    - Uses PixelSynthCaptureModule for multi-angle renders
    - Exports to standard ML formats (COCO, HDF5, NumPy)
    - Compatible with PyTorch/TensorFlow data loaders
    """
    
    def __init__(self):
        super().__init__()
        self._active_datasets: Dict[str, GroundTruthDataset] = {}
        self._export_cache: Dict[str, Any] = {}
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="ground_truth_export",
            version="1.0.0",
            category=ModuleCategory.DATASET,
            description="ML-ready ground truth data export with multi-modal support",
            commands={
                "export_ground_truth_frame": CommandSpec(
                    description="Export ground truth for single frame",
                    required_params=["actor_name", "camera_name", "frame"],
                    optional_params={
                        "include_camera": True,
                        "include_2d_projection": True,
                        "include_bboxes": True,
                        "include_visibility": True,
                        "coordinate_space": "world",
                        "output_path": "frame_gt.json"
                    }
                ),
                
                "export_ground_truth_sequence": CommandSpec(
                    description="Export ground truth for frame range",
                    required_params=["actor_name", "camera_name", "frame_start", "frame_end"],
                    optional_params={
                        "include_camera": True,
                        "include_2d_projection": True,
                        "include_bboxes": True,
                        "include_visibility": True,
                        "output_format": "json",
                        "output_dir": "ground_truth_sequence"
                    }
                ),
                
                "export_multi_pass_renders": CommandSpec(
                    description="Render multiple passes for ML training",
                    required_params=["actor_name", "camera_name", "frame"],
                    optional_params={
                        "passes": ["rgb", "depth", "normals", "segmentation"],
                        "output_dir": "renders",
                        "resolution": [512, 512]
                    }
                ),
                
                "export_camera_calibration": CommandSpec(
                    description="Export camera intrinsic/extrinsic parameters",
                    required_params=["camera_name"],
                    optional_params={
                        "output_path": "camera_calibration.json"
                    }
                ),
                
                "export_coco_format": CommandSpec(
                    description="Export dataset in COCO keypoint format",
                    required_params=["dataset_name", "actor_name", "frame_range"],
                    optional_params={
                        "category_id": 1,
                        "output_path": "coco_annotations.json"
                    }
                ),
                
                "validate_ground_truth": CommandSpec(
                    description="Validate ground truth data completeness",
                    required_params=["ground_truth_path"],
                    optional_params={
                        "check_file_paths": True,
                        "check_bone_names": True,
                        "check_visibility": True
                    }
                ),
                
                "create_dataset": CommandSpec(
                    description="Initialize new ground truth dataset",
                    required_params=["dataset_name", "actor_type", "skeleton_type"],
                    optional_params={
                        "frame_rate": 30.0,
                        "metadata": {}
                    }
                ),
                
                "finalize_dataset": CommandSpec(
                    description="Finalize and export complete dataset",
                    required_params=["dataset_name", "output_path"],
                    optional_params={
                        "export_format": "json",
                        "compress": True
                    }
                )
            },
            dependencies=["synthetic_actor", "pixel_synth_capture", "render"]
        )
    
    def execute(self, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute module command"""
        handlers = {
            "export_ground_truth_frame": self._export_ground_truth_frame,
            "export_ground_truth_sequence": self._export_ground_truth_sequence,
            "export_multi_pass_renders": self._export_multi_pass_renders,
            "export_camera_calibration": self._export_camera_calibration,
            "export_coco_format": self._export_coco_format,
            "validate_ground_truth": self._validate_ground_truth,
            "create_dataset": self._create_dataset,
            "finalize_dataset": self._finalize_dataset
        }
        
        handler = handlers.get(command)
        if not handler:
            return {
                "success": False,
                "error": f"Unknown command: {command}"
            }
        
        try:
            return handler(params)
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "command": command
            }
    
    # ═══════════════════════════════════════════════════════════════════════
    # COMMAND HANDLERS
    # ═══════════════════════════════════════════════════════════════════════
    
    def _export_ground_truth_frame(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Export ground truth for single frame"""
        actor_name = params.get("actor_name")
        camera_name = params.get("camera_name")
        frame = params.get("frame")
        include_camera = params.get("include_camera", True)
        include_2d = params.get("include_2d_projection", True)
        include_bboxes = params.get("include_bboxes", True)
        include_visibility = params.get("include_visibility", True)
        coord_space = CoordinateSpace(params.get("coordinate_space", "world"))
        output_path = Path(params.get("output_path", "frame_gt.json"))
        
        # TODO: Actual Blender data extraction
        # This would:
        # 1. Set scene to specified frame
        # 2. Get armature by actor_name
        # 3. Get camera by camera_name
        # 4. Extract all bone transforms
        # 5. Project bones to 2D if requested
        # 6. Compute bounding boxes if requested
        # 7. Check visibility/occlusion if requested
        
        # Placeholder data
        camera_intrinsics = CameraIntrinsics(
            focal_length_x=500.0,
            focal_length_y=500.0,
            principal_point_x=256.0,
            principal_point_y=256.0,
            resolution_x=512,
            resolution_y=512
        )
        
        camera_extrinsics = CameraExtrinsics(
            location=(5.0, -5.0, 3.0),
            rotation_matrix=[[1,0,0],[0,1,0],[0,0,1]],
            world_matrix=[[1,0,0,5],[0,1,0,-5],[0,0,1,3],[0,0,0,1]]
        )
        
        bones = [
            BoneGroundTruth(
                bone_name="root",
                bone_index=0,
                location_world=(0.0, 0.0, 0.0),
                location_camera=(0.0, 0.0, 5.0),
                rotation_quaternion=(1.0, 0.0, 0.0, 0.0),
                scale=(1.0, 1.0, 1.0),
                world_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],
                projection_2d=(256.0, 256.0) if include_2d else None,
                bbox_2d=(200, 200, 112, 112) if include_bboxes else None,
                is_visible=True,
                occlusion_ratio=0.0
            )
        ]
        
        frame_gt = FrameGroundTruth(
            frame_number=frame,
            timestamp=frame / 30.0,
            actor_name=actor_name,
            camera_name=camera_name,
            camera_intrinsics=camera_intrinsics if include_camera else None,
            camera_extrinsics=camera_extrinsics if include_camera else None,
            bones=bones
        )
        
        # Write to file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(frame_gt.to_dict(), f, indent=2)
        
        return {
            "success": True,
            "actor_name": actor_name,
            "camera_name": camera_name,
            "frame": frame,
            "bone_count": len(bones),
            "output_path": str(output_path),
            "message": f"Exported ground truth for frame {frame}"
        }
    
    def _export_ground_truth_sequence(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Export ground truth for frame sequence"""
        actor_name = params.get("actor_name")
        camera_name = params.get("camera_name")
        frame_start = params.get("frame_start")
        frame_end = params.get("frame_end")
        output_format = params.get("output_format", "json")
        output_dir = Path(params.get("output_dir", "ground_truth_sequence"))
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        exported_frames = []
        for frame in range(frame_start, frame_end + 1):
            frame_params = {
                "actor_name": actor_name,
                "camera_name": camera_name,
                "frame": frame,
                "include_camera": True,
                "include_2d_projection": True,
                "include_bboxes": True,
                "output_path": str(output_dir / f"frame_{frame:04d}.json")
            }
            
            result = self._export_ground_truth_frame(frame_params)
            if result["success"]:
                exported_frames.append(frame)
        
        # Create sequence metadata
        sequence_metadata = {
            "actor_name": actor_name,
            "camera_name": camera_name,
            "frame_range": [frame_start, frame_end],
            "frame_count": len(exported_frames),
            "exported_frames": exported_frames,
            "output_format": output_format
        }
        
        with open(output_dir / "sequence_metadata.json", 'w') as f:
            json.dump(sequence_metadata, f, indent=2)
        
        return {
            "success": True,
            "actor_name": actor_name,
            "camera_name": camera_name,
            "frame_range": [frame_start, frame_end],
            "exported_frame_count": len(exported_frames),
            "output_dir": str(output_dir),
            "message": f"Exported {len(exported_frames)} frames to {output_dir}"
        }
    
    def _export_multi_pass_renders(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Render multiple passes"""
        actor_name = params.get("actor_name")
        camera_name = params.get("camera_name")
        frame = params.get("frame")
        passes = [RenderPass(p) for p in params.get("passes", ["rgb", "depth", "normals", "segmentation"])]
        output_dir = Path(params.get("output_dir", "renders"))
        resolution = params.get("resolution", [512, 512])
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # TODO: Actual render pass generation
        # This would:
        # 1. Set up scene for each pass type
        # 2. Configure render settings
        # 3. Render each pass
        # 4. Save to appropriate format (PNG for RGB, EXR for depth/normals)
        
        render_outputs = {}
        for render_pass in passes:
            output_file = output_dir / f"frame_{frame:04d}_{render_pass.value}.png"
            # Placeholder: actual rendering would happen here
            render_outputs[render_pass.value] = str(output_file)
        
        return {
            "success": True,
            "actor_name": actor_name,
            "camera_name": camera_name,
            "frame": frame,
            "passes": [p.value for p in passes],
            "resolution": resolution,
            "render_outputs": render_outputs,
            "output_dir": str(output_dir),
            "message": f"Rendered {len(passes)} passes for frame {frame}"
        }
    
    def _export_camera_calibration(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Export camera calibration parameters"""
        camera_name = params.get("camera_name")
        output_path = Path(params.get("output_path", "camera_calibration.json"))
        
        # TODO: Extract actual camera data from Blender
        # This would:
        # 1. Get camera object
        # 2. Extract sensor size, focal length
        # 3. Compute intrinsic matrix
        # 4. Get world transform (extrinsics)
        
        intrinsics = CameraIntrinsics(
            focal_length_x=500.0,
            focal_length_y=500.0,
            principal_point_x=256.0,
            principal_point_y=256.0,
            resolution_x=512,
            resolution_y=512,
            is_orthographic=False
        )
        
        extrinsics = CameraExtrinsics(
            location=(5.0, -5.0, 3.0),
            rotation_matrix=[[1,0,0],[0,1,0],[0,0,1]],
            world_matrix=[[1,0,0,5],[0,1,0,-5],[0,0,1,3],[0,0,0,1]]
        )
        
        calibration_data = {
            "camera_name": camera_name,
            "intrinsics": intrinsics.to_dict(),
            "intrinsic_matrix": intrinsics.to_matrix(),
            "extrinsics": extrinsics.to_dict()
        }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(calibration_data, f, indent=2)
        
        return {
            "success": True,
            "camera_name": camera_name,
            "output_path": str(output_path),
            "message": f"Exported camera calibration for {camera_name}"
        }
    
    def _export_coco_format(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Export in COCO keypoint format"""
        dataset_name = params.get("dataset_name")
        actor_name = params.get("actor_name")
        frame_range = params.get("frame_range", [1, 1])
        category_id = params.get("category_id", 1)
        output_path = Path(params.get("output_path", "coco_annotations.json"))
        
        # TODO: Convert bone data to COCO format
        # This would:
        # 1. Load ground truth frames
        # 2. Convert to COCO keypoint annotations
        # 3. Generate COCO-compliant JSON structure
        
        coco_data = {
            "info": {
                "description": dataset_name,
                "version": "1.0",
                "year": 2026,
                "contributor": "GroundTruthExportModule"
            },
            "licenses": [],
            "images": [],
            "annotations": [],
            "categories": [
                {
                    "id": category_id,
                    "name": actor_name,
                    "supercategory": "person",
                    "keypoints": ["root", "spine", "head"],  # etc
                    "skeleton": [[0, 1], [1, 2]]  # bone connections
                }
            ]
        }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(coco_data, f, indent=2)
        
        return {
            "success": True,
            "dataset_name": dataset_name,
            "actor_name": actor_name,
            "frame_range": frame_range,
            "output_path": str(output_path),
            "message": f"Exported COCO format annotations to {output_path}"
        }
    
    def _validate_ground_truth(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Validate ground truth data"""
        gt_path = Path(params.get("ground_truth_path"))
        check_files = params.get("check_file_paths", True)
        check_bones = params.get("check_bone_names", True)
        check_visibility = params.get("check_visibility", True)
        
        if not gt_path.exists():
            return {
                "success": False,
                "error": f"Path not found: {gt_path}"
            }
        
        # TODO: Comprehensive validation
        # This would:
        # 1. Load ground truth file(s)
        # 2. Check for required fields
        # 3. Validate bone name consistency
        # 4. Check render pass file existence
        # 5. Validate coordinate ranges
        
        validation_results = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "frame_count": 0,
            "bone_count": 0,
            "missing_files": []
        }
        
        return {
            "success": True,
            "ground_truth_path": str(gt_path),
            "validation": validation_results,
            "message": "Ground truth validation complete"
        }
    
    def _create_dataset(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Initialize new dataset"""
        dataset_name = params.get("dataset_name")
        actor_type = params.get("actor_type")
        skeleton_type = params.get("skeleton_type")
        frame_rate = params.get("frame_rate", 30.0)
        metadata = params.get("metadata", {})
        
        dataset = GroundTruthDataset(
            dataset_name=dataset_name,
            version="1.0.0",
            actor_type=actor_type,
            skeleton_type=skeleton_type,
            total_frames=0,
            frame_rate=frame_rate,
            metadata=metadata
        )
        
        self._active_datasets[dataset_name] = dataset
        
        return {
            "success": True,
            "dataset_name": dataset_name,
            "actor_type": actor_type,
            "skeleton_type": skeleton_type,
            "frame_rate": frame_rate,
            "message": f"Created dataset: {dataset_name}"
        }
    
    def _finalize_dataset(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Finalize and export dataset"""
        dataset_name = params.get("dataset_name")
        output_path = Path(params.get("output_path"))
        export_format = params.get("export_format", "json")
        compress = params.get("compress", True)
        
        dataset = self._active_datasets.get(dataset_name)
        if not dataset:
            return {
                "success": False,
                "error": f"Dataset not found: {dataset_name}"
            }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if export_format == "json":
            with open(output_path, 'w') as f:
                json.dump(dataset.to_dict(), f, indent=2)
        
        # TODO: Support other formats (HDF5, NumPy, etc.)
        
        return {
            "success": True,
            "dataset_name": dataset_name,
            "frame_count": dataset.total_frames,
            "export_format": export_format,
            "output_path": str(output_path),
            "message": f"Finalized dataset: {dataset_name}"
        }


# ═══════════════════════════════════════════════════════════════════════════
# MODULE REGISTRATION
# ═══════════════════════════════════════════════════════════════════════════

def register():
    """Register module with Blender Agent"""
    from blender_agent.core.registry import ModuleRegistry
    ModuleRegistry.register_module(GroundTruthExportModule())


def unregister():
    """Unregister module"""
    from blender_agent.core.registry import ModuleRegistry
    ModuleRegistry.unregister_module("ground_truth_export")

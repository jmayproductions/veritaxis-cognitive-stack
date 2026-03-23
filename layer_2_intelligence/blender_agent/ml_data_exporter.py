# ML Data Exporter
# blender_agent/ml_data_exporter.py
#
# Export training data for ML models (ControlNet, AnimateDiff, Motion LoRA).
# Generates properly formatted datasets for diffusion model training.

import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import hashlib
from datetime import datetime

# Optional imports
try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# =============================================================================
# OPENPOSE KEYPOINT MAPPING
# =============================================================================

# Map OpenPose 18-keypoint format to bone names
OPENPOSE_BONE_MAP = {
    0: "Nose",          # Head center fallback
    1: "Neck",          # Spine_02
    2: "RShoulder",     # UpperArm_R
    3: "RElbow",        # LowerArm_R
    4: "RWrist",        # Hand_R
    5: "LShoulder",     # UpperArm_L
    6: "LElbow",        # LowerArm_L
    7: "LWrist",        # Hand_L
    8: "MidHip",        # Pelvis
    9: "RHip",          # Thigh_R
    10: "RKnee",        # Calf_R
    11: "RAnkle",       # Foot_R
    12: "LHip",         # Thigh_L
    13: "LKnee",        # Calf_L
    14: "LAnkle",       # Foot_L
    15: "REye",         # Head
    16: "LEye",         # Head
    17: "REar",         # Head
}

# Bone name mapping (synthetic skeleton -> OpenPose)
BONE_TO_OPENPOSE = {
    "Head": [0, 15, 16, 17],
    "Spine_02": [1],
    "UpperArm_R": [2],
    "LowerArm_R": [3],
    "Hand_R": [4],
    "UpperArm_L": [5],
    "LowerArm_L": [6],
    "Hand_L": [7],
    "Pelvis": [8],
    "Thigh_R": [9],
    "Calf_R": [10],
    "Foot_R": [11],
    "Thigh_L": [12],
    "Calf_L": [13],
    "Foot_L": [14],
}

# OpenPose skeleton connections for visualization
OPENPOSE_CONNECTIONS = [
    (0, 1),   # Nose -> Neck
    (1, 2),   # Neck -> RShoulder
    (2, 3),   # RShoulder -> RElbow
    (3, 4),   # RElbow -> RWrist
    (1, 5),   # Neck -> LShoulder
    (5, 6),   # LShoulder -> LElbow
    (6, 7),   # LElbow -> LWrist
    (1, 8),   # Neck -> MidHip
    (8, 9),   # MidHip -> RHip
    (9, 10),  # RHip -> RKnee
    (10, 11), # RKnee -> RAnkle
    (8, 12),  # MidHip -> LHip
    (12, 13), # LHip -> LKnee
    (13, 14), # LKnee -> LAnkle
    (0, 15),  # Nose -> REye
    (0, 16),  # Nose -> LEye
    (15, 17), # REye -> REar
]

# =============================================================================
# ML DATA EXPORTER CLASS
# =============================================================================

class MLDataExporter:
    """
    Export training data for ML models.
    
    Formats:
    - ControlNet: Pose/depth/normal conditioning
    - AnimateDiff: Motion sequences
    - Motion LoRA: Labeled motion clips
    - Sprite Sheets: Game-ready assets
    """
    
    def __init__(self, export_config: Dict):
        if not HAS_PIL:
            raise ImportError("PIL (Pillow) is required for MLDataExporter")
        
        self.config = export_config
        self.output_dir = Path(export_config.get("output_dir", "./output"))
        self.include_ground_truth = export_config.get("include_ground_truth", True)
        self.include_masks = export_config.get("include_masks", True)
    
    # =========================================================================
    # CONTROLNET EXPORT
    # =========================================================================
    
    def export_controlnet(self, capture_result: Dict, output_dir: str) -> Dict:
        """
        Export ControlNet training data.
        
        Structure:
        - source_images/: RGB renders
        - conditioning/: Pose/depth/normal maps
        - captions/: Text descriptions
        - manifest.json: Dataset manifest
        """
        
        cn_dir = Path(output_dir) / "controlnet"
        (cn_dir / "source_images").mkdir(parents=True, exist_ok=True)
        (cn_dir / "conditioning").mkdir(parents=True, exist_ok=True)
        (cn_dir / "captions").mkdir(parents=True, exist_ok=True)
        
        manifest = {
            "format": "controlnet",
            "version": "1.0",
            "created": datetime.now().isoformat(),
            "samples": []
        }
        
        sample_count = 0
        
        for frame_data in capture_result.get("frames", []):
            frame_idx = frame_data.get("frame_index", 0)
            
            for camera_data in frame_data.get("cameras", []):
                camera_id = camera_data.get("camera_id", "cam0")
                gt = camera_data.get("ground_truth", {})
                
                sample_id = f"{camera_id}_{frame_idx:04d}"
                
                # Generate OpenPose conditioning
                openpose_data = self._generate_openpose(gt)
                
                # Render pose skeleton image
                pose_image = self._render_openpose_skeleton(openpose_data, (512, 512))
                pose_path = cn_dir / "conditioning" / f"{sample_id}_pose.png"
                pose_image.save(pose_path)
                
                # Copy source image (styled or raw)
                src_path = camera_data.get("styled_path", camera_data.get("render_path"))
                if src_path and Path(src_path).exists():
                    dest_path = cn_dir / "source_images" / f"{sample_id}.png"
                    
                    # Resize to standard ControlNet size
                    img = Image.open(src_path).convert("RGBA")
                    img_resized = img.resize((512, 512), Image.LANCZOS)
                    img_resized.save(dest_path)
                else:
                    continue
                
                # Generate caption
                caption = self._generate_caption(gt, camera_id)
                caption_path = cn_dir / "captions" / f"{sample_id}.txt"
                caption_path.write_text(caption)
                
                # Save OpenPose JSON
                openpose_path = cn_dir / "conditioning" / f"{sample_id}_openpose.json"
                with open(openpose_path, 'w') as f:
                    json.dump(openpose_data, f, indent=2)
                
                manifest["samples"].append({
                    "id": sample_id,
                    "source": f"source_images/{sample_id}.png",
                    "conditioning": f"conditioning/{sample_id}_pose.png",
                    "openpose_json": f"conditioning/{sample_id}_openpose.json",
                    "caption": caption,
                    "frame_index": frame_idx,
                    "camera_id": camera_id
                })
                
                sample_count += 1
        
        # Save manifest
        manifest["sample_count"] = sample_count
        with open(cn_dir / "manifest.json", 'w') as f:
            json.dump(manifest, f, indent=2)
        
        return {
            "format": "controlnet",
            "output_dir": str(cn_dir),
            "sample_count": sample_count
        }
    
    def _generate_openpose(self, ground_truth: Dict) -> Dict:
        """Convert ground truth bone data to OpenPose format"""
        
        visibility = ground_truth.get("visibility", {})
        
        keypoints = []
        
        for kp_idx in range(18):
            kp_name = OPENPOSE_BONE_MAP.get(kp_idx)
            
            # Find matching bone
            bone_found = False
            for bone_name, kp_indices in BONE_TO_OPENPOSE.items():
                if kp_idx in kp_indices:
                    if bone_name in visibility:
                        vis = visibility[bone_name]
                        if vis.get("visible", False) and vis.get("screen_position"):
                            x, y = vis["screen_position"]
                            conf = 1.0 if not vis.get("occluded", False) else 0.5
                            keypoints.extend([x, y, conf])
                            bone_found = True
                            break
            
            if not bone_found:
                keypoints.extend([0, 0, 0])
        
        return {
            "version": 1.0,
            "people": [{
                "person_id": 0,
                "pose_keypoints_2d": keypoints,
                "face_keypoints_2d": [],
                "hand_left_keypoints_2d": [],
                "hand_right_keypoints_2d": []
            }]
        }
    
    def _render_openpose_skeleton(self, openpose_data: Dict, size: Tuple[int, int]) -> Image.Image:
        """Render OpenPose skeleton to image"""
        
        img = Image.new("RGB", size, (0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        if not openpose_data.get("people"):
            return img
        
        keypoints = openpose_data["people"][0].get("pose_keypoints_2d", [])
        
        if len(keypoints) < 18 * 3:
            return img
        
        # Parse keypoints
        points = []
        for i in range(18):
            x = keypoints[i * 3]
            y = keypoints[i * 3 + 1]
            conf = keypoints[i * 3 + 2]
            
            # Scale to image size
            x = int(x * size[0])
            y = int(y * size[1])
            
            points.append((x, y, conf))
        
        # Draw connections
        colors = [
            (255, 0, 0),    # Head-neck (red)
            (255, 85, 0),   # Neck-shoulders (orange)
            (255, 170, 0),  # Arms (yellow-orange)
            (255, 255, 0),  # Arms (yellow)
            (170, 255, 0),  # Body (lime)
            (85, 255, 0),   # Body
            (0, 255, 0),    # Hips (green)
            (0, 255, 85),   # Legs
            (0, 255, 170),  # Legs
            (0, 255, 255),  # Ankles (cyan)
            (0, 170, 255),
            (0, 85, 255),
            (0, 0, 255),    # (blue)
            (85, 0, 255),   # (purple)
            (170, 0, 255),
            (255, 0, 255),  # (magenta)
            (255, 0, 170),
        ]
        
        for i, (p1_idx, p2_idx) in enumerate(OPENPOSE_CONNECTIONS):
            p1 = points[p1_idx]
            p2 = points[p2_idx]
            
            if p1[2] > 0.1 and p2[2] > 0.1:  # Both visible
                color = colors[i % len(colors)]
                draw.line([(p1[0], p1[1]), (p2[0], p2[1])], fill=color, width=2)
        
        # Draw keypoints
        for i, (x, y, conf) in enumerate(points):
            if conf > 0.1:
                radius = 4
                draw.ellipse(
                    [(x - radius, y - radius), (x + radius, y + radius)],
                    fill=(255, 255, 255)
                )
        
        return img
    
    def _generate_caption(self, ground_truth: Dict, camera_id: str) -> str:
        """Generate text caption for frame"""
        
        pose_id = ground_truth.get("pose_id", "neutral")
        actor_id = ground_truth.get("actor_id", "character")
        style = ground_truth.get("metadata", {}).get("style", "pixel art")
        
        # Build descriptive caption
        caption_parts = [
            f"A {actor_id}",
            f"in {pose_id} pose",
            f"from {camera_id.replace('_', ' ')} angle",
            f"{style} style"
        ]
        
        return ", ".join(caption_parts)
    
    # =========================================================================
    # ANIMATEDIFF EXPORT
    # =========================================================================
    
    def export_animatediff(self, styled_result: Dict, output_dir: str) -> Dict:
        """
        Export AnimateDiff training sequences.
        
        Structure:
        - sequences/: Frame sequences
        - manifest.json: Sequence metadata
        """
        
        ad_dir = Path(output_dir) / "animatediff"
        ad_dir.mkdir(parents=True, exist_ok=True)
        
        frames = styled_result.get("frames", [])
        sequence_length = 16  # Standard AnimateDiff sequence length
        
        sequences = []
        seq_count = 0
        
        for start_idx in range(0, len(frames), sequence_length):
            seq_frames = frames[start_idx:start_idx + sequence_length]
            
            if len(seq_frames) < sequence_length:
                # Pad with last frame if needed for training
                while len(seq_frames) < sequence_length:
                    seq_frames.append(seq_frames[-1])
            
            seq_id = f"seq_{seq_count:04d}"
            seq_dir = ad_dir / seq_id
            seq_dir.mkdir(exist_ok=True)
            
            for j, frame in enumerate(seq_frames):
                # Use first camera
                cameras = frame.get("cameras", [])
                if not cameras:
                    continue
                
                src = cameras[0].get("styled_path", cameras[0].get("render_path"))
                if not src or not Path(src).exists():
                    continue
                
                dest = seq_dir / f"{j:04d}.png"
                
                # Resize to standard AnimateDiff size
                img = Image.open(src).convert("RGBA")
                img_resized = img.resize((512, 512), Image.LANCZOS)
                img_resized.save(dest)
            
            sequences.append({
                "sequence_id": seq_id,
                "frame_count": len(seq_frames),
                "path": str(seq_dir),
                "start_frame": start_idx
            })
            
            seq_count += 1
        
        # Save manifest
        manifest = {
            "format": "animatediff",
            "version": "1.0",
            "created": datetime.now().isoformat(),
            "sequences": sequences,
            "fps": 8,
            "resolution": [512, 512],
            "sequence_length": sequence_length
        }
        
        with open(ad_dir / "manifest.json", 'w') as f:
            json.dump(manifest, f, indent=2)
        
        return {
            "format": "animatediff",
            "output_dir": str(ad_dir),
            "sequence_count": len(sequences)
        }
    
    # =========================================================================
    # MOTION LORA EXPORT
    # =========================================================================
    
    def export_motion_lora(self, capture_result: Dict, output_dir: str) -> Dict:
        """
        Export motion LoRA training data.
        
        Structure:
        - pairs/: Before/after pose pairs
        - vectors/: Per-frame motion deltas
        - labels.json: Motion style labels
        """
        
        lora_dir = Path(output_dir) / "motion_lora"
        (lora_dir / "pairs").mkdir(parents=True, exist_ok=True)
        (lora_dir / "vectors").mkdir(parents=True, exist_ok=True)
        
        motion_pairs = []
        
        frames = capture_result.get("frames", [])
        
        for i in range(len(frames) - 1):
            frame_a = frames[i]
            frame_b = frames[i + 1]
            
            # Get ground truth
            gt_a = frame_a.get("cameras", [{}])[0].get("ground_truth", {})
            gt_b = frame_b.get("cameras", [{}])[0].get("ground_truth", {})
            
            # Calculate motion vectors
            motion_vector = self._calculate_motion_vector(gt_a, gt_b)
            
            pair_id = f"pair_{i:04d}"
            
            # Save motion vector
            vector_path = lora_dir / "vectors" / f"{pair_id}.json"
            with open(vector_path, 'w') as f:
                json.dump(motion_vector, f, indent=2)
            
            # Classify motion
            motion_label = self._classify_motion(motion_vector)
            
            motion_pairs.append({
                "pair_id": pair_id,
                "frame_a": frame_a.get("frame_index", i),
                "frame_b": frame_b.get("frame_index", i + 1),
                "motion_label": motion_label,
                "vector_path": f"vectors/{pair_id}.json"
            })
        
        # Save labels
        labels_manifest = {
            "format": "motion_lora",
            "version": "1.0",
            "created": datetime.now().isoformat(),
            "pairs": motion_pairs,
            "label_categories": [
                "idle", "subtle", "walk", "run", "jump", "dance", "combat", "dynamic"
            ]
        }
        
        with open(lora_dir / "labels.json", 'w') as f:
            json.dump(labels_manifest, f, indent=2)
        
        return {
            "format": "motion_lora",
            "output_dir": str(lora_dir),
            "pair_count": len(motion_pairs)
        }
    
    def _calculate_motion_vector(self, gt_a: Dict, gt_b: Dict) -> Dict:
        """Calculate per-bone motion deltas between frames"""
        
        skel_a = gt_a.get("skeleton", {}).get("bone_transforms", {})
        skel_b = gt_b.get("skeleton", {}).get("bone_transforms", {})
        
        vectors = {}
        total_magnitude = 0.0
        
        for bone_name in skel_a:
            if bone_name not in skel_b:
                continue
            
            # Get world positions
            head_a = skel_a[bone_name].get("head_world", [0, 0, 0])
            head_b = skel_b[bone_name].get("head_world", [0, 0, 0])
            
            # Calculate delta
            delta = [head_b[i] - head_a[i] for i in range(3)]
            magnitude = sum(d**2 for d in delta)**0.5
            
            vectors[bone_name] = {
                "delta": delta,
                "magnitude": magnitude
            }
            
            total_magnitude += magnitude
        
        vectors["_total_magnitude"] = total_magnitude
        
        return vectors
    
    def _classify_motion(self, motion_vector: Dict) -> str:
        """Classify motion type based on vectors"""
        
        total_magnitude = motion_vector.get("_total_magnitude", 0.0)
        
        # Thresholds (in meters, assuming standard rig)
        if total_magnitude < 0.001:
            return "idle"
        elif total_magnitude < 0.01:
            return "subtle"
        elif total_magnitude < 0.05:
            return "walk"
        elif total_magnitude < 0.1:
            return "run"
        elif total_magnitude < 0.3:
            return "dance"
        else:
            return "dynamic"
    
    # =========================================================================
    # SPRITE SHEET EXPORT
    # =========================================================================
    
    def export_sprite_sheet(self, styled_result: Dict, output_dir: str) -> Dict:
        """
        Export game-ready sprite sheet.
        
        Structure:
        - spritesheet.png: Combined sprite sheet
        - spritesheet_meta.json: Frame metadata
        """
        
        sheet_dir = Path(output_dir) / "sprite_sheets"
        sheet_dir.mkdir(parents=True, exist_ok=True)
        
        frames = styled_result.get("frames", [])
        
        if not frames:
            return {"error": "No frames to export"}
        
        # Get frame dimensions from first valid frame
        sample_path = None
        for frame in frames:
            cameras = frame.get("cameras", [])
            if cameras:
                sample_path = cameras[0].get("styled_path", cameras[0].get("render_path"))
                if sample_path and Path(sample_path).exists():
                    break
        
        if not sample_path:
            return {"error": "No valid frames found"}
        
        sample_img = Image.open(sample_path)
        frame_w, frame_h = sample_img.size
        
        # Calculate sheet dimensions
        num_frames = len(frames)
        cols = min(8, num_frames)  # Max 8 columns
        rows = (num_frames + cols - 1) // cols
        
        # Create sheet
        sheet = Image.new("RGBA", (cols * frame_w, rows * frame_h), (0, 0, 0, 0))
        
        frame_info = []
        
        for i, frame in enumerate(frames):
            row = i // cols
            col = i % cols
            
            cameras = frame.get("cameras", [])
            if not cameras:
                continue
            
            src = cameras[0].get("styled_path", cameras[0].get("render_path"))
            if not src or not Path(src).exists():
                continue
            
            frame_img = Image.open(src).convert("RGBA")
            
            # Paste into sheet
            sheet.paste(frame_img, (col * frame_w, row * frame_h))
            
            frame_info.append({
                "index": i,
                "x": col * frame_w,
                "y": row * frame_h,
                "width": frame_w,
                "height": frame_h,
                "source_frame": frame.get("frame_index", i)
            })
        
        # Save sheet
        sheet_path = sheet_dir / "spritesheet.png"
        sheet.save(sheet_path)
        
        # Save metadata
        meta = {
            "format": "sprite_sheet",
            "version": "1.0",
            "created": datetime.now().isoformat(),
            "sheet_width": cols * frame_w,
            "sheet_height": rows * frame_h,
            "frame_width": frame_w,
            "frame_height": frame_h,
            "columns": cols,
            "rows": rows,
            "frame_count": len(frame_info),
            "frames": frame_info
        }
        
        with open(sheet_dir / "spritesheet_meta.json", 'w') as f:
            json.dump(meta, f, indent=2)
        
        return {
            "format": "sprite_sheet",
            "output_path": str(sheet_path),
            "frame_count": len(frame_info),
            "dimensions": [cols * frame_w, rows * frame_h]
        }
    
    # =========================================================================
    # RAW FRAMES EXPORT
    # =========================================================================
    
    def export_frames(self, styled_result: Dict, output_dir: str) -> Dict:
        """
        Export individual frames as separate files.
        
        Structure:
        - frames/: Individual frame images
        - frames_manifest.json: Frame metadata
        """
        
        frames_dir = Path(output_dir) / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        
        frames = styled_result.get("frames", [])
        exported_frames = []
        
        for frame in frames:
            frame_idx = frame.get("frame_index", 0)
            
            for camera_data in frame.get("cameras", []):
                camera_id = camera_data.get("camera_id", "cam0")
                src = camera_data.get("styled_path", camera_data.get("render_path"))
                
                if not src or not Path(src).exists():
                    continue
                
                # Copy to frames directory
                dest = frames_dir / f"{camera_id}_{frame_idx:04d}.png"
                img = Image.open(src)
                img.save(dest)
                
                exported_frames.append({
                    "frame_index": frame_idx,
                    "camera_id": camera_id,
                    "path": str(dest.relative_to(frames_dir))
                })
        
        # Save manifest
        manifest = {
            "format": "frames",
            "version": "1.0",
            "created": datetime.now().isoformat(),
            "frame_count": len(exported_frames),
            "frames": exported_frames
        }
        
        with open(frames_dir / "frames_manifest.json", 'w') as f:
            json.dump(manifest, f, indent=2)
        
        return {
            "format": "frames",
            "output_dir": str(frames_dir),
            "frame_count": len(exported_frames)
        }

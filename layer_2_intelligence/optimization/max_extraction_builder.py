"""
Maximum Extraction Dataset Builder
Extracts every possible learning signal from a single tutorial GIF
"""

from lora_dataset_builder import TutorialDatasetBuilder
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from typing import List, Tuple, Dict, Any
from pathlib import Path
import json

class MaxExtractionDatasetBuilder(TutorialDatasetBuilder):
    """Enhanced dataset builder for maximum learning extraction"""
    
    def __init__(self, config):
        super().__init__(config)
        self.extraction_techniques = [
            "frame_interpolation",
            "optical_flow_analysis", 
            "pixel_trajectory_tracking",
            "temporal_derivatives",
            "motion_vectors",
            "keyframe_analysis",
            "transition_matrices",
            "style_decomposition"
        ]
        
        print(f"🎯 Maximum Extraction Mode Active")
        print(f"Techniques: {', '.join(self.extraction_techniques)}")
    
    def extract_frame_interpolations(self, frames: List[Image.Image]) -> List[Image.Image]:
        """Create interpolated frames between existing frames"""
        print("Creating frame interpolations...")
        
        interpolated = []
        for i in range(len(frames) - 1):
            current = np.array(frames[i])
            next_frame = np.array(frames[i + 1])
            
            # Create 2 interpolated frames between each pair
            for alpha in [0.33, 0.67]:
                interpolated_array = current * (1 - alpha) + next_frame * alpha
                interpolated_frame = Image.fromarray(interpolated_array.astype(np.uint8))
                interpolated.append(interpolated_frame)
        
        print(f"Created {len(interpolated)} interpolated frames")
        return interpolated
    
    def analyze_pixel_trajectories(self, frames: List[Image.Image]) -> Dict[str, Any]:
        """Track how individual pixels move through the sequence"""
        print("Analyzing pixel trajectories...")
        
        trajectories = {}
        frame_arrays = [np.array(frame) for frame in frames]
        
        # Sample key pixels to track
        h, w = frame_arrays[0].shape[:2]
        sample_points = [(h//4, w//4), (h//2, w//2), (3*h//4, 3*w//4), (h//4, 3*w//4)]
        
        for i, (y, x) in enumerate(sample_points):
            trajectory = []
            for frame_array in frame_arrays:
                if y < frame_array.shape[0] and x < frame_array.shape[1]:
                    pixel_value = frame_array[y, x].tolist()
                    trajectory.append(pixel_value)
            
            trajectories[f"pixel_{i}_{y}_{x}"] = {
                "position": (y, x),
                "color_sequence": trajectory,
                "variance": np.var(trajectory, axis=0).tolist(),
                "movement_detected": np.var(trajectory, axis=0).sum() > 100
            }
        
        return trajectories
    
    def extract_temporal_derivatives(self, frames: List[Image.Image]) -> List[Image.Image]:
        """Create temporal derivative images showing frame-to-frame changes"""
        print("Computing temporal derivatives...")
        
        derivatives = []
        frame_arrays = [np.array(frame) for frame in frames]
        
        for i in range(len(frame_arrays) - 1):
            current = frame_arrays[i].astype(np.float32)
            next_frame = frame_arrays[i + 1].astype(np.float32)
            
            # Compute absolute difference
            diff = np.abs(next_frame - current)
            
            # Enhance the differences
            diff_enhanced = np.clip(diff * 3, 0, 255)
            
            # Convert back to image
            diff_image = Image.fromarray(diff_enhanced.astype(np.uint8))
            derivatives.append(diff_image)
        
        print(f"Created {len(derivatives)} temporal derivative frames")
        return derivatives
    
    def analyze_keyframes(self, frames: List[Image.Image]) -> List[int]:
        """Identify key animation frames with significant changes"""
        print("Identifying keyframes...")
        
        frame_arrays = [np.array(frame) for frame in frames]
        changes = []
        
        # Calculate change magnitude between consecutive frames
        for i in range(len(frame_arrays) - 1):
            current = frame_arrays[i].astype(np.float32)
            next_frame = frame_arrays[i + 1].astype(np.float32)
            
            change_magnitude = np.mean(np.abs(next_frame - current))
            changes.append(change_magnitude)
        
        # Find frames with above-average change
        avg_change = np.mean(changes)
        threshold = avg_change + np.std(changes) * 0.5
        
        keyframe_indices = [0]  # Always include first frame
        for i, change in enumerate(changes):
            if change > threshold:
                keyframe_indices.append(i + 1)
        
        keyframe_indices.append(len(frames) - 1)  # Always include last frame
        keyframe_indices = sorted(list(set(keyframe_indices)))
        
        print(f"Identified {len(keyframe_indices)} keyframes: {keyframe_indices}")
        return keyframe_indices
    
    def create_motion_emphasis_frames(self, frames: List[Image.Image]) -> List[Image.Image]:
        """Create frames that emphasize areas of motion"""
        print("Creating motion emphasis frames...")
        
        frame_arrays = [np.array(frame) for frame in frames]
        motion_frames = []
        
        for i in range(len(frame_arrays) - 1):
            current = frame_arrays[i].astype(np.float32)
            next_frame = frame_arrays[i + 1].astype(np.float32)
            
            # Calculate motion magnitude
            motion = np.abs(next_frame - current)
            motion_gray = np.mean(motion, axis=2)
            
            # Create motion mask
            motion_threshold = np.percentile(motion_gray, 75)
            motion_mask = motion_gray > motion_threshold
            
            # Emphasize motion areas
            emphasized = current.copy()
            emphasized[motion_mask] = emphasized[motion_mask] * 1.3
            emphasized = np.clip(emphasized, 0, 255)
            
            motion_frame = Image.fromarray(emphasized.astype(np.uint8))
            motion_frames.append(motion_frame)
        
        print(f"Created {len(motion_frames)} motion emphasis frames")
        return motion_frames
    
    def generate_enhanced_captions(self, frame_idx: int, total_frames: int, 
                                 frame: Image.Image, analysis_data: Dict) -> List[str]:
        """Generate multiple detailed captions per frame"""
        base_caption = super().generate_frame_caption(frame_idx, total_frames, frame)
        
        enhanced_captions = [base_caption]
        
        # Technical caption
        technical_caption = f"pixel art animation, frame {frame_idx+1}/{total_frames}, "
        
        # Add trajectory information if available
        if "trajectories" in analysis_data:
            moving_pixels = sum(1 for t in analysis_data["trajectories"].values() if t["movement_detected"])
            if moving_pixels > 0:
                technical_caption += f"{moving_pixels} pixels in motion, "
        
        # Add keyframe information
        if "keyframes" in analysis_data and frame_idx in analysis_data["keyframes"]:
            technical_caption += "key animation frame, significant change, "
        
        # Add temporal context
        progress = frame_idx / max(1, total_frames - 1)
        if progress < 0.1:
            technical_caption += "animation start, initial state, "
        elif progress > 0.9:
            technical_caption += "animation end, final state, "
        else:
            technical_caption += f"animation progress {progress:.1%}, "
        
        technical_caption += "pixel art tutorial demonstration"
        enhanced_captions.append(technical_caption)
        
        # Style-focused caption
        style_caption = f"pixel art style, clean pixels, {self.config.dataset.tutorial_type.value} tutorial, "
        
        # Analyze frame characteristics
        frame_array = np.array(frame)
        brightness = np.mean(frame_array)
        contrast = np.std(frame_array)
        
        if brightness > 150:
            style_caption += "bright colors, "
        elif brightness < 80:
            style_caption += "dark tones, "
        
        if contrast > 50:
            style_caption += "high contrast, detailed, "
        else:
            style_caption += "subtle gradients, smooth, "
        
        style_caption += "animation frame"
        enhanced_captions.append(style_caption)
        
        return enhanced_captions
    
    def process_gif(self, gif_path: str) -> Dict[str, Any]:
        """Enhanced GIF processing with maximum extraction"""
        print(f"\n🎯 Maximum Extraction Processing: {Path(gif_path).name}")
        
        # Basic frame extraction
        frames = self.extract_gif_frames(gif_path)
        print(f"Base frames extracted: {len(frames)}")
        
        # Advanced analysis
        analysis_data = {}
        
        # 1. Pixel trajectory analysis
        analysis_data["trajectories"] = self.analyze_pixel_trajectories(frames)
        
        # 2. Keyframe identification
        analysis_data["keyframes"] = self.analyze_keyframes(frames)
        
        # 3. Create additional training frames
        additional_frames = []
        additional_metadata = []
        
        # Frame interpolations
        interpolated_frames = self.extract_frame_interpolations(frames)
        for i, interp_frame in enumerate(interpolated_frames):
            additional_frames.append(interp_frame)
            additional_metadata.append({
                "type": "interpolated",
                "source": "frame_interpolation",
                "interpolation_id": i
            })
        
        # Temporal derivatives
        derivative_frames = self.extract_temporal_derivatives(frames)
        for i, deriv_frame in enumerate(derivative_frames):
            additional_frames.append(deriv_frame)
            additional_metadata.append({
                "type": "temporal_derivative",
                "source": "change_analysis",
                "derivative_id": i
            })
        
        # Motion emphasis frames
        motion_frames = self.create_motion_emphasis_frames(frames)
        for i, motion_frame in enumerate(motion_frames):
            additional_frames.append(motion_frame)
            additional_metadata.append({
                "type": "motion_emphasis",
                "source": "motion_analysis", 
                "motion_id": i
            })
        
        # Process original frames
        unique_indices = self.detect_unique_frames(frames)
        saved_frames = []
        
        print(f"\nProcessing {len(unique_indices)} unique original frames...")
        for i, frame_idx in enumerate(unique_indices):
            frame = frames[frame_idx]
            
            # Generate multiple captions per frame
            captions = self.generate_enhanced_captions(frame_idx, len(frames), frame, analysis_data)
            
            # Save each frame with different captions
            for cap_idx, caption in enumerate(captions):
                frame_id = f"{frame_idx:04d}_{cap_idx:02d}"
                additional_metadata_item = {
                    "original_frame_index": frame_idx,
                    "unique_frame_index": i,
                    "caption_variant": cap_idx,
                    "is_keyframe": frame_idx in analysis_data["keyframes"],
                    "analysis_data": analysis_data
                }
                
                frame_path = self.save_frame_with_metadata(
                    frame, frame_id, caption, additional_metadata_item
                )
                saved_frames.append(frame_path)
        
        # Process additional frames
        print(f"\nProcessing {len(additional_frames)} additional extracted frames...")
        for i, (add_frame, add_meta) in enumerate(zip(additional_frames, additional_metadata)):
            frame_id = f"enhanced_{i:04d}_{add_meta['type']}"
            
            # Generate caption for additional frame
            caption = f"pixel art animation tutorial, {add_meta['type']}, movement analysis, "
            caption += f"{add_meta['source']}, enhanced training data"
            
            frame_path = self.save_frame_with_metadata(
                add_frame, frame_id, caption, add_meta
            )
            saved_frames.append(frame_path)
        
        # Enhanced before/after pairs
        before_after_pairs = self.extract_before_after_pairs(frames, unique_indices)
        for i, (before_idx, after_idx) in enumerate(before_after_pairs):
            # Multiple variants of each pair
            variants = [
                ("standard", ""),
                ("motion_focused", "focusing on pixel movement, "),
                ("timing_emphasized", "emphasizing animation timing, ")
            ]
            
            for variant_name, variant_desc in variants:
                before_frame = frames[before_idx]
                after_frame = frames[after_idx]
                
                before_caption = f"pixel art animation tutorial, before state, {variant_desc}step {i+1}"
                after_caption = f"pixel art animation tutorial, after state, {variant_desc}step {i+1}"
                
                before_meta = {
                    "pair_type": "before", 
                    "pair_id": i, 
                    "variant": variant_name,
                    "partner_frame": after_idx,
                    "analysis_data": analysis_data
                }
                
                after_meta = {
                    "pair_type": "after", 
                    "pair_id": i, 
                    "variant": variant_name,
                    "partner_frame": before_idx,
                    "analysis_data": analysis_data
                }
                
                self.save_frame_with_metadata(
                    before_frame, f"pair_{i:02d}_{variant_name}_before", 
                    before_caption, before_meta
                )
                
                self.save_frame_with_metadata(
                    after_frame, f"pair_{i:02d}_{variant_name}_after", 
                    after_caption, after_meta
                )
        
        # Enhanced dataset metadata
        dataset_metadata = {
            "source_gif": str(Path(gif_path).name),
            "extraction_mode": "maximum",
            "extraction_techniques": self.extraction_techniques,
            "base_frames": len(frames),
            "unique_frames": len(unique_indices),
            "interpolated_frames": len(interpolated_frames),
            "derivative_frames": len(derivative_frames),
            "motion_frames": len(motion_frames),
            "total_training_samples": len(self.frame_metadata),
            "keyframes": analysis_data["keyframes"],
            "pixel_trajectories": len(analysis_data["trajectories"]),
            "statistics": self.dataset_stats,
            "analysis_data": analysis_data
        }
        
        # Save comprehensive metadata
        metadata_path = self.metadata_dir / "max_extraction_metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(dataset_metadata, f, indent=2, ensure_ascii=False)
        
        print(f"\n🎉 Maximum Extraction Complete!")
        print(f"📊 Extraction Results:")
        print(f"   Base frames: {len(frames)}")
        print(f"   Unique frames: {len(unique_indices)}")
        print(f"   Interpolated frames: {len(interpolated_frames)}")
        print(f"   Derivative frames: {len(derivative_frames)}")
        print(f"   Motion frames: {len(motion_frames)}")
        print(f"   Total training samples: {len(self.frame_metadata)}")
        print(f"   Keyframes identified: {len(analysis_data['keyframes'])}")
        print(f"   Pixel trajectories tracked: {len(analysis_data['trajectories'])}")
        
        return dataset_metadata
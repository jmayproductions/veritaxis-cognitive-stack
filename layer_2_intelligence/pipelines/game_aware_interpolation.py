#!/usr/bin/env python3
"""
Game-Aware Interpolation System
Domain-specific frame interpolation with animation cycle understanding,
timing constraints, and game-aware smoothing for ML training sequences.
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple, Union
from pathlib import Path
import json
import logging
from dataclasses import dataclass, field
from enum import Enum
import math
import scipy.interpolate
from scipy.spatial.distance import cdist
from scipy.signal import savgol_filter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnimationDomain(Enum):
    """Animation domain types with specific interpolation behaviors"""
    WALK_CYCLE = "walk_cycle"
    RUN_CYCLE = "run_cycle"
    IDLE_ANIMATION = "idle_animation"
    ATTACK_SEQUENCE = "attack_sequence"
    JUMP_SEQUENCE = "jump_sequence"
    SPELL_CASTING = "spell_casting"
    DEATH_SEQUENCE = "death_sequence"
    DIALOGUE = "dialogue"
    CUTSCENE = "cutscene"
    BACKGROUND = "background"
    UI_ELEMENT = "ui_element"
    UNKNOWN = "unknown"

class InterpolationMethod(Enum):
    """Available interpolation methods"""
    LINEAR = "linear"
    CUBIC = "cubic"
    OPTICAL_FLOW = "optical_flow"
    MORPHOLOGICAL = "morphological"
    CYCLE_AWARE = "cycle_aware"
    PHASE_LOCKED = "phase_locked"

@dataclass
class AnimationCycle:
    """Represents a detected animation cycle"""
    start_frame: int
    end_frame: int
    cycle_length: int
    domain: AnimationDomain
    loop_point: Optional[int] = None
    key_frames: List[int] = field(default_factory=list)
    timing_constraints: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.0

@dataclass
class InterpolationParams:
    """Parameters for game-aware interpolation"""
    method: InterpolationMethod = InterpolationMethod.CYCLE_AWARE
    target_fps: int = 60
    preserve_cycles: bool = True
    enforce_timing: bool = True
    smoothing_window: int = 5
    optical_flow_quality: float = 0.01
    max_flow_error: float = 10.0
    cycle_detection_threshold: float = 0.8
    interpolation_factor: float = 2.0
    maintain_pixel_art: bool = True

class GameAwareInterpolator:
    """
    Advanced interpolation system with game animation understanding.
    Handles cycle detection, timing enforcement, and domain-specific processing.
    """
    
    def __init__(self, params: InterpolationParams = None):
        self.params = params or InterpolationParams()
        self.cycles = []
        self.optical_flow = cv2.createOpticalFlowPyrLK()
        self.frame_cache = {}
        
        # Domain-specific timing patterns
        self.domain_timing = {
            AnimationDomain.WALK_CYCLE: {
                'typical_length': 8,
                'key_frame_ratio': 0.25,
                'loop_smoothing': True,
                'preserve_foot_contact': True
            },
            AnimationDomain.ATTACK_SEQUENCE: {
                'typical_length': 12,
                'anticipation_frames': 3,
                'impact_frame': 0.6,
                'recovery_frames': 4,
                'preserve_impact': True
            },
            AnimationDomain.SPELL_CASTING: {
                'typical_length': 16,
                'charge_phase': 0.4,
                'cast_phase': 0.3,
                'effect_phase': 0.3,
                'preserve_effect_timing': True
            }
        }
        
    def interpolate_sequence(self, 
                           frames: List[np.ndarray], 
                           metadata: List[Dict[str, Any]] = None) -> List[np.ndarray]:
        """
        Main entry point for game-aware frame interpolation.
        
        Args:
            frames: Input frame sequence
            metadata: Optional metadata with game state info
            
        Returns:
            Interpolated frame sequence
        """
        if len(frames) < 2:
            return frames
            
        logger.info(f"Interpolating {len(frames)} frames with {self.params.method.value} method")
        
        # Detect animation cycles and domains
        cycles = self.detect_animation_cycles(frames, metadata)
        
        # Process each cycle with domain-specific interpolation
        interpolated_frames = []
        current_idx = 0
        
        for cycle in cycles:
            # Get frames for this cycle
            cycle_frames = frames[cycle.start_frame:cycle.end_frame + 1]
            cycle_metadata = metadata[cycle.start_frame:cycle.end_frame + 1] if metadata else None
            
            # Apply domain-specific interpolation
            interpolated_cycle = self.interpolate_cycle(cycle_frames, cycle, cycle_metadata)
            interpolated_frames.extend(interpolated_cycle)
            
            current_idx = cycle.end_frame + 1
            
        # Handle remaining frames
        if current_idx < len(frames):
            remaining_frames = frames[current_idx:]
            interpolated_remaining = self.interpolate_generic(remaining_frames)
            interpolated_frames.extend(interpolated_remaining)
            
        return interpolated_frames
    
    def detect_animation_cycles(self, 
                               frames: List[np.ndarray], 
                               metadata: List[Dict[str, Any]] = None) -> List[AnimationCycle]:
        """
        Detect animation cycles using visual similarity and metadata hints.
        
        Args:
            frames: Input frame sequence
            metadata: Optional metadata with state information
            
        Returns:
            List of detected animation cycles
        """
        cycles = []
        
        if len(frames) < 4:
            return cycles
            
        # Calculate frame differences for cycle detection
        frame_diffs = self.calculate_frame_differences(frames)
        
        # Look for periodic patterns
        for domain in AnimationDomain:
            if domain == AnimationDomain.UNKNOWN:
                continue
                
            domain_cycles = self.detect_domain_cycles(frames, frame_diffs, domain, metadata)
            cycles.extend(domain_cycles)
            
        # Merge overlapping cycles
        cycles = self.merge_overlapping_cycles(cycles)
        
        # Sort by start frame
        cycles.sort(key=lambda c: c.start_frame)
        
        logger.info(f"Detected {len(cycles)} animation cycles")
        return cycles
    
    def calculate_frame_differences(self, frames: List[np.ndarray]) -> List[float]:
        """Calculate frame-to-frame differences for cycle detection"""
        diffs = []
        
        for i in range(1, len(frames)):
            # Convert to grayscale for comparison
            gray1 = cv2.cvtColor(frames[i-1], cv2.COLOR_BGR2GRAY) if len(frames[i-1].shape) == 3 else frames[i-1]
            gray2 = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY) if len(frames[i].shape) == 3 else frames[i]
            
            # Calculate structural similarity
            diff = np.mean(np.abs(gray1.astype(float) - gray2.astype(float)))
            diffs.append(diff)
            
        return diffs
    
    def detect_domain_cycles(self, 
                           frames: List[np.ndarray], 
                           frame_diffs: List[float],
                           domain: AnimationDomain,
                           metadata: List[Dict[str, Any]] = None) -> List[AnimationCycle]:
        """Detect cycles for a specific animation domain"""
        cycles = []
        
        if domain not in self.domain_timing:
            return cycles
            
        timing_info = self.domain_timing[domain]
        typical_length = timing_info['typical_length']
        
        # Look for patterns matching this domain's typical cycle length
        for start_idx in range(len(frames) - typical_length):
            cycle_confidence = self.evaluate_cycle_confidence(
                frames[start_idx:start_idx + typical_length],
                frame_diffs[start_idx:start_idx + typical_length - 1],
                domain
            )
            
            if cycle_confidence > self.params.cycle_detection_threshold:
                # Check metadata confirmation if available
                if metadata:
                    metadata_confidence = self.evaluate_metadata_confidence(
                        metadata[start_idx:start_idx + typical_length],
                        domain
                    )
                    cycle_confidence = (cycle_confidence + metadata_confidence) / 2
                
                if cycle_confidence > self.params.cycle_detection_threshold:
                    cycle = AnimationCycle(
                        start_frame=start_idx,
                        end_frame=start_idx + typical_length - 1,
                        cycle_length=typical_length,
                        domain=domain,
                        confidence=cycle_confidence
                    )
                    
                    # Detect key frames and loop points
                    cycle.key_frames = self.detect_key_frames(
                        frames[start_idx:start_idx + typical_length],
                        domain
                    )
                    cycle.loop_point = self.detect_loop_point(
                        frames[start_idx:start_idx + typical_length],
                        domain
                    )
                    
                    cycles.append(cycle)
                    
        return cycles
    
    def evaluate_cycle_confidence(self, 
                                cycle_frames: List[np.ndarray], 
                                cycle_diffs: List[float],
                                domain: AnimationDomain) -> float:
        """Evaluate confidence that frames form a valid animation cycle"""
        if len(cycle_frames) < 3:
            return 0.0
            
        # Check visual similarity between start and end frames
        start_frame = cycle_frames[0]
        end_frame = cycle_frames[-1]
        
        # Convert to grayscale for comparison
        gray_start = cv2.cvtColor(start_frame, cv2.COLOR_BGR2GRAY) if len(start_frame.shape) == 3 else start_frame
        gray_end = cv2.cvtColor(end_frame, cv2.COLOR_BGR2GRAY) if len(end_frame.shape) == 3 else end_frame
        
        # Calculate similarity
        loop_similarity = 1.0 - (np.mean(np.abs(gray_start.astype(float) - gray_end.astype(float))) / 255.0)
        
        # Check for periodic motion patterns
        pattern_score = self.evaluate_motion_pattern(cycle_diffs, domain)
        
        # Combine scores
        confidence = (loop_similarity * 0.6) + (pattern_score * 0.4)
        
        return np.clip(confidence, 0.0, 1.0)
    
    def evaluate_metadata_confidence(self, 
                                   cycle_metadata: List[Dict[str, Any]], 
                                   domain: AnimationDomain) -> float:
        """Evaluate confidence using game state metadata"""
        if not cycle_metadata:
            return 0.5  # Neutral confidence
            
        # Look for consistent game states
        consistent_states = 0
        total_frames = len(cycle_metadata)
        
        for metadata in cycle_metadata:
            if 'animation_state' in metadata:
                if self.metadata_matches_domain(metadata['animation_state'], domain):
                    consistent_states += 1
                    
        return consistent_states / total_frames if total_frames > 0 else 0.5
    
    def metadata_matches_domain(self, animation_state: str, domain: AnimationDomain) -> bool:
        """Check if metadata animation state matches the detected domain"""
        state_lower = animation_state.lower()
        
        if domain == AnimationDomain.WALK_CYCLE:
            return 'walk' in state_lower or 'move' in state_lower
        elif domain == AnimationDomain.ATTACK_SEQUENCE:
            return 'attack' in state_lower or 'fight' in state_lower
        elif domain == AnimationDomain.SPELL_CASTING:
            return 'cast' in state_lower or 'spell' in state_lower or 'magic' in state_lower
        elif domain == AnimationDomain.IDLE_ANIMATION:
            return 'idle' in state_lower or 'stand' in state_lower
            
        return False
    
    def evaluate_motion_pattern(self, diffs: List[float], domain: AnimationDomain) -> float:
        """Evaluate if frame differences show expected motion pattern"""
        if len(diffs) < 4:
            return 0.0
            
        # Normalize differences
        if max(diffs) > 0:
            normalized_diffs = [d / max(diffs) for d in diffs]
        else:
            normalized_diffs = diffs
            
        # Check for domain-specific patterns
        if domain == AnimationDomain.WALK_CYCLE:
            # Walk cycles typically have two peaks (left foot, right foot)
            return self.detect_dual_peak_pattern(normalized_diffs)
        elif domain == AnimationDomain.ATTACK_SEQUENCE:
            # Attack sequences have buildup, impact, recovery
            return self.detect_attack_pattern(normalized_diffs)
        elif domain == AnimationDomain.IDLE_ANIMATION:
            # Idle animations have subtle, consistent motion
            return self.detect_subtle_pattern(normalized_diffs)
            
        return 0.5  # Default score for unknown patterns
    
    def detect_dual_peak_pattern(self, diffs: List[float]) -> float:
        """Detect dual-peak pattern typical of walk cycles"""
        if len(diffs) < 6:
            return 0.0
            
        # Smooth the differences
        smoothed = savgol_filter(diffs, min(5, len(diffs) // 2 * 2 + 1), 2)
        
        # Find peaks
        peaks = []
        for i in range(1, len(smoothed) - 1):
            if smoothed[i] > smoothed[i-1] and smoothed[i] > smoothed[i+1]:
                peaks.append(i)
                
        # Ideal walk cycle has 2 peaks
        if len(peaks) == 2:
            # Check if peaks are roughly evenly spaced
            peak_spacing = peaks[1] - peaks[0]
            expected_spacing = len(diffs) / 2
            spacing_score = 1.0 - abs(peak_spacing - expected_spacing) / expected_spacing
            return np.clip(spacing_score, 0.0, 1.0)
            
        return 0.3  # Partial score for other peak patterns
    
    def detect_attack_pattern(self, diffs: List[float]) -> float:
        """Detect buildup-impact-recovery pattern of attacks"""
        if len(diffs) < 6:
            return 0.0
            
        # Find the maximum difference (impact frame)
        max_idx = np.argmax(diffs)
        max_val = diffs[max_idx]
        
        # Check for buildup before impact
        buildup_score = 0.0
        if max_idx > 2:
            buildup_diffs = diffs[:max_idx]
            if len(buildup_diffs) > 1:
                buildup_trend = np.polyfit(range(len(buildup_diffs)), buildup_diffs, 1)[0]
                buildup_score = np.clip(buildup_trend / max_val, 0.0, 1.0)
        
        # Check for recovery after impact
        recovery_score = 0.0
        if max_idx < len(diffs) - 2:
            recovery_diffs = diffs[max_idx + 1:]
            if len(recovery_diffs) > 1:
                recovery_trend = -np.polyfit(range(len(recovery_diffs)), recovery_diffs, 1)[0]
                recovery_score = np.clip(recovery_trend / max_val, 0.0, 1.0)
        
        return (buildup_score + recovery_score) / 2
    
    def detect_subtle_pattern(self, diffs: List[float]) -> float:
        """Detect subtle, consistent motion of idle animations"""
        if len(diffs) < 4:
            return 0.0
            
        # Check variance - idle should have low but non-zero variance
        variance = np.var(diffs)
        mean_diff = np.mean(diffs)
        
        if mean_diff > 0:
            coefficient_of_variation = np.sqrt(variance) / mean_diff
            # Idle animations should have moderate consistency
            if 0.2 <= coefficient_of_variation <= 0.8:
                return 1.0 - abs(coefficient_of_variation - 0.5) / 0.3
        
        return 0.3
    
    def detect_key_frames(self, cycle_frames: List[np.ndarray], domain: AnimationDomain) -> List[int]:
        """Detect key frames within an animation cycle"""
        key_frames = []
        
        if domain not in self.domain_timing:
            return key_frames
            
        timing_info = self.domain_timing[domain]
        cycle_length = len(cycle_frames)
        
        if domain == AnimationDomain.WALK_CYCLE:
            # Key frames at foot contact points
            key_frames = [0, cycle_length // 4, cycle_length // 2, 3 * cycle_length // 4]
        elif domain == AnimationDomain.ATTACK_SEQUENCE:
            # Anticipation, impact, recovery
            anticipation = int(cycle_length * 0.25)
            impact = int(cycle_length * 0.6)
            recovery = cycle_length - 1
            key_frames = [0, anticipation, impact, recovery]
        elif domain == AnimationDomain.SPELL_CASTING:
            # Charge, cast, effect
            charge = int(cycle_length * 0.4)
            cast = int(cycle_length * 0.7)
            key_frames = [0, charge, cast, cycle_length - 1]
            
        # Ensure key frames are within bounds
        key_frames = [f for f in key_frames if 0 <= f < cycle_length]
        
        return key_frames
    
    def detect_loop_point(self, cycle_frames: List[np.ndarray], domain: AnimationDomain) -> Optional[int]:
        """Detect the optimal loop point for seamless cycling"""
        if len(cycle_frames) < 3:
            return None
            
        # For most cycles, the loop point is the last frame connecting to first
        return len(cycle_frames) - 1
    
    def merge_overlapping_cycles(self, cycles: List[AnimationCycle]) -> List[AnimationCycle]:
        """Merge overlapping detected cycles, keeping the highest confidence"""
        if len(cycles) <= 1:
            return cycles
            
        # Sort by confidence (descending)
        cycles.sort(key=lambda c: c.confidence, reverse=True)
        
        merged = []
        
        for cycle in cycles:
            # Check if this cycle overlaps with any already merged cycle
            overlaps = False
            
            for merged_cycle in merged:
                if self.cycles_overlap(cycle, merged_cycle):
                    overlaps = True
                    break
                    
            if not overlaps:
                merged.append(cycle)
                
        return merged
    
    def cycles_overlap(self, cycle1: AnimationCycle, cycle2: AnimationCycle) -> bool:
        """Check if two animation cycles overlap"""
        return not (cycle1.end_frame < cycle2.start_frame or cycle2.end_frame < cycle1.start_frame)
    
    def interpolate_cycle(self, 
                         cycle_frames: List[np.ndarray], 
                         cycle: AnimationCycle,
                         metadata: List[Dict[str, Any]] = None) -> List[np.ndarray]:
        """Interpolate frames within a detected animation cycle"""
        
        if cycle.domain == AnimationDomain.WALK_CYCLE:
            return self.interpolate_walk_cycle(cycle_frames, cycle)
        elif cycle.domain == AnimationDomain.ATTACK_SEQUENCE:
            return self.interpolate_attack_sequence(cycle_frames, cycle)
        elif cycle.domain == AnimationDomain.SPELL_CASTING:
            return self.interpolate_spell_sequence(cycle_frames, cycle)
        else:
            return self.interpolate_generic(cycle_frames)
    
    def interpolate_walk_cycle(self, frames: List[np.ndarray], cycle: AnimationCycle) -> List[np.ndarray]:
        """Specialized interpolation for walk cycles with loop closure"""
        if len(frames) < 2:
            return frames
            
        # Ensure smooth looping by making last frame blend with first
        interpolated = []
        
        # Add original frames with intermediate interpolation
        for i in range(len(frames)):
            interpolated.append(frames[i])
            
            # Add interpolated frame between current and next
            if i < len(frames) - 1:
                next_frame = frames[i + 1]
            else:
                next_frame = frames[0]  # Loop back to first frame
                
            # Create intermediate frame
            intermediate = self.blend_frames(frames[i], next_frame, 0.5)
            
            # Apply foot contact preservation
            if cycle.key_frames and i in cycle.key_frames:
                # Preserve key frame characteristics
                intermediate = self.preserve_key_frame_features(
                    frames[i], next_frame, intermediate, 'foot_contact'
                )
            
            interpolated.append(intermediate)
            
        return interpolated
    
    def interpolate_attack_sequence(self, frames: List[np.ndarray], cycle: AnimationCycle) -> List[np.ndarray]:
        """Specialized interpolation for attack sequences with timing preservation"""
        if len(frames) < 2:
            return frames
            
        interpolated = []
        timing_info = self.domain_timing[AnimationDomain.ATTACK_SEQUENCE]
        
        for i in range(len(frames)):
            interpolated.append(frames[i])
            
            if i < len(frames) - 1:
                # Determine interpolation strength based on phase
                phase_progress = i / (len(frames) - 1)
                
                if phase_progress < 0.3:  # Anticipation phase
                    # Slower interpolation for buildup
                    blend_ratio = 0.3
                elif phase_progress > 0.6:  # Recovery phase  
                    # Smoother interpolation for recovery
                    blend_ratio = 0.7
                else:  # Impact phase
                    # Preserve sharp motion during impact
                    blend_ratio = 0.1
                    
                intermediate = self.blend_frames(frames[i], frames[i + 1], blend_ratio)
                
                # Preserve impact frame characteristics
                if cycle.key_frames and i in cycle.key_frames:
                    intermediate = self.preserve_key_frame_features(
                        frames[i], frames[i + 1], intermediate, 'impact'
                    )
                
                interpolated.append(intermediate)
                
        return interpolated
    
    def interpolate_spell_sequence(self, frames: List[np.ndarray], cycle: AnimationCycle) -> List[np.ndarray]:
        """Specialized interpolation for spell casting with effect timing"""
        if len(frames) < 2:
            return frames
            
        interpolated = []
        
        for i in range(len(frames)):
            interpolated.append(frames[i])
            
            if i < len(frames) - 1:
                # Adjust interpolation based on spell phase
                phase_progress = i / (len(frames) - 1)
                
                if phase_progress < 0.4:  # Charge phase
                    blend_ratio = 0.6  # Smooth charging
                elif phase_progress < 0.7:  # Cast phase
                    blend_ratio = 0.3  # Sharp casting motion
                else:  # Effect phase
                    blend_ratio = 0.8  # Smooth effect display
                    
                intermediate = self.blend_frames(frames[i], frames[i + 1], blend_ratio)
                interpolated.append(intermediate)
                
        return interpolated
    
    def interpolate_generic(self, frames: List[np.ndarray]) -> List[np.ndarray]:
        """Generic interpolation for sequences without detected cycles"""
        if len(frames) < 2:
            return frames
            
        interpolated = []
        
        for i in range(len(frames)):
            interpolated.append(frames[i])
            
            if i < len(frames) - 1:
                # Use selected interpolation method
                if self.params.method == InterpolationMethod.OPTICAL_FLOW:
                    intermediate = self.optical_flow_interpolation(frames[i], frames[i + 1])
                elif self.params.method == InterpolationMethod.MORPHOLOGICAL:
                    intermediate = self.morphological_interpolation(frames[i], frames[i + 1])
                else:
                    # Default to linear blending
                    intermediate = self.blend_frames(frames[i], frames[i + 1], 0.5)
                    
                interpolated.append(intermediate)
                
        return interpolated
    
    def blend_frames(self, frame1: np.ndarray, frame2: np.ndarray, ratio: float) -> np.ndarray:
        """Blend two frames with given ratio (0.0 = frame1, 1.0 = frame2)"""
        if self.params.maintain_pixel_art:
            # Use nearest neighbor blending for pixel art
            return self.pixel_art_blend(frame1, frame2, ratio)
        else:
            # Linear blending
            return cv2.addWeighted(frame1, 1.0 - ratio, frame2, ratio, 0)
    
    def pixel_art_blend(self, frame1: np.ndarray, frame2: np.ndarray, ratio: float) -> np.ndarray:
        """Pixel art specific blending that maintains sharp edges"""
        # Use median blending for pixel art to avoid artifacts
        if ratio < 0.5:
            return frame1.copy()
        else:
            return frame2.copy()
    
    def optical_flow_interpolation(self, frame1: np.ndarray, frame2: np.ndarray) -> np.ndarray:
        """Use optical flow to create intermediate frame"""
        try:
            # Convert to grayscale
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY) if len(frame1.shape) == 3 else frame1
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY) if len(frame2.shape) == 3 else frame2
            
            # Calculate optical flow
            flow = cv2.calcOpticalFlowPyrLK(
                gray1, gray2, None, None,
                winSize=(15, 15),
                maxLevel=2,
                criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03)
            )
            
            # Apply flow to create intermediate frame
            # This is a simplified implementation - full optical flow interpolation is complex
            return self.blend_frames(frame1, frame2, 0.5)
            
        except Exception as e:
            logger.warning(f"Optical flow interpolation failed: {e}, falling back to blend")
            return self.blend_frames(frame1, frame2, 0.5)
    
    def morphological_interpolation(self, frame1: np.ndarray, frame2: np.ndarray) -> np.ndarray:
        """Use morphological operations for shape-aware interpolation"""
        try:
            # Convert to binary for morphological operations
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY) if len(frame1.shape) == 3 else frame1
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY) if len(frame2.shape) == 3 else frame2
            
            # Create binary masks
            _, mask1 = cv2.threshold(gray1, 128, 255, cv2.THRESH_BINARY)
            _, mask2 = cv2.threshold(gray2, 128, 255, cv2.THRESH_BINARY)
            
            # Morphological interpolation between masks
            kernel = np.ones((3, 3), np.uint8)
            intermediate_mask = cv2.addWeighted(mask1, 0.5, mask2, 0.5, 0)
            
            # Apply mask to color interpolation
            intermediate_color = self.blend_frames(frame1, frame2, 0.5)
            
            # Combine using mask
            result = intermediate_color.copy()
            if len(result.shape) == 3:
                intermediate_mask = cv2.cvtColor(intermediate_mask, cv2.COLOR_GRAY2BGR)
            
            return cv2.bitwise_and(result, intermediate_mask)
            
        except Exception as e:
            logger.warning(f"Morphological interpolation failed: {e}, falling back to blend")
            return self.blend_frames(frame1, frame2, 0.5)
    
    def preserve_key_frame_features(self, 
                                  prev_frame: np.ndarray, 
                                  next_frame: np.ndarray, 
                                  intermediate: np.ndarray,
                                  feature_type: str) -> np.ndarray:
        """Preserve specific features during interpolation"""
        
        if feature_type == 'foot_contact':
            # Preserve foot contact points in walk cycles
            return self.preserve_ground_contact(prev_frame, next_frame, intermediate)
        elif feature_type == 'impact':
            # Preserve impact characteristics in attack sequences
            return self.preserve_motion_blur(prev_frame, next_frame, intermediate)
        else:
            return intermediate
    
    def preserve_ground_contact(self, 
                              prev_frame: np.ndarray, 
                              next_frame: np.ndarray, 
                              intermediate: np.ndarray) -> np.ndarray:
        """Preserve ground contact points during walk cycle interpolation"""
        # This would analyze the bottom portion of the frame for foot positions
        # Simplified implementation - return the intermediate frame
        return intermediate
    
    def preserve_motion_blur(self, 
                           prev_frame: np.ndarray, 
                           next_frame: np.ndarray, 
                           intermediate: np.ndarray) -> np.ndarray:
        """Preserve motion blur characteristics during attack interpolation"""
        # This would analyze motion vectors and preserve blur direction
        # Simplified implementation - return the intermediate frame  
        return intermediate
    
    def export_interpolated_sequence(self, 
                                   frames: List[np.ndarray], 
                                   output_path: Path,
                                   format: str = 'gif') -> bool:
        """Export interpolated sequence to file"""
        try:
            if format.lower() == 'gif':
                import imageio
                
                # Convert frames to uint8 if needed
                export_frames = []
                for frame in frames:
                    if frame.dtype != np.uint8:
                        frame = np.clip(frame, 0, 255).astype(np.uint8)
                    export_frames.append(frame)
                
                # Calculate duration based on target FPS
                duration = 1.0 / self.params.target_fps
                
                imageio.mimsave(
                    str(output_path),
                    export_frames,
                    duration=duration,
                    loop=0
                )
                
                logger.info(f"Exported {len(frames)} frames to {output_path}")
                return True
                
            elif format.lower() == 'mp4':
                # Export as MP4 video
                if not frames:
                    return False
                    
                height, width = frames[0].shape[:2]
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                
                out = cv2.VideoWriter(
                    str(output_path),
                    fourcc,
                    self.params.target_fps,
                    (width, height)
                )
                
                for frame in frames:
                    if len(frame.shape) == 2:
                        frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
                    out.write(frame)
                    
                out.release()
                
                logger.info(f"Exported {len(frames)} frames to {output_path}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to export sequence: {e}")
            return False
            
        return False

# Example usage and test functions
def test_interpolation():
    """Test the game-aware interpolation system"""
    
    # Create test parameters
    params = InterpolationParams(
        method=InterpolationMethod.CYCLE_AWARE,
        target_fps=60,
        interpolation_factor=2.0
    )
    
    # Initialize interpolator
    interpolator = GameAwareInterpolator(params)
    
    # Create dummy test frames (would be loaded from actual game footage)
    test_frames = []
    for i in range(8):
        # Create a simple animated square that moves back and forth
        frame = np.zeros((64, 64, 3), dtype=np.uint8)
        x_pos = int(32 + 20 * np.sin(i * np.pi / 4))
        cv2.rectangle(frame, (x_pos - 5, 27), (x_pos + 5, 37), (255, 255, 255), -1)
        test_frames.append(frame)
    
    # Create test metadata
    test_metadata = [
        {'animation_state': 'walk', 'frame_id': i} 
        for i in range(len(test_frames))
    ]
    
    # Perform interpolation
    interpolated = interpolator.interpolate_sequence(test_frames, test_metadata)
    
    print(f"Original frames: {len(test_frames)}")
    print(f"Interpolated frames: {len(interpolated)}")
    
    # Export result
    output_path = Path("test_interpolation.gif")
    success = interpolator.export_interpolated_sequence(interpolated, output_path, 'gif')
    
    if success:
        print(f"Test interpolation exported to {output_path}")
    else:
        print("Failed to export test interpolation")

if __name__ == "__main__":
    test_interpolation()
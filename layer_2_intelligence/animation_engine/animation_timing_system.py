"""
Animation Timing and Easing System
Extracted from ArtAniLogic.pdf - Foundation Layer Module

Implements professional animation timing, easing curves, and frame interpolation
for pixel art and sprite animations with hardware constraints.
"""

import numpy as np
from typing import Callable, List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import math

class EasingType(Enum):
    """Standard easing functions for animation"""
    LINEAR = "linear"
    EASE_IN = "ease_in"
    EASE_OUT = "ease_out"
    EASE_IN_OUT = "ease_in_out"
    EASE_IN_CUBIC = "ease_in_cubic"
    EASE_OUT_CUBIC = "ease_out_cubic"
    EASE_IN_OUT_CUBIC = "ease_in_out_cubic"
    EASE_IN_QUAD = "ease_in_quad"
    EASE_OUT_QUAD = "ease_out_quad"
    EASE_IN_OUT_QUAD = "ease_in_out_quad"
    EASE_IN_QUART = "ease_in_quart"
    EASE_OUT_QUART = "ease_out_quart"
    EASE_IN_OUT_QUART = "ease_in_out_quart"
    EASE_IN_QUINT = "ease_in_quint"
    EASE_OUT_QUINT = "ease_out_quint"
    EASE_IN_OUT_QUINT = "ease_in_out_quint"
    EASE_IN_SINE = "ease_in_sine"
    EASE_OUT_SINE = "ease_out_sine"
    EASE_IN_OUT_SINE = "ease_in_out_sine"
    EASE_IN_EXPO = "ease_in_expo"
    EASE_OUT_EXPO = "ease_out_expo"
    EASE_IN_OUT_EXPO = "ease_in_out_expo"
    EASE_IN_CIRC = "ease_in_circ"
    EASE_OUT_CIRC = "ease_out_circ"
    EASE_IN_OUT_CIRC = "ease_in_out_circ"
    EASE_IN_BACK = "ease_in_back"
    EASE_OUT_BACK = "ease_out_back"
    EASE_IN_OUT_BACK = "ease_in_out_back"
    EASE_IN_ELASTIC = "ease_in_elastic"
    EASE_OUT_ELASTIC = "ease_out_elastic"
    EASE_IN_OUT_ELASTIC = "ease_in_out_elastic"
    EASE_IN_BOUNCE = "ease_in_bounce"
    EASE_OUT_BOUNCE = "ease_out_bounce"
    EASE_IN_OUT_BOUNCE = "ease_in_out_bounce"

@dataclass
class TimingConfig:
    """Configuration for animation timing"""
    fps: int = 24
    bpm: Optional[int] = None
    frame_count: int = 12
    loop: bool = True
    ping_pong: bool = False
    
    @property
    def frames_per_beat(self) -> Optional[float]:
        """Calculate frames per beat: (frame_rate ÷ BPM) × 60"""
        if self.bpm:
            return (self.fps / self.bpm) * 60
        return None
    
    @property
    def duration_seconds(self) -> float:
        """Total animation duration in seconds"""
        return self.frame_count / self.fps

class EasingEngine:
    """Professional easing function engine for smooth animations"""
    
    @staticmethod
    def ease(t: float, easing_type: EasingType = EasingType.LINEAR) -> float:
        """
        Apply easing function to normalized time value [0, 1]
        
        Args:
            t: Normalized time [0, 1]
            easing_type: Type of easing curve
            
        Returns:
            Eased value [0, 1]
        """
        t = np.clip(t, 0.0, 1.0)
        
        if easing_type == EasingType.LINEAR:
            return t
        
        # Quadratic
        elif easing_type == EasingType.EASE_IN_QUAD:
            return t * t
        elif easing_type == EasingType.EASE_OUT_QUAD:
            return t * (2 - t)
        elif easing_type == EasingType.EASE_IN_OUT_QUAD:
            return 2 * t * t if t < 0.5 else -1 + (4 - 2 * t) * t
        
        # Cubic
        elif easing_type == EasingType.EASE_IN_CUBIC:
            return t * t * t
        elif easing_type == EasingType.EASE_OUT_CUBIC:
            t1 = t - 1
            return t1 * t1 * t1 + 1
        elif easing_type == EasingType.EASE_IN_OUT_CUBIC:
            return 4 * t * t * t if t < 0.5 else 1 + (t - 1) * (2 * (t - 1)) * (2 * (t - 1))
        
        # Quartic
        elif easing_type == EasingType.EASE_IN_QUART:
            return t * t * t * t
        elif easing_type == EasingType.EASE_OUT_QUART:
            t1 = t - 1
            return 1 - t1 * t1 * t1 * t1
        elif easing_type == EasingType.EASE_IN_OUT_QUART:
            t1 = t - 1
            return 8 * t * t * t * t if t < 0.5 else 1 - 8 * t1 * t1 * t1 * t1
        
        # Quintic
        elif easing_type == EasingType.EASE_IN_QUINT:
            return t * t * t * t * t
        elif easing_type == EasingType.EASE_OUT_QUINT:
            t1 = t - 1
            return 1 + t1 * t1 * t1 * t1 * t1
        elif easing_type == EasingType.EASE_IN_OUT_QUINT:
            t1 = t - 1
            return 16 * t * t * t * t * t if t < 0.5 else 1 + 16 * t1 * t1 * t1 * t1 * t1
        
        # Sine
        elif easing_type == EasingType.EASE_IN_SINE:
            return 1 - math.cos(t * math.pi / 2)
        elif easing_type == EasingType.EASE_OUT_SINE:
            return math.sin(t * math.pi / 2)
        elif easing_type == EasingType.EASE_IN_OUT_SINE:
            return -(math.cos(math.pi * t) - 1) / 2
        
        # Exponential
        elif easing_type == EasingType.EASE_IN_EXPO:
            return 0 if t == 0 else math.pow(2, 10 * (t - 1))
        elif easing_type == EasingType.EASE_OUT_EXPO:
            return 1 if t == 1 else 1 - math.pow(2, -10 * t)
        elif easing_type == EasingType.EASE_IN_OUT_EXPO:
            if t == 0 or t == 1:
                return t
            return math.pow(2, 20 * t - 10) / 2 if t < 0.5 else (2 - math.pow(2, -20 * t + 10)) / 2
        
        # Circular
        elif easing_type == EasingType.EASE_IN_CIRC:
            return 1 - math.sqrt(1 - t * t)
        elif easing_type == EasingType.EASE_OUT_CIRC:
            t1 = t - 1
            return math.sqrt(1 - t1 * t1)
        elif easing_type == EasingType.EASE_IN_OUT_CIRC:
            if t < 0.5:
                return (1 - math.sqrt(1 - 4 * t * t)) / 2
            else:
                return (math.sqrt(1 - (-2 * t + 2) ** 2) + 1) / 2
        
        # Back
        elif easing_type == EasingType.EASE_IN_BACK:
            c1 = 1.70158
            c3 = c1 + 1
            return c3 * t * t * t - c1 * t * t
        elif easing_type == EasingType.EASE_OUT_BACK:
            c1 = 1.70158
            c3 = c1 + 1
            t1 = t - 1
            return 1 + c3 * t1 * t1 * t1 + c1 * t1 * t1
        elif easing_type == EasingType.EASE_IN_OUT_BACK:
            c1 = 1.70158
            c2 = c1 * 1.525
            if t < 0.5:
                return (2 * t) ** 2 * ((c2 + 1) * 2 * t - c2) / 2
            else:
                return ((2 * t - 2) ** 2 * ((c2 + 1) * (t * 2 - 2) + c2) + 2) / 2
        
        # Elastic
        elif easing_type == EasingType.EASE_IN_ELASTIC:
            c4 = (2 * math.pi) / 3
            if t == 0 or t == 1:
                return t
            return -math.pow(2, 10 * t - 10) * math.sin((t * 10 - 10.75) * c4)
        elif easing_type == EasingType.EASE_OUT_ELASTIC:
            c4 = (2 * math.pi) / 3
            if t == 0 or t == 1:
                return t
            return math.pow(2, -10 * t) * math.sin((t * 10 - 0.75) * c4) + 1
        elif easing_type == EasingType.EASE_IN_OUT_ELASTIC:
            c5 = (2 * math.pi) / 4.5
            if t == 0 or t == 1:
                return t
            if t < 0.5:
                return -(math.pow(2, 20 * t - 10) * math.sin((20 * t - 11.125) * c5)) / 2
            else:
                return (math.pow(2, -20 * t + 10) * math.sin((20 * t - 11.125) * c5)) / 2 + 1
        
        # Bounce
        elif easing_type == EasingType.EASE_OUT_BOUNCE:
            n1 = 7.5625
            d1 = 2.75
            if t < 1 / d1:
                return n1 * t * t
            elif t < 2 / d1:
                t -= 1.5 / d1
                return n1 * t * t + 0.75
            elif t < 2.5 / d1:
                t -= 2.25 / d1
                return n1 * t * t + 0.9375
            else:
                t -= 2.625 / d1
                return n1 * t * t + 0.984375
        elif easing_type == EasingType.EASE_IN_BOUNCE:
            return 1 - EasingEngine.ease(1 - t, EasingType.EASE_OUT_BOUNCE)
        elif easing_type == EasingType.EASE_IN_OUT_BOUNCE:
            if t < 0.5:
                return (1 - EasingEngine.ease(1 - 2 * t, EasingType.EASE_OUT_BOUNCE)) / 2
            else:
                return (1 + EasingEngine.ease(2 * t - 1, EasingType.EASE_OUT_BOUNCE)) / 2
        
        return t

class FrameInterpolator:
    """Interpolate between keyframes using easing curves"""
    
    def __init__(self, easing: EasingType = EasingType.LINEAR):
        self.easing = easing
        self.easing_engine = EasingEngine()
    
    def interpolate_value(self, start: float, end: float, t: float) -> float:
        """Interpolate single value with easing"""
        eased_t = self.easing_engine.ease(t, self.easing)
        return start + (end - start) * eased_t
    
    def interpolate_position(self, start: Tuple[float, float], 
                            end: Tuple[float, float], t: float) -> Tuple[float, float]:
        """Interpolate 2D position"""
        eased_t = self.easing_engine.ease(t, self.easing)
        x = start[0] + (end[0] - start[0]) * eased_t
        y = start[1] + (end[1] - start[1]) * eased_t
        return (x, y)
    
    def generate_frames(self, keyframes: List[Dict[str, Any]], 
                       timing_config: TimingConfig) -> List[Dict[str, Any]]:
        """
        Generate in-between frames from keyframes
        
        Args:
            keyframes: List of keyframe dicts with 'frame', 'position', 'rotation', etc.
            timing_config: Timing configuration
            
        Returns:
            Complete frame list with interpolated values
        """
        if len(keyframes) < 2:
            return keyframes
        
        frames = []
        
        # Sort keyframes by frame number
        keyframes_sorted = sorted(keyframes, key=lambda k: k.get('frame', 0))
        
        for i in range(len(keyframes_sorted) - 1):
            start_kf = keyframes_sorted[i]
            end_kf = keyframes_sorted[i + 1]
            
            start_frame = start_kf['frame']
            end_frame = end_kf['frame']
            
            # Generate in-betweens
            for frame_num in range(start_frame, end_frame + 1):
                t = (frame_num - start_frame) / (end_frame - start_frame) if end_frame > start_frame else 0
                
                frame_data = {'frame': frame_num}
                
                # Interpolate each property
                for key in start_kf.keys():
                    if key == 'frame':
                        continue
                    
                    if key in end_kf:
                        start_val = start_kf[key]
                        end_val = end_kf[key]
                        
                        if isinstance(start_val, (int, float)) and isinstance(end_val, (int, float)):
                            frame_data[key] = self.interpolate_value(start_val, end_val, t)
                        elif isinstance(start_val, (tuple, list)) and len(start_val) == 2:
                            frame_data[key] = self.interpolate_position(
                                tuple(start_val), tuple(end_val), t
                            )
                        else:
                            # Can't interpolate, use start value
                            frame_data[key] = start_val
                
                frames.append(frame_data)
        
        return frames

class BPMSyncEngine:
    """Synchronize animations to music BPM"""
    
    def __init__(self, fps: int = 24, bpm: int = 120):
        self.fps = fps
        self.bpm = bpm
    
    @property
    def frames_per_beat(self) -> float:
        """Calculate frames per beat: (frame_rate ÷ BPM) × 60"""
        return (self.fps / self.bpm) * 60
    
    @property
    def beats_per_frame(self) -> float:
        """Calculate beats per frame"""
        return 1.0 / self.frames_per_beat
    
    def get_beat_frames(self, num_beats: int) -> int:
        """Get number of frames for given beats"""
        return int(self.frames_per_beat * num_beats)
    
    def snap_to_beat(self, frame: int) -> int:
        """Snap frame number to nearest beat"""
        beat_frame = self.frames_per_beat
        return int(round(frame / beat_frame) * beat_frame)
    
    def get_beat_timing(self, total_frames: int) -> List[int]:
        """Get all beat hit frames within total frame count"""
        beats = []
        frame = 0
        while frame < total_frames:
            beats.append(int(frame))
            frame += self.frames_per_beat
        return beats

class AnimationTimingSystem:
    """Complete animation timing system integrating all components"""
    
    def __init__(self, timing_config: TimingConfig):
        self.config = timing_config
        self.interpolator = FrameInterpolator()
        
        if timing_config.bpm:
            self.bpm_sync = BPMSyncEngine(timing_config.fps, timing_config.bpm)
        else:
            self.bpm_sync = None
    
    def create_animation(self, keyframes: List[Dict[str, Any]], 
                        easing: EasingType = EasingType.LINEAR) -> List[Dict[str, Any]]:
        """
        Create complete animation from keyframes
        
        Args:
            keyframes: List of keyframe definitions
            easing: Easing function to use
            
        Returns:
            Complete frame sequence
        """
        self.interpolator.easing = easing
        frames = self.interpolator.generate_frames(keyframes, self.config)
        
        # Apply loop if needed
        if self.config.loop and self.config.ping_pong:
            # Ping-pong: forward then reverse
            reverse_frames = list(reversed(frames[1:-1]))
            frames.extend(reverse_frames)
        
        return frames
    
    def sync_to_beats(self, keyframes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Snap keyframe timing to musical beats"""
        if not self.bpm_sync:
            return keyframes
        
        synced_keyframes = []
        for kf in keyframes:
            synced_kf = kf.copy()
            synced_kf['frame'] = self.bpm_sync.snap_to_beat(kf['frame'])
            synced_keyframes.append(synced_kf)
        
        return synced_keyframes
    
    def validate_animation(self, aseprite_file: str) -> bool:
        """
        Validate animation timing and loops - chain compatible method.
        
        Args:
            aseprite_file: Path to Aseprite animation file
            
        Returns:
            True if animation timing is valid
        """
        # Basic validation - check file exists and has proper extension
        from pathlib import Path
        path = Path(aseprite_file)
        
        if not path.exists():
            return False
        
        if path.suffix not in ['.aseprite', '.ase', '.gif', '.png']:
            return False
        
        # TODO: In production, parse Aseprite file and validate:
        # - Frame timing consistency
        # - Loop points match
        # - FPS is consistent
        # - No duplicate frames at loop point
        
        return True  # Assume valid for now

# Module-level logger
import logging
logger = logging.getLogger(__name__)
logger.info("[OK] Animation Timing System initialized")

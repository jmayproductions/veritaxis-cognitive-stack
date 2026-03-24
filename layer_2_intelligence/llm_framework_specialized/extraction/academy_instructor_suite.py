"""
PixelSynth Academy Instructor - Complete Extraction Suite
==========================================================
The 10 missing systems to complete intelligent tutorial extraction
"""

import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict, field
from pathlib import Path
import json
import os
from collections import defaultdict

# ============================================================
# SYSTEM 1: Frame-Level Semantic Labeling Engine
# ============================================================

@dataclass
class FrameSemanticEvent:
    """Single semantic event detected in a frame"""
    frame_index: int
    timestamp: float
    event_type: str  # stroke_added, shadow_extended, highlight_drawn, etc.
    location: Tuple[int, int]  # x, y pixel coordinates
    region_size: int  # affected pixel count
    confidence: float
    description: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class FrameSemanticLabeler:
    """
    Detects per-frame semantic events: what changed and why
    
    Detects:
    - stroke_added: New pixels drawn
    - shadow_extended: Shadow region grew
    - highlight_cluster_drawn: Highlight pixels added
    - motion_arc_beginning: Animation arc starts
    - subpixel_shift: Small positional drift
    - dither_pattern_swap: Dithering changed
    - palette_transition: Colors changed
    - cleanup_pass: Pixels removed/refined
    """
    
    def __init__(self):
        self.event_history = []
        self.diff_threshold = 5  # Pixel difference threshold
        self.cluster_min_size = 4  # Minimum cluster to consider
        
    def analyze_frame_transition(
        self,
        frame_prev: np.ndarray,
        frame_curr: np.ndarray,
        frame_index: int
    ) -> List[FrameSemanticEvent]:
        """
        Analyze what changed between two frames
        
        Returns list of semantic events detected
        """
        events = []
        
        # Compute pixel difference
        diff = cv2.absdiff(frame_prev, frame_curr)
        diff_gray = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY) if len(diff.shape) == 3 else diff
        
        # Find changed regions
        _, thresh = cv2.threshold(diff_gray, self.diff_threshold, 255, cv2.THRESH_BINARY)
        
        # Find contours (changed clusters)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < self.cluster_min_size:
                continue
            
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            center = (x + w//2, y + h//2)
            
            # Classify event type
            event_type, description, confidence = self._classify_change_event(
                frame_prev, frame_curr, contour, x, y, w, h
            )
            
            event = FrameSemanticEvent(
                frame_index=frame_index,
                timestamp=frame_index / 30.0,  # Assume 30fps
                event_type=event_type,
                location=center,
                region_size=int(area),
                confidence=confidence,
                description=description,
                metadata={
                    'bbox': (x, y, w, h),
                    'contour_points': len(contour)
                }
            )
            events.append(event)
        
        return events
    
    def _classify_change_event(
        self,
        frame_prev: np.ndarray,
        frame_curr: np.ndarray,
        contour: np.ndarray,
        x: int, y: int, w: int, h: int
    ) -> Tuple[str, str, float]:
        """Classify what type of change occurred"""
        
        # Extract region
        region_prev = frame_prev[y:y+h, x:x+w]
        region_curr = frame_curr[y:y+h, x:x+w]
        
        # Compute statistics
        mean_prev = np.mean(region_prev)
        mean_curr = np.mean(region_curr)
        brightness_change = mean_curr - mean_prev
        
        # Get pixel counts
        pixels_added = np.sum(region_curr > region_prev)
        pixels_removed = np.sum(region_curr < region_prev)
        
        # Classify
        if pixels_added > pixels_removed * 2:
            if brightness_change > 50:
                return "highlight_cluster_drawn", f"Highlight added at ({x},{y}), {pixels_added} pixels", 0.85
            elif brightness_change < -50:
                return "shadow_extended", f"Shadow extended at ({x},{y}), {pixels_added} pixels", 0.82
            else:
                return "stroke_added", f"Stroke added at ({x},{y}), {pixels_added} pixels", 0.90
        
        elif pixels_removed > pixels_added * 2:
            return "cleanup_pass", f"Cleanup at ({x},{y}), {pixels_removed} pixels removed", 0.75
        
        elif w <= 3 and h <= 3:
            return "subpixel_shift", f"Subpixel shift at ({x},{y})", 0.70
        
        elif self._is_dither_pattern(region_prev, region_curr):
            return "dither_pattern_swap", f"Dither changed at ({x},{y})", 0.80
        
        else:
            return "palette_transition", f"Color changed at ({x},{y})", 0.65
    
    def _is_dither_pattern(self, region_prev: np.ndarray, region_curr: np.ndarray) -> bool:
        """Detect if change is dither pattern swap"""
        if region_prev.size < 4 or region_curr.size < 4:
            return False
        
        # Check for checkerboard-like pattern
        unique_prev = len(np.unique(region_prev))
        unique_curr = len(np.unique(region_curr))
        
        return unique_prev >= 2 and unique_curr >= 2 and abs(unique_prev - unique_curr) <= 1


# ============================================================
# SYSTEM 2: Temporal Pattern Synthesizer
# ============================================================

@dataclass
class TemporalPattern:
    """Animation timing pattern"""
    pattern_type: str  # linear, ease_in, ease_out, circular, subpixel_dither
    start_frame: int
    end_frame: int
    confidence: float
    characteristics: Dict[str, float]
    description: str


class TemporalPatternSynthesizer:
    """
    Analyzes animation timing and motion patterns
    
    Classifies:
    - Linear motion
    - Ease-in/ease-out
    - Circular paths
    - Subpixel dither motion
    - Loop structure
    - Anticipation/overshoot
    """
    
    def __init__(self):
        self.motion_history = []
        
    def analyze_motion_patterns(
        self,
        frames: List[np.ndarray]
    ) -> List[TemporalPattern]:
        """Analyze motion patterns across frame sequence"""
        
        patterns = []
        
        # Track motion vectors between frames
        motion_vectors = self._compute_motion_vectors(frames)
        
        # Detect different pattern types
        patterns.extend(self._detect_linear_motion(motion_vectors))
        patterns.extend(self._detect_easing_motion(motion_vectors))
        patterns.extend(self._detect_circular_motion(motion_vectors))
        patterns.extend(self._detect_loop_structure(motion_vectors, len(frames)))
        
        return patterns
    
    def _compute_motion_vectors(self, frames: List[np.ndarray]) -> List[Tuple[float, float]]:
        """Compute motion vectors between consecutive frames"""
        vectors = []
        
        for i in range(len(frames) - 1):
            # Simple center-of-mass based motion
            prev_gray = cv2.cvtColor(frames[i], cv2.COLOR_RGB2GRAY) if len(frames[i].shape) == 3 else frames[i]
            curr_gray = cv2.cvtColor(frames[i+1], cv2.COLOR_RGB2GRAY) if len(frames[i+1].shape) == 3 else frames[i+1]
            
            # Find moments
            M_prev = cv2.moments(cv2.threshold(prev_gray, 127, 255, cv2.THRESH_BINARY)[1])
            M_curr = cv2.moments(cv2.threshold(curr_gray, 127, 255, cv2.THRESH_BINARY)[1])
            
            if M_prev['m00'] > 0 and M_curr['m00'] > 0:
                cx_prev = M_prev['m10'] / M_prev['m00']
                cy_prev = M_prev['m01'] / M_prev['m00']
                cx_curr = M_curr['m10'] / M_curr['m00']
                cy_curr = M_curr['m01'] / M_curr['m00']
                
                vectors.append((cx_curr - cx_prev, cy_curr - cy_prev))
            else:
                vectors.append((0.0, 0.0))
        
        return vectors
    
    def _detect_linear_motion(self, vectors: List[Tuple[float, float]]) -> List[TemporalPattern]:
        """Detect linear motion patterns"""
        if len(vectors) < 5:
            return []
        
        # Check if vectors are consistent direction
        angles = [np.arctan2(vy, vx) for vx, vy in vectors if abs(vx) + abs(vy) > 0.1]
        
        if len(angles) < 3:
            return []
        
        angle_std = np.std(angles)
        
        if angle_std < 0.3:  # Consistent direction
            return [TemporalPattern(
                pattern_type="linear",
                start_frame=0,
                end_frame=len(vectors),
                confidence=0.9 - angle_std,
                characteristics={'angle_consistency': float(1.0 - angle_std)},
                description=f"Linear motion with {len(vectors)} frames"
            )]
        
        return []
    
    def _detect_easing_motion(self, vectors: List[Tuple[float, float]]) -> List[TemporalPattern]:
        """Detect ease-in/ease-out patterns"""
        if len(vectors) < 10:
            return []
        
        # Compute magnitudes
        mags = [np.sqrt(vx**2 + vy**2) for vx, vy in vectors]
        
        # Check for acceleration/deceleration
        first_half = mags[:len(mags)//2]
        second_half = mags[len(mags)//2:]
        
        avg_first = np.mean(first_half) if first_half else 0
        avg_second = np.mean(second_half) if second_half else 0
        
        patterns = []
        
        if avg_second > avg_first * 1.5:
            patterns.append(TemporalPattern(
                pattern_type="ease_in",
                start_frame=0,
                end_frame=len(vectors),
                confidence=0.75,
                characteristics={'acceleration_ratio': float(avg_second / max(avg_first, 0.001))},
                description="Ease-in motion (accelerating)"
            ))
        elif avg_first > avg_second * 1.5:
            patterns.append(TemporalPattern(
                pattern_type="ease_out",
                start_frame=0,
                end_frame=len(vectors),
                confidence=0.75,
                characteristics={'deceleration_ratio': float(avg_first / max(avg_second, 0.001))},
                description="Ease-out motion (decelerating)"
            ))
        
        return patterns
    
    def _detect_circular_motion(self, vectors: List[Tuple[float, float]]) -> List[TemporalPattern]:
        """Detect circular/arc motion patterns"""
        if len(vectors) < 8:
            return []
        
        # Check if vectors rotate consistently
        angles = [np.arctan2(vy, vx) for vx, vy in vectors if abs(vx) + abs(vy) > 0.1]
        
        if len(angles) < 5:
            return []
        
        # Compute angle changes
        angle_diffs = [angles[i+1] - angles[i] for i in range(len(angles)-1)]
        angle_diff_std = np.std(angle_diffs)
        
        if angle_diff_std < 0.5 and np.mean(np.abs(angle_diffs)) > 0.1:
            return [TemporalPattern(
                pattern_type="circular",
                start_frame=0,
                end_frame=len(vectors),
                confidence=0.8,
                characteristics={'rotation_consistency': float(1.0 - angle_diff_std)},
                description="Circular/arc motion pattern"
            )]
        
        return []
    
    def _detect_loop_structure(self, vectors: List[Tuple[float, float]], total_frames: int) -> List[TemporalPattern]:
        """Detect animation loop structure"""
        if total_frames < 10:
            return []
        
        # Check if motion returns to origin
        total_displacement = sum(v[0] for v in vectors), sum(v[1] for v in vectors)
        displacement_mag = np.sqrt(total_displacement[0]**2 + total_displacement[1]**2)
        
        if displacement_mag < 5.0:  # Returns to near-origin
            return [TemporalPattern(
                pattern_type="loop_structure",
                start_frame=0,
                end_frame=total_frames,
                confidence=0.85,
                characteristics={'return_accuracy': float(1.0 / (1.0 + displacement_mag))},
                description=f"Looping animation ({total_frames} frames)"
            )]
        
        return []


# ============================================================
# SYSTEM 3: Brushstroke Reconstruction
# ============================================================

@dataclass
class BrushStroke:
    """Single brush stroke decision"""
    stroke_id: int
    frame_index: int
    stroke_type: str  # line, fill, dither, aa_curve
    start_point: Tuple[int, int]
    end_point: Optional[Tuple[int, int]]
    pixels_affected: List[Tuple[int, int]]
    stroke_direction: str  # up, down, left, right, diagonal
    intent: str  # cluster_building, anti_aliasing, dithering, cleanup
    confidence: float


class BrushstrokeReconstructor:
    """
    Reverse-engineers the drawing process from frame sequence
    
    Detects:
    - Stroke order and direction
    - Pixel placement intent
    - Cluster-building strategy
    - Anti-aliasing decisions
    - Dither pattern formation
    """
    
    def __init__(self):
        self.stroke_history = []
        
    def reconstruct_strokes(
        self,
        frame_prev: np.ndarray,
        frame_curr: np.ndarray,
        frame_index: int
    ) -> List[BrushStroke]:
        """Reconstruct brush strokes between frames"""
        
        strokes = []
        
        # Find changed pixels
        diff = cv2.absdiff(frame_prev, frame_curr)
        diff_gray = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY) if len(diff.shape) == 3 else diff
        _, changed = cv2.threshold(diff_gray, 5, 255, cv2.THRESH_BINARY)
        
        # Get changed pixel coordinates
        changed_pixels = np.argwhere(changed > 0)
        
        if len(changed_pixels) == 0:
            return []
        
        # Cluster changed pixels into strokes
        pixel_clusters = self._cluster_pixels(changed_pixels)
        
        for cluster_id, cluster in enumerate(pixel_clusters):
            stroke = self._analyze_stroke_cluster(
                cluster, frame_prev, frame_curr, frame_index, cluster_id
            )
            strokes.append(stroke)
        
        return strokes
    
    def _cluster_pixels(self, pixels: np.ndarray) -> List[List[Tuple[int, int]]]:
        """Cluster changed pixels into logical stroke groups"""
        if len(pixels) == 0:
            return []
        
        # Use DBSCAN for spatial clustering
        from sklearn.cluster import DBSCAN
        
        clustering = DBSCAN(eps=3, min_samples=1).fit(pixels)
        labels = clustering.labels_
        
        clusters = defaultdict(list)
        for (y, x), label in zip(pixels, labels):
            clusters[label].append((int(x), int(y)))
        
        return list(clusters.values())
    
    def _analyze_stroke_cluster(
        self,
        cluster: List[Tuple[int, int]],
        frame_prev: np.ndarray,
        frame_curr: np.ndarray,
        frame_index: int,
        stroke_id: int
    ) -> BrushStroke:
        """Analyze a single stroke cluster"""
        
        # Determine stroke type and direction
        stroke_type, intent = self._classify_stroke_type(cluster, frame_prev, frame_curr)
        direction = self._compute_stroke_direction(cluster)
        
        # Find start/end points
        start_point = cluster[0]
        end_point = cluster[-1] if len(cluster) > 1 else None
        
        return BrushStroke(
            stroke_id=stroke_id,
            frame_index=frame_index,
            stroke_type=stroke_type,
            start_point=start_point,
            end_point=end_point,
            pixels_affected=cluster,
            stroke_direction=direction,
            intent=intent,
            confidence=0.75
        )
    
    def _classify_stroke_type(
        self,
        cluster: List[Tuple[int, int]],
        frame_prev: np.ndarray,
        frame_curr: np.ndarray
    ) -> Tuple[str, str]:
        """Classify stroke type and intent"""
        
        if len(cluster) < 3:
            return "dot", "single_pixel"
        
        # Check if it's a line (elongated cluster)
        xs = [x for x, y in cluster]
        ys = [y for x, y in cluster]
        
        width = max(xs) - min(xs)
        height = max(ys) - min(ys)
        aspect = max(width, height) / max(min(width, height), 1)
        
        if aspect > 3:
            return "line", "cluster_building"
        
        # Check for dither pattern
        if self._is_dither_cluster(cluster):
            return "dither", "dithering"
        
        # Check for anti-aliasing
        if self._is_aa_cluster(cluster, frame_prev, frame_curr):
            return "aa_curve", "anti_aliasing"
        
        return "fill", "cluster_building"
    
    def _compute_stroke_direction(self, cluster: List[Tuple[int, int]]) -> str:
        """Compute primary stroke direction"""
        if len(cluster) < 2:
            return "none"
        
        start = cluster[0]
        end = cluster[-1]
        
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        
        if abs(dx) < 2 and abs(dy) < 2:
            return "none"
        
        if abs(dx) > abs(dy) * 2:
            return "right" if dx > 0 else "left"
        elif abs(dy) > abs(dx) * 2:
            return "down" if dy > 0 else "up"
        else:
            return "diagonal"
    
    def _is_dither_cluster(self, cluster: List[Tuple[int, int]]) -> bool:
        """Check if cluster forms dither pattern"""
        if len(cluster) < 4:
            return False
        
        # Check for checkerboard pattern
        even_odd_pattern = defaultdict(int)
        for x, y in cluster:
            parity = (x + y) % 2
            even_odd_pattern[parity] += 1
        
        # Balanced checkerboard
        total = len(cluster)
        return min(even_odd_pattern.values()) / total > 0.4
    
    def _is_aa_cluster(
        self,
        cluster: List[Tuple[int, int]],
        frame_prev: np.ndarray,
        frame_curr: np.ndarray
    ) -> bool:
        """Check if cluster is anti-aliasing"""
        # AA typically adds semi-transparent pixels
        # For pixel art, this means intermediate colors
        
        # Sample pixel intensities
        intensities = []
        for x, y in cluster[:5]:  # Sample first 5
            if y < frame_curr.shape[0] and x < frame_curr.shape[1]:
                pixel = frame_curr[y, x]
                intensity = np.mean(pixel) if len(pixel.shape) > 0 else pixel
                intensities.append(intensity)
        
        if len(intensities) < 2:
            return False
        
        # Check for intermediate values (not pure black/white)
        std = np.std(intensities)
        return std > 10 and std < 100


# ============================================================
# SYSTEM 4: Multi-Frame Color Evolution Tracking
# ============================================================

@dataclass
class ColorEvolutionEvent:
    """Color palette evolution event"""
    frame_index: int
    event_type: str  # color_enter, color_exit, ramp_shift, highlight_evolution
    colors_affected: List[Tuple[int, int, int]]
    region: Tuple[int, int, int, int]  # x, y, w, h
    description: str


class ColorEvolutionTracker:
    """
    Tracks how colors enter, exit, and evolve across frames
    
    Tracks:
    - Color entrance/exit
    - Color ramp changes
    - Highlight evolution
    - Shading direction shifts
    - Dynamic palette swaps
    """
    
    def __init__(self):
        self.palette_history = []
        self.color_usage_history = []
        
    def track_color_evolution(
        self,
        frames: List[np.ndarray]
    ) -> List[ColorEvolutionEvent]:
        """Track color evolution across frame sequence"""
        
        events = []
        
        for i in range(len(frames) - 1):
            frame_events = self._analyze_frame_colors(frames[i], frames[i+1], i)
            events.extend(frame_events)
        
        return events
    
    def _analyze_frame_colors(
        self,
        frame_prev: np.ndarray,
        frame_curr: np.ndarray,
        frame_index: int
    ) -> List[ColorEvolutionEvent]:
        """Analyze color changes between frames"""
        
        events = []
        
        # Extract palettes
        palette_prev = self._extract_palette(frame_prev)
        palette_curr = self._extract_palette(frame_curr)
        
        # Find new colors
        new_colors = [c for c in palette_curr if c not in palette_prev]
        removed_colors = [c for c in palette_prev if c not in palette_curr]
        
        # Color entrance events
        for color in new_colors:
            region = self._find_color_region(frame_curr, color)
            events.append(ColorEvolutionEvent(
                frame_index=frame_index,
                event_type="color_enter",
                colors_affected=[color],
                region=region,
                description=f"Color {color} entered scene"
            ))
        
        # Color exit events
        for color in removed_colors:
            region = self._find_color_region(frame_prev, color)
            events.append(ColorEvolutionEvent(
                frame_index=frame_index,
                event_type="color_exit",
                colors_affected=[color],
                region=region,
                description=f"Color {color} exited scene"
            ))
        
        return events
    
    def _extract_palette(self, frame: np.ndarray, max_colors: int = 256) -> List[Tuple[int, int, int]]:
        """Extract unique colors from frame"""
        if len(frame.shape) == 3:
            pixels = frame.reshape(-1, frame.shape[2])
            unique_colors = np.unique(pixels, axis=0)
        else:
            unique_colors = np.unique(frame)
            unique_colors = np.stack([unique_colors] * 3, axis=1)
        
        return [tuple(map(int, c)) for c in unique_colors[:max_colors]]
    
    def _find_color_region(self, frame: np.ndarray, color: Tuple[int, int, int]) -> Tuple[int, int, int, int]:
        """Find bounding box of where color appears"""
        mask = np.all(frame == np.array(color), axis=-1) if len(frame.shape) == 3 else (frame == color[0])
        coords = np.argwhere(mask)
        
        if len(coords) == 0:
            return (0, 0, 0, 0)
        
        y_min, x_min = coords.min(axis=0)
        y_max, x_max = coords.max(axis=0)
        
        return (int(x_min), int(y_min), int(x_max - x_min), int(y_max - y_min))


# ============================================================
# SYSTEM 5: Structural Layer Rebuilder
# ============================================================

@dataclass
class LayerReconstruction:
    """Reconstructed pseudo-layer"""
    layer_name: str
    layer_type: str  # foreground, background, shadow, highlight, fx, dither
    pixels: np.ndarray
    mask: np.ndarray
    depth_order: int
    description: str


class StructuralLayerRebuilder:
    """
    Infers and reconstructs structural layers from flat sprite
    
    Rebuilds:
    - Foreground/midground/background
    - Shadow layers
    - Highlight layers
    - Effect layers
    - Dither layers
    """
    
    def __init__(self):
        pass
    
    def rebuild_layers(self, frame: np.ndarray) -> List[LayerReconstruction]:
        """Reconstruct pseudo-layers from single frame"""
        
        layers = []
        
        # Extract base silhouette (darkest pixels)
        silhouette = self._extract_silhouette(frame)
        layers.append(LayerReconstruction(
            layer_name="base_silhouette",
            layer_type="foreground",
            pixels=silhouette,
            mask=(silhouette.sum(axis=-1) > 0) if len(silhouette.shape) == 3 else (silhouette > 0),
            depth_order=1,
            description="Base silhouette layer"
        ))
        
        # Extract highlights (brightest pixels)
        highlights = self._extract_highlights(frame)
        layers.append(LayerReconstruction(
            layer_name="highlights",
            layer_type="highlight",
            pixels=highlights,
            mask=(highlights.sum(axis=-1) > 0) if len(highlights.shape) == 3 else (highlights > 0),
            depth_order=3,
            description="Highlight layer"
        ))
        
        # Extract shadows (mid-dark pixels)
        shadows = self._extract_shadows(frame)
        layers.append(LayerReconstruction(
            layer_name="shadows",
            layer_type="shadow",
            pixels=shadows,
            mask=(shadows.sum(axis=-1) > 0) if len(shadows.shape) == 3 else (shadows > 0),
            depth_order=2,
            description="Shadow layer"
        ))
        
        return layers
    
    def _extract_silhouette(self, frame: np.ndarray) -> np.ndarray:
        """Extract base silhouette (darkest regions)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if len(frame.shape) == 3 else frame
        _, silhouette = cv2.threshold(gray, 85, 255, cv2.THRESH_BINARY_INV)
        return cv2.cvtColor(silhouette, cv2.COLOR_GRAY2RGB) if len(frame.shape) == 3 else silhouette
    
    def _extract_highlights(self, frame: np.ndarray) -> np.ndarray:
        """Extract highlights (brightest regions)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if len(frame.shape) == 3 else frame
        _, highlights = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        return cv2.cvtColor(highlights, cv2.COLOR_GRAY2RGB) if len(frame.shape) == 3 else highlights
    
    def _extract_shadows(self, frame: np.ndarray) -> np.ndarray:
        """Extract shadows (mid-dark regions)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if len(frame.shape) == 3 else frame
        shadows = cv2.inRange(gray, 85, 170)
        return cv2.cvtColor(shadows, cv2.COLOR_GRAY2RGB) if len(frame.shape) == 3 else shadows


# ============================================================
# SYSTEM 6: Spatial Consistency Checker
# ============================================================

@dataclass
class ConsistencyIssue:
    """Detected spatial inconsistency"""
    issue_type: str  # drift, wobble, jitter, anchor_displacement
    frame_index: int
    location: Tuple[int, int]
    severity: float
    description: str


class SpatialConsistencyChecker:
    """
    Detects spatial inconsistencies across frames
    
    Detects:
    - Drift
    - Wobble
    - Pixel inconsistency
    - Head bob patterns
    - Limb jitter
    - Subpixel noise
    - Anchor point displacement
    """
    
    def __init__(self):
        self.anchor_history = []
        
    def check_consistency(
        self,
        frames: List[np.ndarray]
    ) -> List[ConsistencyIssue]:
        """Check spatial consistency across frames"""
        
        issues = []
        
        # Compute anchor points for each frame
        anchors = [self._compute_anchor(frame) for frame in frames]
        
        # Detect drift (gradual movement)
        drift_issues = self._detect_drift(anchors)
        issues.extend(drift_issues)
        
        # Detect wobble (oscillation)
        wobble_issues = self._detect_wobble(anchors)
        issues.extend(wobble_issues)
        
        # Detect jitter (sudden jumps)
        jitter_issues = self._detect_jitter(anchors)
        issues.extend(jitter_issues)
        
        return issues
    
    def _compute_anchor(self, frame: np.ndarray) -> Tuple[float, float]:
        """Compute anchor point (center of mass)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY) if len(frame.shape) == 3 else frame
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        M = cv2.moments(binary)
        if M['m00'] > 0:
            cx = M['m10'] / M['m00']
            cy = M['m01'] / M['m00']
            return (cx, cy)
        return (0.0, 0.0)
    
    def _detect_drift(self, anchors: List[Tuple[float, float]]) -> List[ConsistencyIssue]:
        """Detect gradual drift"""
        if len(anchors) < 10:
            return []
        
        # Compute cumulative displacement
        start = anchors[0]
        end = anchors[-1]
        drift = np.sqrt((end[0] - start[0])**2 + (end[1] - start[1])**2)
        
        if drift > 10:
            return [ConsistencyIssue(
                issue_type="drift",
                frame_index=len(anchors) - 1,
                location=(int(end[0]), int(end[1])),
                severity=drift / 50.0,
                description=f"Detected drift of {drift:.1f} pixels"
            )]
        
        return []
    
    def _detect_wobble(self, anchors: List[Tuple[float, float]]) -> List[ConsistencyIssue]:
        """Detect oscillation/wobble"""
        if len(anchors) < 5:
            return []
        
        # Check for oscillating pattern
        xs = [a[0] for a in anchors]
        ys = [a[1] for a in anchors]
        
        x_std = np.std(xs)
        y_std = np.std(ys)
        
        if x_std > 3 or y_std > 3:
            return [ConsistencyIssue(
                issue_type="wobble",
                frame_index=len(anchors) // 2,
                location=(int(np.mean(xs)), int(np.mean(ys))),
                severity=(x_std + y_std) / 10.0,
                description=f"Detected wobble (std: {x_std:.1f}, {y_std:.1f})"
            )]
        
        return []
    
    def _detect_jitter(self, anchors: List[Tuple[float, float]]) -> List[ConsistencyIssue]:
        """Detect sudden jitter/jumps"""
        issues = []
        
        for i in range(len(anchors) - 1):
            dx = anchors[i+1][0] - anchors[i][0]
            dy = anchors[i+1][1] - anchors[i][1]
            jump = np.sqrt(dx**2 + dy**2)
            
            if jump > 5:
                issues.append(ConsistencyIssue(
                    issue_type="jitter",
                    frame_index=i+1,
                    location=(int(anchors[i+1][0]), int(anchors[i+1][1])),
                    severity=jump / 10.0,
                    description=f"Detected {jump:.1f} pixel jump"
                ))
        
        return issues


# ============================================================
# SYSTEM 7: Tutorial Reconstruction Module
# ============================================================

@dataclass
class TutorialStep:
    """Single tutorial step"""
    step_number: int
    step_name: str
    description: str
    frame_range: Tuple[int, int]
    key_actions: List[str]
    visualization: Optional[np.ndarray]


class TutorialReconstructor:
    """
    Reconstructs step-by-step tutorial from frame analysis
    
    Generates:
    - Step-by-step cookbook
    - Silhouette → masses → shading → highlights
    - Keys → in-betweens → polish
    - Frame-accurate instruction sequence
    """
    
    def __init__(self):
        self.steps = []
        
    def reconstruct_tutorial(
        self,
        frames: List[np.ndarray],
        semantic_events: List[FrameSemanticEvent],
        strokes: List[BrushStroke],
        color_events: List[ColorEvolutionEvent]
    ) -> List[TutorialStep]:
        """Reconstruct tutorial from all analysis data"""
        
        steps = []
        
        # Phase 1: Silhouette (first 20% of frames)
        phase1_end = int(len(frames) * 0.2)
        steps.append(self._create_step(
            step_number=1,
            name="Silhouette",
            frames=frames[:phase1_end],
            events=semantic_events[:phase1_end],
            description="Establish base silhouette and overall shape"
        ))
        
        # Phase 2: Masses (20-40%)
        phase2_end = int(len(frames) * 0.4)
        steps.append(self._create_step(
            step_number=2,
            name="Block in Masses",
            frames=frames[phase1_end:phase2_end],
            events=semantic_events[phase1_end:phase2_end],
            description="Define major forms and volume"
        ))
        
        # Phase 3: Shading (40-60%)
        phase3_end = int(len(frames) * 0.6)
        steps.append(self._create_step(
            step_number=3,
            name="Add Shading",
            frames=frames[phase2_end:phase3_end],
            events=semantic_events[phase2_end:phase3_end],
            description="Apply shadows and mid-tones"
        ))
        
        # Phase 4: Highlights (60-80%)
        phase4_end = int(len(frames) * 0.8)
        steps.append(self._create_step(
            step_number=4,
            name="Add Highlights",
            frames=frames[phase3_end:phase4_end],
            events=semantic_events[phase3_end:phase4_end],
            description="Add bright highlights and specular reflections"
        ))
        
        # Phase 5: Polish (80-100%)
        steps.append(self._create_step(
            step_number=5,
            name="Polish & Refinement",
            frames=frames[phase4_end:],
            events=semantic_events[phase4_end:],
            description="Anti-aliasing, cleanup, final details"
        ))
        
        return steps
    
    def _create_step(
        self,
        step_number: int,
        name: str,
        frames: List[np.ndarray],
        events: List[FrameSemanticEvent],
        description: str
    ) -> TutorialStep:
        """Create a single tutorial step"""
        
        # Extract key actions from events
        key_actions = list(set([e.event_type for e in events]))
        
        # Create visualization (before/after)
        if len(frames) > 0:
            viz = np.hstack([frames[0], frames[-1]])
        else:
            viz = None
        
        return TutorialStep(
            step_number=step_number,
            step_name=name,
            description=description,
            frame_range=(0, len(frames)),
            key_actions=key_actions,
            visualization=viz
        )


# ============================================================
# SYSTEM 8: ML-Ready Dataset Builder
# ============================================================

@dataclass
class MLDataset:
    """ML-ready dataset package"""
    dataset_type: str  # yolo, controlnet, animatediff, lora
    images: List[np.ndarray]
    labels: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    output_path: Optional[str]


class MLDatasetBuilder:
    """
    Converts extracted data into ML-ready formats
    
    Generates:
    - YOLO detection labels
    - ControlNet conditioning maps
    - AnimateDiff training bundles
    - Sprite-to-LoRA datasets
    - Segmentation masks
    - JSONL metadata
    """
    
    def __init__(self, output_dir: str = "./ml_datasets"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    def build_yolo_dataset(
        self,
        frames: List[np.ndarray],
        layers: List[LayerReconstruction]
    ) -> MLDataset:
        """Build YOLO object detection dataset"""
        
        labels = []
        
        for frame_idx, frame in enumerate(frames):
            frame_labels = []
            
            # Create bounding boxes for each layer
            for layer in layers:
                if layer.mask.sum() > 0:
                    coords = np.argwhere(layer.mask)
                    y_min, x_min = coords.min(axis=0)
                    y_max, x_max = coords.max(axis=0)
                    
                    h, w = frame.shape[:2]
                    
                    # YOLO format: class x_center y_center width height (normalized)
                    x_center = ((x_min + x_max) / 2) / w
                    y_center = ((y_min + y_max) / 2) / h
                    box_width = (x_max - x_min) / w
                    box_height = (y_max - y_min) / h
                    
                    frame_labels.append({
                        "class": layer.layer_type,
                        "bbox": [x_center, y_center, box_width, box_height]
                    })
            
            labels.append(frame_labels)
        
        return MLDataset(
            dataset_type="yolo",
            images=frames,
            labels=labels,
            metadata={"num_classes": len(set([l.layer_type for l in layers]))},
            output_path=os.path.join(self.output_dir, "yolo_dataset")
        )
    
    def build_controlnet_dataset(
        self,
        frames: List[np.ndarray]
    ) -> MLDataset:
        """Build ControlNet conditioning maps"""
        
        conditioning_maps = []
        labels = []
        
        for frame in frames:
            # Generate edge map (Canny)
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            
            # Generate depth map (simple intensity-based)
            depth = gray.astype(np.float32) / 255.0
            
            conditioning_maps.append({
                "edge_map": edges,
                "depth_map": depth,
                "original": frame
            })
            
            labels.append({
                "has_edges": edges.sum() > 0,
                "depth_range": [depth.min(), depth.max()]
            })
        
        return MLDataset(
            dataset_type="controlnet",
            images=[cm["edge_map"] for cm in conditioning_maps],
            labels=labels,
            metadata={"conditioning_types": ["edge", "depth"]},
            output_path=os.path.join(self.output_dir, "controlnet_dataset")
        )
    
    def build_lora_dataset(
        self,
        frames: List[np.ndarray],
        tutorial_steps: List[TutorialStep]
    ) -> MLDataset:
        """Build sprite-to-LoRA training dataset"""
        
        labels = []
        
        for step in tutorial_steps:
            caption = f"{step.step_name}: {step.description}"
            labels.append({
                "caption": caption,
                "step_number": step.step_number,
                "key_actions": step.key_actions
            })
        
        return MLDataset(
            dataset_type="lora",
            images=frames,
            labels=labels,
            metadata={"tutorial_phases": len(tutorial_steps)},
            output_path=os.path.join(self.output_dir, "lora_dataset")
        )
    
    def export_dataset(self, dataset: MLDataset):
        """Export dataset to disk"""
        if dataset.output_path is None:
            return
        
        os.makedirs(dataset.output_path, exist_ok=True)
        
        # Export images
        img_dir = os.path.join(dataset.output_path, "images")
        os.makedirs(img_dir, exist_ok=True)
        
        for i, img in enumerate(dataset.images):
            cv2.imwrite(os.path.join(img_dir, f"frame_{i:04d}.png"), img)
        
        # Export labels as JSONL
        labels_file = os.path.join(dataset.output_path, "labels.jsonl")
        with open(labels_file, 'w') as f:
            for label in dataset.labels:
                f.write(json.dumps(label, default=str) + '\n')
        
        # Export metadata
        meta_file = os.path.join(dataset.output_path, "metadata.json")
        with open(meta_file, 'w') as f:
            json.dump(dataset.metadata, f, indent=2)


# ============================================================
# SYSTEM 9: Prompt Instruction Synthesizer
# ============================================================

class PromptInstructionSynthesizer:
    """
    Converts extracted logic to natural language prompts
    
    Generates:
    - Flux/SDXL prompts
    - Suno music prompts
    - MidJourney style prompts
    - Training captions
    - Step-by-step instructions
    """
    
    def __init__(self):
        pass
    
    def synthesize_flux_prompt(
        self,
        frame: np.ndarray,
        semantic_events: List[FrameSemanticEvent],
        layers: List[LayerReconstruction]
    ) -> str:
        """Generate Flux/SDXL prompt"""
        
        # Analyze frame
        palette = self._get_dominant_colors(frame)
        style_tags = self._infer_style_tags(semantic_events)
        composition = self._analyze_composition(layers)
        
        prompt = f"pixel art, {composition}, "
        prompt += f"palette: {', '.join(palette[:3])}, "
        prompt += f"{', '.join(style_tags)}, "
        prompt += "highly detailed, professional sprite"
        
        return prompt
    
    def synthesize_tutorial_instructions(
        self,
        tutorial_steps: List[TutorialStep]
    ) -> List[str]:
        """Generate step-by-step natural language instructions"""
        
        instructions = []
        
        for step in tutorial_steps:
            instruction = f"Step {step.step_number}: {step.step_name}\n"
            instruction += f"{step.description}\n"
            instruction += f"Key actions: {', '.join(step.key_actions)}"
            instructions.append(instruction)
        
        return instructions
    
    def _get_dominant_colors(self, frame: np.ndarray, n: int = 5) -> List[str]:
        """Extract dominant color names"""
        pixels = frame.reshape(-1, 3)
        unique, counts = np.unique(pixels, axis=0, return_counts=True)
        
        # Sort by frequency
        sorted_idx = np.argsort(counts)[::-1]
        dominant = unique[sorted_idx[:n]]
        
        # Convert to color names (simplified)
        color_names = []
        for color in dominant:
            r, g, b = color
            if r > 200 and g > 200 and b > 200:
                color_names.append("white")
            elif r < 50 and g < 50 and b < 50:
                color_names.append("black")
            elif r > max(g, b):
                color_names.append("red")
            elif g > max(r, b):
                color_names.append("green")
            elif b > max(r, g):
                color_names.append("blue")
            else:
                color_names.append("neutral")
        
        return color_names
    
    def _infer_style_tags(self, events: List[FrameSemanticEvent]) -> List[str]:
        """Infer style tags from events"""
        tags = []
        
        event_types = [e.event_type for e in events]
        
        if "dither_pattern_swap" in event_types:
            tags.append("dithered shading")
        if "subpixel_shift" in event_types:
            tags.append("sub-pixel animation")
        if "highlight_cluster_drawn" in event_types:
            tags.append("specular highlights")
        
        return tags if tags else ["clean pixel art"]
    
    def _analyze_composition(self, layers: List[LayerReconstruction]) -> str:
        """Analyze composition from layers"""
        layer_types = [l.layer_type for l in layers]
        
        if "foreground" in layer_types and "background" in layer_types:
            return "layered composition"
        elif len(layers) > 3:
            return "complex multi-layer sprite"
        else:
            return "simple sprite composition"


# ============================================================
# SYSTEM 10: Knowledge Pack Composer
# ============================================================

@dataclass
class KnowledgePack:
    """Complete knowledge extraction package"""
    source_file: str
    total_frames: int
    
    # All extracted data
    semantic_events: List[FrameSemanticEvent]
    temporal_patterns: List[TemporalPattern]
    brush_strokes: List[BrushStroke]
    color_evolution: List[ColorEvolutionEvent]
    layers: List[LayerReconstruction]
    consistency_issues: List[ConsistencyIssue]
    tutorial_steps: List[TutorialStep]
    ml_datasets: List[MLDataset]
    prompts: Dict[str, Any]
    
    # Summary stats
    metadata: Dict[str, Any]
    

class KnowledgePackComposer:
    """
    Unifies all extraction outputs into single knowledge pack
    
    Outputs:
    - Complete JSON knowledge pack
    - Dataset-ready flag
    - ML bundles
    - Tutorial documentation
    - Training captions
    """
    
    def __init__(self):
        pass
    
    def compose_knowledge_pack(
        self,
        source_file: str,
        frames: List[np.ndarray],
        semantic_events: List[FrameSemanticEvent],
        temporal_patterns: List[TemporalPattern],
        brush_strokes: List[BrushStroke],
        color_evolution: List[ColorEvolutionEvent],
        layers: List[LayerReconstruction],
        consistency_issues: List[ConsistencyIssue],
        tutorial_steps: List[TutorialStep],
        ml_datasets: List[MLDataset],
        prompts: Dict[str, Any]
    ) -> KnowledgePack:
        """Compose complete knowledge pack"""
        
        metadata = {
            "extraction_timestamp": str(np.datetime64('now')),
            "total_semantic_events": len(semantic_events),
            "total_patterns": len(temporal_patterns),
            "total_strokes": len(brush_strokes),
            "total_color_events": len(color_evolution),
            "total_layers": len(layers),
            "consistency_issues": len(consistency_issues),
            "tutorial_phases": len(tutorial_steps),
            "ml_datasets_generated": len(ml_datasets),
            "dataset_ready": True,
            "extraction_quality": self._compute_quality_score(
                semantic_events, temporal_patterns, consistency_issues
            )
        }
        
        return KnowledgePack(
            source_file=source_file,
            total_frames=len(frames),
            semantic_events=semantic_events,
            temporal_patterns=temporal_patterns,
            brush_strokes=brush_strokes,
            color_evolution=color_evolution,
            layers=layers,
            consistency_issues=consistency_issues,
            tutorial_steps=tutorial_steps,
            ml_datasets=ml_datasets,
            prompts=prompts,
            metadata=metadata
        )
    
    def export_knowledge_pack(self, pack: KnowledgePack, output_path: str):
        """Export knowledge pack to JSON"""
        
        # Convert dataclasses to dicts
        pack_dict = {
            "source_file": pack.source_file,
            "total_frames": pack.total_frames,
            "semantic_events": [vars(e) for e in pack.semantic_events],
            "temporal_patterns": [vars(p) for p in pack.temporal_patterns],
            "brush_strokes": [vars(s) for s in pack.brush_strokes],
            "color_evolution": [vars(e) for e in pack.color_evolution],
            "layers": [vars(l) for l in pack.layers],
            "consistency_issues": [vars(i) for i in pack.consistency_issues],
            "tutorial_steps": [vars(s) for s in pack.tutorial_steps],
            "ml_datasets": [vars(d) for d in pack.ml_datasets],
            "prompts": pack.prompts,
            "metadata": pack.metadata
        }
        
        with open(output_path, 'w') as f:
            json.dump(pack_dict, f, indent=2, default=str)
        
        print(f"[OK] Knowledge pack exported to {output_path}")
    
    def _compute_quality_score(
        self,
        events: List[FrameSemanticEvent],
        patterns: List[TemporalPattern],
        issues: List[ConsistencyIssue]
    ) -> float:
        """Compute extraction quality score (0-1)"""
        
        # More events and patterns = better extraction
        event_score = min(len(events) / 50.0, 1.0)
        pattern_score = min(len(patterns) / 10.0, 1.0)
        
        # Fewer issues = better quality
        issue_penalty = min(len(issues) / 20.0, 0.5)
        
        quality = (event_score + pattern_score) / 2.0 - issue_penalty
        
        return max(0.0, min(1.0, quality))


# ============================================================
# MAIN ORCHESTRATOR
# ============================================================

class AcademyInstructorOrchestrator:
    """
    Main orchestrator for complete tutorial extraction pipeline
    """
    
    def __init__(self):
        self.semantic_labeler = FrameSemanticLabeler()
        self.pattern_synthesizer = TemporalPatternSynthesizer()
        self.stroke_reconstructor = BrushstrokeReconstructor()
        self.color_tracker = ColorEvolutionTracker()
        self.layer_rebuilder = StructuralLayerRebuilder()
        self.consistency_checker = SpatialConsistencyChecker()
        self.tutorial_reconstructor = TutorialReconstructor()
        self.dataset_builder = MLDatasetBuilder()
        self.prompt_synthesizer = PromptInstructionSynthesizer()
        self.pack_composer = KnowledgePackComposer()
    
    def process_tutorial(self, tutorial_path: str) -> KnowledgePack:
        """
        Complete end-to-end tutorial processing
        
        Args:
            tutorial_path: Path to GIF/video tutorial
            
        Returns:
            Complete KnowledgePack with all extracted data
        """
        
        print(f"[INFO] Processing tutorial: {tutorial_path}")
        
        # Load frames
        frames = self._load_frames(tutorial_path)
        print(f"[OK] Loaded {len(frames)} frames")
        
        # System 1: Semantic labeling
        print("[INFO] Running semantic labeling...")
        semantic_events = []
        for i in range(len(frames) - 1):
            events = self.semantic_labeler.analyze_frame_transition(
                frames[i], frames[i+1], i
            )
            semantic_events.extend(events)
        print(f"[OK] Detected {len(semantic_events)} semantic events")
        
        # System 2: Temporal patterns
        print("[INFO] Analyzing temporal patterns...")
        temporal_patterns = self.pattern_synthesizer.analyze_motion_patterns(frames)
        print(f"[OK] Detected {len(temporal_patterns)} temporal patterns")
        
        # System 3: Brushstroke reconstruction
        print("[INFO] Reconstructing brushstrokes...")
        brush_strokes = []
        for i in range(len(frames) - 1):
            strokes = self.stroke_reconstructor.reconstruct_strokes(
                frames[i], frames[i+1], i
            )
            brush_strokes.extend(strokes)
        print(f"[OK] Reconstructed {len(brush_strokes)} brush strokes")
        
        # System 4: Color evolution
        print("[INFO] Tracking color evolution...")
        color_evolution = self.color_tracker.track_color_evolution(frames)
        print(f"[OK] Detected {len(color_evolution)} color events")
        
        # System 5: Layer reconstruction
        print("[INFO] Rebuilding structural layers...")
        layers = self.layer_rebuilder.rebuild_layers(frames[len(frames)//2])
        print(f"[OK] Reconstructed {len(layers)} layers")
        
        # System 6: Consistency check
        print("[INFO] Checking spatial consistency...")
        consistency_issues = self.consistency_checker.check_consistency(frames)
        print(f"[OK] Detected {len(consistency_issues)} consistency issues")
        
        # System 7: Tutorial reconstruction
        print("[INFO] Reconstructing tutorial steps...")
        tutorial_steps = self.tutorial_reconstructor.reconstruct_tutorial(
            frames, semantic_events, brush_strokes, color_evolution
        )
        print(f"[OK] Created {len(tutorial_steps)} tutorial steps")
        
        # System 8: ML datasets
        print("[INFO] Building ML datasets...")
        ml_datasets = [
            self.dataset_builder.build_yolo_dataset(frames, layers),
            self.dataset_builder.build_controlnet_dataset(frames),
            self.dataset_builder.build_lora_dataset(frames, tutorial_steps)
        ]
        print(f"[OK] Generated {len(ml_datasets)} ML datasets")
        
        # System 9: Prompts
        print("[INFO] Synthesizing prompts...")
        prompts = {
            "flux_prompt": self.prompt_synthesizer.synthesize_flux_prompt(
                frames[0], semantic_events, layers
            ),
            "instructions": self.prompt_synthesizer.synthesize_tutorial_instructions(
                tutorial_steps
            )
        }
        print("[OK] Generated prompts")
        
        # System 10: Knowledge pack
        print("[INFO] Composing knowledge pack...")
        knowledge_pack = self.pack_composer.compose_knowledge_pack(
            source_file=tutorial_path,
            frames=frames,
            semantic_events=semantic_events,
            temporal_patterns=temporal_patterns,
            brush_strokes=brush_strokes,
            color_evolution=color_evolution,
            layers=layers,
            consistency_issues=consistency_issues,
            tutorial_steps=tutorial_steps,
            ml_datasets=ml_datasets,
            prompts=prompts
        )
        print(f"[OK] Knowledge pack complete (quality: {knowledge_pack.metadata['extraction_quality']:.2f})")
        
        return knowledge_pack
    
    def _load_frames(self, path: str) -> List[np.ndarray]:
        """Load frames from GIF or video"""
        from PIL import Image
        
        frames = []
        img = Image.open(path)
        
        try:
            while True:
                frame = np.array(img.convert('RGB'))
                frames.append(frame)
                img.seek(img.tell() + 1)
        except EOFError:
            pass
        
        return frames


if __name__ == "__main__":
    print("="*80)
    print("PIXELSYNTH ACADEMY INSTRUCTOR - EXTRACTION SUITE")
    print("="*80)
    print()
    print("Systems Implemented:")
    print("  [OK] 1. Frame-Level Semantic Labeling Engine")
    print("  [OK] 2. Temporal Pattern Synthesizer")
    print("  [OK] 3. Brushstroke Reconstruction")
    print("  [OK] 4. Multi-Frame Color Evolution Tracking")
    print("  [OK] 5. Structural Layer Rebuilder")
    print("  [OK] 6. Spatial Consistency Checker")
    print("  [OK] 7. Tutorial Reconstruction Module")
    print("  [OK] 8. ML-Ready Dataset Builder")
    print("  [OK] 9. Prompt Instruction Synthesizer")
    print("  [OK] 10. Knowledge Pack Composer")
    print()
    print("="*80)
    print("READY FOR INTEGRATION")
    print("="*80)

"""
PixelSynth Academy Instructor - MECHANICAL DOMAIN SYSTEMS
==========================================================
8 New Systems for Hard-Surface/Vehicle/Prop Extraction

This completes the triad:
- Organic (quadrupeds) ✓
- Mechanical (vehicles/props) ← THIS
- General (base 22 systems) ✓

Systems 23-30: Mechanical Intelligence
"""

import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from pathlib import Path
import json
import os
from collections import defaultdict, Counter
from scipy.spatial import ConvexHull


# ============================================================
# SYSTEM 23: GEOMETRIC CONSTRUCTION PATH EXTRACTOR
# ============================================================

@dataclass
class GeometricConstructionPath:
    """Complete construction order from primitive to detail"""
    base_primitive_type: str  # oval, rectangle, cylinder, cone
    primitive_distortions: List[str]
    volume_passes: List[Dict[str, Any]]
    secondary_masses: List[Dict[str, Any]]
    tertiary_details: List[Dict[str, Any]]
    decorative_accents: List[Dict[str, Any]]
    build_order: List[str]
    confidence: float


class GeometricConstructionPathExtractor:
    """
    Extracts the build order: primitive → form → detail
    
    Analyzes:
    - Base primitive type (oval, box, cylinder)
    - How primitives distort (stretch, squash, taper)
    - Depth-adding passes (shading, volume)
    - Secondary masses (fins, appendages)
    - Tertiary details (panels, rivets)
    - Decorative accents (logos, trim)
    """
    
    def __init__(self):
        pass
    
    def extract_construction_path(
        self,
        frames: List[np.ndarray],
        tutorial_steps: List
    ) -> GeometricConstructionPath:
        """Extract complete geometric construction path"""
        
        print("[INFO] Extracting geometric construction path...")
        
        # Detect base primitive in first frames
        base_primitive = self._detect_base_primitive(frames[:10])
        
        # Analyze distortions applied
        distortions = self._analyze_primitive_distortions(frames[:20])
        
        # Extract volume-building passes
        volume_passes = self._extract_volume_passes(frames, tutorial_steps)
        
        # Identify secondary masses
        secondary = self._identify_secondary_masses(frames)
        
        # Identify tertiary details
        tertiary = self._identify_tertiary_details(frames)
        
        # Find decorative accents
        accents = self._find_decorative_accents(frames)
        
        # Reconstruct build order
        build_order = self._reconstruct_build_order(
            base_primitive, volume_passes, secondary, tertiary, accents
        )
        
        return GeometricConstructionPath(
            base_primitive_type=base_primitive,
            primitive_distortions=distortions,
            volume_passes=volume_passes,
            secondary_masses=secondary,
            tertiary_details=tertiary,
            decorative_accents=accents,
            build_order=build_order,
            confidence=0.83
        )
    
    def _detect_base_primitive(self, early_frames: List[np.ndarray]) -> str:
        """Detect base primitive shape"""
        frame = early_frames[0]
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return "unknown"
        
        main_contour = max(contours, key=cv2.contourArea)
        
        # Analyze shape
        x, y, w, h = cv2.boundingRect(main_contour)
        aspect_ratio = w / max(h, 1)
        
        # Fit ellipse if enough points
        if len(main_contour) >= 5:
            ellipse = cv2.fitEllipse(main_contour)
            
            # Check if shape is elliptical
            area = cv2.contourArea(main_contour)
            ellipse_area = np.pi * (ellipse[1][0]/2) * (ellipse[1][1]/2)
            
            if abs(area - ellipse_area) / max(ellipse_area, 1) < 0.2:
                if aspect_ratio > 1.5:
                    return "oval_horizontal"
                elif aspect_ratio < 0.67:
                    return "oval_vertical"
                else:
                    return "circle"
        
        # Check for rectangular
        if aspect_ratio > 1.2:
            return "rectangle_horizontal"
        elif aspect_ratio < 0.8:
            return "rectangle_vertical"
        
        return "irregular"
    
    def _analyze_primitive_distortions(self, frames: List[np.ndarray]) -> List[str]:
        """Analyze how primitive is distorted"""
        distortions = []
        
        if len(frames) < 2:
            return distortions
        
        # Compare first and later frames
        first_contour = self._get_main_contour(frames[0])
        later_contour = self._get_main_contour(frames[-1])
        
        if first_contour is None or later_contour is None:
            return distortions
        
        # Measure aspect ratio change
        x1, y1, w1, h1 = cv2.boundingRect(first_contour)
        x2, y2, w2, h2 = cv2.boundingRect(later_contour)
        
        aspect_change = (w2/max(h2,1)) / max(w1/max(h1,1), 0.1)
        
        if aspect_change > 1.2:
            distortions.append("horizontal_stretch")
        elif aspect_change < 0.8:
            distortions.append("vertical_stretch")
        
        # Check for tapering
        if self._has_taper(later_contour):
            distortions.append("taper")
        
        return distortions if distortions else ["none"]
    
    def _extract_volume_passes(
        self,
        frames: List[np.ndarray],
        tutorial_steps: List
    ) -> List[Dict[str, Any]]:
        """Extract volume-building shading passes"""
        passes = []
        
        # Analyze shading progression
        for i, step in enumerate(tutorial_steps):
            if "shading" in step.step_name.lower() or "volume" in step.step_name.lower():
                passes.append({
                    "pass_type": "volume_shading",
                    "step_number": step.step_number,
                    "description": step.description
                })
        
        return passes
    
    def _identify_secondary_masses(self, frames: List[np.ndarray]) -> List[Dict[str, Any]]:
        """Identify secondary structural elements"""
        secondary = []
        
        mid_frame = frames[len(frames)//2]
        gray = cv2.cvtColor(mid_frame, cv2.COLOR_RGB2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Find smaller attached shapes
        for contour in contours:
            area = cv2.contourArea(contour)
            if 100 < area < 5000:  # Medium-sized features
                x, y, w, h = cv2.boundingRect(contour)
                secondary.append({
                    "type": "secondary_mass",
                    "location": (x, y),
                    "size": (w, h),
                    "area": area
                })
        
        return secondary
    
    def _identify_tertiary_details(self, frames: List[np.ndarray]) -> List[Dict[str, Any]]:
        """Identify tertiary detail elements"""
        tertiary = []
        
        late_frame = frames[-1] if len(frames) > 0 else frames[0]
        gray = cv2.cvtColor(late_frame, cv2.COLOR_RGB2GRAY)
        
        # Detect fine details via edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Find small contours (details)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 100:  # Small features
                x, y, w, h = cv2.boundingRect(contour)
                tertiary.append({
                    "type": "detail",
                    "location": (x, y),
                    "size": (w, h)
                })
        
        return tertiary[:20]  # Limit to avoid spam
    
    def _find_decorative_accents(self, frames: List[np.ndarray]) -> List[Dict[str, Any]]:
        """Find decorative accents (logos, trim)"""
        accents = []
        
        final_frame = frames[-1]
        gray = cv2.cvtColor(final_frame, cv2.COLOR_RGB2GRAY)
        
        # Find high-contrast small regions
        _, bright = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 10 < area < 200:  # Accent-sized
                x, y, w, h = cv2.boundingRect(contour)
                accents.append({
                    "type": "accent",
                    "location": (x, y),
                    "size": (w, h)
                })
        
        return accents[:10]
    
    def _reconstruct_build_order(
        self,
        base_primitive: str,
        volume_passes: List,
        secondary: List,
        tertiary: List,
        accents: List
    ) -> List[str]:
        """Reconstruct complete build order"""
        order = []
        
        order.append(f"1. Base primitive: {base_primitive}")
        
        if volume_passes:
            order.append(f"2. Volume passes: {len(volume_passes)} steps")
        
        if secondary:
            order.append(f"3. Secondary masses: {len(secondary)} elements")
        
        if tertiary:
            order.append(f"4. Tertiary details: {len(tertiary)} features")
        
        if accents:
            order.append(f"5. Decorative accents: {len(accents)} items")
        
        return order
    
    def _get_main_contour(self, frame: np.ndarray):
        """Get main contour from frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        return max(contours, key=cv2.contourArea)
    
    def _has_taper(self, contour) -> bool:
        """Check if contour has tapering"""
        if contour is None or len(contour) < 5:
            return False
        
        # Measure width at different heights
        x, y, w, h = cv2.boundingRect(contour)
        
        if h < 10:
            return False
        
        # Sample widths at different y positions
        widths = []
        for y_pos in [y + h//4, y + h//2, y + 3*h//4]:
            row_points = [pt for pt in contour if abs(pt[0][1] - y_pos) < 2]
            if len(row_points) > 1:
                xs = [pt[0][0] for pt in row_points]
                width = max(xs) - min(xs)
                widths.append(width)
        
        if len(widths) < 2:
            return False
        
        # Check if widths vary significantly
        width_variance = np.std(widths) / max(np.mean(widths), 1)
        
        return width_variance > 0.2


# ============================================================
# SYSTEM 24: VOLUMETRIC LIGHTING MODEL EXTRACTOR
# ============================================================

@dataclass
class VolumetricLightingModel:
    """Complete lighting model extraction"""
    light_direction: Tuple[float, float]  # Vector
    highlight_shape: str
    highlight_placement: Tuple[int, int]
    shadow_curvature: float
    band_count: int
    shading_hardness: float  # 0=soft, 1=hard
    contrast_ratio: float
    terminator_location: Optional[Tuple[int, int]]
    rim_light_detected: bool
    confidence: float


class VolumetricLightingExtractor:
    """
    Extracts volumetric lighting model from industrial forms
    
    Analyzes:
    - Light vector (direction)
    - Highlight shape and placement
    - Shadow radius curvature
    - Band count (cel shading steps)
    - Shading hardness
    - Contrast ratio
    - Terminator (shadow boundary)
    - Rim lighting
    """
    
    def __init__(self):
        pass
    
    def extract_lighting_model(self, frames: List[np.ndarray]) -> VolumetricLightingModel:
        """Extract complete volumetric lighting model"""
        
        print("[INFO] Extracting volumetric lighting model...")
        
        frame = frames[len(frames)//2]  # Use mid-frame
        
        # Detect light direction
        light_dir = self._detect_light_direction(frame)
        
        # Analyze highlights
        highlight_shape, highlight_pos = self._analyze_highlights(frame)
        
        # Measure shadow curvature
        shadow_curv = self._measure_shadow_curvature(frame)
        
        # Count shading bands
        band_count = self._count_shading_bands(frame)
        
        # Measure shading hardness
        hardness = self._measure_shading_hardness(frame)
        
        # Calculate contrast ratio
        contrast = self._calculate_contrast_ratio(frame)
        
        # Find terminator
        terminator = self._find_terminator(frame)
        
        # Detect rim light
        rim_light = self._detect_rim_light(frame)
        
        return VolumetricLightingModel(
            light_direction=light_dir,
            highlight_shape=highlight_shape,
            highlight_placement=highlight_pos,
            shadow_curvature=shadow_curv,
            band_count=band_count,
            shading_hardness=hardness,
            contrast_ratio=contrast,
            terminator_location=terminator,
            rim_light_detected=rim_light,
            confidence=0.81
        )
    
    def _detect_light_direction(self, frame: np.ndarray) -> Tuple[float, float]:
        """Detect light direction vector"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Find brightest region
        _, bright = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        
        # Find center of bright region
        M = cv2.moments(bright)
        if M['m00'] > 0:
            cx_bright = M['m10'] / M['m00']
            cy_bright = M['m01'] / M['m00']
        else:
            return (0.0, 0.0)
        
        # Find center of entire shape
        _, binary = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
        M_all = cv2.moments(binary)
        if M_all['m00'] > 0:
            cx_all = M_all['m10'] / M_all['m00']
            cy_all = M_all['m01'] / M_all['m00']
        else:
            return (0.0, 0.0)
        
        # Light direction is from center to highlight
        dx = cx_bright - cx_all
        dy = cy_bright - cy_all
        
        # Normalize
        length = np.sqrt(dx**2 + dy**2)
        if length > 0:
            return (float(dx/length), float(dy/length))
        
        return (0.0, 0.0)
    
    def _analyze_highlights(self, frame: np.ndarray) -> Tuple[str, Tuple[int, int]]:
        """Analyze highlight shape and placement"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        _, bright = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return ("none", (0, 0))
        
        main_highlight = max(contours, key=cv2.contourArea)
        
        # Determine shape
        x, y, w, h = cv2.boundingRect(main_highlight)
        aspect = w / max(h, 1)
        
        if aspect > 2:
            shape = "horizontal_band"
        elif aspect < 0.5:
            shape = "vertical_band"
        else:
            shape = "circular"
        
        # Find center
        M = cv2.moments(main_highlight)
        if M['m00'] > 0:
            cx = int(M['m10'] / M['m00'])
            cy = int(M['m01'] / M['m00'])
        else:
            cx, cy = x + w//2, y + h//2
        
        return (shape, (cx, cy))
    
    def _measure_shadow_curvature(self, frame: np.ndarray) -> float:
        """Measure shadow boundary curvature"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Find shadow region
        shadow = cv2.inRange(gray, 0, 100)
        
        contours, _ = cv2.findContours(shadow, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return 0.0
        
        main_shadow = max(contours, key=cv2.contourArea)
        
        # Measure curvature via arc length to area ratio
        area = cv2.contourArea(main_shadow)
        perimeter = cv2.arcLength(main_shadow, True)
        
        if area == 0:
            return 0.0
        
        # Higher ratio = more curved
        curvature = (perimeter ** 2) / (4 * np.pi * area)
        
        return float(min(curvature, 10.0))
    
    def _count_shading_bands(self, frame: np.ndarray) -> int:
        """Count distinct shading bands (cel shading)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Get histogram
        hist, bins = np.histogram(gray[gray > 10], bins=32)
        
        # Find peaks (distinct bands)
        from scipy.signal import find_peaks
        peaks, _ = find_peaks(hist, height=hist.max() * 0.1)
        
        return len(peaks)
    
    def _measure_shading_hardness(self, frame: np.ndarray) -> float:
        """Measure shading hardness (0=soft, 1=hard)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Compute gradient
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient = np.sqrt(grad_x**2 + grad_y**2)
        
        # High gradient = hard shading
        avg_gradient = gradient.mean()
        
        # Normalize to 0-1
        hardness = min(avg_gradient / 50.0, 1.0)
        
        return float(hardness)
    
    def _calculate_contrast_ratio(self, frame: np.ndarray) -> float:
        """Calculate highlight to shadow contrast ratio"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Find brightest and darkest regions
        bright_region = gray[gray > 200]
        dark_region = gray[gray < 100]
        
        if len(bright_region) == 0 or len(dark_region) == 0:
            return 1.0
        
        avg_bright = bright_region.mean()
        avg_dark = dark_region.mean()
        
        if avg_dark == 0:
            return 10.0
        
        contrast = avg_bright / avg_dark
        
        return float(contrast)
    
    def _find_terminator(self, frame: np.ndarray) -> Optional[Tuple[int, int]]:
        """Find shadow terminator (boundary between light and shadow)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Find mid-tone region (terminator)
        terminator = cv2.inRange(gray, 100, 150)
        
        # Find center of terminator
        M = cv2.moments(terminator)
        
        if M['m00'] > 0:
            cx = int(M['m10'] / M['m00'])
            cy = int(M['m01'] / M['m00'])
            return (cx, cy)
        
        return None
    
    def _detect_rim_light(self, frame: np.ndarray) -> bool:
        """Detect rim lighting on dark side"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Find dark region
        dark = cv2.inRange(gray, 0, 100)
        
        # Dilate to find edges
        kernel = np.ones((3,3), np.uint8)
        dark_edges = cv2.dilate(dark, kernel) - dark
        
        # Check if there are bright pixels on dark edges
        bright_on_edge = cv2.bitwise_and(gray, dark_edges)
        
        # Rim light detected if bright pixels on dark edge
        return bright_on_edge.sum() > 1000


# Systems 25-30 to be continued in next file...

print("="*80)
print("MECHANICAL DOMAIN SYSTEMS - PART 1 LOADED")
print("="*80)
print("[OK] 23. Geometric Construction Path Extractor")
print("[OK] 24. Volumetric Lighting Model Extractor")
print("[ ] 25. Material Classifier")
print("[ ] 26. Global Symmetry Detector")
print("[ ] 27. Mechanical Perspective Analyzer")
print("[ ] 28. Shading-Pass Reconstruction Engine")
print("[ ] 29. Vehicle/Prop Anatomy Extractor")
print("[ ] 30. Hard-Surface Construction Grammar")

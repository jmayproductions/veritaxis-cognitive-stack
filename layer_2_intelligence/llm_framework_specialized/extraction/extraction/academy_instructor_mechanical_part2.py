"""
PixelSynth Academy Instructor - MECHANICAL DOMAIN SYSTEMS (PART 2)
===================================================================
Systems 25-30: Material Classification through Construction Grammar
"""

import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from pathlib import Path
import json
from collections import defaultdict, Counter
from scipy.spatial import ConvexHull
from sklearn.cluster import DBSCAN


# ============================================================
# SYSTEM 25: MATERIAL CLASSIFIER
# ============================================================

@dataclass
class MaterialClassification:
    """Material detection results"""
    materials_detected: List[Dict[str, Any]]
    material_regions: Dict[str, List[Tuple[int, int, int, int]]]
    dominant_material: str
    material_confidence: Dict[str, float]
    texture_analysis: Dict[str, Any]


class MaterialClassifier:
    """
    Classifies material types in pixel art
    
    Materials:
    - Metal (hard contrast, specular highlights)
    - Fabric (soft shading, wrinkles)
    - Wood (textured shading, grain)
    - Glass (transparency, reflections)
    - Paint (flat color, hard edges)
    - Logo/Emblem overlays
    """
    
    def __init__(self):
        self.material_signatures = {
            "metal": {
                "contrast_range": (0.6, 1.0),
                "specular_threshold": 0.7,
                "texture_variance": (0.0, 0.3)
            },
            "fabric": {
                "contrast_range": (0.3, 0.6),
                "specular_threshold": 0.2,
                "texture_variance": (0.4, 0.8)
            },
            "wood": {
                "contrast_range": (0.4, 0.7),
                "specular_threshold": 0.3,
                "texture_variance": (0.5, 1.0)
            },
            "glass": {
                "contrast_range": (0.8, 1.0),
                "specular_threshold": 0.9,
                "texture_variance": (0.0, 0.2)
            },
            "paint": {
                "contrast_range": (0.0, 0.4),
                "specular_threshold": 0.1,
                "texture_variance": (0.0, 0.2)
            }
        }
    
    def classify_materials(self, frames: List[np.ndarray]) -> MaterialClassification:
        """Classify all materials in sprite"""
        
        print("[INFO] Classifying materials...")
        
        frame = frames[len(frames)//2]
        
        # Segment frame into regions
        regions = self._segment_regions(frame)
        
        # Classify each region
        materials_detected = []
        material_regions = defaultdict(list)
        confidences = {}
        
        for region in regions:
            x, y, w, h = region
            roi = frame[y:y+h, x:x+w]
            
            material, confidence = self._classify_region(roi)
            
            materials_detected.append({
                "material": material,
                "confidence": confidence,
                "location": (x, y),
                "size": (w, h)
            })
            
            material_regions[material].append((x, y, w, h))
            
            if material not in confidences:
                confidences[material] = []
            confidences[material].append(confidence)
        
        # Calculate average confidences
        avg_confidences = {
            mat: np.mean(conf_list) 
            for mat, conf_list in confidences.items()
        }
        
        # Find dominant material
        dominant = max(material_regions.items(), key=lambda x: len(x[1]))[0] if material_regions else "unknown"
        
        # Analyze textures
        texture_analysis = self._analyze_textures(frame, material_regions)
        
        return MaterialClassification(
            materials_detected=materials_detected,
            material_regions=dict(material_regions),
            dominant_material=dominant,
            material_confidence=avg_confidences,
            texture_analysis=texture_analysis
        )
    
    def _segment_regions(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Segment frame into material regions"""
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Use edge detection to find regions
        edges = cv2.Canny(gray, 50, 150)
        
        # Dilate to connect regions
        kernel = np.ones((5,5), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        regions = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # Minimum region size
                x, y, w, h = cv2.boundingRect(contour)
                regions.append((x, y, w, h))
        
        return regions
    
    def _classify_region(self, roi: np.ndarray) -> Tuple[str, float]:
        """Classify material type of region"""
        
        # Extract features
        contrast = self._measure_contrast(roi)
        specular = self._measure_specular(roi)
        texture_var = self._measure_texture_variance(roi)
        
        # Match against signatures
        best_match = "unknown"
        best_score = 0.0
        
        for material, sig in self.material_signatures.items():
            score = 0.0
            
            # Check contrast
            if sig["contrast_range"][0] <= contrast <= sig["contrast_range"][1]:
                score += 1.0
            
            # Check specular
            if specular >= sig["specular_threshold"]:
                score += 1.0
            
            # Check texture variance
            if sig["texture_variance"][0] <= texture_var <= sig["texture_variance"][1]:
                score += 1.0
            
            # Normalize score
            score /= 3.0
            
            if score > best_score:
                best_score = score
                best_match = material
        
        return best_match, best_score
    
    def _measure_contrast(self, roi: np.ndarray) -> float:
        """Measure contrast in region"""
        gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
        
        bright = gray[gray > 200]
        dark = gray[gray < 100]
        
        if len(bright) == 0 or len(dark) == 0:
            return 0.0
        
        avg_bright = bright.mean()
        avg_dark = dark.mean()
        
        contrast = (avg_bright - avg_dark) / 255.0
        
        return float(contrast)
    
    def _measure_specular(self, roi: np.ndarray) -> float:
        """Measure specular highlights"""
        gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
        
        # Find very bright pixels
        specular_pixels = gray[gray > 220]
        
        if len(specular_pixels) == 0:
            return 0.0
        
        # Specular ratio
        specular_ratio = len(specular_pixels) / gray.size
        
        return float(specular_ratio)
    
    def _measure_texture_variance(self, roi: np.ndarray) -> float:
        """Measure texture variance (grain)"""
        gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
        
        # Compute local variance
        variance = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Normalize
        normalized_var = min(variance / 1000.0, 1.0)
        
        return float(normalized_var)
    
    def _analyze_textures(
        self,
        frame: np.ndarray,
        material_regions: Dict[str, List]
    ) -> Dict[str, Any]:
        """Analyze texture patterns per material"""
        
        texture_analysis = {}
        
        for material, regions in material_regions.items():
            if not regions:
                continue
            
            # Get first region
            x, y, w, h = regions[0]
            roi = frame[y:y+h, x:x+w]
            
            gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
            
            # FFT for texture frequency
            fft = np.fft.fft2(gray)
            fft_shift = np.fft.fftshift(fft)
            magnitude = np.abs(fft_shift)
            
            # Find dominant frequency
            h_fft, w_fft = magnitude.shape
            center_y, center_x = h_fft // 2, w_fft // 2
            
            # Get radial profile
            y_coords, x_coords = np.ogrid[:h_fft, :w_fft]
            r = np.sqrt((x_coords - center_x)**2 + (y_coords - center_y)**2)
            r = r.astype(int)
            
            radial_profile = np.bincount(r.ravel(), magnitude.ravel()) / np.bincount(r.ravel())
            
            # Find peak frequency
            peak_freq = np.argmax(radial_profile[1:]) + 1  # Skip DC component
            
            texture_analysis[material] = {
                "dominant_frequency": int(peak_freq),
                "texture_strength": float(radial_profile[peak_freq]),
                "grain_size": float(w_fft / peak_freq) if peak_freq > 0 else 0.0
            }
        
        return texture_analysis


# ============================================================
# SYSTEM 26: GLOBAL SYMMETRY DETECTOR
# ============================================================

@dataclass
class SymmetryAnalysis:
    """Symmetry detection results"""
    is_symmetrical: bool
    symmetry_axis: Optional[Tuple[float, float, float, float]]  # x1,y1,x2,y2
    symmetry_score: float
    symmetrical_regions: List[Dict[str, Any]]
    asymmetrical_features: List[Dict[str, Any]]
    bilateral_construction: bool
    symmetry_breaks: List[str]


class GlobalSymmetryDetector:
    """
    Detects bilateral symmetry and construction rules
    
    Analyzes:
    - Symmetrical primitives
    - Mirrored detail passes
    - Axis-of-symmetry location
    - Deviations from symmetry
    - When symmetry is broken (logos, fins, windows)
    """
    
    def __init__(self):
        self.symmetry_threshold = 0.75
    
    def detect_symmetry(self, frames: List[np.ndarray]) -> SymmetryAnalysis:
        """Detect complete symmetry structure"""
        
        print("[INFO] Detecting global symmetry...")
        
        frame = frames[len(frames)//2]
        
        # Find symmetry axis
        axis = self._find_symmetry_axis(frame)
        
        # Calculate symmetry score
        score = self._calculate_symmetry_score(frame, axis)
        
        is_sym = score >= self.symmetry_threshold
        
        # Find symmetrical regions
        sym_regions = self._find_symmetrical_regions(frame, axis) if is_sym else []
        
        # Find asymmetrical features
        asym_features = self._find_asymmetrical_features(frame, axis) if is_sym else []
        
        # Check bilateral construction
        bilateral = self._check_bilateral_construction(frame, axis)
        
        # Find symmetry breaks
        breaks = self._find_symmetry_breaks(frame, axis, sym_regions, asym_features)
        
        return SymmetryAnalysis(
            is_symmetrical=is_sym,
            symmetry_axis=axis if is_sym else None,
            symmetry_score=score,
            symmetrical_regions=sym_regions,
            asymmetrical_features=asym_features,
            bilateral_construction=bilateral,
            symmetry_breaks=breaks
        )
    
    def _find_symmetry_axis(self, frame: np.ndarray) -> Tuple[float, float, float, float]:
        """Find axis of symmetry"""
        h, w = frame.shape[:2]
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Test vertical axis at center
        center_x = w // 2
        
        left_half = gray[:, :center_x]
        right_half = gray[:, center_x:]
        right_half_flipped = np.flip(right_half, axis=1)
        
        # Make same size
        min_width = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, -min_width:]
        right_half_flipped = right_half_flipped[:, :min_width]
        
        # Vertical axis at center
        return (float(center_x), 0.0, float(center_x), float(h))
    
    def _calculate_symmetry_score(
        self,
        frame: np.ndarray,
        axis: Tuple[float, float, float, float]
    ) -> float:
        """Calculate symmetry score (0-1)"""
        
        if axis is None:
            return 0.0
        
        x1, y1, x2, y2 = axis
        center_x = int(x1)
        
        h, w = frame.shape[:2]
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Split along axis
        left_half = gray[:, :center_x]
        right_half = gray[:, center_x:]
        right_half_flipped = np.flip(right_half, axis=1)
        
        # Make same size
        min_width = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, -min_width:]
        right_half_flipped = right_half_flipped[:, :min_width]
        
        # Calculate difference
        diff = np.abs(left_half.astype(float) - right_half_flipped.astype(float))
        
        # Normalize
        max_diff = 255.0
        avg_diff = diff.mean()
        
        score = 1.0 - (avg_diff / max_diff)
        
        return float(max(score, 0.0))
    
    def _find_symmetrical_regions(
        self,
        frame: np.ndarray,
        axis: Tuple[float, float, float, float]
    ) -> List[Dict[str, Any]]:
        """Find regions that are symmetrical"""
        
        regions = []
        
        x1, y1, x2, y2 = axis
        center_x = int(x1)
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        _, binary = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Check if region spans axis
            if x < center_x < x + w:
                regions.append({
                    "type": "symmetrical",
                    "location": (x, y),
                    "size": (w, h)
                })
        
        return regions
    
    def _find_asymmetrical_features(
        self,
        frame: np.ndarray,
        axis: Tuple[float, float, float, float]
    ) -> List[Dict[str, Any]]:
        """Find features that break symmetry"""
        
        features = []
        
        x1, y1, x2, y2 = axis
        center_x = int(x1)
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        # Find bright features (logos, accents)
        _, bright = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Check if feature is off-center
            feature_center_x = x + w//2
            
            if abs(feature_center_x - center_x) > w:
                features.append({
                    "type": "asymmetrical_feature",
                    "location": (x, y),
                    "size": (w, h),
                    "offset_from_axis": abs(feature_center_x - center_x)
                })
        
        return features
    
    def _check_bilateral_construction(
        self,
        frame: np.ndarray,
        axis: Tuple[float, float, float, float]
    ) -> bool:
        """Check if object was built bilaterally"""
        
        # If symmetry score is high, likely bilateral construction
        score = self._calculate_symmetry_score(frame, axis)
        
        return score >= 0.7
    
    def _find_symmetry_breaks(
        self,
        frame: np.ndarray,
        axis: Tuple[float, float, float, float],
        sym_regions: List,
        asym_features: List
    ) -> List[str]:
        """Find where and why symmetry is broken"""
        
        breaks = []
        
        if len(asym_features) > 0:
            breaks.append(f"Asymmetrical features: {len(asym_features)} detected")
        
        # Check for detail asymmetry
        x1, y1, x2, y2 = axis
        center_x = int(x1)
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        left_edges = edges[:, :center_x].sum()
        right_edges = edges[:, center_x:].sum()
        
        if abs(left_edges - right_edges) / max(left_edges, right_edges, 1) > 0.3:
            breaks.append("Detail density asymmetry")
        
        return breaks if breaks else ["None - perfect symmetry"]


# ============================================================
# SYSTEM 27: MECHANICAL PERSPECTIVE ANALYZER
# ============================================================

@dataclass
class PerspectiveAnalysis:
    """Perspective model extraction"""
    projection_type: str  # oblique, orthographic, perspective
    viewing_angle: float  # degrees
    perspective_strength: float  # 0=none, 1=strong
    vanishing_points: List[Tuple[float, float]]
    distortion_map: Dict[str, Any]
    clarity_overrides: List[str]  # Where perspective is ignored


class MechanicalPerspectiveAnalyzer:
    """
    Analyzes perspective and camera model for mechanical objects
    
    Extracts:
    - Projection type (oblique, orthographic, perspective)
    - Viewing angle
    - Perspective distortion amount
    - Where perspective is ignored for pixel clarity
    - Horizontal shift patterns
    """
    
    def __init__(self):
        pass
    
    def analyze_perspective(self, frames: List[np.ndarray]) -> PerspectiveAnalysis:
        """Analyze complete perspective model"""
        
        print("[INFO] Analyzing mechanical perspective...")
        
        frame = frames[len(frames)//2]
        
        # Detect projection type
        proj_type = self._detect_projection_type(frame)
        
        # Calculate viewing angle
        angle = self._calculate_viewing_angle(frame)
        
        # Measure perspective strength
        strength = self._measure_perspective_strength(frame)
        
        # Find vanishing points
        vp = self._find_vanishing_points(frame)
        
        # Build distortion map
        distortion = self._build_distortion_map(frame, proj_type)
        
        # Find clarity overrides
        overrides = self._find_clarity_overrides(frame)
        
        return PerspectiveAnalysis(
            projection_type=proj_type,
            viewing_angle=angle,
            perspective_strength=strength,
            vanishing_points=vp,
            distortion_map=distortion,
            clarity_overrides=overrides
        )
    
    def _detect_projection_type(self, frame: np.ndarray) -> str:
        """Detect projection type"""
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Detect lines
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 50, minLineLength=20, maxLineGap=10)
        
        if lines is None:
            return "unknown"
        
        # Analyze line angles
        angles = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi
            angles.append(angle)
        
        # Check for dominant angles
        angles = np.array(angles)
        
        # Oblique: mix of horizontal and 30-45 degree lines
        oblique_count = np.sum((np.abs(angles) > 20) & (np.abs(angles) < 60))
        horizontal_count = np.sum(np.abs(angles) < 10)
        
        if oblique_count > len(angles) * 0.3:
            return "oblique"
        elif horizontal_count > len(angles) * 0.5:
            return "orthographic"
        else:
            return "perspective"
    
    def _calculate_viewing_angle(self, frame: np.ndarray) -> float:
        """Calculate viewing angle in degrees"""
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 50, minLineLength=20, maxLineGap=10)
        
        if lines is None:
            return 0.0
        
        # Find dominant angle
        angles = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi
            angles.append(abs(angle))
        
        # Return median angle
        return float(np.median(angles))
    
    def _measure_perspective_strength(self, frame: np.ndarray) -> float:
        """Measure how much perspective distortion is present"""
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        h, w = gray.shape
        
        # Compare top and bottom widths
        top_third = gray[:h//3, :]
        bottom_third = gray[2*h//3:, :]
        
        top_width = np.sum(top_third > 50)
        bottom_width = np.sum(bottom_third > 50)
        
        if max(top_width, bottom_width) == 0:
            return 0.0
        
        # Perspective strength = ratio difference
        ratio = abs(top_width - bottom_width) / max(top_width, bottom_width)
        
        return float(min(ratio, 1.0))
    
    def _find_vanishing_points(self, frame: np.ndarray) -> List[Tuple[float, float]]:
        """Find vanishing points (if any)"""
        
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 50, minLineLength=30, maxLineGap=10)
        
        if lines is None or len(lines) < 2:
            return []
        
        # Find intersection of non-parallel lines
        vanishing_points = []
        
        for i in range(min(len(lines), 10)):
            for j in range(i+1, min(len(lines), 10)):
                x1, y1, x2, y2 = lines[i][0]
                x3, y3, x4, y4 = lines[j][0]
                
                # Calculate intersection
                denom = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
                
                if abs(denom) < 0.01:
                    continue
                
                px = ((x1*y2-y1*x2)*(x3-x4) - (x1-x2)*(x3*y4-y3*x4)) / denom
                py = ((x1*y2-y1*x2)*(y3-y4) - (y1-y2)*(x3*y4-y3*x4)) / denom
                
                vanishing_points.append((float(px), float(py)))
        
        return vanishing_points[:3]  # Return top 3
    
    def _build_distortion_map(self, frame: np.ndarray, proj_type: str) -> Dict[str, Any]:
        """Build perspective distortion map"""
        
        h, w = frame.shape[:2]
        
        return {
            "projection": proj_type,
            "frame_size": (w, h),
            "distortion_type": "linear" if proj_type == "oblique" else "none"
        }
    
    def _find_clarity_overrides(self, frame: np.ndarray) -> List[str]:
        """Find where perspective is ignored for clarity"""
        
        overrides = []
        
        # In pixel art, small details often ignore perspective
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        small_details = [c for c in contours if cv2.contourArea(c) < 100]
        
        if len(small_details) > 5:
            overrides.append("Small details rendered orthographically")
        
        return overrides if overrides else ["None"]


# Systems 28-30 continued in part 3...

print("="*80)
print("MECHANICAL DOMAIN SYSTEMS - PART 2 LOADED")
print("="*80)
print("[OK] 25. Material Classifier")
print("[OK] 26. Global Symmetry Detector")
print("[OK] 27. Mechanical Perspective Analyzer")
print("[ ] 28. Shading-Pass Reconstruction Engine")
print("[ ] 29. Vehicle/Prop Anatomy Extractor")
print("[ ] 30. Hard-Surface Construction Grammar")

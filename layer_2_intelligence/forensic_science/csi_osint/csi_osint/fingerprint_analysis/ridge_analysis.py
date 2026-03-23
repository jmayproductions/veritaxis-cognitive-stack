"""
Ridge Analysis Module

Advanced ridge pattern analysis for fingerprint identification.
Provides comprehensive ridge flow analysis, minutiae extraction,
pattern classification, and quality assessment capabilities.

Based on ACE-V methodology and scientific fingerprint analysis standards.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set, Tuple, Union
from enum import Enum, auto
from datetime import datetime
import json
import uuid
import math
import numpy as np
from collections import defaultdict


class RidgeType(Enum):
    """Types of ridge formations"""
    CONTINUOUS = "continuous"
    BIFURCATING = "bifurcating"
    ENDING = "ending"
    LAKE = "lake"
    INDEPENDENT = "independent"
    DOT = "dot"
    SPUR = "spur"
    BRIDGE = "bridge"


class PatternType(Enum):
    """Fingerprint pattern classifications"""
    ARCH = "arch"
    TENTED_ARCH = "tented_arch"
    RIGHT_LOOP = "right_loop"
    LEFT_LOOP = "left_loop"
    WHORL = "whorl"
    CENTRAL_POCKET_LOOP = "central_pocket_loop"
    DOUBLE_LOOP = "double_loop"
    ACCIDENTAL = "accidental"


class MinutiaeType(Enum):
    """Types of minutiae points"""
    RIDGE_ENDING = "ridge_ending"
    BIFURCATION = "bifurcation"
    LAKE = "lake"
    INDEPENDENT_RIDGE = "independent_ridge"
    DOT = "dot"
    SPUR = "spur"
    CROSSOVER = "crossover"
    BRIDGE = "bridge"
    DELTA = "delta"
    CORE = "core"


class RidgeFlow(Enum):
    """Ridge flow directions"""
    UPWARD = "upward"
    DOWNWARD = "downward"
    LEFT = "left"
    RIGHT = "right"
    RADIAL = "radial"
    ULNAR = "ulnar"
    CIRCULAR = "circular"
    PARALLEL = "parallel"


class PatternClass(Enum):
    """Pattern classification levels"""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    SUBSECONDARY = "subsecondary"
    FINAL = "final"
    KEY = "key"


class QualityLevel(Enum):
    """Fingerprint quality levels"""
    EXCELLENT = "excellent"
    VERY_GOOD = "very_good"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    UNUSABLE = "unusable"


class AnalysisMethod(Enum):
    """Analysis methodologies"""
    ACE_V = "ace_v"  # Analysis, Comparison, Evaluation, Verification
    AUTOMATED = "automated"
    MANUAL = "manual"
    HYBRID = "hybrid"
    AI_ASSISTED = "ai_assisted"


class ComparisonResult(Enum):
    """Comparison result types"""
    IDENTIFICATION = "identification"
    EXCLUSION = "exclusion"
    INCONCLUSIVE = "inconclusive"
    INSUFFICIENT = "insufficient"


@dataclass
class Minutiae:
    """Individual minutiae point"""
    minutiae_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: MinutiaeType = MinutiaeType.RIDGE_ENDING
    x_coordinate: float = 0.0
    y_coordinate: float = 0.0
    angle: float = 0.0  # Direction in degrees
    quality: float = 0.0  # Quality score 0-1
    ridge_count_neighbors: Dict[str, int] = field(default_factory=dict)
    classification_confidence: float = 0.0
    detection_method: str = "manual"
    verified: bool = False
    
    def calculate_distance_to(self, other_minutiae: 'Minutiae') -> float:
        """Calculate Euclidean distance to another minutiae"""
        dx = self.x_coordinate - other_minutiae.x_coordinate
        dy = self.y_coordinate - other_minutiae.y_coordinate
        return math.sqrt(dx*dx + dy*dy)
    
    def calculate_angle_difference(self, other_minutiae: 'Minutiae') -> float:
        """Calculate angle difference with another minutiae"""
        angle_diff = abs(self.angle - other_minutiae.angle)
        # Normalize to 0-180 degrees
        if angle_diff > 180:
            angle_diff = 360 - angle_diff
        return angle_diff
    
    def is_compatible_with(self, other_minutiae: 'Minutiae', 
                          distance_tolerance: float = 10.0,
                          angle_tolerance: float = 15.0) -> bool:
        """Check if minutiae is compatible for matching"""
        if self.type != other_minutiae.type:
            return False
        
        distance = self.calculate_distance_to(other_minutiae)
        angle_diff = self.calculate_angle_difference(other_minutiae)
        
        return (distance <= distance_tolerance and 
                angle_diff <= angle_tolerance)


@dataclass
class RidgePattern:
    """Ridge pattern structure and characteristics"""
    pattern_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pattern_type: PatternType = PatternType.ARCH
    pattern_class: PatternClass = PatternClass.PRIMARY
    ridge_flow: RidgeFlow = RidgeFlow.PARALLEL
    ridge_count: int = 0
    ridge_density: float = 0.0
    pattern_area: float = 0.0
    singular_points: List[Dict[str, Any]] = field(default_factory=list)
    ridge_characteristics: Dict[str, Any] = field(default_factory=dict)
    pattern_clarity: float = 0.0
    distortion_present: bool = False
    
    def analyze_ridge_flow(self, ridge_data: List[Dict[str, Any]]) -> RidgeFlow:
        """Analyze ridge flow direction from ridge data"""
        if not ridge_data:
            return RidgeFlow.PARALLEL
        
        # Analyze dominant flow direction
        flow_vectors = []
        for ridge in ridge_data:
            if "flow_vector" in ridge:
                flow_vectors.append(ridge["flow_vector"])
        
        if not flow_vectors:
            return RidgeFlow.PARALLEL
        
        # Determine dominant flow pattern
        avg_direction = self.calculate_average_direction(flow_vectors)
        
        if abs(avg_direction) < 30:
            return RidgeFlow.UPWARD
        elif abs(avg_direction - 90) < 30:
            return RidgeFlow.RIGHT
        elif abs(avg_direction - 180) < 30:
            return RidgeFlow.DOWNWARD
        elif abs(avg_direction - 270) < 30:
            return RidgeFlow.LEFT
        else:
            return RidgeFlow.PARALLEL
    
    def calculate_average_direction(self, vectors: List[Tuple[float, float]]) -> float:
        """Calculate average direction from flow vectors"""
        if not vectors:
            return 0.0
        
        sum_x = sum(v[0] for v in vectors)
        sum_y = sum(v[1] for v in vectors)
        
        avg_angle = math.atan2(sum_y, sum_x) * 180 / math.pi
        return avg_angle if avg_angle >= 0 else avg_angle + 360
    
    def detect_singular_points(self, ridge_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect cores and deltas in ridge pattern"""
        singular_points = []
        
        # Analyze ridge flow for convergence/divergence patterns
        for i, ridge in enumerate(ridge_data):
            convergence_score = self.calculate_convergence_score(ridge, ridge_data)
            
            if convergence_score > 0.8:
                # Potential core point
                singular_points.append({
                    "type": "core",
                    "location": ridge.get("center_point", (0, 0)),
                    "confidence": convergence_score,
                    "surrounding_ridges": self.get_surrounding_ridges(ridge, ridge_data)
                })
            elif convergence_score < -0.8:
                # Potential delta point
                singular_points.append({
                    "type": "delta",
                    "location": ridge.get("center_point", (0, 0)),
                    "confidence": abs(convergence_score),
                    "triradius_ridges": self.get_triradius_ridges(ridge, ridge_data)
                })
        
        self.singular_points = singular_points
        return singular_points
    
    def calculate_convergence_score(self, target_ridge: Dict[str, Any], 
                                  all_ridges: List[Dict[str, Any]]) -> float:
        """Calculate ridge convergence score at a point"""
        # This would implement ridge flow analysis
        # Placeholder implementation
        return 0.5
    
    def get_surrounding_ridges(self, center_ridge: Dict[str, Any], 
                             all_ridges: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Get ridges surrounding a core point"""
        return []  # Placeholder
    
    def get_triradius_ridges(self, center_ridge: Dict[str, Any], 
                           all_ridges: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Get the three ridges forming a delta point"""
        return []  # Placeholder


@dataclass
class FingerprintCore:
    """Core information about a fingerprint"""
    fingerprint_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    subject_id: str = ""
    finger_position: str = ""  # e.g., "right_thumb", "left_index"
    capture_method: str = ""
    capture_date: datetime = field(default_factory=datetime.now)
    image_resolution: Tuple[int, int] = (500, 500)  # DPI
    image_quality: QualityLevel = QualityLevel.GOOD
    minutiae_points: List[Minutiae] = field(default_factory=list)
    ridge_pattern: Optional[RidgePattern] = None
    enhancement_applied: bool = False
    analysis_metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_minutiae(self, minutiae: Minutiae) -> None:
        """Add minutiae point to fingerprint"""
        self.minutiae_points.append(minutiae)
    
    def get_minutiae_by_type(self, minutiae_type: MinutiaeType) -> List[Minutiae]:
        """Get all minutiae of specified type"""
        return [m for m in self.minutiae_points if m.type == minutiae_type]
    
    def calculate_minutiae_density(self) -> float:
        """Calculate minutiae density per unit area"""
        if not self.ridge_pattern or self.ridge_pattern.pattern_area == 0:
            return 0.0
        
        return len(self.minutiae_points) / self.ridge_pattern.pattern_area
    
    def get_quality_metrics(self) -> Dict[str, float]:
        """Calculate various quality metrics"""
        metrics = {
            "minutiae_count": len(self.minutiae_points),
            "minutiae_density": self.calculate_minutiae_density(),
            "average_minutiae_quality": self.calculate_average_minutiae_quality(),
            "pattern_clarity": self.ridge_pattern.pattern_clarity if self.ridge_pattern else 0.0,
            "overall_quality": self.calculate_overall_quality()
        }
        
        return metrics
    
    def calculate_average_minutiae_quality(self) -> float:
        """Calculate average quality of minutiae points"""
        if not self.minutiae_points:
            return 0.0
        
        total_quality = sum(m.quality for m in self.minutiae_points)
        return total_quality / len(self.minutiae_points)
    
    def calculate_overall_quality(self) -> float:
        """Calculate overall fingerprint quality score"""
        factors = {
            "image_quality": self.get_image_quality_score(),
            "minutiae_quality": self.calculate_average_minutiae_quality(),
            "minutiae_count": min(len(self.minutiae_points) / 20.0, 1.0),  # Normalize to 20 minutiae
            "pattern_clarity": self.ridge_pattern.pattern_clarity if self.ridge_pattern else 0.5
        }
        
        weights = {"image_quality": 0.3, "minutiae_quality": 0.3, "minutiae_count": 0.2, "pattern_clarity": 0.2}
        
        return sum(factors[key] * weights[key] for key in factors)
    
    def get_image_quality_score(self) -> float:
        """Convert quality level to numeric score"""
        quality_scores = {
            QualityLevel.EXCELLENT: 1.0,
            QualityLevel.VERY_GOOD: 0.9,
            QualityLevel.GOOD: 0.8,
            QualityLevel.FAIR: 0.6,
            QualityLevel.POOR: 0.4,
            QualityLevel.UNUSABLE: 0.0
        }
        
        return quality_scores.get(self.image_quality, 0.5)


@dataclass
class RidgeAnalyzer:
    """Advanced ridge analysis engine"""
    analyzer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analysis_method: AnalysisMethod = AnalysisMethod.HYBRID
    quality_threshold: float = 0.6
    minutiae_extraction_params: Dict[str, Any] = field(default_factory=dict)
    pattern_classification_model: Optional[str] = None
    analysis_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def analyze_fingerprint(self, image_data: Any, metadata: Dict[str, Any] = None) -> FingerprintCore:
        """Comprehensive fingerprint analysis"""
        fingerprint = FingerprintCore()
        
        if metadata:
            fingerprint.case_number = metadata.get("case_number", "")
            fingerprint.subject_id = metadata.get("subject_id", "")
            fingerprint.finger_position = metadata.get("finger_position", "")
        
        # Step 1: Image quality assessment
        fingerprint.image_quality = self.assess_image_quality(image_data)
        
        # Step 2: Ridge pattern analysis
        fingerprint.ridge_pattern = self.analyze_ridge_pattern(image_data)
        
        # Step 3: Minutiae extraction
        fingerprint.minutiae_points = self.extract_minutiae(image_data)
        
        # Step 4: Pattern classification
        if fingerprint.ridge_pattern:
            fingerprint.ridge_pattern.pattern_type = self.classify_pattern(fingerprint.ridge_pattern)
        
        # Step 5: Quality verification
        overall_quality = fingerprint.calculate_overall_quality()
        
        # Record analysis
        self.analysis_history.append({
            "timestamp": datetime.now().isoformat(),
            "fingerprint_id": fingerprint.fingerprint_id,
            "method": self.analysis_method.value,
            "quality_score": overall_quality,
            "minutiae_count": len(fingerprint.minutiae_points)
        })
        
        return fingerprint
    
    def assess_image_quality(self, image_data: Any) -> QualityLevel:
        """Assess fingerprint image quality"""
        # This would implement image quality algorithms
        # Placeholder implementation
        
        quality_factors = {
            "contrast": self.assess_contrast(image_data),
            "clarity": self.assess_clarity(image_data),
            "noise_level": self.assess_noise_level(image_data),
            "completeness": self.assess_completeness(image_data)
        }
        
        overall_score = sum(quality_factors.values()) / len(quality_factors)
        
        if overall_score >= 0.9:
            return QualityLevel.EXCELLENT
        elif overall_score >= 0.8:
            return QualityLevel.VERY_GOOD
        elif overall_score >= 0.7:
            return QualityLevel.GOOD
        elif overall_score >= 0.5:
            return QualityLevel.FAIR
        elif overall_score >= 0.3:
            return QualityLevel.POOR
        else:
            return QualityLevel.UNUSABLE
    
    def analyze_ridge_pattern(self, image_data: Any) -> RidgePattern:
        """Analyze ridge patterns in fingerprint"""
        pattern = RidgePattern()
        
        # Extract ridge information
        ridge_data = self.extract_ridge_data(image_data)
        
        # Analyze ridge flow
        pattern.ridge_flow = pattern.analyze_ridge_flow(ridge_data)
        
        # Count ridges
        pattern.ridge_count = len(ridge_data)
        
        # Calculate ridge density
        pattern.ridge_density = self.calculate_ridge_density(ridge_data, image_data)
        
        # Detect singular points
        pattern.detect_singular_points(ridge_data)
        
        # Assess pattern clarity
        pattern.pattern_clarity = self.assess_pattern_clarity(ridge_data)
        
        return pattern
    
    def extract_minutiae(self, image_data: Any) -> List[Minutiae]:
        """Extract minutiae points from fingerprint"""
        minutiae_points = []
        
        # This would implement minutiae detection algorithms
        # Placeholder implementation
        
        potential_minutiae = self.detect_potential_minutiae(image_data)
        
        for candidate in potential_minutiae:
            if self.validate_minutiae(candidate):
                minutiae = Minutiae(
                    type=self.classify_minutiae_type(candidate),
                    x_coordinate=candidate.get("x", 0),
                    y_coordinate=candidate.get("y", 0),
                    angle=candidate.get("angle", 0),
                    quality=candidate.get("quality", 0.5),
                    detection_method="automated"
                )
                minutiae_points.append(minutiae)
        
        return minutiae_points
    
    def classify_pattern(self, ridge_pattern: RidgePattern) -> PatternType:
        """Classify fingerprint pattern type"""
        # Analyze singular points and ridge flow
        cores = [sp for sp in ridge_pattern.singular_points if sp["type"] == "core"]
        deltas = [sp for sp in ridge_pattern.singular_points if sp["type"] == "delta"]
        
        core_count = len(cores)
        delta_count = len(deltas)
        
        # Basic pattern classification logic
        if delta_count == 0:
            if core_count == 0:
                return PatternType.ARCH
            else:
                return PatternType.TENTED_ARCH
        elif delta_count == 1:
            if ridge_pattern.ridge_flow in [RidgeFlow.RIGHT, RidgeFlow.RADIAL]:
                return PatternType.RIGHT_LOOP
            else:
                return PatternType.LEFT_LOOP
        elif delta_count == 2:
            if core_count >= 1:
                return PatternType.WHORL
            else:
                return PatternType.CENTRAL_POCKET_LOOP
        else:
            return PatternType.ACCIDENTAL
    
    def assess_contrast(self, image_data: Any) -> float:
        """Assess image contrast"""
        return 0.8  # Placeholder
    
    def assess_clarity(self, image_data: Any) -> float:
        """Assess image clarity"""
        return 0.7  # Placeholder
    
    def assess_noise_level(self, image_data: Any) -> float:
        """Assess noise level (higher is better)"""
        return 0.6  # Placeholder
    
    def assess_completeness(self, image_data: Any) -> float:
        """Assess fingerprint completeness"""
        return 0.9  # Placeholder
    
    def extract_ridge_data(self, image_data: Any) -> List[Dict[str, Any]]:
        """Extract ridge structure data"""
        return []  # Placeholder
    
    def calculate_ridge_density(self, ridge_data: List[Dict[str, Any]], image_data: Any) -> float:
        """Calculate ridge density"""
        return 0.5  # Placeholder
    
    def assess_pattern_clarity(self, ridge_data: List[Dict[str, Any]]) -> float:
        """Assess pattern clarity"""
        return 0.8  # Placeholder
    
    def detect_potential_minutiae(self, image_data: Any) -> List[Dict[str, Any]]:
        """Detect potential minutiae locations"""
        return []  # Placeholder
    
    def validate_minutiae(self, candidate: Dict[str, Any]) -> bool:
        """Validate detected minutiae"""
        return candidate.get("quality", 0) > self.quality_threshold
    
    def classify_minutiae_type(self, candidate: Dict[str, Any]) -> MinutiaeType:
        """Classify type of minutiae"""
        # This would implement minutiae type classification
        return MinutiaeType.RIDGE_ENDING  # Placeholder


@dataclass
class PatternClassifier:
    """Advanced pattern classification system"""
    classifier_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    classification_models: Dict[str, Any] = field(default_factory=dict)
    feature_extractors: List[str] = field(default_factory=list)
    classification_confidence: float = 0.0
    training_data: List[Dict[str, Any]] = field(default_factory=list)
    
    def classify_fingerprint_pattern(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Comprehensive pattern classification"""
        classification_result = {
            "primary_pattern": self.classify_primary_pattern(fingerprint),
            "secondary_features": self.identify_secondary_features(fingerprint),
            "pattern_confidence": self.calculate_classification_confidence(fingerprint),
            "feature_analysis": self.analyze_pattern_features(fingerprint),
            "classification_metadata": {
                "method": "advanced_ml_classification",
                "timestamp": datetime.now().isoformat(),
                "classifier_version": "2.0"
            }
        }
        
        self.classification_confidence = classification_result["pattern_confidence"]
        return classification_result
    
    def classify_primary_pattern(self, fingerprint: FingerprintCore) -> PatternType:
        """Classify primary pattern type"""
        if not fingerprint.ridge_pattern:
            return PatternType.ARCH
        
        # Use advanced classification logic
        return fingerprint.ridge_pattern.pattern_type
    
    def identify_secondary_features(self, fingerprint: FingerprintCore) -> List[str]:
        """Identify secondary pattern features"""
        features = []
        
        if fingerprint.ridge_pattern:
            # Check for various secondary features
            if len(fingerprint.ridge_pattern.singular_points) > 2:
                features.append("multiple_singular_points")
            
            if fingerprint.ridge_pattern.distortion_present:
                features.append("ridge_distortion")
            
            # Check minutiae distribution
            minutiae_density = fingerprint.calculate_minutiae_density()
            if minutiae_density > 0.8:
                features.append("high_minutiae_density")
            elif minutiae_density < 0.3:
                features.append("low_minutiae_density")
        
        return features
    
    def calculate_classification_confidence(self, fingerprint: FingerprintCore) -> float:
        """Calculate confidence in pattern classification"""
        confidence_factors = {
            "image_quality": fingerprint.get_image_quality_score(),
            "pattern_clarity": fingerprint.ridge_pattern.pattern_clarity if fingerprint.ridge_pattern else 0.5,
            "singular_point_clarity": self.assess_singular_point_clarity(fingerprint),
            "ridge_flow_consistency": self.assess_ridge_flow_consistency(fingerprint)
        }
        
        weights = {"image_quality": 0.3, "pattern_clarity": 0.3, "singular_point_clarity": 0.2, "ridge_flow_consistency": 0.2}
        
        return sum(confidence_factors[key] * weights[key] for key in confidence_factors)
    
    def analyze_pattern_features(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze detailed pattern features"""
        features = {
            "ridge_count": fingerprint.ridge_pattern.ridge_count if fingerprint.ridge_pattern else 0,
            "ridge_density": fingerprint.ridge_pattern.ridge_density if fingerprint.ridge_pattern else 0,
            "minutiae_count": len(fingerprint.minutiae_points),
            "singular_points": len(fingerprint.ridge_pattern.singular_points) if fingerprint.ridge_pattern else 0,
            "pattern_area": fingerprint.ridge_pattern.pattern_area if fingerprint.ridge_pattern else 0,
            "dominant_flow": fingerprint.ridge_pattern.ridge_flow.value if fingerprint.ridge_pattern else "unknown"
        }
        
        return features
    
    def assess_singular_point_clarity(self, fingerprint: FingerprintCore) -> float:
        """Assess clarity of singular points"""
        if not fingerprint.ridge_pattern or not fingerprint.ridge_pattern.singular_points:
            return 0.5
        
        total_confidence = sum(sp.get("confidence", 0.5) for sp in fingerprint.ridge_pattern.singular_points)
        return total_confidence / len(fingerprint.ridge_pattern.singular_points)
    
    def assess_ridge_flow_consistency(self, fingerprint: FingerprintCore) -> float:
        """Assess consistency of ridge flow"""
        # This would analyze ridge flow patterns for consistency
        return 0.7  # Placeholder


@dataclass
class QualityAssessment:
    """Comprehensive quality assessment system"""
    assessment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    quality_metrics: Dict[str, float] = field(default_factory=dict)
    assessment_criteria: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    quality_thresholds: Dict[QualityLevel, float] = field(default_factory=dict)
    enhancement_recommendations: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize quality thresholds"""
        self.quality_thresholds = {
            QualityLevel.EXCELLENT: 0.9,
            QualityLevel.VERY_GOOD: 0.8,
            QualityLevel.GOOD: 0.7,
            QualityLevel.FAIR: 0.5,
            QualityLevel.POOR: 0.3,
            QualityLevel.UNUSABLE: 0.0
        }
    
    def assess_fingerprint_quality(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Comprehensive fingerprint quality assessment"""
        assessment_result = {
            "overall_quality": self.calculate_overall_quality(fingerprint),
            "detailed_metrics": self.calculate_detailed_metrics(fingerprint),
            "quality_issues": self.identify_quality_issues(fingerprint),
            "enhancement_recommendations": self.generate_enhancement_recommendations(fingerprint),
            "usability_assessment": self.assess_usability(fingerprint)
        }
        
        return assessment_result
    
    def calculate_overall_quality(self, fingerprint: FingerprintCore) -> QualityLevel:
        """Calculate overall quality level"""
        metrics = fingerprint.get_quality_metrics()
        
        # Weight different quality factors
        weights = {
            "minutiae_count": 0.2,
            "minutiae_density": 0.15,
            "average_minutiae_quality": 0.25,
            "pattern_clarity": 0.25,
            "overall_quality": 0.15
        }
        
        weighted_score = sum(metrics.get(key, 0) * weights[key] for key in weights)
        
        # Map to quality level
        for quality_level in sorted(self.quality_thresholds.keys(), 
                                  key=lambda x: self.quality_thresholds[x], reverse=True):
            if weighted_score >= self.quality_thresholds[quality_level]:
                return quality_level
        
        return QualityLevel.UNUSABLE
    
    def calculate_detailed_metrics(self, fingerprint: FingerprintCore) -> Dict[str, float]:
        """Calculate detailed quality metrics"""
        base_metrics = fingerprint.get_quality_metrics()
        
        additional_metrics = {
            "ridge_continuity": self.assess_ridge_continuity(fingerprint),
            "contrast_quality": self.assess_contrast_quality(fingerprint),
            "noise_level": self.assess_noise_level(fingerprint),
            "distortion_level": self.assess_distortion_level(fingerprint),
            "completeness": self.assess_completeness(fingerprint)
        }
        
        base_metrics.update(additional_metrics)
        self.quality_metrics = base_metrics
        
        return base_metrics
    
    def identify_quality_issues(self, fingerprint: FingerprintCore) -> List[str]:
        """Identify specific quality issues"""
        issues = []
        
        metrics = self.quality_metrics or fingerprint.get_quality_metrics()
        
        if metrics.get("minutiae_count", 0) < 8:
            issues.append("insufficient_minutiae_count")
        
        if metrics.get("average_minutiae_quality", 0) < 0.6:
            issues.append("poor_minutiae_quality")
        
        if metrics.get("pattern_clarity", 0) < 0.5:
            issues.append("unclear_ridge_pattern")
        
        if metrics.get("contrast_quality", 1.0) < 0.5:
            issues.append("poor_contrast")
        
        if metrics.get("noise_level", 1.0) < 0.6:
            issues.append("excessive_noise")
        
        if metrics.get("distortion_level", 0.0) > 0.3:
            issues.append("ridge_distortion")
        
        return issues
    
    def generate_enhancement_recommendations(self, fingerprint: FingerprintCore) -> List[str]:
        """Generate recommendations for quality enhancement"""
        recommendations = []
        issues = self.identify_quality_issues(fingerprint)
        
        enhancement_map = {
            "insufficient_minutiae_count": "Apply minutiae enhancement algorithms",
            "poor_minutiae_quality": "Use advanced minutiae verification techniques",
            "unclear_ridge_pattern": "Apply ridge enhancement and smoothing filters",
            "poor_contrast": "Increase contrast and apply histogram equalization",
            "excessive_noise": "Apply noise reduction filters",
            "ridge_distortion": "Use distortion correction algorithms"
        }
        
        for issue in issues:
            if issue in enhancement_map:
                recommendations.append(enhancement_map[issue])
        
        # General recommendations
        if len(issues) > 3:
            recommendations.append("Consider recapturing the fingerprint")
        
        if fingerprint.image_quality in [QualityLevel.POOR, QualityLevel.UNUSABLE]:
            recommendations.append("Image quality too poor for reliable analysis")
        
        self.enhancement_recommendations = recommendations
        return recommendations
    
    def assess_usability(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Assess fingerprint usability for different purposes"""
        overall_quality = self.calculate_overall_quality(fingerprint)
        
        usability = {
            "identification_suitable": overall_quality.value in ["excellent", "very_good", "good"],
            "comparison_suitable": overall_quality.value in ["excellent", "very_good", "good", "fair"],
            "database_search_suitable": overall_quality.value in ["excellent", "very_good", "good"],
            "court_presentation_suitable": overall_quality.value in ["excellent", "very_good"],
            "training_suitable": overall_quality.value in ["excellent", "very_good", "good", "fair"],
            "automated_processing_suitable": overall_quality.value in ["excellent", "very_good", "good"]
        }
        
        return usability
    
    def assess_ridge_continuity(self, fingerprint: FingerprintCore) -> float:
        """Assess ridge continuity"""
        return 0.8  # Placeholder
    
    def assess_contrast_quality(self, fingerprint: FingerprintCore) -> float:
        """Assess contrast quality"""
        return 0.7  # Placeholder
    
    def assess_noise_level(self, fingerprint: FingerprintCore) -> float:
        """Assess noise level"""
        return 0.6  # Placeholder
    
    def assess_distortion_level(self, fingerprint: FingerprintCore) -> float:
        """Assess distortion level"""
        return 0.2  # Placeholder
    
    def assess_completeness(self, fingerprint: FingerprintCore) -> float:
        """Assess fingerprint completeness"""
        return 0.9  # Placeholder


# Utility functions for ridge analysis

def analyze_ridge_patterns(image_data: Any, metadata: Dict[str, Any] = None) -> FingerprintCore:
    """Analyze ridge patterns in fingerprint image"""
    analyzer = RidgeAnalyzer()
    return analyzer.analyze_fingerprint(image_data, metadata)


def extract_minutiae(image_data: Any, quality_threshold: float = 0.6) -> List[Minutiae]:
    """Extract minutiae points from fingerprint"""
    analyzer = RidgeAnalyzer(quality_threshold=quality_threshold)
    return analyzer.extract_minutiae(image_data)


def classify_pattern(ridge_pattern: RidgePattern) -> Dict[str, Any]:
    """Classify fingerprint pattern"""
    classifier = PatternClassifier()
    fingerprint = FingerprintCore(ridge_pattern=ridge_pattern)
    return classifier.classify_fingerprint_pattern(fingerprint)


def assess_quality(fingerprint: FingerprintCore) -> Dict[str, Any]:
    """Assess fingerprint quality"""
    assessor = QualityAssessment()
    return assessor.assess_fingerprint_quality(fingerprint)
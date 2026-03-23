"""
Latent Processing Module

Specialized processing for latent fingerprints found at crime scenes.
Handles detection, enhancement, and extraction of latent prints from
various surfaces and imaging conditions.

Implements advanced techniques for partial, distorted, and low-quality latent prints.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple, Union, Set
from enum import Enum, auto
from datetime import datetime
import json
import uuid
import numpy as np
from collections import defaultdict

from .ridge_analysis import FingerprintCore, RidgePattern
from .image_enhancement import ImageEnhancer, EnhancementLevel, EnhancementResult


class LatentType(Enum):
    """Types of latent fingerprints"""
    PLASTIC = "plastic"
    PATENT = "patent"
    LATENT = "latent"
    IMPRESSED = "impressed"
    VISIBLE = "visible"
    CONTAMINATED = "contaminated"
    PARTIAL = "partial"
    OVERLAPPING = "overlapping"


class SurfaceType(Enum):
    """Types of surfaces"""
    POROUS = "porous"
    NON_POROUS = "non_porous"
    SEMI_POROUS = "semi_porous"
    METAL = "metal"
    GLASS = "glass"
    PLASTIC_SURFACE = "plastic_surface"
    PAPER = "paper"
    FABRIC = "fabric"
    WOOD = "wood"
    SKIN = "skin"


class DetectionMethod(Enum):
    """Detection methods for latent prints"""
    VISUAL = "visual"
    POWDER_DUSTING = "powder_dusting"
    CHEMICAL_ENHANCEMENT = "chemical_enhancement"
    FLUORESCENCE = "fluorescence"
    INFRARED = "infrared"
    LASER = "laser"
    MAGNETIC_POWDER = "magnetic_powder"
    SUPERGLUE_FUMING = "superglue_fuming"
    NINHYDRIN = "ninhydrin"
    DFO = "dfo"
    IODINE_FUMING = "iodine_fuming"


class ProcessingStage(Enum):
    """Processing stages for latent prints"""
    DETECTION = "detection"
    DOCUMENTATION = "documentation"
    ENHANCEMENT = "enhancement"
    ISOLATION = "isolation"
    ANALYSIS = "analysis"
    COMPARISON = "comparison"
    EVALUATION = "evaluation"


class QualityLevel(Enum):
    """Quality levels for latent prints"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    UNUSABLE = "unusable"


class CompletionLevel(Enum):
    """Completion levels for latent prints"""
    COMPLETE = "complete"
    NEARLY_COMPLETE = "nearly_complete"
    PARTIAL = "partial"
    FRAGMENT = "fragment"
    TRACE = "trace"


@dataclass
class LatentMetadata:
    """Metadata for latent fingerprint"""
    metadata_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    evidence_item: str = ""
    collection_date: str = field(default_factory=lambda: datetime.now().isoformat())
    examiner_id: str = ""
    
    # Location information
    scene_location: str = ""
    surface_description: str = ""
    surface_type: SurfaceType = SurfaceType.NON_POROUS
    environmental_conditions: Dict[str, Any] = field(default_factory=dict)
    
    # Detection information
    detection_method: DetectionMethod = DetectionMethod.VISUAL
    detection_parameters: Dict[str, Any] = field(default_factory=dict)
    imaging_technique: str = ""
    lighting_conditions: str = ""
    
    # Chain of custody
    collection_officer: str = ""
    processing_lab: str = ""
    storage_conditions: str = ""
    custody_chain: List[Dict[str, Any]] = field(default_factory=list)
    
    def add_custody_entry(self, handler: str, action: str, timestamp: str = None):
        """Add entry to chain of custody"""
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        entry = {
            "handler": handler,
            "action": action,
            "timestamp": timestamp,
            "entry_id": str(uuid.uuid4())
        }
        
        self.custody_chain.append(entry)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary"""
        return {
            "metadata_id": self.metadata_id,
            "case_number": self.case_number,
            "evidence_item": self.evidence_item,
            "collection_date": self.collection_date,
            "examiner_id": self.examiner_id,
            "scene_location": self.scene_location,
            "surface_description": self.surface_description,
            "surface_type": self.surface_type.value,
            "environmental_conditions": self.environmental_conditions,
            "detection_method": self.detection_method.value,
            "detection_parameters": self.detection_parameters,
            "imaging_technique": self.imaging_technique,
            "lighting_conditions": self.lighting_conditions,
            "collection_officer": self.collection_officer,
            "processing_lab": self.processing_lab,
            "storage_conditions": self.storage_conditions,
            "custody_chain": self.custody_chain
        }


@dataclass
class LatentAssessment:
    """Assessment of latent fingerprint quality and characteristics"""
    assessment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    quality_level: QualityLevel = QualityLevel.FAIR
    completion_level: CompletionLevel = CompletionLevel.PARTIAL
    
    # Quality metrics
    clarity_score: float = 0.0
    contrast_score: float = 0.0
    continuity_score: float = 0.0
    distortion_level: float = 0.0
    noise_level: float = 0.0
    
    # Characteristics
    estimated_finger: str = "unknown"
    estimated_hand: str = "unknown"
    ridge_count_estimate: int = 0
    minutiae_count_estimate: int = 0
    pattern_type_visible: bool = False
    
    # Analysis suitability
    suitable_for_comparison: bool = False
    suitable_for_afis: bool = False
    suitable_for_identification: bool = False
    suitable_for_exclusion: bool = False
    
    # Areas of value
    value_areas: List[Dict[str, Any]] = field(default_factory=list)
    problematic_areas: List[Dict[str, Any]] = field(default_factory=list)
    
    # Assessment details
    assessment_date: str = field(default_factory=lambda: datetime.now().isoformat())
    assessor_id: str = ""
    assessment_method: str = "visual_examination"
    
    def calculate_overall_score(self) -> float:
        """Calculate overall quality score"""
        scores = [
            self.clarity_score,
            self.contrast_score,
            self.continuity_score,
            1.0 - self.distortion_level,  # Lower distortion is better
            1.0 - self.noise_level        # Lower noise is better
        ]
        
        return sum(scores) / len(scores)
    
    def determine_analysis_potential(self) -> Dict[str, bool]:
        """Determine analysis potential based on assessment"""
        overall_score = self.calculate_overall_score()
        minutiae_sufficient = self.minutiae_count_estimate >= 8  # Minimum for comparison
        
        potential = {
            "identification": overall_score > 0.7 and minutiae_sufficient and self.completion_level in [CompletionLevel.COMPLETE, CompletionLevel.NEARLY_COMPLETE],
            "comparison": overall_score > 0.5 and minutiae_sufficient,
            "afis_search": overall_score > 0.6 and self.minutiae_count_estimate >= 12,
            "exclusion": overall_score > 0.4 and self.completion_level != CompletionLevel.TRACE,
            "pattern_classification": self.pattern_type_visible and overall_score > 0.5
        }
        
        return potential
    
    def generate_recommendations(self) -> List[str]:
        """Generate processing recommendations"""
        recommendations = []
        overall_score = self.calculate_overall_score()
        
        # Quality-based recommendations
        if self.clarity_score < 0.5:
            recommendations.append("Apply image sharpening and clarity enhancement")
        
        if self.contrast_score < 0.5:
            recommendations.append("Apply contrast enhancement techniques")
        
        if self.continuity_score < 0.5:
            recommendations.append("Apply ridge connectivity enhancement")
        
        if self.noise_level > 0.6:
            recommendations.append("Apply noise reduction filtering")
        
        if self.distortion_level > 0.4:
            recommendations.append("Apply geometric correction for distortion")
        
        # Analysis recommendations
        if overall_score < 0.4:
            recommendations.append("Consider alternative enhancement methods")
        elif overall_score > 0.8:
            recommendations.append("Suitable for high-confidence analysis")
        
        if self.minutiae_count_estimate < 8:
            recommendations.append("Search for additional minutiae in enhanced images")
        
        if not self.pattern_type_visible:
            recommendations.append("Attempt pattern type determination with enhancement")
        
        return recommendations


@dataclass
class LatentDetector:
    """Latent fingerprint detection system"""
    detector_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    detection_methods: List[DetectionMethod] = field(default_factory=list)
    surface_analysis: Dict[str, Any] = field(default_factory=dict)
    detection_parameters: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize detection parameters"""
        if not self.detection_parameters:
            self.detection_parameters = {
                "sensitivity_threshold": 0.3,
                "minimum_ridge_count": 5,
                "minimum_area": 100,  # pixels
                "edge_detection_threshold": 0.5,
                "contrast_threshold": 0.2,
                "noise_tolerance": 0.7
            }
    
    def detect_latent_prints(self, image_data: Any, surface_type: SurfaceType,
                           metadata: LatentMetadata) -> List[Dict[str, Any]]:
        """Detect latent fingerprints in image"""
        detection_start = datetime.now()
        
        # Analyze surface characteristics
        self.surface_analysis = self.analyze_surface_characteristics(image_data, surface_type)
        
        # Select appropriate detection methods
        optimal_methods = self.select_detection_methods(surface_type, self.surface_analysis)
        
        # Apply detection methods
        detected_prints = []
        for method in optimal_methods:
            method_results = self.apply_detection_method(image_data, method, surface_type)
            detected_prints.extend(method_results)
        
        # Remove duplicates and merge overlapping detections
        unique_prints = self.merge_duplicate_detections(detected_prints)
        
        # Validate detections
        validated_prints = self.validate_detections(unique_prints, image_data)
        
        # Add metadata to detections
        for print_data in validated_prints:
            print_data["detection_metadata"] = {
                "surface_type": surface_type.value,
                "detection_methods": [method.value for method in optimal_methods],
                "surface_analysis": self.surface_analysis,
                "detection_time": (datetime.now() - detection_start).total_seconds(),
                "metadata": metadata.to_dict()
            }
        
        return validated_prints
    
    def analyze_surface_characteristics(self, image_data: Any, 
                                      surface_type: SurfaceType) -> Dict[str, Any]:
        """Analyze characteristics of the surface"""
        analysis = {
            "surface_type": surface_type.value,
            "texture_roughness": self.assess_texture_roughness(image_data),
            "reflectivity": self.assess_surface_reflectivity(image_data),
            "contamination_level": self.assess_contamination(image_data),
            "background_complexity": self.assess_background_complexity(image_data),
            "lighting_uniformity": self.assess_lighting_uniformity(image_data)
        }
        
        return analysis
    
    def assess_texture_roughness(self, image_data: Any) -> float:
        """Assess surface texture roughness"""
        # Placeholder assessment
        return 0.3  # Moderate roughness
    
    def assess_surface_reflectivity(self, image_data: Any) -> float:
        """Assess surface reflectivity"""
        # Placeholder assessment
        return 0.6  # Moderate reflectivity
    
    def assess_contamination(self, image_data: Any) -> float:
        """Assess contamination level"""
        # Placeholder assessment
        return 0.2  # Low contamination
    
    def assess_background_complexity(self, image_data: Any) -> float:
        """Assess background complexity"""
        # Placeholder assessment
        return 0.4  # Moderate complexity
    
    def assess_lighting_uniformity(self, image_data: Any) -> float:
        """Assess lighting uniformity"""
        # Placeholder assessment
        return 0.8  # Good uniformity
    
    def select_detection_methods(self, surface_type: SurfaceType, 
                               surface_analysis: Dict[str, Any]) -> List[DetectionMethod]:
        """Select optimal detection methods based on surface characteristics"""
        methods = []
        
        # Base method selection on surface type
        if surface_type == SurfaceType.NON_POROUS:
            methods.extend([DetectionMethod.POWDER_DUSTING, DetectionMethod.SUPERGLUE_FUMING])
        elif surface_type == SurfaceType.POROUS:
            methods.extend([DetectionMethod.NINHYDRIN, DetectionMethod.DFO])
        elif surface_type == SurfaceType.METAL:
            methods.extend([DetectionMethod.MAGNETIC_POWDER, DetectionMethod.FLUORESCENCE])
        elif surface_type == SurfaceType.GLASS:
            methods.extend([DetectionMethod.POWDER_DUSTING, DetectionMethod.LASER])
        else:
            methods.append(DetectionMethod.VISUAL)
        
        # Add methods based on surface analysis
        if surface_analysis.get("contamination_level", 0) > 0.5:
            methods.append(DetectionMethod.CHEMICAL_ENHANCEMENT)
        
        if surface_analysis.get("background_complexity", 0) > 0.6:
            methods.append(DetectionMethod.FLUORESCENCE)
        
        if surface_analysis.get("reflectivity", 0) > 0.8:
            methods.append(DetectionMethod.INFRARED)
        
        # Always include visual as backup
        if DetectionMethod.VISUAL not in methods:
            methods.append(DetectionMethod.VISUAL)
        
        self.detection_methods = methods
        return methods
    
    def apply_detection_method(self, image_data: Any, method: DetectionMethod,
                             surface_type: SurfaceType) -> List[Dict[str, Any]]:
        """Apply specific detection method"""
        if method == DetectionMethod.VISUAL:
            return self.visual_detection(image_data)
        elif method == DetectionMethod.POWDER_DUSTING:
            return self.powder_dusting_detection(image_data)
        elif method == DetectionMethod.CHEMICAL_ENHANCEMENT:
            return self.chemical_enhancement_detection(image_data)
        elif method == DetectionMethod.FLUORESCENCE:
            return self.fluorescence_detection(image_data)
        elif method == DetectionMethod.INFRARED:
            return self.infrared_detection(image_data)
        elif method == DetectionMethod.LASER:
            return self.laser_detection(image_data)
        else:
            # Default to visual detection
            return self.visual_detection(image_data)
    
    def visual_detection(self, image_data: Any) -> List[Dict[str, Any]]:
        """Visual detection of latent prints"""
        # Placeholder implementation
        # In real implementation, would use computer vision techniques
        detected_prints = [
            {
                "detection_id": str(uuid.uuid4()),
                "method": DetectionMethod.VISUAL.value,
                "location": (100, 150),
                "bounding_box": (50, 100, 200, 250),
                "confidence": 0.7,
                "estimated_size": (150, 200),
                "quality_estimate": 0.6
            }
        ]
        
        return detected_prints
    
    def powder_dusting_detection(self, image_data: Any) -> List[Dict[str, Any]]:
        """Powder dusting detection"""
        # Placeholder implementation
        detected_prints = [
            {
                "detection_id": str(uuid.uuid4()),
                "method": DetectionMethod.POWDER_DUSTING.value,
                "location": (200, 300),
                "bounding_box": (150, 250, 300, 400),
                "confidence": 0.8,
                "estimated_size": (150, 150),
                "quality_estimate": 0.7
            }
        ]
        
        return detected_prints
    
    def chemical_enhancement_detection(self, image_data: Any) -> List[Dict[str, Any]]:
        """Chemical enhancement detection"""
        # Placeholder implementation
        detected_prints = [
            {
                "detection_id": str(uuid.uuid4()),
                "method": DetectionMethod.CHEMICAL_ENHANCEMENT.value,
                "location": (300, 200),
                "bounding_box": (250, 150, 400, 300),
                "confidence": 0.75,
                "estimated_size": (150, 150),
                "quality_estimate": 0.65
            }
        ]
        
        return detected_prints
    
    def fluorescence_detection(self, image_data: Any) -> List[Dict[str, Any]]:
        """Fluorescence detection"""
        # Placeholder implementation
        return []
    
    def infrared_detection(self, image_data: Any) -> List[Dict[str, Any]]:
        """Infrared detection"""
        # Placeholder implementation
        return []
    
    def laser_detection(self, image_data: Any) -> List[Dict[str, Any]]:
        """Laser detection"""
        # Placeholder implementation
        return []
    
    def merge_duplicate_detections(self, detected_prints: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Merge duplicate and overlapping detections"""
        if not detected_prints:
            return []
        
        unique_prints = []
        used_indices = set()
        
        for i, print1 in enumerate(detected_prints):
            if i in used_indices:
                continue
            
            merged_print = print1.copy()
            overlapping_prints = [print1]
            
            # Find overlapping prints
            for j, print2 in enumerate(detected_prints):
                if j <= i or j in used_indices:
                    continue
                
                if self.detections_overlap(print1, print2):
                    overlapping_prints.append(print2)
                    used_indices.add(j)
            
            # Merge overlapping prints
            if len(overlapping_prints) > 1:
                merged_print = self.merge_overlapping_prints(overlapping_prints)
            
            unique_prints.append(merged_print)
            used_indices.add(i)
        
        return unique_prints
    
    def detections_overlap(self, print1: Dict[str, Any], print2: Dict[str, Any]) -> bool:
        """Check if two detections overlap"""
        box1 = print1.get("bounding_box", (0, 0, 100, 100))
        box2 = print2.get("bounding_box", (0, 0, 100, 100))
        
        # Calculate overlap
        x1_min, y1_min, x1_max, y1_max = box1
        x2_min, y2_min, x2_max, y2_max = box2
        
        # Check for overlap
        x_overlap = max(0, min(x1_max, x2_max) - max(x1_min, x2_min))
        y_overlap = max(0, min(y1_max, y2_max) - max(y1_min, y2_min))
        
        overlap_area = x_overlap * y_overlap
        area1 = (x1_max - x1_min) * (y1_max - y1_min)
        area2 = (x2_max - x2_min) * (y2_max - y2_min)
        
        # Overlap threshold (30% of smaller area)
        min_area = min(area1, area2)
        overlap_threshold = 0.3 * min_area
        
        return overlap_area > overlap_threshold
    
    def merge_overlapping_prints(self, overlapping_prints: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Merge overlapping print detections"""
        # Use the detection with highest confidence as base
        base_print = max(overlapping_prints, key=lambda p: p.get("confidence", 0))
        
        # Calculate merged bounding box
        all_boxes = [p.get("bounding_box", (0, 0, 100, 100)) for p in overlapping_prints]
        
        min_x = min(box[0] for box in all_boxes)
        min_y = min(box[1] for box in all_boxes)
        max_x = max(box[2] for box in all_boxes)
        max_y = max(box[3] for box in all_boxes)
        
        merged_print = base_print.copy()
        merged_print["bounding_box"] = (min_x, min_y, max_x, max_y)
        merged_print["location"] = ((min_x + max_x) / 2, (min_y + max_y) / 2)
        merged_print["estimated_size"] = (max_x - min_x, max_y - min_y)
        
        # Average confidence and quality
        confidences = [p.get("confidence", 0) for p in overlapping_prints]
        qualities = [p.get("quality_estimate", 0) for p in overlapping_prints]
        
        merged_print["confidence"] = sum(confidences) / len(confidences)
        merged_print["quality_estimate"] = sum(qualities) / len(qualities)
        
        # Combine methods
        methods = [p.get("method", "") for p in overlapping_prints]
        merged_print["combined_methods"] = list(set(methods))
        
        return merged_print
    
    def validate_detections(self, detected_prints: List[Dict[str, Any]], 
                          image_data: Any) -> List[Dict[str, Any]]:
        """Validate detected prints"""
        validated_prints = []
        
        for print_data in detected_prints:
            if self.validate_single_detection(print_data, image_data):
                validated_prints.append(print_data)
        
        return validated_prints
    
    def validate_single_detection(self, print_data: Dict[str, Any], 
                                image_data: Any) -> bool:
        """Validate a single detection"""
        # Check confidence threshold
        if print_data.get("confidence", 0) < self.detection_parameters["sensitivity_threshold"]:
            return False
        
        # Check minimum size
        estimated_size = print_data.get("estimated_size", (0, 0))
        area = estimated_size[0] * estimated_size[1]
        if area < self.detection_parameters["minimum_area"]:
            return False
        
        # Check quality estimate
        if print_data.get("quality_estimate", 0) < 0.3:
            return False
        
        return True


@dataclass
class LatentIsolator:
    """Latent print isolation and extraction system"""
    isolator_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    isolation_parameters: Dict[str, Any] = field(default_factory=dict)
    extracted_prints: List[Dict[str, Any]] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize isolation parameters"""
        if not self.isolation_parameters:
            self.isolation_parameters = {
                "background_removal_threshold": 0.5,
                "edge_padding": 20,
                "minimum_isolation_quality": 0.4,
                "geometric_correction": True,
                "rotation_correction": True,
                "size_normalization": True
            }
    
    def isolate_latent_print(self, image_data: Any, detection_data: Dict[str, Any],
                           metadata: LatentMetadata) -> Optional[FingerprintCore]:
        """Isolate individual latent print from image"""
        isolation_start = datetime.now()
        
        # Extract region of interest
        roi_data = self.extract_roi(image_data, detection_data)
        
        # Apply background removal
        clean_roi = self.remove_background(roi_data, detection_data)
        
        # Apply geometric corrections
        corrected_roi = self.apply_geometric_corrections(clean_roi, detection_data)
        
        # Create fingerprint core object
        fingerprint = self.create_fingerprint_core(corrected_roi, detection_data, metadata)
        
        # Validate isolation quality
        if self.validate_isolation_quality(fingerprint):
            isolation_record = {
                "isolation_id": str(uuid.uuid4()),
                "detection_id": detection_data.get("detection_id"),
                "fingerprint_id": fingerprint.fingerprint_id,
                "isolation_time": (datetime.now() - isolation_start).total_seconds(),
                "parameters_used": self.isolation_parameters.copy(),
                "timestamp": datetime.now().isoformat()
            }
            
            self.extracted_prints.append(isolation_record)
            return fingerprint
        
        return None
    
    def extract_roi(self, image_data: Any, detection_data: Dict[str, Any]) -> Any:
        """Extract region of interest from image"""
        bounding_box = detection_data.get("bounding_box", (0, 0, 100, 100))
        padding = self.isolation_parameters["edge_padding"]
        
        # Expand bounding box with padding
        x_min, y_min, x_max, y_max = bounding_box
        
        padded_box = (
            max(0, x_min - padding),
            max(0, y_min - padding),
            x_max + padding,
            y_max + padding
        )
        
        # Extract ROI (placeholder - would use actual image processing)
        roi_data = image_data  # In real implementation, would crop image
        
        return roi_data
    
    def remove_background(self, roi_data: Any, detection_data: Dict[str, Any]) -> Any:
        """Remove background from ROI"""
        # Placeholder implementation
        # In real implementation, would apply background subtraction algorithms
        return roi_data
    
    def apply_geometric_corrections(self, roi_data: Any, detection_data: Dict[str, Any]) -> Any:
        """Apply geometric corrections to ROI"""
        corrected_data = roi_data
        
        # Apply rotation correction if enabled
        if self.isolation_parameters["rotation_correction"]:
            corrected_data = self.correct_rotation(corrected_data, detection_data)
        
        # Apply size normalization if enabled
        if self.isolation_parameters["size_normalization"]:
            corrected_data = self.normalize_size(corrected_data, detection_data)
        
        # Apply geometric correction if enabled
        if self.isolation_parameters["geometric_correction"]:
            corrected_data = self.correct_geometry(corrected_data, detection_data)
        
        return corrected_data
    
    def correct_rotation(self, data: Any, detection_data: Dict[str, Any]) -> Any:
        """Correct rotation of the print"""
        # Placeholder implementation
        return data
    
    def normalize_size(self, data: Any, detection_data: Dict[str, Any]) -> Any:
        """Normalize size of the print"""
        # Placeholder implementation
        return data
    
    def correct_geometry(self, data: Any, detection_data: Dict[str, Any]) -> Any:
        """Correct geometric distortions"""
        # Placeholder implementation
        return data
    
    def create_fingerprint_core(self, roi_data: Any, detection_data: Dict[str, Any],
                              metadata: LatentMetadata) -> FingerprintCore:
        """Create fingerprint core object from isolated print"""
        fingerprint = FingerprintCore(
            fingerprint_id=str(uuid.uuid4()),
            image_data=roi_data,
            image_quality=detection_data.get("quality_estimate", 0.5),
            metadata={
                "source": "latent_isolation",
                "detection_data": detection_data,
                "isolation_metadata": metadata.to_dict(),
                "isolation_parameters": self.isolation_parameters.copy()
            }
        )
        
        return fingerprint
    
    def validate_isolation_quality(self, fingerprint: FingerprintCore) -> bool:
        """Validate quality of isolated print"""
        quality_score = fingerprint.get_image_quality_score()
        minimum_quality = self.isolation_parameters["minimum_isolation_quality"]
        
        return quality_score >= minimum_quality


@dataclass
class LatentProcessor:
    """Comprehensive latent fingerprint processing system"""
    processor_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    detector: Optional[LatentDetector] = None
    isolator: Optional[LatentIsolator] = None
    enhancer: Optional[ImageEnhancer] = None
    processing_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize processing components"""
        self.detector = LatentDetector()
        self.isolator = LatentIsolator()
        self.enhancer = ImageEnhancer()
    
    def process_latent_evidence(self, image_data: Any, surface_type: SurfaceType,
                              metadata: LatentMetadata) -> Dict[str, Any]:
        """Process latent fingerprint evidence"""
        processing_start = datetime.now()
        
        # Stage 1: Detection
        detected_prints = self.detector.detect_latent_prints(image_data, surface_type, metadata)
        
        # Stage 2: Isolation and extraction
        isolated_prints = []
        for detection in detected_prints:
            fingerprint = self.isolator.isolate_latent_print(image_data, detection, metadata)
            if fingerprint:
                isolated_prints.append({
                    "fingerprint": fingerprint,
                    "detection_data": detection
                })
        
        # Stage 3: Enhancement
        enhanced_prints = []
        for print_data in isolated_prints:
            fingerprint = print_data["fingerprint"]
            
            # Assess initial quality
            initial_assessment = self.assess_latent_quality(fingerprint)
            
            # Apply enhancement if needed
            if initial_assessment.calculate_overall_score() < 0.7:
                enhancement_result = self.enhancer.comprehensive_enhancement(
                    fingerprint, EnhancementLevel.MODERATE
                )
                
                if enhancement_result.success:
                    fingerprint = enhancement_result.enhanced_fingerprint
            
            # Final assessment
            final_assessment = self.assess_latent_quality(fingerprint)
            
            enhanced_prints.append({
                "fingerprint": fingerprint,
                "detection_data": print_data["detection_data"],
                "initial_assessment": initial_assessment,
                "final_assessment": final_assessment,
                "enhancement_applied": enhancement_result.success if 'enhancement_result' in locals() else False
            })
        
        # Stage 4: Generate processing report
        processing_report = self.generate_processing_report(
            detected_prints, isolated_prints, enhanced_prints, 
            processing_start, metadata
        )
        
        # Store processing record
        processing_record = {
            "processing_id": str(uuid.uuid4()),
            "metadata": metadata.to_dict(),
            "surface_type": surface_type.value,
            "detections_count": len(detected_prints),
            "isolations_count": len(isolated_prints),
            "enhancements_count": len(enhanced_prints),
            "processing_time": (datetime.now() - processing_start).total_seconds(),
            "timestamp": datetime.now().isoformat()
        }
        
        self.processing_history.append(processing_record)
        
        return {
            "processing_record": processing_record,
            "detected_prints": detected_prints,
            "isolated_prints": isolated_prints,
            "enhanced_prints": enhanced_prints,
            "processing_report": processing_report
        }
    
    def assess_latent_quality(self, fingerprint: FingerprintCore) -> LatentAssessment:
        """Assess quality of latent fingerprint"""
        assessment = LatentAssessment()
        
        # Basic quality metrics
        base_quality = fingerprint.get_image_quality_score()
        assessment.clarity_score = base_quality * 0.9  # Slightly lower than base
        assessment.contrast_score = base_quality * 0.8
        assessment.continuity_score = base_quality * 0.7
        assessment.distortion_level = max(0.0, 1.0 - base_quality)
        assessment.noise_level = max(0.0, 1.0 - base_quality)
        
        # Determine quality level
        overall_score = assessment.calculate_overall_score()
        if overall_score >= 0.8:
            assessment.quality_level = QualityLevel.EXCELLENT
        elif overall_score >= 0.6:
            assessment.quality_level = QualityLevel.GOOD
        elif overall_score >= 0.4:
            assessment.quality_level = QualityLevel.FAIR
        elif overall_score >= 0.2:
            assessment.quality_level = QualityLevel.POOR
        else:
            assessment.quality_level = QualityLevel.UNUSABLE
        
        # Estimate characteristics
        assessment.minutiae_count_estimate = int(base_quality * 20)  # Rough estimate
        assessment.ridge_count_estimate = int(base_quality * 15)
        assessment.pattern_type_visible = base_quality > 0.6
        
        # Determine suitability
        potential = assessment.determine_analysis_potential()
        assessment.suitable_for_comparison = potential["comparison"]
        assessment.suitable_for_afis = potential["afis_search"]
        assessment.suitable_for_identification = potential["identification"]
        assessment.suitable_for_exclusion = potential["exclusion"]
        
        return assessment
    
    def generate_processing_report(self, detected_prints: List[Dict[str, Any]],
                                 isolated_prints: List[Dict[str, Any]],
                                 enhanced_prints: List[Dict[str, Any]],
                                 processing_start: datetime,
                                 metadata: LatentMetadata) -> Dict[str, Any]:
        """Generate comprehensive processing report"""
        processing_time = (datetime.now() - processing_start).total_seconds()
        
        # Summary statistics
        successful_isolations = len(isolated_prints)
        successful_enhancements = sum(1 for ep in enhanced_prints if ep.get("enhancement_applied", False))
        
        # Quality analysis
        quality_levels = []
        suitability_counts = {"comparison": 0, "afis": 0, "identification": 0, "exclusion": 0}
        
        for print_data in enhanced_prints:
            assessment = print_data["final_assessment"]
            quality_levels.append(assessment.quality_level.value)
            
            if assessment.suitable_for_comparison:
                suitability_counts["comparison"] += 1
            if assessment.suitable_for_afis:
                suitability_counts["afis"] += 1
            if assessment.suitable_for_identification:
                suitability_counts["identification"] += 1
            if assessment.suitable_for_exclusion:
                suitability_counts["exclusion"] += 1
        
        # Generate recommendations
        recommendations = self.generate_processing_recommendations(enhanced_prints)
        
        report = {
            "report_id": str(uuid.uuid4()),
            "case_number": metadata.case_number,
            "evidence_item": metadata.evidence_item,
            "processing_summary": {
                "detections_found": len(detected_prints),
                "successful_isolations": successful_isolations,
                "successful_enhancements": successful_enhancements,
                "processing_time_seconds": processing_time
            },
            "quality_analysis": {
                "quality_distribution": {level: quality_levels.count(level) for level in set(quality_levels)},
                "suitability_counts": suitability_counts,
                "average_quality": sum(ep["final_assessment"].calculate_overall_score() for ep in enhanced_prints) / len(enhanced_prints) if enhanced_prints else 0
            },
            "recommendations": recommendations,
            "next_steps": self.suggest_next_steps(enhanced_prints),
            "timestamp": datetime.now().isoformat()
        }
        
        return report
    
    def generate_processing_recommendations(self, enhanced_prints: List[Dict[str, Any]]) -> List[str]:
        """Generate processing recommendations"""
        recommendations = []
        
        if not enhanced_prints:
            recommendations.append("No usable latent prints were isolated - consider alternative detection methods")
            return recommendations
        
        # Analyze print quality
        high_quality_prints = [ep for ep in enhanced_prints if ep["final_assessment"].quality_level in [QualityLevel.EXCELLENT, QualityLevel.GOOD]]
        fair_quality_prints = [ep for ep in enhanced_prints if ep["final_assessment"].quality_level == QualityLevel.FAIR]
        poor_quality_prints = [ep for ep in enhanced_prints if ep["final_assessment"].quality_level in [QualityLevel.POOR, QualityLevel.UNUSABLE]]
        
        if high_quality_prints:
            recommendations.append(f"Proceed with comparison analysis for {len(high_quality_prints)} high-quality prints")
        
        if fair_quality_prints:
            recommendations.append(f"Consider additional enhancement for {len(fair_quality_prints)} fair-quality prints")
        
        if poor_quality_prints:
            recommendations.append(f"Re-examine {len(poor_quality_prints)} poor-quality prints with alternative methods")
        
        # AFIS recommendations
        afis_suitable = [ep for ep in enhanced_prints if ep["final_assessment"].suitable_for_afis]
        if afis_suitable:
            recommendations.append(f"Submit {len(afis_suitable)} prints to AFIS for automated search")
        
        # Identification recommendations
        id_suitable = [ep for ep in enhanced_prints if ep["final_assessment"].suitable_for_identification]
        if id_suitable:
            recommendations.append(f"{len(id_suitable)} prints suitable for identification analysis")
        
        return recommendations
    
    def suggest_next_steps(self, enhanced_prints: List[Dict[str, Any]]) -> List[str]:
        """Suggest next processing steps"""
        next_steps = []
        
        if not enhanced_prints:
            next_steps.extend([
                "Re-examine evidence item with different lighting conditions",
                "Try alternative detection methods",
                "Consider chemical enhancement techniques"
            ])
            return next_steps
        
        # Standard next steps
        next_steps.extend([
            "Conduct detailed minutiae analysis",
            "Prepare prints for database comparison",
            "Document processing results in case file"
        ])
        
        # Quality-based steps
        usable_prints = [ep for ep in enhanced_prints if ep["final_assessment"].quality_level != QualityLevel.UNUSABLE]
        
        if len(usable_prints) > 1:
            next_steps.append("Check for prints from same source")
        
        if any(ep["final_assessment"].suitable_for_afis for ep in enhanced_prints):
            next_steps.append("Initiate AFIS search")
        
        if any(ep["final_assessment"].suitable_for_identification for ep in enhanced_prints):
            next_steps.append("Prepare for expert examination")
        
        return next_steps


# Utility functions for latent processing

def process_latent_prints(image_data: Any, surface_type: SurfaceType,
                         case_number: str = "", evidence_item: str = "") -> Dict[str, Any]:
    """Process latent fingerprints from evidence"""
    metadata = LatentMetadata(
        case_number=case_number,
        evidence_item=evidence_item
    )
    
    processor = LatentProcessor()
    return processor.process_latent_evidence(image_data, surface_type, metadata)


def detect_latent_prints(image_data: Any, surface_type: SurfaceType) -> List[Dict[str, Any]]:
    """Detect latent prints in image"""
    detector = LatentDetector()
    metadata = LatentMetadata()
    return detector.detect_latent_prints(image_data, surface_type, metadata)


def isolate_latent_print(image_data: Any, detection_data: Dict[str, Any],
                        case_number: str = "") -> Optional[FingerprintCore]:
    """Isolate single latent print"""
    metadata = LatentMetadata(case_number=case_number)
    isolator = LatentIsolator()
    return isolator.isolate_latent_print(image_data, detection_data, metadata)


def assess_latent_quality(fingerprint: FingerprintCore) -> LatentAssessment:
    """Assess quality of latent fingerprint"""
    processor = LatentProcessor()
    return processor.assess_latent_quality(fingerprint)
"""
Pattern Analysis Module

Advanced fingerprint pattern analysis including singular point detection,
ridge counting, flow direction analysis, and geometric pattern analysis.
Provides detailed pattern characterization for forensic identification.

Based on pattern classification methodologies and ridge flow analysis techniques.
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

from .ridge_analysis import FingerprintCore, RidgePattern, PatternType


class SingularType(Enum):
    """Types of singular points"""
    CORE = "core"
    DELTA = "delta"
    WHORL_CENTER = "whorl_center"
    TRIRADIUS = "triradius"
    LOOP_CENTER = "loop_center"


class CountingMethod(Enum):
    """Ridge counting methods"""
    MANUAL = "manual"
    AUTOMATED = "automated"
    TRACE_LINE = "trace_line"
    PERPENDICULAR = "perpendicular"
    GALTON_METHOD = "galton_method"


class FlowType(Enum):
    """Ridge flow types"""
    CONVERGENT = "convergent"
    DIVERGENT = "divergent"
    PARALLEL = "parallel"
    SPIRAL = "spiral"
    CIRCULAR = "circular"
    RADIAL = "radial"


class GeometryType(Enum):
    """Geometric analysis types"""
    ANGULAR = "angular"
    DISTANCE = "distance"
    CURVATURE = "curvature"
    SYMMETRY = "symmetry"
    PROPORTIONAL = "proportional"


class AnalysisLevel(Enum):
    """Analysis detail levels"""
    BASIC = "basic"
    DETAILED = "detailed"
    COMPREHENSIVE = "comprehensive"
    RESEARCH = "research"


class PatternComplexity(Enum):
    """Pattern complexity levels"""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    HIGHLY_COMPLEX = "highly_complex"


@dataclass
class SingularPoint:
    """Singular point in fingerprint pattern"""
    point_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    singular_type: SingularType = SingularType.CORE
    x_coordinate: float = 0.0
    y_coordinate: float = 0.0
    confidence: float = 0.0
    ridge_orientations: List[float] = field(default_factory=list)
    surrounding_ridges: List[Dict[str, Any]] = field(default_factory=list)
    detection_method: str = "automated"
    quality_score: float = 0.0
    verified: bool = False
    
    def calculate_ridge_convergence(self) -> float:
        """Calculate ridge convergence at singular point"""
        if len(self.ridge_orientations) < 3:
            return 0.0
        
        # Calculate variance in ridge orientations
        orientations = np.array(self.ridge_orientations)
        
        # Handle circular nature of angles
        sin_sum = np.sum(np.sin(np.radians(orientations)))
        cos_sum = np.sum(np.cos(np.radians(orientations)))
        
        # Circular variance (higher = more convergent)
        circular_variance = 1 - (np.sqrt(sin_sum**2 + cos_sum**2) / len(orientations))
        
        return circular_variance
    
    def analyze_ridge_pattern(self) -> Dict[str, Any]:
        """Analyze ridge pattern around singular point"""
        analysis = {
            "convergence_score": self.calculate_ridge_convergence(),
            "ridge_count": len(self.surrounding_ridges),
            "pattern_regularity": self.assess_pattern_regularity(),
            "distortion_level": self.assess_distortion_level()
        }
        
        return analysis
    
    def assess_pattern_regularity(self) -> float:
        """Assess regularity of ridge pattern"""
        if not self.surrounding_ridges:
            return 0.0
        
        # Analyze spacing and curvature regularity
        spacing_variance = self.calculate_spacing_variance()
        curvature_variance = self.calculate_curvature_variance()
        
        # Combined regularity score (lower variance = higher regularity)
        regularity = 1.0 - (spacing_variance + curvature_variance) / 2
        
        return max(0.0, min(1.0, regularity))
    
    def assess_distortion_level(self) -> float:
        """Assess level of pattern distortion"""
        # Placeholder for distortion assessment
        return 0.1  # Low distortion
    
    def calculate_spacing_variance(self) -> float:
        """Calculate variance in ridge spacing"""
        if len(self.surrounding_ridges) < 2:
            return 0.0
        
        # Extract spacing information
        spacings = []
        for ridge in self.surrounding_ridges:
            spacing = ridge.get("spacing", 10.0)  # Default spacing
            spacings.append(spacing)
        
        if len(spacings) < 2:
            return 0.0
        
        mean_spacing = sum(spacings) / len(spacings)
        variance = sum((s - mean_spacing)**2 for s in spacings) / len(spacings)
        
        # Normalize by mean spacing
        normalized_variance = variance / (mean_spacing**2) if mean_spacing > 0 else 1.0
        
        return min(1.0, normalized_variance)
    
    def calculate_curvature_variance(self) -> float:
        """Calculate variance in ridge curvature"""
        if len(self.surrounding_ridges) < 2:
            return 0.0
        
        # Extract curvature information
        curvatures = []
        for ridge in self.surrounding_ridges:
            curvature = ridge.get("curvature", 0.0)
            curvatures.append(abs(curvature))
        
        if len(curvatures) < 2:
            return 0.0
        
        mean_curvature = sum(curvatures) / len(curvatures)
        variance = sum((c - mean_curvature)**2 for c in curvatures) / len(curvatures)
        
        # Normalize
        normalized_variance = variance / (mean_curvature + 1.0)  # Add 1 to avoid division by zero
        
        return min(1.0, normalized_variance)


@dataclass
class RidgeCounter:
    """Ridge counting analysis system"""
    counter_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    counting_method: CountingMethod = CountingMethod.AUTOMATED
    reference_points: List[Tuple[float, float]] = field(default_factory=list)
    count_results: List[Dict[str, Any]] = field(default_factory=list)
    counting_parameters: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize counting parameters"""
        if not self.counting_parameters:
            self.counting_parameters = {
                "ridge_threshold": 0.5,
                "valley_threshold": 0.3,
                "minimum_ridge_width": 3,
                "maximum_ridge_width": 15,
                "counting_tolerance": 2
            }
    
    def count_ridges_between_points(self, point_a: Tuple[float, float], 
                                   point_b: Tuple[float, float],
                                   ridge_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Count ridges between two points"""
        counting_start = datetime.now()
        
        # Create counting line
        counting_line = self.create_counting_line(point_a, point_b)
        
        # Identify ridge intersections
        intersections = self.find_ridge_intersections(counting_line, ridge_data)
        
        # Count ridges based on method
        if self.counting_method == CountingMethod.MANUAL:
            ridge_count = self.manual_ridge_count(intersections)
        elif self.counting_method == CountingMethod.TRACE_LINE:
            ridge_count = self.trace_line_count(intersections, ridge_data)
        else:  # Automated
            ridge_count = self.automated_ridge_count(intersections)
        
        # Validate count
        validation_result = self.validate_ridge_count(ridge_count, intersections)
        
        count_result = {
            "count_id": str(uuid.uuid4()),
            "point_a": point_a,
            "point_b": point_b,
            "ridge_count": ridge_count,
            "intersection_count": len(intersections),
            "counting_method": self.counting_method.value,
            "validation": validation_result,
            "quality_score": self.calculate_counting_quality(intersections),
            "processing_time": (datetime.now() - counting_start).total_seconds(),
            "timestamp": datetime.now().isoformat()
        }
        
        self.count_results.append(count_result)
        return count_result
    
    def create_counting_line(self, point_a: Tuple[float, float], 
                           point_b: Tuple[float, float]) -> Dict[str, Any]:
        """Create counting line between two points"""
        x1, y1 = point_a
        x2, y2 = point_b
        
        # Calculate line parameters
        distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        angle = math.atan2(y2 - y1, x2 - x1)
        
        # Create sampling points along the line
        num_samples = int(distance)
        sampling_points = []
        
        for i in range(num_samples):
            t = i / (num_samples - 1) if num_samples > 1 else 0
            x = x1 + t * (x2 - x1)
            y = y1 + t * (y2 - y1)
            sampling_points.append((x, y))
        
        return {
            "start_point": point_a,
            "end_point": point_b,
            "distance": distance,
            "angle": angle,
            "sampling_points": sampling_points
        }
    
    def find_ridge_intersections(self, counting_line: Dict[str, Any], 
                               ridge_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Find intersections between counting line and ridges"""
        intersections = []
        sampling_points = counting_line["sampling_points"]
        
        # Sample ridge presence along counting line
        ridge_samples = []
        for point in sampling_points:
            ridge_presence = self.sample_ridge_at_point(point, ridge_data)
            ridge_samples.append(ridge_presence)
        
        # Find ridge-valley transitions
        in_ridge = False
        ridge_start = None
        
        for i, sample in enumerate(ridge_samples):
            if sample > self.counting_parameters["ridge_threshold"] and not in_ridge:
                # Start of ridge
                in_ridge = True
                ridge_start = i
            elif sample < self.counting_parameters["valley_threshold"] and in_ridge:
                # End of ridge
                in_ridge = False
                if ridge_start is not None:
                    ridge_center = (ridge_start + i) // 2
                    if ridge_center < len(sampling_points):
                        intersections.append({
                            "position": sampling_points[ridge_center],
                            "ridge_strength": max(ridge_samples[ridge_start:i+1]),
                            "ridge_width": i - ridge_start,
                            "start_index": ridge_start,
                            "end_index": i
                        })
        
        return intersections
    
    def sample_ridge_at_point(self, point: Tuple[float, float], 
                            ridge_data: List[Dict[str, Any]]) -> float:
        """Sample ridge presence at specific point"""
        x, y = point
        ridge_strength = 0.0
        
        # Find nearest ridge data
        min_distance = float('inf')
        for ridge in ridge_data:
            ridge_center = ridge.get("center_point", (0, 0))
            rx, ry = ridge_center
            
            distance = math.sqrt((x - rx)**2 + (y - ry)**2)
            
            if distance < min_distance:
                min_distance = distance
                # Ridge strength decreases with distance
                ridge_strength = max(0, 1.0 - (distance / 20.0))  # 20 pixel falloff
        
        return ridge_strength
    
    def manual_ridge_count(self, intersections: List[Dict[str, Any]]) -> int:
        """Manual ridge counting (user-assisted)"""
        # Filter intersections by quality
        quality_intersections = [
            inter for inter in intersections 
            if inter["ridge_strength"] > 0.7 and 
               self.counting_parameters["minimum_ridge_width"] <= inter["ridge_width"] <= self.counting_parameters["maximum_ridge_width"]
        ]
        
        return len(quality_intersections)
    
    def trace_line_count(self, intersections: List[Dict[str, Any]], 
                        ridge_data: List[Dict[str, Any]]) -> int:
        """Trace line counting method"""
        # More sophisticated counting that follows ridge traces
        valid_ridges = []
        
        for intersection in intersections:
            if self.validate_ridge_trace(intersection, ridge_data):
                valid_ridges.append(intersection)
        
        return len(valid_ridges)
    
    def automated_ridge_count(self, intersections: List[Dict[str, Any]]) -> int:
        """Automated ridge counting"""
        # Apply filtering criteria
        valid_intersections = []
        
        for intersection in intersections:
            if (intersection["ridge_strength"] >= self.counting_parameters["ridge_threshold"] and
                self.counting_parameters["minimum_ridge_width"] <= intersection["ridge_width"] <= self.counting_parameters["maximum_ridge_width"]):
                valid_intersections.append(intersection)
        
        return len(valid_intersections)
    
    def validate_ridge_trace(self, intersection: Dict[str, Any], 
                           ridge_data: List[Dict[str, Any]]) -> bool:
        """Validate that intersection corresponds to a valid ridge trace"""
        # This would implement ridge tracing validation
        return intersection["ridge_strength"] > 0.6  # Placeholder
    
    def validate_ridge_count(self, count: int, intersections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate ridge count results"""
        validation = {
            "count_reasonable": self.is_count_reasonable(count),
            "intersection_quality": self.assess_intersection_quality(intersections),
            "consistency_check": self.check_count_consistency(count, intersections),
            "confidence_level": self.calculate_count_confidence(count, intersections)
        }
        
        validation["overall_valid"] = all([
            validation["count_reasonable"],
            validation["intersection_quality"] > 0.5,
            validation["consistency_check"],
            validation["confidence_level"] > 0.6
        ])
        
        return validation
    
    def is_count_reasonable(self, count: int) -> bool:
        """Check if ridge count is within reasonable range"""
        return 5 <= count <= 50  # Typical range for fingerprint ridge counts
    
    def assess_intersection_quality(self, intersections: List[Dict[str, Any]]) -> float:
        """Assess quality of ridge intersections"""
        if not intersections:
            return 0.0
        
        quality_scores = [inter["ridge_strength"] for inter in intersections]
        return sum(quality_scores) / len(quality_scores)
    
    def check_count_consistency(self, count: int, intersections: List[Dict[str, Any]]) -> bool:
        """Check consistency between count and intersections"""
        high_quality_intersections = [
            inter for inter in intersections 
            if inter["ridge_strength"] > 0.8
        ]
        
        # Count should be close to high-quality intersections
        tolerance = self.counting_parameters["counting_tolerance"]
        return abs(count - len(high_quality_intersections)) <= tolerance
    
    def calculate_count_confidence(self, count: int, intersections: List[Dict[str, Any]]) -> float:
        """Calculate confidence in ridge count"""
        if not intersections:
            return 0.0
        
        # Factors affecting confidence
        quality_factor = self.assess_intersection_quality(intersections)
        consistency_factor = 1.0 if self.check_count_consistency(count, intersections) else 0.5
        coverage_factor = min(1.0, len(intersections) / max(1, count))
        
        confidence = (quality_factor * 0.4 + consistency_factor * 0.4 + coverage_factor * 0.2)
        
        return confidence
    
    def calculate_counting_quality(self, intersections: List[Dict[str, Any]]) -> float:
        """Calculate overall quality of counting operation"""
        if not intersections:
            return 0.0
        
        # Quality metrics
        strength_scores = [inter["ridge_strength"] for inter in intersections]
        width_scores = [
            1.0 if self.counting_parameters["minimum_ridge_width"] <= inter["ridge_width"] <= self.counting_parameters["maximum_ridge_width"] else 0.5
            for inter in intersections
        ]
        
        avg_strength = sum(strength_scores) / len(strength_scores)
        avg_width_score = sum(width_scores) / len(width_scores)
        
        return (avg_strength + avg_width_score) / 2


@dataclass
class FlowDirection:
    """Ridge flow direction analysis"""
    flow_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    flow_type: FlowType = FlowType.PARALLEL
    flow_vectors: List[Tuple[float, float, float]] = field(default_factory=list)  # (x, y, direction)
    flow_magnitude: float = 0.0
    flow_consistency: float = 0.0
    flow_regions: List[Dict[str, Any]] = field(default_factory=list)
    analysis_parameters: Dict[str, Any] = field(default_factory=dict)
    
    def analyze_ridge_flow(self, ridge_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze ridge flow patterns"""
        analysis_start = datetime.now()
        
        # Extract flow vectors from ridge data
        self.flow_vectors = self.extract_flow_vectors(ridge_data)
        
        # Analyze flow characteristics
        flow_analysis = {
            "dominant_flow": self.determine_dominant_flow(),
            "flow_consistency": self.calculate_flow_consistency(),
            "flow_regions": self.identify_flow_regions(),
            "singular_flow_areas": self.identify_singular_flow_areas(),
            "flow_quality": self.assess_flow_quality()
        }
        
        # Update instance variables
        self.flow_type = flow_analysis["dominant_flow"]
        self.flow_consistency = flow_analysis["flow_consistency"]
        self.flow_regions = flow_analysis["flow_regions"]
        
        flow_analysis["processing_time"] = (datetime.now() - analysis_start).total_seconds()
        flow_analysis["timestamp"] = datetime.now().isoformat()
        
        return flow_analysis
    
    def extract_flow_vectors(self, ridge_data: List[Dict[str, Any]]) -> List[Tuple[float, float, float]]:
        """Extract flow vectors from ridge data"""
        vectors = []
        
        for ridge in ridge_data:
            center_point = ridge.get("center_point", (0, 0))
            direction = ridge.get("direction", 0.0)
            
            x, y = center_point
            vectors.append((x, y, direction))
        
        return vectors
    
    def determine_dominant_flow(self) -> FlowType:
        """Determine dominant flow type"""
        if not self.flow_vectors:
            return FlowType.PARALLEL
        
        # Analyze flow vector directions
        directions = [vector[2] for vector in self.flow_vectors]
        
        # Calculate flow characteristics
        convergence_score = self.calculate_convergence_score(directions)
        circularity_score = self.calculate_circularity_score()
        parallelism_score = self.calculate_parallelism_score(directions)
        
        # Determine flow type based on scores
        if convergence_score > 0.7:
            return FlowType.CONVERGENT
        elif convergence_score < -0.7:
            return FlowType.DIVERGENT
        elif circularity_score > 0.6:
            return FlowType.CIRCULAR
        elif parallelism_score > 0.8:
            return FlowType.PARALLEL
        else:
            return FlowType.RADIAL
    
    def calculate_convergence_score(self, directions: List[float]) -> float:
        """Calculate convergence score for flow directions"""
        if len(directions) < 3:
            return 0.0
        
        # Calculate how much directions point toward/away from center
        center_x = sum(v[0] for v in self.flow_vectors) / len(self.flow_vectors)
        center_y = sum(v[1] for v in self.flow_vectors) / len(self.flow_vectors)
        
        convergence_scores = []
        
        for x, y, direction in self.flow_vectors:
            # Vector from point to center
            to_center = math.atan2(center_y - y, center_x - x)
            
            # Angle difference between ridge direction and direction to center
            angle_diff = abs(direction - to_center)
            if angle_diff > math.pi:
                angle_diff = 2 * math.pi - angle_diff
            
            # Score: 1 for convergent, -1 for divergent, 0 for perpendicular
            score = math.cos(angle_diff)
            convergence_scores.append(score)
        
        return sum(convergence_scores) / len(convergence_scores)
    
    def calculate_circularity_score(self) -> float:
        """Calculate circularity score for flow patterns"""
        if len(self.flow_vectors) < 4:
            return 0.0
        
        # Calculate center point
        center_x = sum(v[0] for v in self.flow_vectors) / len(self.flow_vectors)
        center_y = sum(v[1] for v in self.flow_vectors) / len(self.flow_vectors)
        
        circularity_scores = []
        
        for x, y, direction in self.flow_vectors:
            # Tangent direction for circular flow
            radius_angle = math.atan2(y - center_y, x - center_x)
            tangent_angle = radius_angle + math.pi / 2
            
            # Normalize angles
            tangent_angle = tangent_angle % (2 * math.pi)
            direction_norm = direction % (2 * math.pi)
            
            # Angle difference
            angle_diff = abs(direction_norm - tangent_angle)
            if angle_diff > math.pi:
                angle_diff = 2 * math.pi - angle_diff
            
            # Score based on alignment with tangent
            score = math.cos(angle_diff)
            circularity_scores.append(score)
        
        return sum(circularity_scores) / len(circularity_scores)
    
    def calculate_parallelism_score(self, directions: List[float]) -> float:
        """Calculate parallelism score for flow directions"""
        if len(directions) < 2:
            return 1.0
        
        # Calculate variance in directions
        mean_direction = math.atan2(
            sum(math.sin(d) for d in directions),
            sum(math.cos(d) for d in directions)
        )
        
        angle_differences = []
        for direction in directions:
            diff = abs(direction - mean_direction)
            if diff > math.pi:
                diff = 2 * math.pi - diff
            angle_differences.append(diff)
        
        # Parallelism score (higher = more parallel)
        variance = sum(diff**2 for diff in angle_differences) / len(angle_differences)
        parallelism = math.exp(-variance)  # Exponential decay with variance
        
        return parallelism
    
    def calculate_flow_consistency(self) -> float:
        """Calculate overall flow consistency"""
        if not self.flow_vectors:
            return 0.0
        
        # Consistency based on flow type
        if self.flow_type == FlowType.PARALLEL:
            return self.calculate_parallelism_score([v[2] for v in self.flow_vectors])
        elif self.flow_type == FlowType.CIRCULAR:
            return self.calculate_circularity_score()
        elif self.flow_type in [FlowType.CONVERGENT, FlowType.DIVERGENT]:
            return abs(self.calculate_convergence_score([v[2] for v in self.flow_vectors]))
        else:
            return 0.5  # Default for complex patterns
    
    def identify_flow_regions(self) -> List[Dict[str, Any]]:
        """Identify distinct flow regions"""
        regions = []
        
        # Cluster flow vectors by similarity
        vector_clusters = self.cluster_flow_vectors()
        
        for i, cluster in enumerate(vector_clusters):
            if len(cluster) >= 3:  # Minimum for valid region
                region = {
                    "region_id": i,
                    "flow_type": self.analyze_cluster_flow_type(cluster),
                    "vector_count": len(cluster),
                    "consistency": self.calculate_cluster_consistency(cluster),
                    "center_point": self.calculate_cluster_center(cluster),
                    "area": self.estimate_cluster_area(cluster)
                }
                regions.append(region)
        
        return regions
    
    def cluster_flow_vectors(self) -> List[List[Tuple[float, float, float]]]:
        """Cluster flow vectors by spatial and directional similarity"""
        # Simple clustering based on spatial proximity and direction similarity
        clusters = []
        unclustered = self.flow_vectors.copy()
        
        while unclustered:
            # Start new cluster with first unclustered vector
            seed = unclustered.pop(0)
            cluster = [seed]
            
            # Find similar vectors
            i = 0
            while i < len(unclustered):
                vector = unclustered[i]
                
                if self.vectors_similar(seed, vector):
                    cluster.append(vector)
                    unclustered.pop(i)
                else:
                    i += 1
            
            clusters.append(cluster)
        
        return clusters
    
    def vectors_similar(self, v1: Tuple[float, float, float], 
                       v2: Tuple[float, float, float]) -> bool:
        """Check if two flow vectors are similar"""
        x1, y1, d1 = v1
        x2, y2, d2 = v2
        
        # Spatial proximity
        spatial_distance = math.sqrt((x1 - x2)**2 + (y1 - y2)**2)
        
        # Directional similarity
        angle_diff = abs(d1 - d2)
        if angle_diff > math.pi:
            angle_diff = 2 * math.pi - angle_diff
        
        # Similarity criteria
        return spatial_distance < 50 and angle_diff < math.pi / 4  # 45 degrees
    
    def analyze_cluster_flow_type(self, cluster: List[Tuple[float, float, float]]) -> FlowType:
        """Analyze flow type for a cluster of vectors"""
        # Simplified analysis for cluster
        directions = [v[2] for v in cluster]
        
        parallelism = self.calculate_parallelism_score(directions)
        
        if parallelism > 0.8:
            return FlowType.PARALLEL
        else:
            return FlowType.RADIAL  # Default for non-parallel clusters
    
    def calculate_cluster_consistency(self, cluster: List[Tuple[float, float, float]]) -> float:
        """Calculate consistency within a cluster"""
        if len(cluster) < 2:
            return 1.0
        
        directions = [v[2] for v in cluster]
        return self.calculate_parallelism_score(directions)
    
    def calculate_cluster_center(self, cluster: List[Tuple[float, float, float]]) -> Tuple[float, float]:
        """Calculate center point of cluster"""
        x_coords = [v[0] for v in cluster]
        y_coords = [v[1] for v in cluster]
        
        center_x = sum(x_coords) / len(x_coords)
        center_y = sum(y_coords) / len(y_coords)
        
        return (center_x, center_y)
    
    def estimate_cluster_area(self, cluster: List[Tuple[float, float, float]]) -> float:
        """Estimate area covered by cluster"""
        if len(cluster) < 3:
            return 0.0
        
        x_coords = [v[0] for v in cluster]
        y_coords = [v[1] for v in cluster]
        
        # Simple bounding box area
        width = max(x_coords) - min(x_coords)
        height = max(y_coords) - min(y_coords)
        
        return width * height
    
    def identify_singular_flow_areas(self) -> List[Dict[str, Any]]:
        """Identify areas with singular flow patterns"""
        singular_areas = []
        
        # Look for areas with high convergence/divergence
        for region in self.flow_regions:
            if region["consistency"] < 0.5:  # Low consistency indicates singular behavior
                singular_areas.append({
                    "region_id": region["region_id"],
                    "singular_type": "flow_disruption",
                    "center_point": region["center_point"],
                    "disruption_level": 1.0 - region["consistency"]
                })
        
        return singular_areas
    
    def assess_flow_quality(self) -> Dict[str, float]:
        """Assess quality of flow analysis"""
        quality_metrics = {
            "vector_density": len(self.flow_vectors) / 1000.0,  # Normalize by area
            "flow_consistency": self.flow_consistency,
            "region_definition": len(self.flow_regions) / 5.0,  # Normalize by expected regions
            "singular_clarity": self.assess_singular_clarity()
        }
        
        # Overall quality score
        quality_metrics["overall_quality"] = sum(quality_metrics.values()) / len(quality_metrics)
        
        return quality_metrics
    
    def assess_singular_clarity(self) -> float:
        """Assess clarity of singular flow areas"""
        singular_areas = self.identify_singular_flow_areas()
        
        if not singular_areas:
            return 1.0  # No singular areas = clear flow
        
        # Clarity based on disruption levels
        disruption_levels = [area["disruption_level"] for area in singular_areas]
        avg_disruption = sum(disruption_levels) / len(disruption_levels)
        
        # Higher disruption = lower clarity
        clarity = 1.0 - avg_disruption
        
        return max(0.0, clarity)


@dataclass
class GeometricAnalysis:
    """Geometric analysis of fingerprint patterns"""
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    geometry_type: GeometryType = GeometryType.ANGULAR
    geometric_features: Dict[str, Any] = field(default_factory=dict)
    measurements: List[Dict[str, Any]] = field(default_factory=list)
    analysis_level: AnalysisLevel = AnalysisLevel.DETAILED
    
    def perform_geometric_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Perform comprehensive geometric analysis"""
        analysis_results = {
            "angular_analysis": self.angular_analysis(fingerprint),
            "distance_analysis": self.distance_analysis(fingerprint),
            "curvature_analysis": self.curvature_analysis(fingerprint),
            "symmetry_analysis": self.symmetry_analysis(fingerprint),
            "proportional_analysis": self.proportional_analysis(fingerprint)
        }
        
        # Calculate overall geometric complexity
        analysis_results["pattern_complexity"] = self.assess_pattern_complexity(analysis_results)
        
        return analysis_results
    
    def angular_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze angular relationships in fingerprint"""
        angular_features = {
            "minutiae_angles": self.analyze_minutiae_angles(fingerprint),
            "ridge_angles": self.analyze_ridge_angles(fingerprint),
            "pattern_angles": self.analyze_pattern_angles(fingerprint)
        }
        
        return angular_features
    
    def distance_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze distance relationships in fingerprint"""
        distance_features = {
            "minutiae_distances": self.analyze_minutiae_distances(fingerprint),
            "singular_point_distances": self.analyze_singular_distances(fingerprint),
            "ridge_spacing": self.analyze_ridge_spacing(fingerprint)
        }
        
        return distance_features
    
    def curvature_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze curvature characteristics"""
        curvature_features = {
            "ridge_curvature": self.analyze_ridge_curvature(fingerprint),
            "pattern_curvature": self.analyze_pattern_curvature(fingerprint),
            "local_curvature": self.analyze_local_curvature(fingerprint)
        }
        
        return curvature_features
    
    def symmetry_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze symmetry characteristics"""
        symmetry_features = {
            "bilateral_symmetry": self.analyze_bilateral_symmetry(fingerprint),
            "radial_symmetry": self.analyze_radial_symmetry(fingerprint),
            "pattern_symmetry": self.analyze_pattern_symmetry(fingerprint)
        }
        
        return symmetry_features
    
    def proportional_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze proportional relationships"""
        proportional_features = {
            "golden_ratio": self.analyze_golden_ratio(fingerprint),
            "aspect_ratios": self.analyze_aspect_ratios(fingerprint),
            "scaling_relationships": self.analyze_scaling_relationships(fingerprint)
        }
        
        return proportional_features
    
    # Placeholder implementations for analysis methods
    def analyze_minutiae_angles(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze angles between minutiae points"""
        return {"average_angle": 45.0, "angle_variance": 15.0}
    
    def analyze_ridge_angles(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze ridge direction angles"""
        return {"dominant_angle": 90.0, "angle_spread": 30.0}
    
    def analyze_pattern_angles(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze pattern-specific angles"""
        return {"pattern_orientation": 0.0, "symmetry_angle": 180.0}
    
    def analyze_minutiae_distances(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze distances between minutiae"""
        return {"average_distance": 25.0, "distance_variance": 8.0}
    
    def analyze_singular_distances(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze distances to singular points"""
        return {"core_distance": 50.0, "delta_distance": 75.0}
    
    def analyze_ridge_spacing(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze ridge-to-ridge spacing"""
        return {"average_spacing": 12.0, "spacing_variance": 3.0}
    
    def analyze_ridge_curvature(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze ridge curvature"""
        return {"average_curvature": 0.05, "max_curvature": 0.2}
    
    def analyze_pattern_curvature(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze overall pattern curvature"""
        return {"pattern_curvature": 0.1, "curvature_consistency": 0.8}
    
    def analyze_local_curvature(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze local curvature variations"""
        return {"local_variance": 0.03, "curvature_gradient": 0.02}
    
    def analyze_bilateral_symmetry(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze bilateral symmetry"""
        return {"symmetry_score": 0.7, "symmetry_axis": 90.0}
    
    def analyze_radial_symmetry(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze radial symmetry"""
        return {"radial_score": 0.4, "symmetry_order": 2}
    
    def analyze_pattern_symmetry(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze pattern-specific symmetry"""
        return {"pattern_symmetry": 0.6, "symmetry_type": "bilateral"}
    
    def analyze_golden_ratio(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze golden ratio relationships"""
        return {"golden_ratio_present": False, "ratio_deviation": 0.2}
    
    def analyze_aspect_ratios(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze aspect ratios"""
        return {"width_height_ratio": 1.2, "pattern_aspect_ratio": 1.1}
    
    def analyze_scaling_relationships(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Analyze scaling relationships"""
        return {"scale_factor": 1.0, "scale_consistency": 0.9}
    
    def assess_pattern_complexity(self, analysis_results: Dict[str, Any]) -> PatternComplexity:
        """Assess overall pattern complexity"""
        # Simple complexity assessment based on analysis results
        complexity_factors = [
            analysis_results.get("angular_analysis", {}).get("angle_variance", 0) / 45.0,
            analysis_results.get("curvature_analysis", {}).get("local_variance", 0) * 10,
            1.0 - analysis_results.get("symmetry_analysis", {}).get("symmetry_score", 0.5)
        ]
        
        avg_complexity = sum(complexity_factors) / len(complexity_factors)
        
        if avg_complexity >= 0.8:
            return PatternComplexity.HIGHLY_COMPLEX
        elif avg_complexity >= 0.6:
            return PatternComplexity.COMPLEX
        elif avg_complexity >= 0.4:
            return PatternComplexity.MODERATE
        else:
            return PatternComplexity.SIMPLE


@dataclass
class PatternAnalyzer:
    """Comprehensive pattern analysis orchestrator"""
    analyzer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analysis_level: AnalysisLevel = AnalysisLevel.DETAILED
    singular_detector: Optional[SingularPoint] = None
    ridge_counter: Optional[RidgeCounter] = None
    flow_analyzer: Optional[FlowDirection] = None
    geometric_analyzer: Optional[GeometricAnalysis] = None
    analysis_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize analyzers"""
        self.ridge_counter = RidgeCounter()
        self.flow_analyzer = FlowDirection()
        self.geometric_analyzer = GeometricAnalysis(analysis_level=self.analysis_level)
    
    def comprehensive_pattern_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Perform comprehensive pattern analysis"""
        analysis_start = datetime.now()
        
        # Extract ridge data
        ridge_data = self.extract_ridge_data(fingerprint)
        
        # Perform different types of analysis
        analysis_results = {
            "singular_point_analysis": self.analyze_singular_points(fingerprint, ridge_data),
            "ridge_counting_analysis": self.perform_ridge_counting(fingerprint, ridge_data),
            "flow_direction_analysis": self.analyze_flow_directions(ridge_data),
            "geometric_analysis": self.perform_geometric_analysis(fingerprint),
            "pattern_classification": self.classify_pattern_features(fingerprint),
            "quality_assessment": self.assess_analysis_quality(fingerprint)
        }
        
        # Calculate processing time
        processing_time = (datetime.now() - analysis_start).total_seconds()
        
        # Compile comprehensive result
        comprehensive_result = {
            "analysis_id": str(uuid.uuid4()),
            "fingerprint_id": fingerprint.fingerprint_id,
            "analysis_level": self.analysis_level.value,
            "processing_time": processing_time,
            "timestamp": datetime.now().isoformat(),
            "analysis_results": analysis_results,
            "overall_assessment": self.generate_overall_assessment(analysis_results)
        }
        
        # Store in history
        self.analysis_history.append(comprehensive_result)
        
        return comprehensive_result
    
    def extract_ridge_data(self, fingerprint: FingerprintCore) -> List[Dict[str, Any]]:
        """Extract ridge data for analysis"""
        # This would extract detailed ridge information from the fingerprint
        ridge_data = []
        
        # Placeholder implementation
        for i in range(20):  # Simulate ridge data
            ridge_data.append({
                "ridge_id": i,
                "center_point": (100 + i * 10, 100 + i * 5),
                "direction": i * 15.0,
                "spacing": 10.0 + (i % 3),
                "curvature": 0.05 * (i % 4),
                "strength": 0.8 + 0.1 * (i % 3)
            })
        
        return ridge_data
    
    def analyze_singular_points(self, fingerprint: FingerprintCore, 
                              ridge_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze singular points in pattern"""
        if not fingerprint.ridge_pattern or not fingerprint.ridge_pattern.singular_points:
            return {"singular_points": [], "analysis_quality": 0.0}
        
        singular_analysis = {
            "singular_points": [],
            "total_cores": 0,
            "total_deltas": 0,
            "singular_point_quality": 0.0,
            "pattern_consistency": 0.0
        }
        
        # Analyze each singular point
        for sp_data in fingerprint.ridge_pattern.singular_points:
            singular_point = SingularPoint(
                singular_type=SingularType(sp_data.get("type", "core")),
                x_coordinate=sp_data.get("location", (0, 0))[0],
                y_coordinate=sp_data.get("location", (0, 0))[1],
                confidence=sp_data.get("confidence", 0.5)
            )
            
            # Analyze singular point
            sp_analysis = singular_point.analyze_ridge_pattern()
            
            singular_analysis["singular_points"].append({
                "singular_point": singular_point,
                "analysis": sp_analysis
            })
            
            # Count types
            if singular_point.singular_type == SingularType.CORE:
                singular_analysis["total_cores"] += 1
            elif singular_point.singular_type == SingularType.DELTA:
                singular_analysis["total_deltas"] += 1
        
        return singular_analysis
    
    def perform_ridge_counting(self, fingerprint: FingerprintCore, 
                             ridge_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform ridge counting analysis"""
        counting_results = []
        
        # Define reference points for counting
        reference_points = [
            ((50, 50), (150, 150)),
            ((100, 50), (100, 150)),
            ((50, 100), (150, 100))
        ]
        
        for point_a, point_b in reference_points:
            count_result = self.ridge_counter.count_ridges_between_points(
                point_a, point_b, ridge_data
            )
            counting_results.append(count_result)
        
        # Analyze counting consistency
        ridge_counts = [result["ridge_count"] for result in counting_results]
        
        counting_analysis = {
            "counting_results": counting_results,
            "average_ridge_count": sum(ridge_counts) / len(ridge_counts),
            "ridge_count_variance": self.calculate_variance(ridge_counts),
            "counting_consistency": self.assess_counting_consistency(counting_results),
            "overall_counting_quality": self.assess_overall_counting_quality(counting_results)
        }
        
        return counting_analysis
    
    def analyze_flow_directions(self, ridge_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze ridge flow directions"""
        return self.flow_analyzer.analyze_ridge_flow(ridge_data)
    
    def perform_geometric_analysis(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Perform geometric analysis"""
        return self.geometric_analyzer.perform_geometric_analysis(fingerprint)
    
    def classify_pattern_features(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Classify pattern features"""
        classification = {
            "primary_pattern": fingerprint.ridge_pattern.pattern_type.value if fingerprint.ridge_pattern else "unknown",
            "pattern_confidence": 0.8,  # Placeholder
            "secondary_features": self.identify_secondary_features(fingerprint),
            "unique_characteristics": self.identify_unique_characteristics(fingerprint)
        }
        
        return classification
    
    def assess_analysis_quality(self, fingerprint: FingerprintCore) -> Dict[str, Any]:
        """Assess quality of analysis"""
        quality_assessment = {
            "input_quality": fingerprint.get_image_quality_score(),
            "analysis_completeness": self.assess_analysis_completeness(),
            "reliability_score": self.calculate_reliability_score(fingerprint),
            "confidence_level": self.calculate_analysis_confidence()
        }
        
        quality_assessment["overall_quality"] = sum(quality_assessment.values()) / len(quality_assessment)
        
        return quality_assessment
    
    def generate_overall_assessment(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall assessment of pattern analysis"""
        assessment = {
            "pattern_complexity": self.assess_overall_complexity(analysis_results),
            "analysis_confidence": self.calculate_overall_confidence(analysis_results),
            "distinctive_features": self.summarize_distinctive_features(analysis_results),
            "recommendations": self.generate_analysis_recommendations(analysis_results)
        }
        
        return assessment
    
    # Helper methods (placeholder implementations)
    def calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of values"""
        if len(values) < 2:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean)**2 for x in values) / len(values)
        return variance
    
    def assess_counting_consistency(self, results: List[Dict[str, Any]]) -> float:
        """Assess consistency of ridge counting results"""
        if not results:
            return 0.0
        
        quality_scores = [result.get("quality_score", 0.5) for result in results]
        return sum(quality_scores) / len(quality_scores)
    
    def assess_overall_counting_quality(self, results: List[Dict[str, Any]]) -> float:
        """Assess overall quality of counting analysis"""
        return 0.8  # Placeholder
    
    def identify_secondary_features(self, fingerprint: FingerprintCore) -> List[str]:
        """Identify secondary pattern features"""
        return ["ridge_bifurcations", "ridge_endings"]  # Placeholder
    
    def identify_unique_characteristics(self, fingerprint: FingerprintCore) -> List[str]:
        """Identify unique characteristics"""
        return ["unusual_ridge_flow", "distinctive_minutiae_cluster"]  # Placeholder
    
    def assess_analysis_completeness(self) -> float:
        """Assess completeness of analysis"""
        return 0.9  # Placeholder
    
    def calculate_reliability_score(self, fingerprint: FingerprintCore) -> float:
        """Calculate reliability score"""
        return 0.85  # Placeholder
    
    def calculate_analysis_confidence(self) -> float:
        """Calculate analysis confidence"""
        return 0.8  # Placeholder
    
    def assess_overall_complexity(self, analysis_results: Dict[str, Any]) -> PatternComplexity:
        """Assess overall pattern complexity"""
        return PatternComplexity.MODERATE  # Placeholder
    
    def calculate_overall_confidence(self, analysis_results: Dict[str, Any]) -> float:
        """Calculate overall analysis confidence"""
        return 0.82  # Placeholder
    
    def summarize_distinctive_features(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Summarize distinctive features found"""
        return ["high_ridge_density", "complex_flow_pattern"]  # Placeholder
    
    def generate_analysis_recommendations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Generate analysis recommendations"""
        return ["enhance_image_quality", "verify_singular_points"]  # Placeholder


# Utility functions for pattern analysis

def analyze_patterns(fingerprint: FingerprintCore, 
                    analysis_level: AnalysisLevel = AnalysisLevel.DETAILED) -> Dict[str, Any]:
    """Analyze fingerprint patterns"""
    analyzer = PatternAnalyzer(analysis_level=analysis_level)
    return analyzer.comprehensive_pattern_analysis(fingerprint)


def detect_singular_points(fingerprint: FingerprintCore) -> List[SingularPoint]:
    """Detect singular points in fingerprint"""
    analyzer = PatternAnalyzer()
    ridge_data = analyzer.extract_ridge_data(fingerprint)
    
    singular_analysis = analyzer.analyze_singular_points(fingerprint, ridge_data)
    
    return [sp_data["singular_point"] for sp_data in singular_analysis["singular_points"]]


def count_ridges(fingerprint: FingerprintCore, point_a: Tuple[float, float], 
                point_b: Tuple[float, float]) -> Dict[str, Any]:
    """Count ridges between two points"""
    counter = RidgeCounter()
    analyzer = PatternAnalyzer()
    
    ridge_data = analyzer.extract_ridge_data(fingerprint)
    
    return counter.count_ridges_between_points(point_a, point_b, ridge_data)
"""
Blood Spatter Analysis Module
Comprehensive blood pattern analysis for crime scene reconstruction.

This module provides specialized analysis for:
- Blood spatter pattern classification and interpretation
- Impact angle calculations from bloodstain morphology
- Area of origin determination for blood sources
- Cast-off pattern analysis from weapons
- Blood flow and directionality analysis
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from enum import Enum
import math
import uuid

from .scene_framework import (
    SceneReconstructionFramework, Point3D, Vector3D, EvidenceItem, 
    ReconstructionResult, AnalysisType, ReconstructionMethod
)


class BloodstainType(Enum):
    """Classification of bloodstain types"""
    PASSIVE_DROPS = "passive_drops"
    IMPACT_SPATTER = "impact_spatter"
    CAST_OFF = "cast_off"
    ARTERIAL_SPURTING = "arterial_spurting"
    CONTACT_BLEEDING = "contact_bleeding"
    FLOW_PATTERNS = "flow_patterns"
    POOLS = "pools"
    SATURATION_STAINS = "saturation_stains"
    WIPES = "wipes"
    SWIPES = "swipes"


class ImpactVelocity(Enum):
    """Blood spatter velocity classifications"""
    LOW_VELOCITY = "low_velocity"      # < 5 ft/s (gravity, dripping)
    MEDIUM_VELOCITY = "medium_velocity"  # 5-25 ft/s (blunt force)
    HIGH_VELOCITY = "high_velocity"    # > 25 ft/s (gunshot, explosion)


class SpatterMechanism(Enum):
    """Mechanisms that create blood spatter"""
    BLUNT_FORCE_TRAUMA = "blunt_force_trauma"
    GUNSHOT = "gunshot"
    STABBING = "stabbing"
    BEATING = "beating"
    CAST_OFF_WEAPON = "cast_off_weapon"
    ARTERIAL_DAMAGE = "arterial_damage"
    CONTACT_TRANSFER = "contact_transfer"


@dataclass
class BloodstainMeasurement:
    """Individual bloodstain measurements and characteristics"""
    stain_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    location: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    
    # Morphological measurements
    length: float = 0.0  # mm
    width: float = 0.0   # mm
    area: float = 0.0    # mm²
    
    # Shape characteristics
    aspect_ratio: float = 1.0  # length/width
    circular_ratio: float = 1.0  # 4πA/P²
    directionality_angle: float = 0.0  # degrees from reference
    
    # Impact characteristics
    impact_angle: Optional[float] = None  # degrees from surface
    parent_drop_diameter: Optional[float] = None  # mm
    
    # Classification
    stain_type: BloodstainType = BloodstainType.PASSIVE_DROPS
    quality_rating: str = "good"  # excellent, good, fair, poor
    
    # Additional features
    satellite_spatter: bool = False
    spines: int = 0
    scalloped_edges: bool = False
    notes: str = ""


@dataclass
class SpatterPattern:
    """Collection of related bloodstains forming a pattern"""
    pattern_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pattern_type: BloodstainType
    mechanism: SpatterMechanism
    
    # Pattern characteristics
    stains: List[BloodstainMeasurement] = field(default_factory=list)
    pattern_density: float = 0.0  # stains per unit area
    size_distribution: Dict[str, float] = field(default_factory=dict)
    
    # Directionality analysis
    convergence_point: Optional[Point3D] = None
    area_of_origin: Optional[Point3D] = None
    direction_vector: Optional[Vector3D] = None
    
    # Impact analysis
    estimated_velocity: ImpactVelocity = ImpactVelocity.LOW_VELOCITY
    impact_angles: List[float] = field(default_factory=list)
    
    # Source characteristics
    estimated_height: Optional[float] = None  # cm above surface
    estimated_volume: Optional[float] = None  # mL
    
    # Quality and reliability
    pattern_quality: str = "good"
    confidence_level: float = 0.8
    limitations: List[str] = field(default_factory=list)


@dataclass
class AreaOfOrigin:
    """Three-dimensional area of origin calculation"""
    origin_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    center_point: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    
    # Uncertainty ellipsoid
    x_uncertainty: float = 0.0  # cm
    y_uncertainty: float = 0.0  # cm
    z_uncertainty: float = 0.0  # cm
    
    # Contributing stains
    contributing_stains: List[str] = field(default_factory=list)
    calculation_method: str = "tangent_method"
    
    # Quality metrics
    convergence_quality: float = 0.8
    stain_count: int = 0
    average_impact_angle: float = 0.0
    
    # Statistical analysis
    standard_deviation: float = 0.0
    confidence_interval: Tuple[float, float] = (0.0, 0.0)


@dataclass
class BloodFlowAnalysis:
    """Analysis of blood flow patterns"""
    flow_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    flow_type: str = "gravity_flow"
    
    # Flow characteristics
    start_point: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    end_point: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    flow_direction: Vector3D = field(default_factory=lambda: Vector3D(Point3D(0,0,0), Point3D(1,0,0)))
    
    # Flow properties
    flow_length: float = 0.0  # cm
    flow_width: float = 0.0   # cm
    volume_estimate: float = 0.0  # mL
    
    # Temporal analysis
    flow_rate: Optional[float] = None  # mL/s
    estimated_duration: Optional[float] = None  # seconds
    
    # Environmental factors
    surface_angle: float = 0.0  # degrees from horizontal
    surface_texture: str = "smooth"
    absorption_factor: float = 0.1  # 0-1 scale


@dataclass
class BloodSpatterResult(ReconstructionResult):
    """Specialized blood spatter analysis results"""
    spatter_patterns: List[SpatterPattern] = field(default_factory=list)
    areas_of_origin: List[AreaOfOrigin] = field(default_factory=list)
    flow_analyses: List[BloodFlowAnalysis] = field(default_factory=list)
    
    # Overall scene assessment
    primary_bloodshed_location: Optional[Point3D] = None
    estimated_blood_volume: float = 0.0  # mL
    sequence_of_events: List[str] = field(default_factory=list)
    
    # Environmental factors
    environmental_conditions: Dict[str, str] = field(default_factory=dict)
    surface_interactions: List[str] = field(default_factory=list)


class BloodSpatterAnalyzer:
    """
    Comprehensive blood spatter pattern analysis system
    """
    
    def __init__(self, scene_framework: SceneReconstructionFramework):
        self.scene_framework = scene_framework
        self.analyzer_name = "BloodSpatterAnalyzer"
        
        # Analysis databases
        self.bloodstain_measurements: Dict[str, BloodstainMeasurement] = {}
        self.spatter_patterns: Dict[str, SpatterPattern] = {}
        self.analysis_results: Dict[str, BloodSpatterResult] = {}
        
        # Reference data
        self.velocity_thresholds = {
            ImpactVelocity.LOW_VELOCITY: (0, 1.5),      # m/s
            ImpactVelocity.MEDIUM_VELOCITY: (1.5, 7.6),  # m/s
            ImpactVelocity.HIGH_VELOCITY: (7.6, 100)     # m/s
        }
        
        self.size_velocity_correlation = {
            ImpactVelocity.LOW_VELOCITY: (3.0, 8.0),     # mm diameter
            ImpactVelocity.MEDIUM_VELOCITY: (1.0, 4.0),   # mm diameter
            ImpactVelocity.HIGH_VELOCITY: (0.1, 2.0)      # mm diameter
        }
        
    def analyze_bloodstain_pattern(self, pattern_data: Dict[str, Any]) -> str:
        """
        Analyze blood spatter pattern
        
        Args:
            pattern_data: Pattern analysis parameters
            
        Returns:
            str: Analysis result ID
        """
        # Create spatter pattern analysis
        pattern = SpatterPattern(
            pattern_type=BloodstainType(pattern_data.get('pattern_type', 'impact_spatter')),
            mechanism=SpatterMechanism(pattern_data.get('mechanism', 'blunt_force_trauma'))
        )
        
        # Process individual stain measurements
        stain_data_list = pattern_data.get('stains', [])
        for stain_data in stain_data_list:
            stain = self._process_bloodstain_measurement(stain_data)
            pattern.stains.append(stain)
            self.bloodstain_measurements[stain.stain_id] = stain
            
        # Perform pattern analysis
        pattern = self._analyze_spatter_characteristics(pattern)
        pattern = self._calculate_directionality(pattern)
        pattern = self._estimate_impact_velocity(pattern)
        
        # Store pattern
        self.spatter_patterns[pattern.pattern_id] = pattern
        
        return pattern.pattern_id
    
    def calculate_area_of_origin(self, pattern_id: str, 
                               calculation_method: str = "tangent_method") -> str:
        """
        Calculate three-dimensional area of origin
        
        Args:
            pattern_id: Spatter pattern to analyze
            calculation_method: Calculation method to use
            
        Returns:
            str: Area of origin ID
        """
        if pattern_id not in self.spatter_patterns:
            raise ValueError(f"Pattern {pattern_id} not found")
            
        pattern = self.spatter_patterns[pattern_id]
        
        # Filter suitable stains for area of origin calculation
        suitable_stains = [
            stain for stain in pattern.stains
            if (stain.impact_angle is not None and 
                stain.quality_rating in ['excellent', 'good'] and
                stain.stain_type == BloodstainType.IMPACT_SPATTER)
        ]
        
        if len(suitable_stains) < 3:
            raise ValueError("Insufficient suitable stains for area of origin calculation")
            
        # Calculate area of origin based on method
        if calculation_method == "tangent_method":
            origin = self._calculate_tangent_method(suitable_stains)
        elif calculation_method == "stringing_method":
            origin = self._calculate_stringing_method(suitable_stains)
        else:
            raise ValueError(f"Unknown calculation method: {calculation_method}")
            
        origin.calculation_method = calculation_method
        origin.contributing_stains = [stain.stain_id for stain in suitable_stains]
        origin.stain_count = len(suitable_stains)
        
        # Calculate quality metrics
        origin = self._assess_origin_quality(origin, suitable_stains)
        
        return origin.origin_id
    
    def analyze_cast_off_pattern(self, pattern_data: Dict[str, Any]) -> str:
        """
        Analyze cast-off blood pattern from weapon
        
        Args:
            pattern_data: Cast-off pattern data
            
        Returns:
            str: Analysis result ID
        """
        pattern = SpatterPattern(
            pattern_type=BloodstainType.CAST_OFF,
            mechanism=SpatterMechanism.CAST_OFF_WEAPON
        )
        
        # Process cast-off specific characteristics
        stain_data_list = pattern_data.get('stains', [])
        for stain_data in stain_data_list:
            stain = self._process_bloodstain_measurement(stain_data)
            stain.stain_type = BloodstainType.CAST_OFF
            pattern.stains.append(stain)
            
        # Analyze cast-off characteristics
        pattern = self._analyze_cast_off_characteristics(pattern)
        
        # Estimate weapon characteristics
        weapon_analysis = self._estimate_weapon_characteristics(pattern)
        pattern.limitations.extend(weapon_analysis.get('limitations', []))
        
        self.spatter_patterns[pattern.pattern_id] = pattern
        
        return pattern.pattern_id
    
    def analyze_blood_flow(self, flow_data: Dict[str, Any]) -> str:
        """
        Analyze blood flow patterns
        
        Args:
            flow_data: Blood flow characteristics
            
        Returns:
            str: Flow analysis ID
        """
        flow = BloodFlowAnalysis(
            flow_type=flow_data.get('flow_type', 'gravity_flow'),
            start_point=Point3D(
                flow_data.get('start_x', 0),
                flow_data.get('start_y', 0),
                flow_data.get('start_z', 0)
            ),
            end_point=Point3D(
                flow_data.get('end_x', 0),
                flow_data.get('end_y', 0),
                flow_data.get('end_z', 0)
            ),
            surface_angle=flow_data.get('surface_angle', 0.0),
            surface_texture=flow_data.get('surface_texture', 'smooth')
        )
        
        # Calculate flow characteristics
        flow.flow_direction = Vector3D(flow.start_point, flow.end_point)
        flow.flow_length = flow.start_point.distance_to(flow.end_point) * 100  # Convert to cm
        
        # Estimate flow properties
        flow = self._analyze_flow_characteristics(flow, flow_data)
        
        return flow.flow_id
    
    def generate_comprehensive_analysis(self, case_parameters: Dict[str, Any]) -> str:
        """
        Generate comprehensive blood spatter analysis
        
        Args:
            case_parameters: Analysis parameters
            
        Returns:
            str: Comprehensive result ID
        """
        result = BloodSpatterResult(
            analysis_type=AnalysisType.BLOOD_SPATTER,
            method_used=ReconstructionMethod.MANUAL_MEASUREMENT,
            analyst=case_parameters.get('analyst', 'Blood Pattern Analyst'),
            software_used=case_parameters.get('software', 'Blood Spatter Analysis System')
        )
        
        # Compile all patterns
        result.spatter_patterns = list(self.spatter_patterns.values())
        
        # Calculate all areas of origin
        for pattern_id in self.spatter_patterns.keys():
            try:
                origin_id = self.calculate_area_of_origin(pattern_id)
                # Add to results (simplified for demo)
            except ValueError as e:
                result.limitations.append(f"Could not calculate origin for pattern {pattern_id}: {e}")
                
        # Analyze overall scene
        result = self._analyze_overall_scene(result)
        
        # Generate sequence of events
        result.sequence_of_events = self._reconstruct_blood_events(result)
        
        # Compile findings and conclusions
        result.findings = self._compile_blood_findings(result)
        result.conclusions = self._generate_blood_conclusions(result)
        
        self.analysis_results[result.analysis_id] = result
        
        return result.analysis_id
    
    def _process_bloodstain_measurement(self, stain_data: Dict[str, Any]) -> BloodstainMeasurement:
        """Process individual bloodstain measurement"""
        
        stain = BloodstainMeasurement(
            location=Point3D(
                stain_data.get('x', 0),
                stain_data.get('y', 0),
                stain_data.get('z', 0)
            ),
            length=stain_data.get('length', 0.0),
            width=stain_data.get('width', 0.0),
            directionality_angle=stain_data.get('angle', 0.0),
            quality_rating=stain_data.get('quality', 'good')
        )
        
        # Calculate derived measurements
        if stain.length > 0 and stain.width > 0:
            stain.aspect_ratio = stain.length / stain.width
            stain.area = math.pi * (stain.length / 2) * (stain.width / 2)  # Ellipse approximation
            
            # Calculate impact angle using trigonometry
            if stain.aspect_ratio > 1.0:
                stain.impact_angle = math.degrees(math.asin(1.0 / stain.aspect_ratio))
            else:
                stain.impact_angle = 90.0  # Perpendicular impact
                
            # Estimate parent drop diameter
            stain.parent_drop_diameter = self._estimate_parent_drop_size(stain)
            
        # Classify stain features
        stain = self._classify_stain_features(stain, stain_data)
        
        return stain
    
    def _analyze_spatter_characteristics(self, pattern: SpatterPattern) -> SpatterPattern:
        """Analyze overall spatter pattern characteristics"""
        
        if not pattern.stains:
            return pattern
            
        # Calculate pattern density (simplified)
        total_area = 1.0  # m² - would be calculated from actual pattern area
        pattern.pattern_density = len(pattern.stains) / total_area
        
        # Size distribution analysis
        sizes = [stain.length for stain in pattern.stains if stain.length > 0]
        
        if sizes:
            pattern.size_distribution = {
                'mean_size': sum(sizes) / len(sizes),
                'min_size': min(sizes),
                'max_size': max(sizes),
                'size_range': max(sizes) - min(sizes)
            }
            
        # Collect impact angles
        pattern.impact_angles = [
            stain.impact_angle for stain in pattern.stains 
            if stain.impact_angle is not None
        ]
        
        return pattern
    
    def _calculate_directionality(self, pattern: SpatterPattern) -> SpatterPattern:
        """Calculate pattern directionality and convergence"""
        
        directional_stains = [
            stain for stain in pattern.stains
            if stain.impact_angle is not None and stain.quality_rating in ['excellent', 'good']
        ]
        
        if len(directional_stains) >= 3:
            # Simplified convergence calculation
            # In practice, would use more sophisticated string method or tangent method
            
            x_coords = [stain.location.x for stain in directional_stains]
            y_coords = [stain.location.y for stain in directional_stains]
            
            # Estimate convergence point (simplified)
            convergence_x = sum(x_coords) / len(x_coords)
            convergence_y = sum(y_coords) / len(y_coords)
            
            pattern.convergence_point = Point3D(convergence_x, convergence_y, 0)
            
            # Calculate direction vector
            if pattern.convergence_point:
                # Use first stain as reference for direction
                ref_stain = directional_stains[0]
                pattern.direction_vector = Vector3D(
                    pattern.convergence_point,
                    ref_stain.location
                )
                
        return pattern
    
    def _estimate_impact_velocity(self, pattern: SpatterPattern) -> SpatterPattern:
        """Estimate impact velocity based on stain characteristics"""
        
        if not pattern.stains:
            return pattern
            
        # Analyze size distribution for velocity estimation
        sizes = [stain.length for stain in pattern.stains if stain.length > 0]
        
        if sizes:
            avg_size = sum(sizes) / len(sizes)
            
            # Classify velocity based on average size
            if avg_size >= 3.0:
                pattern.estimated_velocity = ImpactVelocity.LOW_VELOCITY
            elif avg_size >= 1.0:
                pattern.estimated_velocity = ImpactVelocity.MEDIUM_VELOCITY
            else:
                pattern.estimated_velocity = ImpactVelocity.HIGH_VELOCITY
                
        return pattern
    
    def _calculate_tangent_method(self, stains: List[BloodstainMeasurement]) -> AreaOfOrigin:
        """Calculate area of origin using tangent method"""
        
        origin = AreaOfOrigin()
        
        # Simplified tangent method calculation
        x_origins = []
        y_origins = []
        z_origins = []
        
        for stain in stains:
            if stain.impact_angle is not None:
                # Calculate trajectory line using impact angle
                angle_rad = math.radians(stain.impact_angle)
                
                # Project backward to estimate origin height
                horizontal_distance = 1.0  # Assume 1m horizontal distance
                height = horizontal_distance * math.tan(angle_rad)
                
                x_origins.append(stain.location.x)
                y_origins.append(stain.location.y)
                z_origins.append(height)
                
        if x_origins:
            origin.center_point = Point3D(
                sum(x_origins) / len(x_origins),
                sum(y_origins) / len(y_origins),
                sum(z_origins) / len(z_origins)
            )
            
            # Calculate uncertainties
            if len(x_origins) > 1:
                origin.x_uncertainty = max(x_origins) - min(x_origins)
                origin.y_uncertainty = max(y_origins) - min(y_origins)
                origin.z_uncertainty = max(z_origins) - min(z_origins)
                
        return origin
    
    def _calculate_stringing_method(self, stains: List[BloodstainMeasurement]) -> AreaOfOrigin:
        """Calculate area of origin using stringing method"""
        
        # Simplified stringing method
        origin = AreaOfOrigin()
        
        # Use convergence point and impact angles to estimate 3D origin
        convergence_lines = []
        
        for stain in stains:
            if stain.impact_angle is not None:
                # Create line from stain location with impact angle
                angle_rad = math.radians(stain.impact_angle)
                
                # Calculate point along trajectory
                distance = 1.0  # 1 meter back along trajectory
                dx = distance * math.cos(math.radians(stain.directionality_angle))
                dy = distance * math.sin(math.radians(stain.directionality_angle))
                dz = distance * math.tan(angle_rad)
                
                trajectory_point = Point3D(
                    stain.location.x - dx,
                    stain.location.y - dy,
                    stain.location.z + dz
                )
                
                convergence_lines.append(trajectory_point)
                
        if convergence_lines:
            # Find average intersection point
            origin.center_point = Point3D(
                sum(p.x for p in convergence_lines) / len(convergence_lines),
                sum(p.y for p in convergence_lines) / len(convergence_lines),
                sum(p.z for p in convergence_lines) / len(convergence_lines)
            )
            
        return origin
    
    def _analyze_cast_off_characteristics(self, pattern: SpatterPattern) -> SpatterPattern:
        """Analyze cast-off pattern characteristics"""
        
        if not pattern.stains:
            return pattern
            
        # Cast-off patterns typically show:
        # 1. Linear arrangement
        # 2. Consistent size distribution
        # 3. Similar impact angles
        
        # Analyze linearity
        if len(pattern.stains) >= 3:
            positions = [(stain.location.x, stain.location.y) for stain in pattern.stains]
            
            # Calculate linearity measure (simplified)
            x_coords = [pos[0] for pos in positions]
            y_coords = [pos[1] for pos in positions]
            
            x_range = max(x_coords) - min(x_coords)
            y_range = max(y_coords) - min(y_coords)
            
            linearity = max(x_range, y_range) / (x_range + y_range + 0.001)
            
            if linearity > 0.7:
                pattern.limitations.append("Pattern shows good linearity consistent with cast-off")
            else:
                pattern.limitations.append("Pattern linearity questionable for cast-off interpretation")
                
        return pattern
    
    def _estimate_weapon_characteristics(self, pattern: SpatterPattern) -> Dict[str, Any]:
        """Estimate weapon characteristics from cast-off pattern"""
        
        weapon_analysis = {
            'weapon_type': 'unknown',
            'swing_direction': 'unknown',
            'minimum_swings': 1,
            'limitations': []
        }
        
        if not pattern.stains:
            weapon_analysis['limitations'].append("Insufficient stains for weapon analysis")
            return weapon_analysis
            
        # Analyze stain sizes for weapon type estimation
        sizes = [stain.length for stain in pattern.stains if stain.length > 0]
        
        if sizes:
            avg_size = sum(sizes) / len(sizes)
            
            if avg_size > 5.0:
                weapon_analysis['weapon_type'] = 'heavy_blunt_object'
            elif avg_size > 2.0:
                weapon_analysis['weapon_type'] = 'medium_blunt_object'
            else:
                weapon_analysis['weapon_type'] = 'sharp_object_or_light_weapon'
                
        # Estimate swing direction from pattern directionality
        if pattern.direction_vector:
            direction = pattern.direction_vector.direction
            
            if abs(direction[0]) > abs(direction[1]):
                weapon_analysis['swing_direction'] = 'primarily_horizontal'
            else:
                weapon_analysis['swing_direction'] = 'primarily_vertical'
                
        return weapon_analysis
    
    def _analyze_flow_characteristics(self, flow: BloodFlowAnalysis, 
                                   flow_data: Dict[str, Any]) -> BloodFlowAnalysis:
        """Analyze blood flow characteristics"""
        
        # Calculate flow dimensions
        flow.flow_width = flow_data.get('width', 1.0)  # cm
        
        # Estimate volume from flow dimensions
        if flow.flow_length > 0 and flow.flow_width > 0:
            # Simplified volume calculation
            thickness = 0.1  # cm - typical blood film thickness
            flow.volume_estimate = flow.flow_length * flow.flow_width * thickness  # cm³ = mL
            
        # Estimate flow rate and duration
        if 'estimated_time' in flow_data:
            flow.estimated_duration = flow_data['estimated_time']
            if flow.estimated_duration > 0:
                flow.flow_rate = flow.volume_estimate / flow.estimated_duration
                
        return flow
    
    def _analyze_overall_scene(self, result: BloodSpatterResult) -> BloodSpatterResult:
        """Analyze overall blood scene characteristics"""
        
        # Estimate total blood volume
        total_volume = 0.0
        
        for pattern in result.spatter_patterns:
            if pattern.estimated_volume:
                total_volume += pattern.estimated_volume
                
        for flow in result.flow_analyses:
            total_volume += flow.volume_estimate
            
        result.estimated_blood_volume = total_volume
        
        # Identify primary bloodshed location
        if result.areas_of_origin:
            # Use most reliable area of origin
            best_origin = max(result.areas_of_origin, key=lambda x: x.convergence_quality)
            result.primary_bloodshed_location = best_origin.center_point
            
        return result
    
    def _reconstruct_blood_events(self, result: BloodSpatterResult) -> List[str]:
        """Reconstruct sequence of blood-related events"""
        
        events = []
        
        # Analyze patterns for sequence reconstruction
        impact_patterns = [p for p in result.spatter_patterns if p.pattern_type == BloodstainType.IMPACT_SPATTER]
        cast_off_patterns = [p for p in result.spatter_patterns if p.pattern_type == BloodstainType.CAST_OFF]
        
        if impact_patterns:
            events.append("Initial impact event created blood spatter")
            
            for pattern in impact_patterns:
                if pattern.estimated_velocity == ImpactVelocity.HIGH_VELOCITY:
                    events.append("High-velocity impact suggests gunshot or explosion")
                elif pattern.estimated_velocity == ImpactVelocity.MEDIUM_VELOCITY:
                    events.append("Medium-velocity impact suggests blunt force trauma")
                    
        if cast_off_patterns:
            events.append("Cast-off patterns indicate weapon movement")
            events.append(f"Estimated {len(cast_off_patterns)} separate weapon swings")
            
        if result.flow_analyses:
            events.append("Blood flow patterns indicate victim movement or repositioning")
            
        return events
    
    def _compile_blood_findings(self, result: BloodSpatterResult) -> List[str]:
        """Compile blood spatter analysis findings"""
        
        findings = []
        
        # Pattern summary
        total_patterns = len(result.spatter_patterns)
        findings.append(f"Total of {total_patterns} distinct blood patterns identified")
        
        # Velocity analysis
        velocity_counts = {}
        for pattern in result.spatter_patterns:
            vel = pattern.estimated_velocity.value
            velocity_counts[vel] = velocity_counts.get(vel, 0) + 1
            
        for velocity, count in velocity_counts.items():
            findings.append(f"{count} {velocity.replace('_', '-')} impact pattern(s)")
            
        # Volume estimation
        if result.estimated_blood_volume > 0:
            findings.append(f"Estimated total blood volume: {result.estimated_blood_volume:.1f} mL")
            
        # Area of origin
        if result.primary_bloodshed_location:
            pos = result.primary_bloodshed_location
            findings.append(f"Primary bloodshed location: ({pos.x:.2f}, {pos.y:.2f}, {pos.z:.2f})")
            
        return findings
    
    def _generate_blood_conclusions(self, result: BloodSpatterResult) -> List[str]:
        """Generate blood spatter analysis conclusions"""
        
        conclusions = []
        
        # Mechanism determination
        mechanisms = set(pattern.mechanism.value for pattern in result.spatter_patterns)
        
        if SpatterMechanism.GUNSHOT.value in mechanisms:
            conclusions.append("Blood spatter patterns consistent with gunshot trauma")
        elif SpatterMechanism.BLUNT_FORCE_TRAUMA.value in mechanisms:
            conclusions.append("Blood spatter patterns consistent with blunt force trauma")
            
        if SpatterMechanism.CAST_OFF_WEAPON.value in mechanisms:
            conclusions.append("Cast-off patterns indicate use of bloodied weapon")
            
        # Movement analysis
        if result.flow_analyses:
            conclusions.append("Blood flow patterns indicate victim movement after initial trauma")
            
        # Sequence conclusions
        if len(result.sequence_of_events) > 1:
            conclusions.append("Multiple blood-producing events occurred at this location")
            
        return conclusions
    
    def _estimate_parent_drop_size(self, stain: BloodstainMeasurement) -> float:
        """Estimate original blood drop diameter"""
        
        # Simplified relationship between stain size and drop size
        # Based on empirical studies of blood drop impacts
        
        if stain.area > 0:
            # Approximate relationship: drop diameter ≈ sqrt(stain area / impact efficiency)
            impact_efficiency = 0.8  # Typical efficiency factor
            estimated_diameter = math.sqrt(stain.area / impact_efficiency)
            return estimated_diameter
        else:
            return 0.0
    
    def _classify_stain_features(self, stain: BloodstainMeasurement, 
                               stain_data: Dict[str, Any]) -> BloodstainMeasurement:
        """Classify additional stain features"""
        
        # Satellite spatter detection
        stain.satellite_spatter = stain_data.get('satellites', False)
        
        # Spine counting
        stain.spines = stain_data.get('spine_count', 0)
        
        # Edge characteristics
        stain.scalloped_edges = stain_data.get('scalloped', False)
        
        # Additional notes
        stain.notes = stain_data.get('notes', '')
        
        return stain
    
    def _assess_origin_quality(self, origin: AreaOfOrigin, 
                             stains: List[BloodstainMeasurement]) -> AreaOfOrigin:
        """Assess quality of area of origin calculation"""
        
        if not stains:
            origin.convergence_quality = 0.0
            return origin
            
        # Calculate average impact angle
        angles = [stain.impact_angle for stain in stains if stain.impact_angle is not None]
        
        if angles:
            origin.average_impact_angle = sum(angles) / len(angles)
            
            # Quality based on angle distribution
            angle_std = math.sqrt(sum((a - origin.average_impact_angle) ** 2 for a in angles) / len(angles))
            origin.standard_deviation = angle_std
            
            # Quality decreases with higher standard deviation
            if angle_std < 5.0:
                origin.convergence_quality = 0.9
            elif angle_std < 10.0:
                origin.convergence_quality = 0.7
            elif angle_std < 20.0:
                origin.convergence_quality = 0.5
            else:
                origin.convergence_quality = 0.3
                
        return origin


def main():
    """Demonstration of blood spatter analysis system"""
    
    print("=== Blood Spatter Analysis System ===\n")
    
    # Initialize scene framework
    from .scene_framework import SceneReconstructionFramework
    scene_framework = SceneReconstructionFramework()
    
    # Initialize blood spatter analyzer
    blood_analyzer = BloodSpatterAnalyzer(scene_framework)
    
    # Example blood spatter pattern analysis
    print("Analyzing blood spatter pattern...")
    
    pattern_data = {
        'pattern_type': 'impact_spatter',
        'mechanism': 'blunt_force_trauma',
        'stains': [
            {
                'x': 1.2, 'y': 0.1, 'z': 1.5,
                'length': 4.5, 'width': 2.8,
                'angle': 325.0, 'quality': 'good'
            },
            {
                'x': 1.3, 'y': 0.1, 'z': 1.4,
                'length': 3.8, 'width': 2.1,
                'angle': 330.0, 'quality': 'excellent'
            },
            {
                'x': 1.1, 'y': 0.1, 'z': 1.6,
                'length': 5.2, 'width': 3.1,
                'angle': 320.0, 'quality': 'good'
            }
        ]
    }
    
    pattern_id = blood_analyzer.analyze_bloodstain_pattern(pattern_data)
    print(f"Pattern analyzed: {pattern_id}")
    
    # Calculate area of origin
    try:
        origin_id = blood_analyzer.calculate_area_of_origin(pattern_id)
        print(f"Area of origin calculated: {origin_id}")
    except ValueError as e:
        print(f"Could not calculate area of origin: {e}")
    
    # Analyze cast-off pattern
    print("\nAnalyzing cast-off pattern...")
    
    cast_off_data = {
        'pattern_type': 'cast_off',
        'mechanism': 'cast_off_weapon',
        'stains': [
            {'x': 2.0, 'y': 1.5, 'z': 2.1, 'length': 8.0, 'width': 3.5, 'angle': 45.0},
            {'x': 2.2, 'y': 1.7, 'z': 2.0, 'length': 7.5, 'width': 3.2, 'angle': 48.0},
            {'x': 2.4, 'y': 1.9, 'z': 1.9, 'length': 8.2, 'width': 3.8, 'angle': 42.0}
        ]
    }
    
    cast_off_id = blood_analyzer.analyze_bloodstain_pattern(cast_off_data)
    print(f"Cast-off pattern analyzed: {cast_off_id}")
    
    # Generate comprehensive analysis
    print("\nGenerating comprehensive blood analysis...")
    
    comprehensive_params = {
        'analyst': 'Senior Blood Pattern Analyst',
        'software': 'HemoSpat Pro',
        'case_number': 'CASE_2025_007'
    }
    
    result_id = blood_analyzer.generate_comprehensive_analysis(comprehensive_params)
    
    # Display results
    if result_id in blood_analyzer.analysis_results:
        result = blood_analyzer.analysis_results[result_id]
        
        print(f"\nBlood Spatter Analysis Results:")
        print(f"Patterns analyzed: {len(result.spatter_patterns)}")
        print(f"Estimated blood volume: {result.estimated_blood_volume:.1f} mL")
        
        print(f"\nFindings:")
        for finding in result.findings:
            print(f"- {finding}")
            
        print(f"\nConclusions:")
        for conclusion in result.conclusions:
            print(f"- {conclusion}")
            
        print(f"\nSequence of events:")
        for event in result.sequence_of_events:
            print(f"- {event}")
    
    print(f"\nBlood spatter analysis system demonstration completed")


if __name__ == "__main__":
    main()
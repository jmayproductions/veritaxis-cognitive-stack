"""
Trajectory Analysis Module
Comprehensive trajectory reconstruction for ballistic and projectile analysis.

This module provides specialized analysis for:
- Bullet trajectory reconstruction
- Projectile path calculation and visualization
- Impact analysis and ricochet detection
- Multiple trajectory correlation
- Shooter position estimation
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


class ProjectileType(Enum):
    """Types of projectiles for trajectory analysis"""
    BULLET = "bullet"
    SHOTGUN_PELLET = "shotgun_pellet"
    ARROW = "arrow"
    THROWN_OBJECT = "thrown_object"
    FRAGMENT = "fragment"
    UNKNOWN = "unknown"


class ImpactType(Enum):
    """Types of impact damage"""
    PENETRATION = "penetration"
    PERFORATION = "perforation"
    RICOCHET = "ricochet"
    DEFLECTION = "deflection"
    GRAZE = "graze"
    FRAGMENTATION = "fragmentation"


class TrajectoryMethod(Enum):
    """Methods for trajectory reconstruction"""
    STRING_LINE = "string_line"
    LASER_PROJECTION = "laser_projection"
    PHOTOGRAMMETRY = "photogrammetry"
    MATHEMATICAL_MODELING = "mathematical_modeling"
    PROBE_ROD = "probe_rod"


class BallisticEnvironment(Enum):
    """Environmental conditions affecting trajectory"""
    INDOOR = "indoor"
    OUTDOOR = "outdoor"
    VEHICLE_INTERIOR = "vehicle_interior"
    MIXED = "mixed"


@dataclass
class ImpactPoint:
    """Impact location and characteristics"""
    impact_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    location: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    
    # Impact characteristics
    impact_type: ImpactType = ImpactType.PENETRATION
    impact_angle: float = 0.0  # degrees from surface normal
    entry_angle: Optional[float] = None  # degrees
    exit_angle: Optional[float] = None   # degrees
    
    # Damage assessment
    hole_diameter: Optional[float] = None  # mm
    hole_shape: str = "circular"
    damage_pattern: str = ""
    material_type: str = ""
    material_thickness: Optional[float] = None  # mm
    
    # Evidence recovery
    projectile_recovered: bool = False
    projectile_deformation: str = "none"
    projectile_weight_retention: float = 100.0  # percentage
    
    # Quality and measurement
    measurement_accuracy: float = 1.0  # mm
    measurement_method: str = "manual"
    photographer: str = ""
    documentation_quality: str = "good"


@dataclass
class TrajectorySegment:
    """Individual segment of projectile trajectory"""
    segment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    start_point: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    end_point: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    
    # Trajectory properties
    direction_vector: Vector3D = field(default_factory=lambda: Vector3D(Point3D(0,0,0), Point3D(1,0,0)))
    azimuth: float = 0.0      # degrees
    elevation: float = 0.0    # degrees
    
    # Ballistic properties
    estimated_velocity: Optional[float] = None  # m/s
    energy_level: Optional[float] = None        # Joules
    trajectory_type: str = "straight_line"      # straight_line, parabolic, deflected
    
    # Environmental factors
    medium: str = "air"  # air, water, wood, etc.
    resistance_factor: float = 1.0
    
    # Confidence and quality
    confidence_level: float = 0.8
    supporting_evidence: List[str] = field(default_factory=list)


@dataclass
class CompleteTrajectory:
    """Complete projectile trajectory reconstruction"""
    trajectory_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    projectile_type: ProjectileType = ProjectileType.BULLET
    
    # Trajectory segments
    segments: List[TrajectorySegment] = field(default_factory=list)
    impact_points: List[ImpactPoint] = field(default_factory=list)
    
    # Source analysis
    estimated_muzzle_location: Optional[Point3D] = None
    muzzle_velocity: Optional[float] = None  # m/s
    weapon_type: str = "unknown"
    ammunition_type: str = "unknown"
    
    # Trajectory characteristics
    total_distance: float = 0.0  # meters
    flight_time: Optional[float] = None  # seconds
    maximum_height: Optional[float] = None  # meters
    
    # Accuracy assessment
    reconstruction_method: TrajectoryMethod = TrajectoryMethod.STRING_LINE
    measurement_uncertainty: float = 5.0  # cm
    trajectory_confidence: float = 0.8
    
    # Documentation
    analyst: str = ""
    analysis_date: datetime = field(default_factory=datetime.now)
    supporting_photos: List[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class ShooterPosition:
    """Estimated shooter position analysis"""
    position_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    estimated_location: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    
    # Position characteristics
    stance: str = "standing"  # standing, kneeling, prone, seated
    shooting_distance: float = 0.0  # meters
    line_of_sight: bool = True
    
    # Uncertainty analysis
    position_uncertainty: Tuple[float, float, float] = (0.5, 0.5, 0.2)  # x, y, z in meters
    confidence_ellipse: Optional[Dict[str, float]] = None
    
    # Supporting analysis
    contributing_trajectories: List[str] = field(default_factory=list)
    visibility_analysis: bool = False
    obstruction_analysis: bool = False
    
    # Alternative positions
    alternative_positions: List[Point3D] = field(default_factory=list)
    position_ranking: int = 1  # 1 = most likely


@dataclass
class RicochetAnalysis:
    """Ricochet trajectory analysis"""
    ricochet_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    impact_location: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    departure_location: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    
    # Ricochet characteristics
    incident_angle: float = 0.0    # degrees from surface
    departure_angle: float = 0.0   # degrees from surface
    critical_angle: float = 0.0    # critical angle for ricochet
    
    # Surface properties
    surface_material: str = ""
    surface_hardness: str = "medium"
    surface_roughness: str = "smooth"
    surface_angle: float = 0.0     # degrees from horizontal
    
    # Energy analysis
    velocity_before: Optional[float] = None  # m/s
    velocity_after: Optional[float] = None   # m/s
    energy_retention: float = 0.0            # percentage
    
    # Probability assessment
    ricochet_probability: float = 0.5
    predictability: str = "moderate"


@dataclass
class TrajectoryResult(ReconstructionResult):
    """Specialized trajectory analysis results"""
    complete_trajectories: List[CompleteTrajectory] = field(default_factory=list)
    shooter_positions: List[ShooterPosition] = field(default_factory=list)
    ricochet_analyses: List[RicochetAnalysis] = field(default_factory=list)
    
    # Multi-shot analysis
    shot_sequence: List[str] = field(default_factory=list)
    minimum_shots_fired: int = 1
    maximum_shots_fired: int = 1
    
    # Scene integration
    ballistic_environment: BallisticEnvironment = BallisticEnvironment.INDOOR
    environmental_factors: List[str] = field(default_factory=list)
    
    # Correlation analysis
    trajectory_correlations: Dict[str, float] = field(default_factory=dict)
    consistency_assessment: str = "consistent"


class TrajectoryAnalyzer:
    """
    Comprehensive trajectory reconstruction and analysis system
    """
    
    def __init__(self, scene_framework: SceneReconstructionFramework):
        self.scene_framework = scene_framework
        self.analyzer_name = "TrajectoryAnalyzer"
        
        # Analysis databases
        self.impact_points: Dict[str, ImpactPoint] = {}
        self.trajectory_segments: Dict[str, TrajectorySegment] = {}
        self.complete_trajectories: Dict[str, CompleteTrajectory] = {}
        self.analysis_results: Dict[str, TrajectoryResult] = {}
        
        # Ballistic reference data
        self.critical_angles = {
            "concrete": 15.0,
            "steel": 20.0,
            "wood": 10.0,
            "glass": 25.0,
            "asphalt": 12.0
        }
        
        self.material_properties = {
            "drywall": {"resistance": 0.1, "penetration_threshold": 50},  # J
            "wood": {"resistance": 0.3, "penetration_threshold": 150},
            "concrete": {"resistance": 0.8, "penetration_threshold": 500},
            "steel": {"resistance": 0.9, "penetration_threshold": 1000}
        }
        
    def document_impact_point(self, impact_data: Dict[str, Any]) -> str:
        """
        Document ballistic impact point
        
        Args:
            impact_data: Impact characteristics
            
        Returns:
            str: Impact point ID
        """
        impact = ImpactPoint(
            location=Point3D(
                impact_data.get('x', 0),
                impact_data.get('y', 0),
                impact_data.get('z', 0)
            ),
            impact_type=ImpactType(impact_data.get('impact_type', 'penetration')),
            impact_angle=impact_data.get('impact_angle', 0.0),
            hole_diameter=impact_data.get('hole_diameter'),
            hole_shape=impact_data.get('hole_shape', 'circular'),
            material_type=impact_data.get('material_type', ''),
            material_thickness=impact_data.get('material_thickness'),
            projectile_recovered=impact_data.get('projectile_recovered', False),
            measurement_method=impact_data.get('measurement_method', 'manual')
        )
        
        # Calculate entry and exit angles if perforation
        if impact.impact_type == ImpactType.PERFORATION:
            impact.entry_angle = impact_data.get('entry_angle', impact.impact_angle)
            impact.exit_angle = impact_data.get('exit_angle')
            
        # Assess damage pattern
        impact = self._analyze_impact_damage(impact, impact_data)
        
        self.impact_points[impact.impact_id] = impact
        return impact.impact_id
    
    def reconstruct_trajectory(self, trajectory_data: Dict[str, Any]) -> str:
        """
        Reconstruct complete projectile trajectory
        
        Args:
            trajectory_data: Trajectory reconstruction parameters
            
        Returns:
            str: Trajectory ID
        """
        trajectory = CompleteTrajectory(
            projectile_type=ProjectileType(trajectory_data.get('projectile_type', 'bullet')),
            reconstruction_method=TrajectoryMethod(trajectory_data.get('method', 'string_line')),
            weapon_type=trajectory_data.get('weapon_type', 'unknown'),
            ammunition_type=trajectory_data.get('ammunition_type', 'unknown'),
            analyst=trajectory_data.get('analyst', 'Trajectory Analyst')
        )
        
        # Process impact points for this trajectory
        impact_ids = trajectory_data.get('impact_points', [])
        for impact_id in impact_ids:
            if impact_id in self.impact_points:
                trajectory.impact_points.append(self.impact_points[impact_id])
                
        # Reconstruct trajectory segments
        trajectory = self._reconstruct_trajectory_segments(trajectory, trajectory_data)
        
        # Estimate muzzle location
        if trajectory.segments:
            trajectory.estimated_muzzle_location = self._estimate_muzzle_location(trajectory)
            
        # Calculate trajectory characteristics
        trajectory = self._calculate_trajectory_characteristics(trajectory)
        
        # Assess reconstruction quality
        trajectory = self._assess_trajectory_quality(trajectory, trajectory_data)
        
        self.complete_trajectories[trajectory.trajectory_id] = trajectory
        return trajectory.trajectory_id
    
    def analyze_ricochet(self, ricochet_data: Dict[str, Any]) -> str:
        """
        Analyze ricochet trajectory
        
        Args:
            ricochet_data: Ricochet analysis parameters
            
        Returns:
            str: Ricochet analysis ID
        """
        ricochet = RicochetAnalysis(
            impact_location=Point3D(
                ricochet_data.get('impact_x', 0),
                ricochet_data.get('impact_y', 0),
                ricochet_data.get('impact_z', 0)
            ),
            departure_location=Point3D(
                ricochet_data.get('departure_x', 0),
                ricochet_data.get('departure_y', 0),
                ricochet_data.get('departure_z', 0)
            ),
            surface_material=ricochet_data.get('surface_material', ''),
            surface_hardness=ricochet_data.get('surface_hardness', 'medium'),
            surface_angle=ricochet_data.get('surface_angle', 0.0)
        )
        
        # Calculate ricochet angles
        ricochet = self._calculate_ricochet_angles(ricochet)
        
        # Assess ricochet probability
        ricochet = self._assess_ricochet_probability(ricochet)
        
        # Estimate velocity changes
        ricochet = self._estimate_ricochet_velocity_changes(ricochet, ricochet_data)
        
        return ricochet.ricochet_id
    
    def estimate_shooter_position(self, position_data: Dict[str, Any]) -> str:
        """
        Estimate shooter position from trajectories
        
        Args:
            position_data: Position estimation parameters
            
        Returns:
            str: Shooter position ID
        """
        position = ShooterPosition(
            stance=position_data.get('stance', 'standing'),
            line_of_sight=position_data.get('line_of_sight', True)
        )
        
        # Get contributing trajectories
        trajectory_ids = position_data.get('trajectory_ids', [])
        contributing_trajectories = [
            self.complete_trajectories[tid] for tid in trajectory_ids
            if tid in self.complete_trajectories
        ]
        
        if not contributing_trajectories:
            raise ValueError("No valid trajectories provided for position estimation")
            
        # Calculate position from trajectory intersection
        position = self._calculate_shooter_position(position, contributing_trajectories)
        
        # Assess position uncertainty
        position = self._assess_position_uncertainty(position, contributing_trajectories)
        
        # Perform visibility analysis if requested
        if position_data.get('visibility_analysis', False):
            position.visibility_analysis = True
            # Would perform line-of-sight analysis here
            
        return position.position_id
    
    def analyze_multiple_trajectories(self, analysis_data: Dict[str, Any]) -> str:
        """
        Analyze multiple trajectories for correlation
        
        Args:
            analysis_data: Multi-trajectory analysis parameters
            
        Returns:
            str: Analysis result ID
        """
        result = TrajectoryResult(
            analysis_type=AnalysisType.TRAJECTORY,
            method_used=ReconstructionMethod.PHOTOGRAMMETRY,
            analyst=analysis_data.get('analyst', 'Trajectory Analyst'),
            ballistic_environment=BallisticEnvironment(analysis_data.get('environment', 'indoor'))
        )
        
        # Compile all trajectories
        trajectory_ids = analysis_data.get('trajectory_ids', [])
        for tid in trajectory_ids:
            if tid in self.complete_trajectories:
                result.complete_trajectories.append(self.complete_trajectories[tid])
                
        # Perform correlation analysis
        result = self._correlate_trajectories(result)
        
        # Estimate shot sequence
        result = self._estimate_shot_sequence(result)
        
        # Calculate shooter positions
        result = self._calculate_multiple_shooter_positions(result, analysis_data)
        
        # Generate findings and conclusions
        result.findings = self._compile_trajectory_findings(result)
        result.conclusions = self._generate_trajectory_conclusions(result)
        
        self.analysis_results[result.analysis_id] = result
        return result.analysis_id
    
    def _analyze_impact_damage(self, impact: ImpactPoint, 
                              impact_data: Dict[str, Any]) -> ImpactPoint:
        """Analyze impact damage characteristics"""
        
        # Assess damage pattern based on hole characteristics
        if impact.hole_diameter:
            if impact.hole_shape == "circular":
                impact.damage_pattern = "clean_entry"
            elif impact.hole_shape == "elongated":
                impact.damage_pattern = "angled_entry"
            elif impact.hole_shape == "irregular":
                impact.damage_pattern = "tumbling_projectile"
                
        # Analyze projectile deformation
        if impact.projectile_recovered:
            impact.projectile_deformation = impact_data.get('projectile_condition', 'minimal')
            impact.projectile_weight_retention = impact_data.get('weight_retention', 100.0)
            
        return impact
    
    def _reconstruct_trajectory_segments(self, trajectory: CompleteTrajectory,
                                       trajectory_data: Dict[str, Any]) -> CompleteTrajectory:
        """Reconstruct individual trajectory segments"""
        
        if len(trajectory.impact_points) < 2:
            # Single point - create segment from estimated muzzle to impact
            if trajectory.impact_points:
                impact = trajectory.impact_points[0]
                
                # Estimate muzzle position based on impact angle and typical shooting distance
                shooting_distance = trajectory_data.get('estimated_distance', 3.0)  # meters
                
                # Calculate backwards along trajectory
                impact_angle_rad = math.radians(impact.impact_angle)
                
                muzzle_x = impact.location.x - shooting_distance * math.cos(impact_angle_rad)
                muzzle_y = impact.location.y
                muzzle_z = impact.location.z - shooting_distance * math.sin(impact_angle_rad)
                
                muzzle_location = Point3D(muzzle_x, muzzle_y, muzzle_z)
                
                segment = TrajectorySegment(
                    start_point=muzzle_location,
                    end_point=impact.location,
                    direction_vector=Vector3D(muzzle_location, impact.location),
                    trajectory_type="straight_line"
                )
                
                # Calculate angles
                segment.azimuth, segment.elevation = muzzle_location.angle_to(impact.location)
                
                trajectory.segments.append(segment)
                
        else:
            # Multiple points - create segments between consecutive impacts
            for i in range(len(trajectory.impact_points) - 1):
                start_impact = trajectory.impact_points[i]
                end_impact = trajectory.impact_points[i + 1]
                
                segment = TrajectorySegment(
                    start_point=start_impact.location,
                    end_point=end_impact.location,
                    direction_vector=Vector3D(start_impact.location, end_impact.location)
                )
                
                # Determine trajectory type based on impact types
                if (start_impact.impact_type == ImpactType.RICOCHET or
                    end_impact.impact_type == ImpactType.RICOCHET):
                    segment.trajectory_type = "deflected"
                else:
                    segment.trajectory_type = "straight_line"
                    
                # Calculate segment characteristics
                segment = self._calculate_segment_characteristics(segment, start_impact, end_impact)
                
                trajectory.segments.append(segment)
                
        return trajectory
    
    def _estimate_muzzle_location(self, trajectory: CompleteTrajectory) -> Point3D:
        """Estimate weapon muzzle location"""
        
        if not trajectory.segments:
            return Point3D(0, 0, 0)
            
        # Use first segment start point as muzzle location
        first_segment = trajectory.segments[0]
        return first_segment.start_point
    
    def _calculate_trajectory_characteristics(self, trajectory: CompleteTrajectory) -> CompleteTrajectory:
        """Calculate overall trajectory characteristics"""
        
        # Calculate total distance
        total_distance = 0.0
        max_height = 0.0
        
        for segment in trajectory.segments:
            distance = segment.start_point.distance_to(segment.end_point)
            total_distance += distance
            
            # Track maximum height
            max_height = max(max_height, segment.start_point.z, segment.end_point.z)
            
        trajectory.total_distance = total_distance
        trajectory.maximum_height = max_height
        
        # Estimate flight time based on average velocity
        if trajectory.segments and trajectory.segments[0].estimated_velocity:
            avg_velocity = trajectory.segments[0].estimated_velocity
            trajectory.flight_time = total_distance / avg_velocity
            
        return trajectory
    
    def _assess_trajectory_quality(self, trajectory: CompleteTrajectory,
                                 trajectory_data: Dict[str, Any]) -> CompleteTrajectory:
        """Assess reconstruction quality"""
        
        quality_factors = []
        
        # Number of impact points
        impact_count = len(trajectory.impact_points)
        if impact_count >= 3:
            quality_factors.append(0.9)
        elif impact_count == 2:
            quality_factors.append(0.7)
        else:
            quality_factors.append(0.5)
            
        # Measurement accuracy
        measurement_method = trajectory_data.get('measurement_method', 'manual')
        if measurement_method == 'laser_scanning':
            quality_factors.append(0.95)
        elif measurement_method == 'photogrammetry':
            quality_factors.append(0.85)
        else:
            quality_factors.append(0.7)
            
        # Impact point quality
        if trajectory.impact_points:
            avg_impact_quality = sum(
                0.9 if impact.documentation_quality == 'excellent' else
                0.7 if impact.documentation_quality == 'good' else 0.5
                for impact in trajectory.impact_points
            ) / len(trajectory.impact_points)
            quality_factors.append(avg_impact_quality)
            
        # Overall confidence
        if quality_factors:
            trajectory.trajectory_confidence = sum(quality_factors) / len(quality_factors)
        else:
            trajectory.trajectory_confidence = 0.5
            
        return trajectory
    
    def _calculate_ricochet_angles(self, ricochet: RicochetAnalysis) -> RicochetAnalysis:
        """Calculate ricochet impact and departure angles"""
        
        # Calculate incident trajectory vector
        incident_vector = Vector3D(ricochet.departure_location, ricochet.impact_location)
        
        # For simplified calculation, assume horizontal surface
        # In practice, would use actual surface normal vector
        
        # Calculate incident angle (angle from surface)
        elevation = abs(incident_vector.direction[2])  # Z component
        ricochet.incident_angle = math.degrees(math.asin(elevation))
        
        # Estimate departure angle (typically less than incident angle)
        # Empirical relationship for ricochet
        if ricochet.incident_angle < 30:
            ricochet.departure_angle = ricochet.incident_angle * 0.6
        else:
            ricochet.departure_angle = ricochet.incident_angle * 0.4
            
        # Get critical angle for material
        material = ricochet.surface_material.lower()
        ricochet.critical_angle = self.critical_angles.get(material, 15.0)
        
        return ricochet
    
    def _assess_ricochet_probability(self, ricochet: RicochetAnalysis) -> RicochetAnalysis:
        """Assess probability of ricochet occurrence"""
        
        # Ricochet probability based on incident angle and surface properties
        if ricochet.incident_angle <= ricochet.critical_angle:
            ricochet.ricochet_probability = 0.9
            ricochet.predictability = "high"
        elif ricochet.incident_angle <= ricochet.critical_angle * 1.5:
            ricochet.ricochet_probability = 0.6
            ricochet.predictability = "moderate"
        elif ricochet.incident_angle <= ricochet.critical_angle * 2.0:
            ricochet.ricochet_probability = 0.3
            ricochet.predictability = "low"
        else:
            ricochet.ricochet_probability = 0.1
            ricochet.predictability = "very_low"
            
        # Adjust for surface properties
        if ricochet.surface_hardness == "hard":
            ricochet.ricochet_probability *= 1.2
        elif ricochet.surface_hardness == "soft":
            ricochet.ricochet_probability *= 0.8
            
        # Limit probability to valid range
        ricochet.ricochet_probability = min(1.0, ricochet.ricochet_probability)
        
        return ricochet
    
    def _estimate_ricochet_velocity_changes(self, ricochet: RicochetAnalysis,
                                          ricochet_data: Dict[str, Any]) -> RicochetAnalysis:
        """Estimate velocity changes during ricochet"""
        
        # Get input velocities if provided
        ricochet.velocity_before = ricochet_data.get('velocity_before')
        ricochet.velocity_after = ricochet_data.get('velocity_after')
        
        # Estimate energy retention based on angle and material
        if ricochet.incident_angle <= ricochet.critical_angle:
            base_retention = 0.7  # High energy retention for shallow angles
        else:
            base_retention = 0.4  # Lower retention for steeper angles
            
        # Adjust for surface material
        material_factor = {
            "concrete": 0.8,
            "steel": 0.9,
            "wood": 0.6,
            "asphalt": 0.7
        }.get(ricochet.surface_material.lower(), 0.7)
        
        ricochet.energy_retention = base_retention * material_factor * 100  # Percentage
        
        # Estimate post-ricochet velocity if pre-ricochet velocity known
        if ricochet.velocity_before and not ricochet.velocity_after:
            ricochet.velocity_after = ricochet.velocity_before * math.sqrt(ricochet.energy_retention / 100)
            
        return ricochet
    
    def _calculate_shooter_position(self, position: ShooterPosition,
                                  trajectories: List[CompleteTrajectory]) -> ShooterPosition:
        """Calculate shooter position from multiple trajectories"""
        
        # Collect muzzle positions from all trajectories
        muzzle_positions = []
        for trajectory in trajectories:
            if trajectory.estimated_muzzle_location:
                muzzle_positions.append(trajectory.estimated_muzzle_location)
                
        if muzzle_positions:
            # Calculate average position
            avg_x = sum(pos.x for pos in muzzle_positions) / len(muzzle_positions)
            avg_y = sum(pos.y for pos in muzzle_positions) / len(muzzle_positions)
            avg_z = sum(pos.z for pos in muzzle_positions) / len(muzzle_positions)
            
            position.estimated_location = Point3D(avg_x, avg_y, avg_z)
            
            # Calculate shooting distance (to first impact)
            if trajectories and trajectories[0].impact_points:
                first_impact = trajectories[0].impact_points[0].location
                position.shooting_distance = position.estimated_location.distance_to(first_impact)
                
        position.contributing_trajectories = [t.trajectory_id for t in trajectories]
        
        return position
    
    def _assess_position_uncertainty(self, position: ShooterPosition,
                                   trajectories: List[CompleteTrajectory]) -> ShooterPosition:
        """Assess uncertainty in shooter position estimate"""
        
        # Calculate position uncertainty based on trajectory spread
        muzzle_positions = []
        for trajectory in trajectories:
            if trajectory.estimated_muzzle_location:
                muzzle_positions.append(trajectory.estimated_muzzle_location)
                
        if len(muzzle_positions) > 1:
            # Calculate standard deviations
            avg_pos = position.estimated_location
            
            x_var = sum((pos.x - avg_pos.x) ** 2 for pos in muzzle_positions) / len(muzzle_positions)
            y_var = sum((pos.y - avg_pos.y) ** 2 for pos in muzzle_positions) / len(muzzle_positions)
            z_var = sum((pos.z - avg_pos.z) ** 2 for pos in muzzle_positions) / len(muzzle_positions)
            
            position.position_uncertainty = (
                math.sqrt(x_var),
                math.sqrt(y_var),
                math.sqrt(z_var)
            )
        else:
            # Default uncertainty for single trajectory
            position.position_uncertainty = (0.5, 0.5, 0.2)
            
        return position
    
    def _correlate_trajectories(self, result: TrajectoryResult) -> TrajectoryResult:
        """Correlate multiple trajectories for consistency"""
        
        trajectories = result.complete_trajectories
        
        if len(trajectories) < 2:
            return result
            
        # Compare trajectory characteristics
        for i, traj1 in enumerate(trajectories):
            for j, traj2 in enumerate(trajectories[i+1:], i+1):
                
                # Compare weapon types
                weapon_consistency = (traj1.weapon_type == traj2.weapon_type)
                
                # Compare ammunition types
                ammo_consistency = (traj1.ammunition_type == traj2.ammunition_type)
                
                # Calculate spatial correlation
                if (traj1.estimated_muzzle_location and traj2.estimated_muzzle_location):
                    muzzle_distance = traj1.estimated_muzzle_location.distance_to(
                        traj2.estimated_muzzle_location
                    )
                    spatial_correlation = max(0, 1.0 - muzzle_distance / 5.0)  # 5m threshold
                else:
                    spatial_correlation = 0.5
                    
                # Overall correlation score
                correlation_score = (
                    (0.3 * (1.0 if weapon_consistency else 0.0)) +
                    (0.3 * (1.0 if ammo_consistency else 0.0)) +
                    (0.4 * spatial_correlation)
                )
                
                pair_key = f"{traj1.trajectory_id}_{traj2.trajectory_id}"
                result.trajectory_correlations[pair_key] = correlation_score
                
        # Assess overall consistency
        if result.trajectory_correlations:
            avg_correlation = sum(result.trajectory_correlations.values()) / len(result.trajectory_correlations)
            
            if avg_correlation >= 0.8:
                result.consistency_assessment = "highly_consistent"
            elif avg_correlation >= 0.6:
                result.consistency_assessment = "consistent"
            elif avg_correlation >= 0.4:
                result.consistency_assessment = "moderately_consistent"
            else:
                result.consistency_assessment = "inconsistent"
                
        return result
    
    def _estimate_shot_sequence(self, result: TrajectoryResult) -> TrajectoryResult:
        """Estimate sequence of shots"""
        
        trajectories = result.complete_trajectories
        
        # Sort trajectories by impact height (higher impacts typically first)
        sorted_trajectories = sorted(
            trajectories,
            key=lambda t: max(ip.location.z for ip in t.impact_points) if t.impact_points else 0,
            reverse=True
        )
        
        # Create shot sequence
        for i, trajectory in enumerate(sorted_trajectories, 1):
            shot_desc = f"Shot {i}: {trajectory.weapon_type}"
            if trajectory.impact_points:
                first_impact = trajectory.impact_points[0]
                shot_desc += f" impact at ({first_impact.location.x:.1f}, {first_impact.location.y:.1f}, {first_impact.location.z:.1f})"
            result.shot_sequence.append(shot_desc)
            
        # Estimate shot count
        result.minimum_shots_fired = len(trajectories)
        result.maximum_shots_fired = len(trajectories)  # Conservative estimate
        
        return result
    
    def _calculate_multiple_shooter_positions(self, result: TrajectoryResult,
                                            analysis_data: Dict[str, Any]) -> TrajectoryResult:
        """Calculate shooter positions from all trajectories"""
        
        # Group trajectories by estimated muzzle proximity
        trajectory_groups = self._group_trajectories_by_proximity(result.complete_trajectories)
        
        for group_id, trajectories in trajectory_groups.items():
            position_data = {
                'trajectory_ids': [t.trajectory_id for t in trajectories],
                'stance': analysis_data.get('stance', 'standing')
            }
            
            position_id = self.estimate_shooter_position(position_data)
            # Add to results (simplified for demo)
            
        return result
    
    def _group_trajectories_by_proximity(self, trajectories: List[CompleteTrajectory]) -> Dict[str, List[CompleteTrajectory]]:
        """Group trajectories by muzzle location proximity"""
        
        groups = {}
        proximity_threshold = 2.0  # meters
        
        for trajectory in trajectories:
            if not trajectory.estimated_muzzle_location:
                continue
                
            # Find existing group within threshold
            assigned_group = None
            for group_id, group_trajectories in groups.items():
                if group_trajectories:
                    group_muzzle = group_trajectories[0].estimated_muzzle_location
                    if group_muzzle:
                        distance = trajectory.estimated_muzzle_location.distance_to(group_muzzle)
                        if distance <= proximity_threshold:
                            assigned_group = group_id
                            break
                            
            if assigned_group:
                groups[assigned_group].append(trajectory)
            else:
                new_group_id = f"group_{len(groups) + 1}"
                groups[new_group_id] = [trajectory]
                
        return groups
    
    def _calculate_segment_characteristics(self, segment: TrajectorySegment,
                                         start_impact: ImpactPoint,
                                         end_impact: ImpactPoint) -> TrajectorySegment:
        """Calculate characteristics of trajectory segment"""
        
        # Calculate azimuth and elevation
        segment.azimuth, segment.elevation = start_impact.location.angle_to(end_impact.location)
        
        # Estimate velocity based on material penetration
        if start_impact.material_type in self.material_properties:
            material_props = self.material_properties[start_impact.material_type]
            if start_impact.impact_type == ImpactType.PENETRATION:
                # Estimate minimum velocity needed for penetration
                segment.estimated_velocity = math.sqrt(
                    2 * material_props["penetration_threshold"] / 0.008  # 8g bullet mass
                )
                
        # Set confidence based on impact quality
        quality_scores = []
        if start_impact.documentation_quality == "excellent":
            quality_scores.append(0.9)
        elif start_impact.documentation_quality == "good":
            quality_scores.append(0.7)
        else:
            quality_scores.append(0.5)
            
        if end_impact.documentation_quality == "excellent":
            quality_scores.append(0.9)
        elif end_impact.documentation_quality == "good":
            quality_scores.append(0.7)
        else:
            quality_scores.append(0.5)
            
        segment.confidence_level = sum(quality_scores) / len(quality_scores)
        
        return segment
    
    def _compile_trajectory_findings(self, result: TrajectoryResult) -> List[str]:
        """Compile trajectory analysis findings"""
        
        findings = []
        
        # Trajectory count
        findings.append(f"Total trajectories reconstructed: {len(result.complete_trajectories)}")
        
        # Shot count
        findings.append(f"Minimum shots fired: {result.minimum_shots_fired}")
        
        # Weapon analysis
        weapon_types = set(t.weapon_type for t in result.complete_trajectories if t.weapon_type != "unknown")
        if weapon_types:
            findings.append(f"Weapon types identified: {', '.join(weapon_types)}")
            
        # Shooter positions
        findings.append(f"Shooter positions estimated: {len(result.shooter_positions)}")
        
        # Ricochet analysis
        if result.ricochet_analyses:
            findings.append(f"Ricochet events analyzed: {len(result.ricochet_analyses)}")
            
        # Consistency assessment
        findings.append(f"Trajectory consistency: {result.consistency_assessment}")
        
        return findings
    
    def _generate_trajectory_conclusions(self, result: TrajectoryResult) -> List[str]:
        """Generate trajectory analysis conclusions"""
        
        conclusions = []
        
        # Single vs multiple shooter
        if len(result.shooter_positions) == 1:
            conclusions.append("Trajectory analysis consistent with single shooter")
        elif len(result.shooter_positions) > 1:
            conclusions.append(f"Trajectory analysis suggests {len(result.shooter_positions)} shooting positions")
            
        # Weapon consistency
        weapon_types = set(t.weapon_type for t in result.complete_trajectories if t.weapon_type != "unknown")
        if len(weapon_types) == 1:
            conclusions.append("All trajectories consistent with same weapon type")
        elif len(weapon_types) > 1:
            conclusions.append("Multiple weapon types indicated by trajectory analysis")
            
        # Shot sequence
        if result.shot_sequence:
            conclusions.append(f"Shot sequence reconstructed with {len(result.shot_sequence)} shots")
            
        # Environmental factors
        if result.environmental_factors:
            conclusions.append("Environmental factors affected trajectory analysis")
            
        return conclusions


def main():
    """Demonstration of trajectory analysis system"""
    
    print("=== Trajectory Analysis System ===\n")
    
    # Initialize scene framework
    from .scene_framework import SceneReconstructionFramework
    scene_framework = SceneReconstructionFramework()
    
    # Initialize trajectory analyzer
    trajectory_analyzer = TrajectoryAnalyzer(scene_framework)
    
    # Document impact points
    print("Documenting impact points...")
    
    impact_1_id = trajectory_analyzer.document_impact_point({
        'x': 1.2, 'y': 0.1, 'z': 1.5,
        'impact_type': 'penetration',
        'impact_angle': 15.0,
        'hole_diameter': 9.0,
        'material_type': 'drywall',
        'material_thickness': 12.7,
        'projectile_recovered': True,
        'documentation_quality': 'excellent'
    })
    
    impact_2_id = trajectory_analyzer.document_impact_point({
        'x': 2.8, 'y': 0.1, 'z': 1.3,
        'impact_type': 'perforation',
        'impact_angle': 8.0,
        'hole_diameter': 9.2,
        'material_type': 'wood',
        'material_thickness': 19.0,
        'projectile_recovered': False,
        'documentation_quality': 'good'
    })
    
    print(f"Impact points documented: {impact_1_id}, {impact_2_id}")
    
    # Reconstruct trajectory
    print("\nReconstructing trajectory...")
    
    trajectory_id = trajectory_analyzer.reconstruct_trajectory({
        'projectile_type': 'bullet',
        'method': 'string_line',
        'weapon_type': '9mm handgun',
        'ammunition_type': '9mm FMJ',
        'impact_points': [impact_1_id, impact_2_id],
        'analyst': 'Senior Trajectory Analyst',
        'estimated_distance': 4.5
    })
    
    print(f"Trajectory reconstructed: {trajectory_id}")
    
    # Estimate shooter position
    print("\nEstimating shooter position...")
    
    position_id = trajectory_analyzer.estimate_shooter_position({
        'trajectory_ids': [trajectory_id],
        'stance': 'standing',
        'visibility_analysis': True
    })
    
    print(f"Shooter position estimated: {position_id}")
    
    # Analyze multiple trajectories
    print("\nAnalyzing trajectory correlation...")
    
    analysis_id = trajectory_analyzer.analyze_multiple_trajectories({
        'trajectory_ids': [trajectory_id],
        'environment': 'indoor',
        'analyst': 'Senior Trajectory Analyst'
    })
    
    # Display results
    if analysis_id in trajectory_analyzer.analysis_results:
        result = trajectory_analyzer.analysis_results[analysis_id]
        
        print(f"\nTrajectory Analysis Results:")
        print(f"Trajectories analyzed: {len(result.complete_trajectories)}")
        print(f"Shooter positions: {len(result.shooter_positions)}")
        print(f"Consistency: {result.consistency_assessment}")
        
        print(f"\nFindings:")
        for finding in result.findings:
            print(f"- {finding}")
            
        print(f"\nConclusions:")
        for conclusion in result.conclusions:
            print(f"- {conclusion}")
    
    print(f"\nTrajectory analysis system demonstration completed")


if __name__ == "__main__":
    main()
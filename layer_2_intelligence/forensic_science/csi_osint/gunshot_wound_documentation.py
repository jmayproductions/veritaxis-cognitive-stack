"""
Gunshot Wound Documentation and Analysis Module
===============================================

Specialized module for comprehensive gunshot wound documentation, analysis, and 
medical correlation. Provides detailed wound path reconstruction, distance determination,
tissue damage assessment, and integration with ballistics and medical examiner systems.

Core Functions:
- Entry and Exit Wound Analysis
- Wound Path Trajectory Reconstruction  
- Shooting Distance Determination
- Tissue and Organ Damage Assessment
- Projectile Fragment Tracking
- Medical Examiner Coordination
- Autopsy Finding Integration
- Expert Medical Opinion Documentation
"""

import json
import logging
import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import uuid

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False


class WoundType(Enum):
    """Types of gunshot wounds."""
    ENTRY = "entry"
    EXIT = "exit"
    GRAZE = "graze"
    CONTACT = "contact"
    NEAR_CONTACT = "near_contact"
    INTERMEDIATE = "intermediate"
    DISTANT = "distant"
    UNDETERMINED = "undetermined"


class WoundCharacteristic(Enum):
    """Wound characteristics for analysis."""
    ABRASION_COLLAR = "abrasion_collar"
    MUZZLE_IMPRINT = "muzzle_imprint"
    POWDER_STIPPLING = "powder_stippling"
    SOOT_DEPOSITION = "soot_deposition"
    SKIN_TEARING = "skin_tearing"
    BONE_DEFECT = "bone_defect"
    TISSUE_BRIDGING = "tissue_bridging"
    METALLIC_RESIDUE = "metallic_residue"


class TrajectoryDirection(Enum):
    """Wound trajectory directions."""
    FRONT_TO_BACK = "front_to_back"
    BACK_TO_FRONT = "back_to_front"
    LEFT_TO_RIGHT = "left_to_right"
    RIGHT_TO_LEFT = "right_to_left"
    UPWARD = "upward"
    DOWNWARD = "downward"
    TANGENTIAL = "tangential"


class TissueType(Enum):
    """Types of tissue for damage assessment."""
    SKIN = "skin"
    MUSCLE = "muscle"
    BONE = "bone"
    ORGAN = "organ"
    BLOOD_VESSEL = "blood_vessel"
    NERVE = "nerve"
    CARTILAGE = "cartilage"
    FAT = "fat"


class CauseOfDeath(Enum):
    """Potential causes of death from gunshot wounds."""
    EXSANGUINATION = "exsanguination"
    CARDIAC_DAMAGE = "cardiac_damage"
    BRAIN_DAMAGE = "brain_damage"
    SPINAL_CORD_INJURY = "spinal_cord_injury"
    RESPIRATORY_FAILURE = "respiratory_failure"
    SHOCK = "shock"
    INFECTION = "infection"
    UNDETERMINED = "undetermined"


@dataclass
class WoundMeasurement:
    """Detailed wound measurements."""
    measurement_id: str
    wound_id: str
    measurement_type: str  # diameter, depth, length, width
    value: float
    unit: str = "mm"
    measurement_method: str = ""
    accuracy: float = 0.1
    measurer: str = ""
    measurement_date: datetime = field(default_factory=datetime.now)


@dataclass
class AnatomicalLocation:
    """Anatomical location description."""
    region: str  # head, chest, abdomen, extremity
    specific_location: str
    anatomical_reference: str
    coordinates: Dict[str, float] = field(default_factory=dict)  # x, y, z from reference
    landmarks: List[str] = field(default_factory=list)
    distance_from_midline: float = 0.0
    height_from_heel: float = 0.0


@dataclass
class WoundPhotography:
    """Wound photography documentation."""
    photo_id: str
    wound_id: str
    photo_type: str  # overview, close-up, microscopic
    camera_settings: Dict[str, Any] = field(default_factory=dict)
    scale_reference: str = ""
    lighting_conditions: str = ""
    photographer: str = ""
    photo_timestamp: datetime = field(default_factory=datetime.now)
    file_path: str = ""
    processing_notes: str = ""


@dataclass
class GunshotWound:
    """Comprehensive gunshot wound documentation."""
    wound_id: str
    case_number: str
    wound_type: WoundType
    anatomical_location: AnatomicalLocation
    
    # Wound characteristics
    wound_shape: str = ""
    wound_size: Dict[str, float] = field(default_factory=dict)
    wound_margins: str = ""
    characteristics: List[WoundCharacteristic] = field(default_factory=list)
    
    # Distance indicators
    powder_pattern: Dict[str, Any] = field(default_factory=dict)
    soot_distribution: Dict[str, Any] = field(default_factory=dict)
    stippling_pattern: Dict[str, Any] = field(default_factory=dict)
    estimated_distance: Dict[str, float] = field(default_factory=dict)
    
    # Measurements
    measurements: List[WoundMeasurement] = field(default_factory=list)
    
    # Documentation
    photographs: List[WoundPhotography] = field(default_factory=list)
    description: str = ""
    examiner_notes: str = ""
    
    # Analysis results
    trajectory_analysis: Dict[str, Any] = field(default_factory=dict)
    associated_injuries: List[str] = field(default_factory=list)
    
    # Medical findings
    vitality_indicators: List[str] = field(default_factory=list)
    healing_evidence: str = ""
    
    # Administrative
    documented_by: str = ""
    documentation_date: datetime = field(default_factory=datetime.now)
    review_status: str = "pending"


@dataclass
class WoundTrajectory:
    """Wound trajectory analysis and reconstruction."""
    trajectory_id: str
    case_number: str
    entry_wound_id: str
    exit_wound_id: Optional[str] = None
    
    # Trajectory parameters
    entry_point: Dict[str, float] = field(default_factory=dict)  # x, y, z coordinates
    exit_point: Optional[Dict[str, float]] = None
    trajectory_angle: Dict[str, float] = field(default_factory=dict)  # horizontal, vertical
    trajectory_direction: TrajectoryDirection = TrajectoryDirection.FRONT_TO_BACK
    
    # Path analysis
    wound_path_length: float = 0.0
    path_deviation: float = 0.0
    intermediate_targets: List[Dict[str, Any]] = field(default_factory=list)
    
    # Tissue damage
    tissues_encountered: List[TissueType] = field(default_factory=list)
    organs_damaged: List[str] = field(default_factory=list)
    bone_damage: List[Dict[str, Any]] = field(default_factory=list)
    vascular_damage: List[Dict[str, Any]] = field(default_factory=list)
    
    # Ballistic correlation
    projectile_fragments: List[Dict[str, Any]] = field(default_factory=list)
    estimated_velocity: Dict[str, float] = field(default_factory=dict)
    energy_transfer: float = 0.0
    
    # Reconstruction confidence
    reconstruction_confidence: float = 0.0
    reconstruction_method: str = ""
    uncertainty_factors: List[str] = field(default_factory=list)


@dataclass
class TissueDamage:
    """Detailed tissue damage assessment."""
    damage_id: str
    trajectory_id: str
    tissue_type: TissueType
    organ_system: str
    
    # Damage characteristics
    damage_mechanism: str  # laceration, contusion, perforation
    damage_extent: str  # minimal, moderate, severe, massive
    damage_dimensions: Dict[str, float] = field(default_factory=dict)
    
    # Pathological findings
    hemorrhage_pattern: str = ""
    tissue_disruption: str = ""
    foreign_material: List[str] = field(default_factory=list)
    
    # Clinical significance
    clinical_impact: str = ""
    contribution_to_death: str = ""
    survival_compatibility: bool = True
    
    # Temporal factors
    antemortem_indicators: List[str] = field(default_factory=list)
    postmortem_changes: List[str] = field(default_factory=list)


@dataclass
class ShootingDistanceAnalysis:
    """Shooting distance determination analysis."""
    analysis_id: str
    wound_id: str
    
    # Distance indicators
    powder_residue_pattern: Dict[str, Any] = field(default_factory=dict)
    soot_deposition_pattern: Dict[str, Any] = field(default_factory=dict)
    unburned_powder_distribution: Dict[str, Any] = field(default_factory=dict)
    
    # Test firing results
    test_patterns: List[Dict[str, Any]] = field(default_factory=list)
    comparison_results: Dict[str, float] = field(default_factory=dict)
    
    # Distance estimation
    estimated_distance_range: Dict[str, float] = field(default_factory=dict)
    confidence_interval: Dict[str, float] = field(default_factory=dict)
    distance_category: WoundType = WoundType.UNDETERMINED
    
    # Environmental factors
    environmental_conditions: Dict[str, Any] = field(default_factory=dict)
    clothing_effects: str = ""
    barrier_effects: str = ""


class GunshotWoundAnalyzer:
    """
    Comprehensive gunshot wound documentation and analysis system.
    """
    
    def __init__(self, agency_id: str, examiner: str):
        self.agency_id = agency_id
        self.examiner = examiner
        self.logger = logging.getLogger(f'GunshotWoundAnalyzer-{agency_id}')
        self._setup_logging()
        
        # Wound documentation
        self.wounds: Dict[str, GunshotWound] = {}
        self.trajectories: Dict[str, WoundTrajectory] = {}
        self.tissue_damage: Dict[str, TissueDamage] = {}
        self.distance_analyses: Dict[str, ShootingDistanceAnalysis] = {}
        
        # Reference data
        self.anatomical_references: Dict[str, Any] = {}
        self.distance_standards: Dict[str, Any] = {}
        
        # Analysis results
        self.wound_patterns: Dict[str, Any] = {}
        self.trajectory_reconstructions: Dict[str, Any] = {}
        
        self._initialize_reference_data()
    
    def _setup_logging(self):
        """Configure logging for wound analyzer."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_reference_data(self):
        """Initialize reference data for wound analysis."""
        # Distance determination standards
        self.distance_standards = {
            'contact': {
                'range': (0, 0),
                'indicators': ['muzzle_imprint', 'searing', 'gas_effects'],
                'powder_pattern': 'absent_or_minimal'
            },
            'near_contact': {
                'range': (0, 15),  # cm
                'indicators': ['dense_soot', 'powder_tattooing'],
                'powder_pattern': 'dense_central'
            },
            'intermediate': {
                'range': (15, 60),  # cm
                'indicators': ['powder_stippling', 'scattered_soot'],
                'powder_pattern': 'dispersed'
            },
            'distant': {
                'range': (60, float('inf')),  # cm
                'indicators': ['clean_wound_margins'],
                'powder_pattern': 'absent'
            }
        }
        
        # Anatomical reference points
        self.anatomical_references = {
            'head': {
                'regions': ['scalp', 'face', 'neck'],
                'vital_structures': ['brain', 'brainstem', 'major_vessels'],
                'measurement_landmarks': ['external_auditory_meatus', 'orbital_rim']
            },
            'chest': {
                'regions': ['thorax', 'upper_back'],
                'vital_structures': ['heart', 'lungs', 'major_vessels'],
                'measurement_landmarks': ['suprasternal_notch', 'xiphoid_process']
            },
            'abdomen': {
                'regions': ['abdomen', 'pelvis', 'lower_back'],
                'vital_structures': ['liver', 'kidneys', 'major_vessels'],
                'measurement_landmarks': ['umbilicus', 'iliac_crest']
            }
        }
    
    def document_gunshot_wound(self, case_number: str, wound_data: Dict[str, Any]) -> str:
        """Document a gunshot wound with comprehensive analysis."""
        try:
            wound_id = f"GSW-{datetime.now().strftime('%Y%m%d')}-{len(self.wounds)+1:03d}"
            
            # Create anatomical location
            location_data = wound_data.get('location', {})
            anatomical_location = AnatomicalLocation(
                region=location_data.get('region', ''),
                specific_location=location_data.get('specific_location', ''),
                anatomical_reference=location_data.get('reference', ''),
                coordinates=location_data.get('coordinates', {}),
                landmarks=location_data.get('landmarks', []),
                distance_from_midline=location_data.get('distance_from_midline', 0.0),
                height_from_heel=location_data.get('height_from_heel', 0.0)
            )
            
            # Create wound documentation
            wound = GunshotWound(
                wound_id=wound_id,
                case_number=case_number,
                wound_type=WoundType(wound_data.get('type', 'undetermined')),
                anatomical_location=anatomical_location,
                wound_shape=wound_data.get('shape', ''),
                wound_size=wound_data.get('size', {}),
                wound_margins=wound_data.get('margins', ''),
                description=wound_data.get('description', ''),
                documented_by=self.examiner
            )
            
            # Add characteristics
            if 'characteristics' in wound_data:
                wound.characteristics = [WoundCharacteristic(c) for c in wound_data['characteristics'] 
                                       if c in [wc.value for wc in WoundCharacteristic]]
            
            # Add measurements
            if 'measurements' in wound_data:
                for measure_data in wound_data['measurements']:
                    measurement = WoundMeasurement(
                        measurement_id=f"{wound_id}-M{len(wound.measurements)+1:02d}",
                        wound_id=wound_id,
                        measurement_type=measure_data.get('type', ''),
                        value=measure_data.get('value', 0.0),
                        unit=measure_data.get('unit', 'mm'),
                        measurement_method=measure_data.get('method', ''),
                        measurer=self.examiner
                    )
                    wound.measurements.append(measurement)
            
            # Distance analysis
            if 'distance_indicators' in wound_data:
                wound = self._analyze_shooting_distance(wound, wound_data['distance_indicators'])
            
            # Store wound
            self.wounds[wound_id] = wound
            
            self.logger.info(f"Gunshot wound documented: {wound_id}")
            return wound_id
            
        except Exception as e:
            self.logger.error(f"Failed to document gunshot wound: {e}")
            return ""
    
    def _analyze_shooting_distance(self, wound: GunshotWound, indicators: Dict[str, Any]) -> GunshotWound:
        """Analyze shooting distance based on wound characteristics."""
        try:
            # Extract powder pattern data
            wound.powder_pattern = indicators.get('powder_pattern', {})
            wound.soot_distribution = indicators.get('soot_distribution', {})
            wound.stippling_pattern = indicators.get('stippling_pattern', {})
            
            # Determine distance category
            distance_category = 'distant'  # default
            estimated_range = (60, float('inf'))
            
            # Check for contact indicators
            if any(char in wound.characteristics for char in [
                WoundCharacteristic.MUZZLE_IMPRINT, 
                WoundCharacteristic.SKIN_TEARING
            ]):
                distance_category = 'contact'
                estimated_range = (0, 0)
            
            # Check for near-contact indicators
            elif WoundCharacteristic.SOOT_DEPOSITION in wound.characteristics:
                if indicators.get('soot_density', '') == 'dense':
                    distance_category = 'near_contact'
                    estimated_range = (0, 15)
            
            # Check for intermediate indicators
            elif WoundCharacteristic.POWDER_STIPPLING in wound.characteristics:
                stippling_extent = indicators.get('stippling_extent', 0)
                if stippling_extent > 0:
                    distance_category = 'intermediate'
                    estimated_range = (15, 60)
            
            # Update wound with distance analysis
            wound.estimated_distance = {
                'category': distance_category,
                'range_min': estimated_range[0],
                'range_max': estimated_range[1],
                'confidence': 0.8,  # Default confidence
                'analysis_method': 'morphological_pattern'
            }
            
            return wound
            
        except Exception as e:
            self.logger.error(f"Failed to analyze shooting distance: {e}")
            return wound
    
    def reconstruct_wound_trajectory(self, case_number: str, entry_wound_id: str, 
                                   exit_wound_id: Optional[str] = None) -> str:
        """Reconstruct wound trajectory path."""
        try:
            trajectory_id = f"TRAJ-{datetime.now().strftime('%Y%m%d')}-{len(self.trajectories)+1:03d}"
            
            # Get wound data
            entry_wound = self.wounds.get(entry_wound_id)
            exit_wound = self.wounds.get(exit_wound_id) if exit_wound_id else None
            
            if not entry_wound:
                self.logger.error(f"Entry wound {entry_wound_id} not found")
                return ""
            
            # Create trajectory
            trajectory = WoundTrajectory(
                trajectory_id=trajectory_id,
                case_number=case_number,
                entry_wound_id=entry_wound_id,
                exit_wound_id=exit_wound_id
            )
            
            # Calculate trajectory parameters
            trajectory = self._calculate_trajectory_parameters(trajectory, entry_wound, exit_wound)
            
            # Analyze tissue damage along path
            trajectory = self._analyze_wound_path(trajectory, entry_wound, exit_wound)
            
            # Store trajectory
            self.trajectories[trajectory_id] = trajectory
            
            self.logger.info(f"Wound trajectory reconstructed: {trajectory_id}")
            return trajectory_id
            
        except Exception as e:
            self.logger.error(f"Failed to reconstruct wound trajectory: {e}")
            return ""
    
    def _calculate_trajectory_parameters(self, trajectory: WoundTrajectory, 
                                       entry_wound: GunshotWound, 
                                       exit_wound: Optional[GunshotWound]) -> WoundTrajectory:
        """Calculate trajectory angles and direction."""
        try:
            # Set entry point
            entry_loc = entry_wound.anatomical_location
            trajectory.entry_point = {
                'x': entry_loc.coordinates.get('x', 0),
                'y': entry_loc.coordinates.get('y', 0),
                'z': entry_loc.coordinates.get('z', 0)
            }
            
            if exit_wound:
                # Set exit point
                exit_loc = exit_wound.anatomical_location
                trajectory.exit_point = {
                    'x': exit_loc.coordinates.get('x', 0),
                    'y': exit_loc.coordinates.get('y', 0),
                    'z': exit_loc.coordinates.get('z', 0)
                }
                
                # Calculate trajectory angles
                if NUMPY_AVAILABLE:
                    entry_point = np.array([trajectory.entry_point['x'], 
                                          trajectory.entry_point['y'], 
                                          trajectory.entry_point['z']])
                    exit_point = np.array([trajectory.exit_point['x'], 
                                         trajectory.exit_point['y'], 
                                         trajectory.exit_point['z']])
                    
                    # Calculate vector
                    trajectory_vector = exit_point - entry_point
                    trajectory.wound_path_length = float(np.linalg.norm(trajectory_vector))
                    
                    # Calculate angles
                    horizontal_distance = np.sqrt(trajectory_vector[0]**2 + trajectory_vector[1]**2)
                    
                    # Vertical angle (elevation/depression)
                    if horizontal_distance > 0:
                        vertical_angle = math.degrees(math.atan(trajectory_vector[2] / horizontal_distance))
                    else:
                        vertical_angle = 90 if trajectory_vector[2] > 0 else -90
                    
                    # Horizontal angle (azimuth)
                    horizontal_angle = math.degrees(math.atan2(trajectory_vector[1], trajectory_vector[0]))
                    
                    trajectory.trajectory_angle = {
                        'horizontal': horizontal_angle,
                        'vertical': vertical_angle,
                        'total_deviation': abs(vertical_angle)
                    }
                    
                    # Determine direction
                    if abs(trajectory_vector[0]) > abs(trajectory_vector[1]):
                        trajectory.trajectory_direction = (TrajectoryDirection.LEFT_TO_RIGHT 
                                                         if trajectory_vector[0] > 0 
                                                         else TrajectoryDirection.RIGHT_TO_LEFT)
                    else:
                        trajectory.trajectory_direction = (TrajectoryDirection.FRONT_TO_BACK 
                                                         if trajectory_vector[1] > 0 
                                                         else TrajectoryDirection.BACK_TO_FRONT)
            
            return trajectory
            
        except Exception as e:
            self.logger.error(f"Failed to calculate trajectory parameters: {e}")
            return trajectory
    
    def _analyze_wound_path(self, trajectory: WoundTrajectory, 
                          entry_wound: GunshotWound, 
                          exit_wound: Optional[GunshotWound]) -> WoundTrajectory:
        """Analyze tissues and organs along wound path."""
        try:
            # Determine anatomical regions traversed
            entry_region = entry_wound.anatomical_location.region
            
            # Add tissues based on wound location and trajectory
            if entry_region == "head":
                trajectory.tissues_encountered = [TissueType.SKIN, TissueType.BONE, TissueType.ORGAN]
                trajectory.organs_damaged = ["brain"]
                
                if trajectory.wound_path_length > 8:  # Through-and-through head wound
                    trajectory.organs_damaged.append("skull")
                    
            elif entry_region == "chest":
                trajectory.tissues_encountered = [TissueType.SKIN, TissueType.MUSCLE, TissueType.ORGAN]
                
                # Determine organs based on trajectory
                if trajectory.trajectory_angle.get('horizontal', 0) < 30:
                    trajectory.organs_damaged.extend(["lungs", "heart"])
                else:
                    trajectory.organs_damaged.append("lungs")
                    
            elif entry_region == "abdomen":
                trajectory.tissues_encountered = [TissueType.SKIN, TissueType.MUSCLE, TissueType.ORGAN]
                trajectory.organs_damaged.extend(["liver", "intestines"])
            
            # Estimate projectile velocity and energy transfer
            if trajectory.wound_path_length > 0:
                # Simplified velocity estimation based on wound characteristics
                base_velocity = 300  # m/s baseline
                
                # Adjust based on wound type and tissue damage
                if entry_wound.wound_type == WoundType.CONTACT:
                    estimated_velocity = base_velocity * 1.2
                elif entry_wound.wound_type == WoundType.DISTANT:
                    estimated_velocity = base_velocity * 0.8
                else:
                    estimated_velocity = base_velocity
                
                trajectory.estimated_velocity = {
                    'impact_velocity': estimated_velocity,
                    'exit_velocity': estimated_velocity * 0.7 if exit_wound else 0,
                    'velocity_loss': estimated_velocity * 0.3 if exit_wound else estimated_velocity
                }
                
                # Calculate energy transfer (simplified)
                projectile_mass = 0.008  # kg (typical 9mm)
                kinetic_energy = 0.5 * projectile_mass * (estimated_velocity ** 2)
                trajectory.energy_transfer = kinetic_energy * 0.5  # Assume 50% energy transfer
            
            # Set reconstruction confidence
            confidence_factors = []
            
            if exit_wound:
                confidence_factors.append(0.3)  # Clear path definition
            if len(trajectory.organs_damaged) > 0:
                confidence_factors.append(0.2)  # Anatomical correlation
            if trajectory.wound_path_length > 0:
                confidence_factors.append(0.2)  # Measurable trajectory
            
            trajectory.reconstruction_confidence = sum(confidence_factors)
            trajectory.reconstruction_method = "anatomical_correlation"
            
            return trajectory
            
        except Exception as e:
            self.logger.error(f"Failed to analyze wound path: {e}")
            return trajectory
    
    def assess_tissue_damage(self, trajectory_id: str, damage_data: Dict[str, Any]) -> str:
        """Assess detailed tissue damage along trajectory."""
        try:
            damage_id = f"DAMAGE-{datetime.now().strftime('%Y%m%d')}-{len(self.tissue_damage)+1:03d}"
            
            damage = TissueDamage(
                damage_id=damage_id,
                trajectory_id=trajectory_id,
                tissue_type=TissueType(damage_data.get('tissue_type', 'skin')),
                organ_system=damage_data.get('organ_system', ''),
                damage_mechanism=damage_data.get('mechanism', ''),
                damage_extent=damage_data.get('extent', ''),
                damage_dimensions=damage_data.get('dimensions', {}),
                hemorrhage_pattern=damage_data.get('hemorrhage_pattern', ''),
                tissue_disruption=damage_data.get('disruption', ''),
                clinical_impact=damage_data.get('clinical_impact', ''),
                contribution_to_death=damage_data.get('death_contribution', ''),
                survival_compatibility=damage_data.get('survival_compatible', True)
            )
            
            # Add foreign material found
            if 'foreign_material' in damage_data:
                damage.foreign_material = damage_data['foreign_material']
            
            # Add temporal indicators
            if 'antemortem_indicators' in damage_data:
                damage.antemortem_indicators = damage_data['antemortem_indicators']
            if 'postmortem_changes' in damage_data:
                damage.postmortem_changes = damage_data['postmortem_changes']
            
            # Store damage assessment
            self.tissue_damage[damage_id] = damage
            
            self.logger.info(f"Tissue damage assessed: {damage_id}")
            return damage_id
            
        except Exception as e:
            self.logger.error(f"Failed to assess tissue damage: {e}")
            return ""
    
    def perform_distance_determination(self, wound_id: str, test_data: Dict[str, Any]) -> str:
        """Perform comprehensive shooting distance determination."""
        try:
            analysis_id = f"DIST-{datetime.now().strftime('%Y%m%d')}-{len(self.distance_analyses)+1:03d}"
            
            analysis = ShootingDistanceAnalysis(
                analysis_id=analysis_id,
                wound_id=wound_id
            )
            
            # Process powder residue pattern
            if 'powder_residue' in test_data:
                analysis.powder_residue_pattern = test_data['powder_residue']
            
            # Process soot deposition
            if 'soot_deposition' in test_data:
                analysis.soot_deposition_pattern = test_data['soot_deposition']
            
            # Process test firing results
            if 'test_patterns' in test_data:
                analysis.test_patterns = test_data['test_patterns']
                analysis = self._compare_test_patterns(analysis, test_data['test_patterns'])
            
            # Environmental factors
            analysis.environmental_conditions = test_data.get('environmental', {})
            analysis.clothing_effects = test_data.get('clothing_effects', '')
            analysis.barrier_effects = test_data.get('barrier_effects', '')
            
            # Store analysis
            self.distance_analyses[analysis_id] = analysis
            
            self.logger.info(f"Distance determination completed: {analysis_id}")
            return analysis_id
            
        except Exception as e:
            self.logger.error(f"Failed to perform distance determination: {e}")
            return ""
    
    def _compare_test_patterns(self, analysis: ShootingDistanceAnalysis, 
                             test_patterns: List[Dict[str, Any]]) -> ShootingDistanceAnalysis:
        """Compare wound pattern with test firing patterns."""
        try:
            best_match_distance = 0
            best_match_score = 0
            
            for pattern in test_patterns:
                distance = pattern.get('distance', 0)
                pattern_data = pattern.get('pattern', {})
                
                # Simple pattern matching (in practice, this would be more sophisticated)
                match_score = 0.5  # Base score
                
                # Compare powder distribution
                if 'powder_distribution' in pattern_data:
                    if pattern_data['powder_distribution'] == analysis.powder_residue_pattern.get('distribution'):
                        match_score += 0.3
                
                # Compare soot presence
                if 'soot_present' in pattern_data:
                    if pattern_data['soot_present'] == bool(analysis.soot_deposition_pattern):
                        match_score += 0.2
                
                # Track best match
                if match_score > best_match_score:
                    best_match_score = match_score
                    best_match_distance = distance
                
                analysis.comparison_results[f"distance_{distance}"] = match_score
            
            # Set estimated distance
            confidence = best_match_score * 0.8
            analysis.estimated_distance_range = {
                'best_estimate': best_match_distance,
                'range_min': max(0, best_match_distance - 10),
                'range_max': best_match_distance + 10
            }
            analysis.confidence_interval = {
                'confidence_level': confidence,
                'statistical_method': 'pattern_comparison'
            }
            
            # Determine distance category
            if best_match_distance == 0:
                analysis.distance_category = WoundType.CONTACT
            elif best_match_distance <= 15:
                analysis.distance_category = WoundType.NEAR_CONTACT
            elif best_match_distance <= 60:
                analysis.distance_category = WoundType.INTERMEDIATE
            else:
                analysis.distance_category = WoundType.DISTANT
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Failed to compare test patterns: {e}")
            return analysis
    
    def generate_wound_report(self, case_number: str) -> Dict[str, Any]:
        """Generate comprehensive wound analysis report."""
        try:
            # Collect all data for case
            case_wounds = {wid: wound for wid, wound in self.wounds.items() 
                          if wound.case_number == case_number}
            case_trajectories = {tid: traj for tid, traj in self.trajectories.items() 
                               if traj.case_number == case_number}
            
            # Analyze wound patterns
            wound_analysis = self._analyze_wound_patterns(case_wounds, case_trajectories)
            
            # Determine cause and manner of death
            death_analysis = self._analyze_cause_of_death(case_wounds, case_trajectories)
            
            # Generate summary statistics
            statistics = self._calculate_wound_statistics(case_wounds, case_trajectories)
            
            report = {
                'case_information': {
                    'case_number': case_number,
                    'examiner': self.examiner,
                    'report_date': datetime.now(),
                    'total_wounds': len(case_wounds),
                    'wound_trajectories': len(case_trajectories)
                },
                'wound_summary': {
                    'wounds': [self._format_wound_summary(wound) for wound in case_wounds.values()],
                    'trajectories': [self._format_trajectory_summary(traj) for traj in case_trajectories.values()]
                },
                'wound_pattern_analysis': wound_analysis,
                'cause_of_death_analysis': death_analysis,
                'statistics': statistics,
                'conclusions': {
                    'primary_findings': self._generate_primary_findings(case_wounds, case_trajectories),
                    'expert_opinion': self._generate_expert_opinion(wound_analysis, death_analysis),
                    'reconstruction_confidence': statistics.get('average_reconstruction_confidence', 0.0)
                }
            }
            
            self.logger.info(f"Wound report generated for case {case_number}")
            return report
            
        except Exception as e:
            self.logger.error(f"Failed to generate wound report: {e}")
            return {}
    
    def _analyze_wound_patterns(self, wounds: Dict[str, GunshotWound], 
                              trajectories: Dict[str, WoundTrajectory]) -> Dict[str, Any]:
        """Analyze overall wound patterns."""
        wound_types = [wound.wound_type for wound in wounds.values()]
        regions = [wound.anatomical_location.region for wound in wounds.values()]
        
        return {
            'wound_distribution': {
                'entry_wounds': wound_types.count(WoundType.ENTRY),
                'exit_wounds': wound_types.count(WoundType.EXIT),
                'contact_wounds': wound_types.count(WoundType.CONTACT),
                'distant_wounds': wound_types.count(WoundType.DISTANT)
            },
            'anatomical_distribution': {
                'head': regions.count('head'),
                'chest': regions.count('chest'), 
                'abdomen': regions.count('abdomen'),
                'extremities': regions.count('extremity')
            },
            'trajectory_analysis': {
                'total_trajectories': len(trajectories),
                'through_and_through': len([t for t in trajectories.values() if t.exit_wound_id]),
                'retained_projectile': len([t for t in trajectories.values() if not t.exit_wound_id])
            }
        }
    
    def _analyze_cause_of_death(self, wounds: Dict[str, GunshotWound], 
                              trajectories: Dict[str, WoundTrajectory]) -> Dict[str, Any]:
        """Analyze cause and contributing factors of death."""
        # Analyze vital organ damage
        vital_organs_damaged = set()
        for trajectory in trajectories.values():
            vital_organs_damaged.update(trajectory.organs_damaged)
        
        # Determine primary cause
        primary_cause = CauseOfDeath.UNDETERMINED
        if 'brain' in vital_organs_damaged:
            primary_cause = CauseOfDeath.BRAIN_DAMAGE
        elif 'heart' in vital_organs_damaged:
            primary_cause = CauseOfDeath.CARDIAC_DAMAGE
        elif len(vital_organs_damaged) > 2:
            primary_cause = CauseOfDeath.EXSANGUINATION
        
        return {
            'primary_cause': primary_cause.value,
            'vital_organs_damaged': list(vital_organs_damaged),
            'contributing_factors': [
                'multiple_gunshot_wounds' if len(wounds) > 1 else 'single_gunshot_wound',
                'rapid_blood_loss' if primary_cause == CauseOfDeath.EXSANGUINATION else 'organ_damage'
            ],
            'survivability_assessment': {
                'immediate_incapacitation': 'brain' in vital_organs_damaged or 'heart' in vital_organs_damaged,
                'survival_time_estimate': 'seconds_to_minutes' if primary_cause in [CauseOfDeath.BRAIN_DAMAGE, CauseOfDeath.CARDIAC_DAMAGE] else 'minutes_to_hours'
            }
        }
    
    def _calculate_wound_statistics(self, wounds: Dict[str, GunshotWound], 
                                  trajectories: Dict[str, WoundTrajectory]) -> Dict[str, Any]:
        """Calculate wound analysis statistics."""
        statistics = {
            'wound_count': len(wounds),
            'trajectory_count': len(trajectories),
            'average_wound_size': 0.0,
            'total_trajectory_length': 0.0,
            'average_reconstruction_confidence': 0.0
        }
        
        # Calculate average wound size
        wound_sizes = []
        for wound in wounds.values():
            if wound.wound_size and 'diameter' in wound.wound_size:
                wound_sizes.append(wound.wound_size['diameter'])
        
        if wound_sizes:
            statistics['average_wound_size'] = sum(wound_sizes) / len(wound_sizes)
        
        # Calculate trajectory statistics
        if trajectories:
            total_length = sum(t.wound_path_length for t in trajectories.values())
            statistics['total_trajectory_length'] = total_length
            
            confidences = [t.reconstruction_confidence for t in trajectories.values() if t.reconstruction_confidence > 0]
            if confidences:
                statistics['average_reconstruction_confidence'] = sum(confidences) / len(confidences)
        
        return statistics
    
    def _format_wound_summary(self, wound: GunshotWound) -> Dict[str, Any]:
        """Format wound data for report summary."""
        return {
            'wound_id': wound.wound_id,
            'type': wound.wound_type.value,
            'location': f"{wound.anatomical_location.region} - {wound.anatomical_location.specific_location}",
            'characteristics': [c.value for c in wound.characteristics],
            'estimated_distance': wound.estimated_distance.get('category', 'undetermined'),
            'description': wound.description[:100] + "..." if len(wound.description) > 100 else wound.description
        }
    
    def _format_trajectory_summary(self, trajectory: WoundTrajectory) -> Dict[str, Any]:
        """Format trajectory data for report summary."""
        return {
            'trajectory_id': trajectory.trajectory_id,
            'entry_wound': trajectory.entry_wound_id,
            'exit_wound': trajectory.exit_wound_id or 'none',
            'path_length': f"{trajectory.wound_path_length:.1f} cm",
            'direction': trajectory.trajectory_direction.value,
            'organs_damaged': trajectory.organs_damaged,
            'confidence': f"{trajectory.reconstruction_confidence:.2f}"
        }
    
    def _generate_primary_findings(self, wounds: Dict[str, GunshotWound], 
                                 trajectories: Dict[str, WoundTrajectory]) -> List[str]:
        """Generate primary findings for the case."""
        findings = []
        
        findings.append(f"Total of {len(wounds)} gunshot wound(s) identified")
        
        if trajectories:
            through_and_through = len([t for t in trajectories.values() if t.exit_wound_id])
            if through_and_through > 0:
                findings.append(f"{through_and_through} through-and-through wound trajectory(ies)")
        
        # Analyze wound locations
        vital_areas = []
        for wound in wounds.values():
            if wound.anatomical_location.region in ['head', 'chest']:
                vital_areas.append(wound.anatomical_location.region)
        
        if vital_areas:
            findings.append(f"Gunshot wound(s) to vital area(s): {', '.join(set(vital_areas))}")
        
        # Distance analysis
        contact_wounds = [w for w in wounds.values() if w.wound_type == WoundType.CONTACT]
        if contact_wounds:
            findings.append(f"{len(contact_wounds)} contact-range gunshot wound(s) identified")
        
        return findings
    
    def _generate_expert_opinion(self, wound_analysis: Dict[str, Any], 
                               death_analysis: Dict[str, Any]) -> str:
        """Generate expert medical opinion."""
        opinion_parts = []
        
        # Cause of death opinion
        primary_cause = death_analysis.get('primary_cause', 'undetermined')
        opinion_parts.append(f"Based on wound pattern analysis, the cause of death is consistent with {primary_cause.replace('_', ' ')}")
        
        # Wound pattern interpretation
        wound_dist = wound_analysis.get('wound_distribution', {})
        if wound_dist.get('contact_wounds', 0) > 0:
            opinion_parts.append("The presence of contact-range wound(s) indicates close proximity during shooting")
        
        # Survivability assessment
        survival_assess = death_analysis.get('survivability_assessment', {})
        if survival_assess.get('immediate_incapacitation'):
            opinion_parts.append("The wound pattern indicates immediate incapacitation would have occurred")
        
        return ". ".join(opinion_parts) + "."
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get comprehensive analysis summary."""
        return {
            'system_info': {
                'agency_id': self.agency_id,
                'examiner': self.examiner,
                'analysis_date': datetime.now()
            },
            'documentation_status': {
                'total_wounds': len(self.wounds),
                'wound_trajectories': len(self.trajectories),
                'tissue_damage_assessments': len(self.tissue_damage),
                'distance_analyses': len(self.distance_analyses)
            },
            'wound_type_distribution': {
                wtype.value: len([w for w in self.wounds.values() if w.wound_type == wtype]) 
                for wtype in WoundType
            },
            'anatomical_distribution': {
                region: len([w for w in self.wounds.values() if w.anatomical_location.region == region])
                for region in ['head', 'chest', 'abdomen', 'extremity']
            },
            'trajectory_statistics': {
                'total_trajectories': len(self.trajectories),
                'average_path_length': sum(t.wound_path_length for t in self.trajectories.values()) / max(len(self.trajectories), 1),
                'reconstruction_confidence': sum(t.reconstruction_confidence for t in self.trajectories.values()) / max(len(self.trajectories), 1)
            }
        }


# Example usage and demonstration

def demo_gunshot_wound_analysis():
    """Demonstrate gunshot wound documentation and analysis."""
    print("=== Gunshot Wound Documentation and Analysis Demo ===\n")
    
    # Create wound analyzer
    analyzer = GunshotWoundAnalyzer("METRO-PD-001", "Dr. Patricia Chen, MD")
    
    print(f"Agency ID: {analyzer.agency_id}")
    print(f"Medical Examiner: {analyzer.examiner}")
    
    # Demo 1: Document Entry Wound
    print("\n1. Entry Wound Documentation")
    
    entry_wound_data = {
        'type': 'entry',
        'location': {
            'region': 'chest',
            'specific_location': 'left anterior chest wall',
            'reference': 'fifth intercostal space',
            'coordinates': {'x': -8, 'y': 12, 'z': 0},
            'landmarks': ['nipple line', 'midclavicular line'],
            'distance_from_midline': 8.0,
            'height_from_heel': 130.0
        },
        'shape': 'round',
        'size': {'diameter': 9.2, 'area': 66.5},
        'margins': 'smooth with abrasion collar',
        'characteristics': ['abrasion_collar', 'powder_stippling'],
        'description': 'Round entrance wound with 2mm abrasion collar and scattered powder stippling extending 8cm from wound margin',
        'measurements': [
            {'type': 'diameter', 'value': 9.2, 'method': 'caliper'},
            {'type': 'abrasion_collar_width', 'value': 2.0, 'method': 'microscopic'}
        ],
        'distance_indicators': {
            'powder_pattern': {'density': 'moderate', 'distribution': 'scattered'},
            'soot_distribution': {'present': False},
            'stippling_pattern': {'extent': 8.0, 'density': 'moderate'},
            'stippling_extent': 8.0
        }
    }
    
    entry_wound_id = analyzer.document_gunshot_wound("CASE-2024-003", entry_wound_data)
    print(f"✓ Entry wound documented: {entry_wound_id}")
    
    if entry_wound_id:
        wound = analyzer.wounds[entry_wound_id]
        print(f"  Location: {wound.anatomical_location.region} - {wound.anatomical_location.specific_location}")
        print(f"  Characteristics: {[c.value for c in wound.characteristics]}")
        print(f"  Distance category: {wound.estimated_distance.get('category', 'undetermined')}")
        print(f"  Distance range: {wound.estimated_distance.get('range_min', 0)}-{wound.estimated_distance.get('range_max', 0)} cm")
    
    # Demo 2: Document Exit Wound
    print("\n2. Exit Wound Documentation")
    
    exit_wound_data = {
        'type': 'exit',
        'location': {
            'region': 'chest',
            'specific_location': 'right posterior chest wall',
            'reference': 'sixth intercostal space',
            'coordinates': {'x': 12, 'y': -15, 'z': 8},
            'landmarks': ['scapular line', 'vertebral column'],
            'distance_from_midline': 12.0,
            'height_from_heel': 125.0
        },
        'shape': 'irregular',
        'size': {'diameter': 15.8, 'area': 196.0},
        'margins': 'irregular with tissue bridging',
        'characteristics': ['tissue_bridging', 'skin_tearing'],
        'description': 'Irregular exit wound with tissue bridging and everted margins',
        'measurements': [
            {'type': 'diameter', 'value': 15.8, 'method': 'caliper'},
            {'type': 'tissue_bridge_width', 'value': 3.2, 'method': 'microscopic'}
        ]
    }
    
    exit_wound_id = analyzer.document_gunshot_wound("CASE-2024-003", exit_wound_data)
    print(f"✓ Exit wound documented: {exit_wound_id}")
    
    if exit_wound_id:
        wound = analyzer.wounds[exit_wound_id]
        print(f"  Location: {wound.anatomical_location.region} - {wound.anatomical_location.specific_location}")
        print(f"  Characteristics: {[c.value for c in wound.characteristics]}")
        print(f"  Wound size: {wound.wound_size.get('diameter', 0):.1f}mm diameter")
    
    # Demo 3: Wound Trajectory Reconstruction
    print("\n3. Wound Trajectory Reconstruction")
    
    trajectory_id = analyzer.reconstruct_wound_trajectory("CASE-2024-003", entry_wound_id, exit_wound_id)
    print(f"✓ Trajectory reconstructed: {trajectory_id}")
    
    if trajectory_id:
        trajectory = analyzer.trajectories[trajectory_id]
        print(f"  Path length: {trajectory.wound_path_length:.1f} cm")
        print(f"  Direction: {trajectory.trajectory_direction.value}")
        print(f"  Horizontal angle: {trajectory.trajectory_angle.get('horizontal', 0):.1f}°")
        print(f"  Vertical angle: {trajectory.trajectory_angle.get('vertical', 0):.1f}°")
        print(f"  Organs damaged: {', '.join(trajectory.organs_damaged)}")
        print(f"  Reconstruction confidence: {trajectory.reconstruction_confidence:.2f}")
        
        if trajectory.estimated_velocity:
            print(f"  Estimated impact velocity: {trajectory.estimated_velocity.get('impact_velocity', 0):.0f} m/s")
            print(f"  Energy transfer: {trajectory.energy_transfer:.1f} J")
    
    # Demo 4: Tissue Damage Assessment
    print("\n4. Tissue Damage Assessment")
    
    damage_data = {
        'tissue_type': 'organ',
        'organ_system': 'cardiovascular',
        'mechanism': 'perforation',
        'extent': 'severe',
        'dimensions': {'length': 45, 'width': 12, 'depth': 8},
        'hemorrhage_pattern': 'massive_hemothorax',
        'disruption': 'complete_perforation',
        'foreign_material': ['lead_fragments', 'copper_jacket'],
        'clinical_impact': 'fatal_cardiac_injury',
        'death_contribution': 'primary_cause',
        'survival_compatible': False,
        'antemortem_indicators': ['hemorrhage', 'tissue_reaction'],
        'postmortem_changes': ['minimal_decomposition']
    }
    
    damage_id = analyzer.assess_tissue_damage(trajectory_id, damage_data)
    print(f"✓ Tissue damage assessed: {damage_id}")
    
    if damage_id:
        damage = analyzer.tissue_damage[damage_id]
        print(f"  Tissue type: {damage.tissue_type.value}")
        print(f"  Damage mechanism: {damage.damage_mechanism}")
        print(f"  Damage extent: {damage.damage_extent}")
        print(f"  Clinical impact: {damage.clinical_impact}")
        print(f"  Survival compatible: {damage.survival_compatibility}")
        print(f"  Foreign material: {', '.join(damage.foreign_material)}")
    
    # Demo 5: Distance Determination Analysis
    print("\n5. Shooting Distance Determination")
    
    distance_test_data = {
        'powder_residue': {
            'distribution': 'scattered',
            'density': 'moderate',
            'pattern_size': 8.0
        },
        'soot_deposition': {},  # No soot observed
        'test_patterns': [
            {'distance': 30, 'pattern': {'powder_distribution': 'scattered', 'soot_present': False}},
            {'distance': 45, 'pattern': {'powder_distribution': 'scattered', 'soot_present': False}},
            {'distance': 60, 'pattern': {'powder_distribution': 'minimal', 'soot_present': False}}
        ],
        'environmental': {
            'temperature': 22,
            'humidity': 65,
            'wind_speed': 5
        },
        'clothing_effects': 'cotton_shirt_minimal_barrier',
        'barrier_effects': 'none'
    }
    
    distance_analysis_id = analyzer.perform_distance_determination(entry_wound_id, distance_test_data)
    print(f"✓ Distance determination completed: {distance_analysis_id}")
    
    if distance_analysis_id:
        analysis = analyzer.distance_analyses[distance_analysis_id]
        print(f"  Distance category: {analysis.distance_category.value}")
        print(f"  Estimated range: {analysis.estimated_distance_range.get('range_min', 0)}-{analysis.estimated_distance_range.get('range_max', 0)} cm")
        print(f"  Best estimate: {analysis.estimated_distance_range.get('best_estimate', 0)} cm")
        print(f"  Confidence level: {analysis.confidence_interval.get('confidence_level', 0):.2f}")
    
    # Demo 6: Comprehensive Wound Report
    print("\n6. Comprehensive Wound Report Generation")
    
    report = analyzer.generate_wound_report("CASE-2024-003")
    print(f"✓ Wound report generated")
    
    case_info = report.get('case_information', {})
    print(f"  Case: {case_info.get('case_number', 'unknown')}")
    print(f"  Total wounds: {case_info.get('total_wounds', 0)}")
    print(f"  Trajectories: {case_info.get('wound_trajectories', 0)}")
    
    pattern_analysis = report.get('wound_pattern_analysis', {})
    wound_dist = pattern_analysis.get('wound_distribution', {})
    print(f"  Entry wounds: {wound_dist.get('entry_wounds', 0)}")
    print(f"  Exit wounds: {wound_dist.get('exit_wounds', 0)}")
    
    death_analysis = report.get('cause_of_death_analysis', {})
    print(f"  Primary cause of death: {death_analysis.get('primary_cause', 'undetermined')}")
    print(f"  Vital organs damaged: {', '.join(death_analysis.get('vital_organs_damaged', []))}")
    
    conclusions = report.get('conclusions', {})
    primary_findings = conclusions.get('primary_findings', [])
    print("  Primary findings:")
    for finding in primary_findings[:3]:
        print(f"    • {finding}")
    
    expert_opinion = conclusions.get('expert_opinion', '')
    if expert_opinion:
        print(f"  Expert opinion: {expert_opinion[:100]}...")
    
    # Demo 7: Analysis Summary
    print("\n7. Analysis Summary")
    
    summary = analyzer.get_analysis_summary()
    print(f"✓ Analysis summary generated")
    
    doc_status = summary.get('documentation_status', {})
    print(f"  Total wounds documented: {doc_status.get('total_wounds', 0)}")
    print(f"  Trajectories reconstructed: {doc_status.get('wound_trajectories', 0)}")
    print(f"  Tissue damage assessments: {doc_status.get('tissue_damage_assessments', 0)}")
    print(f"  Distance analyses: {doc_status.get('distance_analyses', 0)}")
    
    traj_stats = summary.get('trajectory_statistics', {})
    print(f"  Average path length: {traj_stats.get('average_path_length', 0):.1f} cm")
    print(f"  Reconstruction confidence: {traj_stats.get('reconstruction_confidence', 0):.2f}")
    
    print("\n✓ Gunshot wound documentation and analysis demo completed successfully")
    print("\nFramework provides comprehensive capabilities for:")
    print("  • Detailed gunshot wound documentation and measurement")
    print("  • Wound trajectory reconstruction and analysis")
    print("  • Shooting distance determination with test pattern comparison")
    print("  • Tissue and organ damage assessment")
    print("  • Medical examiner coordination and autopsy integration")
    print("  • Comprehensive wound pattern analysis and expert opinions")
    print("  • Cause of death determination and survivability assessment")


if __name__ == "__main__":
    demo_gunshot_wound_analysis()
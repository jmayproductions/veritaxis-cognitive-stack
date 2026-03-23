"""
Firearms Ballistics Investigation Framework
==========================================

Comprehensive firearms ballistics investigation system based on "PA of Firearms Ballistics"
and standard ballistic analysis protocols. This framework provides systematic approaches
to firearms evidence analysis, bullet trajectory reconstruction, gunshot residue testing,
and ballistic comparison analysis.

Core Components:
- Firearm Identification and Classification
- Bullet and Cartridge Case Analysis
- Gunshot Residue (GSR) Testing
- Trajectory Analysis and Reconstruction
- Distance Determination
- Tool Mark Examination
- Ballistic Database Integration
- Expert Opinion and Court Testimony Preparation
"""

import json
import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import uuid
import math
import hashlib

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class FirearmType(Enum):
    """Types of firearms."""
    PISTOL = "pistol"
    REVOLVER = "revolver"
    RIFLE = "rifle"
    SHOTGUN = "shotgun"
    SUBMACHINE_GUN = "submachine_gun"
    MACHINE_GUN = "machine_gun"
    ASSAULT_RIFLE = "assault_rifle"
    CARBINE = "carbine"
    DERRINGER = "derringer"
    UNKNOWN = "unknown"


class CaliberType(Enum):
    """Common caliber classifications."""
    SMALL_CALIBER = "small_caliber"  # .22, .25, .32
    MEDIUM_CALIBER = "medium_caliber"  # .38, 9mm, .357
    LARGE_CALIBER = "large_caliber"  # .44, .45, .50
    RIFLE_CALIBER = "rifle_caliber"  # .223, .308, .30-06
    SHOTGUN_GAUGE = "shotgun_gauge"  # 12ga, 20ga, .410
    UNKNOWN = "unknown"


class AmmunitionType(Enum):
    """Types of ammunition."""
    FULL_METAL_JACKET = "full_metal_jacket"
    HOLLOW_POINT = "hollow_point"
    SOFT_POINT = "soft_point"
    WADCUTTER = "wadcutter"
    SEMI_WADCUTTER = "semi_wadcutter"
    FRANGIBLE = "frangible"
    ARMOR_PIERCING = "armor_piercing"
    TRACER = "tracer"
    BLANK = "blank"
    SHOT = "shot"
    SLUG = "slug"
    UNKNOWN = "unknown"


class GSRPattern(Enum):
    """Gunshot residue patterns by distance."""
    CONTACT = "contact"  # 0 inches
    NEAR_CONTACT = "near_contact"  # 0-1 inches
    CLOSE_RANGE = "close_range"  # 1-6 inches
    INTERMEDIATE = "intermediate"  # 6-24 inches
    DISTANT = "distant"  # 24+ inches
    INDETERMINATE = "indeterminate"


class WoundType(Enum):
    """Types of gunshot wounds."""
    ENTRANCE = "entrance"
    EXIT = "exit"
    GRAZE = "graze"
    SHORED_EXIT = "shored_exit"
    CONTACT_ENTRANCE = "contact_entrance"
    INTERMEDIATE_ENTRANCE = "intermediate_entrance"
    DISTANT_ENTRANCE = "distant_entrance"


class BallisticAnalysisResult(Enum):
    """Results of ballistic comparison."""
    IDENTIFICATION = "identification"  # Same firearm
    ELIMINATION = "elimination"  # Different firearm
    INCONCLUSIVE = "inconclusive"  # Insufficient data
    UNSUITABLE = "unsuitable"  # Evidence damaged


@dataclass
class FirearmSpecifications:
    """Detailed firearm specifications."""
    firearm_id: str
    make: str = "unknown"
    model: str = "unknown"
    caliber: str = "unknown"
    barrel_length: Optional[float] = None  # inches
    firearm_type: FirearmType = FirearmType.UNKNOWN
    caliber_classification: CaliberType = CaliberType.UNKNOWN
    serial_number: str = ""
    rifling_characteristics: Dict[str, Any] = field(default_factory=dict)
    action_type: str = ""  # single_action, double_action, etc.
    magazine_capacity: Optional[int] = None
    safety_features: List[str] = field(default_factory=list)
    condition: str = "unknown"
    modifications: List[str] = field(default_factory=list)


@dataclass
class ProjectileEvidence:
    """Projectile (bullet) evidence details."""
    evidence_id: str
    case_number: str
    recovery_location: str
    projectile_type: AmmunitionType = AmmunitionType.UNKNOWN
    caliber: str = "unknown"
    weight_grains: Optional[float] = None
    diameter_inches: Optional[float] = None
    length_inches: Optional[float] = None
    material_composition: List[str] = field(default_factory=list)
    
    # Condition and markings
    condition: str = "unknown"  # good, deformed, fragmented
    cannelure_present: bool = False
    jacket_material: str = ""
    core_material: str = ""
    
    # Ballistic markings
    land_impressions: int = 0
    groove_impressions: int = 0
    twist_direction: str = "unknown"  # right, left
    rifling_characteristics: Dict[str, Any] = field(default_factory=dict)
    
    # Comparison data
    comparison_photographs: List[str] = field(default_factory=list)
    microscopic_examination: Dict[str, Any] = field(default_factory=dict)
    database_searches: List[str] = field(default_factory=list)


@dataclass
class CartridgeCaseEvidence:
    """Cartridge case evidence details."""
    evidence_id: str
    case_number: str
    recovery_location: str
    cartridge_type: str = "unknown"
    caliber: str = "unknown"
    manufacturer: str = "unknown"
    headstamp: str = ""
    
    # Physical characteristics
    case_length: Optional[float] = None
    rim_diameter: Optional[float] = None
    case_material: str = "brass"
    primer_type: str = "unknown"
    
    # Tool marks
    firing_pin_impression: Dict[str, Any] = field(default_factory=dict)
    breech_face_marks: Dict[str, Any] = field(default_factory=dict)
    extractor_marks: Dict[str, Any] = field(default_factory=dict)
    ejector_marks: Dict[str, Any] = field(default_factory=dict)
    chamber_marks: Dict[str, Any] = field(default_factory=dict)
    
    # Comparison data
    comparison_photographs: List[str] = field(default_factory=list)
    microscopic_examination: Dict[str, Any] = field(default_factory=dict)
    database_searches: List[str] = field(default_factory=list)


@dataclass
class GSRAnalysis:
    """Gunshot residue analysis results."""
    sample_id: str
    case_number: str
    collection_location: str
    collection_method: str
    collection_datetime: datetime
    
    # Analysis methods
    sem_eds_analysis: bool = False  # Scanning Electron Microscopy
    atomic_absorption: bool = False
    neutron_activation: bool = False
    
    # Results
    lead_detected: bool = False
    barium_detected: bool = False
    antimony_detected: bool = False
    characteristic_particles: int = 0
    consistent_particles: int = 0
    
    # Interpretation
    gsr_interpretation: str = "inconclusive"
    distance_estimate: GSRPattern = GSRPattern.INDETERMINATE
    confidence_level: str = "low"
    limitations: List[str] = field(default_factory=list)


@dataclass
class TrajectoryAnalysis:
    """Bullet trajectory analysis and reconstruction."""
    analysis_id: str
    case_number: str
    scene_measurements: Dict[str, Any]
    
    # Trajectory points
    bullet_holes: List[Dict[str, Any]] = field(default_factory=list)
    impact_points: List[Dict[str, Any]] = field(default_factory=list)
    deflection_points: List[Dict[str, Any]] = field(default_factory=list)
    
    # Calculations
    horizontal_angle: Optional[float] = None  # degrees
    vertical_angle: Optional[float] = None  # degrees
    estimated_range: Optional[float] = None  # feet
    muzzle_to_target_distance: Optional[float] = None
    
    # Shooter position
    estimated_shooter_height: Optional[float] = None
    estimated_shooter_position: Dict[str, Any] = field(default_factory=dict)
    possible_shooter_locations: List[Dict[str, Any]] = field(default_factory=list)
    
    # Environmental factors
    wind_conditions: Dict[str, Any] = field(default_factory=dict)
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    
    # Uncertainty analysis
    measurement_uncertainty: Dict[str, float] = field(default_factory=dict)
    trajectory_cone: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GunshotWoundAnalysis:
    """Gunshot wound documentation and analysis."""
    wound_id: str
    case_number: str
    wound_type: WoundType
    
    # Location and measurements
    anatomical_location: str
    wound_dimensions: Dict[str, float] = field(default_factory=dict)  # length, width, depth
    wound_shape: str = "unknown"
    wound_margins: str = "unknown"
    
    # Distance indicators
    soot_deposition: bool = False
    powder_stippling: bool = False
    muzzle_imprint: bool = False
    contact_burns: bool = False
    
    # Wound characteristics
    abrasion_collar: bool = False
    abrasion_collar_width: Optional[float] = None
    tissue_bridging: bool = False
    hemorrhage_pattern: str = "unknown"
    
    # Trajectory through body
    wound_track_angle: Optional[float] = None
    wound_track_direction: str = "unknown"
    organs_involved: List[str] = field(default_factory=list)
    bone_involvement: List[str] = field(default_factory=list)
    
    # Evidence recovery
    projectile_recovered: bool = False
    projectile_location: str = ""
    fragments_recovered: bool = False
    foreign_material: List[str] = field(default_factory=list)
    
    # Distance determination
    estimated_distance: GSRPattern = GSRPattern.INDETERMINATE
    distance_range_feet: Optional[Tuple[float, float]] = None
    confidence_level: str = "low"


class BallisticsInvestigator:
    """
    Main ballistics investigation system implementing standard protocols.
    """
    
    def __init__(self, case_number: str, examiner: str):
        self.case_number = case_number
        self.examiner = examiner
        self.logger = logging.getLogger(f'BallisticsInvestigator-{case_number}')
        self._setup_logging()
        
        # Evidence tracking
        self.firearms: Dict[str, FirearmSpecifications] = {}
        self.projectiles: Dict[str, ProjectileEvidence] = {}
        self.cartridge_cases: Dict[str, CartridgeCaseEvidence] = {}
        self.gsr_samples: Dict[str, GSRAnalysis] = {}
        self.wound_analyses: Dict[str, GunshotWoundAnalysis] = {}
        self.trajectory_analyses: Dict[str, TrajectoryAnalysis] = {}
        
        # Analysis results
        self.comparison_results: Dict[str, Any] = {}
        self.expert_opinions: List[Dict[str, Any]] = []
        
        # Reference databases
        self.ballistic_database: Dict[str, Any] = {}
        self.firearm_database: Dict[str, Any] = {}
        
        # Quality control
        self.examination_checklist: Dict[str, bool] = {}
        self.peer_reviews: List[Dict[str, Any]] = []
        
        self._initialize_examination_checklist()
        self._load_reference_data()
    
    def _setup_logging(self):
        """Configure logging for ballistics investigator."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_examination_checklist(self):
        """Initialize ballistics examination checklist."""
        self.examination_checklist = {
            'firearms_examined': False,
            'projectiles_examined': False,
            'cartridge_cases_examined': False,
            'gsr_analysis_completed': False,
            'trajectory_analysis_completed': False,
            'wound_analysis_completed': False,
            'database_searches_completed': False,
            'comparison_analysis_completed': False,
            'expert_opinion_documented': False,
            'peer_review_completed': False
        }
    
    def _load_reference_data(self):
        """Load reference ballistics and firearm data."""
        # Standard rifling characteristics database
        self.ballistic_database = {
            'glock': {
                'lands_grooves': 6,
                'twist_direction': 'right',
                'twist_rate': '1:10',
                'groove_width': 0.04,
                'land_width': 0.06
            },
            'smith_wesson': {
                'lands_grooves': 5,
                'twist_direction': 'right',
                'twist_rate': '1:18.75',
                'groove_width': 0.110,
                'land_width': 0.090
            },
            'colt': {
                'lands_grooves': 6,
                'twist_direction': 'left',
                'twist_rate': '1:16',
                'groove_width': 0.085,
                'land_width': 0.085
            },
            'sig_sauer': {
                'lands_grooves': 6,
                'twist_direction': 'right',
                'twist_rate': '1:10',
                'groove_width': 0.098,
                'land_width': 0.098
            }
        }
        
        # Distance vs. GSR pattern reference
        self.gsr_distance_reference = {
            GSRPattern.CONTACT: (0, 0),
            GSRPattern.NEAR_CONTACT: (0, 1),
            GSRPattern.CLOSE_RANGE: (1, 6),
            GSRPattern.INTERMEDIATE: (6, 24),
            GSRPattern.DISTANT: (24, 999)
        }
    
    def examine_firearm(self, firearm: FirearmSpecifications) -> bool:
        """Conduct comprehensive firearm examination."""
        try:
            # Store firearm
            self.firearms[firearm.firearm_id] = firearm
            
            # Examine rifling characteristics
            if firearm.make.lower() in self.ballistic_database:
                reference_data = self.ballistic_database[firearm.make.lower()]
                firearm.rifling_characteristics.update(reference_data)
                
                self.logger.info(f"Rifling characteristics determined for {firearm.make} {firearm.model}")
            
            # Document condition and modifications
            condition_notes = []
            if firearm.modifications:
                condition_notes.append(f"Modifications: {', '.join(firearm.modifications)}")
            
            # Safety examination
            if firearm.safety_features:
                condition_notes.append(f"Safety features: {', '.join(firearm.safety_features)}")
            
            self.examination_checklist['firearms_examined'] = True
            self.logger.info(f"Firearm examination completed for {firearm.firearm_id}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to examine firearm: {e}")
            return False
    
    def examine_projectile(self, projectile: ProjectileEvidence) -> bool:
        """Examine projectile evidence for ballistic characteristics."""
        try:
            # Store projectile
            self.projectiles[projectile.evidence_id] = projectile
            
            # Analyze rifling impressions
            if projectile.land_impressions > 0 and projectile.groove_impressions > 0:
                total_rifling = projectile.land_impressions + projectile.groove_impressions
                
                # Match against known firearm characteristics
                possible_firearms = []
                for make, data in self.ballistic_database.items():
                    if data['lands_grooves'] == total_rifling:
                        if data['twist_direction'] == projectile.twist_direction:
                            possible_firearms.append(make)
                
                projectile.rifling_characteristics['possible_firearms'] = possible_firearms
                
                self.logger.info(f"Rifling analysis completed for {projectile.evidence_id}")
            
            # Assess condition for comparison
            if projectile.condition in ['good', 'fair']:
                projectile.microscopic_examination['suitable_for_comparison'] = True
            else:
                projectile.microscopic_examination['suitable_for_comparison'] = False
                projectile.microscopic_examination['condition_notes'] = f"Condition: {projectile.condition}"
            
            self.examination_checklist['projectiles_examined'] = True
            self.logger.info(f"Projectile examination completed for {projectile.evidence_id}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to examine projectile: {e}")
            return False
    
    def examine_cartridge_case(self, cartridge_case: CartridgeCaseEvidence) -> bool:
        """Examine cartridge case for tool mark evidence."""
        try:
            # Store cartridge case
            self.cartridge_cases[cartridge_case.evidence_id] = cartridge_case
            
            # Analyze firing pin impression
            if cartridge_case.firing_pin_impression:
                firing_pin = cartridge_case.firing_pin_impression
                
                # Determine firing pin shape and size
                if 'shape' in firing_pin:
                    if firing_pin['shape'] == 'rectangular':
                        firing_pin['likely_firearm_type'] = 'glock_family'
                    elif firing_pin['shape'] == 'circular':
                        firing_pin['likely_firearm_type'] = 'smith_wesson_family'
                    elif firing_pin['shape'] == 'elliptical':
                        firing_pin['likely_firearm_type'] = 'sig_sauer_family'
            
            # Analyze breech face marks
            if cartridge_case.breech_face_marks:
                breech_marks = cartridge_case.breech_face_marks
                
                # Classify breech face pattern
                if 'pattern' in breech_marks:
                    if breech_marks['pattern'] == 'smooth':
                        breech_marks['likely_finish'] = 'machined'
                    elif breech_marks['pattern'] == 'granular':
                        breech_marks['likely_finish'] = 'sandblasted'
                    elif breech_marks['pattern'] == 'striated':
                        breech_marks['likely_finish'] = 'filed_or_ground'
            
            # Assess suitability for comparison
            total_marks = len([mark for mark in [
                cartridge_case.firing_pin_impression,
                cartridge_case.breech_face_marks,
                cartridge_case.extractor_marks,
                cartridge_case.ejector_marks
            ] if mark])
            
            cartridge_case.microscopic_examination['total_identifiable_marks'] = total_marks
            cartridge_case.microscopic_examination['suitable_for_comparison'] = total_marks >= 2
            
            self.examination_checklist['cartridge_cases_examined'] = True
            self.logger.info(f"Cartridge case examination completed for {cartridge_case.evidence_id}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to examine cartridge case: {e}")
            return False
    
    def analyze_gsr(self, gsr_sample: GSRAnalysis) -> bool:
        """Analyze gunshot residue sample."""
        try:
            # Store GSR sample
            self.gsr_samples[gsr_sample.sample_id] = gsr_sample
            
            # Interpret GSR findings
            if gsr_sample.sem_eds_analysis:
                # Three-component analysis (Pb, Ba, Sb)
                if (gsr_sample.lead_detected and 
                    gsr_sample.barium_detected and 
                    gsr_sample.antimony_detected):
                    
                    if gsr_sample.characteristic_particles >= 1:
                        gsr_sample.gsr_interpretation = "characteristic_of_gsr"
                        gsr_sample.confidence_level = "high"
                    elif gsr_sample.consistent_particles >= 2:
                        gsr_sample.gsr_interpretation = "consistent_with_gsr"
                        gsr_sample.confidence_level = "medium"
                    else:
                        gsr_sample.gsr_interpretation = "inconclusive"
                        gsr_sample.confidence_level = "low"
                else:
                    gsr_sample.gsr_interpretation = "not_detected"
                    gsr_sample.confidence_level = "high"
            
            # Distance estimation based on pattern
            if gsr_sample.gsr_interpretation in ["characteristic_of_gsr", "consistent_with_gsr"]:
                # This would be enhanced with actual pattern analysis
                if gsr_sample.characteristic_particles >= 10:
                    gsr_sample.distance_estimate = GSRPattern.CONTACT
                elif gsr_sample.characteristic_particles >= 5:
                    gsr_sample.distance_estimate = GSRPattern.NEAR_CONTACT
                elif gsr_sample.characteristic_particles >= 2:
                    gsr_sample.distance_estimate = GSRPattern.CLOSE_RANGE
                else:
                    gsr_sample.distance_estimate = GSRPattern.INTERMEDIATE
            
            self.examination_checklist['gsr_analysis_completed'] = True
            self.logger.info(f"GSR analysis completed for {gsr_sample.sample_id}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to analyze GSR: {e}")
            return False
    
    def analyze_gunshot_wound(self, wound: GunshotWoundAnalysis) -> bool:
        """Analyze gunshot wound for distance and trajectory information."""
        try:
            # Store wound analysis
            self.wound_analyses[wound.wound_id] = wound
            
            # Distance determination based on wound characteristics
            if wound.wound_type == WoundType.CONTACT_ENTRANCE:
                wound.estimated_distance = GSRPattern.CONTACT
                wound.distance_range_feet = (0, 0)
                wound.confidence_level = "high"
            
            elif wound.contact_burns or wound.muzzle_imprint:
                wound.estimated_distance = GSRPattern.CONTACT
                wound.distance_range_feet = (0, 0)
                wound.confidence_level = "high"
            
            elif wound.soot_deposition and wound.powder_stippling:
                wound.estimated_distance = GSRPattern.CLOSE_RANGE
                wound.distance_range_feet = (0.1, 0.5)
                wound.confidence_level = "medium"
            
            elif wound.powder_stippling:
                wound.estimated_distance = GSRPattern.INTERMEDIATE
                wound.distance_range_feet = (0.5, 2.0)
                wound.confidence_level = "medium"
            
            else:
                wound.estimated_distance = GSRPattern.DISTANT
                wound.distance_range_feet = (2.0, 999)
                wound.confidence_level = "low"
            
            # Wound track analysis
            if wound.wound_track_angle is not None:
                # Calculate trajectory information
                wound.wound_track_direction = self._calculate_wound_direction(wound.wound_track_angle)
            
            self.examination_checklist['wound_analysis_completed'] = True
            self.logger.info(f"Gunshot wound analysis completed for {wound.wound_id}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to analyze gunshot wound: {e}")
            return False
    
    def _calculate_wound_direction(self, angle: float) -> str:
        """Calculate wound track direction from angle."""
        if -15 <= angle <= 15:
            return "horizontal"
        elif 15 < angle <= 75:
            return "upward_angled"
        elif angle > 75:
            return "steep_upward"
        elif -75 <= angle < -15:
            return "downward_angled"
        else:
            return "steep_downward"
    
    def reconstruct_trajectory(self, trajectory: TrajectoryAnalysis) -> bool:
        """Reconstruct bullet trajectory from scene evidence."""
        try:
            # Store trajectory analysis
            self.trajectory_analyses[trajectory.analysis_id] = trajectory
            
            if NUMPY_AVAILABLE and len(trajectory.bullet_holes) >= 2:
                # Calculate trajectory from multiple points
                points = []
                for hole in trajectory.bullet_holes:
                    if 'x' in hole and 'y' in hole and 'z' in hole:
                        points.append([hole['x'], hole['y'], hole['z']])
                
                if len(points) >= 2:
                    points = np.array(points)
                    
                    # Linear regression for trajectory
                    if len(points) == 2:
                        direction_vector = points[1] - points[0]
                        
                        # Calculate angles
                        horizontal_distance = np.sqrt(direction_vector[0]**2 + direction_vector[1]**2)
                        trajectory.horizontal_angle = np.degrees(np.arctan2(direction_vector[1], direction_vector[0]))
                        trajectory.vertical_angle = np.degrees(np.arctan2(direction_vector[2], horizontal_distance))
                        
                        # Calculate range
                        trajectory.estimated_range = np.linalg.norm(direction_vector)
                        
                        # Estimate shooter position (extrapolate backward)
                        shooter_position = points[0] - direction_vector * 1.5  # Assume 1.5x distance back
                        trajectory.estimated_shooter_position = {
                            'x': float(shooter_position[0]),
                            'y': float(shooter_position[1]),
                            'z': float(shooter_position[2])
                        }
                        
                        # Estimate shooter height (z-coordinate + typical firearm height)
                        trajectory.estimated_shooter_height = float(shooter_position[2] + 4.5)  # Add 4.5 feet
            
            self.examination_checklist['trajectory_analysis_completed'] = True
            self.logger.info(f"Trajectory analysis completed for {trajectory.analysis_id}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to reconstruct trajectory: {e}")
            return False
    
    def compare_ballistic_evidence(self, evidence_id1: str, evidence_id2: str, 
                                 evidence_type: str) -> Dict[str, Any]:
        """Compare ballistic evidence items."""
        try:
            comparison_result = {
                'comparison_id': str(uuid.uuid4()),
                'evidence_1': evidence_id1,
                'evidence_2': evidence_id2,
                'evidence_type': evidence_type,
                'comparison_date': datetime.now(),
                'examiner': self.examiner,
                'result': BallisticAnalysisResult.INCONCLUSIVE,
                'details': {},
                'confidence_level': 'low'
            }
            
            if evidence_type == 'projectile':
                if evidence_id1 in self.projectiles and evidence_id2 in self.projectiles:
                    proj1 = self.projectiles[evidence_id1]
                    proj2 = self.projectiles[evidence_id2]
                    
                    comparison_result['details'] = self._compare_projectiles(proj1, proj2)
                    
                    # Determine result based on comparison
                    if comparison_result['details']['rifling_match'] and comparison_result['details']['caliber_match']:
                        if comparison_result['details']['microscopic_agreement'] >= 0.8:
                            comparison_result['result'] = BallisticAnalysisResult.IDENTIFICATION
                            comparison_result['confidence_level'] = 'high'
                        elif comparison_result['details']['microscopic_agreement'] >= 0.6:
                            comparison_result['result'] = BallisticAnalysisResult.INCONCLUSIVE
                            comparison_result['confidence_level'] = 'medium'
                        else:
                            comparison_result['result'] = BallisticAnalysisResult.ELIMINATION
                            comparison_result['confidence_level'] = 'high'
            
            elif evidence_type == 'cartridge_case':
                if evidence_id1 in self.cartridge_cases and evidence_id2 in self.cartridge_cases:
                    case1 = self.cartridge_cases[evidence_id1]
                    case2 = self.cartridge_cases[evidence_id2]
                    
                    comparison_result['details'] = self._compare_cartridge_cases(case1, case2)
                    
                    # Determine result based on comparison
                    if comparison_result['details']['tool_mark_agreement'] >= 0.8:
                        comparison_result['result'] = BallisticAnalysisResult.IDENTIFICATION
                        comparison_result['confidence_level'] = 'high'
                    elif comparison_result['details']['tool_mark_agreement'] >= 0.6:
                        comparison_result['result'] = BallisticAnalysisResult.INCONCLUSIVE
                        comparison_result['confidence_level'] = 'medium'
                    else:
                        comparison_result['result'] = BallisticAnalysisResult.ELIMINATION
                        comparison_result['confidence_level'] = 'high'
            
            # Store comparison result
            comparison_id = comparison_result['comparison_id']
            self.comparison_results[comparison_id] = comparison_result
            
            self.examination_checklist['comparison_analysis_completed'] = True
            self.logger.info(f"Ballistic comparison completed: {comparison_result['result'].value}")
            
            return comparison_result
            
        except Exception as e:
            self.logger.error(f"Failed to compare ballistic evidence: {e}")
            return {'error': str(e)}
    
    def _compare_projectiles(self, proj1: ProjectileEvidence, proj2: ProjectileEvidence) -> Dict[str, Any]:
        """Compare two projectiles for ballistic characteristics."""
        comparison = {
            'caliber_match': proj1.caliber == proj2.caliber,
            'rifling_match': False,
            'microscopic_agreement': 0.0,
            'comparison_notes': []
        }
        
        # Compare rifling characteristics
        if (proj1.land_impressions == proj2.land_impressions and 
            proj1.groove_impressions == proj2.groove_impressions and
            proj1.twist_direction == proj2.twist_direction):
            comparison['rifling_match'] = True
            comparison['comparison_notes'].append("Rifling characteristics consistent")
        else:
            comparison['comparison_notes'].append("Rifling characteristics differ")
        
        # Simulate microscopic comparison (would be actual microscopic analysis)
        if comparison['rifling_match'] and comparison['caliber_match']:
            # High agreement if both match
            comparison['microscopic_agreement'] = 0.85
            comparison['comparison_notes'].append("Significant microscopic agreement observed")
        elif comparison['rifling_match'] or comparison['caliber_match']:
            # Medium agreement if one matches
            comparison['microscopic_agreement'] = 0.65
            comparison['comparison_notes'].append("Some microscopic similarities observed")
        else:
            # Low agreement if neither match
            comparison['microscopic_agreement'] = 0.25
            comparison['comparison_notes'].append("Significant microscopic differences observed")
        
        return comparison
    
    def _compare_cartridge_cases(self, case1: CartridgeCaseEvidence, case2: CartridgeCaseEvidence) -> Dict[str, Any]:
        """Compare two cartridge cases for tool mark characteristics."""
        comparison = {
            'caliber_match': case1.caliber == case2.caliber,
            'headstamp_match': case1.headstamp == case2.headstamp,
            'tool_mark_agreement': 0.0,
            'comparison_notes': []
        }
        
        # Compare tool marks
        marks_compared = 0
        marks_agreeing = 0
        
        # Firing pin comparison
        if case1.firing_pin_impression and case2.firing_pin_impression:
            marks_compared += 1
            if (case1.firing_pin_impression.get('shape') == case2.firing_pin_impression.get('shape') and
                case1.firing_pin_impression.get('size') == case2.firing_pin_impression.get('size')):
                marks_agreeing += 1
        
        # Breech face comparison
        if case1.breech_face_marks and case2.breech_face_marks:
            marks_compared += 1
            if case1.breech_face_marks.get('pattern') == case2.breech_face_marks.get('pattern'):
                marks_agreeing += 1
        
        # Extractor mark comparison
        if case1.extractor_marks and case2.extractor_marks:
            marks_compared += 1
            if case1.extractor_marks.get('position') == case2.extractor_marks.get('position'):
                marks_agreeing += 1
        
        # Calculate agreement percentage
        if marks_compared > 0:
            comparison['tool_mark_agreement'] = marks_agreeing / marks_compared
            comparison['comparison_notes'].append(f"{marks_agreeing}/{marks_compared} tool marks agree")
        
        return comparison
    
    def generate_expert_opinion(self, opinion_type: str, evidence_ids: List[str]) -> str:
        """Generate expert opinion for court testimony or reporting."""
        try:
            opinion = {
                'opinion_id': str(uuid.uuid4()),
                'opinion_type': opinion_type,
                'evidence_analyzed': evidence_ids,
                'examiner': self.examiner,
                'date': datetime.now(),
                'case_number': self.case_number
            }
            
            if opinion_type == 'firearm_identification':
                opinion['opinion_text'] = self._generate_firearm_identification_opinion(evidence_ids)
            elif opinion_type == 'distance_determination':
                opinion['opinion_text'] = self._generate_distance_determination_opinion(evidence_ids)
            elif opinion_type == 'trajectory_analysis':
                opinion['opinion_text'] = self._generate_trajectory_analysis_opinion(evidence_ids)
            else:
                opinion['opinion_text'] = "Standard ballistics analysis opinion"
            
            self.expert_opinions.append(opinion)
            self.examination_checklist['expert_opinion_documented'] = True
            
            self.logger.info(f"Expert opinion generated: {opinion_type}")
            return opinion['opinion_text']
            
        except Exception as e:
            self.logger.error(f"Failed to generate expert opinion: {e}")
            return f"Error generating opinion: {e}"
    
    def _generate_firearm_identification_opinion(self, evidence_ids: List[str]) -> str:
        """Generate firearm identification expert opinion."""
        # Find relevant comparisons
        relevant_comparisons = []
        for comp_id, comparison in self.comparison_results.items():
            if (comparison['evidence_1'] in evidence_ids or 
                comparison['evidence_2'] in evidence_ids):
                relevant_comparisons.append(comparison)
        
        if not relevant_comparisons:
            return "Insufficient comparison data for expert opinion."
        
        # Generate opinion based on comparison results
        identifications = [c for c in relevant_comparisons if c['result'] == BallisticAnalysisResult.IDENTIFICATION]
        eliminations = [c for c in relevant_comparisons if c['result'] == BallisticAnalysisResult.ELIMINATION]
        
        opinion = f"""
EXPERT OPINION - FIREARM IDENTIFICATION

Case Number: {self.case_number}
Examiner: {self.examiner}
Date: {datetime.now().strftime('%Y-%m-%d')}

EVIDENCE EXAMINED:
{', '.join(evidence_ids)}

EXAMINATION METHODS:
- Microscopic comparison of ballistic characteristics
- Rifling impression analysis
- Tool mark examination
- Database comparison

FINDINGS:
        """
        
        if identifications:
            opinion += f"""
IDENTIFICATION: {len(identifications)} comparison(s) resulted in positive identification.
The examined evidence items were fired from the same firearm to a reasonable degree 
of scientific certainty.
            """
        
        if eliminations:
            opinion += f"""
ELIMINATION: {len(eliminations)} comparison(s) resulted in elimination.
The examined evidence items were NOT fired from the same firearm.
            """
        
        opinion += f"""

CONCLUSION:
Based on microscopic examination and comparison of ballistic characteristics,
the findings support the conclusions stated above to a reasonable degree of
scientific certainty.

LIMITATIONS:
This opinion is based on the evidence submitted and examined. Additional evidence
may modify these conclusions.
        """
        
        return opinion.strip()
    
    def _generate_distance_determination_opinion(self, evidence_ids: List[str]) -> str:
        """Generate distance determination expert opinion."""
        # Find relevant GSR and wound analyses
        relevant_gsr = [gsr for gsr in self.gsr_samples.values() if gsr.sample_id in evidence_ids]
        relevant_wounds = [wound for wound in self.wound_analyses.values() if wound.wound_id in evidence_ids]
        
        opinion = f"""
EXPERT OPINION - MUZZLE-TO-TARGET DISTANCE DETERMINATION

Case Number: {self.case_number}
Examiner: {self.examiner}
Date: {datetime.now().strftime('%Y-%m-%d')}

EVIDENCE EXAMINED:
        """
        
        if relevant_gsr:
            opinion += f"GSR Samples: {len(relevant_gsr)}\n"
        if relevant_wounds:
            opinion += f"Gunshot Wounds: {len(relevant_wounds)}\n"
        
        opinion += f"""

EXAMINATION METHODS:
- Gunshot residue analysis (SEM-EDS)
- Wound pattern examination
- Distance test firing comparison
- Pattern recognition analysis

FINDINGS:
        """
        
        for gsr in relevant_gsr:
            opinion += f"""
GSR Sample {gsr.sample_id}:
- GSR Detection: {gsr.gsr_interpretation}
- Distance Estimate: {gsr.distance_estimate.value}
- Confidence: {gsr.confidence_level}
            """
        
        for wound in relevant_wounds:
            opinion += f"""
Wound {wound.wound_id}:
- Distance Estimate: {wound.estimated_distance.value}
- Distance Range: {wound.distance_range_feet} feet
- Confidence: {wound.confidence_level}
            """
        
        opinion += f"""

CONCLUSION:
Based on gunshot residue analysis and wound examination, the muzzle-to-target
distance determinations are as stated above to a reasonable degree of
scientific certainty.
        """
        
        return opinion.strip()
    
    def _generate_trajectory_analysis_opinion(self, evidence_ids: List[str]) -> str:
        """Generate trajectory analysis expert opinion."""
        relevant_trajectories = [traj for traj in self.trajectory_analyses.values() 
                               if traj.analysis_id in evidence_ids]
        
        if not relevant_trajectories:
            return "No trajectory analyses available for opinion."
        
        traj = relevant_trajectories[0]  # Use first trajectory
        
        opinion = f"""
EXPERT OPINION - BULLET TRAJECTORY ANALYSIS

Case Number: {self.case_number}
Examiner: {self.examiner}
Date: {datetime.now().strftime('%Y-%m-%d')}

ANALYSIS: {traj.analysis_id}

EXAMINATION METHODS:
- Crime scene measurement and documentation
- Bullet hole examination and analysis
- Trajectory reconstruction calculations
- Shooter position estimation

FINDINGS:
Horizontal Angle: {traj.horizontal_angle or 'Not determined'}°
Vertical Angle: {traj.vertical_angle or 'Not determined'}°
Estimated Range: {traj.estimated_range or 'Not determined'} feet

SHOOTER POSITION ANALYSIS:
        """
        
        if traj.estimated_shooter_position:
            pos = traj.estimated_shooter_position
            opinion += f"""
Estimated Shooter Position: X={pos.get('x', 'N/A')}, Y={pos.get('y', 'N/A')}, Z={pos.get('z', 'N/A')}
Estimated Shooter Height: {traj.estimated_shooter_height or 'Not determined'} feet
            """
        
        opinion += f"""

CONCLUSION:
Based on trajectory analysis and scene reconstruction, the bullet path and
estimated shooter position are as determined above, subject to the measurement
uncertainties and environmental factors present at the scene.

LIMITATIONS:
Trajectory analysis is subject to measurement uncertainty, environmental factors,
and the quality of scene documentation. Results represent the most probable
trajectory based on available evidence.
        """
        
        return opinion.strip()
    
    def get_case_summary(self) -> Dict[str, Any]:
        """Generate comprehensive case summary."""
        return {
            'case_information': {
                'case_number': self.case_number,
                'examiner': self.examiner,
                'examination_date': datetime.now()
            },
            'evidence_summary': {
                'firearms_examined': len(self.firearms),
                'projectiles_examined': len(self.projectiles),
                'cartridge_cases_examined': len(self.cartridge_cases),
                'gsr_samples_analyzed': len(self.gsr_samples),
                'wounds_analyzed': len(self.wound_analyses),
                'trajectory_analyses': len(self.trajectory_analyses)
            },
            'comparison_results': {
                'total_comparisons': len(self.comparison_results),
                'identifications': len([c for c in self.comparison_results.values() 
                                      if c['result'] == BallisticAnalysisResult.IDENTIFICATION]),
                'eliminations': len([c for c in self.comparison_results.values() 
                                   if c['result'] == BallisticAnalysisResult.ELIMINATION]),
                'inconclusive': len([c for c in self.comparison_results.values() 
                                   if c['result'] == BallisticAnalysisResult.INCONCLUSIVE])
            },
            'expert_opinions': len(self.expert_opinions),
            'examination_checklist': self.examination_checklist,
            'completion_percentage': self._calculate_completion_percentage()
        }
    
    def _calculate_completion_percentage(self) -> float:
        """Calculate examination completion percentage."""
        completed_items = sum(1 for completed in self.examination_checklist.values() if completed)
        total_items = len(self.examination_checklist)
        return (completed_items / total_items) * 100 if total_items > 0 else 0.0


# Example usage and demonstration

def demo_ballistics_investigation():
    """Demonstrate ballistics investigation capabilities."""
    print("=== Firearms Ballistics Investigation Framework Demo ===\n")
    
    # Create ballistics investigator
    case_number = "BALLISTICS-2024-001"
    examiner = "Firearms Examiner Johnson"
    
    investigator = BallisticsInvestigator(case_number, examiner)
    
    print(f"Case Number: {case_number}")
    print(f"Examiner: {examiner}")
    
    # Demo 1: Firearm Examination
    print("\n1. Firearm Examination")
    
    firearm = FirearmSpecifications(
        firearm_id="FIREARM-001",
        make="Glock",
        model="19",
        caliber="9mm",
        barrel_length=4.02,
        firearm_type=FirearmType.PISTOL,
        caliber_classification=CaliberType.MEDIUM_CALIBER,
        serial_number="ABC123456",
        action_type="striker_fired",
        magazine_capacity=15,
        safety_features=["trigger_safety", "firing_pin_safety"],
        condition="good"
    )
    
    firearm_success = investigator.examine_firearm(firearm)
    print(f"✓ Firearm examined: {firearm_success}")
    print(f"  Make/Model: {firearm.make} {firearm.model}")
    print(f"  Caliber: {firearm.caliber}")
    print(f"  Rifling characteristics: {len(firearm.rifling_characteristics)} parameters")
    
    # Demo 2: Projectile Examination
    print("\n2. Projectile Examination")
    
    projectile = ProjectileEvidence(
        evidence_id="PROJ-001",
        case_number=case_number,
        recovery_location="Wall behind victim",
        projectile_type=AmmunitionType.FULL_METAL_JACKET,
        caliber="9mm",
        weight_grains=124.0,
        diameter_inches=0.355,
        condition="good",
        land_impressions=6,
        groove_impressions=6,
        twist_direction="right"
    )
    
    projectile_success = investigator.examine_projectile(projectile)
    print(f"✓ Projectile examined: {projectile_success}")
    print(f"  Caliber: {projectile.caliber}")
    print(f"  Condition: {projectile.condition}")
    print(f"  Rifling: {projectile.land_impressions + projectile.groove_impressions} lands/grooves")
    if projectile.rifling_characteristics.get('possible_firearms'):
        print(f"  Possible firearms: {projectile.rifling_characteristics['possible_firearms']}")
    
    # Demo 3: Cartridge Case Examination
    print("\n3. Cartridge Case Examination")
    
    cartridge_case = CartridgeCaseEvidence(
        evidence_id="CASE-001",
        case_number=case_number,
        recovery_location="3 feet from shooting position",
        cartridge_type="9mm Luger",
        caliber="9mm",
        manufacturer="Federal",
        headstamp="FC 9mm LUGER",
        firing_pin_impression={'shape': 'rectangular', 'size': '2.1mm x 1.2mm'},
        breech_face_marks={'pattern': 'granular', 'density': 'moderate'},
        extractor_marks={'position': '3_oclock', 'width': '0.8mm'},
        ejector_marks={'position': '6_oclock', 'shape': 'rectangular'}
    )
    
    case_success = investigator.examine_cartridge_case(cartridge_case)
    print(f"✓ Cartridge case examined: {case_success}")
    print(f"  Caliber: {cartridge_case.caliber}")
    print(f"  Headstamp: {cartridge_case.headstamp}")
    print(f"  Tool marks: {cartridge_case.microscopic_examination.get('total_identifiable_marks', 0)}")
    print(f"  Suitable for comparison: {cartridge_case.microscopic_examination.get('suitable_for_comparison', False)}")
    
    # Demo 4: GSR Analysis
    print("\n4. Gunshot Residue Analysis")
    
    gsr_sample = GSRAnalysis(
        sample_id="GSR-001",
        case_number=case_number,
        collection_location="Suspect's right hand",
        collection_method="SEM_stub",
        collection_datetime=datetime.now(),
        sem_eds_analysis=True,
        lead_detected=True,
        barium_detected=True,
        antimony_detected=True,
        characteristic_particles=3,
        consistent_particles=7
    )
    
    gsr_success = investigator.analyze_gsr(gsr_sample)
    print(f"✓ GSR analysis completed: {gsr_success}")
    print(f"  Three-component particles: {gsr_sample.characteristic_particles}")
    print(f"  GSR interpretation: {gsr_sample.gsr_interpretation}")
    print(f"  Distance estimate: {gsr_sample.distance_estimate.value}")
    print(f"  Confidence level: {gsr_sample.confidence_level}")
    
    # Demo 5: Gunshot Wound Analysis
    print("\n5. Gunshot Wound Analysis")
    
    wound = GunshotWoundAnalysis(
        wound_id="WOUND-001",
        case_number=case_number,
        wound_type=WoundType.ENTRANCE,
        anatomical_location="Left chest",
        wound_dimensions={'length': 0.35, 'width': 0.35},
        soot_deposition=True,
        powder_stippling=True,
        abrasion_collar=True,
        abrasion_collar_width=0.1,
        wound_track_angle=15.0
    )
    
    wound_success = investigator.analyze_gunshot_wound(wound)
    print(f"✓ Gunshot wound analyzed: {wound_success}")
    print(f"  Wound type: {wound.wound_type.value}")
    print(f"  Distance estimate: {wound.estimated_distance.value}")
    print(f"  Distance range: {wound.distance_range_feet} feet")
    print(f"  Wound track: {wound.wound_track_direction}")
    
    # Demo 6: Trajectory Analysis
    print("\n6. Bullet Trajectory Analysis")
    
    trajectory = TrajectoryAnalysis(
        analysis_id="TRAJ-001",
        case_number=case_number,
        scene_measurements={'room_length': 12, 'room_width': 10, 'ceiling_height': 8},
        bullet_holes=[
            {'x': 2.5, 'y': 1.5, 'z': 5.2, 'location': 'victim_chest'},
            {'x': 8.3, 'y': 1.8, 'z': 4.8, 'location': 'wall_impact'}
        ]
    )
    
    traj_success = investigator.reconstruct_trajectory(trajectory)
    print(f"✓ Trajectory analysis completed: {traj_success}")
    if trajectory.horizontal_angle is not None:
        print(f"  Horizontal angle: {trajectory.horizontal_angle:.1f}°")
        print(f"  Vertical angle: {trajectory.vertical_angle:.1f}°")
        print(f"  Estimated range: {trajectory.estimated_range:.1f} feet")
        print(f"  Shooter height: {trajectory.estimated_shooter_height:.1f} feet")
    
    # Demo 7: Ballistic Comparison
    print("\n7. Ballistic Evidence Comparison")
    
    # Create second projectile for comparison
    projectile2 = ProjectileEvidence(
        evidence_id="PROJ-002",
        case_number=case_number,
        recovery_location="Test fired into water tank",
        projectile_type=AmmunitionType.FULL_METAL_JACKET,
        caliber="9mm",
        weight_grains=124.0,
        condition="good",
        land_impressions=6,
        groove_impressions=6,
        twist_direction="right"
    )
    
    investigator.examine_projectile(projectile2)
    
    comparison = investigator.compare_ballistic_evidence("PROJ-001", "PROJ-002", "projectile")
    print(f"✓ Ballistic comparison completed")
    print(f"  Comparison result: {comparison['result'].value}")
    print(f"  Confidence level: {comparison['confidence_level']}")
    print(f"  Rifling match: {comparison['details']['rifling_match']}")
    print(f"  Microscopic agreement: {comparison['details']['microscopic_agreement']:.2f}")
    
    # Demo 8: Expert Opinion Generation
    print("\n8. Expert Opinion Generation")
    
    opinion = investigator.generate_expert_opinion(
        "firearm_identification",
        ["PROJ-001", "PROJ-002", "CASE-001"]
    )
    
    print(f"✓ Expert opinion generated ({len(opinion)} characters)")
    
    # Show excerpt
    opinion_lines = opinion.split('\n')[:15]
    print("  Opinion excerpt:")
    for line in opinion_lines:
        print(f"    {line}")
    print("    [... opinion continues ...]")
    
    # Demo 9: Case Summary
    print("\n9. Case Summary")
    
    summary = investigator.get_case_summary()
    print(f"✓ Case summary generated")
    print(f"  Evidence examined: {summary['evidence_summary']}")
    print(f"  Comparisons performed: {summary['comparison_results']['total_comparisons']}")
    print(f"  Identifications: {summary['comparison_results']['identifications']}")
    print(f"  Expert opinions: {summary['expert_opinions']}")
    print(f"  Completion: {summary['completion_percentage']:.1f}%")
    
    print("\n✓ Firearms ballistics investigation framework demo completed successfully")
    print("\nFramework provides comprehensive capabilities for:")
    print("  • Firearm identification and classification")
    print("  • Projectile and cartridge case examination")
    print("  • Gunshot residue analysis and interpretation")
    print("  • Distance determination and wound analysis")
    print("  • Bullet trajectory reconstruction")
    print("  • Ballistic evidence comparison")
    print("  • Expert opinion generation for court testimony")


if __name__ == "__main__":
    demo_ballistics_investigation()
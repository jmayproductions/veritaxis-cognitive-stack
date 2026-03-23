"""
3D Crime Scene Reconstruction Framework
Comprehensive framework for forensic crime scene reconstruction and analysis.

This module provides the foundational infrastructure for:
- 3D scene modeling and visualization
- Evidence positioning and spatial relationships
- Timeline reconstruction and event sequencing
- Multi-disciplinary analysis integration
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum
import math
import uuid

from ..base_module import BaseModule


class CoordinateSystem(Enum):
    """3D coordinate system types"""
    CARTESIAN = "cartesian"
    POLAR = "polar"
    SPHERICAL = "spherical"
    GEOGRAPHIC = "geographic"


class EvidenceCategory(Enum):
    """Evidence categories for reconstruction"""
    BIOLOGICAL = "biological"
    BALLISTIC = "ballistic"
    TRACE = "trace"
    DIGITAL = "digital"
    CHEMICAL = "chemical"
    PHYSICAL = "physical"
    IMPRESSION = "impression"
    UNKNOWN = "unknown"


class ReconstructionMethod(Enum):
    """Reconstruction analysis methods"""
    PHOTOGRAMMETRY = "photogrammetry"
    LASER_SCANNING = "laser_scanning"
    TOTAL_STATION = "total_station"
    MANUAL_MEASUREMENT = "manual_measurement"
    DRONE_MAPPING = "drone_mapping"
    BIM_INTEGRATION = "bim_integration"


class AnalysisType(Enum):
    """Types of reconstruction analysis"""
    BLOOD_SPATTER = "blood_spatter"
    TRAJECTORY = "trajectory"
    IMPACT_ANALYSIS = "impact_analysis"
    SEQUENCE_ANALYSIS = "sequence_analysis"
    VISIBILITY_ANALYSIS = "visibility_analysis"
    ACCESS_ANALYSIS = "access_analysis"


@dataclass
class Point3D:
    """3D point with coordinates and metadata"""
    x: float
    y: float
    z: float
    coordinate_system: CoordinateSystem = CoordinateSystem.CARTESIAN
    accuracy: float = 0.01  # meters
    measurement_method: str = ""
    timestamp: Optional[datetime] = None
    
    def distance_to(self, other: 'Point3D') -> float:
        """Calculate Euclidean distance to another point"""
        if self.coordinate_system != other.coordinate_system:
            raise ValueError("Cannot calculate distance between different coordinate systems")
        
        return math.sqrt(
            (self.x - other.x) ** 2 + 
            (self.y - other.y) ** 2 + 
            (self.z - other.z) ** 2
        )
    
    def angle_to(self, other: 'Point3D') -> Tuple[float, float]:
        """Calculate angles (azimuth, elevation) to another point"""
        dx = other.x - self.x
        dy = other.y - self.y
        dz = other.z - self.z
        
        # Azimuth (horizontal angle)
        azimuth = math.atan2(dy, dx)
        
        # Elevation (vertical angle)
        horizontal_distance = math.sqrt(dx ** 2 + dy ** 2)
        elevation = math.atan2(dz, horizontal_distance)
        
        return math.degrees(azimuth), math.degrees(elevation)


@dataclass
class Vector3D:
    """3D vector with direction and magnitude"""
    start_point: Point3D
    end_point: Point3D
    vector_type: str = "generic"
    confidence: float = 1.0
    
    @property
    def magnitude(self) -> float:
        """Calculate vector magnitude"""
        return self.start_point.distance_to(self.end_point)
    
    @property
    def direction(self) -> Tuple[float, float, float]:
        """Calculate normalized direction vector"""
        dx = self.end_point.x - self.start_point.x
        dy = self.end_point.y - self.start_point.y
        dz = self.end_point.z - self.start_point.z
        
        magnitude = self.magnitude
        if magnitude == 0:
            return (0, 0, 0)
            
        return (dx / magnitude, dy / magnitude, dz / magnitude)


@dataclass
class SceneObject:
    """Physical object in the crime scene"""
    object_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    object_type: str = ""
    description: str = ""
    
    # Spatial properties
    position: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    dimensions: Tuple[float, float, float] = (0, 0, 0)  # length, width, height
    orientation: Tuple[float, float, float] = (0, 0, 0)  # roll, pitch, yaw
    
    # Physical properties
    material: str = ""
    color: str = ""
    condition: str = ""
    weight: Optional[float] = None  # kg
    
    # Evidence properties
    evidence_number: str = ""
    collection_status: str = "documented"
    analysis_priority: int = 5  # 1 = highest, 10 = lowest
    
    # Relationships
    connected_objects: List[str] = field(default_factory=list)
    contains_evidence: List[str] = field(default_factory=list)


@dataclass
class EvidenceItem:
    """Individual piece of evidence in the scene"""
    evidence_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    evidence_number: str = ""
    evidence_type: EvidenceCategory = EvidenceCategory.UNKNOWN
    
    # Spatial information
    location: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    orientation: Optional[Tuple[float, float, float]] = None
    spatial_accuracy: float = 0.01  # meters
    
    # Physical description
    description: str = ""
    dimensions: Optional[Tuple[float, float, float]] = None
    weight: Optional[float] = None
    condition: str = ""
    
    # Collection information
    collection_method: str = ""
    photographer: str = ""
    collector: str = ""
    collection_time: Optional[datetime] = None
    
    # Analysis results
    analysis_results: Dict[str, Any] = field(default_factory=dict)
    laboratory_number: str = ""
    chain_of_custody: List[str] = field(default_factory=list)


@dataclass
class ScenePhotography:
    """Crime scene photography documentation"""
    photo_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    filename: str = ""
    photographer: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Camera information
    camera_position: Point3D = field(default_factory=lambda: Point3D(0, 0, 0))
    camera_orientation: Tuple[float, float, float] = (0, 0, 0)
    focal_length: float = 50.0  # mm
    field_of_view: float = 45.0  # degrees
    
    # Photo metadata
    resolution: Tuple[int, int] = (1920, 1080)
    exposure_settings: str = ""
    scale_reference: str = ""
    lighting_conditions: str = ""
    
    # Documentation
    photo_type: str = "overall"  # overall, mid-range, close-up
    subjects_documented: List[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class TimelineEvent:
    """Event in the crime timeline"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str = ""
    description: str = ""
    
    # Temporal information
    estimated_time: datetime = field(default_factory=datetime.now)
    time_uncertainty: timedelta = timedelta(minutes=5)
    time_confidence: float = 0.5  # 0.0 to 1.0
    
    # Spatial information
    location: Optional[Point3D] = None
    affected_area: Optional[Tuple[Point3D, Point3D]] = None  # bounding box
    
    # Evidence linkage
    associated_evidence: List[str] = field(default_factory=list)
    supporting_analysis: List[str] = field(default_factory=list)
    
    # Event properties
    duration: Optional[timedelta] = None
    actors_involved: List[str] = field(default_factory=list)
    sequence_order: int = 0


@dataclass
class ReconstructionResult:
    """Results of reconstruction analysis"""
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analysis_type: AnalysisType
    analyst: str = ""
    analysis_date: datetime = field(default_factory=datetime.now)
    
    # Analysis parameters
    method_used: ReconstructionMethod
    software_used: str = ""
    accuracy_estimate: float = 0.01  # meters
    
    # Results
    findings: List[str] = field(default_factory=list)
    conclusions: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    
    # Supporting data
    measurements: Dict[str, float] = field(default_factory=dict)
    calculations: Dict[str, Any] = field(default_factory=dict)
    visualizations: List[str] = field(default_factory=list)
    
    # Quality metrics
    confidence_level: float = 0.8
    peer_reviewed: bool = False
    validation_method: str = ""


class SceneReconstructionFramework(BaseModule):
    """
    Comprehensive 3D crime scene reconstruction framework
    """
    
    def __init__(self):
        super().__init__("SceneReconstructionFramework")
        
        # Scene data storage
        self.scene_objects: Dict[str, SceneObject] = {}
        self.evidence_items: Dict[str, EvidenceItem] = {}
        self.scene_photos: Dict[str, ScenePhotography] = {}
        self.timeline_events: Dict[str, TimelineEvent] = {}
        self.reconstruction_results: Dict[str, ReconstructionResult] = {}
        
        # Scene metadata
        self.scene_id: str = ""
        self.case_number: str = ""
        self.scene_type: str = ""
        self.scene_address: str = ""
        self.investigation_date: Optional[datetime] = None
        
        # Coordinate system and scale
        self.coordinate_system: CoordinateSystem = CoordinateSystem.CARTESIAN
        self.scene_origin: Point3D = Point3D(0, 0, 0)
        self.scene_scale: float = 1.0  # meters per unit
        
        # Analysis capabilities
        self.supported_analyses: List[AnalysisType] = [
            AnalysisType.BLOOD_SPATTER,
            AnalysisType.TRAJECTORY,
            AnalysisType.IMPACT_ANALYSIS,
            AnalysisType.SEQUENCE_ANALYSIS,
            AnalysisType.VISIBILITY_ANALYSIS,
            AnalysisType.ACCESS_ANALYSIS
        ]
        
    def initialize_scene(self, case_number: str, scene_type: str,
                        scene_address: str, coordinate_system: CoordinateSystem = CoordinateSystem.CARTESIAN) -> str:
        """
        Initialize new crime scene reconstruction
        
        Args:
            case_number: Case identifier
            scene_type: Type of crime scene
            scene_address: Scene location
            coordinate_system: Coordinate system to use
            
        Returns:
            str: Scene ID
        """
        self.scene_id = str(uuid.uuid4())
        self.case_number = case_number
        self.scene_type = scene_type
        self.scene_address = scene_address
        self.coordinate_system = coordinate_system
        self.investigation_date = datetime.now()
        
        # Reset all data for new scene
        self.scene_objects.clear()
        self.evidence_items.clear()
        self.scene_photos.clear()
        self.timeline_events.clear()
        self.reconstruction_results.clear()
        
        return self.scene_id
    
    def add_scene_object(self, object_data: Dict[str, Any]) -> str:
        """
        Add object to the crime scene
        
        Args:
            object_data: Object properties
            
        Returns:
            str: Object ID
        """
        scene_object = SceneObject(
            object_type=object_data.get('object_type', ''),
            description=object_data.get('description', ''),
            position=Point3D(
                object_data.get('x', 0),
                object_data.get('y', 0),
                object_data.get('z', 0)
            ),
            dimensions=object_data.get('dimensions', (0, 0, 0)),
            orientation=object_data.get('orientation', (0, 0, 0)),
            material=object_data.get('material', ''),
            color=object_data.get('color', ''),
            condition=object_data.get('condition', ''),
            evidence_number=object_data.get('evidence_number', '')
        )
        
        self.scene_objects[scene_object.object_id] = scene_object
        return scene_object.object_id
    
    def add_evidence_item(self, evidence_data: Dict[str, Any]) -> str:
        """
        Add evidence item to the scene
        
        Args:
            evidence_data: Evidence properties
            
        Returns:
            str: Evidence ID
        """
        evidence = EvidenceItem(
            evidence_number=evidence_data.get('evidence_number', ''),
            evidence_type=EvidenceCategory(evidence_data.get('evidence_type', 'unknown')),
            location=Point3D(
                evidence_data.get('x', 0),
                evidence_data.get('y', 0),
                evidence_data.get('z', 0)
            ),
            description=evidence_data.get('description', ''),
            collection_method=evidence_data.get('collection_method', ''),
            collector=evidence_data.get('collector', ''),
            collection_time=evidence_data.get('collection_time', datetime.now())
        )
        
        if 'dimensions' in evidence_data:
            evidence.dimensions = evidence_data['dimensions']
        if 'orientation' in evidence_data:
            evidence.orientation = evidence_data['orientation']
            
        self.evidence_items[evidence.evidence_id] = evidence
        return evidence.evidence_id
    
    def add_scene_photograph(self, photo_data: Dict[str, Any]) -> str:
        """
        Add scene photograph documentation
        
        Args:
            photo_data: Photography data
            
        Returns:
            str: Photo ID
        """
        photo = ScenePhotography(
            filename=photo_data.get('filename', ''),
            photographer=photo_data.get('photographer', ''),
            camera_position=Point3D(
                photo_data.get('camera_x', 0),
                photo_data.get('camera_y', 0),
                photo_data.get('camera_z', 0)
            ),
            camera_orientation=photo_data.get('camera_orientation', (0, 0, 0)),
            focal_length=photo_data.get('focal_length', 50.0),
            photo_type=photo_data.get('photo_type', 'overall'),
            subjects_documented=photo_data.get('subjects', []),
            notes=photo_data.get('notes', '')
        )
        
        if 'timestamp' in photo_data:
            photo.timestamp = photo_data['timestamp']
            
        self.scene_photos[photo.photo_id] = photo
        return photo.photo_id
    
    def add_timeline_event(self, event_data: Dict[str, Any]) -> str:
        """
        Add event to crime timeline
        
        Args:
            event_data: Event information
            
        Returns:
            str: Event ID
        """
        event = TimelineEvent(
            event_type=event_data.get('event_type', ''),
            description=event_data.get('description', ''),
            estimated_time=event_data.get('estimated_time', datetime.now()),
            time_confidence=event_data.get('time_confidence', 0.5),
            sequence_order=event_data.get('sequence_order', 0),
            actors_involved=event_data.get('actors_involved', [])
        )
        
        if 'location' in event_data:
            event.location = Point3D(
                event_data['location']['x'],
                event_data['location']['y'],
                event_data['location']['z']
            )
            
        if 'duration' in event_data:
            event.duration = event_data['duration']
            
        if 'time_uncertainty' in event_data:
            event.time_uncertainty = event_data['time_uncertainty']
            
        if 'associated_evidence' in event_data:
            event.associated_evidence = event_data['associated_evidence']
            
        self.timeline_events[event.event_id] = event
        return event.event_id
    
    def calculate_spatial_relationships(self) -> Dict[str, Dict[str, Any]]:
        """
        Calculate spatial relationships between evidence items
        
        Returns:
            Dict: Spatial relationship analysis
        """
        relationships = {}
        
        evidence_list = list(self.evidence_items.values())
        
        for i, evidence_1 in enumerate(evidence_list):
            relationships[evidence_1.evidence_id] = {}
            
            for j, evidence_2 in enumerate(evidence_list):
                if i != j:
                    # Calculate distance
                    distance = evidence_1.location.distance_to(evidence_2.location)
                    
                    # Calculate angles
                    azimuth, elevation = evidence_1.location.angle_to(evidence_2.location)
                    
                    relationships[evidence_1.evidence_id][evidence_2.evidence_id] = {
                        'distance': distance,
                        'azimuth': azimuth,
                        'elevation': elevation,
                        'evidence_type_2': evidence_2.evidence_type.value
                    }
                    
        return relationships
    
    def analyze_sight_lines(self, observer_position: Point3D,
                          target_positions: List[Point3D]) -> Dict[str, Dict[str, Any]]:
        """
        Analyze sight lines and visibility from observer position
        
        Args:
            observer_position: Observer location
            target_positions: Target locations to analyze
            
        Returns:
            Dict: Visibility analysis results
        """
        visibility_results = {}
        
        for i, target in enumerate(target_positions):
            target_id = f"target_{i}"
            
            # Calculate direct line distance and angles
            distance = observer_position.distance_to(target)
            azimuth, elevation = observer_position.angle_to(target)
            
            # Check for obstructions (simplified)
            obstructed = self._check_line_obstruction(observer_position, target)
            
            visibility_results[target_id] = {
                'distance': distance,
                'azimuth': azimuth,
                'elevation': elevation,
                'obstructed': obstructed,
                'visible': not obstructed and distance <= 100.0  # Assume 100m visibility limit
            }
            
        return visibility_results
    
    def reconstruct_event_sequence(self) -> List[TimelineEvent]:
        """
        Reconstruct chronological sequence of events
        
        Returns:
            List[TimelineEvent]: Ordered timeline
        """
        # Sort events by estimated time and sequence order
        events = list(self.timeline_events.values())
        
        # Primary sort by sequence order, secondary by time
        events.sort(key=lambda e: (e.sequence_order, e.estimated_time))
        
        return events
    
    def generate_scene_summary(self) -> Dict[str, Any]:
        """
        Generate comprehensive scene summary
        
        Returns:
            Dict: Scene analysis summary
        """
        summary = {
            'scene_info': {
                'scene_id': self.scene_id,
                'case_number': self.case_number,
                'scene_type': self.scene_type,
                'scene_address': self.scene_address,
                'investigation_date': self.investigation_date.isoformat() if self.investigation_date else None
            },
            'inventory': {
                'total_objects': len(self.scene_objects),
                'total_evidence_items': len(self.evidence_items),
                'total_photographs': len(self.scene_photos),
                'total_timeline_events': len(self.timeline_events)
            },
            'evidence_categories': {},
            'spatial_extent': self._calculate_scene_bounds(),
            'temporal_extent': self._calculate_temporal_bounds(),
            'analysis_results': len(self.reconstruction_results)
        }
        
        # Count evidence by category
        for evidence in self.evidence_items.values():
            category = evidence.evidence_type.value
            summary['evidence_categories'][category] = summary['evidence_categories'].get(category, 0) + 1
            
        return summary
    
    def export_scene_data(self, format_type: str = "json") -> Dict[str, Any]:
        """
        Export complete scene data
        
        Args:
            format_type: Export format
            
        Returns:
            Dict: Complete scene data
        """
        scene_data = {
            'metadata': {
                'scene_id': self.scene_id,
                'case_number': self.case_number,
                'scene_type': self.scene_type,
                'scene_address': self.scene_address,
                'investigation_date': self.investigation_date.isoformat() if self.investigation_date else None,
                'coordinate_system': self.coordinate_system.value,
                'export_timestamp': datetime.now().isoformat()
            },
            'scene_objects': {obj_id: self._serialize_scene_object(obj) for obj_id, obj in self.scene_objects.items()},
            'evidence_items': {ev_id: self._serialize_evidence_item(ev) for ev_id, ev in self.evidence_items.items()},
            'scene_photos': {photo_id: self._serialize_scene_photo(photo) for photo_id, photo in self.scene_photos.items()},
            'timeline_events': {event_id: self._serialize_timeline_event(event) for event_id, event in self.timeline_events.items()},
            'reconstruction_results': {res_id: self._serialize_reconstruction_result(res) for res_id, res in self.reconstruction_results.items()}
        }
        
        return scene_data
    
    # Helper methods
    def _check_line_obstruction(self, start: Point3D, end: Point3D) -> bool:
        """Check if line of sight is obstructed by scene objects"""
        
        # Simplified obstruction check
        # In real implementation, would use ray-casting algorithm
        
        for scene_object in self.scene_objects.values():
            # Check if object intersects with sight line
            obj_pos = scene_object.position
            
            # Simple distance-based check (placeholder)
            line_length = start.distance_to(end)
            start_to_obj = start.distance_to(obj_pos)
            obj_to_end = obj_pos.distance_to(end)
            
            # If object is roughly on the line and has significant size
            if abs(start_to_obj + obj_to_end - line_length) < 1.0:
                obj_height = scene_object.dimensions[2] if scene_object.dimensions[2] > 0 else 1.8
                if obj_height > 1.0:  # Object tall enough to obstruct view
                    return True
                    
        return False
    
    def _calculate_scene_bounds(self) -> Dict[str, float]:
        """Calculate spatial bounds of the scene"""
        
        if not self.evidence_items and not self.scene_objects:
            return {'min_x': 0, 'max_x': 0, 'min_y': 0, 'max_y': 0, 'min_z': 0, 'max_z': 0}
            
        all_points = []
        
        # Collect all position points
        for evidence in self.evidence_items.values():
            all_points.append(evidence.location)
            
        for obj in self.scene_objects.values():
            all_points.append(obj.position)
            
        if not all_points:
            return {'min_x': 0, 'max_x': 0, 'min_y': 0, 'max_y': 0, 'min_z': 0, 'max_z': 0}
            
        # Calculate bounds
        x_coords = [p.x for p in all_points]
        y_coords = [p.y for p in all_points]
        z_coords = [p.z for p in all_points]
        
        return {
            'min_x': min(x_coords),
            'max_x': max(x_coords),
            'min_y': min(y_coords),
            'max_y': max(y_coords),
            'min_z': min(z_coords),
            'max_z': max(z_coords)
        }
    
    def _calculate_temporal_bounds(self) -> Dict[str, Optional[str]]:
        """Calculate temporal bounds of events"""
        
        if not self.timeline_events:
            return {'earliest_event': None, 'latest_event': None}
            
        times = [event.estimated_time for event in self.timeline_events.values()]
        
        return {
            'earliest_event': min(times).isoformat(),
            'latest_event': max(times).isoformat()
        }
    
    def _serialize_scene_object(self, obj: SceneObject) -> Dict[str, Any]:
        """Serialize scene object for export"""
        return {
            'object_id': obj.object_id,
            'object_type': obj.object_type,
            'description': obj.description,
            'position': {'x': obj.position.x, 'y': obj.position.y, 'z': obj.position.z},
            'dimensions': obj.dimensions,
            'orientation': obj.orientation,
            'material': obj.material,
            'color': obj.color,
            'condition': obj.condition,
            'evidence_number': obj.evidence_number
        }
    
    def _serialize_evidence_item(self, evidence: EvidenceItem) -> Dict[str, Any]:
        """Serialize evidence item for export"""
        return {
            'evidence_id': evidence.evidence_id,
            'evidence_number': evidence.evidence_number,
            'evidence_type': evidence.evidence_type.value,
            'location': {'x': evidence.location.x, 'y': evidence.location.y, 'z': evidence.location.z},
            'description': evidence.description,
            'collection_method': evidence.collection_method,
            'collector': evidence.collector,
            'collection_time': evidence.collection_time.isoformat() if evidence.collection_time else None
        }
    
    def _serialize_scene_photo(self, photo: ScenePhotography) -> Dict[str, Any]:
        """Serialize scene photograph for export"""
        return {
            'photo_id': photo.photo_id,
            'filename': photo.filename,
            'photographer': photo.photographer,
            'timestamp': photo.timestamp.isoformat(),
            'camera_position': {'x': photo.camera_position.x, 'y': photo.camera_position.y, 'z': photo.camera_position.z},
            'photo_type': photo.photo_type,
            'subjects_documented': photo.subjects_documented
        }
    
    def _serialize_timeline_event(self, event: TimelineEvent) -> Dict[str, Any]:
        """Serialize timeline event for export"""
        return {
            'event_id': event.event_id,
            'event_type': event.event_type,
            'description': event.description,
            'estimated_time': event.estimated_time.isoformat(),
            'time_confidence': event.time_confidence,
            'sequence_order': event.sequence_order,
            'location': {'x': event.location.x, 'y': event.location.y, 'z': event.location.z} if event.location else None,
            'associated_evidence': event.associated_evidence
        }
    
    def _serialize_reconstruction_result(self, result: ReconstructionResult) -> Dict[str, Any]:
        """Serialize reconstruction result for export"""
        return {
            'analysis_id': result.analysis_id,
            'analysis_type': result.analysis_type.value,
            'analyst': result.analyst,
            'analysis_date': result.analysis_date.isoformat(),
            'method_used': result.method_used.value,
            'findings': result.findings,
            'conclusions': result.conclusions,
            'confidence_level': result.confidence_level
        }


def main():
    """Demonstration of scene reconstruction framework"""
    
    print("=== 3D Crime Scene Reconstruction Framework ===\n")
    
    # Initialize scene reconstruction
    reconstruction = SceneReconstructionFramework()
    
    # Initialize crime scene
    scene_id = reconstruction.initialize_scene(
        case_number="CASE_2025_006",
        scene_type="Homicide",
        scene_address="1234 Main Street, Apartment 3B"
    )
    
    print(f"Scene initialized: {scene_id}")
    
    # Add scene objects
    table_id = reconstruction.add_scene_object({
        'object_type': 'furniture',
        'description': 'Wooden dining table',
        'x': 3.5, 'y': 2.0, 'z': 0.0,
        'dimensions': (1.5, 0.8, 0.75),
        'material': 'wood',
        'color': 'brown'
    })
    
    # Add evidence items
    blood_spatter_id = reconstruction.add_evidence_item({
        'evidence_number': 'A-1',
        'evidence_type': 'biological',
        'description': 'Blood spatter pattern on wall',
        'x': 1.2, 'y': 0.1, 'z': 1.5,
        'collection_method': 'photography and swabs',
        'collector': 'CSI Jones'
    })
    
    bullet_id = reconstruction.add_evidence_item({
        'evidence_number': 'B-2',
        'evidence_type': 'ballistic',
        'description': 'Bullet fragment in wall',
        'x': 1.15, 'y': 0.05, 'z': 1.45,
        'collection_method': 'extraction',
        'collector': 'CSI Smith'
    })
    
    # Add timeline events
    shooting_event_id = reconstruction.add_timeline_event({
        'event_type': 'shooting',
        'description': 'Firearm discharge',
        'estimated_time': datetime(2025, 11, 1, 22, 30),
        'time_confidence': 0.8,
        'sequence_order': 1,
        'location': {'x': 5.0, 'y': 3.0, 'z': 1.0},
        'associated_evidence': [bullet_id, blood_spatter_id]
    })
    
    # Calculate spatial relationships
    relationships = reconstruction.calculate_spatial_relationships()
    print(f"\nSpatial relationships calculated for {len(relationships)} evidence items")
    
    # Analyze sight lines
    observer_pos = Point3D(5.0, 3.0, 1.7)  # Approximate eye height
    target_positions = [Point3D(1.2, 0.1, 1.5), Point3D(1.15, 0.05, 1.45)]
    
    visibility = reconstruction.analyze_sight_lines(observer_pos, target_positions)
    print(f"Visibility analysis completed for {len(target_positions)} targets")
    
    # Generate scene summary
    summary = reconstruction.generate_scene_summary()
    print(f"\nScene Summary:")
    print(f"Objects: {summary['inventory']['total_objects']}")
    print(f"Evidence items: {summary['inventory']['total_evidence_items']}")
    print(f"Timeline events: {summary['inventory']['total_timeline_events']}")
    
    # Display spatial extent
    bounds = summary['spatial_extent']
    print(f"Scene bounds: ({bounds['min_x']:.1f}, {bounds['min_y']:.1f}) to ({bounds['max_x']:.1f}, {bounds['max_y']:.1f})")
    
    print(f"\n3D Crime Scene Reconstruction Framework demonstration completed")


if __name__ == "__main__":
    main()
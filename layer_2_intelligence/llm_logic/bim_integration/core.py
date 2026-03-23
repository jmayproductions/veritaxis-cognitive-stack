"""
BIM Integration Module - Core

Building Information Modeling (BIM) integration for construction QAQC.
Provides spatial binding between QA detections and BIM objects.

Based on aidev.md specifications for StructureWave BIM Bridge system.
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field
import json
import hashlib

# Try to import BaseModule from core.intelligence, fallback to creating a base class
try:
    from core.intelligence.base_module import BaseModule
except (ImportError, ModuleNotFoundError):
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except (ImportError, ModuleNotFoundError):
        # Create a fallback BaseModule if it doesn't exist
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class BIMFileFormat(Enum):
    """Supported BIM file formats"""
    IFC = "ifc"  # Industry Foundation Classes
    RVT = "rvt"  # Revit native format
    NWD = "nwd"  # Navisworks
    DWG = "dwg"  # AutoCAD Drawing
    JSON = "json"  # JSON export


class BIMObjectType(Enum):
    """BIM object types for construction"""
    WALL = "wall"
    COLUMN = "column"
    BEAM = "beam"
    SLAB = "slab"
    FOUNDATION = "foundation"
    ROOF = "roof"
    DOOR = "door"
    WINDOW = "window"
    STAIR = "stair"
    REBAR = "rebar"
    MEP_COMPONENT = "mep_component"  # Mechanical/Electrical/Plumbing
    UNKNOWN = "unknown"


class ConstructionPhase(Enum):
    """Construction phase tags"""
    DESIGN = "design"
    EXCAVATION = "excavation"
    FOUNDATION = "foundation"
    STRUCTURAL_FRAME = "structural_frame"
    ENCLOSURE = "enclosure"
    INTERIOR = "interior"
    MEP_INSTALLATION = "mep_installation"
    FINISHING = "finishing"
    INSPECTION = "inspection"
    COMPLETED = "completed"


class SyncStatus(Enum):
    """BIM sync status"""
    SYNCED = "synced"  # Up to date
    PENDING = "pending"  # Sync pending
    CONFLICT = "conflict"  # Conflict detected
    ERROR = "error"  # Sync error


@dataclass
class SpatialCoordinate:
    """3D spatial coordinate"""
    x: float
    y: float
    z: float
    unit: str = "meters"  # meters, feet, etc.
    reference_point: str = "project_origin"  # Origin reference
    
    def distance_to(self, other: 'SpatialCoordinate') -> float:
        """Calculate Euclidean distance to another coordinate"""
        if self.unit != other.unit:
            raise ValueError(f"Cannot calculate distance between different units: {self.unit} vs {other.unit}")
        
        dx = self.x - other.x
        dy = self.y - other.y
        dz = self.z - other.z
        
        return (dx**2 + dy**2 + dz**2) ** 0.5


@dataclass
class BIMObject:
    """BIM object representation"""
    object_id: str  # Unique BIM object ID (e.g., GUID from IFC)
    object_type: BIMObjectType
    name: str
    location: SpatialCoordinate
    properties: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    phase: Optional[ConstructionPhase] = None
    last_modified: Optional[datetime] = None
    version: str = "1.0"


@dataclass
class QABinding:
    """Binding between QA detection and BIM object"""
    binding_id: str
    qa_detection_id: str
    bim_object_id: str
    bim_object: Optional[BIMObject]
    detection_location: SpatialCoordinate
    confidence: float  # 0.0-1.0 binding confidence
    spatial_distance: float  # Distance from detection to BIM object center
    binding_method: str  # 'proximity', 'manual', 'ocr', 'ai'
    created_at: datetime
    validated: bool = False
    validator_id: Optional[str] = None


@dataclass
class BIMModel:
    """Complete BIM model representation"""
    model_id: str
    project_name: str
    file_format: BIMFileFormat
    file_path: str
    objects: Dict[str, BIMObject]  # object_id -> BIMObject
    version: str
    last_sync: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class BIMIntegrationModule(BaseModule):
    """
    BIM Integration Module - Core functionality
    
    Provides:
    - BIM model loading and parsing
    - QA-BIM spatial binding
    - Object lookup and search
    - Metadata management
    - Sync status tracking
    
    From aidev.md:
    - BIM-BIM object binding coverage: >98% with clean IFC
    - BIM sync latency: 1-4 seconds
    - Spatial coordinate mapping (X,Y,Z)
    - Phase tagging for construction stages
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Configuration
        self.proximity_threshold_meters = self.config.get('proximity_threshold_meters', 5.0)
        self.min_binding_confidence = self.config.get('min_binding_confidence', 0.7)
        self.auto_bind = self.config.get('auto_bind', True)
        
        # Storage
        self._models: Dict[str, BIMModel] = {}
        self._bindings: Dict[str, QABinding] = {}  # binding_id -> QABinding
        self._qa_to_binding: Dict[str, List[str]] = {}  # qa_detection_id -> [binding_ids]
        self._object_to_binding: Dict[str, List[str]] = {}  # bim_object_id -> [binding_ids]
        
        # Statistics
        self._stats = {
            'models_loaded': 0,
            'objects_indexed': 0,
            'bindings_created': 0,
            'auto_bindings': 0,
            'manual_bindings': 0,
            'validated_bindings': 0,
        }
        
        self.logger.info("BIMIntegrationModule initialized", extra={
            'proximity_threshold': self.proximity_threshold_meters,
            'auto_bind': self.auto_bind
        })
    
    def load_model(
        self,
        model_id: str,
        project_name: str,
        file_format: BIMFileFormat,
        file_path: str,
        objects: Dict[str, BIMObject],
        version: str = "1.0",
        metadata: Optional[Dict[str, Any]] = None
    ) -> BIMModel:
        """
        Load a BIM model into the system
        
        Args:
            model_id: Unique model identifier
            project_name: Project name
            file_format: BIM file format
            file_path: Path to BIM file
            objects: Parsed BIM objects
            version: Model version
            metadata: Additional metadata
        
        Returns:
            Loaded BIM model
        """
        model = BIMModel(
            model_id=model_id,
            project_name=project_name,
            file_format=file_format,
            file_path=file_path,
            objects=objects,
            version=version,
            last_sync=datetime.now(),
            metadata=metadata or {}
        )
        
        self._models[model_id] = model
        self._stats['models_loaded'] += 1
        self._stats['objects_indexed'] += len(objects)
        
        self.logger.info("BIM model loaded", extra={
            'model_id': model_id,
            'project': project_name,
            'format': file_format.value,
            'objects': len(objects)
        })
        
        return model
    
    def get_model(self, model_id: str) -> Optional[BIMModel]:
        """Get BIM model by ID"""
        return self._models.get(model_id)
    
    def find_objects_by_type(
        self,
        model_id: str,
        object_type: BIMObjectType
    ) -> List[BIMObject]:
        """
        Find all objects of a specific type in a model
        
        Args:
            model_id: Model to search
            object_type: Type of objects to find
        
        Returns:
            List of matching BIM objects
        """
        model = self._models.get(model_id)
        if not model:
            return []
        
        return [
            obj for obj in model.objects.values()
            if obj.object_type == object_type
        ]
    
    def find_objects_in_radius(
        self,
        model_id: str,
        center: SpatialCoordinate,
        radius_meters: float
    ) -> List[Tuple[BIMObject, float]]:
        """
        Find all objects within radius of a point
        
        Args:
            model_id: Model to search
            center: Center point
            radius_meters: Search radius in meters
        
        Returns:
            List of (BIMObject, distance) tuples, sorted by distance
        """
        model = self._models.get(model_id)
        if not model:
            return []
        
        results = []
        for obj in model.objects.values():
            try:
                distance = center.distance_to(obj.location)
                if distance <= radius_meters:
                    results.append((obj, distance))
            except ValueError:
                # Unit mismatch, skip
                continue
        
        # Sort by distance
        results.sort(key=lambda x: x[1])
        
        return results
    
    def create_binding(
        self,
        qa_detection_id: str,
        bim_object_id: str,
        model_id: str,
        detection_location: SpatialCoordinate,
        binding_method: str = 'proximity',
        manual: bool = False
    ) -> QABinding:
        """
        Create binding between QA detection and BIM object
        
        Args:
            qa_detection_id: QA detection identifier
            bim_object_id: BIM object identifier
            model_id: BIM model containing object
            detection_location: Spatial location of detection
            binding_method: Method used for binding
            manual: Whether binding was manual
        
        Returns:
            Created binding
        """
        # Get BIM object
        model = self._models.get(model_id)
        if not model:
            raise ValueError(f"Model {model_id} not found")
        
        bim_object = model.objects.get(bim_object_id)
        if not bim_object:
            raise ValueError(f"BIM object {bim_object_id} not found in model {model_id}")
        
        # Calculate spatial distance
        try:
            distance = detection_location.distance_to(bim_object.location)
        except ValueError:
            # Unit mismatch
            distance = -1.0
        
        # Calculate binding confidence
        confidence = self._calculate_binding_confidence(
            distance,
            binding_method,
            manual
        )
        
        # Create binding
        binding_id = self._generate_binding_id(qa_detection_id, bim_object_id)
        
        binding = QABinding(
            binding_id=binding_id,
            qa_detection_id=qa_detection_id,
            bim_object_id=bim_object_id,
            bim_object=bim_object,
            detection_location=detection_location,
            confidence=confidence,
            spatial_distance=distance,
            binding_method=binding_method,
            created_at=datetime.now(),
            validated=manual  # Manual bindings are pre-validated
        )
        
        # Store binding
        self._bindings[binding_id] = binding
        
        # Update indices
        if qa_detection_id not in self._qa_to_binding:
            self._qa_to_binding[qa_detection_id] = []
        self._qa_to_binding[qa_detection_id].append(binding_id)
        
        if bim_object_id not in self._object_to_binding:
            self._object_to_binding[bim_object_id] = []
        self._object_to_binding[bim_object_id].append(binding_id)
        
        # Update stats
        self._stats['bindings_created'] += 1
        if manual:
            self._stats['manual_bindings'] += 1
        else:
            self._stats['auto_bindings'] += 1
        
        self.logger.info("QA-BIM binding created", extra={
            'binding_id': binding_id,
            'qa_detection': qa_detection_id,
            'bim_object': bim_object_id,
            'confidence': confidence,
            'method': binding_method
        })
        
        return binding
    
    def auto_bind_detection(
        self,
        qa_detection_id: str,
        detection_location: SpatialCoordinate,
        model_id: str,
        expected_object_type: Optional[BIMObjectType] = None
    ) -> Optional[QABinding]:
        """
        Automatically bind QA detection to nearest BIM object
        
        Args:
            qa_detection_id: QA detection identifier
            detection_location: Detection spatial location
            model_id: BIM model to search
            expected_object_type: Optional expected object type filter
        
        Returns:
            Created binding or None if no suitable object found
        """
        if not self.auto_bind:
            return None
        
        # Find objects within proximity threshold
        candidates = self.find_objects_in_radius(
            model_id,
            detection_location,
            self.proximity_threshold_meters
        )
        
        # Filter by object type if specified
        if expected_object_type:
            candidates = [
                (obj, dist) for obj, dist in candidates
                if obj.object_type == expected_object_type
            ]
        
        if not candidates:
            self.logger.warning("No BIM object found for auto-binding", extra={
                'qa_detection': qa_detection_id,
                'threshold': self.proximity_threshold_meters
            })
            return None
        
        # Use nearest object
        nearest_object, distance = candidates[0]
        
        # Create binding
        return self.create_binding(
            qa_detection_id=qa_detection_id,
            bim_object_id=nearest_object.object_id,
            model_id=model_id,
            detection_location=detection_location,
            binding_method='auto_proximity',
            manual=False
        )
    
    def get_bindings_for_detection(self, qa_detection_id: str) -> List[QABinding]:
        """Get all bindings for a QA detection"""
        binding_ids = self._qa_to_binding.get(qa_detection_id, [])
        return [self._bindings[bid] for bid in binding_ids if bid in self._bindings]
    
    def get_bindings_for_object(self, bim_object_id: str) -> List[QABinding]:
        """Get all bindings for a BIM object"""
        binding_ids = self._object_to_binding.get(bim_object_id, [])
        return [self._bindings[bid] for bid in binding_ids if bid in self._bindings]
    
    def validate_binding(
        self,
        binding_id: str,
        validator_id: str
    ) -> QABinding:
        """
        Validate a QA-BIM binding
        
        Args:
            binding_id: Binding to validate
            validator_id: User/inspector performing validation
        
        Returns:
            Updated binding
        """
        binding = self._bindings.get(binding_id)
        if not binding:
            raise ValueError(f"Binding {binding_id} not found")
        
        binding.validated = True
        binding.validator_id = validator_id
        
        self._stats['validated_bindings'] += 1
        
        self.logger.info("Binding validated", extra={
            'binding_id': binding_id,
            'validator': validator_id
        })
        
        return binding
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        total_bindings = self._stats['bindings_created']
        
        return {
            'models_loaded': self._stats['models_loaded'],
            'objects_indexed': self._stats['objects_indexed'],
            'bindings_created': total_bindings,
            'auto_binding_rate': self._stats['auto_bindings'] / max(1, total_bindings),
            'manual_binding_rate': self._stats['manual_bindings'] / max(1, total_bindings),
            'validation_rate': self._stats['validated_bindings'] / max(1, total_bindings),
        }
    
    def _calculate_binding_confidence(
        self,
        distance: float,
        method: str,
        manual: bool
    ) -> float:
        """
        Calculate binding confidence score
        
        Args:
            distance: Spatial distance in meters
            method: Binding method
            manual: Whether manual binding
        
        Returns:
            Confidence score 0.0-1.0
        """
        if manual:
            return 1.0  # Manual bindings have full confidence
        
        if distance < 0:
            return 0.5  # Unit mismatch or invalid distance
        
        # Proximity-based confidence
        # 0m = 1.0, threshold = min_confidence, beyond = 0.0
        if distance >= self.proximity_threshold_meters:
            return self.min_binding_confidence
        
        # Linear interpolation
        confidence = 1.0 - (distance / self.proximity_threshold_meters) * (1.0 - self.min_binding_confidence)
        
        return max(self.min_binding_confidence, min(1.0, confidence))
    
    def _generate_binding_id(self, qa_id: str, bim_id: str) -> str:
        """Generate unique binding ID"""
        data = f"{qa_id}:{bim_id}:{datetime.now().isoformat()}"
        return f"bind_{hashlib.sha256(data.encode()).hexdigest()[:16]}"

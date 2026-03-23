"""
BlenderState - State Management System
=======================================

Persistent state tracking and scene management for deterministic execution.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, List, Set
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
import hashlib


class StateVersion(Enum):
    """State schema version for migration support"""
    V1_0 = "1.0"
    CURRENT = "1.0"


@dataclass
class ObjectState:
    """State of a Blender object"""
    name: str
    type: str
    location: List[float] = field(default_factory=lambda: [0, 0, 0])
    rotation: List[float] = field(default_factory=lambda: [0, 0, 0])
    scale: List[float] = field(default_factory=lambda: [1, 1, 1])
    material: Optional[str] = None
    parent: Optional[str] = None
    hidden: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ObjectState':
        return cls(**data)


@dataclass
class MaterialState:
    """State of a Blender material"""
    name: str
    base_color: List[float] = field(default_factory=lambda: [0.8, 0.8, 0.8, 1.0])
    metallic: float = 0.0
    roughness: float = 0.5
    emission: List[float] = field(default_factory=lambda: [0, 0, 0, 1])
    node_tree: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'MaterialState':
        return cls(**data)


@dataclass
class CameraState:
    """State of a camera"""
    name: str
    location: List[float]
    rotation: List[float]
    type: str  # PERSP, ORTHO
    lens: float = 50.0
    ortho_scale: float = 6.0
    clip_start: float = 0.1
    clip_end: float = 1000.0
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CameraState':
        return cls(**data)


@dataclass
class RenderState:
    """State of render settings"""
    engine: str = "CYCLES"
    resolution_x: int = 1920
    resolution_y: int = 1080
    samples: int = 128
    frame_start: int = 1
    frame_end: int = 250
    fps: int = 24
    use_transparency: bool = False
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'RenderState':
        return cls(**data)


@dataclass
class SceneSnapshot:
    """Complete scene state snapshot"""
    name: str
    timestamp: str
    version: str = StateVersion.CURRENT.value
    objects: Dict[str, ObjectState] = field(default_factory=dict)
    materials: Dict[str, MaterialState] = field(default_factory=dict)
    cameras: Dict[str, CameraState] = field(default_factory=dict)
    render_settings: Optional[RenderState] = None
    active_camera: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization"""
        return {
            'name': self.name,
            'timestamp': self.timestamp,
            'version': self.version,
            'objects': {k: v.to_dict() for k, v in self.objects.items()},
            'materials': {k: v.to_dict() for k, v in self.materials.items()},
            'cameras': {k: v.to_dict() for k, v in self.cameras.items()},
            'render_settings': self.render_settings.to_dict() if self.render_settings else None,
            'active_camera': self.active_camera,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'SceneSnapshot':
        """Create from dictionary"""
        return cls(
            name=data['name'],
            timestamp=data['timestamp'],
            version=data.get('version', StateVersion.CURRENT.value),
            objects={k: ObjectState.from_dict(v) for k, v in data.get('objects', {}).items()},
            materials={k: MaterialState.from_dict(v) for k, v in data.get('materials', {}).items()},
            cameras={k: CameraState.from_dict(v) for k, v in data.get('cameras', {}).items()},
            render_settings=RenderState.from_dict(data['render_settings']) if data.get('render_settings') else None,
            active_camera=data.get('active_camera'),
            metadata=data.get('metadata', {})
        )
    
    def compute_hash(self) -> str:
        """Compute deterministic hash of scene state"""
        data = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(data.encode()).hexdigest()


class BlenderState:
    """
    State management system for deterministic Blender operations.
    
    Features:
    - Scene state snapshots
    - Change tracking
    - State persistence
    - State diffing
    - Rollback support
    - Deterministic hashing
    """
    
    def __init__(self, state_dir: Optional[Path] = None):
        self.state_dir = Path(state_dir) if state_dir else Path.cwd() / "state"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_snapshot: Optional[SceneSnapshot] = None
        self.snapshots: List[SceneSnapshot] = []
        self.max_snapshots = 50  # Keep last 50 snapshots
        
        # Change tracking
        self.tracked_changes: List[Dict[str, Any]] = []
        
        # Load existing state
        self._load_state()
    
    def create_snapshot(self, name: str, metadata: Optional[Dict] = None) -> SceneSnapshot:
        """Create a new scene snapshot"""
        snapshot = SceneSnapshot(
            name=name,
            timestamp=datetime.utcnow().isoformat(),
            metadata=metadata or {}
        )
        
        self.current_snapshot = snapshot
        self.snapshots.append(snapshot)
        
        # Prune old snapshots
        if len(self.snapshots) > self.max_snapshots:
            self.snapshots = self.snapshots[-self.max_snapshots:]
        
        self._save_state()
        return snapshot
    
    def update_object(self, obj_state: ObjectState):
        """Update object in current snapshot"""
        if not self.current_snapshot:
            self.create_snapshot("auto_snapshot")
        
        old_state = self.current_snapshot.objects.get(obj_state.name)
        self.current_snapshot.objects[obj_state.name] = obj_state
        
        # Track change
        self._track_change('object_update', {
            'name': obj_state.name,
            'old': old_state.to_dict() if old_state else None,
            'new': obj_state.to_dict()
        })
        
        self._save_state()
    
    def update_material(self, mat_state: MaterialState):
        """Update material in current snapshot"""
        if not self.current_snapshot:
            self.create_snapshot("auto_snapshot")
        
        self.current_snapshot.materials[mat_state.name] = mat_state
        self._track_change('material_update', {'name': mat_state.name})
        self._save_state()
    
    def update_camera(self, cam_state: CameraState):
        """Update camera in current snapshot"""
        if not self.current_snapshot:
            self.create_snapshot("auto_snapshot")
        
        self.current_snapshot.cameras[cam_state.name] = cam_state
        self._track_change('camera_update', {'name': cam_state.name})
        self._save_state()
    
    def update_render_settings(self, render_state: RenderState):
        """Update render settings"""
        if not self.current_snapshot:
            self.create_snapshot("auto_snapshot")
        
        self.current_snapshot.render_settings = render_state
        self._track_change('render_settings_update', {})
        self._save_state()
    
    def set_active_camera(self, camera_name: str):
        """Set active camera"""
        if not self.current_snapshot:
            self.create_snapshot("auto_snapshot")
        
        self.current_snapshot.active_camera = camera_name
        self._track_change('active_camera_change', {'camera': camera_name})
        self._save_state()
    
    def delete_object(self, obj_name: str):
        """Delete object from state"""
        if self.current_snapshot and obj_name in self.current_snapshot.objects:
            old_state = self.current_snapshot.objects[obj_name]
            del self.current_snapshot.objects[obj_name]
            self._track_change('object_delete', {'name': obj_name, 'state': old_state.to_dict()})
            self._save_state()
    
    def get_object(self, name: str) -> Optional[ObjectState]:
        """Get object state by name"""
        if self.current_snapshot:
            return self.current_snapshot.objects.get(name)
        return None
    
    def get_material(self, name: str) -> Optional[MaterialState]:
        """Get material state by name"""
        if self.current_snapshot:
            return self.current_snapshot.materials.get(name)
        return None
    
    def get_camera(self, name: str) -> Optional[CameraState]:
        """Get camera state by name"""
        if self.current_snapshot:
            return self.current_snapshot.cameras.get(name)
        return None
    
    def list_objects(self) -> List[str]:
        """List all object names"""
        if self.current_snapshot:
            return list(self.current_snapshot.objects.keys())
        return []
    
    def list_materials(self) -> List[str]:
        """List all material names"""
        if self.current_snapshot:
            return list(self.current_snapshot.materials.keys())
        return []
    
    def list_cameras(self) -> List[str]:
        """List all camera names"""
        if self.current_snapshot:
            return list(self.current_snapshot.cameras.keys())
        return []
    
    def get_state_hash(self) -> str:
        """Get hash of current state"""
        if self.current_snapshot:
            return self.current_snapshot.compute_hash()
        return ""
    
    def diff_snapshots(self, snapshot_a: SceneSnapshot, snapshot_b: SceneSnapshot) -> Dict[str, Any]:
        """Compute difference between two snapshots"""
        diff = {
            'objects_added': [],
            'objects_removed': [],
            'objects_modified': [],
            'materials_added': [],
            'materials_removed': [],
            'cameras_added': [],
            'cameras_removed': []
        }
        
        # Object diffs
        keys_a = set(snapshot_a.objects.keys())
        keys_b = set(snapshot_b.objects.keys())
        
        diff['objects_added'] = list(keys_b - keys_a)
        diff['objects_removed'] = list(keys_a - keys_b)
        
        for key in keys_a & keys_b:
            if snapshot_a.objects[key].to_dict() != snapshot_b.objects[key].to_dict():
                diff['objects_modified'].append(key)
        
        # Material diffs
        mat_keys_a = set(snapshot_a.materials.keys())
        mat_keys_b = set(snapshot_b.materials.keys())
        diff['materials_added'] = list(mat_keys_b - mat_keys_a)
        diff['materials_removed'] = list(mat_keys_a - mat_keys_b)
        
        # Camera diffs
        cam_keys_a = set(snapshot_a.cameras.keys())
        cam_keys_b = set(snapshot_b.cameras.keys())
        diff['cameras_added'] = list(cam_keys_b - cam_keys_a)
        diff['cameras_removed'] = list(cam_keys_a - cam_keys_b)
        
        return diff
    
    def get_changes(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Get tracked changes since timestamp"""
        if since is None:
            return self.tracked_changes.copy()
        
        since_iso = since.isoformat()
        return [c for c in self.tracked_changes if c['timestamp'] >= since_iso]
    
    def clear_changes(self):
        """Clear change tracking"""
        self.tracked_changes.clear()
    
    def rollback(self, steps: int = 1) -> bool:
        """Rollback to previous snapshot"""
        if len(self.snapshots) <= steps:
            return False
        
        self.snapshots = self.snapshots[:-steps]
        self.current_snapshot = self.snapshots[-1] if self.snapshots else None
        self._save_state()
        return True
    
    def export_state(self, output_path: Path) -> bool:
        """Export current state to file"""
        if not self.current_snapshot:
            return False
        
        try:
            with open(output_path, 'w') as f:
                json.dump(self.current_snapshot.to_dict(), f, indent=2)
            return True
        except Exception:
            return False
    
    def import_state(self, input_path: Path) -> bool:
        """Import state from file"""
        try:
            with open(input_path, 'r') as f:
                data = json.load(f)
            
            snapshot = SceneSnapshot.from_dict(data)
            self.current_snapshot = snapshot
            self.snapshots.append(snapshot)
            self._save_state()
            return True
        except Exception:
            return False
    
    def _track_change(self, change_type: str, data: Dict[str, Any]):
        """Track a state change"""
        self.tracked_changes.append({
            'timestamp': datetime.utcnow().isoformat(),
            'type': change_type,
            'data': data
        })
        
        # Keep only recent changes
        if len(self.tracked_changes) > 1000:
            self.tracked_changes = self.tracked_changes[-1000:]
    
    def _save_state(self):
        """Persist state to disk"""
        state_file = self.state_dir / "current_state.json"
        
        if self.current_snapshot:
            try:
                with open(state_file, 'w') as f:
                    json.dump({
                        'current': self.current_snapshot.to_dict(),
                        'history': [s.to_dict() for s in self.snapshots[-10:]],
                        'changes': self.tracked_changes[-100:]
                    }, f, indent=2)
            except Exception:
                pass  # Silent fail for state persistence
    
    def _load_state(self):
        """Load persisted state from disk"""
        state_file = self.state_dir / "current_state.json"
        
        if not state_file.exists():
            return
        
        try:
            with open(state_file, 'r') as f:
                data = json.load(f)
            
            if 'current' in data:
                self.current_snapshot = SceneSnapshot.from_dict(data['current'])
            
            if 'history' in data:
                self.snapshots = [SceneSnapshot.from_dict(s) for s in data['history']]
            
            if 'changes' in data:
                self.tracked_changes = data['changes']
        except Exception:
            pass  # Silent fail


__all__ = [
    'BlenderState',
    'ObjectState',
    'MaterialState',
    'CameraState',
    'RenderState',
    'SceneSnapshot',
    'StateVersion'
]

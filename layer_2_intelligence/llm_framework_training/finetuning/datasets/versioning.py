"""
Dataset Versioning - Content-Addressable Storage with Lineage

Uses SHA-256 hashing for dataset identity.
Git-style versioning with full lineage tracking.
"""

import hashlib
import json
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from enum import Enum


class VersionStatus(Enum):
    """Dataset version status"""
    DRAFT = "draft"
    VALIDATED = "validated"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


@dataclass
class DatasetVersion:
    """
    Content-addressable dataset version.
    
    Version ID is SHA-256 hash of dataset content + metadata.
    Enables deduplication and integrity verification.
    """
    
    # Identity
    name: str
    version_id: str  # SHA-256 hash
    version_tag: Optional[str] = None  # Human-readable (e.g., "v1.2.3")
    
    # Content
    content_hash: str = None  # Hash of raw samples
    metadata_hash: str = None  # Hash of metadata
    sample_count: int = 0
    
    # Lineage
    parent_version: Optional[str] = None  # Parent version_id
    derived_from: List[str] = field(default_factory=list)  # Source datasets
    transform_chain: List[str] = field(default_factory=list)  # Applied transforms
    
    # Splits
    split_hashes: Dict[str, str] = field(default_factory=dict)  # train/val/test
    split_sizes: Dict[str, int] = field(default_factory=dict)
    
    # Metadata
    status: VersionStatus = VersionStatus.DRAFT
    created_at: float = field(default_factory=time.time)
    created_by: Optional[str] = None
    description: Optional[str] = None
    tags: Dict[str, str] = field(default_factory=dict)
    
    # Quality metrics
    quality_score: Optional[float] = None
    bias_score: Optional[float] = None
    diversity_score: Optional[float] = None
    validation_results: Dict[str, Any] = field(default_factory=dict)
    
    # Storage
    storage_path: Optional[str] = None
    storage_size_bytes: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DatasetVersion':
        """Create from dictionary"""
        if 'status' in data and isinstance(data['status'], str):
            data['status'] = VersionStatus(data['status'])
        return cls(**data)


@dataclass
class DatasetLineage:
    """
    Full lineage graph for a dataset.
    
    Tracks all transformations, merges, and filtering operations.
    Enables reproducibility and audit trails.
    """
    
    root_version: str  # Original dataset version_id
    current_version: str
    
    # Lineage graph (adjacency list)
    graph: Dict[str, List[str]] = field(default_factory=dict)  # version_id -> children
    
    # Annotations
    operations: Dict[str, Dict[str, Any]] = field(default_factory=dict)  # version_id -> operation
    
    def add_derivation(
        self,
        parent_id: str,
        child_id: str,
        operation: str,
        params: Dict[str, Any]
    ):
        """Record a derivation operation"""
        if parent_id not in self.graph:
            self.graph[parent_id] = []
        
        self.graph[parent_id].append(child_id)
        
        self.operations[child_id] = {
            'operation': operation,
            'params': params,
            'timestamp': time.time()
        }
    
    def get_path_to_root(self, version_id: str) -> List[str]:
        """Get path from version to root"""
        # BFS to find path
        from collections import deque
        
        queue = deque([(version_id, [version_id])])
        visited = {version_id}
        
        while queue:
            current, path = queue.popleft()
            
            if current == self.root_version:
                return list(reversed(path))
            
            # Find parents
            for parent, children in self.graph.items():
                if current in children and parent not in visited:
                    visited.add(parent)
                    queue.append((parent, path + [parent]))
        
        return []
    
    def get_operation_history(self, version_id: str) -> List[Dict[str, Any]]:
        """Get full operation history leading to version"""
        path = self.get_path_to_root(version_id)
        
        history = []
        for vid in path[1:]:  # Skip root
            if vid in self.operations:
                history.append({
                    'version_id': vid,
                    **self.operations[vid]
                })
        
        return history


@dataclass
class DatasetDiff:
    """
    Diff between two dataset versions.
    
    Identifies:
    - Added samples
    - Removed samples
    - Modified samples
    - Metadata changes
    """
    
    version_a: str
    version_b: str
    
    # Sample changes
    added_samples: List[str] = field(default_factory=list)  # Sample IDs
    removed_samples: List[str] = field(default_factory=list)
    modified_samples: List[str] = field(default_factory=list)
    
    # Statistics
    total_added: int = 0
    total_removed: int = 0
    total_modified: int = 0
    total_unchanged: int = 0
    
    # Metadata changes
    metadata_changes: Dict[str, Any] = field(default_factory=dict)
    
    def summary(self) -> str:
        """Human-readable summary"""
        return (
            f"Dataset diff: {self.version_a[:8]} -> {self.version_b[:8]}\n"
            f"  Added: {self.total_added}\n"
            f"  Removed: {self.total_removed}\n"
            f"  Modified: {self.total_modified}\n"
            f"  Unchanged: {self.total_unchanged}"
        )


class DatasetHasher:
    """
    Content-addressable hashing for datasets.
    
    Generates reproducible SHA-256 hashes based on:
    - Sample content (deterministic ordering)
    - Metadata
    - Schema version
    """
    
    SCHEMA_VERSION = "1.0.0"
    
    @staticmethod
    def hash_samples(samples: List[Dict[str, Any]]) -> str:
        """
        Hash dataset samples.
        
        Sorts samples by ID for deterministic hashing.
        """
        # Sort by ID for deterministic ordering
        sorted_samples = sorted(samples, key=lambda s: s.get('id', ''))
        
        # Create canonical JSON representation
        canonical = json.dumps(
            sorted_samples,
            sort_keys=True,
            separators=(',', ':'),  # Compact format
            ensure_ascii=True
        )
        
        # SHA-256 hash
        hasher = hashlib.sha256()
        hasher.update(canonical.encode('utf-8'))
        
        return hasher.hexdigest()
    
    @staticmethod
    def hash_metadata(metadata: Dict[str, Any]) -> str:
        """Hash dataset metadata"""
        canonical = json.dumps(
            metadata,
            sort_keys=True,
            separators=(',', ':'),
            ensure_ascii=True
        )
        
        hasher = hashlib.sha256()
        hasher.update(canonical.encode('utf-8'))
        
        return hasher.hexdigest()
    
    @classmethod
    def compute_version_id(
        cls,
        samples: List[Dict[str, Any]],
        metadata: Dict[str, Any]
    ) -> str:
        """
        Compute version ID from content.
        
        Version ID = SHA-256(schema_version + content_hash + metadata_hash)
        """
        content_hash = cls.hash_samples(samples)
        metadata_hash = cls.hash_metadata(metadata)
        
        # Combined hash
        combined = f"{cls.SCHEMA_VERSION}:{content_hash}:{metadata_hash}"
        
        hasher = hashlib.sha256()
        hasher.update(combined.encode('utf-8'))
        
        return hasher.hexdigest()
    
    @staticmethod
    def verify_integrity(
        samples: List[Dict[str, Any]],
        expected_hash: str
    ) -> bool:
        """Verify dataset integrity"""
        actual_hash = DatasetHasher.hash_samples(samples)
        return actual_hash == expected_hash


class VersionRegistry:
    """
    Registry for dataset versions.
    
    Stores version metadata and manages lineage.
    """
    
    def __init__(self, storage_path: Path):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.versions: Dict[str, DatasetVersion] = {}
        self.lineages: Dict[str, DatasetLineage] = {}
        
        self._load_registry()
    
    def register_version(self, version: DatasetVersion) -> bool:
        """Register a new dataset version"""
        if version.version_id in self.versions:
            return False
        
        self.versions[version.version_id] = version
        self._save_version(version)
        
        # Initialize lineage if root
        if not version.parent_version:
            self.lineages[version.name] = DatasetLineage(
                root_version=version.version_id,
                current_version=version.version_id
            )
        
        return True
    
    def get_version(
        self,
        name: str,
        version_id: Optional[str] = None,
        tag: Optional[str] = None
    ) -> Optional[DatasetVersion]:
        """Get dataset version by ID or tag"""
        if version_id:
            return self.versions.get(version_id)
        
        if tag == "latest":
            # Get latest version for name
            versions = [
                v for v in self.versions.values()
                if v.name == name and v.status == VersionStatus.ACTIVE
            ]
            if versions:
                return max(versions, key=lambda v: v.created_at)
        
        # Find by tag
        for version in self.versions.values():
            if version.name == name and version.version_tag == tag:
                return version
        
        return None
    
    def list_versions(
        self,
        name: str,
        status: Optional[VersionStatus] = None
    ) -> List[DatasetVersion]:
        """List all versions of a dataset"""
        versions = [v for v in self.versions.values() if v.name == name]
        
        if status:
            versions = [v for v in versions if v.status == status]
        
        return sorted(versions, key=lambda v: v.created_at, reverse=True)
    
    def get_lineage(self, name: str) -> Optional[DatasetLineage]:
        """Get lineage graph for dataset"""
        return self.lineages.get(name)
    
    def compute_diff(
        self,
        version_a: DatasetVersion,
        version_b: DatasetVersion
    ) -> DatasetDiff:
        """Compute diff between two versions"""
        # Load both datasets
        samples_a = self._load_samples(version_a.version_id)
        samples_b = self._load_samples(version_b.version_id)
        
        # Create ID maps
        ids_a = {s['id'] for s in samples_a}
        ids_b = {s['id'] for s in samples_b}
        
        # Compute changes
        added = ids_b - ids_a
        removed = ids_a - ids_b
        common = ids_a & ids_b
        
        # Check for modifications in common samples
        samples_a_map = {s['id']: s for s in samples_a}
        samples_b_map = {s['id']: s for s in samples_b}
        
        modified = []
        for sid in common:
            if samples_a_map[sid] != samples_b_map[sid]:
                modified.append(sid)
        
        return DatasetDiff(
            version_a=version_a.version_id,
            version_b=version_b.version_id,
            added_samples=list(added),
            removed_samples=list(removed),
            modified_samples=modified,
            total_added=len(added),
            total_removed=len(removed),
            total_modified=len(modified),
            total_unchanged=len(common) - len(modified)
        )
    
    def _save_version(self, version: DatasetVersion):
        """Save version metadata to disk"""
        version_file = self.storage_path / f"{version.version_id}.json"
        with open(version_file, 'w') as f:
            json.dump(version.to_dict(), f, indent=2, default=str)
    
    def _load_registry(self):
        """Load all versions from disk"""
        for version_file in self.storage_path.glob("*.json"):
            with open(version_file, 'r') as f:
                data = json.load(f)
                version = DatasetVersion.from_dict(data)
                self.versions[version.version_id] = version
    
    def _load_samples(self, version_id: str) -> List[Dict[str, Any]]:
        """Load dataset samples"""
        version = self.versions.get(version_id)
        if not version or not version.storage_path:
            return []
        
        samples_path = Path(version.storage_path)
        if not samples_path.exists():
            return []
        
        samples = []
        with open(samples_path, 'r') as f:
            for line in f:
                samples.append(json.loads(line))
        
        return samples

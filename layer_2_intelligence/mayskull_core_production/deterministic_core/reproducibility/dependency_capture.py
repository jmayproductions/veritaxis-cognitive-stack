# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Dependency Capture
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import hashlib
import sys


@dataclass
class DependencyInfo:
    """Information about a dependency."""
    name: str
    version: str
    location: Optional[str] = None
    requirements: List[str] = field(default_factory=list)


@dataclass
class DependencyManifest:
    """Manifest of all dependencies."""
    manifest_id: str
    captured_at: datetime
    python_version: str
    dependencies: Dict[str, DependencyInfo]
    hash: str


class DependencyCapture:
    """
    Captures dependency information for reproducibility.
    
    Captures:
    - Installed packages
    - Package versions
    - Dependency tree
    """
    
    def __init__(self):
        self._manifests: Dict[str, DependencyManifest] = {}
    
    def capture(self) -> DependencyManifest:
        """Capture current dependencies."""
        dependencies = {}
        
        # Try to get package info from importlib.metadata
        try:
            if sys.version_info >= (3, 8):
                from importlib.metadata import distributions
                
                for dist in distributions():
                    name = dist.metadata.get('Name', '')
                    version = dist.metadata.get('Version', '')
                    
                    # Get requirements if available
                    requirements = []
                    requires = dist.requires
                    if requires:
                        requirements = [str(r) for r in requires[:10]]
                    
                    dependencies[name] = DependencyInfo(
                        name=name,
                        version=version,
                        requirements=requirements,
                    )
        except Exception:
            pass
        
        # Compute hash
        hash_data = {
            name: info.version 
            for name, info in dependencies.items()
        }
        hash_str = hashlib.sha256(
            str(sorted(hash_data.items())).encode()
        ).hexdigest()
        
        manifest = DependencyManifest(
            manifest_id=str(uuid.uuid4()),
            captured_at=datetime.now(),
            python_version=sys.version,
            dependencies=dependencies,
            hash=hash_str,
        )
        
        self._manifests[manifest.manifest_id] = manifest
        return manifest
    
    def compare(
        self,
        manifest1: DependencyManifest,
        manifest2: DependencyManifest,
    ) -> Dict[str, Any]:
        """Compare two dependency manifests."""
        differences = {
            "added": [],
            "removed": [],
            "version_changed": [],
        }
        
        names1 = set(manifest1.dependencies.keys())
        names2 = set(manifest2.dependencies.keys())
        
        # Added dependencies
        for name in names2 - names1:
            differences["added"].append({
                "name": name,
                "version": manifest2.dependencies[name].version,
            })
        
        # Removed dependencies
        for name in names1 - names2:
            differences["removed"].append({
                "name": name,
                "version": manifest1.dependencies[name].version,
            })
        
        # Version changes
        for name in names1 & names2:
            v1 = manifest1.dependencies[name].version
            v2 = manifest2.dependencies[name].version
            if v1 != v2:
                differences["version_changed"].append({
                    "name": name,
                    "from": v1,
                    "to": v2,
                })
        
        return differences
    
    def verify_dependencies(
        self,
        manifest: DependencyManifest,
    ) -> Dict[str, Any]:
        """Verify current dependencies match manifest."""
        current = self.capture()
        return self.compare(manifest, current)
    
    def get_dependency(
        self,
        name: str,
        manifest: Optional[DependencyManifest] = None,
    ) -> Optional[DependencyInfo]:
        """Get info about a specific dependency."""
        if manifest:
            return manifest.dependencies.get(name)
        
        # Get from current environment
        current = self.capture()
        return current.dependencies.get(name)
    
    def generate_requirements(
        self,
        manifest: DependencyManifest,
        pinned: bool = True,
    ) -> str:
        """Generate requirements.txt content."""
        lines = []
        
        for name, info in sorted(manifest.dependencies.items()):
            if pinned:
                lines.append(f"{name}=={info.version}")
            else:
                lines.append(name)
        
        return "\n".join(lines)
    
    def get_manifest(self, manifest_id: str) -> Optional[DependencyManifest]:
        """Get a manifest by ID."""
        return self._manifests.get(manifest_id)
    
    def export_manifest(self, manifest: DependencyManifest) -> Dict[str, Any]:
        """Export manifest to dictionary."""
        return {
            "manifest_id": manifest.manifest_id,
            "captured_at": manifest.captured_at.isoformat(),
            "python_version": manifest.python_version,
            "dependencies": {
                name: {
                    "name": info.name,
                    "version": info.version,
                    "location": info.location,
                    "requirements": info.requirements,
                }
                for name, info in manifest.dependencies.items()
            },
            "hash": manifest.hash,
        }
    
    def import_manifest(self, data: Dict[str, Any]) -> DependencyManifest:
        """Import manifest from dictionary."""
        dependencies = {}
        for name, info in data["dependencies"].items():
            dependencies[name] = DependencyInfo(
                name=info["name"],
                version=info["version"],
                location=info.get("location"),
                requirements=info.get("requirements", []),
            )
        
        manifest = DependencyManifest(
            manifest_id=data["manifest_id"],
            captured_at=datetime.fromisoformat(data["captured_at"]),
            python_version=data["python_version"],
            dependencies=dependencies,
            hash=data["hash"],
        )
        
        self._manifests[manifest.manifest_id] = manifest
        return manifest
    
    def get_stats(self) -> Dict[str, Any]:
        """Get capture statistics."""
        return {
            "total_manifests": len(self._manifests),
        }

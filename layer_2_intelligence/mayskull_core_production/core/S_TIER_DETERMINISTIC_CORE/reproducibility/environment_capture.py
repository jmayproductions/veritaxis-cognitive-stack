# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Environment Capture
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
import os
import sys
import platform
import uuid
import hashlib


@dataclass
class EnvironmentSnapshot:
    """Snapshot of execution environment."""
    snapshot_id: str
    captured_at: datetime
    python_version: str
    platform_info: Dict[str, str]
    environment_vars: Dict[str, str]
    sys_path: List[str]
    working_directory: str
    hash: str


class EnvironmentCapture:
    """
    Captures execution environment for reproducibility.
    
    Captures:
    - Python version
    - Platform info
    - Environment variables
    - System path
    """
    
    def __init__(self):
        self._snapshots: Dict[str, EnvironmentSnapshot] = {}
        self._excluded_vars: Set[str] = {
            "PATH", "HOME", "USER", "PWD", "SHELL",
            "TERM", "LANG", "DISPLAY", "SSH_AUTH_SOCK",
        }
        self._included_prefixes: List[str] = [
            "PYTHON", "PIP", "VIRTUAL_ENV",
        ]
    
    def capture(
        self,
        include_all_vars: bool = False,
    ) -> EnvironmentSnapshot:
        """Capture current environment."""
        # Capture environment variables
        env_vars = {}
        for key, value in os.environ.items():
            if include_all_vars:
                if key not in self._excluded_vars:
                    env_vars[key] = value
            else:
                for prefix in self._included_prefixes:
                    if key.startswith(prefix):
                        env_vars[key] = value
                        break
        
        # Capture platform info
        platform_info = {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_implementation": platform.python_implementation(),
        }
        
        # Compute hash
        hash_data = {
            "python_version": sys.version,
            "platform": platform_info,
            "env_vars": env_vars,
        }
        hash_str = hashlib.sha256(
            str(sorted(str(hash_data).encode())).encode()
        ).hexdigest()
        
        snapshot = EnvironmentSnapshot(
            snapshot_id=str(uuid.uuid4()),
            captured_at=datetime.now(),
            python_version=sys.version,
            platform_info=platform_info,
            environment_vars=env_vars,
            sys_path=sys.path.copy(),
            working_directory=os.getcwd(),
            hash=hash_str,
        )
        
        self._snapshots[snapshot.snapshot_id] = snapshot
        return snapshot
    
    def compare(
        self,
        snapshot1: EnvironmentSnapshot,
        snapshot2: EnvironmentSnapshot,
    ) -> Dict[str, Any]:
        """Compare two environment snapshots."""
        differences = {
            "python_version": {},
            "platform": {},
            "env_vars": {},
            "sys_path": {},
        }
        
        # Compare Python version
        if snapshot1.python_version != snapshot2.python_version:
            differences["python_version"] = {
                "snapshot1": snapshot1.python_version,
                "snapshot2": snapshot2.python_version,
            }
        
        # Compare platform
        for key in set(snapshot1.platform_info) | set(snapshot2.platform_info):
            v1 = snapshot1.platform_info.get(key)
            v2 = snapshot2.platform_info.get(key)
            if v1 != v2:
                differences["platform"][key] = {"snapshot1": v1, "snapshot2": v2}
        
        # Compare environment variables
        all_vars = set(snapshot1.environment_vars) | set(snapshot2.environment_vars)
        for var in all_vars:
            v1 = snapshot1.environment_vars.get(var)
            v2 = snapshot2.environment_vars.get(var)
            if v1 != v2:
                differences["env_vars"][var] = {"snapshot1": v1, "snapshot2": v2}
        
        # Compare sys.path
        if snapshot1.sys_path != snapshot2.sys_path:
            added = set(snapshot2.sys_path) - set(snapshot1.sys_path)
            removed = set(snapshot1.sys_path) - set(snapshot2.sys_path)
            differences["sys_path"] = {"added": list(added), "removed": list(removed)}
        
        return differences
    
    def verify_environment(
        self,
        snapshot: EnvironmentSnapshot,
    ) -> Dict[str, Any]:
        """Verify current environment matches snapshot."""
        current = self.capture()
        return self.compare(snapshot, current)
    
    def exclude_variable(self, var_name: str) -> None:
        """Exclude a variable from capture."""
        self._excluded_vars.add(var_name)
    
    def include_prefix(self, prefix: str) -> None:
        """Include variables with a prefix."""
        self._included_prefixes.append(prefix)
    
    def get_snapshot(self, snapshot_id: str) -> Optional[EnvironmentSnapshot]:
        """Get a snapshot by ID."""
        return self._snapshots.get(snapshot_id)
    
    def export_snapshot(self, snapshot: EnvironmentSnapshot) -> Dict[str, Any]:
        """Export snapshot to dictionary."""
        return {
            "snapshot_id": snapshot.snapshot_id,
            "captured_at": snapshot.captured_at.isoformat(),
            "python_version": snapshot.python_version,
            "platform_info": snapshot.platform_info,
            "environment_vars": snapshot.environment_vars,
            "sys_path": snapshot.sys_path,
            "working_directory": snapshot.working_directory,
            "hash": snapshot.hash,
        }
    
    def import_snapshot(self, data: Dict[str, Any]) -> EnvironmentSnapshot:
        """Import snapshot from dictionary."""
        snapshot = EnvironmentSnapshot(
            snapshot_id=data["snapshot_id"],
            captured_at=datetime.fromisoformat(data["captured_at"]),
            python_version=data["python_version"],
            platform_info=data["platform_info"],
            environment_vars=data["environment_vars"],
            sys_path=data["sys_path"],
            working_directory=data["working_directory"],
            hash=data["hash"],
        )
        self._snapshots[snapshot.snapshot_id] = snapshot
        return snapshot
    
    def get_stats(self) -> Dict[str, Any]:
        """Get capture statistics."""
        return {
            "total_snapshots": len(self._snapshots),
            "excluded_vars": len(self._excluded_vars),
            "included_prefixes": len(self._included_prefixes),
        }

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Reproducibility Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid
import hashlib


class ReproducibilityLevel(str, Enum):
    """Levels of reproducibility."""
    EXACT = "exact"         # Bit-for-bit identical
    SEMANTIC = "semantic"   # Same logical result
    APPROXIMATE = "approximate"  # Within tolerance


@dataclass
class ReproducibilityReport:
    """Report on reproducibility validation."""
    report_id: str
    execution_id: str
    level: ReproducibilityLevel
    created_at: datetime
    original_hash: str
    reproduced_hash: Optional[str] = None
    matches: bool = False
    differences: List[str] = field(default_factory=list)
    environment_match: bool = False
    config_match: bool = False
    dependency_match: bool = False


@dataclass
class ReproducibilityPackage:
    """Complete package for reproducing an execution."""
    package_id: str
    execution_id: str
    created_at: datetime
    environment_snapshot: Dict[str, Any]
    config_snapshot: Dict[str, Any]
    dependency_manifest: Dict[str, Any]
    runtime_snapshot: Dict[str, Any]
    execution_data: Dict[str, Any]
    hash: str


class ReproducibilityEngine:
    """
    Ensures execution reproducibility.
    
    Captures:
    - Environment state
    - Configuration
    - Dependencies
    - Runtime conditions
    """
    
    def __init__(self):
        self._packages: Dict[str, ReproducibilityPackage] = {}
        self._reports: List[ReproducibilityReport] = []
    
    def create_package(
        self,
        execution_id: str,
        environment: Dict[str, Any],
        config: Dict[str, Any],
        dependencies: Dict[str, Any],
        runtime: Dict[str, Any],
        execution_data: Dict[str, Any],
    ) -> ReproducibilityPackage:
        """Create a reproducibility package for an execution."""
        package_id = str(uuid.uuid4())
        
        # Compute hash of all captured data
        hash_data = {
            "environment": environment,
            "config": config,
            "dependencies": dependencies,
            "runtime": runtime,
            "execution_data": execution_data,
        }
        hash_str = hashlib.sha256(
            str(sorted(hash_data.items())).encode()
        ).hexdigest()
        
        package = ReproducibilityPackage(
            package_id=package_id,
            execution_id=execution_id,
            created_at=datetime.now(),
            environment_snapshot=environment,
            config_snapshot=config,
            dependency_manifest=dependencies,
            runtime_snapshot=runtime,
            execution_data=execution_data,
            hash=hash_str,
        )
        
        self._packages[execution_id] = package
        return package
    
    def get_package(self, execution_id: str) -> Optional[ReproducibilityPackage]:
        """Get a reproducibility package."""
        return self._packages.get(execution_id)
    
    def validate_reproducibility(
        self,
        original_id: str,
        reproduced_id: str,
        level: ReproducibilityLevel = ReproducibilityLevel.EXACT,
    ) -> ReproducibilityReport:
        """Validate reproducibility between two executions."""
        original = self._packages.get(original_id)
        reproduced = self._packages.get(reproduced_id)
        
        if not original or not reproduced:
            return ReproducibilityReport(
                report_id=str(uuid.uuid4()),
                execution_id=original_id,
                level=level,
                created_at=datetime.now(),
                original_hash=original.hash if original else "",
                matches=False,
                differences=["Package not found"],
            )
        
        differences = []
        
        # Compare environment
        env_match = self._compare_dicts(
            original.environment_snapshot,
            reproduced.environment_snapshot,
            "environment",
            differences,
        )
        
        # Compare config
        config_match = self._compare_dicts(
            original.config_snapshot,
            reproduced.config_snapshot,
            "config",
            differences,
        )
        
        # Compare dependencies
        dep_match = self._compare_dicts(
            original.dependency_manifest,
            reproduced.dependency_manifest,
            "dependencies",
            differences,
        )
        
        # Determine overall match based on level
        if level == ReproducibilityLevel.EXACT:
            matches = original.hash == reproduced.hash
        elif level == ReproducibilityLevel.SEMANTIC:
            matches = env_match and config_match and dep_match
        else:
            matches = len(differences) < 5  # Allow some differences
        
        report = ReproducibilityReport(
            report_id=str(uuid.uuid4()),
            execution_id=original_id,
            level=level,
            created_at=datetime.now(),
            original_hash=original.hash,
            reproduced_hash=reproduced.hash,
            matches=matches,
            differences=differences,
            environment_match=env_match,
            config_match=config_match,
            dependency_match=dep_match,
        )
        
        self._reports.append(report)
        return report
    
    def _compare_dicts(
        self,
        original: Dict[str, Any],
        reproduced: Dict[str, Any],
        prefix: str,
        differences: List[str],
    ) -> bool:
        """Compare two dictionaries and record differences."""
        all_keys = set(original.keys()) | set(reproduced.keys())
        match = True
        
        for key in all_keys:
            if key not in original:
                differences.append(f"{prefix}.{key}: missing in original")
                match = False
            elif key not in reproduced:
                differences.append(f"{prefix}.{key}: missing in reproduced")
                match = False
            elif original[key] != reproduced[key]:
                differences.append(
                    f"{prefix}.{key}: {original[key]} != {reproduced[key]}"
                )
                match = False
        
        return match
    
    def export_package(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Export a reproducibility package for storage/transfer."""
        package = self._packages.get(execution_id)
        if not package:
            return None
        
        return {
            "package_id": package.package_id,
            "execution_id": package.execution_id,
            "created_at": package.created_at.isoformat(),
            "environment": package.environment_snapshot,
            "config": package.config_snapshot,
            "dependencies": package.dependency_manifest,
            "runtime": package.runtime_snapshot,
            "execution_data": package.execution_data,
            "hash": package.hash,
        }
    
    def import_package(self, data: Dict[str, Any]) -> ReproducibilityPackage:
        """Import a reproducibility package."""
        package = ReproducibilityPackage(
            package_id=data["package_id"],
            execution_id=data["execution_id"],
            created_at=datetime.fromisoformat(data["created_at"]),
            environment_snapshot=data["environment"],
            config_snapshot=data["config"],
            dependency_manifest=data["dependencies"],
            runtime_snapshot=data["runtime"],
            execution_data=data["execution_data"],
            hash=data["hash"],
        )
        
        self._packages[package.execution_id] = package
        return package
    
    def get_reports(
        self,
        execution_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[ReproducibilityReport]:
        """Get reproducibility reports."""
        reports = self._reports
        if execution_id:
            reports = [r for r in reports if r.execution_id == execution_id]
        return reports[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get reproducibility statistics."""
        successful = sum(1 for r in self._reports if r.matches)
        return {
            "total_packages": len(self._packages),
            "total_reports": len(self._reports),
            "successful_reproductions": successful,
            "success_rate": successful / len(self._reports) if self._reports else 0,
        }

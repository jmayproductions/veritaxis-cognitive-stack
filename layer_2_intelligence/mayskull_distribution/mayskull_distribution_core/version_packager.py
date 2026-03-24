"""
MaySkull Version Packager v1.0.0

Versioned OS build management with semantic versioning,
release channels, and upgrade paths.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
from enum import Enum
import re
import json


class ReleaseChannel(Enum):
    """Release channels"""
    NIGHTLY = "nightly"
    ALPHA = "alpha"
    BETA = "beta"
    RC = "rc"
    STABLE = "stable"
    LTS = "lts"


class VersionBump(Enum):
    """Version bump types"""
    MAJOR = "major"
    MINOR = "minor"
    PATCH = "patch"
    PRERELEASE = "prerelease"
    BUILD = "build"


@dataclass
class SemanticVersion:
    """Semantic version representation"""
    major: int
    minor: int
    patch: int
    prerelease: Optional[str] = None
    build: Optional[str] = None
    
    def __str__(self) -> str:
        version = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            version += f"-{self.prerelease}"
        if self.build:
            version += f"+{self.build}"
        return version
    
    def __lt__(self, other: "SemanticVersion") -> bool:
        if (self.major, self.minor, self.patch) != (other.major, other.minor, other.patch):
            return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)
        if self.prerelease and not other.prerelease:
            return True
        if not self.prerelease and other.prerelease:
            return False
        return (self.prerelease or "") < (other.prerelease or "")
    
    @classmethod
    def parse(cls, version_str: str) -> "SemanticVersion":
        """Parse version string"""
        pattern = r"^(\d+)\.(\d+)\.(\d+)(?:-([a-zA-Z0-9.-]+))?(?:\+([a-zA-Z0-9.-]+))?$"
        match = re.match(pattern, version_str)
        if not match:
            raise ValueError(f"Invalid version string: {version_str}")
        
        return cls(
            major=int(match.group(1)),
            minor=int(match.group(2)),
            patch=int(match.group(3)),
            prerelease=match.group(4),
            build=match.group(5)
        )


@dataclass
class VersionedRelease:
    """Versioned release record"""
    release_id: UUID
    version: SemanticVersion
    channel: ReleaseChannel
    distro_type: str
    build_id: UUID
    artifacts: List[str]
    changelog: str
    release_notes: str
    released_at: datetime
    released_by: str
    checksum: str
    signature: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class UpgradePath:
    """Upgrade path between versions"""
    from_version: SemanticVersion
    to_version: SemanticVersion
    path_type: str  # direct, stepping, manual
    steps: List[SemanticVersion]
    breaking_changes: bool
    migration_required: bool
    migration_script: Optional[str] = None
    notes: str = ""


class VersionPackager:
    """
    MaySkull Version Packager
    
    Manages versioned OS builds with:
    - Semantic versioning
    - Release channels
    - Version history
    - Upgrade paths
    - Changelog generation
    """
    
    VERSION_PATTERN = re.compile(
        r"^(\d+)\.(\d+)\.(\d+)(?:-([a-zA-Z0-9.-]+))?(?:\+([a-zA-Z0-9.-]+))?$"
    )
    
    def __init__(self, storage_dir: str = "./versions"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.releases: Dict[UUID, VersionedRelease] = {}
        self.version_index: Dict[str, UUID] = {}  # version_str -> release_id
        self.channel_index: Dict[ReleaseChannel, List[UUID]] = {c: [] for c in ReleaseChannel}
    
    def parse_version(self, version_str: str) -> SemanticVersion:
        """Parse version string into components"""
        return SemanticVersion.parse(version_str)
    
    def bump_version(
        self,
        current: SemanticVersion,
        bump_type: VersionBump,
        prerelease_tag: Optional[str] = None
    ) -> SemanticVersion:
        """Bump version according to type"""
        if bump_type == VersionBump.MAJOR:
            return SemanticVersion(current.major + 1, 0, 0, prerelease_tag)
        elif bump_type == VersionBump.MINOR:
            return SemanticVersion(current.major, current.minor + 1, 0, prerelease_tag)
        elif bump_type == VersionBump.PATCH:
            return SemanticVersion(current.major, current.minor, current.patch + 1, prerelease_tag)
        elif bump_type == VersionBump.PRERELEASE:
            if current.prerelease:
                parts = current.prerelease.split(".")
                if parts[-1].isdigit():
                    parts[-1] = str(int(parts[-1]) + 1)
                else:
                    parts.append("1")
                new_prerelease = ".".join(parts)
            else:
                new_prerelease = prerelease_tag or "alpha.1"
            return SemanticVersion(current.major, current.minor, current.patch, new_prerelease)
        elif bump_type == VersionBump.BUILD:
            build = datetime.utcnow().strftime("%Y%m%d%H%M%S")
            return SemanticVersion(current.major, current.minor, current.patch, current.prerelease, build)
        else:
            raise ValueError(f"Unknown bump type: {bump_type}")
    
    def create_release(
        self,
        version: SemanticVersion,
        channel: ReleaseChannel,
        distro_type: str,
        build_id: UUID,
        artifacts: List[str],
        changelog: str = "",
        release_notes: str = "",
        released_by: str = "system",
        checksum: str = "",
        signature: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> VersionedRelease:
        """Create a new versioned release"""
        version_str = str(version)
        
        if version_str in self.version_index:
            raise ValueError(f"Version {version_str} already exists")
        
        release = VersionedRelease(
            release_id=uuid4(),
            version=version,
            channel=channel,
            distro_type=distro_type,
            build_id=build_id,
            artifacts=artifacts,
            changelog=changelog,
            release_notes=release_notes,
            released_at=datetime.utcnow(),
            released_by=released_by,
            checksum=checksum,
            signature=signature,
            metadata=metadata or {}
        )
        
        self.releases[release.release_id] = release
        self.version_index[version_str] = release.release_id
        self.channel_index[channel].append(release.release_id)
        
        self._save_release_metadata(release)
        
        return release
    
    def get_release(self, version_str: str) -> Optional[VersionedRelease]:
        """Get release by version string"""
        release_id = self.version_index.get(version_str)
        if release_id:
            return self.releases.get(release_id)
        return None
    
    def get_latest_release(
        self,
        channel: Optional[ReleaseChannel] = None,
        distro_type: Optional[str] = None
    ) -> Optional[VersionedRelease]:
        """Get latest release for channel/distro"""
        candidates = []
        
        for release in self.releases.values():
            if channel and release.channel != channel:
                continue
            if distro_type and release.distro_type != distro_type:
                continue
            candidates.append(release)
        
        if not candidates:
            return None
        
        return max(candidates, key=lambda r: r.version)
    
    def get_releases_for_channel(self, channel: ReleaseChannel) -> List[VersionedRelease]:
        """Get all releases for a channel"""
        release_ids = self.channel_index.get(channel, [])
        return [self.releases[rid] for rid in release_ids if rid in self.releases]
    
    def calculate_upgrade_path(
        self,
        from_version: SemanticVersion,
        to_version: SemanticVersion
    ) -> UpgradePath:
        """Calculate upgrade path between versions"""
        if from_version >= to_version:
            raise ValueError("Cannot downgrade or upgrade to same version")
        
        major_diff = to_version.major - from_version.major
        
        if major_diff == 0:
            return UpgradePath(
                from_version=from_version,
                to_version=to_version,
                path_type="direct",
                steps=[to_version],
                breaking_changes=False,
                migration_required=False,
                notes="Direct upgrade within same major version"
            )
        elif major_diff == 1:
            return UpgradePath(
                from_version=from_version,
                to_version=to_version,
                path_type="direct",
                steps=[to_version],
                breaking_changes=True,
                migration_required=True,
                migration_script=f"migrate_{from_version.major}_to_{to_version.major}.py",
                notes="Direct major version upgrade with migration"
            )
        else:
            steps = []
            for major in range(from_version.major + 1, to_version.major + 1):
                if major == to_version.major:
                    steps.append(to_version)
                else:
                    steps.append(SemanticVersion(major, 0, 0))
            
            return UpgradePath(
                from_version=from_version,
                to_version=to_version,
                path_type="stepping",
                steps=steps,
                breaking_changes=True,
                migration_required=True,
                migration_script="multi_step_migrate.py",
                notes=f"Stepping upgrade through {len(steps)} versions"
            )
    
    def generate_changelog(
        self,
        from_version: Optional[SemanticVersion] = None,
        to_version: Optional[SemanticVersion] = None
    ) -> str:
        """Generate changelog between versions"""
        releases = sorted(
            self.releases.values(),
            key=lambda r: r.version,
            reverse=True
        )
        
        changelog = "# MaySkull Changelog\n\n"
        
        for release in releases:
            if from_version and release.version < from_version:
                continue
            if to_version and release.version > to_version:
                continue
            
            changelog += f"## [{release.version}] - {release.released_at.strftime('%Y-%m-%d')}\n\n"
            changelog += f"**Channel:** {release.channel.value}\n"
            changelog += f"**Distribution:** {release.distro_type}\n\n"
            
            if release.changelog:
                changelog += release.changelog + "\n\n"
            
            changelog += "---\n\n"
        
        return changelog
    
    def _save_release_metadata(self, release: VersionedRelease) -> None:
        """Save release metadata to storage"""
        version_dir = self.storage_dir / str(release.version)
        version_dir.mkdir(parents=True, exist_ok=True)
        
        metadata = {
            "release_id": str(release.release_id),
            "version": str(release.version),
            "channel": release.channel.value,
            "distro_type": release.distro_type,
            "build_id": str(release.build_id),
            "artifacts": release.artifacts,
            "changelog": release.changelog,
            "release_notes": release.release_notes,
            "released_at": release.released_at.isoformat(),
            "released_by": release.released_by,
            "checksum": release.checksum,
            "signature": release.signature,
            "metadata": release.metadata
        }
        
        with open(version_dir / "release.json", "w") as f:
            json.dump(metadata, f, indent=2)
    
    def list_all_versions(self) -> List[SemanticVersion]:
        """List all versions in order"""
        versions = [self.parse_version(v) for v in self.version_index.keys()]
        return sorted(versions)

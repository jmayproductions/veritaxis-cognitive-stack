"""
Dataset Versioning & Lineage System

Git-like versioning for datasets:
- Semantic versioning (v1.0.0)
- Fingerprint-based change detection
- Parent/child lineage tracking
- Rollback and rebuild support

Author: MaySkull Team
Version: 1.0.0
"""

import json
import sqlite3
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass

from .dataset_schemas import (
    DatasetSpec,
    DatasetManifest,
    LineageRecord,
    LineageLink,
    LineageRelationship,
    ConsumerRecord,
    TargetEngine
)


# ============================================================================
# EXCEPTIONS
# ============================================================================

class VersionConflictError(Exception):
    """Raised when version already exists"""
    pass


class DatasetNotFoundError(Exception):
    """Raised when dataset doesn't exist"""
    pass


class LineageCycleError(Exception):
    """Raised when lineage would create a cycle"""
    pass


# ============================================================================
# VERSION MANAGEMENT
# ============================================================================

@dataclass
class VersionChange:
    """Description of what changed between versions"""
    change_type: str  # "major", "minor", "patch"
    description: str
    breaking: bool = False


class SemanticVersioner:
    """Manages semantic versioning for datasets"""
    
    @staticmethod
    def parse_version(version: str) -> Tuple[int, int, int]:
        """
        Parse semantic version string.
        
        Args:
            version: "v1.2.3"
        
        Returns:
            (major, minor, patch)
        """
        if not version.startswith("v"):
            raise ValueError(f"Version must start with 'v': {version}")
        
        parts = version[1:].split(".")
        if len(parts) != 3:
            raise ValueError(f"Invalid version format: {version}")
        
        return (int(parts[0]), int(parts[1]), int(parts[2]))
    
    @staticmethod
    def format_version(major: int, minor: int, patch: int) -> str:
        """Format semantic version"""
        return f"v{major}.{minor}.{patch}"
    
    @staticmethod
    def increment_major(version: str) -> str:
        """Increment major version: v1.2.3 → v2.0.0"""
        major, _, _ = SemanticVersioner.parse_version(version)
        return SemanticVersioner.format_version(major + 1, 0, 0)
    
    @staticmethod
    def increment_minor(version: str) -> str:
        """Increment minor version: v1.2.3 → v1.3.0"""
        major, minor, _ = SemanticVersioner.parse_version(version)
        return SemanticVersioner.format_version(major, minor + 1, 0)
    
    @staticmethod
    def increment_patch(version: str) -> str:
        """Increment patch version: v1.2.3 → v1.2.4"""
        major, minor, patch = SemanticVersioner.parse_version(version)
        return SemanticVersioner.format_version(major, minor, patch + 1)
    
    @staticmethod
    def compare_versions(v1: str, v2: str) -> int:
        """
        Compare two versions.
        
        Returns:
            -1 if v1 < v2
             0 if v1 == v2
             1 if v1 > v2
        """
        major1, minor1, patch1 = SemanticVersioner.parse_version(v1)
        major2, minor2, patch2 = SemanticVersioner.parse_version(v2)
        
        if (major1, minor1, patch1) < (major2, minor2, patch2):
            return -1
        elif (major1, minor1, patch1) > (major2, minor2, patch2):
            return 1
        else:
            return 0
    
    @staticmethod
    def suggest_next_version(
        current_version: str,
        change: VersionChange
    ) -> str:
        """
        Suggest next version based on change type.
        
        Args:
            current_version: Current version (e.g., "v1.2.3")
            change: Description of what changed
        
        Returns:
            Suggested next version
        """
        if change.change_type == "major" or change.breaking:
            return SemanticVersioner.increment_major(current_version)
        elif change.change_type == "minor":
            return SemanticVersioner.increment_minor(current_version)
        else:  # patch
            return SemanticVersioner.increment_patch(current_version)


# ============================================================================
# LINEAGE DATABASE
# ============================================================================

class LineageDatabase:
    """
    SQLite-based lineage tracking database.
    
    Stores:
    - Dataset records (versions, fingerprints, specs)
    - Parent/child relationships
    - Consumer history
    """
    
    def __init__(self, db_path: str = "./lineage.db"):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self._initialize_db()
    
    def _initialize_db(self):
        """Create database schema if not exists"""
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        # Datasets table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS datasets (
                dataset_id TEXT PRIMARY KEY,
                dataset_name TEXT NOT NULL,
                version TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                build_timestamp TEXT NOT NULL,
                spec_snapshot TEXT NOT NULL,
                rebuild_count INTEGER DEFAULT 0,
                last_verified TEXT,
                UNIQUE(dataset_name, version)
            )
        """)
        
        # Lineage relationships table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lineage_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_id TEXT NOT NULL,
                child_id TEXT NOT NULL,
                relationship TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (parent_id) REFERENCES datasets(dataset_id),
                FOREIGN KEY (child_id) REFERENCES datasets(dataset_id),
                UNIQUE(parent_id, child_id, relationship)
            )
        """)
        
        # Consumers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS consumers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT NOT NULL,
                consumer_type TEXT NOT NULL,
                project_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                metadata TEXT,
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        self.conn.commit()
    
    def store_dataset(self, record: LineageRecord) -> bool:
        """
        Store dataset record.
        
        Returns:
            True if stored, False if already exists
        """
        cursor = self.conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO datasets 
                (dataset_id, dataset_name, version, fingerprint, build_timestamp, 
                 spec_snapshot, rebuild_count, last_verified)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record.dataset_id,
                record.dataset_id.rsplit('_', 1)[0],  # Extract name
                record.version,
                record.fingerprint,
                record.build_timestamp,
                json.dumps(record.spec_snapshot),
                record.rebuild_count,
                record.last_verified
            ))
            
            self.conn.commit()
            return True
            
        except sqlite3.IntegrityError:
            # Already exists
            return False
    
    def get_dataset(self, dataset_id: str) -> Optional[LineageRecord]:
        """Retrieve dataset record"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT dataset_id, version, fingerprint, build_timestamp, 
                   spec_snapshot, rebuild_count, last_verified
            FROM datasets
            WHERE dataset_id = ?
        """, (dataset_id,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        # Load parents
        cursor.execute("""
            SELECT parent_id, relationship, timestamp
            FROM lineage_links
            WHERE child_id = ?
        """, (dataset_id,))
        
        parents = []
        for parent_row in cursor.fetchall():
            parent_dataset = self.get_dataset(parent_row[0])
            if parent_dataset:
                parents.append(LineageLink(
                    dataset_id=parent_row[0],
                    fingerprint=parent_dataset.fingerprint,
                    relationship=LineageRelationship(parent_row[1]),
                    timestamp=parent_row[2]
                ))
        
        # Load children
        cursor.execute("""
            SELECT child_id, relationship, timestamp
            FROM lineage_links
            WHERE parent_id = ?
        """, (dataset_id,))
        
        children = []
        for child_row in cursor.fetchall():
            child_dataset = self.get_dataset(child_row[0])
            if child_dataset:
                children.append(LineageLink(
                    dataset_id=child_row[0],
                    fingerprint=child_dataset.fingerprint,
                    relationship=LineageRelationship(child_row[1]),
                    timestamp=child_row[2]
                ))
        
        # Load consumers
        cursor.execute("""
            SELECT consumer_type, project_id, timestamp, metadata
            FROM consumers
            WHERE dataset_id = ?
        """, (dataset_id,))
        
        consumers = []
        for consumer_row in cursor.fetchall():
            consumers.append(ConsumerRecord(
                type=TargetEngine(consumer_row[0]),
                project_id=consumer_row[1],
                timestamp=consumer_row[2],
                metadata=json.loads(consumer_row[3]) if consumer_row[3] else {}
            ))
        
        return LineageRecord(
            dataset_id=row[0],
            version=row[1],
            fingerprint=row[2],
            build_timestamp=row[3],
            spec_snapshot=json.loads(row[4]),
            parents=parents,
            children=children,
            consumers=consumers,
            rebuild_count=row[5],
            last_verified=row[6]
        )
    
    def add_lineage_link(
        self,
        parent_id: str,
        child_id: str,
        relationship: LineageRelationship
    ):
        """Add parent → child relationship"""
        cursor = self.conn.cursor()
        
        # Check for cycles
        if self._would_create_cycle(parent_id, child_id):
            raise LineageCycleError(
                f"Adding {parent_id} → {child_id} would create a cycle"
            )
        
        try:
            cursor.execute("""
                INSERT INTO lineage_links (parent_id, child_id, relationship, timestamp)
                VALUES (?, ?, ?, ?)
            """, (
                parent_id,
                child_id,
                relationship.value,
                datetime.now().isoformat()
            ))
            
            self.conn.commit()
            
        except sqlite3.IntegrityError:
            # Link already exists
            pass
    
    def add_consumer(
        self,
        dataset_id: str,
        consumer_type: TargetEngine,
        project_id: str,
        metadata: Dict[str, Any] = None
    ):
        """Record dataset consumption"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO consumers (dataset_id, consumer_type, project_id, timestamp, metadata)
            VALUES (?, ?, ?, ?, ?)
        """, (
            dataset_id,
            consumer_type.value,
            project_id,
            datetime.now().isoformat(),
            json.dumps(metadata or {})
        ))
        
        self.conn.commit()
    
    def increment_rebuild_count(self, dataset_id: str):
        """Increment rebuild counter"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            UPDATE datasets
            SET rebuild_count = rebuild_count + 1,
                last_verified = ?
            WHERE dataset_id = ?
        """, (datetime.now().isoformat(), dataset_id))
        
        self.conn.commit()
    
    def get_all_versions(self, dataset_name: str) -> List[str]:
        """Get all versions of a dataset"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT version
            FROM datasets
            WHERE dataset_name = ?
            ORDER BY version
        """, (dataset_name,))
        
        return [row[0] for row in cursor.fetchall()]
    
    def get_latest_version(self, dataset_name: str) -> Optional[str]:
        """Get latest version of a dataset"""
        versions = self.get_all_versions(dataset_name)
        if not versions:
            return None
        
        # Sort semantically
        versions.sort(key=lambda v: SemanticVersioner.parse_version(v))
        return versions[-1]
    
    def _would_create_cycle(self, parent_id: str, child_id: str) -> bool:
        """Check if adding link would create a cycle"""
        # DFS to check if child_id can reach parent_id
        visited = set()
        stack = [child_id]
        
        while stack:
            current = stack.pop()
            if current == parent_id:
                return True
            
            if current in visited:
                continue
            
            visited.add(current)
            
            # Get children of current
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT child_id
                FROM lineage_links
                WHERE parent_id = ?
            """, (current,))
            
            for row in cursor.fetchall():
                stack.append(row[0])
        
        return False
    
    def get_lineage_graph(self, dataset_id: str, depth: int = 3) -> Dict[str, Any]:
        """
        Get lineage graph around dataset.
        
        Args:
            dataset_id: Center dataset
            depth: How many levels up/down to traverse
        
        Returns:
            Graph structure with nodes and edges
        """
        nodes = {}
        edges = []
        
        def traverse(did: str, current_depth: int, direction: str):
            if current_depth > depth or did in nodes:
                return
            
            record = self.get_dataset(did)
            if not record:
                return
            
            nodes[did] = {
                "version": record.version,
                "fingerprint": record.fingerprint,
                "build_timestamp": record.build_timestamp
            }
            
            if direction in ["up", "both"]:
                for parent in record.parents:
                    edges.append({
                        "from": parent.dataset_id,
                        "to": did,
                        "relationship": parent.relationship.value
                    })
                    traverse(parent.dataset_id, current_depth + 1, "up")
            
            if direction in ["down", "both"]:
                for child in record.children:
                    edges.append({
                        "from": did,
                        "to": child.dataset_id,
                        "relationship": child.relationship.value
                    })
                    traverse(child.dataset_id, current_depth + 1, "down")
        
        traverse(dataset_id, 0, "both")
        
        return {
            "nodes": nodes,
            "edges": edges
        }
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


# ============================================================================
# MAIN VERSIONER
# ============================================================================

class DatasetVersioner:
    """
    Main dataset versioning coordinator.
    
    Handles:
    - Version ID generation
    - Fingerprint calculation
    - Lineage tracking
    - Rebuild support
    """
    
    def __init__(self, lineage_db_path: str = "./lineage.db"):
        self.db = LineageDatabase(lineage_db_path)
        self.versioner = SemanticVersioner()
    
    def create_version(
        self,
        spec: DatasetSpec,
        manifest: DatasetManifest,
        parent_datasets: List[str] = None
    ) -> LineageRecord:
        """
        Create new dataset version.
        
        Args:
            spec: Dataset specification
            manifest: Build manifest
            parent_datasets: Parent dataset IDs
        
        Returns:
            LineageRecord
        """
        dataset_id = f"{spec.dataset_name}_{spec.dataset_version}"
        
        # Create lineage record
        record = LineageRecord(
            dataset_id=dataset_id,
            version=spec.dataset_version,
            fingerprint=manifest.fingerprint,
            build_timestamp=manifest.build_timestamp,
            spec_snapshot=spec.to_dict()
        )
        
        # Add parent links
        if parent_datasets:
            for parent_id in parent_datasets:
                parent_record = self.db.get_dataset(parent_id)
                if parent_record:
                    record.add_parent(
                        dataset_id=parent_id,
                        fingerprint=parent_record.fingerprint,
                        relationship=LineageRelationship.DERIVED_FROM
                    )
        
        # Store in database
        stored = self.db.store_dataset(record)
        
        if not stored:
            raise VersionConflictError(f"Dataset {dataset_id} already exists")
        
        # Add lineage links
        if parent_datasets:
            for parent_id in parent_datasets:
                self.db.add_lineage_link(
                    parent_id=parent_id,
                    child_id=dataset_id,
                    relationship=LineageRelationship.DERIVED_FROM
                )
        
        return record
    
    def get_version(self, dataset_id: str) -> Optional[LineageRecord]:
        """Retrieve dataset version"""
        return self.db.get_dataset(dataset_id)
    
    def suggest_next_version(
        self,
        dataset_name: str,
        change: VersionChange
    ) -> str:
        """
        Suggest next version number.
        
        Args:
            dataset_name: Dataset name
            change: What changed
        
        Returns:
            Suggested version (e.g., "v1.2.0")
        """
        latest = self.db.get_latest_version(dataset_name)
        
        if latest is None:
            # First version
            return "v1.0.0"
        
        return self.versioner.suggest_next_version(latest, change)
    
    def get_rebuild_spec(self, dataset_id: str) -> Optional[DatasetSpec]:
        """
        Get spec for rebuilding specific version.
        
        Args:
            dataset_id: Dataset to rebuild
        
        Returns:
            DatasetSpec or None
        """
        record = self.db.get_dataset(dataset_id)
        if not record:
            return None
        
        return DatasetSpec.from_dict(record.spec_snapshot)
    
    def record_rebuild(self, dataset_id: str):
        """Record that dataset was rebuilt"""
        self.db.increment_rebuild_count(dataset_id)
    
    def record_consumer(
        self,
        dataset_id: str,
        consumer_type: TargetEngine,
        project_id: str,
        metadata: Dict[str, Any] = None
    ):
        """Record dataset consumption"""
        self.db.add_consumer(dataset_id, consumer_type, project_id, metadata)
    
    def get_lineage_graph(self, dataset_id: str) -> Dict[str, Any]:
        """Get lineage graph"""
        return self.db.get_lineage_graph(dataset_id)
    
    def close(self):
        """Close database"""
        self.db.close()


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    "VersionConflictError",
    "DatasetNotFoundError",
    "LineageCycleError",
    "VersionChange",
    "SemanticVersioner",
    "LineageDatabase",
    "DatasetVersioner",
]

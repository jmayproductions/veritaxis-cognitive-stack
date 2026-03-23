"""
DeterministicDatasetCICDMode - Dataset Versioning & Lineage Tracker
====================================================================

This module manages dataset versions and tracks lineage across the
dataset ecosystem. Think Git for datasets.
"""

import sqlite3
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import uuid


class DatasetStatus(Enum):
    """Dataset version status"""
    BUILDING = "building"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"
    FAILED = "failed"


class RelationshipType(Enum):
    """Parent-child relationship types"""
    DERIVED = "derived"
    MERGED = "merged"
    SPLIT = "split"
    AUGMENTED = "augmented"
    TRANSFORMED = "transformed"


@dataclass
class DatasetVersion:
    """Represents a single dataset version"""
    dataset_id: str
    version: str
    name: str
    created_at: str
    status: DatasetStatus
    manifest_hash: str
    spec_hash: str
    artifact_url: Optional[str] = None
    size_bytes: int = 0
    frame_count: int = 0
    
    def to_dict(self) -> Dict:
        return {
            "dataset_id": self.dataset_id,
            "version": self.version,
            "name": self.name,
            "created_at": self.created_at,
            "status": self.status.value,
            "manifest_hash": self.manifest_hash,
            "spec_hash": self.spec_hash,
            "artifact_url": self.artifact_url,
            "size_bytes": self.size_bytes,
            "frame_count": self.frame_count
        }


class LineageTracker:
    """
    Tracks dataset lineage and versioning.
    
    Uses SQLite for persistence with graph structure:
    - datasets table: Version records
    - lineage table: Parent-child relationships
    - consumers table: Downstream consumers
    - rebuilds table: Rebuild verification history
    """
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        
        self._initialize_schema()
    
    def _initialize_schema(self):
        """Create database schema"""
        
        cursor = self.conn.cursor()
        
        # Datasets table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS datasets (
                dataset_id TEXT PRIMARY KEY,
                version TEXT NOT NULL,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                created_by TEXT,
                status TEXT NOT NULL,
                manifest_hash TEXT NOT NULL,
                spec_hash TEXT NOT NULL,
                artifact_url TEXT,
                size_bytes INTEGER DEFAULT 0,
                frame_count INTEGER DEFAULT 0,
                build_duration_seconds REAL,
                quality_score REAL,
                determinism_validated BOOLEAN,
                tags TEXT,  -- JSON array
                metadata TEXT  -- JSON object
            )
        """)
        
        # Lineage table (parent-child relationships)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lineage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_id TEXT NOT NULL,
                child_id TEXT NOT NULL,
                relationship TEXT NOT NULL,
                contribution_weight REAL DEFAULT 1.0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (parent_id) REFERENCES datasets(dataset_id),
                FOREIGN KEY (child_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Consumers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS consumers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT NOT NULL,
                consumer_type TEXT NOT NULL,
                consumer_id TEXT NOT NULL,
                consumer_version TEXT,
                consumed_at TEXT NOT NULL,
                metadata TEXT,  -- JSON object
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Rebuild history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rebuilds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id TEXT NOT NULL,
                rebuild_timestamp TEXT NOT NULL,
                hash_match BOOLEAN NOT NULL,
                reproducibility_hash TEXT,
                reason TEXT,
                duration_seconds REAL,
                environment_match BOOLEAN,
                differences TEXT,  -- JSON array
                FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_datasets_version ON datasets(version)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_datasets_name ON datasets(name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_datasets_status ON datasets(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_lineage_parent ON lineage(parent_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_lineage_child ON lineage(child_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_consumers_dataset ON consumers(dataset_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_rebuilds_dataset ON rebuilds(dataset_id)")
        
        self.conn.commit()
    
    def create_version(self, manifest: Dict, spec: Dict) -> str:
        """Create new dataset version record"""
        
        dataset_id = manifest["dataset_id"]
        version = manifest["version"]
        name = manifest["name"]
        
        # Compute hashes
        manifest_hash = self._hash_dict(manifest)
        spec_hash = self._hash_dict(spec)
        
        # Extract fields
        outputs = manifest.get("outputs", {})
        frame_count = outputs.get("total_frame_count", 0)
        size_bytes = outputs.get("total_size_bytes", 0)
        
        build_duration = manifest.get("build_duration_seconds", 0)
        
        determinism_report = manifest.get("determinism_report", {})
        determinism_validated = determinism_report.get("validated", False)
        
        quality_metrics = manifest.get("quality_metrics", {})
        quality_score = quality_metrics.get("quality_score", 0)
        
        tags = json.dumps(manifest.get("tags", []))
        metadata = json.dumps(manifest.get("metadata", {}))
        
        # Insert record
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO datasets (
                dataset_id, version, name, created_at, status,
                manifest_hash, spec_hash, size_bytes, frame_count,
                build_duration_seconds, quality_score, determinism_validated,
                tags, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dataset_id, version, name,
            datetime.utcnow().isoformat(),
            DatasetStatus.ACTIVE.value,
            manifest_hash, spec_hash,
            size_bytes, frame_count,
            build_duration, quality_score, determinism_validated,
            tags, metadata
        ))
        
        self.conn.commit()
        
        print(f"[LineageTracker] Created version: {dataset_id} ({version})")
        
        return dataset_id
    
    def add_lineage(self,
                   parent_id: str,
                   child_id: str,
                   relationship: RelationshipType,
                   contribution_weight: float = 1.0):
        """Add parent-child lineage relationship"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO lineage (parent_id, child_id, relationship, contribution_weight, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            parent_id, child_id,
            relationship.value,
            contribution_weight,
            datetime.utcnow().isoformat()
        ))
        
        self.conn.commit()
        
        print(f"[LineageTracker] Added lineage: {parent_id} -> {child_id} ({relationship.value})")
    
    def add_consumer(self,
                    dataset_id: str,
                    consumer_type: str,
                    consumer_id: str,
                    consumer_version: Optional[str] = None,
                    metadata: Optional[Dict] = None):
        """Record a consumer of this dataset"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO consumers (
                dataset_id, consumer_type, consumer_id, consumer_version,
                consumed_at, metadata
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            dataset_id, consumer_type, consumer_id, consumer_version,
            datetime.utcnow().isoformat(),
            json.dumps(metadata or {})
        ))
        
        self.conn.commit()
        
        print(f"[LineageTracker] Added consumer: {consumer_type}/{consumer_id} -> {dataset_id}")
    
    def record_rebuild(self,
                      dataset_id: str,
                      hash_match: bool,
                      reproducibility_hash: str,
                      reason: str,
                      duration_seconds: float,
                      environment_match: bool,
                      differences: Optional[List[str]] = None):
        """Record a rebuild attempt"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO rebuilds (
                dataset_id, rebuild_timestamp, hash_match,
                reproducibility_hash, reason, duration_seconds,
                environment_match, differences
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dataset_id,
            datetime.utcnow().isoformat(),
            hash_match,
            reproducibility_hash,
            reason,
            duration_seconds,
            environment_match,
            json.dumps(differences or [])
        ))
        
        self.conn.commit()
        
        status = "✓" if hash_match else "✗"
        print(f"[LineageTracker] Rebuild {status}: {dataset_id}")
    
    def get_version(self, dataset_id: str) -> Optional[DatasetVersion]:
        """Get dataset version by ID"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM datasets WHERE dataset_id = ?
        """, (dataset_id,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        return DatasetVersion(
            dataset_id=row["dataset_id"],
            version=row["version"],
            name=row["name"],
            created_at=row["created_at"],
            status=DatasetStatus(row["status"]),
            manifest_hash=row["manifest_hash"],
            spec_hash=row["spec_hash"],
            artifact_url=row["artifact_url"],
            size_bytes=row["size_bytes"],
            frame_count=row["frame_count"]
        )
    
    def get_ancestors(self, dataset_id: str) -> List[DatasetVersion]:
        """Get all ancestor datasets (walk lineage backwards)"""
        
        ancestors = []
        visited = set()
        queue = [dataset_id]
        
        while queue:
            current_id = queue.pop(0)
            
            if current_id in visited:
                continue
            visited.add(current_id)
            
            # Get parents
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT parent_id FROM lineage WHERE child_id = ?
            """, (current_id,))
            
            for row in cursor.fetchall():
                parent_id = row["parent_id"]
                parent_version = self.get_version(parent_id)
                
                if parent_version:
                    ancestors.append(parent_version)
                    queue.append(parent_id)
        
        return ancestors
    
    def get_descendants(self, dataset_id: str) -> List[DatasetVersion]:
        """Get all descendant datasets (walk lineage forwards)"""
        
        descendants = []
        visited = set()
        queue = [dataset_id]
        
        while queue:
            current_id = queue.pop(0)
            
            if current_id in visited:
                continue
            visited.add(current_id)
            
            # Get children
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT child_id FROM lineage WHERE parent_id = ?
            """, (current_id,))
            
            for row in cursor.fetchall():
                child_id = row["child_id"]
                child_version = self.get_version(child_id)
                
                if child_version:
                    descendants.append(child_version)
                    queue.append(child_id)
        
        return descendants
    
    def get_consumers(self, dataset_id: str) -> List[Dict]:
        """Get all consumers of a dataset"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM consumers WHERE dataset_id = ?
        """, (dataset_id,))
        
        consumers = []
        for row in cursor.fetchall():
            consumers.append({
                "consumer_type": row["consumer_type"],
                "consumer_id": row["consumer_id"],
                "consumer_version": row["consumer_version"],
                "consumed_at": row["consumed_at"],
                "metadata": json.loads(row["metadata"] or "{}")
            })
        
        return consumers
    
    def get_rebuild_history(self, dataset_id: str) -> List[Dict]:
        """Get rebuild history for a dataset"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM rebuilds WHERE dataset_id = ? ORDER BY rebuild_timestamp DESC
        """, (dataset_id,))
        
        rebuilds = []
        for row in cursor.fetchall():
            rebuilds.append({
                "rebuild_timestamp": row["rebuild_timestamp"],
                "hash_match": bool(row["hash_match"]),
                "reproducibility_hash": row["reproducibility_hash"],
                "reason": row["reason"],
                "duration_seconds": row["duration_seconds"],
                "environment_match": bool(row["environment_match"]),
                "differences": json.loads(row["differences"] or "[]")
            })
        
        return rebuilds
    
    def deprecate_version(self, dataset_id: str, replacement_id: Optional[str] = None):
        """Mark a dataset version as deprecated"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE datasets SET status = ? WHERE dataset_id = ?
        """, (DatasetStatus.DEPRECATED.value, dataset_id))
        
        self.conn.commit()
        
        print(f"[LineageTracker] Deprecated: {dataset_id}")
        
        if replacement_id:
            print(f"[LineageTracker] Replacement: {replacement_id}")
    
    def search_datasets(self,
                       name_pattern: Optional[str] = None,
                       status: Optional[DatasetStatus] = None,
                       tags: Optional[List[str]] = None,
                       limit: int = 100) -> List[DatasetVersion]:
        """Search for datasets by criteria"""
        
        query = "SELECT * FROM datasets WHERE 1=1"
        params = []
        
        if name_pattern:
            query += " AND name LIKE ?"
            params.append(f"%{name_pattern}%")
        
        if status:
            query += " AND status = ?"
            params.append(status.value)
        
        if tags:
            # Search in JSON tags field
            for tag in tags:
                query += " AND tags LIKE ?"
                params.append(f'%"{tag}"%')
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        
        results = []
        for row in cursor.fetchall():
            results.append(DatasetVersion(
                dataset_id=row["dataset_id"],
                version=row["version"],
                name=row["name"],
                created_at=row["created_at"],
                status=DatasetStatus(row["status"]),
                manifest_hash=row["manifest_hash"],
                spec_hash=row["spec_hash"],
                artifact_url=row["artifact_url"],
                size_bytes=row["size_bytes"],
                frame_count=row["frame_count"]
            ))
        
        return results
    
    def export_lineage_graph(self, dataset_id: str) -> Dict:
        """Export complete lineage graph for visualization"""
        
        # Get version
        version = self.get_version(dataset_id)
        if not version:
            return {}
        
        # Get ancestors and descendants
        ancestors = self.get_ancestors(dataset_id)
        descendants = self.get_descendants(dataset_id)
        
        # Get consumers
        consumers = self.get_consumers(dataset_id)
        
        # Build graph structure
        graph = {
            "root": version.to_dict(),
            "ancestors": [v.to_dict() for v in ancestors],
            "descendants": [v.to_dict() for v in descendants],
            "consumers": consumers
        }
        
        return graph
    
    @staticmethod
    def _hash_dict(data: Dict) -> str:
        """Compute SHA-256 hash of dictionary"""
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode('utf-8')).hexdigest()
    
    def close(self):
        """Close database connection"""
        self.conn.close()


# Example usage
if __name__ == "__main__":
    # Initialize tracker
    tracker = LineageTracker(Path("dataset_registry.db"))
    
    # Create a dataset version
    manifest = {
        "dataset_id": str(uuid.uuid4()),
        "version": "v1.0.0-20260104T153022Z",
        "name": "combat_training_dataset",
        "outputs": {
            "total_frame_count": 300,
            "total_size_bytes": 2_500_000_000
        },
        "determinism_report": {
            "validated": True
        },
        "tags": ["combat", "training", "ml"]
    }
    
    spec = {
        "name": "combat_training_dataset",
        "version": "v1.0.0"
    }
    
    dataset_id = tracker.create_version(manifest, spec)
    
    # Add a consumer
    tracker.add_consumer(
        dataset_id=dataset_id,
        consumer_type="ml_model",
        consumer_id="combat_classifier_v2.3",
        consumer_version="2.3.0",
        metadata={"accuracy": 0.95}
    )
    
    # Search datasets
    results = tracker.search_datasets(name_pattern="combat", limit=10)
    print(f"Found {len(results)} datasets")
    
    # Export lineage graph
    graph = tracker.export_lineage_graph(dataset_id)
    print(json.dumps(graph, indent=2))
    
    tracker.close()

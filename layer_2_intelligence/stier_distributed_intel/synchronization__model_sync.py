# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Model Sync
# ═══════════════════════════════════════════════════════════════════════════════

"""
Model synchronization.

Synchronizes model state and weights across nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class ModelSyncType(Enum):
    """Model sync types."""
    FULL = "full"
    GRADIENT = "gradient"
    WEIGHT_DELTA = "weight_delta"
    CHECKPOINT = "checkpoint"


class ModelSyncState(Enum):
    """Model sync states."""
    IDLE = "idle"
    SYNCING = "syncing"
    MERGING = "merging"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class ModelCheckpoint:
    """Model checkpoint."""
    id: str
    model_id: str
    version: int
    size_bytes: int
    hash: str
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ModelSyncJob:
    """Model sync job."""
    id: str
    model_id: str
    sync_type: ModelSyncType
    source: str
    targets: List[str]
    state: ModelSyncState = ModelSyncState.IDLE
    progress: float = 0.0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class ModelSync:
    """
    Model synchronization engine.
    
    Synchronizes model state across nodes.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._checkpoints: Dict[str, ModelCheckpoint] = {}
        self._jobs: Dict[str, ModelSyncJob] = {}
        
        # Model versions
        self._model_versions: Dict[str, int] = {}
        
        # Peer tracking
        self._peers: Set[str] = set()
        self._peer_model_versions: Dict[str, Dict[str, int]] = {}
        
        # Statistics
        self._stats = {
            "syncs_initiated": 0,
            "syncs_completed": 0,
            "bytes_transferred": 0,
        }
    
    def create_checkpoint(
        self,
        model_id: str,
        size_bytes: int,
        hash_value: str,
    ) -> ModelCheckpoint:
        """Create model checkpoint."""
        version = self._model_versions.get(model_id, 0) + 1
        self._model_versions[model_id] = version
        
        checkpoint_id = f"ckpt-{model_id}-v{version}"
        
        checkpoint = ModelCheckpoint(
            id=checkpoint_id,
            model_id=model_id,
            version=version,
            size_bytes=size_bytes,
            hash=hash_value,
        )
        
        self._checkpoints[checkpoint_id] = checkpoint
        
        return checkpoint
    
    def initiate_sync(
        self,
        model_id: str,
        sync_type: ModelSyncType = ModelSyncType.CHECKPOINT,
        targets: Optional[List[str]] = None,
    ) -> ModelSyncJob:
        """Initiate model sync."""
        targets = targets or list(self._peers)
        
        job = ModelSyncJob(
            id=f"msync-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            model_id=model_id,
            sync_type=sync_type,
            source=self._node_id,
            targets=targets,
            state=ModelSyncState.SYNCING,
            started_at=datetime.now(),
        )
        
        self._jobs[job.id] = job
        self._stats["syncs_initiated"] += 1
        
        return job
    
    def update_progress(
        self,
        job_id: str,
        progress: float,
        bytes_transferred: int = 0,
    ) -> Dict[str, Any]:
        """Update sync progress."""
        if job_id not in self._jobs:
            return {"updated": False, "reason": "not_found"}
        
        job = self._jobs[job_id]
        job.progress = min(1.0, max(0.0, progress))
        
        self._stats["bytes_transferred"] += bytes_transferred
        
        return {"updated": True, "progress": job.progress}
    
    def complete_sync(
        self,
        job_id: str,
    ) -> Dict[str, Any]:
        """Complete sync job."""
        if job_id not in self._jobs:
            return {"completed": False, "reason": "not_found"}
        
        job = self._jobs[job_id]
        job.state = ModelSyncState.COMPLETE
        job.progress = 1.0
        job.completed_at = datetime.now()
        
        self._stats["syncs_completed"] += 1
        
        return {"completed": True, "job_id": job_id}
    
    def fail_sync(
        self,
        job_id: str,
        reason: str = "unknown",
    ) -> Dict[str, Any]:
        """Mark sync as failed."""
        if job_id not in self._jobs:
            return {"failed": False, "reason": "not_found"}
        
        job = self._jobs[job_id]
        job.state = ModelSyncState.FAILED
        job.completed_at = datetime.now()
        
        return {"failed": True, "job_id": job_id, "reason": reason}
    
    def receive_checkpoint(
        self,
        checkpoint_data: Dict[str, Any],
        source: str,
    ) -> Dict[str, Any]:
        """Receive checkpoint from peer."""
        model_id = checkpoint_data["model_id"]
        version = checkpoint_data["version"]
        
        local_version = self._model_versions.get(model_id, 0)
        
        if version <= local_version:
            return {"accepted": False, "reason": "local_newer_or_equal"}
        
        # Accept checkpoint
        checkpoint = ModelCheckpoint(
            id=checkpoint_data["id"],
            model_id=model_id,
            version=version,
            size_bytes=checkpoint_data["size_bytes"],
            hash=checkpoint_data["hash"],
        )
        
        self._checkpoints[checkpoint.id] = checkpoint
        self._model_versions[model_id] = version
        
        return {"accepted": True, "checkpoint_id": checkpoint.id}
    
    def add_peer(
        self,
        peer_id: str,
    ) -> Dict[str, Any]:
        """Add sync peer."""
        self._peers.add(peer_id)
        self._peer_model_versions[peer_id] = {}
        return {"added": True, "peer_id": peer_id}
    
    def update_peer_version(
        self,
        peer_id: str,
        model_id: str,
        version: int,
    ) -> Dict[str, Any]:
        """Update peer model version."""
        if peer_id not in self._peer_model_versions:
            self._peer_model_versions[peer_id] = {}
        
        self._peer_model_versions[peer_id][model_id] = version
        return {"updated": True}
    
    def get_peers_needing_sync(
        self,
        model_id: str,
    ) -> List[str]:
        """Get peers that need sync for model."""
        local_version = self._model_versions.get(model_id, 0)
        
        needs_sync = []
        for peer_id, versions in self._peer_model_versions.items():
            peer_version = versions.get(model_id, 0)
            if peer_version < local_version:
                needs_sync.append(peer_id)
        
        return needs_sync
    
    def get_checkpoint(
        self,
        checkpoint_id: str,
    ) -> Optional[ModelCheckpoint]:
        """Get checkpoint."""
        return self._checkpoints.get(checkpoint_id)
    
    def get_latest_checkpoint(
        self,
        model_id: str,
    ) -> Optional[ModelCheckpoint]:
        """Get latest checkpoint for model."""
        version = self._model_versions.get(model_id)
        if not version:
            return None
        
        checkpoint_id = f"ckpt-{model_id}-v{version}"
        return self._checkpoints.get(checkpoint_id)
    
    def get_job(
        self,
        job_id: str,
    ) -> Optional[ModelSyncJob]:
        """Get sync job."""
        return self._jobs.get(job_id)
    
    def list_active_jobs(self) -> List[ModelSyncJob]:
        """List active sync jobs."""
        return [
            j for j in self._jobs.values()
            if j.state in (ModelSyncState.SYNCING, ModelSyncState.MERGING)
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get sync statistics."""
        return {
            "node_id": self._node_id,
            "checkpoints": len(self._checkpoints),
            "models": len(self._model_versions),
            "peers": len(self._peers),
            **self._stats,
        }

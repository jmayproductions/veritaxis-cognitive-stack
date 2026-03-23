# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Cognition Checkpoint
# ═══════════════════════════════════════════════════════════════════════════════
# Checkpoints for replayable cognition.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Set

from ...core import BaseModule, Result, Ok, Err, CoreException


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class CognitionCheckpoint:
    """
    A checkpoint of cognitive state for replay.
    
    Contains:
    - Reasoning state
    - Memory state
    - Context state
    - Decision history
    """
    id: str
    created_at: datetime
    run_id: Optional[str] = None
    step_number: int = 0
    
    # Cognitive state
    reasoning_state: Dict[str, Any] = field(default_factory=dict)
    memory_snapshot: Dict[str, Any] = field(default_factory=dict)
    context_snapshot: Dict[str, Any] = field(default_factory=dict)
    
    # Decision history
    decisions: List[Dict[str, Any]] = field(default_factory=list)
    observations: List[Dict[str, Any]] = field(default_factory=list)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    checksum: Optional[str] = None
    
    @classmethod
    def create(
        cls,
        run_id: Optional[str] = None,
        step_number: int = 0,
        **kwargs,
    ) -> 'CognitionCheckpoint':
        """Create a new checkpoint."""
        return cls(
            id=f"chkpt-{uuid.uuid4().hex[:16]}",
            created_at=datetime.utcnow(),
            run_id=run_id,
            step_number=step_number,
            **kwargs,
        )
    
    def add_decision(
        self,
        decision: str,
        reasoning: str,
        confidence: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add a decision to the checkpoint."""
        self.decisions.append({
            "decision": decision,
            "reasoning": reasoning,
            "confidence": confidence,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        })
    
    def add_observation(
        self,
        observation: str,
        source: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add an observation to the checkpoint."""
        self.observations.append({
            "observation": observation,
            "source": source,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "run_id": self.run_id,
            "step_number": self.step_number,
            "reasoning_state": self.reasoning_state,
            "memory_snapshot": self.memory_snapshot,
            "context_snapshot": self.context_snapshot,
            "decisions": self.decisions,
            "observations": self.observations,
            "metadata": self.metadata,
            "checksum": self.checksum,
        }
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'CognitionCheckpoint':
        """Create from dictionary."""
        return cls(
            id=d["id"],
            created_at=datetime.fromisoformat(d["created_at"]),
            run_id=d.get("run_id"),
            step_number=d.get("step_number", 0),
            reasoning_state=d.get("reasoning_state", {}),
            memory_snapshot=d.get("memory_snapshot", {}),
            context_snapshot=d.get("context_snapshot", {}),
            decisions=d.get("decisions", []),
            observations=d.get("observations", []),
            metadata=d.get("metadata", {}),
            checksum=d.get("checksum"),
        )


# ═══════════════════════════════════════════════════════════════════════════════
# CHECKPOINT MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class CheckpointManager(BaseModule):
    """
    Manages cognition checkpoints.
    
    Features:
    - Automatic checkpointing
    - Checkpoint chains
    - Rollback support
    - Diff computation
    
    Example:
        manager = CheckpointManager(base_path=Path("checkpoints"))
        
        async with manager.lifecycle():
            # Create checkpoint
            checkpoint = manager.create_checkpoint(run_id="run-123")
            checkpoint.reasoning_state = {"step": "planning"}
            checkpoint.add_decision("Use tool A", "Best for the task")
            
            # Save
            await manager.save(checkpoint)
            
            # Later, rollback
            await manager.rollback_to(checkpoint.id)
    """
    
    MODULE_NAME: ClassVar[str] = "CheckpointManager"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"checkpoints", "cognition", "replay"}
    
    def __init__(
        self,
        base_path: Optional[Path] = None,
        max_checkpoints_per_run: int = 100,
        **kwargs,
    ):
        """
        Initialize the checkpoint manager.
        
        Args:
            base_path: Directory for checkpoint storage
            max_checkpoints_per_run: Maximum checkpoints per run
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._base_path = base_path or Path("checkpoints")
        self._max_checkpoints = max_checkpoints_per_run
        
        # In-memory index
        self._checkpoints: Dict[str, CognitionCheckpoint] = {}
        self._run_checkpoints: Dict[str, List[str]] = {}  # run_id -> checkpoint_ids
    
    async def _on_initialize(self) -> None:
        """Initialize storage."""
        self._base_path.mkdir(parents=True, exist_ok=True)
    
    def create_checkpoint(
        self,
        run_id: Optional[str] = None,
        step_number: int = 0,
    ) -> CognitionCheckpoint:
        """
        Create a new checkpoint.
        
        Args:
            run_id: Associated run ID
            step_number: Step number in the run
            
        Returns:
            New checkpoint
        """
        # Auto-increment step number
        if run_id and run_id in self._run_checkpoints:
            existing = self._run_checkpoints[run_id]
            if existing:
                last_id = existing[-1]
                last_checkpoint = self._checkpoints.get(last_id)
                if last_checkpoint:
                    step_number = last_checkpoint.step_number + 1
        
        checkpoint = CognitionCheckpoint.create(
            run_id=run_id,
            step_number=step_number,
        )
        
        return checkpoint
    
    async def save(self, checkpoint: CognitionCheckpoint) -> Result[bool, Exception]:
        """
        Save a checkpoint.
        
        Args:
            checkpoint: Checkpoint to save
            
        Returns:
            Result indicating success
        """
        try:
            # Store in memory
            self._checkpoints[checkpoint.id] = checkpoint
            
            # Track by run
            if checkpoint.run_id:
                if checkpoint.run_id not in self._run_checkpoints:
                    self._run_checkpoints[checkpoint.run_id] = []
                self._run_checkpoints[checkpoint.run_id].append(checkpoint.id)
                
                # Enforce max checkpoints
                run_checkpoints = self._run_checkpoints[checkpoint.run_id]
                while len(run_checkpoints) > self._max_checkpoints:
                    old_id = run_checkpoints.pop(0)
                    self._checkpoints.pop(old_id, None)
                    # Delete from disk
                    await self._delete_file(old_id)
            
            # Save to disk
            path = self._base_path / f"{checkpoint.id}.json"
            with open(path, 'w') as f:
                json.dump(checkpoint.to_dict(), f, indent=2)
            
            return Ok(True)
            
        except Exception as e:
            return Err(e)
    
    async def load(self, checkpoint_id: str) -> Result[CognitionCheckpoint, Exception]:
        """
        Load a checkpoint.
        
        Args:
            checkpoint_id: Checkpoint ID
            
        Returns:
            Result containing checkpoint
        """
        # Check memory first
        if checkpoint_id in self._checkpoints:
            return Ok(self._checkpoints[checkpoint_id])
        
        # Load from disk
        try:
            path = self._base_path / f"{checkpoint_id}.json"
            if not path.exists():
                return Err(FileNotFoundError(f"Checkpoint not found: {checkpoint_id}"))
            
            with open(path) as f:
                d = json.load(f)
            
            checkpoint = CognitionCheckpoint.from_dict(d)
            self._checkpoints[checkpoint_id] = checkpoint
            
            return Ok(checkpoint)
            
        except Exception as e:
            return Err(e)
    
    async def _delete_file(self, checkpoint_id: str) -> None:
        """Delete checkpoint file."""
        path = self._base_path / f"{checkpoint_id}.json"
        if path.exists():
            path.unlink()
    
    async def get_run_checkpoints(
        self,
        run_id: str,
    ) -> List[CognitionCheckpoint]:
        """
        Get all checkpoints for a run.
        
        Args:
            run_id: Run ID
            
        Returns:
            List of checkpoints in order
        """
        checkpoint_ids = self._run_checkpoints.get(run_id, [])
        checkpoints = []
        
        for cid in checkpoint_ids:
            result = await self.load(cid)
            if result.is_ok():
                checkpoints.append(result.value)
        
        return sorted(checkpoints, key=lambda c: c.step_number)
    
    async def get_latest(self, run_id: str) -> Optional[CognitionCheckpoint]:
        """Get the latest checkpoint for a run."""
        checkpoints = await self.get_run_checkpoints(run_id)
        return checkpoints[-1] if checkpoints else None
    
    async def rollback_to(
        self,
        checkpoint_id: str,
    ) -> Result[CognitionCheckpoint, Exception]:
        """
        Rollback to a checkpoint.
        
        This returns the checkpoint and deletes all subsequent checkpoints.
        
        Args:
            checkpoint_id: Checkpoint to rollback to
            
        Returns:
            Result containing the target checkpoint
        """
        result = await self.load(checkpoint_id)
        if result.is_err():
            return result
        
        checkpoint = result.value
        
        # Delete subsequent checkpoints
        if checkpoint.run_id and checkpoint.run_id in self._run_checkpoints:
            run_checkpoints = self._run_checkpoints[checkpoint.run_id]
            
            try:
                idx = run_checkpoints.index(checkpoint_id)
                to_delete = run_checkpoints[idx + 1:]
                self._run_checkpoints[checkpoint.run_id] = run_checkpoints[:idx + 1]
                
                for cid in to_delete:
                    self._checkpoints.pop(cid, None)
                    await self._delete_file(cid)
                    
            except ValueError:
                pass
        
        return Ok(checkpoint)
    
    def compute_diff(
        self,
        checkpoint1: CognitionCheckpoint,
        checkpoint2: CognitionCheckpoint,
    ) -> Dict[str, Any]:
        """
        Compute difference between two checkpoints.
        
        Args:
            checkpoint1: First checkpoint
            checkpoint2: Second checkpoint
            
        Returns:
            Dictionary of differences
        """
        diff = {
            "step_diff": checkpoint2.step_number - checkpoint1.step_number,
            "new_decisions": checkpoint2.decisions[len(checkpoint1.decisions):],
            "new_observations": checkpoint2.observations[len(checkpoint1.observations):],
            "reasoning_changes": {},
            "memory_changes": {},
            "context_changes": {},
        }
        
        # Compare reasoning state
        for key, value in checkpoint2.reasoning_state.items():
            if key not in checkpoint1.reasoning_state:
                diff["reasoning_changes"][key] = {"added": value}
            elif checkpoint1.reasoning_state[key] != value:
                diff["reasoning_changes"][key] = {
                    "old": checkpoint1.reasoning_state[key],
                    "new": value,
                }
        
        # Similar for memory and context
        for key, value in checkpoint2.memory_snapshot.items():
            if key not in checkpoint1.memory_snapshot:
                diff["memory_changes"][key] = {"added": value}
            elif checkpoint1.memory_snapshot[key] != value:
                diff["memory_changes"][key] = {
                    "old": checkpoint1.memory_snapshot[key],
                    "new": value,
                }
        
        return diff

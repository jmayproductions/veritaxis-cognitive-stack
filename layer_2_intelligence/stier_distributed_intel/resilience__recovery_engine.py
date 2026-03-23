# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Recovery Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Recovery engine.

Manages recovery from failures.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class RecoveryType(Enum):
    """Recovery types."""
    STATE_RESTORE = "state_restore"
    DATA_REPLAY = "data_replay"
    CHECKPOINT_RESTORE = "checkpoint_restore"
    FULL_REBUILD = "full_rebuild"


class RecoveryState(Enum):
    """Recovery states."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    VERIFYING = "verifying"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class RecoveryPlan:
    """Recovery plan."""
    id: str
    node_id: str
    recovery_type: RecoveryType
    steps: List[str]
    checkpoint_id: Optional[str] = None


@dataclass
class RecoveryJob:
    """Recovery job."""
    id: str
    plan: RecoveryPlan
    state: RecoveryState
    current_step: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


class RecoveryEngine:
    """
    Recovery engine.
    
    Manages failure recovery.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._plans: Dict[str, RecoveryPlan] = {}
        self._jobs: Dict[str, RecoveryJob] = {}
        
        # Checkpoints
        self._checkpoints: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "recoveries_started": 0,
            "recoveries_completed": 0,
            "recoveries_failed": 0,
        }
    
    def create_checkpoint(
        self,
        checkpoint_id: str,
        state: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Create recovery checkpoint."""
        self._checkpoints[checkpoint_id] = {
            "state": state,
            "created_at": datetime.now().isoformat(),
        }
        return {"created": True, "checkpoint_id": checkpoint_id}
    
    def create_plan(
        self,
        node_id: str,
        recovery_type: RecoveryType,
        checkpoint_id: Optional[str] = None,
    ) -> RecoveryPlan:
        """Create recovery plan."""
        # Generate steps based on type
        if recovery_type == RecoveryType.STATE_RESTORE:
            steps = [
                "stop_node",
                "load_checkpoint",
                "restore_state",
                "verify_state",
                "start_node",
            ]
        elif recovery_type == RecoveryType.DATA_REPLAY:
            steps = [
                "stop_node",
                "load_checkpoint",
                "replay_log",
                "verify_data",
                "start_node",
            ]
        elif recovery_type == RecoveryType.CHECKPOINT_RESTORE:
            steps = [
                "stop_node",
                "restore_checkpoint",
                "verify_checkpoint",
                "start_node",
            ]
        else:
            steps = [
                "stop_node",
                "clear_state",
                "rebuild_state",
                "sync_data",
                "verify_consistency",
                "start_node",
            ]
        
        plan = RecoveryPlan(
            id=f"plan-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            node_id=node_id,
            recovery_type=recovery_type,
            steps=steps,
            checkpoint_id=checkpoint_id,
        )
        
        self._plans[plan.id] = plan
        
        return plan
    
    def start_recovery(
        self,
        plan_id: str,
    ) -> RecoveryJob:
        """Start recovery job."""
        plan = self._plans.get(plan_id)
        
        if not plan:
            # Create minimal job for error
            return RecoveryJob(
                id=f"job-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                plan=RecoveryPlan("", "", RecoveryType.STATE_RESTORE, []),
                state=RecoveryState.FAILED,
                error="plan_not_found",
            )
        
        job = RecoveryJob(
            id=f"job-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            plan=plan,
            state=RecoveryState.IN_PROGRESS,
            started_at=datetime.now(),
        )
        
        self._jobs[job.id] = job
        self._stats["recoveries_started"] += 1
        
        return job
    
    def advance_step(
        self,
        job_id: str,
    ) -> Dict[str, Any]:
        """Advance to next recovery step."""
        if job_id not in self._jobs:
            return {"advanced": False, "reason": "not_found"}
        
        job = self._jobs[job_id]
        
        if job.current_step >= len(job.plan.steps) - 1:
            return {"advanced": False, "reason": "at_last_step"}
        
        job.current_step += 1
        current_step_name = job.plan.steps[job.current_step]
        
        return {
            "advanced": True,
            "step": job.current_step,
            "step_name": current_step_name,
        }
    
    def complete_recovery(
        self,
        job_id: str,
    ) -> Dict[str, Any]:
        """Complete recovery job."""
        if job_id not in self._jobs:
            return {"completed": False, "reason": "not_found"}
        
        job = self._jobs[job_id]
        job.state = RecoveryState.COMPLETE
        job.completed_at = datetime.now()
        
        self._stats["recoveries_completed"] += 1
        
        return {"completed": True, "job_id": job_id}
    
    def fail_recovery(
        self,
        job_id: str,
        error: str,
    ) -> Dict[str, Any]:
        """Mark recovery as failed."""
        if job_id not in self._jobs:
            return {"failed": False, "reason": "not_found"}
        
        job = self._jobs[job_id]
        job.state = RecoveryState.FAILED
        job.error = error
        job.completed_at = datetime.now()
        
        self._stats["recoveries_failed"] += 1
        
        return {"failed": True, "job_id": job_id, "error": error}
    
    def get_checkpoint(
        self,
        checkpoint_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Get checkpoint."""
        return self._checkpoints.get(checkpoint_id)
    
    def get_plan(
        self,
        plan_id: str,
    ) -> Optional[RecoveryPlan]:
        """Get recovery plan."""
        return self._plans.get(plan_id)
    
    def get_job(
        self,
        job_id: str,
    ) -> Optional[RecoveryJob]:
        """Get recovery job."""
        return self._jobs.get(job_id)
    
    def get_active_jobs(self) -> List[RecoveryJob]:
        """Get active recovery jobs."""
        return [
            j for j in self._jobs.values()
            if j.state in (RecoveryState.PENDING, RecoveryState.IN_PROGRESS, RecoveryState.VERIFYING)
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get recovery statistics."""
        return {
            "node_id": self._node_id,
            "checkpoints": len(self._checkpoints),
            "plans": len(self._plans),
            "active_jobs": len(self.get_active_jobs()),
            **self._stats,
        }

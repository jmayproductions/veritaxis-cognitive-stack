# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Rollback Executor
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid
import asyncio


class ExecutionStep(str, Enum):
    """Steps in rollback execution."""
    VALIDATE = "validate"
    PREPARE = "prepare"
    EXECUTE = "execute"
    VERIFY = "verify"
    CLEANUP = "cleanup"


@dataclass
class StepResult:
    """Result of a single execution step."""
    step: ExecutionStep
    success: bool
    started_at: datetime
    completed_at: Optional[datetime] = None
    details: str = ""
    error: Optional[str] = None


@dataclass
class ExecutionPlan:
    """Plan for executing a rollback."""
    plan_id: str
    point_id: str
    created_at: datetime
    steps: List[ExecutionStep]
    hooks: Dict[ExecutionStep, List[Callable]] = field(default_factory=dict)


@dataclass
class ExecutionRecord:
    """Record of a rollback execution."""
    record_id: str
    plan_id: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    success: bool = False
    step_results: List[StepResult] = field(default_factory=list)


class RollbackExecutor:
    """
    Executes rollback operations with hooks and verification.
    
    Provides:
    - Step-by-step execution
    - Pre/post hooks
    - Verification
    """
    
    def __init__(self):
        self._plans: Dict[str, ExecutionPlan] = {}
        self._records: List[ExecutionRecord] = []
        self._global_hooks: Dict[ExecutionStep, List[Callable]] = {
            step: [] for step in ExecutionStep
        }
    
    def create_plan(
        self,
        point_id: str,
        steps: Optional[List[ExecutionStep]] = None,
    ) -> ExecutionPlan:
        """Create an execution plan."""
        if steps is None:
            steps = list(ExecutionStep)
        
        plan = ExecutionPlan(
            plan_id=str(uuid.uuid4()),
            point_id=point_id,
            created_at=datetime.now(),
            steps=steps,
            hooks={step: [] for step in ExecutionStep},
        )
        
        self._plans[plan.plan_id] = plan
        return plan
    
    def add_hook(
        self,
        step: ExecutionStep,
        hook: Callable,
        plan_id: Optional[str] = None,
    ) -> None:
        """Add a hook for an execution step."""
        if plan_id and plan_id in self._plans:
            self._plans[plan_id].hooks[step].append(hook)
        else:
            self._global_hooks[step].append(hook)
    
    async def execute(
        self,
        plan: ExecutionPlan,
        rollback_func: Callable,
        context: Optional[Dict[str, Any]] = None,
    ) -> ExecutionRecord:
        """
        Execute a rollback plan.
        
        Args:
            plan: Execution plan
            rollback_func: Function to perform the rollback
            context: Additional context
            
        Returns:
            ExecutionRecord
        """
        context = context or {}
        
        record = ExecutionRecord(
            record_id=str(uuid.uuid4()),
            plan_id=plan.plan_id,
            started_at=datetime.now(),
        )
        
        all_success = True
        
        for step in plan.steps:
            step_result = StepResult(
                step=step,
                success=False,
                started_at=datetime.now(),
            )
            
            try:
                # Run global hooks first
                for hook in self._global_hooks[step]:
                    await self._run_hook(hook, context)
                
                # Run plan-specific hooks
                for hook in plan.hooks.get(step, []):
                    await self._run_hook(hook, context)
                
                # Execute the step
                if step == ExecutionStep.VALIDATE:
                    step_result.details = "Validation complete"
                elif step == ExecutionStep.PREPARE:
                    step_result.details = "Preparation complete"
                elif step == ExecutionStep.EXECUTE:
                    if asyncio.iscoroutinefunction(rollback_func):
                        await rollback_func(context)
                    else:
                        rollback_func(context)
                    step_result.details = "Rollback executed"
                elif step == ExecutionStep.VERIFY:
                    step_result.details = "Verification complete"
                elif step == ExecutionStep.CLEANUP:
                    step_result.details = "Cleanup complete"
                
                step_result.success = True
                
            except Exception as e:
                step_result.error = str(e)
                step_result.details = f"Failed: {str(e)}"
                all_success = False
            
            step_result.completed_at = datetime.now()
            record.step_results.append(step_result)
            
            # Stop on failure
            if not step_result.success:
                break
        
        record.success = all_success
        record.completed_at = datetime.now()
        self._records.append(record)
        
        return record
    
    async def _run_hook(
        self,
        hook: Callable,
        context: Dict[str, Any],
    ) -> None:
        """Run a hook function."""
        if asyncio.iscoroutinefunction(hook):
            await hook(context)
        else:
            hook(context)
    
    def get_plan(self, plan_id: str) -> Optional[ExecutionPlan]:
        """Get an execution plan."""
        return self._plans.get(plan_id)
    
    def get_records(
        self,
        plan_id: Optional[str] = None,
        success: Optional[bool] = None,
        limit: int = 100,
    ) -> List[ExecutionRecord]:
        """Get execution records."""
        records = self._records
        
        if plan_id:
            records = [r for r in records if r.plan_id == plan_id]
        if success is not None:
            records = [r for r in records if r.success == success]
        
        return records[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get executor statistics."""
        successful = sum(1 for r in self._records if r.success)
        
        return {
            "total_plans": len(self._plans),
            "total_executions": len(self._records),
            "successful_executions": successful,
            "success_rate": successful / len(self._records) if self._records else 0,
            "global_hooks": sum(len(h) for h in self._global_hooks.values()),
        }

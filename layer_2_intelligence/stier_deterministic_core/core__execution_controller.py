# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Controller
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import asyncio
import uuid


class ExecutionPhase(str, Enum):
    """Phases of execution."""
    PENDING = "pending"
    INITIALIZING = "initializing"
    VALIDATING = "validating"
    EXECUTING = "executing"
    CAPTURING = "capturing"
    FINALIZING = "finalizing"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


@dataclass
class ExecutionStep:
    """Single step in execution pipeline."""
    step_id: str
    name: str
    phase: ExecutionPhase
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    input_hash: str = ""
    output_hash: str = ""
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionPlan:
    """Planned execution with steps."""
    plan_id: str
    steps: List[ExecutionStep] = field(default_factory=list)
    current_step: int = 0
    phase: ExecutionPhase = ExecutionPhase.PENDING
    created_at: datetime = field(default_factory=datetime.now)


class ExecutionController:
    """
    Controls execution flow with checkpoints and validation.
    
    Manages:
    - Execution phases
    - Step-by-step progression
    - Checkpoint creation
    - Rollback coordination
    """
    
    def __init__(self):
        self._plans: Dict[str, ExecutionPlan] = {}
        self._active_plan: Optional[str] = None
        self._hooks: Dict[str, List[Callable]] = {
            "pre_step": [],
            "post_step": [],
            "on_error": [],
            "on_complete": [],
        }
        self._checkpoints: Dict[str, Dict[str, Any]] = {}
    
    def create_plan(self, steps: List[str]) -> ExecutionPlan:
        """Create an execution plan with named steps."""
        plan_id = str(uuid.uuid4())
        
        execution_steps = [
            ExecutionStep(
                step_id=str(uuid.uuid4()),
                name=step_name,
                phase=ExecutionPhase.PENDING,
            )
            for step_name in steps
        ]
        
        plan = ExecutionPlan(
            plan_id=plan_id,
            steps=execution_steps,
        )
        
        self._plans[plan_id] = plan
        return plan
    
    async def execute_plan(
        self,
        plan: ExecutionPlan,
        step_handlers: Dict[str, Callable],
        context: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Execute a plan step by step.
        
        Args:
            plan: Execution plan to run
            step_handlers: Dict mapping step names to handler functions
            context: Shared context for all steps
            
        Returns:
            True if all steps completed successfully
        """
        self._active_plan = plan.plan_id
        plan.phase = ExecutionPhase.EXECUTING
        context = context or {}
        
        try:
            for i, step in enumerate(plan.steps):
                plan.current_step = i
                step.phase = ExecutionPhase.INITIALIZING
                step.started_at = datetime.now()
                
                # Create checkpoint before step
                checkpoint_id = f"{plan.plan_id}_{step.step_id}"
                self._checkpoints[checkpoint_id] = {
                    "step_index": i,
                    "context": context.copy(),
                    "timestamp": datetime.now(),
                }
                
                # Execute pre-step hooks
                for hook in self._hooks["pre_step"]:
                    await self._call_hook(hook, step, context)
                
                # Get handler for this step
                handler = step_handlers.get(step.name)
                if not handler:
                    raise ValueError(f"No handler for step: {step.name}")
                
                step.phase = ExecutionPhase.EXECUTING
                
                # Execute step
                try:
                    if asyncio.iscoroutinefunction(handler):
                        result = await handler(context)
                    else:
                        result = handler(context)
                    
                    # Update context with result
                    if isinstance(result, dict):
                        context.update(result)
                    
                    step.phase = ExecutionPhase.COMPLETED
                    step.completed_at = datetime.now()
                    
                    # Execute post-step hooks
                    for hook in self._hooks["post_step"]:
                        await self._call_hook(hook, step, context)
                    
                except Exception as e:
                    step.phase = ExecutionPhase.FAILED
                    step.error = str(e)
                    step.completed_at = datetime.now()
                    
                    # Execute error hooks
                    for hook in self._hooks["on_error"]:
                        await self._call_hook(hook, step, context, e)
                    
                    plan.phase = ExecutionPhase.FAILED
                    self._active_plan = None
                    return False
            
            plan.phase = ExecutionPhase.COMPLETED
            
            # Execute completion hooks
            for hook in self._hooks["on_complete"]:
                await self._call_hook(hook, plan, context)
            
            self._active_plan = None
            return True
            
        except Exception as e:
            plan.phase = ExecutionPhase.FAILED
            self._active_plan = None
            raise
    
    async def _call_hook(
        self,
        hook: Callable,
        *args,
        **kwargs,
    ) -> Any:
        """Call a hook function."""
        if asyncio.iscoroutinefunction(hook):
            return await hook(*args, **kwargs)
        return hook(*args, **kwargs)
    
    def add_hook(self, event: str, handler: Callable) -> None:
        """Add a hook for an execution event."""
        if event in self._hooks:
            self._hooks[event].append(handler)
    
    def remove_hook(self, event: str, handler: Callable) -> None:
        """Remove a hook."""
        if event in self._hooks and handler in self._hooks[event]:
            self._hooks[event].remove(handler)
    
    async def rollback_to_checkpoint(
        self,
        plan_id: str,
        step_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Rollback to a specific checkpoint."""
        checkpoint_id = f"{plan_id}_{step_id}"
        checkpoint = self._checkpoints.get(checkpoint_id)
        
        if not checkpoint:
            return None
        
        plan = self._plans.get(plan_id)
        if plan:
            plan.current_step = checkpoint["step_index"]
            plan.phase = ExecutionPhase.ROLLED_BACK
            
            # Mark subsequent steps as pending
            for step in plan.steps[checkpoint["step_index"]:]:
                step.phase = ExecutionPhase.PENDING
                step.started_at = None
                step.completed_at = None
                step.error = None
        
        return checkpoint["context"]
    
    def get_plan(self, plan_id: str) -> Optional[ExecutionPlan]:
        """Get an execution plan by ID."""
        return self._plans.get(plan_id)
    
    def get_active_plan(self) -> Optional[ExecutionPlan]:
        """Get the currently active plan."""
        if self._active_plan:
            return self._plans.get(self._active_plan)
        return None
    
    def get_checkpoints(self, plan_id: str) -> List[Dict[str, Any]]:
        """Get all checkpoints for a plan."""
        return [
            {"checkpoint_id": cid, **data}
            for cid, data in self._checkpoints.items()
            if cid.startswith(plan_id)
        ]
    
    def clear_checkpoints(self, plan_id: Optional[str] = None) -> int:
        """Clear checkpoints, optionally for a specific plan."""
        if plan_id:
            to_remove = [
                cid for cid in self._checkpoints
                if cid.startswith(plan_id)
            ]
            for cid in to_remove:
                del self._checkpoints[cid]
            return len(to_remove)
        else:
            count = len(self._checkpoints)
            self._checkpoints.clear()
            return count

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Recovery Planner
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class RecoveryPhase(str, Enum):
    """Phases of recovery."""
    DETECTION = "detection"
    ISOLATION = "isolation"
    CONTAINMENT = "containment"
    RECOVERY = "recovery"
    RESTORATION = "restoration"
    VERIFICATION = "verification"


class RecoveryPriority(str, Enum):
    """Recovery priority levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RecoveryStatus(str, Enum):
    """Recovery status."""
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    PHASE_COMPLETE = "phase_complete"
    COMPLETED = "completed"
    FAILED = "failed"
    ABORTED = "aborted"


@dataclass
class RecoveryStep:
    """A step in a recovery plan."""
    step_id: str
    phase: RecoveryPhase
    action: str
    target: str
    parameters: Dict[str, Any]
    status: RecoveryStatus = RecoveryStatus.PLANNED
    result: Optional[str] = None


@dataclass
class RecoveryPlan:
    """A complete recovery plan."""
    plan_id: str
    name: str
    priority: RecoveryPriority
    steps: List[RecoveryStep]
    current_phase: RecoveryPhase
    status: RecoveryStatus
    created: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class RecoveryPlanner:
    """
    Planner for recovery operations.
    
    Creates structured recovery plans with:
    - Multi-phase recovery
    - Priority-based execution
    - Progress tracking
    """
    
    def __init__(self):
        self._plans: Dict[str, RecoveryPlan] = {}
        self._templates: Dict[str, List[Dict[str, Any]]] = {}
        self._phase_handlers: Dict[RecoveryPhase, Callable] = {}
        self._init_templates()
    
    def _init_templates(self) -> None:
        """Initialize recovery plan templates."""
        self._templates["standard"] = [
            {"phase": RecoveryPhase.DETECTION, "action": "identify_failure"},
            {"phase": RecoveryPhase.ISOLATION, "action": "isolate_component"},
            {"phase": RecoveryPhase.CONTAINMENT, "action": "prevent_spread"},
            {"phase": RecoveryPhase.RECOVERY, "action": "restore_function"},
            {"phase": RecoveryPhase.RESTORATION, "action": "restore_state"},
            {"phase": RecoveryPhase.VERIFICATION, "action": "verify_recovery"},
        ]
        
        self._templates["quick"] = [
            {"phase": RecoveryPhase.DETECTION, "action": "quick_detect"},
            {"phase": RecoveryPhase.RECOVERY, "action": "restart_component"},
            {"phase": RecoveryPhase.VERIFICATION, "action": "verify_recovery"},
        ]
        
        self._templates["full"] = [
            {"phase": RecoveryPhase.DETECTION, "action": "full_diagnosis"},
            {"phase": RecoveryPhase.ISOLATION, "action": "isolate_and_quarantine"},
            {"phase": RecoveryPhase.CONTAINMENT, "action": "full_containment"},
            {"phase": RecoveryPhase.RECOVERY, "action": "staged_recovery"},
            {"phase": RecoveryPhase.RESTORATION, "action": "full_state_restore"},
            {"phase": RecoveryPhase.VERIFICATION, "action": "comprehensive_verify"},
        ]
    
    def create_plan(
        self,
        name: str,
        target: str,
        priority: RecoveryPriority = RecoveryPriority.MEDIUM,
        template: str = "standard",
        custom_steps: Optional[List[Dict[str, Any]]] = None,
    ) -> RecoveryPlan:
        """Create a recovery plan."""
        step_templates = custom_steps or self._templates.get(template, self._templates["standard"])
        
        steps = []
        for step_def in step_templates:
            step = RecoveryStep(
                step_id=str(uuid.uuid4()),
                phase=step_def["phase"],
                action=step_def["action"],
                target=target,
                parameters=step_def.get("parameters", {}),
            )
            steps.append(step)
        
        plan = RecoveryPlan(
            plan_id=str(uuid.uuid4()),
            name=name,
            priority=priority,
            steps=steps,
            current_phase=RecoveryPhase.DETECTION,
            status=RecoveryStatus.PLANNED,
        )
        
        self._plans[plan.plan_id] = plan
        return plan
    
    def register_phase_handler(
        self,
        phase: RecoveryPhase,
        handler: Callable[[RecoveryStep], bool],
    ) -> None:
        """Register a handler for a recovery phase."""
        self._phase_handlers[phase] = handler
    
    def execute_plan(
        self,
        plan_id: str,
    ) -> RecoveryPlan:
        """Execute a recovery plan."""
        if plan_id not in self._plans:
            raise ValueError(f"Unknown plan: {plan_id}")
        
        plan = self._plans[plan_id]
        plan.status = RecoveryStatus.IN_PROGRESS
        
        for step in plan.steps:
            plan.current_phase = step.phase
            
            success = self._execute_step(step)
            
            if success:
                step.status = RecoveryStatus.PHASE_COMPLETE
                step.result = "success"
            else:
                step.status = RecoveryStatus.FAILED
                step.result = "failed"
                plan.status = RecoveryStatus.FAILED
                return plan
        
        plan.status = RecoveryStatus.COMPLETED
        return plan
    
    def _execute_step(self, step: RecoveryStep) -> bool:
        """Execute a single recovery step."""
        step.status = RecoveryStatus.IN_PROGRESS
        
        if step.phase in self._phase_handlers:
            try:
                return self._phase_handlers[step.phase](step)
            except Exception:
                return False
        
        # Default execution (simulated success)
        return True
    
    def execute_phase(
        self,
        plan_id: str,
        phase: RecoveryPhase,
    ) -> bool:
        """Execute a specific phase of a plan."""
        if plan_id not in self._plans:
            return False
        
        plan = self._plans[plan_id]
        phase_steps = [s for s in plan.steps if s.phase == phase]
        
        all_success = True
        for step in phase_steps:
            if not self._execute_step(step):
                all_success = False
        
        plan.current_phase = phase
        return all_success
    
    def abort_plan(self, plan_id: str) -> bool:
        """Abort a recovery plan."""
        if plan_id not in self._plans:
            return False
        
        plan = self._plans[plan_id]
        plan.status = RecoveryStatus.ABORTED
        
        # Mark remaining steps as aborted
        for step in plan.steps:
            if step.status in [RecoveryStatus.PLANNED, RecoveryStatus.IN_PROGRESS]:
                step.status = RecoveryStatus.ABORTED
        
        return True
    
    def get_plan_progress(self, plan_id: str) -> Dict[str, Any]:
        """Get progress of a recovery plan."""
        if plan_id not in self._plans:
            return {"error": "Plan not found"}
        
        plan = self._plans[plan_id]
        
        completed_steps = sum(
            1 for s in plan.steps
            if s.status == RecoveryStatus.PHASE_COMPLETE
        )
        
        return {
            "plan_id": plan_id,
            "name": plan.name,
            "status": plan.status.value,
            "current_phase": plan.current_phase.value,
            "steps_completed": completed_steps,
            "steps_total": len(plan.steps),
            "progress": completed_steps / len(plan.steps) if plan.steps else 0.0,
        }
    
    def get_active_plans(self) -> List[RecoveryPlan]:
        """Get all active recovery plans."""
        return [
            p for p in self._plans.values()
            if p.status == RecoveryStatus.IN_PROGRESS
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get recovery planner statistics."""
        by_status = {}
        by_priority = {}
        
        for plan in self._plans.values():
            by_status[plan.status.value] = by_status.get(plan.status.value, 0) + 1
            by_priority[plan.priority.value] = by_priority.get(plan.priority.value, 0) + 1
        
        return {
            "total_plans": len(self._plans),
            "templates_available": list(self._templates.keys()),
            "handlers_registered": len(self._phase_handlers),
            "by_status": by_status,
            "by_priority": by_priority,
        }

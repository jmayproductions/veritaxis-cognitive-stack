# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Repair Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class RepairStrategy(str, Enum):
    """Repair strategies."""
    ROLLBACK = "rollback"          # Revert to previous state
    RESTART = "restart"            # Restart component
    RECONFIGURE = "reconfigure"    # Adjust configuration
    REPLACE = "replace"            # Replace component
    PATCH = "patch"                # Apply targeted fix
    WORKAROUND = "workaround"      # Apply workaround


class RepairStatus(str, Enum):
    """Repair operation status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


@dataclass
class RepairAction:
    """A repair action."""
    action_id: str
    strategy: RepairStrategy
    target: str
    parameters: Dict[str, Any]
    status: RepairStatus
    created: datetime = field(default_factory=datetime.now)


@dataclass
class RepairOutcome:
    """Outcome of a repair operation."""
    outcome_id: str
    action: RepairAction
    success: bool
    duration_seconds: float
    side_effects: List[str]
    verification_passed: bool
    timestamp: datetime = field(default_factory=datetime.now)


class RepairEngine:
    """
    Engine for self-repair operations.
    
    Implements:
    - Multiple repair strategies
    - Repair planning
    - Repair execution
    - Verification
    """
    
    def __init__(self):
        self._actions: List[RepairAction] = []
        self._outcomes: List[RepairOutcome] = []
        self._repair_handlers: Dict[RepairStrategy, Callable] = {}
        self._snapshots: Dict[str, Any] = {}
    
    def register_handler(
        self,
        strategy: RepairStrategy,
        handler: Callable[[str, Dict[str, Any]], bool],
    ) -> None:
        """Register a repair handler for a strategy."""
        self._repair_handlers[strategy] = handler
    
    def create_snapshot(
        self,
        component: str,
        state: Any,
    ) -> str:
        """Create a snapshot for rollback."""
        snapshot_id = f"{component}_{datetime.now().isoformat()}"
        self._snapshots[snapshot_id] = {
            "component": component,
            "state": state,
            "timestamp": datetime.now(),
        }
        return snapshot_id
    
    def plan_repair(
        self,
        target: str,
        fault_type: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> RepairAction:
        """Plan a repair action."""
        context = context or {}
        
        # Select strategy based on fault type
        strategy = self._select_strategy(fault_type, context)
        
        # Build parameters
        parameters = self._build_parameters(strategy, target, context)
        
        action = RepairAction(
            action_id=str(uuid.uuid4()),
            strategy=strategy,
            target=target,
            parameters=parameters,
            status=RepairStatus.PENDING,
        )
        
        self._actions.append(action)
        return action
    
    def _select_strategy(
        self,
        fault_type: str,
        context: Dict[str, Any],
    ) -> RepairStrategy:
        """Select appropriate repair strategy."""
        strategy_map = {
            "crash": RepairStrategy.RESTART,
            "hang": RepairStrategy.RESTART,
            "incorrect_output": RepairStrategy.RECONFIGURE,
            "performance": RepairStrategy.RECONFIGURE,
            "resource_leak": RepairStrategy.RESTART,
            "data_corruption": RepairStrategy.ROLLBACK,
        }
        
        # Check for preferred strategy in context
        if "preferred_strategy" in context:
            return RepairStrategy(context["preferred_strategy"])
        
        return strategy_map.get(fault_type, RepairStrategy.RESTART)
    
    def _build_parameters(
        self,
        strategy: RepairStrategy,
        target: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Build parameters for repair action."""
        params: Dict[str, Any] = {"target": target}
        
        if strategy == RepairStrategy.ROLLBACK:
            # Find latest snapshot for target
            snapshots = [
                (sid, s) for sid, s in self._snapshots.items()
                if s["component"] == target
            ]
            if snapshots:
                latest = max(snapshots, key=lambda x: x[1]["timestamp"])
                params["snapshot_id"] = latest[0]
        
        elif strategy == RepairStrategy.RECONFIGURE:
            params["adjustments"] = context.get("config_adjustments", {})
        
        elif strategy == RepairStrategy.PATCH:
            params["patch"] = context.get("patch", {})
        
        return params
    
    def execute(
        self,
        action: RepairAction,
    ) -> RepairOutcome:
        """Execute a repair action."""
        import time
        start_time = time.time()
        
        action.status = RepairStatus.IN_PROGRESS
        
        success = False
        side_effects: List[str] = []
        
        # Execute based on strategy
        if action.strategy in self._repair_handlers:
            try:
                success = self._repair_handlers[action.strategy](
                    action.target,
                    action.parameters,
                )
            except Exception as e:
                side_effects.append(f"Handler error: {str(e)}")
                success = False
        else:
            # Default execution
            success = self._default_execute(action)
        
        duration = time.time() - start_time
        
        # Verify repair
        verification = self._verify_repair(action) if success else False
        
        action.status = RepairStatus.COMPLETED if success else RepairStatus.FAILED
        
        outcome = RepairOutcome(
            outcome_id=str(uuid.uuid4()),
            action=action,
            success=success,
            duration_seconds=duration,
            side_effects=side_effects,
            verification_passed=verification,
        )
        
        self._outcomes.append(outcome)
        return outcome
    
    def _default_execute(self, action: RepairAction) -> bool:
        """Default repair execution."""
        # Simulated execution - in production, this would perform actual repairs
        if action.strategy == RepairStrategy.RESTART:
            return True  # Simulated restart success
        elif action.strategy == RepairStrategy.ROLLBACK:
            snapshot_id = action.parameters.get("snapshot_id")
            return snapshot_id in self._snapshots
        elif action.strategy == RepairStrategy.RECONFIGURE:
            return True  # Simulated reconfiguration
        else:
            return True
    
    def _verify_repair(self, action: RepairAction) -> bool:
        """Verify that repair was successful."""
        # In production, this would perform actual verification
        return action.status == RepairStatus.COMPLETED
    
    def rollback_repair(self, action_id: str) -> bool:
        """Rollback a repair action."""
        action = next((a for a in self._actions if a.action_id == action_id), None)
        
        if not action:
            return False
        
        if action.status != RepairStatus.COMPLETED:
            return False
        
        action.status = RepairStatus.ROLLED_BACK
        return True
    
    def get_repair_history(
        self,
        target: Optional[str] = None,
        limit: int = 50,
    ) -> List[RepairOutcome]:
        """Get repair history."""
        outcomes = self._outcomes
        
        if target:
            outcomes = [o for o in outcomes if o.action.target == target]
        
        return outcomes[-limit:]
    
    def get_success_rate(
        self,
        strategy: Optional[RepairStrategy] = None,
    ) -> float:
        """Get repair success rate."""
        outcomes = self._outcomes
        
        if strategy:
            outcomes = [o for o in outcomes if o.action.strategy == strategy]
        
        if not outcomes:
            return 0.0
        
        successes = sum(1 for o in outcomes if o.success)
        return successes / len(outcomes)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get repair engine statistics."""
        by_strategy = {}
        by_status = {}
        
        for action in self._actions:
            by_strategy[action.strategy.value] = by_strategy.get(action.strategy.value, 0) + 1
            by_status[action.status.value] = by_status.get(action.status.value, 0) + 1
        
        return {
            "total_actions": len(self._actions),
            "total_outcomes": len(self._outcomes),
            "total_snapshots": len(self._snapshots),
            "overall_success_rate": self.get_success_rate(),
            "by_strategy": by_strategy,
            "by_status": by_status,
        }

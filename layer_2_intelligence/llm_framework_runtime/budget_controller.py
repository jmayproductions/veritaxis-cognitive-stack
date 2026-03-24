"""
BudgetController - Hard Stop Authority
======================================

No silent overruns. Ever.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class BudgetAction(Enum):
    """Actions when budget is threatened."""
    CONTINUE = "continue"
    DOWNGRADE = "downgrade"
    SKIP_OPTIONAL = "skip_optional"
    ABORT = "abort"


@dataclass
class BudgetStatus:
    """Current budget status."""
    time_ok: bool = True
    cost_ok: bool = True
    action: BudgetAction = BudgetAction.CONTINUE
    reason: str = ""
    remaining_time_ms: int = 0
    remaining_cost_usd: float = 0.0


class BudgetController:
    """
    Hard stop authority for time and cost budgets.
    
    If violated:
    - Downgrade models
    - Skip optional nodes
    - Or abort entirely
    """
    
    def __init__(
        self,
        time_warning_threshold: float = 0.8,
        cost_warning_threshold: float = 0.8,
        allow_overrun: bool = False
    ):
        self.time_warning_threshold = time_warning_threshold
        self.cost_warning_threshold = cost_warning_threshold
        self.allow_overrun = allow_overrun
        self._violations: List[Dict[str, Any]] = []
        # RT-008: Ledger for cost tracking
        self._cost_ledger: List[Dict[str, Any]] = []
    
    def check_time(self, context: Any) -> bool:
        """Check if time budget allows continuation."""
        remaining = context.remaining_time_ms()
        return remaining > 0
    
    def check_cost(self, context: Any) -> bool:
        """Check if cost budget allows continuation."""
        remaining = context.remaining_cost_usd()
        return remaining > 0
    
    def record_cost(self, node_id: str, cost_usd: float, reason: str = "") -> None:
        """RT-008: Record cost in ledger for audit trail."""
        from datetime import datetime
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "node_id": node_id,
            "cost_usd": cost_usd,
            "reason": reason,
        }
        self._cost_ledger.append(entry)
    
    def get_cost_ledger(self) -> List[Dict[str, Any]]:
        """RT-008: Get complete cost ledger."""
        return self._cost_ledger.copy()
    
    def get_total_cost_recorded(self) -> float:
        """RT-008: Get total cost from ledger."""
        return sum(entry["cost_usd"] for entry in self._cost_ledger)
    
    def check(self, context: Any, node: Any = None) -> BudgetStatus:
        """Full budget check with recommended action."""
        time_ok = self.check_time(context)
        cost_ok = self.check_cost(context)
        
        remaining_time = context.remaining_time_ms()
        remaining_cost = context.remaining_cost_usd()
        
        # Calculate usage percentages
        time_used_pct = context.elapsed_ms() / max(context.time_budget_ms, 1)
        cost_used_pct = context.current_cost_usd / max(context.cost_budget_usd, 0.001)
        
        # Determine action
        if not time_ok or not cost_ok:
            action = BudgetAction.ABORT
            reason = "Budget exhausted"
            if not time_ok:
                reason = f"Time budget exhausted ({context.elapsed_ms()}ms / {context.time_budget_ms}ms)"
            elif not cost_ok:
                reason = f"Cost budget exhausted (${context.current_cost_usd:.4f} / ${context.cost_budget_usd:.4f})"
            
            self._record_violation(context, reason)
            
        elif time_used_pct > self.time_warning_threshold or cost_used_pct > self.cost_warning_threshold:
            # Near limit - consider downgrade
            if node and not getattr(node, 'required', True):
                action = BudgetAction.SKIP_OPTIONAL
                reason = "Budget running low, skipping optional node"
            else:
                action = BudgetAction.DOWNGRADE
                reason = "Budget running low, consider downgrade"
        else:
            action = BudgetAction.CONTINUE
            reason = ""
        
        return BudgetStatus(
            time_ok=time_ok,
            cost_ok=cost_ok,
            action=action,
            reason=reason,
            remaining_time_ms=remaining_time,
            remaining_cost_usd=remaining_cost
        )
    
    def estimate_can_afford(
        self,
        context: Any,
        estimated_time_ms: int,
        estimated_cost_usd: float
    ) -> bool:
        """Check if we can afford an operation."""
        return (
            context.remaining_time_ms() >= estimated_time_ms and
            context.remaining_cost_usd() >= estimated_cost_usd
        )
    
    def reserve(
        self,
        context: Any,
        time_ms: int = 0,
        cost_usd: float = 0.0
    ) -> bool:
        """Reserve budget for an upcoming operation."""
        if not self.estimate_can_afford(context, time_ms, cost_usd):
            return False
        # Reservation is informational - actual spend happens during execution
        return True
    
    def _record_violation(self, context: Any, reason: str) -> None:
        """Record a budget violation."""
        violation = {
            "request_id": context.request_id,
            "reason": reason,
            "elapsed_ms": context.elapsed_ms(),
            "current_cost": context.current_cost_usd,
            "time_budget": context.time_budget_ms,
            "cost_budget": context.cost_budget_usd,
        }
        self._violations.append(violation)
        logger.warning(f"Budget violation: {reason}")
    
    def get_violations(self) -> List[Dict[str, Any]]:
        """Get all recorded violations."""
        return self._violations.copy()
    
    def clear_violations(self) -> None:
        """Clear recorded violations."""
        self._violations.clear()


def create_budget_controller(
    time_warning: float = 0.8,
    cost_warning: float = 0.8
) -> BudgetController:
    """Factory function."""
    return BudgetController(
        time_warning_threshold=time_warning,
        cost_warning_threshold=cost_warning
    )

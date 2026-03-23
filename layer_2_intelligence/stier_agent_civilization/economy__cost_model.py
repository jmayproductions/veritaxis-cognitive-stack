# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Cost Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class CostType(str, Enum):
    """Types of costs."""
    COMPUTE = "compute"
    MEMORY = "memory"
    NETWORK = "network"
    STORAGE = "storage"
    API_CALL = "api_call"
    TOKEN = "token"
    TIME = "time"


class CostCategory(str, Enum):
    """Categories of costs."""
    OPERATIONAL = "operational"
    OVERHEAD = "overhead"
    PENALTY = "penalty"
    PREMIUM = "premium"


@dataclass
class Cost:
    """A cost record."""
    cost_id: str
    agent_id: str
    cost_type: CostType
    category: CostCategory
    amount: float
    units: str
    description: str
    incurred_at: datetime = field(default_factory=datetime.now)
    billed: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Budget:
    """A budget allocation."""
    budget_id: str
    agent_id: str
    total_budget: float
    remaining: float
    period_start: datetime
    period_end: datetime
    cost_limits: Dict[CostType, float] = field(default_factory=dict)


class CostModel:
    """
    Cost tracking and management.
    
    Provides:
    - Cost recording
    - Budget management
    - Cost analysis
    """
    
    def __init__(self):
        self._costs: Dict[str, Cost] = {}
        self._budgets: Dict[str, Budget] = {}
        self._agent_budgets: Dict[str, str] = {}  # agent -> budget_id
        
        # Default cost rates
        self._rates: Dict[CostType, float] = {
            CostType.COMPUTE: 0.001,  # per unit
            CostType.MEMORY: 0.0005,
            CostType.NETWORK: 0.0001,
            CostType.STORAGE: 0.0002,
            CostType.API_CALL: 0.01,
            CostType.TOKEN: 0.00001,
            CostType.TIME: 0.01,  # per second
        }
    
    def set_rate(self, cost_type: CostType, rate: float) -> None:
        """Set rate for a cost type."""
        self._rates[cost_type] = rate
    
    def allocate_budget(
        self,
        agent_id: str,
        total_budget: float,
        period_days: int = 30,
        cost_limits: Optional[Dict[CostType, float]] = None,
    ) -> Budget:
        """Allocate a budget to an agent."""
        from datetime import timedelta
        
        now = datetime.now()
        
        budget = Budget(
            budget_id=str(uuid.uuid4()),
            agent_id=agent_id,
            total_budget=total_budget,
            remaining=total_budget,
            period_start=now,
            period_end=now + timedelta(days=period_days),
            cost_limits=cost_limits or {},
        )
        
        self._budgets[budget.budget_id] = budget
        self._agent_budgets[agent_id] = budget.budget_id
        
        return budget
    
    def record_cost(
        self,
        agent_id: str,
        cost_type: CostType,
        units: float,
        description: str,
        category: CostCategory = CostCategory.OPERATIONAL,
        custom_rate: Optional[float] = None,
    ) -> Optional[Cost]:
        """Record a cost."""
        rate = custom_rate or self._rates.get(cost_type, 0)
        amount = units * rate
        
        cost = Cost(
            cost_id=str(uuid.uuid4()),
            agent_id=agent_id,
            cost_type=cost_type,
            category=category,
            amount=amount,
            units=str(units),
            description=description,
        )
        
        self._costs[cost.cost_id] = cost
        
        # Deduct from budget
        budget_id = self._agent_budgets.get(agent_id)
        if budget_id and budget_id in self._budgets:
            budget = self._budgets[budget_id]
            budget.remaining -= amount
        
        return cost
    
    def check_budget(self, agent_id: str) -> Dict[str, Any]:
        """Check budget status for an agent."""
        budget_id = self._agent_budgets.get(agent_id)
        
        if not budget_id or budget_id not in self._budgets:
            return {
                "has_budget": False,
                "remaining": 0,
                "percentage_used": 0,
            }
        
        budget = self._budgets[budget_id]
        used = budget.total_budget - budget.remaining
        percentage = (used / budget.total_budget) * 100 if budget.total_budget > 0 else 0
        
        return {
            "has_budget": True,
            "total": budget.total_budget,
            "remaining": budget.remaining,
            "used": used,
            "percentage_used": percentage,
            "period_end": budget.period_end.isoformat(),
        }
    
    def check_cost_limit(
        self,
        agent_id: str,
        cost_type: CostType,
        proposed_amount: float,
    ) -> bool:
        """Check if cost is within limit."""
        budget_id = self._agent_budgets.get(agent_id)
        
        if not budget_id or budget_id not in self._budgets:
            return True  # No budget means no limit
        
        budget = self._budgets[budget_id]
        
        if cost_type not in budget.cost_limits:
            return True
        
        limit = budget.cost_limits[cost_type]
        current = self._get_cost_by_type(agent_id, cost_type)
        
        return (current + proposed_amount) <= limit
    
    def _get_cost_by_type(
        self,
        agent_id: str,
        cost_type: CostType,
    ) -> float:
        """Get total cost by type for an agent."""
        return sum(
            c.amount for c in self._costs.values()
            if c.agent_id == agent_id and c.cost_type == cost_type
        )
    
    def get_cost_breakdown(self, agent_id: str) -> Dict[str, float]:
        """Get cost breakdown by type."""
        breakdown = {}
        
        for cost in self._costs.values():
            if cost.agent_id == agent_id:
                t = cost.cost_type.value
                breakdown[t] = breakdown.get(t, 0) + cost.amount
        
        return breakdown
    
    def get_total_cost(self, agent_id: str) -> float:
        """Get total cost for an agent."""
        return sum(c.amount for c in self._costs.values() if c.agent_id == agent_id)
    
    def mark_billed(self, cost_ids: List[str]) -> int:
        """Mark costs as billed."""
        count = 0
        for cid in cost_ids:
            if cid in self._costs:
                self._costs[cid].billed = True
                count += 1
        return count
    
    def get_unbilled_costs(
        self,
        agent_id: Optional[str] = None,
    ) -> List[Cost]:
        """Get unbilled costs."""
        costs = [c for c in self._costs.values() if not c.billed]
        
        if agent_id:
            costs = [c for c in costs if c.agent_id == agent_id]
        
        return costs
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cost model statistics."""
        by_type = {}
        by_category = {}
        
        for c in self._costs.values():
            by_type[c.cost_type.value] = by_type.get(c.cost_type.value, 0) + c.amount
            by_category[c.category.value] = by_category.get(c.category.value, 0) + c.amount
        
        return {
            "total_costs": len(self._costs),
            "total_amount": sum(c.amount for c in self._costs.values()),
            "unbilled": sum(c.amount for c in self._costs.values() if not c.billed),
            "budgets_allocated": len(self._budgets),
            "by_type": by_type,
            "by_category": by_category,
        }

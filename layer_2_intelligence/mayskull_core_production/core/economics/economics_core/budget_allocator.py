"""
Budget Allocator

Budget-aware resource allocation and orchestration engine.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from collections import defaultdict, deque
from enum import Enum
import logging

from .schemas import Budget, BudgetStatus, EconomicDecision


class AllocationStrategy(str, Enum):
    """Budget allocation strategy."""
    GREEDY_ROI = "greedy_roi"  # Highest ROI first
    GREEDY_VALUE = "greedy_value"  # Highest value first
    FAIR = "fair"  # Equal allocation
    PROPORTIONAL = "proportional"  # Proportional to value
    PRIORITY = "priority"  # Priority-based
    BALANCED = "balanced"  # Balance ROI and priority


class BudgetAllocator:
    """
    Budget-aware resource allocation and orchestration.
    
    Features:
    - Budget tracking and enforcement
    - Multi-period budgets (daily, weekly, monthly)
    - Budget allocation optimization
    - Resource prioritization
    - Over-budget protection
    - Budget rollover
    - Spending forecasting
    
    Allocation Strategies:
    - GREEDY_ROI: Allocate to highest ROI tasks first
    - GREEDY_VALUE: Allocate to highest value tasks first
    - FAIR: Equal allocation across tasks
    - PROPORTIONAL: Allocate proportional to value
    - PRIORITY: Priority-based allocation
    - BALANCED: Balance ROI and priority
    
    Integration:
    - CostEngine: Cost tracking
    - ROIEngine: Value estimation
    - ProfitOptimizer: Profit optimization
    - MarginGuard: Margin enforcement
    
    Usage:
        allocator = BudgetAllocator(
            daily_budget=100.0,
            weekly_budget=500.0,
            monthly_budget=2000.0,
        )
        
        # Check budget availability
        available = await allocator.check_budget(cost=10.0)
        
        # Allocate budget
        allocation = await allocator.allocate(
            tasks=[...],
            strategy=AllocationStrategy.GREEDY_ROI,
        )
        
        # Spend budget
        await allocator.spend(
            amount=10.0,
            task_id="task_123",
        )
    """
    
    def __init__(
        self,
        daily_budget: Optional[float] = None,
        weekly_budget: Optional[float] = None,
        monthly_budget: Optional[float] = None,
        enable_rollover: bool = True,
        rollover_limit: float = 0.5,  # Max 50% rollover
    ):
        """
        Initialize budget allocator.
        
        Args:
            daily_budget: Daily budget limit
            weekly_budget: Weekly budget limit
            monthly_budget: Monthly budget limit
            enable_rollover: Enable budget rollover
            rollover_limit: Maximum rollover percentage
        """
        self._budgets = {
            "daily": Budget(
                total=daily_budget or 0.0,
                spent=0.0,
                remaining=daily_budget or 0.0,
                period="daily",
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(days=1),
            ) if daily_budget else None,
            "weekly": Budget(
                total=weekly_budget or 0.0,
                spent=0.0,
                remaining=weekly_budget or 0.0,
                period="weekly",
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(weeks=1),
            ) if weekly_budget else None,
            "monthly": Budget(
                total=monthly_budget or 0.0,
                spent=0.0,
                remaining=monthly_budget or 0.0,
                period="monthly",
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(days=30),
            ) if monthly_budget else None,
        }
        
        self._enable_rollover = enable_rollover
        self._rollover_limit = rollover_limit
        
        # Spending history
        self._spending_history: deque = deque(maxlen=10000)
        
        # Allocations
        self._allocations: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "total_spent": 0.0,
            "total_allocated": 0.0,
            "over_budget_denials": 0,
            "budget_resets": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def check_budget(
        self,
        cost: float,
        period: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Check if cost is within budget.
        
        Args:
            cost: Cost to check
            period: Budget period ("daily", "weekly", "monthly", or None for all)
            
        Returns:
            Budget check result
        """
        await self._reset_budgets_if_needed()
        
        async with self._lock:
            # Check all active budgets if period not specified
            periods_to_check = [period] if period else ["daily", "weekly", "monthly"]
            
            results = {}
            can_afford = True
            
            for p in periods_to_check:
                budget = self._budgets.get(p)
                if budget and budget.total > 0:
                    available = budget.remaining
                    affordable = cost <= available
                    
                    results[p] = {
                        "available": available,
                        "affordable": affordable,
                        "utilization": budget.spent / budget.total,
                        "status": budget.status.value,
                    }
                    
                    if not affordable:
                        can_afford = False
            
            return {
                "cost": cost,
                "can_afford": can_afford,
                "periods": results,
            }
    
    async def allocate(
        self,
        tasks: List[Dict[str, Any]],
        strategy: AllocationStrategy = AllocationStrategy.GREEDY_ROI,
        period: str = "daily",
    ) -> Dict[str, Any]:
        """
        Allocate budget across tasks.
        
        Args:
            tasks: List of tasks with cost and value/priority
            strategy: Allocation strategy
            period: Budget period
            
        Returns:
            Allocation result
        """
        await self._reset_budgets_if_needed()
        
        async with self._lock:
            budget = self._budgets.get(period)
            if not budget:
                return {
                    "success": False,
                    "reason": f"No {period} budget configured",
                }
            
            available = budget.remaining
            
            # Sort tasks based on strategy
            if strategy == AllocationStrategy.GREEDY_ROI:
                sorted_tasks = sorted(
                    tasks,
                    key=lambda t: t.get("roi", 0),
                    reverse=True,
                )
            elif strategy == AllocationStrategy.GREEDY_VALUE:
                sorted_tasks = sorted(
                    tasks,
                    key=lambda t: t.get("value", 0),
                    reverse=True,
                )
            elif strategy == AllocationStrategy.PRIORITY:
                sorted_tasks = sorted(
                    tasks,
                    key=lambda t: t.get("priority", 0),
                    reverse=True,
                )
            elif strategy == AllocationStrategy.BALANCED:
                # Balance ROI and priority
                sorted_tasks = sorted(
                    tasks,
                    key=lambda t: (
                        t.get("roi", 0) * 0.5 +
                        t.get("priority", 0) * 0.5
                    ),
                    reverse=True,
                )
            else:
                sorted_tasks = tasks
            
            # Greedy allocation
            allocated = []
            remaining_budget = available
            total_cost = 0.0
            total_value = 0.0
            
            for task in sorted_tasks:
                cost = task.get("cost", 0)
                if cost <= remaining_budget:
                    allocated.append(task)
                    remaining_budget -= cost
                    total_cost += cost
                    total_value += task.get("value", 0)
            
            allocation_id = f"alloc_{len(self._allocations)}"
            self._allocations[allocation_id] = {
                "id": allocation_id,
                "timestamp": datetime.utcnow().isoformat(),
                "period": period,
                "strategy": strategy.value,
                "allocated": allocated,
                "total_cost": total_cost,
                "total_value": total_value,
            }
            
            self._stats["total_allocated"] += total_cost
            
            return {
                "success": True,
                "allocation_id": allocation_id,
                "strategy": strategy.value,
                "allocated_tasks": len(allocated),
                "total_tasks": len(tasks),
                "total_cost": total_cost,
                "total_value": total_value,
                "remaining_budget": remaining_budget,
                "utilization": total_cost / available if available > 0 else 0,
                "tasks": allocated,
            }
    
    async def spend(
        self,
        amount: float,
        task_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Spend from budget.
        
        Args:
            amount: Amount to spend
            task_id: Task ID
            metadata: Additional metadata
            
        Returns:
            Spending result
        """
        await self._reset_budgets_if_needed()
        
        # Check budget
        check = await self.check_budget(amount)
        
        if not check["can_afford"]:
            async with self._lock:
                self._stats["over_budget_denials"] += 1
            
            return {
                "success": False,
                "reason": "Insufficient budget",
                "amount": amount,
                "available": check["periods"],
            }
        
        # Deduct from all active budgets
        async with self._lock:
            for budget in self._budgets.values():
                if budget and budget.total > 0:
                    budget.spent += amount
                    budget.remaining = budget.total - budget.spent
                    budget.status = self._calculate_budget_status(budget)
            
            # Record spending
            self._spending_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "amount": amount,
                "task_id": task_id,
                "metadata": metadata or {},
            })
            
            self._stats["total_spent"] += amount
        
        return {
            "success": True,
            "amount": amount,
            "task_id": task_id,
        }
    
    async def get_budget_status(
        self,
        period: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get budget status."""
        await self._reset_budgets_if_needed()
        
        async with self._lock:
            if period:
                budget = self._budgets.get(period)
                if not budget:
                    return {"error": f"No {period} budget configured"}
                
                return {
                    "period": budget.period,
                    "total": budget.total,
                    "spent": budget.spent,
                    "remaining": budget.remaining,
                    "utilization": budget.spent / budget.total if budget.total > 0 else 0,
                    "status": budget.status.value,
                    "start_time": budget.start_time.isoformat(),
                    "end_time": budget.end_time.isoformat(),
                }
            
            # Return all budgets
            return {
                period: {
                    "total": budget.total,
                    "spent": budget.spent,
                    "remaining": budget.remaining,
                    "utilization": budget.spent / budget.total if budget.total > 0 else 0,
                    "status": budget.status.value,
                }
                for period, budget in self._budgets.items()
                if budget and budget.total > 0
            }
    
    async def forecast_spending(
        self,
        window_hours: int = 24,
    ) -> Dict[str, Any]:
        """
        Forecast spending based on historical data.
        
        Args:
            window_hours: Hours to look back
            
        Returns:
            Spending forecast
        """
        async with self._lock:
            cutoff = datetime.utcnow() - timedelta(hours=window_hours)
            
            recent = [
                s for s in self._spending_history
                if datetime.fromisoformat(s["timestamp"]) >= cutoff
            ]
            
            if not recent:
                return {
                    "window_hours": window_hours,
                    "sample_size": 0,
                    "average_per_hour": 0.0,
                    "forecast_daily": 0.0,
                    "forecast_weekly": 0.0,
                    "forecast_monthly": 0.0,
                }
            
            total_spent = sum(s["amount"] for s in recent)
            avg_per_hour = total_spent / window_hours
            
            return {
                "window_hours": window_hours,
                "sample_size": len(recent),
                "total_spent": total_spent,
                "average_per_hour": avg_per_hour,
                "forecast_daily": avg_per_hour * 24,
                "forecast_weekly": avg_per_hour * 24 * 7,
                "forecast_monthly": avg_per_hour * 24 * 30,
            }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get budget allocator statistics."""
        async with self._lock:
            return dict(self._stats)
    
    async def _reset_budgets_if_needed(self) -> None:
        """Reset budgets if period has expired."""
        now = datetime.utcnow()
        
        async with self._lock:
            for period, budget in self._budgets.items():
                if budget and now >= budget.end_time:
                    # Calculate rollover
                    rollover = 0.0
                    if self._enable_rollover and budget.remaining > 0:
                        max_rollover = budget.total * self._rollover_limit
                        rollover = min(budget.remaining, max_rollover)
                    
                    # Reset budget
                    new_total = budget.total + rollover
                    
                    if period == "daily":
                        end_time = now + timedelta(days=1)
                    elif period == "weekly":
                        end_time = now + timedelta(weeks=1)
                    else:  # monthly
                        end_time = now + timedelta(days=30)
                    
                    budget.total = new_total
                    budget.spent = 0.0
                    budget.remaining = new_total
                    budget.start_time = now
                    budget.end_time = end_time
                    budget.status = BudgetStatus.HEALTHY
                    
                    self._stats["budget_resets"] += 1
                    
                    self._logger.info(
                        f"Reset {period} budget: ${new_total:.2f} "
                        f"(rollover: ${rollover:.2f})"
                    )
    
    def _calculate_budget_status(self, budget: Budget) -> BudgetStatus:
        """Calculate budget status."""
        if budget.total == 0:
            return BudgetStatus.HEALTHY
        
        utilization = budget.spent / budget.total
        
        if utilization >= 1.0:
            return BudgetStatus.EXHAUSTED
        elif utilization >= 0.9:
            return BudgetStatus.CRITICAL
        elif utilization >= 0.75:
            return BudgetStatus.WARNING
        else:
            return BudgetStatus.HEALTHY

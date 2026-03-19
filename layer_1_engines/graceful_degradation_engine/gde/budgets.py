"""
Budget Tracking - Rolling Window Accounting

Prevents:
- Burst abuse
- Silent budget drift
- Unfair throttling
- Noisy neighbor attacks

Uses sliding windows for accurate resource tracking.
"""

import time
from collections import deque
from dataclasses import dataclass
from typing import Tuple


@dataclass
class BudgetSnapshot:
    """
    Snapshot of budget state at a point in time.
    
    Attributes:
        total_cost_usd: Total cost in rolling window
        avg_latency_ms: Average latency in rolling window
        event_count: Number of events in window
        window_start: Oldest event timestamp
        window_end: Newest event timestamp
    """
    total_cost_usd: float
    avg_latency_ms: float
    event_count: int
    window_start: float
    window_end: float
    
    def is_over_budget(self, max_cost: float, max_latency: float) -> bool:
        """Check if snapshot exceeds budget limits"""
        return (
            self.total_cost_usd > max_cost or
            self.avg_latency_ms > max_latency
        )


class BudgetTracker:
    """
    Rolling window budget tracker for tenant resource usage.
    
    Tracks cost and latency over a sliding time window, automatically
    evicting old events to maintain accurate rolling totals.
    
    Example:
        >>> tracker = BudgetTracker(window_seconds=60)
        >>> tracker.add(cost=0.5, latency_ms=100)
        >>> tracker.add(cost=0.3, latency_ms=150)
        >>> cost, latency = tracker.totals()
        >>> print(f"Cost: ${cost}, Latency: {latency}ms")
    """
    
    def __init__(self, window_seconds: int = 60):
        """
        Initialize budget tracker.
        
        Args:
            window_seconds: Size of rolling window in seconds
        """
        self.window = window_seconds
        self.events = deque()  # (timestamp, cost, latency_ms)
    
    def add(self, cost: float, latency_ms: int):
        """
        Record a new event.
        
        Args:
            cost: Cost in USD
            latency_ms: Latency in milliseconds
        """
        now = time.time()
        self.events.append((now, cost, latency_ms))
        self._evict(now)
    
    def _evict(self, now: float):
        """
        Remove events outside the rolling window.
        
        Args:
            now: Current timestamp
        """
        cutoff = now - self.window
        while self.events and self.events[0][0] < cutoff:
            self.events.popleft()
    
    def totals(self) -> Tuple[float, float]:
        """
        Get current totals in rolling window.
        
        Returns:
            Tuple of (total_cost_usd, avg_latency_ms)
        """
        now = time.time()
        self._evict(now)
        
        if not self.events:
            return 0.0, 0.0
        
        total_cost = sum(e[1] for e in self.events)
        avg_latency = sum(e[2] for e in self.events) / len(self.events)
        
        return total_cost, avg_latency
    
    def snapshot(self) -> BudgetSnapshot:
        """
        Get detailed snapshot of current budget state.
        
        Returns:
            BudgetSnapshot with complete statistics
        """
        now = time.time()
        self._evict(now)
        
        if not self.events:
            return BudgetSnapshot(
                total_cost_usd=0.0,
                avg_latency_ms=0.0,
                event_count=0,
                window_start=now,
                window_end=now,
            )
        
        total_cost = sum(e[1] for e in self.events)
        avg_latency = sum(e[2] for e in self.events) / len(self.events)
        
        return BudgetSnapshot(
            total_cost_usd=total_cost,
            avg_latency_ms=avg_latency,
            event_count=len(self.events),
            window_start=self.events[0][0],
            window_end=self.events[-1][0],
        )
    
    def is_over_budget(self, max_cost: float, max_latency: float) -> bool:
        """
        Check if current usage exceeds budget limits.
        
        Args:
            max_cost: Maximum allowed cost in USD
            max_latency: Maximum allowed average latency in ms
            
        Returns:
            True if over budget
        """
        cost, latency = self.totals()
        return cost > max_cost or latency > max_latency
    
    def clear(self):
        """Clear all events from tracker"""
        self.events.clear()
    
    def event_count(self) -> int:
        """Get number of events in current window"""
        now = time.time()
        self._evict(now)
        return len(self.events)


class BudgetManager:
    """
    Manages budget trackers for multiple tenants.
    
    Example:
        >>> manager = BudgetManager()
        >>> manager.track("tenant_123", cost=0.5, latency_ms=100)
        >>> is_over = manager.is_over_budget("tenant_123", 1.0, 200)
    """
    
    def __init__(self, window_seconds: int = 60):
        """
        Initialize budget manager.
        
        Args:
            window_seconds: Rolling window size for all trackers
        """
        self.window_seconds = window_seconds
        self.trackers = {}
    
    def track(self, tenant_id: str, cost: float, latency_ms: int):
        """
        Track event for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            cost: Cost in USD
            latency_ms: Latency in milliseconds
        """
        if tenant_id not in self.trackers:
            self.trackers[tenant_id] = BudgetTracker(self.window_seconds)
        
        self.trackers[tenant_id].add(cost, latency_ms)
    
    def get_totals(self, tenant_id: str) -> Tuple[float, float]:
        """
        Get totals for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            Tuple of (total_cost_usd, avg_latency_ms)
        """
        if tenant_id not in self.trackers:
            return 0.0, 0.0
        
        return self.trackers[tenant_id].totals()
    
    def get_snapshot(self, tenant_id: str) -> BudgetSnapshot:
        """
        Get snapshot for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            BudgetSnapshot
        """
        if tenant_id not in self.trackers:
            now = time.time()
            return BudgetSnapshot(0.0, 0.0, 0, now, now)
        
        return self.trackers[tenant_id].snapshot()
    
    def is_over_budget(self, tenant_id: str, max_cost: float, max_latency: float) -> bool:
        """
        Check if tenant is over budget.
        
        Args:
            tenant_id: Tenant identifier
            max_cost: Maximum allowed cost
            max_latency: Maximum allowed latency
            
        Returns:
            True if over budget
        """
        if tenant_id not in self.trackers:
            return False
        
        return self.trackers[tenant_id].is_over_budget(max_cost, max_latency)
    
    def clear(self, tenant_id: str):
        """Clear budget tracker for a tenant"""
        if tenant_id in self.trackers:
            self.trackers[tenant_id].clear()
    
    def clear_all(self):
        """Clear all budget trackers"""
        for tracker in self.trackers.values():
            tracker.clear()

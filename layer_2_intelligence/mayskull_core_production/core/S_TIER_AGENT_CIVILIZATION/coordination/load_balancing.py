# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Load Balancing
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class BalancingStrategy(str, Enum):
    """Load balancing strategies."""
    EQUAL_DISTRIBUTION = "equal_distribution"
    WEIGHTED = "weighted"
    CAPACITY_BASED = "capacity_based"
    ADAPTIVE = "adaptive"
    THRESHOLD = "threshold"


@dataclass
class LoadMetrics:
    """Load metrics for an agent."""
    agent_id: str
    current_load: float
    max_capacity: float
    weight: float = 1.0
    queue_depth: int = 0
    avg_response_time: float = 0.0
    last_updated: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def utilization(self) -> float:
        """Get utilization percentage."""
        if self.max_capacity == 0:
            return 1.0
        return self.current_load / self.max_capacity
    
    @property
    def available_capacity(self) -> float:
        """Get available capacity."""
        return max(0.0, self.max_capacity - self.current_load)


@dataclass
class BalancingDecision:
    """A load balancing decision."""
    decision_id: str
    from_agent: str
    to_agent: str
    load_to_move: float
    reason: str
    decided_at: datetime


class LoadBalancer:
    """
    Load balancer for agent workloads.
    
    Provides:
    - Load monitoring
    - Rebalancing decisions
    - Threshold management
    """
    
    def __init__(
        self,
        strategy: BalancingStrategy = BalancingStrategy.CAPACITY_BASED,
        high_threshold: float = 0.8,
        low_threshold: float = 0.2,
    ):
        self._strategy = strategy
        self._high_threshold = high_threshold
        self._low_threshold = low_threshold
        self._metrics: Dict[str, LoadMetrics] = {}
        self._history: List[BalancingDecision] = []
    
    def register_agent(
        self,
        agent_id: str,
        max_capacity: float = 1.0,
        weight: float = 1.0,
    ) -> LoadMetrics:
        """Register an agent."""
        metrics = LoadMetrics(
            agent_id=agent_id,
            current_load=0.0,
            max_capacity=max_capacity,
            weight=weight,
        )
        self._metrics[agent_id] = metrics
        return metrics
    
    def update_load(
        self,
        agent_id: str,
        load: float,
        queue_depth: Optional[int] = None,
        response_time: Optional[float] = None,
    ) -> Optional[LoadMetrics]:
        """Update agent load metrics."""
        if agent_id not in self._metrics:
            return None
        
        metrics = self._metrics[agent_id]
        metrics.current_load = max(0.0, load)
        metrics.last_updated = datetime.now()
        
        if queue_depth is not None:
            metrics.queue_depth = queue_depth
        if response_time is not None:
            # Rolling average
            metrics.avg_response_time = (metrics.avg_response_time + response_time) / 2
        
        return metrics
    
    def get_metrics(self, agent_id: str) -> Optional[LoadMetrics]:
        """Get metrics for an agent."""
        return self._metrics.get(agent_id)
    
    def get_all_metrics(self) -> List[LoadMetrics]:
        """Get all agent metrics."""
        return list(self._metrics.values())
    
    def get_overloaded_agents(self) -> List[str]:
        """Get agents above high threshold."""
        return [
            m.agent_id for m in self._metrics.values()
            if m.utilization > self._high_threshold
        ]
    
    def get_underloaded_agents(self) -> List[str]:
        """Get agents below low threshold."""
        return [
            m.agent_id for m in self._metrics.values()
            if m.utilization < self._low_threshold
        ]
    
    def select_for_work(
        self,
        exclude: Optional[List[str]] = None,
        required_capacity: float = 0.1,
    ) -> Optional[str]:
        """Select best agent for new work."""
        exclude = set(exclude or [])
        
        candidates = [
            m for m in self._metrics.values()
            if m.agent_id not in exclude and m.available_capacity >= required_capacity
        ]
        
        if not candidates:
            return None
        
        if self._strategy == BalancingStrategy.EQUAL_DISTRIBUTION:
            return min(candidates, key=lambda m: m.current_load).agent_id
        
        elif self._strategy == BalancingStrategy.WEIGHTED:
            def weighted_score(m: LoadMetrics) -> float:
                return m.current_load / m.weight if m.weight > 0 else float('inf')
            return min(candidates, key=weighted_score).agent_id
        
        elif self._strategy == BalancingStrategy.CAPACITY_BASED:
            return max(candidates, key=lambda m: m.available_capacity).agent_id
        
        elif self._strategy == BalancingStrategy.ADAPTIVE:
            def adaptive_score(m: LoadMetrics) -> float:
                return m.utilization + (m.avg_response_time / 1000)
            return min(candidates, key=adaptive_score).agent_id
        
        return candidates[0].agent_id
    
    def rebalance(self) -> List[BalancingDecision]:
        """Generate rebalancing decisions."""
        decisions = []
        
        overloaded = self.get_overloaded_agents()
        underloaded = self.get_underloaded_agents()
        
        if not overloaded or not underloaded:
            return decisions
        
        for over_agent in overloaded:
            over_metrics = self._metrics[over_agent]
            excess = over_metrics.current_load - (over_metrics.max_capacity * self._high_threshold)
            
            if excess <= 0:
                continue
            
            for under_agent in underloaded:
                under_metrics = self._metrics[under_agent]
                available = under_metrics.available_capacity
                
                if available <= 0:
                    continue
                
                to_move = min(excess, available * 0.5)
                
                decision = BalancingDecision(
                    decision_id=str(uuid.uuid4()),
                    from_agent=over_agent,
                    to_agent=under_agent,
                    load_to_move=to_move,
                    reason=f"Rebalance from {over_metrics.utilization:.1%} to {under_metrics.utilization:.1%}",
                    decided_at=datetime.now(),
                )
                
                decisions.append(decision)
                self._history.append(decision)
                
                excess -= to_move
                if excess <= 0:
                    break
        
        return decisions
    
    def get_cluster_load(self) -> float:
        """Get overall cluster load."""
        if not self._metrics:
            return 0.0
        
        total_load = sum(m.current_load for m in self._metrics.values())
        total_capacity = sum(m.max_capacity for m in self._metrics.values())
        
        if total_capacity == 0:
            return 1.0
        
        return total_load / total_capacity
    
    def is_balanced(self, tolerance: float = 0.2) -> bool:
        """Check if load is balanced."""
        if len(self._metrics) < 2:
            return True
        
        utilizations = [m.utilization for m in self._metrics.values()]
        max_util = max(utilizations)
        min_util = min(utilizations)
        
        return (max_util - min_util) <= tolerance
    
    def get_stats(self) -> Dict[str, Any]:
        """Get balancer statistics."""
        return {
            "agents": len(self._metrics),
            "cluster_load": self.get_cluster_load(),
            "is_balanced": self.is_balanced(),
            "overloaded": len(self.get_overloaded_agents()),
            "underloaded": len(self.get_underloaded_agents()),
            "decisions_made": len(self._history),
            "strategy": self._strategy.value,
        }

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Scale Simulator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Scale simulator.

Simulates scaling behavior of distributed systems.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import random


class ScaleMode(Enum):
    """Scale modes."""
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    LOGARITHMIC = "logarithmic"
    STEP = "step"


class ResourceType(Enum):
    """Resource types."""
    COMPUTE = "compute"
    MEMORY = "memory"
    NETWORK = "network"
    STORAGE = "storage"


@dataclass
class ScaleProfile:
    """Scale profile."""
    id: str
    name: str
    mode: ScaleMode
    min_nodes: int
    max_nodes: int
    target_utilization: float = 0.7


@dataclass
class ScaleMetrics:
    """Scale metrics."""
    node_count: int
    utilization: Dict[ResourceType, float]
    latency_p50: float
    latency_p99: float
    throughput: float
    errors_per_second: float


@dataclass
class ScaleEvent:
    """Scale event."""
    id: str
    timestamp: datetime
    old_count: int
    new_count: int
    trigger: str
    metrics: ScaleMetrics


class ScaleSimulator:
    """
    Scale simulator.
    
    Simulates system scaling.
    """
    
    def __init__(self, seed: Optional[int] = None):
        if seed:
            random.seed(seed)
        
        self._profiles: Dict[str, ScaleProfile] = {}
        self._events: List[ScaleEvent] = []
        
        # Current state
        self._current_nodes = 1
        self._current_metrics = ScaleMetrics(
            node_count=1,
            utilization={
                ResourceType.COMPUTE: 0.5,
                ResourceType.MEMORY: 0.4,
                ResourceType.NETWORK: 0.3,
                ResourceType.STORAGE: 0.2,
            },
            latency_p50=10.0,
            latency_p99=50.0,
            throughput=100.0,
            errors_per_second=0.1,
        )
        
        # Statistics
        self._stats = {
            "scale_ups": 0,
            "scale_downs": 0,
            "simulations_run": 0,
        }
    
    def create_profile(
        self,
        name: str,
        mode: ScaleMode,
        min_nodes: int,
        max_nodes: int,
        target_utilization: float = 0.7,
    ) -> ScaleProfile:
        """Create scale profile."""
        profile = ScaleProfile(
            id=f"prof-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            name=name,
            mode=mode,
            min_nodes=min_nodes,
            max_nodes=max_nodes,
            target_utilization=target_utilization,
        )
        
        self._profiles[profile.id] = profile
        
        return profile
    
    def simulate_load(
        self,
        load_factor: float,
        duration: int = 60,
    ) -> Dict[str, Any]:
        """Simulate load on system."""
        results = []
        
        for _ in range(duration):
            # Calculate utilization based on load
            base_util = load_factor / self._current_nodes
            
            self._current_metrics = ScaleMetrics(
                node_count=self._current_nodes,
                utilization={
                    ResourceType.COMPUTE: min(1.0, base_util * random.uniform(0.8, 1.2)),
                    ResourceType.MEMORY: min(1.0, base_util * 0.8 * random.uniform(0.9, 1.1)),
                    ResourceType.NETWORK: min(1.0, base_util * 0.6 * random.uniform(0.9, 1.1)),
                    ResourceType.STORAGE: min(1.0, base_util * 0.3 * random.uniform(0.95, 1.05)),
                },
                latency_p50=10.0 * (1 + base_util),
                latency_p99=50.0 * (1 + base_util * 2),
                throughput=100.0 * self._current_nodes / (1 + base_util),
                errors_per_second=0.1 * base_util ** 2,
            )
            
            results.append(self._current_metrics)
        
        self._stats["simulations_run"] += 1
        
        return {
            "duration": duration,
            "avg_compute": sum(r.utilization[ResourceType.COMPUTE] for r in results) / duration,
            "peak_latency": max(r.latency_p99 for r in results),
            "avg_throughput": sum(r.throughput for r in results) / duration,
        }
    
    def scale_up(
        self,
        count: int = 1,
        trigger: str = "manual",
    ) -> ScaleEvent:
        """Scale up nodes."""
        old_count = self._current_nodes
        self._current_nodes += count
        
        event = ScaleEvent(
            id=f"scale-{len(self._events):06d}",
            timestamp=datetime.now(),
            old_count=old_count,
            new_count=self._current_nodes,
            trigger=trigger,
            metrics=self._current_metrics,
        )
        
        self._events.append(event)
        self._stats["scale_ups"] += 1
        
        return event
    
    def scale_down(
        self,
        count: int = 1,
        trigger: str = "manual",
    ) -> Optional[ScaleEvent]:
        """Scale down nodes."""
        if self._current_nodes <= 1:
            return None
        
        old_count = self._current_nodes
        self._current_nodes = max(1, self._current_nodes - count)
        
        event = ScaleEvent(
            id=f"scale-{len(self._events):06d}",
            timestamp=datetime.now(),
            old_count=old_count,
            new_count=self._current_nodes,
            trigger=trigger,
            metrics=self._current_metrics,
        )
        
        self._events.append(event)
        self._stats["scale_downs"] += 1
        
        return event
    
    def auto_scale(
        self,
        profile_id: str,
    ) -> Optional[ScaleEvent]:
        """Apply auto-scaling based on profile."""
        profile = self._profiles.get(profile_id)
        if not profile:
            return None
        
        compute_util = self._current_metrics.utilization.get(ResourceType.COMPUTE, 0.5)
        
        # Determine scaling action
        if compute_util > profile.target_utilization + 0.1:
            # Scale up
            if self._current_nodes < profile.max_nodes:
                if profile.mode == ScaleMode.LINEAR:
                    new_nodes = 1
                elif profile.mode == ScaleMode.EXPONENTIAL:
                    new_nodes = max(1, self._current_nodes)
                else:
                    new_nodes = 1
                
                new_nodes = min(new_nodes, profile.max_nodes - self._current_nodes)
                return self.scale_up(new_nodes, f"auto_{profile.mode.value}")
        
        elif compute_util < profile.target_utilization - 0.2:
            # Scale down
            if self._current_nodes > profile.min_nodes:
                return self.scale_down(1, f"auto_{profile.mode.value}")
        
        return None
    
    def project_capacity(
        self,
        target_throughput: float,
    ) -> Dict[str, Any]:
        """Project required capacity for target throughput."""
        current_per_node = self._current_metrics.throughput / self._current_nodes
        required_nodes = int(target_throughput / current_per_node) + 1
        
        return {
            "target_throughput": target_throughput,
            "current_throughput": self._current_metrics.throughput,
            "current_nodes": self._current_nodes,
            "projected_nodes": required_nodes,
            "scale_factor": required_nodes / self._current_nodes,
        }
    
    def simulate_growth(
        self,
        initial_load: float,
        growth_rate: float,
        periods: int,
        profile_id: str,
    ) -> List[Dict[str, Any]]:
        """Simulate load growth over time."""
        results = []
        load = initial_load
        
        for period in range(periods):
            # Simulate this period
            self.simulate_load(load, duration=10)
            
            # Auto-scale
            self.auto_scale(profile_id)
            
            results.append({
                "period": period,
                "load": load,
                "nodes": self._current_nodes,
                "utilization": self._current_metrics.utilization[ResourceType.COMPUTE],
            })
            
            # Grow load
            load *= (1 + growth_rate)
        
        return results
    
    def get_profile(
        self,
        profile_id: str,
    ) -> Optional[ScaleProfile]:
        """Get scale profile."""
        return self._profiles.get(profile_id)
    
    def get_current_metrics(self) -> ScaleMetrics:
        """Get current metrics."""
        return self._current_metrics
    
    def get_events(self) -> List[ScaleEvent]:
        """Get scale events."""
        return self._events.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulator statistics."""
        return {
            "current_nodes": self._current_nodes,
            "profiles": len(self._profiles),
            "events": len(self._events),
            **self._stats,
        }

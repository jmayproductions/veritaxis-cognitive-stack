"""
Load Balancer - Distribute requests across backend instances.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
import logging
import random


class LoadBalancingStrategy(Enum):
    """Load balancing strategies."""
    ROUND_ROBIN = "round_robin"
    LEAST_CONNECTIONS = "least_connections"
    LEAST_LATENCY = "least_latency"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    IP_HASH = "ip_hash"
    RANDOM = "random"


@dataclass
class Backend:
    """Backend server instance."""
    backend_id: str
    host: str
    port: int
    weight: float = 1.0
    current_connections: int = 0
    total_requests: int = 0
    avg_latency_ms: float = 0.0
    is_healthy: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'backend_id': self.backend_id,
            'host': self.host,
            'port': self.port,
            'weight': self.weight,
            'current_connections': self.current_connections,
            'avg_latency_ms': self.avg_latency_ms,
            'is_healthy': self.is_healthy
        }


@dataclass
class BackendHealth:
    """Backend health status."""
    backend_id: str
    timestamp: datetime
    is_healthy: bool
    response_time_ms: float
    error_rate: float
    consecutive_failures: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'backend_id': self.backend_id,
            'timestamp': self.timestamp.isoformat(),
            'is_healthy': self.is_healthy,
            'response_time_ms': self.response_time_ms,
            'error_rate': self.error_rate
        }


@dataclass
class RoutingDecision:
    """Load balancer routing decision."""
    request_id: str
    selected_backend: str
    strategy: LoadBalancingStrategy
    decision_time_ms: float
    alternatives_considered: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'request_id': self.request_id,
            'selected_backend': self.selected_backend,
            'strategy': self.strategy.value,
            'decision_time_ms': self.decision_time_ms
        }


class LoadBalancer:
    """
    Intelligent load balancer for backend distribution.
    
    Features:
    - Multiple load balancing strategies
    - Health-aware routing
    - Connection tracking
    - Latency-based selection
    - Sticky sessions (optional)
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Strategy
        self.strategy = LoadBalancingStrategy(
            self.config.get('strategy', 'least_latency')
        )
        
        # Backends
        self.backends: Dict[str, Backend] = {}
        self.backend_health: Dict[str, BackendHealth] = {}
        
        # Round-robin state
        self.round_robin_index = 0
        
        # Sticky sessions
        self.enable_sticky_sessions = self.config.get('enable_sticky_sessions', False)
        self.session_affinity: Dict[str, str] = {}  # session_id -> backend_id
        
        # Health check configuration
        self.unhealthy_threshold = self.config.get('unhealthy_threshold', 3)
        
        # Statistics
        self.stats = {
            'total_requests_routed': 0,
            'total_routing_decisions': 0,
            'by_backend': {},
            'by_strategy': {s: 0 for s in LoadBalancingStrategy}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def add_backend(
        self,
        backend_id: str,
        host: str,
        port: int,
        weight: float = 1.0
    ) -> Backend:
        """Add a backend server."""
        backend = Backend(
            backend_id=backend_id,
            host=host,
            port=port,
            weight=weight,
            current_connections=0,
            total_requests=0,
            avg_latency_ms=0.0,
            is_healthy=True
        )
        
        self.backends[backend_id] = backend
        self.stats['by_backend'][backend_id] = 0
        
        self.logger.info(f"Added backend: {backend_id} ({host}:{port})")
        
        return backend
    
    def remove_backend(self, backend_id: str):
        """Remove a backend server."""
        if backend_id in self.backends:
            del self.backends[backend_id]
            self.logger.info(f"Removed backend: {backend_id}")
    
    def route_request(
        self,
        request_id: str,
        session_id: Optional[str] = None,
        client_ip: Optional[str] = None
    ) -> RoutingDecision:
        """Route request to a backend."""
        start_time = datetime.now()
        
        # Check sticky session
        if self.enable_sticky_sessions and session_id and session_id in self.session_affinity:
            selected = self.session_affinity[session_id]
            if selected in self.backends and self.backends[selected].is_healthy:
                backend = self.backends[selected]
                backend.current_connections += 1
                backend.total_requests += 1
                
                decision_time = (datetime.now() - start_time).total_seconds() * 1000
                
                self.stats['total_requests_routed'] += 1
                self.stats['by_backend'][selected] += 1
                
                return RoutingDecision(
                    request_id=request_id,
                    selected_backend=selected,
                    strategy=self.strategy,
                    decision_time_ms=decision_time,
                    alternatives_considered=1
                )
        
        # Get healthy backends
        healthy_backends = [
            b for b in self.backends.values()
            if b.is_healthy
        ]
        
        if not healthy_backends:
            self.logger.error("No healthy backends available")
            raise Exception("No healthy backends available")
        
        # Select backend based on strategy
        if self.strategy == LoadBalancingStrategy.ROUND_ROBIN:
            selected = self._select_round_robin(healthy_backends)
        
        elif self.strategy == LoadBalancingStrategy.LEAST_CONNECTIONS:
            selected = self._select_least_connections(healthy_backends)
        
        elif self.strategy == LoadBalancingStrategy.LEAST_LATENCY:
            selected = self._select_least_latency(healthy_backends)
        
        elif self.strategy == LoadBalancingStrategy.WEIGHTED_ROUND_ROBIN:
            selected = self._select_weighted_round_robin(healthy_backends)
        
        elif self.strategy == LoadBalancingStrategy.IP_HASH:
            selected = self._select_ip_hash(healthy_backends, client_ip or 'unknown')
        
        elif self.strategy == LoadBalancingStrategy.RANDOM:
            selected = random.choice(healthy_backends)
        
        else:
            selected = healthy_backends[0]
        
        # Update backend state
        selected.current_connections += 1
        selected.total_requests += 1
        
        # Store sticky session
        if self.enable_sticky_sessions and session_id:
            self.session_affinity[session_id] = selected.backend_id
        
        # Update stats
        self.stats['total_requests_routed'] += 1
        self.stats['total_routing_decisions'] += 1
        self.stats['by_backend'][selected.backend_id] += 1
        self.stats['by_strategy'][self.strategy] += 1
        
        decision_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return RoutingDecision(
            request_id=request_id,
            selected_backend=selected.backend_id,
            strategy=self.strategy,
            decision_time_ms=decision_time,
            alternatives_considered=len(healthy_backends)
        )
    
    def release_connection(self, backend_id: str):
        """Release connection from backend."""
        if backend_id in self.backends:
            self.backends[backend_id].current_connections = max(
                0, self.backends[backend_id].current_connections - 1
            )
    
    def update_backend_latency(self, backend_id: str, latency_ms: float):
        """Update backend latency metrics."""
        if backend_id in self.backends:
            backend = self.backends[backend_id]
            # Exponential moving average
            alpha = 0.3
            backend.avg_latency_ms = (
                alpha * latency_ms + (1 - alpha) * backend.avg_latency_ms
            )
    
    def mark_backend_unhealthy(self, backend_id: str):
        """Mark backend as unhealthy."""
        if backend_id in self.backends:
            self.backends[backend_id].is_healthy = False
            self.logger.warning(f"Backend marked unhealthy: {backend_id}")
    
    def mark_backend_healthy(self, backend_id: str):
        """Mark backend as healthy."""
        if backend_id in self.backends:
            self.backends[backend_id].is_healthy = True
            self.logger.info(f"Backend marked healthy: {backend_id}")
    
    def _select_round_robin(self, backends: List[Backend]) -> Backend:
        """Round-robin selection."""
        selected = backends[self.round_robin_index % len(backends)]
        self.round_robin_index += 1
        return selected
    
    def _select_least_connections(self, backends: List[Backend]) -> Backend:
        """Least connections selection."""
        return min(backends, key=lambda b: b.current_connections)
    
    def _select_least_latency(self, backends: List[Backend]) -> Backend:
        """Least latency selection."""
        return min(backends, key=lambda b: b.avg_latency_ms or 100.0)
    
    def _select_weighted_round_robin(self, backends: List[Backend]) -> Backend:
        """Weighted round-robin selection."""
        total_weight = sum(b.weight for b in backends)
        
        if total_weight == 0:
            return backends[0]
        
        # Weighted random selection
        import random
        threshold = random.uniform(0, total_weight)
        cumulative = 0
        
        for backend in backends:
            cumulative += backend.weight
            if cumulative >= threshold:
                return backend
        
        return backends[-1]
    
    def _select_ip_hash(self, backends: List[Backend], client_ip: str) -> Backend:
        """IP hash-based selection (sticky by IP)."""
        hash_value = hash(client_ip)
        index = hash_value % len(backends)
        return backends[index]
    
    def get_backend_status(self, backend_id: str) -> Optional[Dict[str, Any]]:
        """Get backend status."""
        if backend_id not in self.backends:
            return None
        
        backend = self.backends[backend_id]
        
        return {
            'backend_id': backend_id,
            'is_healthy': backend.is_healthy,
            'current_connections': backend.current_connections,
            'total_requests': backend.total_requests,
            'avg_latency_ms': backend.avg_latency_ms,
            'weight': backend.weight
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get load balancer statistics."""
        total_backends = len(self.backends)
        healthy_backends = sum(1 for b in self.backends.values() if b.is_healthy)
        
        return {
            'total_requests_routed': self.stats['total_requests_routed'],
            'total_backends': total_backends,
            'healthy_backends': healthy_backends,
            'strategy': self.strategy.value,
            'sticky_sessions_enabled': self.enable_sticky_sessions,
            'backend_distribution': self.stats['by_backend'],
            'strategy_usage': self.stats['by_strategy']
        }

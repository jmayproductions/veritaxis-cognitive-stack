"""
Signal Collection

Machine-detectable signals from system health checks, metrics, and request context.
All inputs to the decision engine come from this module.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Optional, Set, Any
from gde.config import Priority, SubscriptionTier


@dataclass
class HealthStatus:
    """Health status for a service or dependency"""
    available: bool
    latency_p99_ms: float
    consecutive_failures: int
    last_check: datetime
    error_rate: float = 0.0


@dataclass
class ModelHealth:
    """Health status for model endpoints"""
    primary: HealthStatus
    fallback: Optional[HealthStatus] = None
    rate_limited: bool = False


@dataclass
class CacheStatus:
    """Cache layer status"""
    available: bool
    hit_rate: float
    entry_count: int
    memory_usage_percent: float


@dataclass
class QueueStatus:
    """Request queue status"""
    depth: int
    max_size: int
    processing_rate_per_second: float
    average_wait_seconds: float


@dataclass
class RequestContext:
    """Context for a single request"""
    request_id: str
    request_payload: Dict[str, Any] = field(default_factory=dict)  # The actual request data
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    subscription_tier: SubscriptionTier = SubscriptionTier.FREE
    route: str = "/"
    method: str = "POST"
    
    # Request attributes
    estimated_tokens: int = 0
    estimated_cost_usd: float = 0.0
    timeout_sla_seconds: int = 10
    elapsed_time_seconds: float = 0.0
    priority: Priority = Priority.NORMAL
    
    # Feature flags
    accept_async: bool = False
    allow_fallback: bool = True
    requires_audit: bool = False
    requires_human_review: bool = False
    feature_flags: Dict[str, bool] = field(default_factory=dict)
    
    # Degradation history (prevent loops)
    degradations_applied: list = field(default_factory=list)
    
    def add_degradation(self, strategy_id: str) -> None:
        """Track applied degradation strategy"""
        self.degradations_applied.append(strategy_id)
    
    def has_degradation(self, strategy_id: str) -> bool:
        """Check if strategy already applied"""
        return strategy_id in self.degradations_applied
    
    def degradation_count(self) -> int:
        """Count of applied strategies"""
        return len(self.degradations_applied)


@dataclass
class SystemSignals:
    """Complete system state snapshot"""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Model health
    model_health: ModelHealth = field(default_factory=lambda: ModelHealth(
        primary=HealthStatus(True, 800, 0, datetime.utcnow(), 0.0),
        fallback=HealthStatus(True, 500, 0, datetime.utcnow(), 0.0)
    ))
    
    # Infrastructure
    cache: CacheStatus = field(default_factory=lambda: CacheStatus(True, 0.0, 0, 0.0))
    queue: QueueStatus = field(default_factory=lambda: QueueStatus(0, 5000, 100.0, 0.0))
    
    # Service health
    service_health: Dict[str, HealthStatus] = field(default_factory=dict)
    
    # Metrics
    ingress_rps: float = 0.0
    capacity_rps: float = 1000.0
    
    # Feature availability
    features_available: Set[str] = field(default_factory=set)
    plugins_available: Set[str] = field(default_factory=set)
    
    # Auth/Audit
    auth_service_available: bool = True
    audit_service_available: bool = True
    
    def is_overloaded(self, threshold: float = 1.0) -> bool:
        """Check if system is overloaded"""
        return self.ingress_rps > (self.capacity_rps * threshold)
    
    def queue_utilization(self) -> float:
        """Queue utilization ratio [0.0, 1.0]"""
        if self.queue.max_size == 0:
            return 0.0
        return min(1.0, self.queue.depth / self.queue.max_size)
    
    def primary_model_available(self) -> bool:
        """Check if primary model is healthy"""
        return self.model_health.primary.available
    
    def fallback_model_available(self) -> bool:
        """Check if fallback model is healthy"""
        return (
            self.model_health.fallback is not None
            and self.model_health.fallback.available
        )
    
    def any_model_available(self) -> bool:
        """Check if any model is available"""
        return self.primary_model_available() or self.fallback_model_available()


class SignalCollector:
    """Collects and aggregates system signals from various sources"""
    
    def __init__(self):
        self._health_cache: Dict[str, HealthStatus] = {}
        self._last_update = datetime.utcnow()
        
        # Default state
        self._model_health = ModelHealth(
            primary=HealthStatus(True, 800, 0, datetime.utcnow(), 0.02),
            fallback=HealthStatus(True, 500, 0, datetime.utcnow(), 0.01),
            rate_limited=False
        )
        self.cache_status = CacheStatus(True, 0.75, 1024, 3600)
        self.queue_status = QueueStatus(True, 0, 100, 1.0)
        self._infrastructure = {
            "cpu_utilization": 0.65,
            "memory_utilization": 0.70,
            "connection_pool_utilization": 0.60
        }
        self._auth_available = True
        self._audit_available = True
    
    def collect(self) -> SystemSignals:
        """Collect current system signals - main entry point"""
        # Calculate ingress RPS from infrastructure metrics
        cpu_util = self._infrastructure.get("cpu_utilization", 0.5)
        ingress_rps = cpu_util * 1000.0  # Estimate RPS from CPU usage
        
        return SystemSignals(
            timestamp=datetime.utcnow(),
            model_health=self._model_health,
            cache=self.cache_status,
            queue=self.queue_status,
            ingress_rps=ingress_rps,
            capacity_rps=1000.0,
            auth_service_available=self._auth_available,
            audit_service_available=self._audit_available
        )
    
    def get_system_state(self) -> SystemSignals:
        """Get current system state snapshot (alias for collect)"""
        return self.collect()
    
    def update_model_health(self, health_data: Dict) -> None:
        """Update model health from external source"""
        if "primary" in health_data:
            self._model_health.primary = health_data["primary"]
        if "fallback" in health_data:
            self._model_health.fallback = health_data["fallback"]
        if "rate_limited" in health_data:
            self._model_health.rate_limited = health_data["rate_limited"]
    
    def update_infrastructure(self, infra_data: Dict) -> None:
        """Update infrastructure metrics"""
        self._infrastructure.update(infra_data)
    
    def update_health(self, service_name: str, status: HealthStatus) -> None:
        """Update health status for a service"""
        self._health_cache[service_name] = status
        self._last_update = datetime.utcnow()
    
    def mark_service_down(self, service_name: str) -> None:
        """Mark a service as unavailable"""
        if service_name in self._health_cache:
            self._health_cache[service_name].available = False
            self._health_cache[service_name].consecutive_failures += 1
    
    def mark_service_up(self, service_name: str) -> None:
        """Mark a service as available"""
        if service_name in self._health_cache:
            self._health_cache[service_name].available = True
            self._health_cache[service_name].consecutive_failures = 0

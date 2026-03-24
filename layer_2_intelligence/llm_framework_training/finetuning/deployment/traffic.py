"""
Traffic Router - Intelligent Request Routing

Routes requests between multiple model versions with:
- Percentage-based splitting
- Sticky sessions
- Header-based routing
- Health-aware routing
"""

import asyncio
import hashlib
import random
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)


class RoutingStrategy(Enum):
    """Traffic routing strategy"""
    PERCENTAGE = "percentage"  # Route by percentage
    STICKY_SESSION = "sticky_session"  # User affinity
    HEADER_BASED = "header_based"  # Route by request header
    WEIGHTED_RANDOM = "weighted_random"  # Weighted random selection
    LEAST_LATENCY = "least_latency"  # Route to fastest model


@dataclass
class TrafficSplit:
    """Traffic split configuration"""
    model_id: str
    percentage: float  # 0.0 to 1.0
    enabled: bool = True
    
    # Health state
    healthy: bool = True
    consecutive_failures: int = 0
    last_health_check: float = field(default_factory=time.time)


@dataclass
class RoutingDecision:
    """Result of routing decision"""
    model_id: str
    routing_strategy: RoutingStrategy
    reason: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class TrafficRouter:
    """
    Routes traffic between multiple model versions.
    
    Features:
    - Percentage-based splitting
    - Health-aware routing (skip unhealthy models)
    - Sticky sessions (user affinity)
    - Gradual ramp-up support
    """
    
    def __init__(
        self,
        strategy: RoutingStrategy = RoutingStrategy.PERCENTAGE,
        enable_health_checks: bool = True
    ):
        self.strategy = strategy
        self.enable_health_checks = enable_health_checks
        
        # Traffic splits
        self.splits: List[TrafficSplit] = []
        
        # Session affinity cache (user_id -> model_id)
        self.session_cache: Dict[str, str] = {}
        
        # Model health tracking
        self.model_latencies: Dict[str, List[float]] = {}
        
        # Metrics
        self.request_counts: Dict[str, int] = {}
        self.error_counts: Dict[str, int] = {}
    
    def configure_splits(self, splits: List[TrafficSplit]):
        """
        Configure traffic splits.
        
        Percentages must sum to 1.0 (or less if remainder goes to default).
        """
        total_percentage = sum(s.percentage for s in splits if s.enabled)
        
        if total_percentage > 1.0:
            raise ValueError(f"Total percentage {total_percentage} exceeds 1.0")
        
        self.splits = splits
        
        logger.info(f"Configured {len(splits)} traffic splits:")
        for split in splits:
            logger.info(
                f"  {split.model_id}: {split.percentage*100:.1f}% "
                f"(enabled={split.enabled}, healthy={split.healthy})"
            )
    
    def update_split_percentage(self, model_id: str, new_percentage: float):
        """Update percentage for specific model"""
        for split in self.splits:
            if split.model_id == model_id:
                old_percentage = split.percentage
                split.percentage = new_percentage
                
                logger.info(
                    f"Updated {model_id} traffic: "
                    f"{old_percentage*100:.1f}% -> {new_percentage*100:.1f}%"
                )
                return
        
        raise ValueError(f"Model {model_id} not found in splits")
    
    def route_request(
        self,
        request_id: str,
        user_id: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> RoutingDecision:
        """
        Route request to appropriate model.
        
        Args:
            request_id: Unique request identifier
            user_id: Optional user ID for sticky sessions
            headers: Optional request headers
            
        Returns:
            RoutingDecision with selected model
        """
        # Filter to enabled and healthy splits
        available_splits = [
            s for s in self.splits
            if s.enabled and (not self.enable_health_checks or s.healthy)
        ]
        
        if not available_splits:
            raise RuntimeError("No healthy models available for routing")
        
        # Apply routing strategy
        if self.strategy == RoutingStrategy.STICKY_SESSION and user_id:
            decision = self._route_sticky_session(user_id, available_splits)
        elif self.strategy == RoutingStrategy.HEADER_BASED and headers:
            decision = self._route_by_header(headers, available_splits)
        elif self.strategy == RoutingStrategy.LEAST_LATENCY:
            decision = self._route_least_latency(available_splits)
        else:
            # Default: percentage-based
            decision = self._route_by_percentage(request_id, available_splits)
        
        # Track request
        self.request_counts[decision.model_id] = (
            self.request_counts.get(decision.model_id, 0) + 1
        )
        
        return decision
    
    def _route_by_percentage(
        self,
        request_id: str,
        splits: List[TrafficSplit]
    ) -> RoutingDecision:
        """Route based on configured percentages"""
        # Use request_id for deterministic routing (helps debugging)
        hash_value = int(hashlib.md5(request_id.encode()).hexdigest(), 16)
        random_value = (hash_value % 10000) / 10000.0  # 0.0 to 1.0
        
        cumulative = 0.0
        for split in splits:
            cumulative += split.percentage
            if random_value < cumulative:
                return RoutingDecision(
                    model_id=split.model_id,
                    routing_strategy=RoutingStrategy.PERCENTAGE,
                    reason=f"Percentage routing: {split.percentage*100:.1f}%",
                    metadata={'percentage': split.percentage}
                )
        
        # Fallback to last split
        last_split = splits[-1]
        return RoutingDecision(
            model_id=last_split.model_id,
            routing_strategy=RoutingStrategy.PERCENTAGE,
            reason="Fallback to last split"
        )
    
    def _route_sticky_session(
        self,
        user_id: str,
        splits: List[TrafficSplit]
    ) -> RoutingDecision:
        """Route with user session affinity"""
        # Check if user already has assignment
        if user_id in self.session_cache:
            assigned_model = self.session_cache[user_id]
            
            # Verify model still available
            if any(s.model_id == assigned_model for s in splits):
                return RoutingDecision(
                    model_id=assigned_model,
                    routing_strategy=RoutingStrategy.STICKY_SESSION,
                    reason=f"Sticky session for user {user_id}",
                    metadata={'user_id': user_id}
                )
        
        # New assignment - use percentage-based routing
        decision = self._route_by_percentage(user_id, splits)
        
        # Cache assignment
        self.session_cache[user_id] = decision.model_id
        
        decision.routing_strategy = RoutingStrategy.STICKY_SESSION
        decision.reason = f"New sticky session assignment for user {user_id}"
        decision.metadata['user_id'] = user_id
        
        return decision
    
    def _route_by_header(
        self,
        headers: Dict[str, str],
        splits: List[TrafficSplit]
    ) -> RoutingDecision:
        """Route based on request header"""
        # Check for explicit model selection header
        model_override = headers.get('X-Model-Version')
        
        if model_override:
            for split in splits:
                if split.model_id == model_override:
                    return RoutingDecision(
                        model_id=split.model_id,
                        routing_strategy=RoutingStrategy.HEADER_BASED,
                        reason=f"Header-based routing: X-Model-Version={model_override}",
                        metadata={'header': model_override}
                    )
        
        # Fallback to percentage
        return self._route_by_percentage(
            headers.get('X-Request-ID', 'unknown'),
            splits
        )
    
    def _route_least_latency(
        self,
        splits: List[TrafficSplit]
    ) -> RoutingDecision:
        """Route to model with lowest latency"""
        # Find model with best P50 latency
        best_model = None
        best_latency = float('inf')
        
        for split in splits:
            latencies = self.model_latencies.get(split.model_id, [])
            
            if latencies:
                import numpy as np
                p50 = np.percentile(latencies, 50)
                
                if p50 < best_latency:
                    best_latency = p50
                    best_model = split.model_id
        
        # If no latency data, fallback to percentage
        if best_model is None:
            return self._route_by_percentage('fallback', splits)
        
        return RoutingDecision(
            model_id=best_model,
            routing_strategy=RoutingStrategy.LEAST_LATENCY,
            reason=f"Lowest latency: {best_latency:.0f}ms P50",
            metadata={'latency_p50': best_latency}
        )
    
    def record_latency(self, model_id: str, latency_ms: float):
        """Record latency sample for model"""
        if model_id not in self.model_latencies:
            self.model_latencies[model_id] = []
        
        self.model_latencies[model_id].append(latency_ms)
        
        # Keep only recent samples (last 1000)
        if len(self.model_latencies[model_id]) > 1000:
            self.model_latencies[model_id] = self.model_latencies[model_id][-1000:]
    
    def record_error(self, model_id: str):
        """Record error for model"""
        self.error_counts[model_id] = self.error_counts.get(model_id, 0) + 1
        
        # Update health status
        for split in self.splits:
            if split.model_id == model_id:
                split.consecutive_failures += 1
                
                # Mark unhealthy after 5 consecutive failures
                if split.consecutive_failures >= 5:
                    split.healthy = False
                    logger.warning(
                        f"Model {model_id} marked unhealthy after "
                        f"{split.consecutive_failures} consecutive failures"
                    )
                
                break
    
    def record_success(self, model_id: str):
        """Record successful request for model"""
        for split in self.splits:
            if split.model_id == model_id:
                split.consecutive_failures = 0
                
                # Restore health
                if not split.healthy:
                    split.healthy = True
                    logger.info(f"Model {model_id} restored to healthy state")
                
                break
    
    def get_traffic_distribution(self) -> Dict[str, float]:
        """Get actual traffic distribution"""
        total_requests = sum(self.request_counts.values())
        
        if total_requests == 0:
            return {}
        
        return {
            model_id: count / total_requests
            for model_id, count in self.request_counts.items()
        }
    
    def get_error_rates(self) -> Dict[str, float]:
        """Get error rates per model"""
        error_rates = {}
        
        for model_id in self.request_counts.keys():
            requests = self.request_counts.get(model_id, 0)
            errors = self.error_counts.get(model_id, 0)
            
            error_rates[model_id] = errors / requests if requests > 0 else 0.0
        
        return error_rates
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get comprehensive routing metrics"""
        import numpy as np
        
        summary = {
            'total_requests': sum(self.request_counts.values()),
            'traffic_distribution': self.get_traffic_distribution(),
            'error_rates': self.get_error_rates(),
            'models': {}
        }
        
        for split in self.splits:
            model_id = split.model_id
            latencies = self.model_latencies.get(model_id, [])
            
            model_metrics = {
                'configured_percentage': split.percentage,
                'actual_percentage': self.get_traffic_distribution().get(model_id, 0.0),
                'enabled': split.enabled,
                'healthy': split.healthy,
                'requests': self.request_counts.get(model_id, 0),
                'errors': self.error_counts.get(model_id, 0),
                'error_rate': self.get_error_rates().get(model_id, 0.0)
            }
            
            if latencies:
                model_metrics['latency_p50'] = np.percentile(latencies, 50)
                model_metrics['latency_p90'] = np.percentile(latencies, 90)
                model_metrics['latency_p99'] = np.percentile(latencies, 99)
            
            summary['models'][model_id] = model_metrics
        
        return summary


class GradualRampController:
    """
    Controls gradual traffic ramp-up for canary deployments.
    
    Automatically increases traffic percentage based on health.
    """
    
    def __init__(
        self,
        router: TrafficRouter,
        canary_model_id: str,
        baseline_model_id: str,
        phases: List[float]  # E.g., [0.05, 0.10, 0.25, 0.50, 1.0]
    ):
        self.router = router
        self.canary_model_id = canary_model_id
        self.baseline_model_id = baseline_model_id
        self.phases = phases
        self.current_phase = 0
    
    async def advance_phase(self) -> bool:
        """
        Advance to next traffic phase.
        
        Returns True if advanced, False if already at final phase.
        """
        if self.current_phase >= len(self.phases) - 1:
            logger.info("Already at final phase")
            return False
        
        self.current_phase += 1
        new_percentage = self.phases[self.current_phase]
        
        # Update traffic split
        self.router.update_split_percentage(self.canary_model_id, new_percentage)
        self.router.update_split_percentage(
            self.baseline_model_id,
            1.0 - new_percentage
        )
        
        logger.info(
            f"Advanced to phase {self.current_phase + 1}/{len(self.phases)}: "
            f"{new_percentage*100:.0f}% canary traffic"
        )
        
        return True
    
    async def rollback_phase(self):
        """Rollback to previous phase"""
        if self.current_phase == 0:
            logger.warning("Already at phase 0, cannot rollback further")
            return
        
        self.current_phase -= 1
        new_percentage = self.phases[self.current_phase]
        
        self.router.update_split_percentage(self.canary_model_id, new_percentage)
        self.router.update_split_percentage(
            self.baseline_model_id,
            1.0 - new_percentage
        )
        
        logger.warning(
            f"Rolled back to phase {self.current_phase + 1}/{len(self.phases)}: "
            f"{new_percentage*100:.0f}% canary traffic"
        )
    
    def get_current_phase(self) -> Dict[str, Any]:
        """Get current phase information"""
        return {
            'phase': self.current_phase + 1,
            'total_phases': len(self.phases),
            'canary_percentage': self.phases[self.current_phase],
            'baseline_percentage': 1.0 - self.phases[self.current_phase],
            'is_final': self.current_phase == len(self.phases) - 1
        }

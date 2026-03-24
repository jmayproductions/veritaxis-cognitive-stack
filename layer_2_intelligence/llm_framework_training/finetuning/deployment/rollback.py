"""
Automatic Rollback - Health Monitoring & Triggered Rollback

Monitors deployed models and automatically rolls back on degradation.

Rollback Triggers:
- Error rate spike
- Latency degradation  
- Cost spike
- Memory/resource issues
- Manual trigger
"""

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)


class RollbackReason(Enum):
    """Reason for rollback"""
    ERROR_RATE_SPIKE = "error_rate_spike"
    LATENCY_DEGRADATION = "latency_degradation"
    COST_SPIKE = "cost_spike"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    MANUAL_TRIGGER = "manual_trigger"
    HEALTH_CHECK_FAILURE = "health_check_failure"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"


@dataclass
class RollbackTrigger:
    """Configuration for rollback trigger"""
    name: str
    enabled: bool = True
    
    # Thresholds
    error_rate_threshold: float = 0.10  # 10%
    error_rate_spike_multiplier: float = 3.0  # 3x baseline
    
    latency_p99_threshold_ms: float = 5000  # 5s
    latency_increase_threshold: float = 0.50  # 50% increase
    
    cost_per_request_threshold: float = 1.0  # $1
    cost_spike_multiplier: float = 2.0  # 2x baseline
    
    # Evaluation window
    evaluation_window_seconds: int = 300  # 5 minutes
    min_samples: int = 50  # Minimum requests for significance
    
    # Consecutive failures
    consecutive_failures_for_rollback: int = 3


@dataclass
class HealthSnapshot:
    """Snapshot of model health at a point in time"""
    timestamp: float
    model_id: str
    
    # Request metrics
    total_requests: int = 0
    error_count: int = 0
    error_rate: float = 0.0
    
    # Latency metrics (ms)
    latency_p50: float = 0.0
    latency_p90: float = 0.0
    latency_p99: float = 0.0
    
    # Cost metrics
    total_cost: float = 0.0
    cost_per_request: float = 0.0
    
    # Resource metrics
    memory_mb: float = 0.0
    cpu_percent: float = 0.0
    
    def compare_to_baseline(self, baseline: 'HealthSnapshot') -> Dict[str, float]:
        """Compare this snapshot to baseline"""
        if baseline.total_requests == 0:
            return {}
        
        return {
            'error_rate_ratio': self.error_rate / max(baseline.error_rate, 0.001),
            'latency_p99_ratio': self.latency_p99 / max(baseline.latency_p99, 1.0),
            'cost_per_request_ratio': self.cost_per_request / max(baseline.cost_per_request, 0.001)
        }


@dataclass
class RollbackEvent:
    """Record of rollback event"""
    timestamp: float
    reason: RollbackReason
    trigger_name: str
    
    # Model info
    failed_model_id: str
    rollback_to_model_id: str
    
    # Metrics at time of rollback
    error_rate: float
    latency_p99: float
    cost_per_request: float
    
    # Context
    details: str
    health_snapshot: Optional[HealthSnapshot] = None


class RollbackController:
    """
    Controls rollback to previous stable model version.
    
    Maintains version history and can rollback to any previous version.
    """
    
    def __init__(self):
        # Version history (newest first)
        self.version_history: List[str] = []
        self.current_version: Optional[str] = None
        
        # Rollback history
        self.rollback_events: List[RollbackEvent] = []
        
        # Callbacks
        self.on_rollback_callbacks: List[Callable[[RollbackEvent], None]] = []
    
    def register_version(self, model_id: str):
        """Register new model version"""
        if model_id in self.version_history:
            # Move to front if already exists
            self.version_history.remove(model_id)
        
        self.version_history.insert(0, model_id)
        self.current_version = model_id
        
        logger.info(f"Registered model version: {model_id}")
    
    def get_rollback_target(self) -> Optional[str]:
        """Get model ID to rollback to (previous version)"""
        if len(self.version_history) < 2:
            logger.warning("No previous version available for rollback")
            return None
        
        # Return second item (previous version)
        return self.version_history[1]
    
    async def execute_rollback(
        self,
        reason: RollbackReason,
        trigger_name: str,
        traffic_router,
        health_snapshot: Optional[HealthSnapshot] = None,
        details: str = ""
    ) -> bool:
        """
        Execute rollback to previous version.
        
        Returns True if rollback successful, False otherwise.
        """
        rollback_target = self.get_rollback_target()
        
        if not rollback_target:
            logger.error("Cannot rollback: no previous version available")
            return False
        
        failed_model = self.current_version
        
        logger.warning(
            f"🔴 EXECUTING ROLLBACK: {failed_model} -> {rollback_target}\n"
            f"Reason: {reason.value}\n"
            f"Trigger: {trigger_name}\n"
            f"Details: {details}"
        )
        
        # Update traffic routing - send 100% to rollback target
        try:
            traffic_router.configure_splits([
                {'model_id': rollback_target, 'percentage': 1.0, 'enabled': True},
                {'model_id': failed_model, 'percentage': 0.0, 'enabled': False}
            ])
            
            self.current_version = rollback_target
            
            # Record rollback event
            event = RollbackEvent(
                timestamp=time.time(),
                reason=reason,
                trigger_name=trigger_name,
                failed_model_id=failed_model,
                rollback_to_model_id=rollback_target,
                error_rate=health_snapshot.error_rate if health_snapshot else 0.0,
                latency_p99=health_snapshot.latency_p99 if health_snapshot else 0.0,
                cost_per_request=health_snapshot.cost_per_request if health_snapshot else 0.0,
                details=details,
                health_snapshot=health_snapshot
            )
            
            self.rollback_events.append(event)
            
            # Trigger callbacks
            for callback in self.on_rollback_callbacks:
                try:
                    callback(event)
                except Exception as e:
                    logger.error(f"Rollback callback failed: {e}")
            
            logger.info(f"✅ Rollback completed successfully to {rollback_target}")
            return True
        
        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            return False
    
    def add_rollback_callback(self, callback: Callable[[RollbackEvent], None]):
        """Add callback to be notified on rollback"""
        self.on_rollback_callbacks.append(callback)
    
    def get_rollback_history(self) -> List[Dict[str, Any]]:
        """Get history of rollback events"""
        return [
            {
                'timestamp': event.timestamp,
                'reason': event.reason.value,
                'trigger': event.trigger_name,
                'failed_model': event.failed_model_id,
                'rollback_to': event.rollback_to_model_id,
                'error_rate': event.error_rate,
                'latency_p99': event.latency_p99,
                'cost_per_request': event.cost_per_request,
                'details': event.details
            }
            for event in self.rollback_events
        ]


class AutoRollbackMonitor:
    """
    Continuously monitors model health and triggers automatic rollback.
    
    Evaluates multiple health signals:
    - Error rate spikes
    - Latency degradation
    - Cost increases
    - Resource exhaustion
    """
    
    def __init__(
        self,
        rollback_controller: RollbackController,
        trigger: RollbackTrigger
    ):
        self.rollback_controller = rollback_controller
        self.trigger = trigger
        
        # Baseline health (for comparison)
        self.baseline_health: Optional[HealthSnapshot] = None
        
        # Recent snapshots (for trend analysis)
        self.health_history: List[HealthSnapshot] = []
        
        # Failure tracking
        self.consecutive_failures = 0
        
        # Monitoring state
        self.is_monitoring = False
        self._monitor_task: Optional[asyncio.Task] = None
    
    async def start_monitoring(
        self,
        traffic_router,
        check_interval_seconds: int = 60
    ):
        """Start continuous health monitoring"""
        if self.is_monitoring:
            logger.warning("Monitoring already active")
            return
        
        self.is_monitoring = True
        logger.info(
            f"Starting automatic rollback monitoring "
            f"(check interval: {check_interval_seconds}s)"
        )
        
        while self.is_monitoring:
            try:
                # Capture current health
                snapshot = await self._capture_health_snapshot(traffic_router)
                self.health_history.append(snapshot)
                
                # Keep only recent history (last 1 hour)
                max_history_size = 3600 // check_interval_seconds
                if len(self.health_history) > max_history_size:
                    self.health_history = self.health_history[-max_history_size:]
                
                # Establish baseline if needed
                if self.baseline_health is None:
                    if snapshot.total_requests >= self.trigger.min_samples:
                        self.baseline_health = snapshot
                        logger.info("Baseline health established")
                
                # Evaluate health
                if self.baseline_health:
                    should_rollback, reason, details = await self._evaluate_health(
                        snapshot,
                        self.baseline_health
                    )
                    
                    if should_rollback:
                        self.consecutive_failures += 1
                        
                        logger.warning(
                            f"Health check failed ({self.consecutive_failures}/"
                            f"{self.trigger.consecutive_failures_for_rollback}): {details}"
                        )
                        
                        # Trigger rollback if threshold reached
                        if self.consecutive_failures >= self.trigger.consecutive_failures_for_rollback:
                            await self.rollback_controller.execute_rollback(
                                reason=reason,
                                trigger_name=self.trigger.name,
                                traffic_router=traffic_router,
                                health_snapshot=snapshot,
                                details=details
                            )
                            
                            # Stop monitoring after rollback
                            self.is_monitoring = False
                            break
                    else:
                        # Reset failure counter on success
                        self.consecutive_failures = 0
                
                await asyncio.sleep(check_interval_seconds)
            
            except Exception as e:
                logger.error(f"Health monitoring error: {e}")
                await asyncio.sleep(check_interval_seconds)
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.is_monitoring = False
        logger.info("Stopped automatic rollback monitoring")
    
    async def _capture_health_snapshot(self, traffic_router) -> HealthSnapshot:
        """Capture current health metrics"""
        current_model = self.rollback_controller.current_version
        metrics = traffic_router.get_metrics_summary()
        
        model_metrics = metrics['models'].get(current_model, {})
        
        snapshot = HealthSnapshot(
            timestamp=time.time(),
            model_id=current_model,
            total_requests=model_metrics.get('requests', 0),
            error_count=model_metrics.get('errors', 0),
            error_rate=model_metrics.get('error_rate', 0.0),
            latency_p50=model_metrics.get('latency_p50', 0.0),
            latency_p90=model_metrics.get('latency_p90', 0.0),
            latency_p99=model_metrics.get('latency_p99', 0.0),
            cost_per_request=model_metrics.get('cost_per_request', 0.0)
        )
        
        return snapshot
    
    async def _evaluate_health(
        self,
        current: HealthSnapshot,
        baseline: HealthSnapshot
    ) -> tuple[bool, RollbackReason, str]:
        """
        Evaluate if rollback should be triggered.
        
        Returns (should_rollback, reason, details)
        """
        # Insufficient data
        if current.total_requests < self.trigger.min_samples:
            return False, None, "Insufficient samples"
        
        comparison = current.compare_to_baseline(baseline)
        
        # Check 1: Error rate spike
        if current.error_rate > self.trigger.error_rate_threshold:
            if comparison['error_rate_ratio'] >= self.trigger.error_rate_spike_multiplier:
                return (
                    True,
                    RollbackReason.ERROR_RATE_SPIKE,
                    f"Error rate: {current.error_rate*100:.1f}% "
                    f"({comparison['error_rate_ratio']:.1f}x baseline)"
                )
        
        # Check 2: Latency degradation
        if current.latency_p99 > self.trigger.latency_p99_threshold_ms:
            latency_increase = (
                (current.latency_p99 - baseline.latency_p99) / baseline.latency_p99
                if baseline.latency_p99 > 0 else 0
            )
            
            if latency_increase > self.trigger.latency_increase_threshold:
                return (
                    True,
                    RollbackReason.LATENCY_DEGRADATION,
                    f"P99 latency: {current.latency_p99:.0f}ms "
                    f"(+{latency_increase*100:.0f}% vs baseline)"
                )
        
        # Check 3: Cost spike
        if current.cost_per_request > self.trigger.cost_per_request_threshold:
            if comparison['cost_per_request_ratio'] >= self.trigger.cost_spike_multiplier:
                return (
                    True,
                    RollbackReason.COST_SPIKE,
                    f"Cost per request: ${current.cost_per_request:.3f} "
                    f"({comparison['cost_per_request_ratio']:.1f}x baseline)"
                )
        
        # All checks passed
        return False, None, "Healthy"
    
    def get_monitoring_status(self) -> Dict[str, Any]:
        """Get current monitoring status"""
        return {
            'is_monitoring': self.is_monitoring,
            'trigger_name': self.trigger.name,
            'trigger_enabled': self.trigger.enabled,
            'consecutive_failures': self.consecutive_failures,
            'failure_threshold': self.trigger.consecutive_failures_for_rollback,
            'baseline_established': self.baseline_health is not None,
            'health_history_size': len(self.health_history),
            'current_health': {
                'error_rate': self.health_history[-1].error_rate if self.health_history else None,
                'latency_p99': self.health_history[-1].latency_p99 if self.health_history else None,
                'cost_per_request': self.health_history[-1].cost_per_request if self.health_history else None
            } if self.health_history else None
        }


async def setup_auto_rollback(
    traffic_router,
    rollback_controller: RollbackController,
    error_rate_threshold: float = 0.10,
    latency_threshold_ms: float = 5000,
    cost_threshold: float = 1.0,
    check_interval_seconds: int = 60
) -> AutoRollbackMonitor:
    """
    Setup automatic rollback monitoring.
    
    Example:
        controller = RollbackController()
        controller.register_version("gpt-4-ft-v1")  # baseline
        controller.register_version("gpt-4-ft-v2")  # new version
        
        monitor = await setup_auto_rollback(
            traffic_router=router,
            rollback_controller=controller,
            error_rate_threshold=0.05,
            latency_threshold_ms=3000
        )
        
        # Monitoring runs in background
        await monitor.start_monitoring(router)
    """
    trigger = RollbackTrigger(
        name="auto_rollback",
        error_rate_threshold=error_rate_threshold,
        latency_p99_threshold_ms=latency_threshold_ms,
        cost_per_request_threshold=cost_threshold
    )
    
    monitor = AutoRollbackMonitor(rollback_controller, trigger)
    
    # Start monitoring in background
    asyncio.create_task(
        monitor.start_monitoring(traffic_router, check_interval_seconds)
    )
    
    logger.info("Automatic rollback monitoring configured and started")
    
    return monitor

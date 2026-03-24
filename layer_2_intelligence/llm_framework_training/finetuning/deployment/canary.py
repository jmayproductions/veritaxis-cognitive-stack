"""
Canary Deployment - Progressive Traffic Ramping

Gradually increases traffic to new model with automatic rollback on degradation.

Features:
- Progressive traffic phases (5% → 10% → 25% → 50% → 100%)
- Per-phase health monitoring
- Automatic advancement/rollback
- Configurable success criteria
"""

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)


class CanaryPhaseStatus(Enum):
    """Status of canary phase"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    MONITORING = "monitoring"
    PASSED = "passed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


@dataclass
class CanaryPhase:
    """Single phase of canary deployment"""
    phase_number: int
    traffic_percentage: float
    duration_minutes: int
    
    # Health thresholds
    max_error_rate: float = 0.05  # 5%
    max_latency_increase: float = 0.20  # 20%
    min_request_count: int = 100  # Minimum requests for statistical significance
    
    # State
    status: CanaryPhaseStatus = CanaryPhaseStatus.PENDING
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    
    # Metrics
    request_count: int = 0
    error_count: int = 0
    avg_latency_ms: float = 0.0
    
    # Health checks
    health_checks_passed: int = 0
    health_checks_failed: int = 0


@dataclass
class CanaryConfig:
    """Configuration for canary deployment"""
    canary_model_id: str
    baseline_model_id: str
    
    # Traffic ramp schedule
    phases: List[CanaryPhase] = field(default_factory=lambda: [
        CanaryPhase(1, 0.05, 5),   # 5% for 5min
        CanaryPhase(2, 0.10, 10),  # 10% for 10min
        CanaryPhase(3, 0.25, 15),  # 25% for 15min
        CanaryPhase(4, 0.50, 20),  # 50% for 20min
        CanaryPhase(5, 1.00, 30),  # 100% for 30min (soak test)
    ])
    
    # Monitoring
    health_check_interval_seconds: int = 30
    auto_advance: bool = True  # Auto-advance on success
    auto_rollback: bool = True  # Auto-rollback on failure
    
    # Rollback settings
    consecutive_failures_for_rollback: int = 3
    
    # Callbacks
    on_phase_start: Optional[Callable[[CanaryPhase], None]] = None
    on_phase_complete: Optional[Callable[[CanaryPhase], None]] = None
    on_phase_failed: Optional[Callable[[CanaryPhase, str], None]] = None
    on_rollback: Optional[Callable[[str], None]] = None
    on_completion: Optional[Callable[[], None]] = None


@dataclass
class CanaryMetrics:
    """Metrics tracked during canary"""
    # Canary model
    canary_requests: int = 0
    canary_errors: int = 0
    canary_avg_latency: float = 0.0
    canary_p99_latency: float = 0.0
    
    # Baseline model
    baseline_requests: int = 0
    baseline_errors: int = 0
    baseline_avg_latency: float = 0.0
    baseline_p99_latency: float = 0.0
    
    # Comparisons
    error_rate_delta: float = 0.0  # Canary - Baseline
    latency_increase_pct: float = 0.0  # (Canary - Baseline) / Baseline
    
    def compute_health_status(self, phase: CanaryPhase) -> Dict[str, bool]:
        """Compute health checks"""
        checks = {}
        
        # Check 1: Sufficient data
        checks['sufficient_data'] = self.canary_requests >= phase.min_request_count
        
        # Check 2: Error rate
        canary_error_rate = (
            self.canary_errors / self.canary_requests
            if self.canary_requests > 0 else 0.0
        )
        baseline_error_rate = (
            self.baseline_errors / self.baseline_requests
            if self.baseline_requests > 0 else 0.0
        )
        self.error_rate_delta = canary_error_rate - baseline_error_rate
        checks['error_rate_ok'] = self.error_rate_delta <= phase.max_error_rate
        
        # Check 3: Latency
        if self.baseline_avg_latency > 0:
            self.latency_increase_pct = (
                (self.canary_avg_latency - self.baseline_avg_latency) /
                self.baseline_avg_latency
            )
            checks['latency_ok'] = self.latency_increase_pct <= phase.max_latency_increase
        else:
            checks['latency_ok'] = True  # No baseline to compare
        
        return checks


class CanaryDeployment:
    """
    Manages canary deployment with progressive traffic ramping.
    
    Workflow:
    1. Start at Phase 1 (5% traffic to canary)
    2. Monitor health for phase duration
    3. If healthy, advance to next phase
    4. If unhealthy, rollback to baseline
    5. Repeat until 100% or failure
    """
    
    def __init__(self, config: CanaryConfig):
        self.config = config
        self.current_phase_idx = 0
        self.is_running = False
        self.is_completed = False
        self.is_rolled_back = False
        
        # Metrics
        self.metrics = CanaryMetrics()
        
        # Task handles
        self._monitor_task: Optional[asyncio.Task] = None
    
    async def start(self, traffic_router):
        """
        Start canary deployment.
        
        Args:
            traffic_router: TrafficRouter instance to control traffic
        """
        if self.is_running:
            raise RuntimeError("Canary deployment already running")
        
        self.is_running = True
        self.traffic_router = traffic_router
        
        logger.info(
            f"Starting canary deployment: {self.config.canary_model_id} "
            f"with {len(self.config.phases)} phases"
        )
        
        try:
            # Execute phases sequentially
            for phase_idx, phase in enumerate(self.config.phases):
                self.current_phase_idx = phase_idx
                
                success = await self._execute_phase(phase)
                
                if not success:
                    logger.error(f"Phase {phase.phase_number} failed")
                    
                    if self.config.auto_rollback:
                        await self._rollback("Phase health checks failed")
                    
                    break
                
                # Check if this was the last phase
                if phase_idx == len(self.config.phases) - 1:
                    self.is_completed = True
                    logger.info("🎉 Canary deployment completed successfully!")
                    
                    if self.config.on_completion:
                        self.config.on_completion()
                    
                    break
        
        finally:
            self.is_running = False
    
    async def _execute_phase(self, phase: CanaryPhase) -> bool:
        """
        Execute single canary phase.
        
        Returns True if phase passed, False if failed.
        """
        phase.status = CanaryPhaseStatus.IN_PROGRESS
        phase.start_time = time.time()
        
        logger.info(
            f"📊 Starting Phase {phase.phase_number}: "
            f"{phase.traffic_percentage*100:.0f}% traffic for {phase.duration_minutes}min"
        )
        
        # Update traffic split
        self.traffic_router.configure_splits([
            {'model_id': self.config.canary_model_id, 'percentage': phase.traffic_percentage},
            {'model_id': self.config.baseline_model_id, 'percentage': 1.0 - phase.traffic_percentage}
        ])
        
        # Callback
        if self.config.on_phase_start:
            self.config.on_phase_start(phase)
        
        # Monitor for phase duration
        phase.status = CanaryPhaseStatus.MONITORING
        phase_duration_seconds = phase.duration_minutes * 60
        elapsed = 0
        
        consecutive_failures = 0
        
        while elapsed < phase_duration_seconds:
            await asyncio.sleep(self.config.health_check_interval_seconds)
            elapsed += self.config.health_check_interval_seconds
            
            # Perform health check
            health_status = await self._check_health(phase)
            
            if health_status['overall_healthy']:
                phase.health_checks_passed += 1
                consecutive_failures = 0
                logger.info(
                    f"✅ Phase {phase.phase_number} health check passed "
                    f"({elapsed}/{phase_duration_seconds}s elapsed)"
                )
            else:
                phase.health_checks_failed += 1
                consecutive_failures += 1
                logger.warning(
                    f"❌ Phase {phase.phase_number} health check failed: "
                    f"{health_status['failure_reason']} "
                    f"({consecutive_failures}/{self.config.consecutive_failures_for_rollback})"
                )
                
                # Check for rollback condition
                if consecutive_failures >= self.config.consecutive_failures_for_rollback:
                    phase.status = CanaryPhaseStatus.FAILED
                    phase.end_time = time.time()
                    
                    if self.config.on_phase_failed:
                        self.config.on_phase_failed(phase, health_status['failure_reason'])
                    
                    return False
        
        # Phase completed successfully
        phase.status = CanaryPhaseStatus.PASSED
        phase.end_time = time.time()
        
        logger.info(
            f"✅ Phase {phase.phase_number} completed successfully "
            f"({phase.health_checks_passed} health checks passed, "
            f"{phase.health_checks_failed} failed)"
        )
        
        if self.config.on_phase_complete:
            self.config.on_phase_complete(phase)
        
        return True
    
    async def _check_health(self, phase: CanaryPhase) -> Dict[str, Any]:
        """
        Check health of canary model vs baseline.
        
        Returns health status with pass/fail and reasons.
        """
        # Collect metrics from traffic router
        metrics_summary = self.traffic_router.get_metrics_summary()
        
        canary_metrics = metrics_summary['models'].get(self.config.canary_model_id, {})
        baseline_metrics = metrics_summary['models'].get(self.config.baseline_model_id, {})
        
        # Update our metrics
        self.metrics.canary_requests = canary_metrics.get('requests', 0)
        self.metrics.canary_errors = canary_metrics.get('errors', 0)
        self.metrics.canary_avg_latency = canary_metrics.get('latency_p50', 0.0)
        self.metrics.canary_p99_latency = canary_metrics.get('latency_p99', 0.0)
        
        self.metrics.baseline_requests = baseline_metrics.get('requests', 0)
        self.metrics.baseline_errors = baseline_metrics.get('errors', 0)
        self.metrics.baseline_avg_latency = baseline_metrics.get('latency_p50', 0.0)
        self.metrics.baseline_p99_latency = baseline_metrics.get('latency_p99', 0.0)
        
        # Compute health checks
        health_checks = self.metrics.compute_health_status(phase)
        
        # Determine overall health
        overall_healthy = all(health_checks.values())
        
        failure_reasons = []
        if not health_checks['sufficient_data']:
            failure_reasons.append(
                f"Insufficient data: {self.metrics.canary_requests} < {phase.min_request_count}"
            )
        if not health_checks['error_rate_ok']:
            failure_reasons.append(
                f"Error rate too high: +{self.metrics.error_rate_delta*100:.1f}% "
                f"(max: {phase.max_error_rate*100:.0f}%)"
            )
        if not health_checks['latency_ok']:
            failure_reasons.append(
                f"Latency increase too high: +{self.metrics.latency_increase_pct*100:.1f}% "
                f"(max: {phase.max_latency_increase*100:.0f}%)"
            )
        
        return {
            'overall_healthy': overall_healthy,
            'checks': health_checks,
            'failure_reason': '; '.join(failure_reasons) if failure_reasons else None,
            'metrics': {
                'canary_error_rate': self.metrics.canary_errors / max(self.metrics.canary_requests, 1),
                'baseline_error_rate': self.metrics.baseline_errors / max(self.metrics.baseline_requests, 1),
                'error_rate_delta': self.metrics.error_rate_delta,
                'latency_increase_pct': self.metrics.latency_increase_pct
            }
        }
    
    async def _rollback(self, reason: str):
        """Rollback canary deployment"""
        self.is_rolled_back = True
        
        logger.error(f"🔴 ROLLBACK triggered: {reason}")
        
        # Route 100% traffic back to baseline
        self.traffic_router.configure_splits([
            {'model_id': self.config.baseline_model_id, 'percentage': 1.0},
            {'model_id': self.config.canary_model_id, 'percentage': 0.0}
        ])
        
        # Mark current phase as rolled back
        if self.current_phase_idx < len(self.config.phases):
            current_phase = self.config.phases[self.current_phase_idx]
            current_phase.status = CanaryPhaseStatus.ROLLED_BACK
        
        # Callback
        if self.config.on_rollback:
            self.config.on_rollback(reason)
        
        logger.info("Rollback complete: 100% traffic to baseline")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current deployment status"""
        current_phase = (
            self.config.phases[self.current_phase_idx]
            if self.current_phase_idx < len(self.config.phases)
            else None
        )
        
        return {
            'is_running': self.is_running,
            'is_completed': self.is_completed,
            'is_rolled_back': self.is_rolled_back,
            'current_phase': {
                'number': current_phase.phase_number,
                'status': current_phase.status.value,
                'traffic_percentage': current_phase.traffic_percentage,
                'duration_minutes': current_phase.duration_minutes,
                'health_checks_passed': current_phase.health_checks_passed,
                'health_checks_failed': current_phase.health_checks_failed
            } if current_phase else None,
            'phases': [
                {
                    'number': phase.phase_number,
                    'status': phase.status.value,
                    'traffic_percentage': phase.traffic_percentage,
                    'duration_minutes': phase.duration_minutes
                }
                for phase in self.config.phases
            ],
            'metrics': {
                'canary': {
                    'requests': self.metrics.canary_requests,
                    'errors': self.metrics.canary_errors,
                    'error_rate': self.metrics.canary_errors / max(self.metrics.canary_requests, 1),
                    'avg_latency_ms': self.metrics.canary_avg_latency
                },
                'baseline': {
                    'requests': self.metrics.baseline_requests,
                    'errors': self.metrics.baseline_errors,
                    'error_rate': self.metrics.baseline_errors / max(self.metrics.baseline_requests, 1),
                    'avg_latency_ms': self.metrics.baseline_avg_latency
                },
                'comparison': {
                    'error_rate_delta': self.metrics.error_rate_delta,
                    'latency_increase_pct': self.metrics.latency_increase_pct
                }
            }
        }


async def run_canary_deployment(
    canary_model_id: str,
    baseline_model_id: str,
    traffic_router,
    phases: Optional[List[CanaryPhase]] = None,
    auto_advance: bool = True,
    auto_rollback: bool = True
) -> CanaryDeployment:
    """
    Convenience function to run canary deployment.
    
    Example:
        deployment = await run_canary_deployment(
            canary_model_id="gpt-4-ft-v2",
            baseline_model_id="gpt-4-ft-v1",
            traffic_router=router
        )
    """
    config = CanaryConfig(
        canary_model_id=canary_model_id,
        baseline_model_id=baseline_model_id,
        phases=phases,
        auto_advance=auto_advance,
        auto_rollback=auto_rollback
    )
    
    deployment = CanaryDeployment(config)
    await deployment.start(traffic_router)
    
    return deployment

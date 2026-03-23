"""
Core Deployment Module - Orchestrates deployment and serving.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
import logging

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for deployment"""
            def __init__(self):
                pass


class DeploymentStrategy(Enum):
    """Deployment strategies."""
    BLUE_GREEN = "blue_green"
    CANARY = "canary"
    ROLLING = "rolling"
    SHADOW = "shadow"
    A_B_TEST = "a_b_test"


class ServingMode(Enum):
    """Model serving modes."""
    BATCH = "batch"
    ONLINE = "online"
    STREAMING = "streaming"
    ASYNC = "async"


class HealthStatus(Enum):
    """Service health status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class ScalingPolicy(Enum):
    """Auto-scaling policies."""
    FIXED = "fixed"
    CPU_BASED = "cpu_based"
    REQUEST_BASED = "request_based"
    LATENCY_BASED = "latency_based"
    PREDICTIVE = "predictive"


@dataclass
class DeploymentConfig:
    """Deployment configuration."""
    deployment_id: str
    strategy: DeploymentStrategy
    serving_mode: ServingMode
    replicas: int
    min_replicas: int
    max_replicas: int
    scaling_policy: ScalingPolicy
    health_check_interval_sec: int
    timeout_sec: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'deployment_id': self.deployment_id,
            'strategy': self.strategy.value,
            'serving_mode': self.serving_mode.value,
            'replicas': self.replicas,
            'scaling_policy': self.scaling_policy.value
        }


@dataclass
class HealthCheck:
    """Health check result."""
    timestamp: datetime
    status: HealthStatus
    endpoint: str
    response_time_ms: float
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'timestamp': self.timestamp.isoformat(),
            'status': self.status.value,
            'endpoint': self.endpoint,
            'response_time_ms': self.response_time_ms,
            'error_message': self.error_message
        }


class DeploymentModule(BaseModule):
    """
    Comprehensive deployment and serving orchestrator.
    
    Integrates:
    - Multi-strategy deployment (blue-green, canary, rolling)
    - API serving with load balancing
    - Auto-scaling based on metrics
    - Health monitoring
    - Infrastructure management
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.module_name = "Deployment"
        
        # Deployment configuration
        self.deployment_strategy = DeploymentStrategy(
            self.config.get('deployment_strategy', 'rolling')
        )
        self.serving_mode = ServingMode(
            self.config.get('serving_mode', 'online')
        )
        self.initial_replicas = self.config.get('initial_replicas', 2)
        self.min_replicas = self.config.get('min_replicas', 1)
        self.max_replicas = self.config.get('max_replicas', 10)
        
        # Scaling
        self.scaling_policy = ScalingPolicy(
            self.config.get('scaling_policy', 'request_based')
        )
        self.scale_up_threshold = self.config.get('scale_up_threshold', 0.8)
        self.scale_down_threshold = self.config.get('scale_down_threshold', 0.3)
        
        # Health monitoring
        self.health_check_interval = self.config.get('health_check_interval_sec', 30)
        self.unhealthy_threshold = self.config.get('unhealthy_threshold', 3)
        
        # Active deployments
        self.deployments: Dict[str, DeploymentConfig] = {}
        self.health_history: List[HealthCheck] = []
        
        # Statistics
        self.stats = {
            'total_deployments': 0,
            'active_deployments': 0,
            'total_requests_served': 0,
            'total_health_checks': 0,
            'failed_health_checks': 0,
            'auto_scale_events': 0,
            'by_deployment_strategy': {s: 0 for s in DeploymentStrategy},
            'by_serving_mode': {m: 0 for m in ServingMode}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute deployment operation.
        
        Args:
            inputs: Dictionary containing:
                - operation: 'deploy', 'scale', 'health_check', 'rollback'
                - data: Operation-specific data
                
        Returns:
            Dictionary with operation result
        """
        operation = inputs.get('operation', 'deploy')
        data = inputs.get('data', {})
        
        if operation == 'deploy':
            return self._handle_deploy(data)
        elif operation == 'scale':
            return self._handle_scale(data)
        elif operation == 'health_check':
            return self._handle_health_check(data)
        elif operation == 'rollback':
            return self._handle_rollback(data)
        elif operation == 'serve':
            return self._handle_serve(data)
        else:
            return {'error': f'Unknown operation: {operation}'}
    
    def deploy(
        self,
        deployment_id: str,
        strategy: Optional[DeploymentStrategy] = None,
        replicas: Optional[int] = None
    ) -> DeploymentConfig:
        """Deploy a new version."""
        strategy = strategy or self.deployment_strategy
        replicas = replicas or self.initial_replicas
        
        deployment = DeploymentConfig(
            deployment_id=deployment_id,
            strategy=strategy,
            serving_mode=self.serving_mode,
            replicas=replicas,
            min_replicas=self.min_replicas,
            max_replicas=self.max_replicas,
            scaling_policy=self.scaling_policy,
            health_check_interval_sec=self.health_check_interval,
            timeout_sec=self.config.get('timeout_sec', 60)
        )
        
        self.deployments[deployment_id] = deployment
        
        # Update stats
        self.stats['total_deployments'] += 1
        self.stats['active_deployments'] = len(self.deployments)
        self.stats['by_deployment_strategy'][strategy] += 1
        self.stats['by_serving_mode'][self.serving_mode] += 1
        
        self.logger.info(
            f"Deployed {deployment_id} with {strategy.value} strategy, "
            f"{replicas} replicas"
        )
        
        return deployment
    
    def scale(
        self,
        deployment_id: str,
        target_replicas: int,
        reason: str = "manual"
    ) -> Dict[str, Any]:
        """Scale a deployment."""
        if deployment_id not in self.deployments:
            return {'error': f'Deployment {deployment_id} not found'}
        
        deployment = self.deployments[deployment_id]
        old_replicas = deployment.replicas
        
        # Enforce limits
        target_replicas = max(deployment.min_replicas, 
                             min(target_replicas, deployment.max_replicas))
        
        deployment.replicas = target_replicas
        
        self.stats['auto_scale_events'] += 1
        
        self.logger.info(
            f"Scaled {deployment_id} from {old_replicas} to {target_replicas} "
            f"replicas ({reason})"
        )
        
        return {
            'deployment_id': deployment_id,
            'old_replicas': old_replicas,
            'new_replicas': target_replicas,
            'reason': reason
        }
    
    def health_check(self, endpoint: str) -> HealthCheck:
        """Perform health check on endpoint."""
        # Simulate health check
        import random
        
        status = HealthStatus.HEALTHY if random.random() > 0.1 else HealthStatus.DEGRADED
        response_time = random.uniform(10, 100)
        
        check = HealthCheck(
            timestamp=datetime.now(),
            status=status,
            endpoint=endpoint,
            response_time_ms=response_time,
            error_message=None if status == HealthStatus.HEALTHY else "Degraded performance"
        )
        
        self.health_history.append(check)
        
        # Update stats
        self.stats['total_health_checks'] += 1
        if status != HealthStatus.HEALTHY:
            self.stats['failed_health_checks'] += 1
        
        # Maintain history size
        if len(self.health_history) > 1000:
            self.health_history = self.health_history[-1000:]
        
        return check
    
    def auto_scale(self, deployment_id: str, metrics: Dict[str, float]) -> Optional[Dict[str, Any]]:
        """Perform auto-scaling based on metrics."""
        if deployment_id not in self.deployments:
            return None
        
        deployment = self.deployments[deployment_id]
        current_replicas = deployment.replicas
        
        # Determine scaling action based on policy
        if deployment.scaling_policy == ScalingPolicy.REQUEST_BASED:
            request_rate = metrics.get('request_rate', 0)
            capacity = current_replicas * 100  # Assume 100 req/s per replica
            utilization = request_rate / capacity if capacity > 0 else 0
            
            if utilization > self.scale_up_threshold:
                target = min(current_replicas + 1, deployment.max_replicas)
                return self.scale(deployment_id, target, "high_request_rate")
            elif utilization < self.scale_down_threshold and current_replicas > deployment.min_replicas:
                target = max(current_replicas - 1, deployment.min_replicas)
                return self.scale(deployment_id, target, "low_request_rate")
        
        elif deployment.scaling_policy == ScalingPolicy.LATENCY_BASED:
            p95_latency = metrics.get('p95_latency_ms', 0)
            target_latency = 200  # 200ms target
            
            if p95_latency > target_latency * 1.5:
                target = min(current_replicas + 1, deployment.max_replicas)
                return self.scale(deployment_id, target, "high_latency")
            elif p95_latency < target_latency * 0.5 and current_replicas > deployment.min_replicas:
                target = max(current_replicas - 1, deployment.min_replicas)
                return self.scale(deployment_id, target, "low_latency")
        
        return None
    
    def rollback(self, deployment_id: str, to_version: str) -> Dict[str, Any]:
        """Rollback deployment to previous version."""
        self.logger.warning(f"Rolling back {deployment_id} to {to_version}")
        
        return {
            'deployment_id': deployment_id,
            'rolled_back_to': to_version,
            'timestamp': datetime.now().isoformat(),
            'status': 'success'
        }
    
    def get_deployment_status(self, deployment_id: str) -> Optional[Dict[str, Any]]:
        """Get deployment status."""
        if deployment_id not in self.deployments:
            return None
        
        deployment = self.deployments[deployment_id]
        
        # Get recent health checks
        recent_checks = [
            c for c in self.health_history[-10:]
            if deployment_id in c.endpoint
        ]
        
        healthy_checks = sum(1 for c in recent_checks if c.status == HealthStatus.HEALTHY)
        health_rate = healthy_checks / len(recent_checks) if recent_checks else 0
        
        return {
            'deployment_id': deployment_id,
            'strategy': deployment.strategy.value,
            'replicas': deployment.replicas,
            'min_replicas': deployment.min_replicas,
            'max_replicas': deployment.max_replicas,
            'health_rate': health_rate,
            'recent_health_checks': len(recent_checks)
        }
    
    def _handle_deploy(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle deploy operation."""
        deployment_id = data.get('deployment_id', f'deployment_{self.stats["total_deployments"] + 1}')
        strategy = DeploymentStrategy(data.get('strategy', 'rolling'))
        replicas = data.get('replicas', self.initial_replicas)
        
        deployment = self.deploy(deployment_id, strategy, replicas)
        
        return {
            'success': True,
            'deployment': deployment.to_dict()
        }
    
    def _handle_scale(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle scale operation."""
        deployment_id = data.get('deployment_id')
        target_replicas = data.get('target_replicas')
        reason = data.get('reason', 'manual')
        
        result = self.scale(deployment_id, target_replicas, reason)
        
        return {
            'success': 'error' not in result,
            'result': result
        }
    
    def _handle_health_check(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle health check operation."""
        endpoint = data.get('endpoint', 'default')
        
        check = self.health_check(endpoint)
        
        return {
            'success': True,
            'health_check': check.to_dict()
        }
    
    def _handle_rollback(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle rollback operation."""
        deployment_id = data.get('deployment_id')
        to_version = data.get('to_version', 'previous')
        
        result = self.rollback(deployment_id, to_version)
        
        return {
            'success': True,
            'rollback': result
        }
    
    def _handle_serve(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle serve operation."""
        self.stats['total_requests_served'] += 1
        
        return {
            'success': True,
            'served': True,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get deployment statistics."""
        health_rate = (
            (self.stats['total_health_checks'] - self.stats['failed_health_checks']) /
            max(self.stats['total_health_checks'], 1)
        )
        
        return {
            'total_deployments': self.stats['total_deployments'],
            'active_deployments': self.stats['active_deployments'],
            'total_requests_served': self.stats['total_requests_served'],
            'health_check_success_rate': health_rate,
            'auto_scale_events': self.stats['auto_scale_events'],
            'deployment_strategy_distribution': self.stats['by_deployment_strategy'],
            'serving_mode_distribution': self.stats['by_serving_mode']
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema."""
        return {
            'type': 'object',
            'properties': {
                'success': {'type': 'boolean'},
                'data': {
                    'type': 'object',
                    'description': 'Operation-specific data'
                }
            }
        }
    
    # Cross-Module Integrations
    
    def integrate_with_production_monitor(self, monitor_module):
        """Monitor deployment health and performance."""
        self.logger.info("Integration: ProductionMonitor tracking deployment metrics")
        return {
            'monitor_health_checks': True,
            'monitor_request_latency': True,
            'monitor_replica_count': True,
            'alert_on_unhealthy': True,
            'statistics': self.get_statistics()
        }
    
    def integrate_with_inference_optimization(self, inference_module):
        """Optimize inference for deployment environment."""
        self.logger.info("Integration: Optimizing inference for deployment")
        return {
            'enable_batching': True,
            'enable_caching': True,
            'batch_size': 32 if self.serving_mode == ServingMode.BATCH else 8,
            'serving_mode': self.serving_mode.value,
            'optimize_for_latency': self.serving_mode == ServingMode.ONLINE
        }
    
    def integrate_with_model_manager(self, model_module):
        """Manage model versions across deployments."""
        self.logger.info("Integration: ModelManager coordinating model versions")
        return {
            'track_model_versions': True,
            'enable_ab_testing': self.deployment_strategy == DeploymentStrategy.A_B_TEST,
            'canary_percentage': 0.1 if self.deployment_strategy == DeploymentStrategy.CANARY else 1.0,
            'deployment_strategy': self.deployment_strategy.value
        }
    
    def integrate_with_observability(self, observability_module):
        """Enable observability for deployments."""
        self.logger.info("Integration: Observability instrumenting deployments")
        return {
            'trace_all_requests': True,
            'log_health_checks': True,
            'emit_deployment_events': True,
            'track_scaling_events': True,
            'metrics_to_collect': [
                'request_count',
                'request_latency',
                'error_rate',
                'replica_count',
                'cpu_utilization',
                'memory_usage'
            ]
        }
    
    def integrate_with_cost_optimization(self, cost_module):
        """Optimize deployment costs."""
        self.logger.info("Integration: CostOptimization managing deployment costs")
        return {
            'enable_auto_scaling': True,
            'scaling_policy': self.scaling_policy.value,
            'min_replicas': self.min_replicas,
            'max_replicas': self.max_replicas,
            'optimize_instance_types': True,
            'enable_spot_instances': False  # Set True for cost savings
        }

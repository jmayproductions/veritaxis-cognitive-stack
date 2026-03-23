"""
Infrastructure Manager - Manage deployment infrastructure.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
import logging


class ResourceType(Enum):
    """Infrastructure resource types."""
    COMPUTE = "compute"
    STORAGE = "storage"
    NETWORK = "network"
    CACHE = "cache"
    DATABASE = "database"
    QUEUE = "queue"


class DeploymentEnvironment(Enum):
    """Deployment environments."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    CANARY = "canary"


@dataclass
class InfrastructureSpec:
    """Infrastructure specification."""
    spec_id: str
    environment: DeploymentEnvironment
    compute_resources: Dict[str, Any]
    storage_resources: Dict[str, Any]
    network_config: Dict[str, Any]
    estimated_cost_per_hour: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'spec_id': self.spec_id,
            'environment': self.environment.value,
            'compute_resources': self.compute_resources,
            'storage_resources': self.storage_resources,
            'estimated_cost_per_hour': self.estimated_cost_per_hour
        }


@dataclass
class ResourceAllocation:
    """Resource allocation record."""
    allocation_id: str
    timestamp: datetime
    resource_type: ResourceType
    amount: float
    unit: str
    environment: DeploymentEnvironment
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'allocation_id': self.allocation_id,
            'timestamp': self.timestamp.isoformat(),
            'resource_type': self.resource_type.value,
            'amount': self.amount,
            'unit': self.unit,
            'environment': self.environment.value
        }


class InfrastructureManager:
    """
    Infrastructure management for LLM deployments.
    
    Features:
    - Resource provisioning
    - Environment management
    - Cost tracking
    - Resource optimization
    - Infrastructure as code
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Environment specifications
        self.specs: Dict[str, InfrastructureSpec] = {}
        
        # Resource allocations
        self.allocations: List[ResourceAllocation] = []
        
        # Cost tracking
        self.total_cost = 0.0
        
        # Statistics
        self.stats = {
            'total_specs_created': 0,
            'total_allocations': 0,
            'by_environment': {e: 0 for e in DeploymentEnvironment},
            'by_resource_type': {r: 0 for r in ResourceType},
            'cost_by_environment': {e: 0.0 for e in DeploymentEnvironment}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def create_spec(
        self,
        environment: DeploymentEnvironment,
        compute_resources: Optional[Dict[str, Any]] = None,
        storage_resources: Optional[Dict[str, Any]] = None,
        network_config: Optional[Dict[str, Any]] = None
    ) -> InfrastructureSpec:
        """Create infrastructure specification."""
        spec_id = f"spec_{self.stats['total_specs_created'] + 1}"
        
        # Default resources
        compute_resources = compute_resources or {
            'instance_type': 'g5.xlarge',
            'gpu_count': 1,
            'cpu_cores': 4,
            'memory_gb': 16
        }
        
        storage_resources = storage_resources or {
            'disk_size_gb': 100,
            'disk_type': 'ssd'
        }
        
        network_config = network_config or {
            'bandwidth_gbps': 10,
            'load_balancer': True
        }
        
        # Estimate cost (simplified)
        cost_per_hour = self._estimate_cost(
            environment, compute_resources, storage_resources
        )
        
        spec = InfrastructureSpec(
            spec_id=spec_id,
            environment=environment,
            compute_resources=compute_resources,
            storage_resources=storage_resources,
            network_config=network_config,
            estimated_cost_per_hour=cost_per_hour
        )
        
        self.specs[spec_id] = spec
        
        # Update stats
        self.stats['total_specs_created'] += 1
        self.stats['by_environment'][environment] += 1
        
        self.logger.info(
            f"Created infrastructure spec: {spec_id} for {environment.value}, "
            f"estimated ${cost_per_hour:.2f}/hour"
        )
        
        return spec
    
    def allocate_resource(
        self,
        resource_type: ResourceType,
        amount: float,
        unit: str,
        environment: DeploymentEnvironment
    ) -> ResourceAllocation:
        """Allocate infrastructure resource."""
        allocation_id = f"alloc_{len(self.allocations) + 1}"
        
        allocation = ResourceAllocation(
            allocation_id=allocation_id,
            timestamp=datetime.now(),
            resource_type=resource_type,
            amount=amount,
            unit=unit,
            environment=environment
        )
        
        self.allocations.append(allocation)
        
        # Update stats
        self.stats['total_allocations'] += 1
        self.stats['by_resource_type'][resource_type] += 1
        
        # Track cost
        cost = self._calculate_resource_cost(resource_type, amount, unit)
        self.total_cost += cost
        self.stats['cost_by_environment'][environment] += cost
        
        self.logger.info(
            f"Allocated {amount} {unit} of {resource_type.value} "
            f"in {environment.value} environment"
        )
        
        return allocation
    
    def provision_infrastructure(
        self,
        spec_id: str
    ) -> Dict[str, Any]:
        """Provision infrastructure from specification."""
        if spec_id not in self.specs:
            return {'error': f'Spec {spec_id} not found'}
        
        spec = self.specs[spec_id]
        
        # Provision resources
        provisions = []
        
        # Compute
        compute_alloc = self.allocate_resource(
            ResourceType.COMPUTE,
            spec.compute_resources.get('cpu_cores', 4),
            'cores',
            spec.environment
        )
        provisions.append(compute_alloc)
        
        # Storage
        storage_alloc = self.allocate_resource(
            ResourceType.STORAGE,
            spec.storage_resources.get('disk_size_gb', 100),
            'GB',
            spec.environment
        )
        provisions.append(storage_alloc)
        
        # Network
        if spec.network_config.get('load_balancer'):
            network_alloc = self.allocate_resource(
                ResourceType.NETWORK,
                spec.network_config.get('bandwidth_gbps', 10),
                'Gbps',
                spec.environment
            )
            provisions.append(network_alloc)
        
        self.logger.info(f"Provisioned infrastructure from spec: {spec_id}")
        
        return {
            'spec_id': spec_id,
            'environment': spec.environment.value,
            'provisions': [p.to_dict() for p in provisions],
            'estimated_cost_per_hour': spec.estimated_cost_per_hour
        }
    
    def optimize_resources(
        self,
        environment: DeploymentEnvironment,
        utilization_metrics: Dict[str, float]
    ) -> List[str]:
        """Optimize resource allocation based on utilization."""
        recommendations = []
        
        # CPU optimization
        cpu_utilization = utilization_metrics.get('cpu_utilization', 0)
        if cpu_utilization < 0.3:
            recommendations.append(
                f"CPU utilization low ({cpu_utilization:.1%}), consider downsizing instance"
            )
        elif cpu_utilization > 0.8:
            recommendations.append(
                f"CPU utilization high ({cpu_utilization:.1%}), consider upsizing instance"
            )
        
        # Memory optimization
        memory_utilization = utilization_metrics.get('memory_utilization', 0)
        if memory_utilization > 0.85:
            recommendations.append(
                f"Memory utilization high ({memory_utilization:.1%}), add more memory"
            )
        
        # Storage optimization
        storage_utilization = utilization_metrics.get('storage_utilization', 0)
        if storage_utilization > 0.9:
            recommendations.append(
                f"Storage nearly full ({storage_utilization:.1%}), expand storage"
            )
        
        # Cost optimization
        if cpu_utilization < 0.2 and memory_utilization < 0.2:
            recommendations.append(
                "Low overall utilization, consider using spot instances for cost savings"
            )
        
        return recommendations
    
    def _estimate_cost(
        self,
        environment: DeploymentEnvironment,
        compute: Dict[str, Any],
        storage: Dict[str, Any]
    ) -> float:
        """Estimate hourly cost (simplified pricing)."""
        cost = 0.0
        
        # Compute cost ($/hour)
        instance_type = compute.get('instance_type', 'g5.xlarge')
        instance_costs = {
            'g5.xlarge': 1.006,
            'g5.2xlarge': 1.212,
            'p3.2xlarge': 3.06,
            'p4d.24xlarge': 32.77
        }
        cost += instance_costs.get(instance_type, 1.0)
        
        # Storage cost ($/GB/month, converted to hourly)
        disk_size = storage.get('disk_size_gb', 100)
        disk_type = storage.get('disk_type', 'ssd')
        storage_cost_per_gb_month = 0.10 if disk_type == 'ssd' else 0.045
        cost += (disk_size * storage_cost_per_gb_month) / (30 * 24)
        
        # Environment multiplier (prod costs more for redundancy)
        if environment == DeploymentEnvironment.PRODUCTION:
            cost *= 1.5
        elif environment == DeploymentEnvironment.CANARY:
            cost *= 0.2
        
        return cost
    
    def _calculate_resource_cost(
        self,
        resource_type: ResourceType,
        amount: float,
        unit: str
    ) -> float:
        """Calculate resource cost (simplified)."""
        costs = {
            ResourceType.COMPUTE: 0.1,  # per core-hour
            ResourceType.STORAGE: 0.001,  # per GB-hour
            ResourceType.NETWORK: 0.05,  # per Gbps-hour
            ResourceType.CACHE: 0.02,  # per GB-hour
            ResourceType.DATABASE: 0.15,  # per instance-hour
            ResourceType.QUEUE: 0.01  # per instance-hour
        }
        
        unit_cost = costs.get(resource_type, 0.05)
        
        return amount * unit_cost
    
    def get_cost_breakdown(self) -> Dict[str, Any]:
        """Get detailed cost breakdown."""
        return {
            'total_cost': self.total_cost,
            'by_environment': self.stats['cost_by_environment'],
            'by_resource_type': {
                rt.value: sum(
                    self._calculate_resource_cost(alloc.resource_type, alloc.amount, alloc.unit)
                    for alloc in self.allocations
                    if alloc.resource_type == rt
                )
                for rt in ResourceType
            }
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get infrastructure statistics."""
        return {
            'total_specs_created': self.stats['total_specs_created'],
            'total_allocations': self.stats['total_allocations'],
            'total_cost': self.total_cost,
            'environment_distribution': self.stats['by_environment'],
            'resource_type_distribution': self.stats['by_resource_type'],
            'cost_by_environment': self.stats['cost_by_environment']
        }

"""
DeploymentIdentity Engine v1.0.0

Deployment instance identity management with environment binding,
network configuration, and lifecycle tracking.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Set, Any
from uuid import uuid4

from .schemas import (
    DeploymentIdentity,
    IdentityState,
)


class DeploymentIdentityEngine:
    """
    Deployment instance identity management engine.
    
    Provides:
    - Deployment identity creation
    - Environment binding
    - System/kernel binding
    - Network endpoint management
    - Instance tracking
    - Deployment lifecycle
    """
    
    def __init__(self):
        # Storage
        self._deployments: Dict[str, DeploymentIdentity] = {}
        self._by_environment: Dict[str, List[str]] = {}  # environment -> [deployment_ids]
        self._by_system: Dict[str, List[str]] = {}  # system_id -> [deployment_ids]
        self._by_instance: Dict[str, str] = {}  # instance_id -> deployment_id
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_deployment_identity(
        self,
        deployment_name: str,
        deployment_type: str,
        environment: str,
        region: str,
        system_id: str,
        kernel_id: str,
        instance_id: Optional[str] = None,
        hostname: Optional[str] = None,
        zone: Optional[str] = None,
        endpoints: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[Set[str]] = None,
    ) -> DeploymentIdentity:
        """
        Create new deployment identity.
        
        Args:
            deployment_name: Name of deployment
            deployment_type: Type (production/staging/dev)
            environment: Environment name
            region: Deployment region
            system_id: Bound system ID
            kernel_id: Bound kernel ID
            instance_id: Cloud instance ID
            hostname: Host name
            zone: Availability zone
            endpoints: Network endpoints
            metadata: Additional metadata
            tags: Deployment tags
        
        Returns:
            DeploymentIdentity
        """
        async with self._lock:
            # Generate deployment ID
            deployment_id = f"deploy_{uuid4().hex[:16]}"
            
            # Create deployment identity
            deployment = DeploymentIdentity(
                deployment_id=deployment_id,
                deployment_name=deployment_name,
                deployment_type=deployment_type,
                created_at=datetime.utcnow(),
                state=IdentityState.ACTIVE,
                environment=environment,
                region=region,
                zone=zone,
                system_id=system_id,
                kernel_id=kernel_id,
                endpoints=endpoints or [],
                instance_id=instance_id or "",
                hostname=hostname or "",
                metadata=metadata or {},
                tags=tags or set(),
            )
            
            # Store
            self._deployments[deployment_id] = deployment
            
            # Index by environment
            if environment not in self._by_environment:
                self._by_environment[environment] = []
            self._by_environment[environment].append(deployment_id)
            
            # Index by system
            if system_id not in self._by_system:
                self._by_system[system_id] = []
            self._by_system[system_id].append(deployment_id)
            
            # Index by instance
            if instance_id:
                self._by_instance[instance_id] = deployment_id
            
            return deployment
    
    async def get_deployment_identity(
        self,
        deployment_id: str,
    ) -> Optional[DeploymentIdentity]:
        """Get deployment identity by ID"""
        return self._deployments.get(deployment_id)
    
    async def get_deployment_by_instance(
        self,
        instance_id: str,
    ) -> Optional[DeploymentIdentity]:
        """Get deployment by cloud instance ID"""
        deployment_id = self._by_instance.get(instance_id)
        if deployment_id:
            return self._deployments.get(deployment_id)
        return None
    
    async def get_deployments_by_environment(
        self,
        environment: str,
    ) -> List[DeploymentIdentity]:
        """Get all deployments in environment"""
        deployment_ids = self._by_environment.get(environment, [])
        
        return [
            self._deployments[did]
            for did in deployment_ids
            if did in self._deployments
        ]
    
    async def get_deployments_by_system(
        self,
        system_id: str,
    ) -> List[DeploymentIdentity]:
        """Get all deployments for system"""
        deployment_ids = self._by_system.get(system_id, [])
        
        return [
            self._deployments[did]
            for did in deployment_ids
            if did in self._deployments
        ]
    
    async def get_deployments_by_region(
        self,
        region: str,
    ) -> List[DeploymentIdentity]:
        """Get all deployments in region"""
        return [
            deployment
            for deployment in self._deployments.values()
            if deployment.region == region
        ]
    
    async def add_endpoint(
        self,
        deployment_id: str,
        endpoint: str,
    ) -> bool:
        """
        Add network endpoint to deployment.
        
        Args:
            deployment_id: Deployment ID
            endpoint: Endpoint URL/address
        
        Returns:
            True if added
        """
        async with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            
            if endpoint not in deployment.endpoints:
                deployment.endpoints.append(endpoint)
            
            return True
    
    async def remove_endpoint(
        self,
        deployment_id: str,
        endpoint: str,
    ) -> bool:
        """
        Remove network endpoint from deployment.
        
        Args:
            deployment_id: Deployment ID
            endpoint: Endpoint to remove
        
        Returns:
            True if removed
        """
        async with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            
            if endpoint in deployment.endpoints:
                deployment.endpoints.remove(endpoint)
                return True
            
            return False
    
    async def add_tag(
        self,
        deployment_id: str,
        tag: str,
    ) -> bool:
        """
        Add tag to deployment.
        
        Args:
            deployment_id: Deployment ID
            tag: Tag to add
        
        Returns:
            True if added
        """
        async with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            
            deployment.tags.add(tag)
            return True
    
    async def remove_tag(
        self,
        deployment_id: str,
        tag: str,
    ) -> bool:
        """
        Remove tag from deployment.
        
        Args:
            deployment_id: Deployment ID
            tag: Tag to remove
        
        Returns:
            True if removed
        """
        async with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            
            if tag in deployment.tags:
                deployment.tags.remove(tag)
                return True
            
            return False
    
    async def update_state(
        self,
        deployment_id: str,
        new_state: IdentityState,
    ) -> bool:
        """
        Update deployment state.
        
        Args:
            deployment_id: Deployment ID
            new_state: New state
        
        Returns:
            True if updated
        """
        async with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            
            deployment.state = new_state
            return True
    
    async def suspend_deployment(
        self,
        deployment_id: str,
    ) -> bool:
        """Suspend deployment"""
        return await self.update_state(deployment_id, IdentityState.SUSPENDED)
    
    async def reactivate_deployment(
        self,
        deployment_id: str,
    ) -> bool:
        """Reactivate deployment"""
        async with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            
            if deployment.state == IdentityState.SUSPENDED:
                deployment.state = IdentityState.ACTIVE
                return True
            
            return False
    
    async def archive_deployment(
        self,
        deployment_id: str,
    ) -> bool:
        """Archive deployment"""
        return await self.update_state(deployment_id, IdentityState.ARCHIVED)
    
    async def get_active_deployments(self) -> List[DeploymentIdentity]:
        """Get all active deployments"""
        return [
            deployment
            for deployment in self._deployments.values()
            if deployment.state == IdentityState.ACTIVE
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get deployment statistics"""
        total = len(self._deployments)
        
        by_state = {}
        by_environment = {}
        by_type = {}
        by_region = {}
        total_endpoints = 0
        
        for deployment in self._deployments.values():
            # By state
            state_key = deployment.state.value
            by_state[state_key] = by_state.get(state_key, 0) + 1
            
            # By environment
            env_key = deployment.environment
            by_environment[env_key] = by_environment.get(env_key, 0) + 1
            
            # By type
            type_key = deployment.deployment_type
            by_type[type_key] = by_type.get(type_key, 0) + 1
            
            # By region
            region_key = deployment.region
            by_region[region_key] = by_region.get(region_key, 0) + 1
            
            # Endpoints
            total_endpoints += len(deployment.endpoints)
        
        return {
            "total_deployments": total,
            "active_deployments": by_state.get("active", 0),
            "suspended_deployments": by_state.get("suspended", 0),
            "archived_deployments": by_state.get("archived", 0),
            "by_environment": by_environment,
            "by_type": by_type,
            "by_region": by_region,
            "total_endpoints": total_endpoints,
            "avg_endpoints_per_deployment": total_endpoints / total if total > 0 else 0,
        }


__all__ = ["DeploymentIdentityEngine"]

"""
MaySkull Distribution Fusion v1.0.0 - Integration with MaySkullDistributionCore
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Set
from uuid import UUID, uuid4
from enum import Enum
import threading
import logging

logger = logging.getLogger(__name__)

class DistroIntegrationState(Enum):
    PENDING = "pending"
    BUILDING = "building"
    READY = "ready"
    DEPLOYED = "deployed"
    FAILED = "failed"

@dataclass
class DistroIntegration:
    integration_id: UUID
    distro_type: str
    version: str
    components: Set[str]
    state: DistroIntegrationState = DistroIntegrationState.PENDING
    build_id: Optional[UUID] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)

class DistributionFusion:
    """Integration with MaySkullDistributionCore"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._integrations: Dict[UUID, DistroIntegration] = {}
        self._component_registry: Dict[str, Set[UUID]] = {}
        logger.info("MaySkull DistributionFusion initialized")
    
    def register_integration(self, distro_type: str, version: str, components: Set[str]) -> DistroIntegration:
        with self._lock:
            integration = DistroIntegration(
                integration_id=uuid4(), distro_type=distro_type,
                version=version, components=components
            )
            self._integrations[integration.integration_id] = integration
            for comp in components:
                if comp not in self._component_registry:
                    self._component_registry[comp] = set()
                self._component_registry[comp].add(integration.integration_id)
            return integration
    
    def build_integration(self, integration_id: UUID) -> bool:
        with self._lock:
            integration = self._integrations.get(integration_id)
            if not integration:
                return False
            integration.state = DistroIntegrationState.BUILDING
            try:
                # Build logic would integrate with MaySkullDistributionCore
                integration.build_id = uuid4()
                integration.state = DistroIntegrationState.READY
                return True
            except Exception as e:
                integration.state = DistroIntegrationState.FAILED
                logger.error(f"Build failed: {e}")
                return False
    
    def deploy_integration(self, integration_id: UUID) -> bool:
        with self._lock:
            integration = self._integrations.get(integration_id)
            if not integration or integration.state != DistroIntegrationState.READY:
                return False
            integration.state = DistroIntegrationState.DEPLOYED
            return True
    
    def get_integrations_for_component(self, component: str) -> List[DistroIntegration]:
        with self._lock:
            ids = self._component_registry.get(component, set())
            return [self._integrations[i] for i in ids if i in self._integrations]
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_integrations": len(self._integrations),
                "total_components": len(self._component_registry),
                "integrations_by_state": {}
            }

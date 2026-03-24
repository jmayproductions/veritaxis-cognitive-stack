"""
MaySkull Deployment Fusion v1.0.0 - Unified deployment management
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4
from enum import Enum
import threading
import logging

logger = logging.getLogger(__name__)

class DeploymentState(Enum):
    PENDING = "pending"
    DEPLOYING = "deploying"
    RUNNING = "running"
    STOPPED = "stopped"
    FAILED = "failed"
    ROLLING_BACK = "rolling_back"

class DeploymentTarget(Enum):
    LOCAL = "local"
    CONTAINER = "container"
    KUBERNETES = "kubernetes"
    CLOUD = "cloud"
    EDGE = "edge"

@dataclass
class Deployment:
    deployment_id: UUID
    name: str
    version: str
    target: DeploymentTarget
    state: DeploymentState = DeploymentState.PENDING
    config: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    deployed_at: Optional[datetime] = None

@dataclass
class DeploymentPlan:
    plan_id: UUID
    name: str
    deployments: List[UUID]
    order: List[UUID]  # Deployment order
    rollback_order: List[UUID]
    metadata: Dict[str, Any] = field(default_factory=dict)

class DeploymentFusion:
    """Unified deployment across all MaySkull systems"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._deployments: Dict[UUID, Deployment] = {}
        self._plans: Dict[UUID, DeploymentPlan] = {}
        self._history: List[Dict[str, Any]] = []
        logger.info("MaySkull DeploymentFusion initialized")
    
    def create_deployment(self, name: str, version: str, target: DeploymentTarget, config: Optional[Dict] = None) -> Deployment:
        with self._lock:
            deployment = Deployment(
                deployment_id=uuid4(), name=name, version=version,
                target=target, config=config or {}
            )
            self._deployments[deployment.deployment_id] = deployment
            return deployment
    
    def deploy(self, deployment_id: UUID) -> bool:
        with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            
            deployment.state = DeploymentState.DEPLOYING
            try:
                # Simulate deployment
                deployment.state = DeploymentState.RUNNING
                deployment.deployed_at = datetime.utcnow()
                self._record_history(deployment, "deployed")
                logger.info(f"Deployed: {deployment.name} v{deployment.version}")
                return True
            except Exception as e:
                deployment.state = DeploymentState.FAILED
                self._record_history(deployment, "failed", str(e))
                return False
    
    def stop(self, deployment_id: UUID) -> bool:
        with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            deployment.state = DeploymentState.STOPPED
            self._record_history(deployment, "stopped")
            return True
    
    def rollback(self, deployment_id: UUID) -> bool:
        with self._lock:
            deployment = self._deployments.get(deployment_id)
            if not deployment:
                return False
            deployment.state = DeploymentState.ROLLING_BACK
            # Find previous version from history
            deployment.state = DeploymentState.STOPPED
            self._record_history(deployment, "rolled_back")
            return True
    
    def create_plan(self, name: str, deployment_ids: List[UUID]) -> DeploymentPlan:
        with self._lock:
            plan = DeploymentPlan(
                plan_id=uuid4(), name=name,
                deployments=deployment_ids, order=deployment_ids,
                rollback_order=list(reversed(deployment_ids))
            )
            self._plans[plan.plan_id] = plan
            return plan
    
    def execute_plan(self, plan_id: UUID) -> bool:
        with self._lock:
            plan = self._plans.get(plan_id)
            if not plan:
                return False
            for dep_id in plan.order:
                if not self.deploy(dep_id):
                    # Rollback on failure
                    for rb_id in plan.rollback_order:
                        if rb_id == dep_id:
                            break
                        self.rollback(rb_id)
                    return False
            return True
    
    def _record_history(self, deployment: Deployment, action: str, error: Optional[str] = None) -> None:
        self._history.append({
            "deployment_id": str(deployment.deployment_id),
            "name": deployment.name,
            "version": deployment.version,
            "action": action,
            "error": error,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_deployments": len(self._deployments),
                "total_plans": len(self._plans),
                "deployments_by_state": {},
                "history_count": len(self._history)
            }

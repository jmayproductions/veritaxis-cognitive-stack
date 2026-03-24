# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Continuity Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Continuity engine.

Ensures business continuity for distributed intelligence.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class ContinuityLevel(Enum):
    """Continuity levels."""
    NONE = 0
    DEGRADED = 1
    PARTIAL = 2
    FULL = 3


class ServiceState(Enum):
    """Service states."""
    OPERATIONAL = "operational"
    DEGRADED = "degraded"
    PARTIAL = "partial"
    OFFLINE = "offline"


@dataclass
class CriticalService:
    """Critical service."""
    id: str
    name: str
    required_nodes: int
    priority: int
    state: ServiceState = ServiceState.OPERATIONAL


@dataclass
class ContinuityPlan:
    """Business continuity plan."""
    id: str
    name: str
    services: List[str]
    min_nodes: int
    recovery_time_objective: int  # seconds
    created_at: datetime = field(default_factory=datetime.now)


class ContinuityEngine:
    """
    Continuity engine.
    
    Ensures business continuity.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._services: Dict[str, CriticalService] = {}
        self._plans: Dict[str, ContinuityPlan] = {}
        
        # Current state
        self._active_nodes: Set[str] = {node_id}
        self._current_level = ContinuityLevel.FULL
        
        # Statistics
        self._stats = {
            "degradations": 0,
            "recoveries": 0,
            "plan_activations": 0,
        }
    
    def register_service(
        self,
        service_id: str,
        name: str,
        required_nodes: int = 1,
        priority: int = 1,
    ) -> CriticalService:
        """Register critical service."""
        service = CriticalService(
            id=service_id,
            name=name,
            required_nodes=required_nodes,
            priority=priority,
        )
        
        self._services[service_id] = service
        
        return service
    
    def create_plan(
        self,
        name: str,
        services: List[str],
        min_nodes: int = 1,
        recovery_time_objective: int = 3600,
    ) -> ContinuityPlan:
        """Create continuity plan."""
        plan = ContinuityPlan(
            id=f"plan-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            name=name,
            services=services,
            min_nodes=min_nodes,
            recovery_time_objective=recovery_time_objective,
        )
        
        self._plans[plan.id] = plan
        
        return plan
    
    def add_node(
        self,
        node_id: str,
    ) -> Dict[str, Any]:
        """Add active node."""
        self._active_nodes.add(node_id)
        self._evaluate_continuity()
        return {"added": True, "active_nodes": len(self._active_nodes)}
    
    def remove_node(
        self,
        node_id: str,
    ) -> Dict[str, Any]:
        """Remove node from active set."""
        self._active_nodes.discard(node_id)
        self._evaluate_continuity()
        return {"removed": True, "active_nodes": len(self._active_nodes)}
    
    def _evaluate_continuity(self) -> None:
        """Evaluate current continuity level."""
        active_count = len(self._active_nodes)
        
        # Check all services
        all_operational = True
        any_operational = False
        
        for service in self._services.values():
            if active_count >= service.required_nodes:
                service.state = ServiceState.OPERATIONAL
                any_operational = True
            elif active_count > 0:
                service.state = ServiceState.DEGRADED
                all_operational = False
            else:
                service.state = ServiceState.OFFLINE
                all_operational = False
        
        # Determine level
        old_level = self._current_level
        
        if all_operational:
            self._current_level = ContinuityLevel.FULL
        elif any_operational:
            self._current_level = ContinuityLevel.PARTIAL
        elif active_count > 0:
            self._current_level = ContinuityLevel.DEGRADED
        else:
            self._current_level = ContinuityLevel.NONE
        
        # Track changes
        if self._current_level.value < old_level.value:
            self._stats["degradations"] += 1
        elif self._current_level.value > old_level.value:
            self._stats["recoveries"] += 1
    
    def activate_plan(
        self,
        plan_id: str,
    ) -> Dict[str, Any]:
        """Activate continuity plan."""
        if plan_id not in self._plans:
            return {"activated": False, "reason": "not_found"}
        
        plan = self._plans[plan_id]
        
        # Check if minimum nodes available
        if len(self._active_nodes) < plan.min_nodes:
            return {
                "activated": False,
                "reason": "insufficient_nodes",
                "available": len(self._active_nodes),
                "required": plan.min_nodes,
            }
        
        self._stats["plan_activations"] += 1
        
        return {
            "activated": True,
            "plan_id": plan_id,
            "services": plan.services,
        }
    
    def get_service_status(self) -> Dict[str, str]:
        """Get status of all services."""
        return {
            s.name: s.state.value
            for s in self._services.values()
        }
    
    def get_continuity_level(self) -> ContinuityLevel:
        """Get current continuity level."""
        return self._current_level
    
    def can_handle_failure(
        self,
        node_count: int = 1,
    ) -> bool:
        """Check if system can handle node failures."""
        remaining = len(self._active_nodes) - node_count
        
        # Check against all service requirements
        for service in self._services.values():
            if remaining < service.required_nodes:
                return False
        
        return True
    
    def get_service(
        self,
        service_id: str,
    ) -> Optional[CriticalService]:
        """Get service."""
        return self._services.get(service_id)
    
    def get_plan(
        self,
        plan_id: str,
    ) -> Optional[ContinuityPlan]:
        """Get continuity plan."""
        return self._plans.get(plan_id)
    
    def get_critical_services(self) -> List[CriticalService]:
        """Get services sorted by priority."""
        return sorted(
            self._services.values(),
            key=lambda s: s.priority,
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get continuity statistics."""
        return {
            "node_id": self._node_id,
            "continuity_level": self._current_level.value,
            "active_nodes": len(self._active_nodes),
            "services": len(self._services),
            "plans": len(self._plans),
            **self._stats,
        }

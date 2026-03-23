# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Operational Roles
# ═══════════════════════════════════════════════════════════════════════════════

from dataclasses import dataclass
from typing import Dict, List

from .role_schema import RoleDefinition, PermissionSet


@dataclass
class OperationalRole:
    """Operational role configuration."""
    name: str
    description: str
    authority_level: int
    permissions: List[str]
    responsibilities: List[str]


OPERATIONAL_ROLES: Dict[str, OperationalRole] = {
    "TaskCoordinatorAgent": OperationalRole(
        name="TaskCoordinatorAgent",
        description="Coordinates task distribution and execution",
        authority_level=60,
        permissions=[
            "tasks.create",
            "tasks.assign",
            "tasks.monitor",
            "tasks.reassign",
            "coordination.*",
        ],
        responsibilities=[
            "Task distribution",
            "Workload balancing",
            "Progress tracking",
            "Bottleneck identification",
            "Task prioritization",
        ],
    ),
    
    "WorkflowAgent": OperationalRole(
        name="WorkflowAgent",
        description="Manages workflow execution and orchestration",
        authority_level=55,
        permissions=[
            "workflow.*",
            "tasks.execute",
            "state.read",
            "state.update",
        ],
        responsibilities=[
            "Workflow execution",
            "Step sequencing",
            "State management",
            "Error handling",
            "Workflow optimization",
        ],
    ),
    
    "DispatcherAgent": OperationalRole(
        name="DispatcherAgent",
        description="Routes requests to appropriate handlers",
        authority_level=50,
        permissions=[
            "routing.*",
            "dispatch.*",
            "queue.manage",
        ],
        responsibilities=[
            "Request routing",
            "Load distribution",
            "Queue management",
            "Priority handling",
            "Failover routing",
        ],
    ),
    
    "MonitoringAgent": OperationalRole(
        name="MonitoringAgent",
        description="Monitors system health and performance",
        authority_level=45,
        permissions=[
            "monitoring.*",
            "metrics.read",
            "alerts.create",
            "health.check",
        ],
        responsibilities=[
            "System monitoring",
            "Performance tracking",
            "Alert generation",
            "Health reporting",
            "Anomaly detection",
        ],
    ),
    
    "MaintenanceAgent": OperationalRole(
        name="MaintenanceAgent",
        description="Performs system maintenance tasks",
        authority_level=40,
        permissions=[
            "maintenance.*",
            "cleanup.*",
            "optimization.*",
        ],
        responsibilities=[
            "System cleanup",
            "Resource optimization",
            "Scheduled maintenance",
            "Cache management",
            "Log rotation",
        ],
    ),
    
    "ExecutorAgent": OperationalRole(
        name="ExecutorAgent",
        description="Executes assigned tasks",
        authority_level=30,
        permissions=[
            "tasks.execute",
            "tools.use",
            "state.read",
        ],
        responsibilities=[
            "Task execution",
            "Tool usage",
            "Result reporting",
            "Error reporting",
        ],
    ),
}


def get_operational_role_definition(name: str) -> RoleDefinition:
    """Convert operational role to RoleDefinition."""
    if name not in OPERATIONAL_ROLES:
        raise ValueError(f"Unknown operational role: {name}")
    
    role = OPERATIONAL_ROLES[name]
    
    return RoleDefinition(
        name=role.name,
        category="operational",
        description=role.description,
        permissions=PermissionSet(permissions=set(role.permissions)),
        authority_level=role.authority_level,
        can_escalate=True,
        can_override=False,
        responsibilities=role.responsibilities,
    )


def list_operational_roles() -> List[str]:
    """List all operational role names."""
    return list(OPERATIONAL_ROLES.keys())

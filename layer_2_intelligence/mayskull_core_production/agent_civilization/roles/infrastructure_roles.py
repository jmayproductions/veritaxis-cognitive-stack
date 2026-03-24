# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Infrastructure Roles
# ═══════════════════════════════════════════════════════════════════════════════

from dataclasses import dataclass
from typing import Dict, List

from .role_schema import RoleDefinition, PermissionSet


@dataclass
class InfrastructureRole:
    """Infrastructure role configuration."""
    name: str
    description: str
    authority_level: int
    permissions: List[str]
    responsibilities: List[str]


INFRASTRUCTURE_ROLES: Dict[str, InfrastructureRole] = {
    "ToolMasterAgent": InfrastructureRole(
        name="ToolMasterAgent",
        description="Manages tool registration and access",
        authority_level=60,
        permissions=[
            "tools.*",
            "registry.tools",
            "access.tools",
        ],
        responsibilities=[
            "Tool registration",
            "Tool access control",
            "Tool documentation",
            "Tool versioning",
            "Tool deprecation",
        ],
    ),
    
    "StorageAgent": InfrastructureRole(
        name="StorageAgent",
        description="Manages data storage and retrieval",
        authority_level=50,
        permissions=[
            "storage.*",
            "data.read",
            "data.write",
            "cache.*",
        ],
        responsibilities=[
            "Data storage",
            "Data retrieval",
            "Cache management",
            "Storage optimization",
            "Backup coordination",
        ],
    ),
    
    "NetworkAgent": InfrastructureRole(
        name="NetworkAgent",
        description="Manages network communications",
        authority_level=55,
        permissions=[
            "network.*",
            "connections.*",
            "protocols.*",
        ],
        responsibilities=[
            "Network management",
            "Connection handling",
            "Protocol enforcement",
            "Latency optimization",
            "Network security",
        ],
    ),
    
    "ConfigurationAgent": InfrastructureRole(
        name="ConfigurationAgent",
        description="Manages system configuration",
        authority_level=65,
        permissions=[
            "config.*",
            "settings.*",
            "environment.*",
        ],
        responsibilities=[
            "Configuration management",
            "Settings distribution",
            "Environment setup",
            "Config validation",
            "Version control",
        ],
    ),
    
    "LoggingAgent": InfrastructureRole(
        name="LoggingAgent",
        description="Manages logging and observability",
        authority_level=40,
        permissions=[
            "logging.*",
            "traces.*",
            "metrics.*",
        ],
        responsibilities=[
            "Log management",
            "Trace collection",
            "Metrics aggregation",
            "Log rotation",
            "Observability",
        ],
    ),
    
    "SchedulerAgent": InfrastructureRole(
        name="SchedulerAgent",
        description="Schedules and manages jobs",
        authority_level=55,
        permissions=[
            "scheduler.*",
            "jobs.*",
            "cron.*",
            "timers.*",
        ],
        responsibilities=[
            "Job scheduling",
            "Timer management",
            "Recurring tasks",
            "Schedule optimization",
            "Deadline tracking",
        ],
    ),
    
    "ResourceAgent": InfrastructureRole(
        name="ResourceAgent",
        description="Manages compute resources",
        authority_level=60,
        permissions=[
            "resources.*",
            "allocation.*",
            "limits.*",
            "quotas.*",
        ],
        responsibilities=[
            "Resource allocation",
            "Capacity planning",
            "Quota management",
            "Resource optimization",
            "Cost tracking",
        ],
    ),
}


def get_infrastructure_role_definition(name: str) -> RoleDefinition:
    """Convert infrastructure role to RoleDefinition."""
    if name not in INFRASTRUCTURE_ROLES:
        raise ValueError(f"Unknown infrastructure role: {name}")
    
    role = INFRASTRUCTURE_ROLES[name]
    
    return RoleDefinition(
        name=role.name,
        category="infrastructure",
        description=role.description,
        permissions=PermissionSet(permissions=set(role.permissions)),
        authority_level=role.authority_level,
        can_escalate=True,
        can_override=False,
        responsibilities=role.responsibilities,
    )


def list_infrastructure_roles() -> List[str]:
    """List all infrastructure role names."""
    return list(INFRASTRUCTURE_ROLES.keys())

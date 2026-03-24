# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Executive Roles
# ═══════════════════════════════════════════════════════════════════════════════

from dataclasses import dataclass
from typing import Dict, List

from .role_schema import RoleDefinition, PermissionSet


@dataclass
class ExecutiveRole:
    """Executive role configuration."""
    name: str
    description: str
    authority_level: int
    permissions: List[str]
    responsibilities: List[str]


# Executive role definitions
EXECUTIVE_ROLES: Dict[str, ExecutiveRole] = {
    "ChiefExecutiveAgent": ExecutiveRole(
        name="ChiefExecutiveAgent",
        description="Top-level executive with full authority over the agent civilization",
        authority_level=100,
        permissions=[
            "*",  # Full access
        ],
        responsibilities=[
            "Strategic decision making",
            "Final arbitration",
            "Policy approval",
            "Resource allocation",
            "Crisis management",
        ],
    ),
    
    "ChiefOperatingAgent": ExecutiveRole(
        name="ChiefOperatingAgent",
        description="Manages day-to-day operations of the agent civilization",
        authority_level=95,
        permissions=[
            "operations.*",
            "coordination.*",
            "delegation.*",
            "escalation.receive",
            "reporting.*",
        ],
        responsibilities=[
            "Operational oversight",
            "Resource coordination",
            "Performance monitoring",
            "Process optimization",
            "Cross-team coordination",
        ],
    ),
    
    "ChiefStrategyAgent": ExecutiveRole(
        name="ChiefStrategyAgent",
        description="Long-term planning and strategic direction",
        authority_level=90,
        permissions=[
            "strategy.*",
            "planning.*",
            "analysis.*",
            "forecasting.*",
        ],
        responsibilities=[
            "Strategic planning",
            "Trend analysis",
            "Competitive analysis",
            "Long-term goal setting",
            "Risk assessment",
        ],
    ),
    
    "ChiefComplianceAgent": ExecutiveRole(
        name="ChiefComplianceAgent",
        description="Ensures compliance with policies and regulations",
        authority_level=90,
        permissions=[
            "compliance.*",
            "audit.*",
            "policy.read",
            "governance.enforce",
            "reporting.compliance",
        ],
        responsibilities=[
            "Policy compliance",
            "Regulatory adherence",
            "Audit management",
            "Risk compliance",
            "Ethics oversight",
        ],
    ),
    
    "ChiefSafetyAgent": ExecutiveRole(
        name="ChiefSafetyAgent",
        description="Ultimate authority on safety decisions",
        authority_level=98,
        permissions=[
            "safety.*",
            "override.*",
            "halt.*",
            "audit.safety",
        ],
        responsibilities=[
            "Safety oversight",
            "Emergency shutdown authority",
            "Safety policy enforcement",
            "Risk mitigation",
            "Incident response",
        ],
    ),
}


def get_executive_role_definition(name: str) -> RoleDefinition:
    """Convert executive role to RoleDefinition."""
    if name not in EXECUTIVE_ROLES:
        raise ValueError(f"Unknown executive role: {name}")
    
    role = EXECUTIVE_ROLES[name]
    
    return RoleDefinition(
        name=role.name,
        category="executive",
        description=role.description,
        permissions=PermissionSet(permissions=set(role.permissions)),
        authority_level=role.authority_level,
        can_escalate=True,
        can_override=True,
        responsibilities=role.responsibilities,
    )


def list_executive_roles() -> List[str]:
    """List all executive role names."""
    return list(EXECUTIVE_ROLES.keys())

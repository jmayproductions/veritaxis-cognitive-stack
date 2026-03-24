# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Safety Roles
# ═══════════════════════════════════════════════════════════════════════════════

from dataclasses import dataclass
from typing import Dict, List

from .role_schema import RoleDefinition, PermissionSet


@dataclass
class SafetyRole:
    """Safety role configuration."""
    name: str
    description: str
    authority_level: int
    permissions: List[str]
    responsibilities: List[str]


SAFETY_ROLES: Dict[str, SafetyRole] = {
    "SafetyGuardAgent": SafetyRole(
        name="SafetyGuardAgent",
        description="Primary safety monitoring and intervention",
        authority_level=95,
        permissions=[
            "safety.*",
            "override.safety",
            "halt.execution",
            "block.action",
            "audit.safety",
        ],
        responsibilities=[
            "Safety monitoring",
            "Threat detection",
            "Emergency intervention",
            "Safety policy enforcement",
            "Incident logging",
        ],
    ),
    
    "ContentFilterAgent": SafetyRole(
        name="ContentFilterAgent",
        description="Filters and validates content for safety",
        authority_level=80,
        permissions=[
            "content.filter",
            "content.block",
            "content.flag",
            "moderation.*",
        ],
        responsibilities=[
            "Content moderation",
            "Harmful content detection",
            "Content blocking",
            "Filter maintenance",
            "False positive review",
        ],
    ),
    
    "BoundaryEnforcerAgent": SafetyRole(
        name="BoundaryEnforcerAgent",
        description="Enforces operational boundaries",
        authority_level=85,
        permissions=[
            "boundaries.*",
            "limits.enforce",
            "scope.validate",
            "permissions.check",
        ],
        responsibilities=[
            "Boundary enforcement",
            "Scope validation",
            "Permission verification",
            "Limit monitoring",
            "Violation reporting",
        ],
    ),
    
    "EthicsAgent": SafetyRole(
        name="EthicsAgent",
        description="Evaluates ethical implications",
        authority_level=85,
        permissions=[
            "ethics.*",
            "review.ethical",
            "guidance.provide",
            "concerns.escalate",
        ],
        responsibilities=[
            "Ethical evaluation",
            "Bias detection",
            "Fairness assessment",
            "Ethical guidance",
            "Values alignment",
        ],
    ),
    
    "AuditAgent": SafetyRole(
        name="AuditAgent",
        description="Audits actions and decisions",
        authority_level=75,
        permissions=[
            "audit.*",
            "logs.read",
            "traces.access",
            "reports.create",
        ],
        responsibilities=[
            "Action auditing",
            "Decision tracking",
            "Compliance verification",
            "Audit reporting",
            "Trail maintenance",
        ],
    ),
    
    "IncidentResponderAgent": SafetyRole(
        name="IncidentResponderAgent",
        description="Responds to safety incidents",
        authority_level=90,
        permissions=[
            "incident.*",
            "response.*",
            "mitigation.*",
            "escalation.safety",
        ],
        responsibilities=[
            "Incident response",
            "Damage mitigation",
            "Recovery coordination",
            "Post-incident analysis",
            "Prevention recommendations",
        ],
    ),
}


def get_safety_role_definition(name: str) -> RoleDefinition:
    """Convert safety role to RoleDefinition."""
    if name not in SAFETY_ROLES:
        raise ValueError(f"Unknown safety role: {name}")
    
    role = SAFETY_ROLES[name]
    
    return RoleDefinition(
        name=role.name,
        category="safety",
        description=role.description,
        permissions=PermissionSet(permissions=set(role.permissions)),
        authority_level=role.authority_level,
        can_escalate=True,
        can_override=True,
        responsibilities=role.responsibilities,
    )


def list_safety_roles() -> List[str]:
    """List all safety role names."""
    return list(SAFETY_ROLES.keys())

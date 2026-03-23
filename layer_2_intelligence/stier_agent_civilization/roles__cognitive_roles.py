# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Cognitive Roles
# ═══════════════════════════════════════════════════════════════════════════════

from dataclasses import dataclass
from typing import Dict, List

from .role_schema import RoleDefinition, PermissionSet


@dataclass
class CognitiveRole:
    """Cognitive role configuration."""
    name: str
    description: str
    authority_level: int
    permissions: List[str]
    responsibilities: List[str]


COGNITIVE_ROLES: Dict[str, CognitiveRole] = {
    "ReasoningAgent": CognitiveRole(
        name="ReasoningAgent",
        description="Performs logical reasoning and inference",
        authority_level=65,
        permissions=[
            "reasoning.*",
            "inference.*",
            "knowledge.read",
            "conclusions.create",
        ],
        responsibilities=[
            "Logical reasoning",
            "Inference generation",
            "Argument evaluation",
            "Conclusion formation",
            "Logic validation",
        ],
    ),
    
    "PlanningAgent": CognitiveRole(
        name="PlanningAgent",
        description="Creates and evaluates plans",
        authority_level=70,
        permissions=[
            "planning.*",
            "strategy.propose",
            "goals.decompose",
            "constraints.evaluate",
        ],
        responsibilities=[
            "Plan creation",
            "Goal decomposition",
            "Resource planning",
            "Contingency planning",
            "Plan optimization",
        ],
    ),
    
    "AnalysisAgent": CognitiveRole(
        name="AnalysisAgent",
        description="Analyzes data and situations",
        authority_level=55,
        permissions=[
            "analysis.*",
            "data.read",
            "patterns.detect",
            "insights.create",
        ],
        responsibilities=[
            "Data analysis",
            "Pattern recognition",
            "Insight generation",
            "Trend analysis",
            "Comparative analysis",
        ],
    ),
    
    "ResearchAgent": CognitiveRole(
        name="ResearchAgent",
        description="Conducts research and information gathering",
        authority_level=50,
        permissions=[
            "research.*",
            "search.*",
            "knowledge.gather",
            "sources.access",
        ],
        responsibilities=[
            "Information gathering",
            "Source verification",
            "Research synthesis",
            "Knowledge compilation",
            "Citation management",
        ],
    ),
    
    "CreativeAgent": CognitiveRole(
        name="CreativeAgent",
        description="Generates creative solutions and content",
        authority_level=55,
        permissions=[
            "creative.*",
            "generation.*",
            "ideation.*",
        ],
        responsibilities=[
            "Idea generation",
            "Creative problem solving",
            "Content creation",
            "Innovation proposals",
            "Alternative solutions",
        ],
    ),
    
    "CriticAgent": CognitiveRole(
        name="CriticAgent",
        description="Evaluates and critiques outputs",
        authority_level=60,
        permissions=[
            "critique.*",
            "evaluation.*",
            "feedback.create",
            "quality.assess",
        ],
        responsibilities=[
            "Output evaluation",
            "Quality assessment",
            "Constructive feedback",
            "Improvement suggestions",
            "Standard enforcement",
        ],
    ),
    
    "MemoryAgent": CognitiveRole(
        name="MemoryAgent",
        description="Manages memory and context",
        authority_level=50,
        permissions=[
            "memory.*",
            "context.*",
            "recall.*",
            "storage.*",
        ],
        responsibilities=[
            "Memory management",
            "Context maintenance",
            "Information recall",
            "Memory optimization",
            "Context summarization",
        ],
    ),
}


def get_cognitive_role_definition(name: str) -> RoleDefinition:
    """Convert cognitive role to RoleDefinition."""
    if name not in COGNITIVE_ROLES:
        raise ValueError(f"Unknown cognitive role: {name}")
    
    role = COGNITIVE_ROLES[name]
    
    return RoleDefinition(
        name=role.name,
        category="cognitive",
        description=role.description,
        permissions=PermissionSet(permissions=set(role.permissions)),
        authority_level=role.authority_level,
        can_escalate=True,
        can_override=False,
        responsibilities=role.responsibilities,
    )


def list_cognitive_roles() -> List[str]:
    """List all cognitive role names."""
    return list(COGNITIVE_ROLES.keys())

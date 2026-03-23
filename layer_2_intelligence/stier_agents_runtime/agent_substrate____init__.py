"""
AgentSubstrate - Complete Agent Infrastructure System

Version: 1.0.0
"""

from .schemas import (
    # Enums
    AgentState,
    AgentRole,
    PermissionScope,
    PermissionAction,
    TrustLevel,
    ReputationTier,
    CollaborationMode,
    MemoryIsolation,
    # DataClasses
    AgentIdentity,
    AgentCredentials,
    RoleDefinition,
    AgentCapability,
    Permission,
    PermissionRequest,
    AgentMemoryVault,
    MemoryAccessGrant,
    LifecycleEvent,
    AgentConfiguration,
    TrustScore,
    ReputationScore,
    PerformanceMetrics,
    GovernanceRecord,
    PolicyViolation,
    CollaborationSession,
    AgentMessage,
    ConsensusProposal,
    AgentRoutingDecision,
    AgentCapabilityMatch,
    AgentStatistics,
)

from .agent_identity import AgentIdentitySystem
from .agent_registry import AgentRegistry
from .agent_roles import AgentRolesSystem
from .agent_permissions import AgentPermissionsSystem
from .agent_memory import AgentMemorySystem
from .agent_lifecycle import AgentLifecycleSystem
from .agent_trust import AgentTrustSystem
from .agent_reputation import AgentReputationSystem
from .agent_governance import AgentGovernanceSystem
from .agent_collaboration import AgentCollaborationSystem
from .agent_router import AgentRouter

__version__ = "1.0.0"

__all__ = [
    # Version
    "__version__",
    
    # Enums
    "AgentState",
    "AgentRole",
    "PermissionScope",
    "PermissionAction",
    "TrustLevel",
    "ReputationTier",
    "CollaborationMode",
    "MemoryIsolation",
    
    # DataClasses
    "AgentIdentity",
    "AgentCredentials",
    "RoleDefinition",
    "AgentCapability",
    "Permission",
    "PermissionRequest",
    "AgentMemoryVault",
    "MemoryAccessGrant",
    "LifecycleEvent",
    "AgentConfiguration",
    "TrustScore",
    "ReputationScore",
    "PerformanceMetrics",
    "GovernanceRecord",
    "PolicyViolation",
    "CollaborationSession",
    "AgentMessage",
    "ConsensusProposal",
    "AgentRoutingDecision",
    "AgentCapabilityMatch",
    "AgentStatistics",
    
    # Systems
    "AgentIdentitySystem",
    "AgentRegistry",
    "AgentRolesSystem",
    "AgentPermissionsSystem",
    "AgentMemorySystem",
    "AgentLifecycleSystem",
    "AgentTrustSystem",
    "AgentReputationSystem",
    "AgentGovernanceSystem",
    "AgentCollaborationSystem",
    "AgentRouter",
]

# Module-level documentation
__doc__ = """
AgentSubstrate v1.0.0 - Complete Agent Infrastructure System

Transform S_TIER_LLM_CORE into an agent-native AI operating system.

Features:
- Cryptographic identity and authentication
- Role-based access control (10 built-in roles)
- Permission engine (RBAC/ABAC)
- Memory isolation (5 levels)
- Lifecycle state machine (9 states)
- Trust modeling (6 levels)
- Reputation scoring (6 tiers)
- Governance integration
- Multi-agent collaboration (6 modes)
- Intelligent routing

Quick Start:
    from agent_substrate import (
        AgentIdentitySystem,
        AgentRegistry,
        AgentRole,
        MemoryIsolation,
    )
    
    # Create identity
    identity_system = AgentIdentitySystem()
    identity = await identity_system.create_identity(
        agent_type="specialist",
    )
    
    # Register agent
    registry = AgentRegistry()
    await registry.register_agent(identity=identity)
    
    # Assign role
    roles = AgentRolesSystem()
    await roles.assign_role(identity.agent_id, AgentRole.SPECIALIST)

See README.md for complete documentation.
"""

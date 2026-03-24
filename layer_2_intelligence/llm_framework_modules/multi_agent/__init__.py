"""
Multi-Agent Systems & Coordination
===================================

Enable multiple AI agents to collaborate, communicate, and coordinate.

This module provides:
- Agent definitions with roles, capabilities, and goals
- Communication protocols and message passing
- Coordination mechanisms (voting, consensus, delegation)
- Task allocation and workload distribution
- Collaborative problem solving
- Agent organizations and hierarchies
"""

from .core import (
    MultiAgentModule,
    Agent,
    AgentType,
    AgentRole,
    AgentCapability,
    AgentGoal,
    AgentState
)

from .communication import (
    CommunicationProtocol,
    Message,
    MessageType,
    MessagePriority,
    Conversation,
    BroadcastChannel,
    DirectMessaging
)

from .coordination import (
    CoordinationMechanism,
    VotingSystem,
    VoteType,
    ConsensusBuilder,
    ConsensusAlgorithm,
    DelegationManager,
    Task,
    TaskStatus
)

from .task_allocation import (
    TaskAllocator,
    AllocationStrategy,
    WorkloadBalancer,
    SkillMatcher,
    ResourceConstraint,
    Allocation
)

from .collaboration import (
    CollaborationFramework,
    CollaborativeTask,
    TeamFormation,
    RoleAssignment,
    SharedKnowledge,
    CollaborationPattern
)

from .organization import (
    AgentOrganization,
    OrganizationType,
    Hierarchy,
    Team,
    Coalition,
    OrganizationStructure
)

__all__ = [
    # Core
    'MultiAgentModule',
    'Agent',
    'AgentType',
    'AgentRole',
    'AgentCapability',
    'AgentGoal',
    'AgentState',
    
    # Communication
    'CommunicationProtocol',
    'Message',
    'MessageType',
    'MessagePriority',
    'Conversation',
    'BroadcastChannel',
    'DirectMessaging',
    
    # Coordination
    'CoordinationMechanism',
    'VotingSystem',
    'VoteType',
    'ConsensusBuilder',
    'ConsensusAlgorithm',
    'DelegationManager',
    'Task',
    'TaskStatus',
    
    # Task Allocation
    'TaskAllocator',
    'AllocationStrategy',
    'WorkloadBalancer',
    'SkillMatcher',
    'ResourceConstraint',
    'Allocation',
    
    # Collaboration
    'CollaborationFramework',
    'CollaborativeTask',
    'TeamFormation',
    'RoleAssignment',
    'SharedKnowledge',
    'CollaborationPattern',
    
    # Organization
    'AgentOrganization',
    'OrganizationType',
    'Hierarchy',
    'Team',
    'Coalition',
    'OrganizationStructure'
]

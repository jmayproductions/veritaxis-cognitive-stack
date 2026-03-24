"""
AgentSubstrate Type System

Complete type definitions for agent infrastructure.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any


# ============================================================================
# ENUMS
# ============================================================================


class AgentState(str, Enum):
    """Agent lifecycle states."""
    CREATED = "created"
    INITIALIZING = "initializing"
    ACTIVE = "active"
    IDLE = "idle"
    SUSPENDED = "suspended"
    EVOLVING = "evolving"
    RETIRING = "retiring"
    RETIRED = "retired"
    TERMINATED = "terminated"


class AgentRole(str, Enum):
    """Agent role types."""
    ORCHESTRATOR = "orchestrator"
    SPECIALIST = "specialist"
    RESEARCHER = "researcher"
    EXECUTOR = "executor"
    VALIDATOR = "validator"
    MONITOR = "monitor"
    COORDINATOR = "coordinator"
    ANALYST = "analyst"
    PLANNER = "planner"
    RESPONDER = "responder"
    CUSTOM = "custom"


class PermissionScope(str, Enum):
    """Permission scope levels."""
    GLOBAL = "global"
    DOMAIN = "domain"
    RESOURCE = "resource"
    AGENT = "agent"
    SELF = "self"


class PermissionAction(str, Enum):
    """Permission action types."""
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"
    GRANT = "grant"
    REVOKE = "revoke"
    ADMIN = "admin"


class TrustLevel(str, Enum):
    """Trust level classifications."""
    UNTRUSTED = "untrusted"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERIFIED = "verified"
    CRITICAL = "critical"


class ReputationTier(str, Enum):
    """Reputation tier classifications."""
    NOVICE = "novice"
    APPRENTICE = "apprentice"
    COMPETENT = "competent"
    PROFICIENT = "proficient"
    EXPERT = "expert"
    MASTER = "master"


class CollaborationMode(str, Enum):
    """Agent collaboration modes."""
    INDEPENDENT = "independent"
    COOPERATIVE = "cooperative"
    COMPETITIVE = "competitive"
    HIERARCHICAL = "hierarchical"
    CONSENSUS = "consensus"
    SWARM = "swarm"


class MemoryIsolation(str, Enum):
    """Memory isolation levels."""
    NONE = "none"
    SOFT = "soft"
    MEDIUM = "medium"
    STRICT = "strict"
    MAXIMUM = "maximum"


# ============================================================================
# IDENTITY & AUTHENTICATION
# ============================================================================


@dataclass
class AgentIdentity:
    """Agent identity with cryptographic proof."""
    agent_id: str
    public_key: str
    agent_type: str
    creation_time: datetime
    creator_id: Optional[str] = None
    parent_id: Optional[str] = None
    lineage: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentCredentials:
    """Agent authentication credentials."""
    agent_id: str
    public_key: str
    signature: str
    timestamp: datetime
    nonce: str
    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# ROLES & CAPABILITIES
# ============================================================================


@dataclass
class RoleDefinition:
    """Role definition with capabilities."""
    role_id: str
    role_type: AgentRole
    name: str
    description: str
    capabilities: Set[str]
    authority_level: int  # 0-10
    resource_limits: Dict[str, Any]
    requirements: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentCapability:
    """Individual agent capability."""
    capability_id: str
    name: str
    description: str
    category: str
    proficiency: float  # 0.0-1.0
    verified: bool = False
    evidence: List[str] = field(default_factory=list)


# ============================================================================
# PERMISSIONS
# ============================================================================


@dataclass
class Permission:
    """Permission grant."""
    permission_id: str
    agent_id: str
    resource_type: str
    resource_id: str
    action: PermissionAction
    scope: PermissionScope
    granted_by: str
    granted_at: datetime
    expires_at: Optional[datetime] = None
    conditions: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PermissionRequest:
    """Permission request."""
    request_id: str
    agent_id: str
    resource_type: str
    resource_id: str
    action: PermissionAction
    scope: PermissionScope
    justification: str
    requested_at: datetime


# ============================================================================
# MEMORY
# ============================================================================


@dataclass
class AgentMemoryVault:
    """Agent-isolated memory vault."""
    vault_id: str
    agent_id: str
    isolation_level: MemoryIsolation
    storage_limit: int  # bytes
    storage_used: int
    memory_segments: Dict[str, str]
    shared_segments: Set[str] = field(default_factory=set)
    access_log: List[str] = field(default_factory=list)


@dataclass
class MemoryAccessGrant:
    """Memory access grant for sharing."""
    grant_id: str
    owner_agent_id: str
    grantee_agent_id: str
    segment_id: str
    access_level: str
    granted_at: datetime
    expires_at: Optional[datetime] = None


# ============================================================================
# LIFECYCLE
# ============================================================================


@dataclass
class LifecycleEvent:
    """Agent lifecycle event."""
    event_id: str
    agent_id: str
    event_type: str
    from_state: AgentState
    to_state: AgentState
    timestamp: datetime
    triggered_by: str
    reason: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentConfiguration:
    """Agent runtime configuration."""
    agent_id: str
    roles: Set[str]
    capabilities: Set[str]
    memory_limit: int
    compute_budget: float
    permissions: Set[str]
    collaboration_modes: Set[CollaborationMode]
    parameters: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# TRUST & REPUTATION
# ============================================================================


@dataclass
class TrustScore:
    """Agent trust score."""
    agent_id: str
    trust_level: TrustLevel
    trust_score: float  # 0.0-1.0
    reliability: float
    security: float
    compliance: float
    transparency: float
    calculated_at: datetime
    evidence: List[str] = field(default_factory=list)


@dataclass
class ReputationScore:
    """Agent reputation score."""
    agent_id: str
    reputation_tier: ReputationTier
    reputation_score: int  # 0-1000
    success_rate: float
    performance_score: float
    contribution_score: float
    peer_rating: float
    calculated_at: datetime
    achievements: List[str] = field(default_factory=list)


@dataclass
class PerformanceMetrics:
    """Agent performance metrics."""
    agent_id: str
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    average_duration: float
    average_quality: float
    resource_efficiency: float
    error_rate: float
    uptime_percentage: float


# ============================================================================
# GOVERNANCE
# ============================================================================


@dataclass
class GovernanceRecord:
    """Agent governance record."""
    record_id: str
    agent_id: str
    record_type: str
    action: str
    timestamp: datetime
    outcome: str
    compliance_status: str
    audit_trail: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PolicyViolation:
    """Policy violation record."""
    violation_id: str
    agent_id: str
    policy_id: str
    violation_type: str
    severity: str
    detected_at: datetime
    resolution_status: str
    remediation: Optional[str] = None


# ============================================================================
# COLLABORATION
# ============================================================================


@dataclass
class CollaborationSession:
    """Multi-agent collaboration session."""
    session_id: str
    participant_ids: Set[str]
    coordinator_id: str
    mode: CollaborationMode
    objective: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    status: str
    outcomes: List[str] = field(default_factory=list)


@dataclass
class AgentMessage:
    """Inter-agent message."""
    message_id: str
    from_agent_id: str
    to_agent_id: str
    message_type: str
    content: Dict[str, Any]
    timestamp: datetime
    requires_response: bool = False
    parent_message_id: Optional[str] = None


@dataclass
class ConsensusProposal:
    """Consensus proposal for collaborative decision."""
    proposal_id: str
    proposer_id: str
    proposal_type: str
    content: Dict[str, Any]
    votes: Dict[str, str]  # agent_id -> vote
    threshold: float
    status: str
    created_at: datetime
    decided_at: Optional[datetime] = None


# ============================================================================
# ROUTING
# ============================================================================


@dataclass
class AgentRoutingDecision:
    """Agent-aware routing decision."""
    decision_id: str
    task_id: str
    selected_agent_id: str
    routing_criteria: Dict[str, float]
    confidence: float
    alternatives: List[str]
    timestamp: datetime


@dataclass
class AgentCapabilityMatch:
    """Agent capability matching result."""
    agent_id: str
    capability_id: str
    match_score: float  # 0.0-1.0
    proficiency: float
    availability: float
    trust_score: float
    reputation_score: float


# ============================================================================
# STATISTICS
# ============================================================================


@dataclass
class AgentStatistics:
    """Agent substrate statistics."""
    total_agents: int
    active_agents: int
    suspended_agents: int
    retired_agents: int
    total_roles: int
    total_permissions: int
    total_collaborations: int
    average_trust_score: float
    average_reputation_score: float

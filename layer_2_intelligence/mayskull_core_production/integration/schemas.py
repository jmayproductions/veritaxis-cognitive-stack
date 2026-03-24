"""
MaySkull Integration Core Schemas v1.0.0

Complete type system for the system fusion kernel.
Defines all types for graph-native integration across MAYSKULL.
"""

from datetime import datetime
from enum import Enum, auto
from dataclasses import dataclass, field
from typing import (
    Dict, List, Optional, Any, Set, Tuple,
    Callable, Union, TypeVar, Generic
)
from uuid import UUID, uuid4


# =============================================================================
# CORE ENUMS
# =============================================================================

class NodeType(Enum):
    """Types of nodes in the system graph"""
    # Core modules
    MODULE = "module"
    SERVICE = "service"
    COMPONENT = "component"
    SUBSYSTEM = "subsystem"
    
    # Intelligence
    MODEL = "model"
    ROUTER = "router"
    COGNITIVE = "cognitive"
    
    # Data
    SCHEMA = "schema"
    MEMORY = "memory"
    STORE = "store"
    INDEX = "index"
    
    # Identity
    IDENTITY = "identity"
    AUTHORITY = "authority"
    TRUST_ROOT = "trust_root"
    NAMESPACE = "namespace"
    
    # Governance
    POLICY = "policy"
    AUDIT = "audit"
    LINEAGE = "lineage"
    
    # Economics
    COST_MODEL = "cost_model"
    PROFIT_CENTER = "profit_center"
    BUDGET = "budget"
    
    # Learning
    FEEDBACK = "feedback"
    EVOLUTION = "evolution"
    OPTIMIZATION = "optimization"
    
    # Agents
    AGENT = "agent"
    TOOL = "tool"
    WORKFLOW = "workflow"
    
    # Orchestration
    PIPELINE = "pipeline"
    TASK = "task"
    SCHEDULER = "scheduler"
    
    # External
    API = "api"
    ENDPOINT = "endpoint"
    INTEGRATION = "integration"
    
    # UI
    UI_COMPONENT = "ui_component"
    BINDING = "binding"
    VIEW = "view"


class EdgeType(Enum):
    """Types of edges in the system graph"""
    # Structural
    CONTAINS = "contains"
    DEPENDS_ON = "depends_on"
    EXTENDS = "extends"
    IMPLEMENTS = "implements"
    
    # Data flow
    DATA_FLOW = "data_flow"
    EVENT_FLOW = "event_flow"
    MESSAGE_FLOW = "message_flow"
    
    # Control flow
    INVOKES = "invokes"
    DELEGATES = "delegates"
    ORCHESTRATES = "orchestrates"
    
    # Authority
    AUTHORIZES = "authorizes"
    GOVERNS = "governs"
    AUDITS = "audits"
    
    # Economic
    FUNDS = "funds"
    COSTS = "costs"
    PROFITS = "profits"
    
    # Learning
    LEARNS_FROM = "learns_from"
    OPTIMIZES = "optimizes"
    EVOLVES = "evolves"
    
    # Memory
    READS = "reads"
    WRITES = "writes"
    CACHES = "caches"
    
    # Integration
    TRANSLATES = "translates"
    MAPS_TO = "maps_to"
    BRIDGES = "bridges"


class NodeState(Enum):
    """State of a node in the system graph"""
    UNKNOWN = "unknown"
    INITIALIZING = "initializing"
    READY = "ready"
    ACTIVE = "active"
    IDLE = "idle"
    LOADING = "loading"
    PROCESSING = "processing"
    DEGRADED = "degraded"
    FAILED = "failed"
    SHUTDOWN = "shutdown"
    MAINTENANCE = "maintenance"


class FusionState(Enum):
    """State of fusion operations"""
    PENDING = "pending"
    DISCOVERING = "discovering"
    MAPPING = "mapping"
    VALIDATING = "validating"
    FUSING = "fusing"
    VERIFYING = "verifying"
    ACTIVE = "active"
    FAILED = "failed"
    ROLLBACK = "rollback"


class CompatibilityMode(Enum):
    """Compatibility modes"""
    STRICT = "strict"
    RELAXED = "relaxed"
    HYBRID = "hybrid"
    LEGACY = "legacy"
    MIGRATION = "migration"


class SchemaVersion(Enum):
    """Schema versioning strategy"""
    SEMANTIC = "semantic"
    DATE_BASED = "date_based"
    INCREMENTAL = "incremental"
    HASH_BASED = "hash_based"


class MigrationStrategy(Enum):
    """Migration strategies"""
    HOT = "hot"           # Live migration
    COLD = "cold"         # Offline migration
    ROLLING = "rolling"   # Gradual rollout
    SHADOW = "shadow"     # Shadow testing
    CANARY = "canary"     # Canary deployment


class IntegrationScope(Enum):
    """Integration scopes"""
    FULL = "full"
    PARTIAL = "partial"
    SELECTIVE = "selective"
    ISOLATED = "isolated"


class DiscoveryMethod(Enum):
    """Discovery methods"""
    INTROSPECTION = "introspection"
    REGISTRY = "registry"
    SCAN = "scan"
    MANIFEST = "manifest"
    HYBRID = "hybrid"


# =============================================================================
# CORE DATA STRUCTURES
# =============================================================================

@dataclass
class GraphNode:
    """Node in the system graph"""
    node_id: UUID
    node_type: NodeType
    name: str
    namespace: str
    version: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    properties: Dict[str, Any] = field(default_factory=dict)
    capabilities: List[str] = field(default_factory=list)
    dependencies: List[UUID] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    active: bool = True
    
    def __hash__(self):
        return hash(self.node_id)


@dataclass
class GraphEdge:
    """Edge in the system graph"""
    edge_id: UUID
    edge_type: EdgeType
    source_id: UUID
    target_id: UUID
    weight: float = 1.0
    bidirectional: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    constraints: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    active: bool = True
    
    def __hash__(self):
        return hash(self.edge_id)


@dataclass
class SystemGraph:
    """Complete system graph"""
    graph_id: UUID
    name: str
    version: str
    nodes: Dict[UUID, GraphNode] = field(default_factory=dict)
    edges: Dict[UUID, GraphEdge] = field(default_factory=dict)
    adjacency: Dict[UUID, Set[UUID]] = field(default_factory=dict)
    reverse_adjacency: Dict[UUID, Set[UUID]] = field(default_factory=dict)
    node_index: Dict[str, UUID] = field(default_factory=dict)  # name -> node_id
    type_index: Dict[NodeType, Set[UUID]] = field(default_factory=dict)
    namespace_index: Dict[str, Set[UUID]] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SchemaDefinition:
    """Schema definition"""
    schema_id: UUID
    name: str
    version: str
    namespace: str
    fields: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    required: List[str] = field(default_factory=list)
    constraints: Dict[str, Any] = field(default_factory=dict)
    extends: Optional[UUID] = None
    compatible_with: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SchemaMapping:
    """Schema mapping between systems"""
    mapping_id: UUID
    source_schema: UUID
    target_schema: UUID
    field_mappings: Dict[str, str] = field(default_factory=dict)
    transformations: Dict[str, Callable] = field(default_factory=dict)
    defaults: Dict[str, Any] = field(default_factory=dict)
    bidirectional: bool = False
    lossy: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryRegion:
    """Memory region in the unified topology"""
    region_id: UUID
    name: str
    region_type: str
    capacity_bytes: int
    used_bytes: int = 0
    owner_namespace: str = "global"
    visibility: str = "private"
    permissions: Dict[str, List[str]] = field(default_factory=dict)
    indices: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryTopology:
    """Unified memory topology"""
    topology_id: UUID
    regions: Dict[UUID, MemoryRegion] = field(default_factory=dict)
    region_graph: Dict[UUID, Set[UUID]] = field(default_factory=dict)
    index_map: Dict[str, UUID] = field(default_factory=dict)
    permission_matrix: Dict[str, Dict[str, List[str]]] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RoutingRule:
    """Routing rule in the unified router"""
    rule_id: UUID
    name: str
    priority: int
    conditions: Dict[str, Any] = field(default_factory=dict)
    actions: List[Dict[str, Any]] = field(default_factory=list)
    fallback: Optional[UUID] = None
    cognitive_weight: float = 0.0
    economic_weight: float = 0.0
    governance_weight: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RoutingDecision:
    """Routing decision from the unified router"""
    decision_id: UUID
    request_id: UUID
    rule_id: UUID
    route: List[UUID]
    scores: Dict[str, float] = field(default_factory=dict)
    reasoning: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IdentityBinding:
    """Identity binding in the unified model"""
    binding_id: UUID
    identity_id: UUID
    namespace: str
    authority: UUID
    trust_level: float
    permissions: List[str] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    valid_from: datetime = field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = None
    revoked: bool = False


@dataclass
class TrustRoot:
    """Trust root in the identity hierarchy"""
    root_id: UUID
    name: str
    public_key: str
    algorithm: str
    children: List[UUID] = field(default_factory=list)
    delegations: Dict[UUID, List[str]] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GovernancePolicy:
    """Governance policy in the unified fabric"""
    policy_id: UUID
    name: str
    version: str
    scope: str
    rules: List[Dict[str, Any]] = field(default_factory=list)
    enforcement: str = "strict"
    exceptions: List[Dict[str, Any]] = field(default_factory=list)
    audit_required: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditRecord:
    """Audit record in the unified trail"""
    record_id: UUID
    timestamp: datetime
    actor_id: UUID
    action: str
    resource: str
    outcome: str
    policy_id: Optional[UUID] = None
    details: Dict[str, Any] = field(default_factory=dict)
    lineage: List[UUID] = field(default_factory=list)


@dataclass
class EconomicModel:
    """Economic model in the unified system"""
    model_id: UUID
    name: str
    cost_centers: Dict[str, Dict[str, float]] = field(default_factory=dict)
    profit_centers: Dict[str, Dict[str, float]] = field(default_factory=dict)
    budgets: Dict[str, float] = field(default_factory=dict)
    pricing_rules: List[Dict[str, Any]] = field(default_factory=list)
    roi_models: Dict[str, Callable] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LearningGraph:
    """Learning graph in the unified system"""
    graph_id: UUID
    feedback_sources: Dict[UUID, Dict[str, Any]] = field(default_factory=dict)
    evolution_rules: List[Dict[str, Any]] = field(default_factory=list)
    optimization_targets: Dict[str, float] = field(default_factory=dict)
    learning_rate: float = 0.01
    memory_integration: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentRegistration:
    """Agent registration in the unified registry"""
    registration_id: UUID
    agent_id: UUID
    agent_type: str
    capabilities: List[str] = field(default_factory=list)
    tools: List[UUID] = field(default_factory=list)
    memory_regions: List[UUID] = field(default_factory=list)
    governance_policies: List[UUID] = field(default_factory=list)
    economic_budget: float = 0.0
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FusionResult:
    """Result of a fusion operation"""
    fusion_id: UUID
    fusion_type: str
    state: FusionState
    source_systems: List[str]
    target_system: str
    mappings_created: int = 0
    nodes_fused: int = 0
    edges_created: int = 0
    conflicts_resolved: int = 0
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def success(self) -> bool:
        return self.state == FusionState.ACTIVE and len(self.errors) == 0


@dataclass
class DiscoveryResult:
    """Result of a discovery operation"""
    discovery_id: UUID
    method: DiscoveryMethod
    scope: str
    modules_found: List[Dict[str, Any]] = field(default_factory=list)
    schemas_found: List[Dict[str, Any]] = field(default_factory=list)
    apis_found: List[Dict[str, Any]] = field(default_factory=list)
    services_found: List[Dict[str, Any]] = field(default_factory=list)
    configs_found: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MigrationPlan:
    """Migration plan for system integration"""
    plan_id: UUID
    name: str
    strategy: MigrationStrategy
    phases: List[Dict[str, Any]] = field(default_factory=list)
    rollback_points: List[Dict[str, Any]] = field(default_factory=list)
    validations: List[Dict[str, Any]] = field(default_factory=list)
    estimated_duration_seconds: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CompatibilityReport:
    """Compatibility assessment report"""
    report_id: UUID
    source_version: str
    target_version: str
    compatible: bool
    breaking_changes: List[Dict[str, Any]] = field(default_factory=list)
    deprecated_features: List[str] = field(default_factory=list)
    migration_required: bool = False
    migration_complexity: str = "low"
    recommendations: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SystemNode:
    """System node wrapper for GraphNode"""
    node_id: UUID
    node_type: NodeType
    name: str
    namespace: str
    version: str
    state: NodeState = NodeState.UNKNOWN
    metadata: Dict[str, Any] = field(default_factory=dict)
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SystemEdge:
    """System edge wrapper for GraphEdge"""
    edge_id: UUID
    edge_type: EdgeType
    source_id: UUID
    target_id: UUID
    weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FusedSchema:
    """Fused schema definition"""
    schema_id: UUID
    name: str
    version: str
    fields: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SchemaCompatibility:
    """Schema compatibility information"""
    source_schema_id: UUID
    target_schema_id: UUID
    compatible: bool = True
    breaking_changes: List[str] = field(default_factory=list)
    migration_required: bool = False


@dataclass
class IntegrationConfig:
    """Integration configuration"""
    config_id: UUID
    enabled: bool = True
    auto_discovery: bool = True
    schema_fusion: bool = True
    memory_fusion: bool = True
    routing_fusion: bool = True
    identity_fusion: bool = True
    governance_fusion: bool = True
    economic_fusion: bool = True
    learning_fusion: bool = True
    agent_fusion: bool = True
    orchestration_fusion: bool = True
    ui_fusion: bool = True
    legacy_support: bool = True
    compatibility_mode: CompatibilityMode = CompatibilityMode.HYBRID
    discovery_method: DiscoveryMethod = DiscoveryMethod.HYBRID
    migration_strategy: MigrationStrategy = MigrationStrategy.ROLLING
    metadata: Dict[str, Any] = field(default_factory=dict)

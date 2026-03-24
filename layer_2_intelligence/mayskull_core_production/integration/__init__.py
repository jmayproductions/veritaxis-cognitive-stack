"""
MaySkullIntegrationCore v1.0.0 - System Fusion Kernel

Deep integration layer that fuses ALL MaySkull systems into a unified AI organism.
This is NOT glue, NOT middleware, NOT an adapter - this is a system fusion kernel.

Every module = node. Every interaction = edge. Every data flow = typed relationship.
"""
from .schemas import (
    NodeType, EdgeType, NodeState, SystemNode, SystemEdge,
    FusedSchema, SchemaVersion, SchemaCompatibility,
    GraphNode, GraphEdge, SystemGraph, SchemaDefinition, SchemaMapping
)

# Multimodal Integration (Phase 3.6)
from .multimodal_orchestrator import (
    MultimodalOrchestrator,
    WorkflowType,
    MultimodalInput,
    MultimodalOutput
)

from .end_to_end_workflows import (
    MultimodalWorkflows,
    WorkflowResult
)

from .performance_benchmarks import (
    MultimodalBenchmarks,
    BenchmarkResult,
    run_benchmarks
)

# Export core integration types
__all__ = [
    'NodeType', 'EdgeType', 'NodeState',
    'SystemNode', 'SystemEdge', 'FusedSchema',
    'SchemaVersion', 'SchemaCompatibility',
    'GraphNode', 'GraphEdge', 'SystemGraph',
    'SchemaDefinition', 'SchemaMapping'
]

__version__ = "1.0.0"
__all__ = [
    # Core Types
    "NodeType", "EdgeType", "NodeState", "SystemNode", "SystemEdge",
    "FusedSchema", "SchemaVersion", "SchemaCompatibility",
    
    # Core Fusion
    "SystemGraph", "SchemaFusion",
    
    # Memory
    "MemoryType", "MemoryNode", "MemoryEdge", "MemoryFusion",
    
    # Routing
    "RouteType", "RouteState", "Route", "RoutingStrategy", "RoutingFusion",
    
    # Identity
    "IdentityType", "AuthState", "Identity", "IdentityRelation", "IdentityFusion",
    
    # Governance
    "PolicyType", "PolicyState", "ComplianceLevel", "Policy", "PolicyBinding", "GovernanceFusion",
    
    # Economic
    "ResourceType", "TransactionType", "Resource", "Transaction", "EconomicFusion",
    
    # Learning
    "LearningType", "ModelState", "LearningNode", "LearningFusion",
    # Agent
    "AgentType", "AgentState", "Agent", "AgentRelation", "AgentFusion",
    
    # Orchestration
    "TaskType", "TaskState", "Task", "Workflow", "OrchestrationFusion",
    
    # Config
    "ConfigSource", "ConfigEntry", "ConfigFusion",
    
    # API
    "APIType", "APIEndpoint", "APIRoute", "APIFusion",
    
    # Diagnostics
    "DiagnosticLevel", "HealthStatus", "DiagnosticEvent", "HealthCheck", "Metric", "DiagnosticsFusion",
    
    # Deployment
    "DeploymentState", "DeploymentTarget", "Deployment", "DeploymentPlan", "DeploymentFusion",
    
    # Distribution
    "DistroIntegrationState", "DistroIntegration", "DistributionFusion",
    
    # UI
    "UIFramework", "BindingType", "UIBinding", "UIComponent", "UIBindingFusion",
    
    # Legacy
    "LegacyType", "MappingStatus", "LegacyMapping", "LegacyMapper",
    
    # Compatibility
    "CompatMode", "MigrationPhase", "CompatibilityRule", "MigrationState", "CompatibilityLayer",
    
    # Multimodal Integration (Phase 3.6)
    "MultimodalOrchestrator",
    "WorkflowType",
    "MultimodalInput",
    "MultimodalOutput",
    "MultimodalWorkflows",
    "WorkflowResult",
    "MultimodalBenchmarks",
    "BenchmarkResult",
    "run_benchmarks",
]

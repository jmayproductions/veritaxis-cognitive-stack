"""
MaySkullIntegrationCore v1.0.0 - System Fusion Kernel

Deep integration layer that fuses ALL MaySkull systems into a unified AI organism.
This is NOT glue, NOT middleware, NOT an adapter - this is a system fusion kernel.

Every module = node. Every interaction = edge. Every data flow = typed relationship.
"""
from .schemas import (
    NodeType, EdgeType, NodeState, SystemNode, SystemEdge,
    FusedSchema, SchemaVersion, SchemaCompatibility
)
from .system_graph import SystemGraph
from .schema_fusion import SchemaFusion
from .memory_fusion import MemoryType, MemoryNode, MemoryEdge, MemoryFusion
from .routing_fusion import RouteType, RouteState, Route, RoutingStrategy, RoutingFusion
from .identity_fusion import IdentityType, AuthState, Identity, IdentityRelation, IdentityFusion
from .governance_fusion import PolicyType, PolicyState, ComplianceLevel, Policy, PolicyBinding, GovernanceFusion
from .economic_fusion import ResourceType, TransactionType, Resource, Transaction, EconomicFusion
from .learning_fusion import LearningType, ModelState, LearningNode, LearningFusion
from .agent_fusion import AgentType, AgentState, Agent, AgentRelation, AgentFusion
from .orchestration_fusion import TaskType, TaskState, Task, Workflow, OrchestrationFusion
from .config_fusion import ConfigSource, ConfigEntry, ConfigFusion
from .api_fusion import APIType, APIEndpoint, APIRoute, APIFusion
from .diagnostics_fusion import DiagnosticLevel, HealthStatus, DiagnosticEvent, HealthCheck, Metric, DiagnosticsFusion
from .deployment_fusion import DeploymentState, DeploymentTarget, Deployment, DeploymentPlan, DeploymentFusion
from .distribution_fusion import DistroIntegrationState, DistroIntegration, DistributionFusion
from .ui_binding_fusion import UIFramework, BindingType, UIBinding, UIComponent, UIBindingFusion
from .legacy_mapper import LegacyType, MappingStatus, LegacyMapping, LegacyMapper
from .compatibility_layer import CompatMode, MigrationPhase, CompatibilityRule, MigrationState, CompatibilityLayer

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
]

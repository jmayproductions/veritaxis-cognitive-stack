"""
Registries Package - Runtime Registry System
=============================================

Provides generic, thread-safe registries for runtime configuration.
Includes model, agent, tool, prompt template, and capability management.
"""

from S_TIER_LLM_CORE.registries.base import (
    Registry,
    SingletonRegistry,
    RegistryEntry,
    RegistryError,
    DuplicateKeyError,
    KeyNotFoundError
)

from S_TIER_LLM_CORE.registries.model_registry import (
    ModelRegistry,
    ModelInfo,
    ModelCapability,
    ModelTier,
    ModelPricing,
    ProviderInfo,
    get_model_registry,
    reset_model_registry
)

from S_TIER_LLM_CORE.registries.agent_registry import (
    AgentRegistry,
    AgentInfo,
    AgentType,
    AgentRole,
    AuthorityLevel,
    AgentTypeInfo,
    AgentRoleInfo,
    CoordinationPattern,
    AgentPolicies,
    get_agent_registry,
    reset_agent_registry
)

from S_TIER_LLM_CORE.registries.tool_registry import (
    ToolRegistry,
    ToolInfo,
    ToolCategory,
    RiskLevel,
    ParameterSchema,
    ReturnSchema,
    ToolExample,
    ToolConstraints,
    CategoryInfo,
    ToolPolicies,
    ExecutionPolicies,
    ConfirmationPolicies,
    SandboxPolicies,
    AuditPolicies,
    get_tool_registry,
    reset_tool_registry
)

from S_TIER_LLM_CORE.registries.prompt_registry import (
    PromptRegistry,
    PromptInfo,
    PromptCategory,
    TemplateFormat,
    VariableSpec,
    PromptVersion,
    get_prompt_registry,
    reset_prompt_registry
)

from S_TIER_LLM_CORE.registries.capability_registry import (
    CapabilityRegistry,
    CapabilityInfo,
    CapabilityStatus,
    CapabilityType,
    PerformanceLevel,
    DependencySpec,
    PerformanceCharacteristics,
    get_capability_registry,
    reset_capability_registry
)

from S_TIER_LLM_CORE.registries.pipeline_registry import (
    PipelineRegistry,
    PipelineInfo,
    PipelineType,
    StageType,
    ExecutionStrategy,
    StageInfo,
    StageParameter,
    get_pipeline_registry,
    reset_pipeline_registry
)

from S_TIER_LLM_CORE.registries.policy_registry import (
    PolicyRegistry,
    PolicyInfo,
    PolicyType,
    EnforcementLevel,
    ActionType,
    ComplianceFramework,
    RateLimitSpec,
    AccessRule,
    ContentFilter,
    PrivacyRule,
    ComplianceRequirement,
    AuditSpec,
    CostBudget,
    ResourceQuota,
    get_policy_registry,
    reset_policy_registry
)

__all__ = [
    # Base Registry
    "Registry",
    "SingletonRegistry",
    "RegistryEntry",
    "RegistryError",
    "DuplicateKeyError",
    "KeyNotFoundError",
    # Model Registry
    "ModelRegistry",
    "ModelInfo",
    "ModelCapability",
    "ModelTier",
    "ModelPricing",
    "ProviderInfo",
    "get_model_registry",
    "reset_model_registry",
    # Agent Registry
    "AgentRegistry",
    "AgentInfo",
    "AgentType",
    "AgentRole",
    "AuthorityLevel",
    "AgentTypeInfo",
    "AgentRoleInfo",
    "CoordinationPattern",
    "AgentPolicies",
    "get_agent_registry",
    "reset_agent_registry",
    # Tool Registry
    "ToolRegistry",
    "ToolInfo",
    "ToolCategory",
    "RiskLevel",
    "ParameterSchema",
    "ReturnSchema",
    "ToolExample",
    "ToolConstraints",
    "CategoryInfo",
    "ToolPolicies",
    "ExecutionPolicies",
    "ConfirmationPolicies",
    "SandboxPolicies",
    "AuditPolicies",
    "get_tool_registry",
    "reset_tool_registry",
    # Prompt Registry
    "PromptRegistry",
    "PromptInfo",
    "PromptCategory",
    "TemplateFormat",
    "VariableSpec",
    "PromptVersion",
    "get_prompt_registry",
    "reset_prompt_registry",
    # Capability Registry
    "CapabilityRegistry",
    "CapabilityInfo",
    "CapabilityStatus",
    "CapabilityType",
    "PerformanceLevel",
    "DependencySpec",
    "PerformanceCharacteristics",
    "get_capability_registry",
    "reset_capability_registry",
    # Pipeline Registry
    "PipelineRegistry",
    "PipelineInfo",
    "PipelineType",
    "StageType",
    "ExecutionStrategy",
    "StageInfo",
    "StageParameter",
    "get_pipeline_registry",
    "reset_pipeline_registry",
    # Policy Registry
    "PolicyRegistry",
    "PolicyInfo",
    "PolicyType",
    "EnforcementLevel",
    "ActionType",
    "ComplianceFramework",
    "RateLimitSpec",
    "AccessRule",
    "ContentFilter",
    "PrivacyRule",
    "ComplianceRequirement",
    "AuditSpec",
    "CostBudget",
    "ResourceQuota",
    "get_policy_registry",
    "reset_policy_registry"
]

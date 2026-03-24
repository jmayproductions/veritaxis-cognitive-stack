"""
LLM Infrastructure Package

Production-grade LLM infrastructure with:
- Multi-provider support (OpenAI, Anthropic, Google)
- Intelligent routing and failover
- Cost tracking and budgeting
- PII detection and security
- Observability and audit logging

Example:
    from llm import LLMGateway, Message
    
    gateway = LLMGateway()
    response = await gateway.complete([
        Message(role="user", content="Hello!")
    ])
    print(response.content)
"""

from .providers import (
    BaseProvider,
    OpenAIProvider,
    AnthropicProvider,
    GoogleProvider,
    Message,
    ProviderResponse,
    StreamChunk,
)

from .gateway import (
    LLMGateway,
    GatewayConfig,
    GatewayRequest,
    GatewayResponse,
    GatewayError,
    ProviderUnavailableError,
    BudgetExceededError,
    SecurityViolationError,
    complete,
)

from .router import (
    ModelRouter,
    IntentRouter,
    RoutingStrategy,
    RouteDecision,
    ModelProfile,
)

from .cost_tracker import (
    CostTracker,
    BudgetAlert,
    AlertLevel,
    UsageRecord,
    UsageStats,
)

from .security import (
    SecurityManager,
    SecurityCheckResult,
    SecurityLevel,
    PIIDetector,
    PIIMatch,
    PIIType,
    ContentModerator,
    ContentCategory,
    PromptInjectionDetector,
)

from .audit import (
    AuditTrail,
    AuditEvent,
    AuditQuery,
    EventType,
    ComplianceReport,
)

__all__ = [
    # Providers
    "BaseProvider",
    "OpenAIProvider",
    "AnthropicProvider",
    "GoogleProvider",
    "Message",
    "ProviderResponse",
    "StreamChunk",
    # Gateway
    "LLMGateway",
    "GatewayConfig",
    "GatewayRequest",
    "GatewayResponse",
    "GatewayError",
    "ProviderUnavailableError",
    "BudgetExceededError",
    "SecurityViolationError",
    "complete",
    # Router
    "ModelRouter",
    "IntentRouter",
    "RoutingStrategy",
    "RouteDecision",
    "ModelProfile",
    # Cost
    "CostTracker",
    "BudgetAlert",
    "AlertLevel",
    "UsageRecord",
    "UsageStats",
    # Security
    "SecurityManager",
    "SecurityCheckResult",
    "SecurityLevel",
    "PIIDetector",
    "PIIMatch",
    "PIIType",
    "ContentModerator",
    "ContentCategory",
    "PromptInjectionDetector",
    # Audit
    "AuditTrail",
    "AuditEvent",
    "AuditQuery",
    "EventType",
    "ComplianceReport",
]

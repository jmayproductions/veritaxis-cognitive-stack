# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Providers Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
LLM Provider Adapters

This package provides unified adapters for various LLM providers:
- OpenAI (GPT-4, GPT-4o, etc.)
- Anthropic (Claude)
- Google (Gemini)
- Azure OpenAI
- Local models (Ollama, vLLM)
"""

# Re-export base types from core
from ..core import (
    BaseProvider,
    ProviderConfig,
    ProviderStatus,
    Message,
    ChatRequest,
    ChatResponse,
    ToolCall,
)

from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider

# Legacy gateway (for backwards compatibility)
from .gateway import ProviderGateway as LegacyProviderGateway, ModelRouter as LegacyModelRouter

# Enhanced gateway v2.0 (canonical - USE THIS)
from .gateway_enhanced import (
    # Main gateway
    ProviderGateway,
    GatewayConfig,
    GatewayRequest,
    GatewayResponse,
    
    # Errors
    GatewayError,
    ProviderUnavailableError,
    BudgetExceededError,
    SecurityViolationError,
    RateLimitError,
    
    # Enums
    RoutingStrategy,
    RequestPriority,
    QualityRequirement,
    
    # Components
    SecurityManager,
    ModelRouter,
    
    # Data structures
    ProviderRoute,
    RouteMetrics,
    CostTracking,
    AuditEvent,
    SecurityCheckResult,
)

__all__ = [
    # Base types (from core)
    "BaseProvider",
    "ProviderConfig",
    "ProviderStatus",
    "Message",
    "ChatRequest",
    "ChatResponse",
    "ToolCall",
    
    # Providers
    "OpenAIProvider",
    "AnthropicProvider",
    
    # Enhanced Gateway v2.0 (USE THESE)
    "ProviderGateway",
    "GatewayConfig",
    "GatewayRequest",
    "GatewayResponse",
    "GatewayError",
    "ProviderUnavailableError",
    "BudgetExceededError",
    "SecurityViolationError",
    "RateLimitError",
    "RoutingStrategy",
    "RequestPriority",
    "QualityRequirement",
    "SecurityManager",
    "ModelRouter",
    "ProviderRoute",
    "RouteMetrics",
    "CostTracking",
    "AuditEvent",
    "SecurityCheckResult",
    
    # Legacy (deprecated)
    "LegacyProviderGateway",
    "LegacyModelRouter",
]

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Enhanced Provider Gateway (v2.0)
# ═══════════════════════════════════════════════════════════════════════════════
# Unified gateway for routing requests to multiple LLM providers with:
# - Automatic failover & load balancing
# - Cost tracking with budget limits
# - PII detection & content moderation (SecurityManager)
# - Comprehensive audit trails
# - Request caching with TTL
# - Priority & quality-based routing
# - Concurrency control
#
# Merged from:
#   - S_TIER_LLM_CORE/providers/gateway.py (routing strategies, metrics)
#   - llm_framework/llm/gateway.py (modular architecture, caching, exceptions)
#   - llm_logic/llm_gateway.py (cost tracking, PII, moderation, concurrency)
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import hashlib
import logging
import random
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import (
    Any,
    AsyncIterator,
    ClassVar,
    Dict,
    List,
    Optional,
    Set,
    Union,
)

from ..core import (
    BaseModule,
    BaseProvider,
    ChatRequest,
    ChatResponse,
    StreamChunk,
    ExecutionContext,
    Result,
    Ok,
    Err,
    ProviderError,
    ModuleStatus,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# EXCEPTION HIERARCHY (from llm_framework)
# ═══════════════════════════════════════════════════════════════════════════════

class GatewayError(Exception):
    """Base exception for gateway errors."""
    pass


class ProviderUnavailableError(GatewayError):
    """All configured providers are unavailable."""
    pass


class BudgetExceededError(GatewayError):
    """Request would exceed budget limits."""
    pass


class SecurityViolationError(GatewayError):
    """Request failed security checks."""
    pass


class RateLimitError(GatewayError):
    """Rate limit exceeded."""
    pass


# ═══════════════════════════════════════════════════════════════════════════════
# ROUTING STRATEGIES (from S_TIER original)
# ═══════════════════════════════════════════════════════════════════════════════

class RoutingStrategy(Enum):
    """Strategy for routing requests to providers."""
    PRIORITY = auto()        # Use first available provider in priority order
    ROUND_ROBIN = auto()     # Distribute evenly across providers
    RANDOM = auto()          # Random selection with weights
    LEAST_LATENCY = auto()   # Route to provider with lowest average latency
    LEAST_COST = auto()      # Route to cheapest provider
    CAPABILITY = auto()      # Route based on required capabilities
    BALANCED = auto()        # Balance cost, latency, and quality


class RequestPriority(Enum):
    """Priority levels for requests (from llm_framework)."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


class QualityRequirement(Enum):
    """Quality requirements for requests (from llm_framework)."""
    FAST = 1      # Prefer speed over quality
    STANDARD = 2  # Balanced
    HIGH = 3      # Prefer quality over speed


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION & DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class GatewayConfig:
    """
    Configuration for Enhanced LLM Gateway.
    
    Merged from llm_framework and llm_logic configurations.
    """
    # Provider settings
    default_provider: str = "openai"
    default_model: str = "gpt-4o-mini"
    fallback_providers: List[str] = field(default_factory=lambda: ["anthropic", "google"])
    
    # Routing settings
    routing_strategy: RoutingStrategy = RoutingStrategy.BALANCED
    enable_auto_routing: bool = True
    
    # Cost settings (from llm_logic)
    enable_cost_tracking: bool = True
    budget_limit_daily: Optional[float] = None
    budget_limit_monthly: Optional[float] = None
    cost_alert_threshold: float = 0.8  # Alert at 80% of budget
    
    # Security settings (from llm_logic)
    enable_pii_detection: bool = True
    enable_content_moderation: bool = True
    block_on_security_failure: bool = True
    pii_redaction_strategy: str = "mask"  # mask, hash, remove
    
    # Audit settings (from llm_framework)
    enable_audit_trail: bool = True
    audit_retention_days: int = 90
    
    # Performance settings (merged)
    max_retries: int = 3
    retry_delay: float = 1.0
    timeout: float = 60.0
    enable_caching: bool = True
    cache_ttl: int = 3600
    
    # Concurrency settings (from llm_logic)
    max_concurrent_requests: int = 100
    
    # Failover settings (from S_TIER)
    failover_enabled: bool = True
    max_failover_attempts: int = 3


@dataclass
class GatewayRequest:
    """
    Structured request to the Gateway.
    
    Enhanced with priority and quality requirements from llm_framework.
    """
    messages: List[Dict[str, Any]]
    model: Optional[str] = None
    provider: Optional[str] = None
    
    # Generation parameters
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False
    
    # Routing hints (from llm_framework)
    priority: RequestPriority = RequestPriority.NORMAL
    task_type: Optional[str] = None  # classification, generation, analysis
    quality_requirement: QualityRequirement = QualityRequirement.STANDARD
    
    # Required capabilities (from S_TIER)
    required_capabilities: Set[str] = field(default_factory=set)
    
    # Context
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GatewayResponse:
    """Response from the LLM Gateway."""
    content: str
    provider: str
    model: str
    
    # Usage
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    
    # Timing
    latency_ms: float
    
    # Metadata
    request_id: str
    cached: bool = False
    fallback_used: bool = False
    security_flags: List[str] = field(default_factory=list)
    pii_detected: bool = False
    pii_redacted: bool = False


@dataclass
class ProviderRoute:
    """Configuration for a provider in the gateway."""
    provider: BaseProvider
    priority: int = 0
    weight: float = 1.0
    max_concurrent: int = 100
    enabled: bool = True
    capabilities: Set[str] = field(default_factory=set)
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0


@dataclass
class RouteMetrics:
    """Metrics for a provider route."""
    request_count: int = 0
    success_count: int = 0
    error_count: int = 0
    total_latency_ms: float = 0.0
    total_cost: float = 0.0
    total_tokens: int = 0
    active_requests: int = 0
    last_error: Optional[datetime] = None
    
    @property
    def success_rate(self) -> float:
        if self.request_count == 0:
            return 1.0
        return self.success_count / self.request_count
    
    @property
    def average_latency_ms(self) -> float:
        if self.success_count == 0:
            return 0.0
        return self.total_latency_ms / self.success_count
    
    @property
    def average_cost(self) -> float:
        if self.success_count == 0:
            return 0.0
        return self.total_cost / self.success_count


@dataclass
class CostTracking:
    """Cost tracking state (from llm_logic)."""
    daily_total: float = 0.0
    monthly_total: float = 0.0
    daily_reset_time: Optional[datetime] = None
    monthly_reset_time: Optional[datetime] = None
    
    def add_cost(self, cost: float) -> None:
        self._maybe_reset()
        self.daily_total += cost
        self.monthly_total += cost
    
    def _maybe_reset(self) -> None:
        now = datetime.utcnow()
        if self.daily_reset_time is None or now.date() != self.daily_reset_time.date():
            self.daily_total = 0.0
            self.daily_reset_time = now
        if self.monthly_reset_time is None or now.month != self.monthly_reset_time.month:
            self.monthly_total = 0.0
            self.monthly_reset_time = now


@dataclass
class AuditEvent:
    """Audit event for logging (from llm_framework)."""
    request_id: str
    event_type: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    provider: Optional[str] = None
    model: Optional[str] = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost: float = 0.0
    latency_ms: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SecurityCheckResult:
    """Result of security checks."""
    passed: bool
    flags: List[str] = field(default_factory=list)
    pii_found: List[str] = field(default_factory=list)
    moderation_issues: List[str] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# SECURITY MANAGER (from llm_framework + llm_logic)
# ═══════════════════════════════════════════════════════════════════════════════

class SecurityManager:
    """
    Handles PII detection and content moderation.
    
    Unified from llm_logic's inline implementation and llm_framework's
    modular SecurityManager.
    """
    
    # PII patterns (from llm_logic)
    PII_PATTERNS = {
        "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        "credit_card": r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
        "ip_address": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
    }
    
    # Harmful content keywords
    HARMFUL_PATTERNS = [
        "violence", "hate", "harassment", "self-harm",
        "sexual", "dangerous", "illegal",
    ]
    
    def __init__(
        self,
        enable_pii: bool = True,
        enable_moderation: bool = True,
        redaction_strategy: str = "mask",
    ):
        self.enable_pii = enable_pii
        self.enable_moderation = enable_moderation
        self.redaction_strategy = redaction_strategy
        
        import re
        self._compiled_patterns = {
            name: re.compile(pattern) 
            for name, pattern in self.PII_PATTERNS.items()
        }
    
    async def check_request(
        self,
        content: str,
    ) -> SecurityCheckResult:
        """Check content for security issues."""
        flags = []
        pii_found = []
        moderation_issues = []
        
        # PII detection
        if self.enable_pii:
            for pii_type, pattern in self._compiled_patterns.items():
                if pattern.search(content):
                    pii_found.append(pii_type)
                    flags.append(f"pii:{pii_type}")
        
        # Content moderation
        if self.enable_moderation:
            content_lower = content.lower()
            for keyword in self.HARMFUL_PATTERNS:
                if keyword in content_lower:
                    moderation_issues.append(keyword)
                    flags.append(f"moderation:{keyword}")
        
        passed = len(flags) == 0 or not (pii_found and self.enable_pii)
        
        return SecurityCheckResult(
            passed=passed,
            flags=flags,
            pii_found=pii_found,
            moderation_issues=moderation_issues,
        )
    
    def redact_pii(self, content: str) -> str:
        """Redact PII from content."""
        if not self.enable_pii:
            return content
        
        for pii_type, pattern in self._compiled_patterns.items():
            if self.redaction_strategy == "mask":
                content = pattern.sub(f"[{pii_type.upper()}_REDACTED]", content)
            elif self.redaction_strategy == "hash":
                import hashlib
                def hash_match(m):
                    return hashlib.sha256(m.group().encode()).hexdigest()[:8]
                content = pattern.sub(hash_match, content)
            else:  # remove
                content = pattern.sub("", content)
        
        return content


# ═══════════════════════════════════════════════════════════════════════════════
# MODEL ROUTER (from S_TIER original)
# ═══════════════════════════════════════════════════════════════════════════════

class ModelRouter:
    """
    Routes model requests to appropriate providers.
    
    Maps model names to provider instances based on:
    - Explicit model-to-provider mappings
    - Provider capability matching
    - Model name prefixes
    """
    
    MODEL_PREFIXES = {
        "gpt-": "openai",
        "o1": "openai",
        "claude": "anthropic",
        "gemini": "google",
        "llama": "meta",
        "mistral": "mistral",
    }
    
    def __init__(self):
        self._model_mappings: Dict[str, str] = {}
        self._providers: Dict[str, BaseProvider] = {}
    
    def register_provider(self, name: str, provider: BaseProvider) -> None:
        """Register a provider with a name."""
        self._providers[name] = provider
    
    def map_model(self, model: str, provider_name: str) -> None:
        """Map a specific model to a provider."""
        self._model_mappings[model] = provider_name
    
    def get_provider(self, model: str) -> Optional[BaseProvider]:
        """Get the provider for a model."""
        if model in self._model_mappings:
            provider_name = self._model_mappings[model]
            return self._providers.get(provider_name)
        
        for prefix, provider_name in self.MODEL_PREFIXES.items():
            if model.startswith(prefix):
                return self._providers.get(provider_name)
        
        if self._providers:
            return next(iter(self._providers.values()))
        
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# ENHANCED PROVIDER GATEWAY
# ═══════════════════════════════════════════════════════════════════════════════

class ProviderGateway(BaseModule[ChatRequest, ChatResponse]):
    """
    Enhanced Unified Gateway for Multiple LLM Providers.
    
    This is the canonical gateway implementation for S_TIER_LLM_CORE,
    merging features from all three original implementations:
    
    From S_TIER original:
    - Multiple routing strategies (Priority, Round-Robin, Least-Latency, etc.)
    - Provider route metrics
    - Capability-based routing
    - Lifecycle management
    
    From llm_framework:
    - Modular architecture
    - Request caching with TTL
    - Priority and quality requirements
    - Structured exception hierarchy
    - Audit trail integration
    
    From llm_logic:
    - Cost tracking with daily/monthly budgets
    - PII detection and redaction
    - Content moderation
    - Concurrency control via semaphore
    - Statistics tracking
    
    Example:
        config = GatewayConfig(
            budget_limit_daily=100.0,
            enable_pii_detection=True,
        )
        gateway = ProviderGateway(config=config)
        gateway.add_provider(openai_provider, priority=1)
        gateway.add_provider(anthropic_provider, priority=2)
        
        async with gateway.lifecycle() as g:
            response = await g.complete(
                messages=[{"role": "user", "content": "Hello!"}]
            )
            print(f"Cost: ${response.cost:.4f}")
    """
    
    MODULE_NAME: ClassVar[str] = "ProviderGateway"
    MODULE_VERSION: ClassVar[str] = "2.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {
        "gateway", "llm", "chat", "cost_tracking", 
        "security", "audit", "caching",
    }
    
    def __init__(
        self,
        config: Optional[GatewayConfig] = None,
        **kwargs,
    ):
        """
        Initialize the enhanced gateway.
        
        Args:
            config: Gateway configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self.config = config or GatewayConfig()
        
        # Provider management
        self._routes: Dict[str, ProviderRoute] = {}
        self._route_metrics: Dict[str, RouteMetrics] = {}
        self._router = ModelRouter()
        
        # Round-robin state
        self._rr_index = 0
        self._rr_lock = asyncio.Lock()
        
        # Security manager (from llm_logic + llm_framework)
        self._security: Optional[SecurityManager] = None
        if self.config.enable_pii_detection or self.config.enable_content_moderation:
            self._security = SecurityManager(
                enable_pii=self.config.enable_pii_detection,
                enable_moderation=self.config.enable_content_moderation,
                redaction_strategy=self.config.pii_redaction_strategy,
            )
        
        # Cost tracking (from llm_logic)
        self._cost_tracking = CostTracking() if self.config.enable_cost_tracking else None
        
        # Audit trail (from llm_framework)
        self._audit_log: List[AuditEvent] = []
        
        # Request cache (from llm_framework)
        self._cache: Dict[str, GatewayResponse] = {}
        self._cache_timestamps: Dict[str, float] = {}
        
        # Concurrency control (from llm_logic)
        self._semaphore = asyncio.Semaphore(self.config.max_concurrent_requests)
        
        # Request counter for IDs
        self._request_counter = 0
        
        logger.info(
            f"ProviderGateway v{self.MODULE_VERSION} initialized "
            f"[routing={self.config.routing_strategy.name}, "
            f"cost_tracking={self.config.enable_cost_tracking}, "
            f"security={self._security is not None}]"
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROVIDER MANAGEMENT (from S_TIER original)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_provider(
        self,
        provider: BaseProvider,
        priority: int = 0,
        weight: float = 1.0,
        capabilities: Optional[Set[str]] = None,
        cost_per_1k_input: float = 0.0,
        cost_per_1k_output: float = 0.0,
    ) -> None:
        """
        Add a provider to the gateway.
        
        Args:
            provider: The provider to add
            priority: Priority (lower = higher priority)
            weight: Weight for load balancing
            capabilities: Additional capabilities
            cost_per_1k_input: Cost per 1K input tokens
            cost_per_1k_output: Cost per 1K output tokens
        """
        route = ProviderRoute(
            provider=provider,
            priority=priority,
            weight=weight,
            capabilities=capabilities or provider.PROVIDED_CAPABILITIES.copy(),
            cost_per_1k_input=cost_per_1k_input,
            cost_per_1k_output=cost_per_1k_output,
        )
        
        self._routes[provider.module_id] = route
        self._route_metrics[provider.module_id] = RouteMetrics()
        self._router.register_provider(provider.provider_name, provider)
        
        logger.info(f"Added provider {provider.provider_name} (id={provider.module_id})")
    
    def remove_provider(self, provider_id: str) -> bool:
        """Remove a provider from the gateway."""
        if provider_id in self._routes:
            del self._routes[provider_id]
            del self._route_metrics[provider_id]
            return True
        return False
    
    def get_provider(self, provider_id: str) -> Optional[BaseProvider]:
        """Get a provider by ID."""
        route = self._routes.get(provider_id)
        return route.provider if route else None
    
    # ═══════════════════════════════════════════════════════════════════════════
    # REQUEST HANDLING (unified from all three)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _generate_request_id(self) -> str:
        """Generate unique request ID."""
        self._request_counter += 1
        return f"req_{int(time.time())}_{self._request_counter}"
    
    def _get_cache_key(
        self,
        messages: List[Dict[str, Any]],
        model: str,
        temperature: float,
    ) -> str:
        """Generate cache key for request (from llm_framework)."""
        content = str([m.get("content", "") for m in messages]) + model + str(temperature)
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cache entry is still valid."""
        if cache_key not in self._cache_timestamps:
            return False
        age = time.time() - self._cache_timestamps[cache_key]
        return age < self.config.cache_ttl
    
    async def complete(
        self,
        messages: List[Dict[str, Any]],
        model: Optional[str] = None,
        provider: Optional[str] = None,
        priority: RequestPriority = RequestPriority.NORMAL,
        quality_requirement: QualityRequirement = QualityRequirement.STANDARD,
        **kwargs,
    ) -> GatewayResponse:
        """
        Execute a completion request through the gateway.
        
        This is the main entry point, combining all features.
        
        Args:
            messages: List of conversation messages
            model: Optional specific model to use
            provider: Optional specific provider to use
            priority: Request priority level
            quality_requirement: Quality requirement
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
        
        Returns:
            GatewayResponse with content and metadata
        
        Raises:
            ProviderUnavailableError: If no providers are available
            BudgetExceededError: If request would exceed budget
            SecurityViolationError: If security checks fail
        """
        request_id = self._generate_request_id()
        start_time = time.time()
        
        # Apply concurrency control (from llm_logic)
        async with self._semaphore:
            return await self._complete_internal(
                messages=messages,
                model=model or self.config.default_model,
                provider=provider,
                priority=priority,
                quality_requirement=quality_requirement,
                request_id=request_id,
                start_time=start_time,
                **kwargs,
            )
    
    async def _complete_internal(
        self,
        messages: List[Dict[str, Any]],
        model: str,
        provider: Optional[str],
        priority: RequestPriority,
        quality_requirement: QualityRequirement,
        request_id: str,
        start_time: float,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> GatewayResponse:
        """Internal completion logic."""
        security_flags = []
        pii_detected = False
        pii_redacted = False
        
        # Extract text content for security checks
        content_text = " ".join(m.get("content", "") for m in messages)
        
        # Security checks (from llm_logic + llm_framework)
        if self._security:
            security_result = await self._security.check_request(content_text)
            
            if security_result.pii_found:
                pii_detected = True
                security_flags.extend(security_result.flags)
                
                # Redact PII if configured
                if self.config.enable_pii_detection:
                    messages = [
                        {**m, "content": self._security.redact_pii(m.get("content", ""))}
                        for m in messages
                    ]
                    pii_redacted = True
            
            if not security_result.passed and self.config.block_on_security_failure:
                await self._log_audit(AuditEvent(
                    request_id=request_id,
                    event_type="security_blocked",
                    details={"flags": security_result.flags},
                ))
                raise SecurityViolationError(
                    f"Security check failed: {security_result.flags}"
                )
        
        # Budget check (from llm_logic)
        if self._cost_tracking and self.config.budget_limit_daily:
            estimated_cost = self._estimate_cost(messages)
            if self._cost_tracking.daily_total + estimated_cost > self.config.budget_limit_daily:
                await self._log_audit(AuditEvent(
                    request_id=request_id,
                    event_type="budget_blocked",
                    details={"estimated_cost": estimated_cost},
                ))
                raise BudgetExceededError("Request would exceed daily budget limit")
        
        # Check cache (from llm_framework)
        if self.config.enable_caching:
            cache_key = self._get_cache_key(messages, model, temperature)
            if cache_key in self._cache and self._is_cache_valid(cache_key):
                cached = self._cache[cache_key]
                cached.cached = True
                cached.request_id = request_id
                return cached
        
        # Build request for routing
        request = GatewayRequest(
            messages=messages,
            model=model,
            provider=provider,
            temperature=temperature,
            max_tokens=max_tokens,
            priority=priority,
            quality_requirement=quality_requirement,
            **kwargs,
        )
        
        # Route to appropriate provider
        if self.config.enable_auto_routing and not provider:
            selected_provider = await self._select_provider(request)
        else:
            # Find specified provider
            selected_provider = None
            for route in self._routes.values():
                if route.provider.provider_name == provider:
                    selected_provider = route.provider
                    break
            if not selected_provider:
                selected_provider = await self._select_provider(request)
        
        if selected_provider is None:
            raise ProviderUnavailableError("No available providers")
        
        # Execute with failover
        response = await self._execute_with_failover(
            request=request,
            request_id=request_id,
            initial_provider=selected_provider,
        )
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        response.latency_ms = latency_ms
        response.request_id = request_id
        response.security_flags = security_flags
        response.pii_detected = pii_detected
        response.pii_redacted = pii_redacted
        
        # Track cost (from llm_logic)
        if self._cost_tracking:
            self._cost_tracking.add_cost(response.cost)
        
        # Audit log (from llm_framework)
        await self._log_audit(AuditEvent(
            request_id=request_id,
            event_type="completion",
            provider=response.provider,
            model=response.model,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            cost=response.cost,
            latency_ms=latency_ms,
        ))
        
        # Cache response (from llm_framework)
        if self.config.enable_caching:
            self._cache[cache_key] = response
            self._cache_timestamps[cache_key] = time.time()
        
        return response
    
    def _estimate_cost(self, messages: List[Dict[str, Any]]) -> float:
        """Estimate cost of request before execution (from llm_logic)."""
        total_chars = sum(len(m.get("content", "")) for m in messages)
        estimated_tokens = total_chars // 4 + 500
        return estimated_tokens * 0.00001  # Rough estimate
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ROUTING (from S_TIER original, enhanced)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _select_provider(
        self,
        request: GatewayRequest,
        excluded: Optional[Set[str]] = None,
    ) -> Optional[BaseProvider]:
        """Select a provider based on the routing strategy."""
        excluded = excluded or set()
        
        # Get available routes
        available = [
            (pid, route)
            for pid, route in self._routes.items()
            if route.enabled
            and pid not in excluded
            and route.provider.is_ready
            and self._route_metrics[pid].active_requests < route.max_concurrent
        ]
        
        if not available:
            return None
        
        # If model is specified, try to route to model's provider
        if request.model:
            provider = self._router.get_provider(request.model)
            if provider and provider.module_id in [p[0] for p in available]:
                return provider
        
        # Capability-based filtering
        if request.required_capabilities:
            available = [
                (pid, route) for pid, route in available
                if request.required_capabilities.issubset(route.capabilities)
            ]
            if not available:
                return None
        
        # Apply routing strategy
        strategy = self.config.routing_strategy
        
        if strategy == RoutingStrategy.PRIORITY:
            available.sort(key=lambda x: x[1].priority)
            return available[0][1].provider
        
        elif strategy == RoutingStrategy.ROUND_ROBIN:
            async with self._rr_lock:
                self._rr_index = (self._rr_index + 1) % len(available)
                return available[self._rr_index][1].provider
        
        elif strategy == RoutingStrategy.RANDOM:
            weights = [r[1].weight for r in available]
            total = sum(weights)
            r = random.uniform(0, total)
            cumulative = 0
            for pid, route in available:
                cumulative += route.weight
                if r <= cumulative:
                    return route.provider
            return available[-1][1].provider
        
        elif strategy == RoutingStrategy.LEAST_LATENCY:
            available.sort(
                key=lambda x: self._route_metrics[x[0]].average_latency_ms
            )
            return available[0][1].provider
        
        elif strategy == RoutingStrategy.LEAST_COST:
            available.sort(key=lambda x: x[1].cost_per_1k_input)
            return available[0][1].provider
        
        elif strategy == RoutingStrategy.BALANCED:
            # Balance cost, latency, and success rate
            def score(item):
                pid, route = item
                metrics = self._route_metrics[pid]
                latency_score = metrics.average_latency_ms / 1000  # Normalize
                cost_score = route.cost_per_1k_input * 10  # Weight cost
                success_penalty = (1 - metrics.success_rate) * 100
                return latency_score + cost_score + success_penalty
            
            available.sort(key=score)
            return available[0][1].provider
        
        # Default
        return available[0][1].provider
    
    # ═══════════════════════════════════════════════════════════════════════════
    # EXECUTION WITH FAILOVER (from S_TIER + llm_framework)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute_with_failover(
        self,
        request: GatewayRequest,
        request_id: str,
        initial_provider: BaseProvider,
    ) -> GatewayResponse:
        """Execute request with retry and provider failover."""
        excluded: Set[str] = set()
        last_error: Optional[Exception] = None
        fallback_used = False
        
        max_attempts = (
            self.config.max_failover_attempts 
            if self.config.failover_enabled else 1
        )
        
        for attempt in range(max_attempts):
            # Select provider
            if attempt == 0:
                provider = initial_provider
            else:
                fallback_used = True
                provider = await self._select_provider(request, excluded)
            
            if provider is None:
                if last_error:
                    raise last_error
                raise ProviderUnavailableError("No available providers")
            
            provider_id = provider.module_id
            metrics = self._route_metrics[provider_id]
            
            # Track active request
            metrics.active_requests += 1
            metrics.request_count += 1
            
            try:
                # Build ChatRequest from GatewayRequest
                chat_request = ChatRequest(
                    messages=request.messages,
                    model=request.model,
                    temperature=request.temperature,
                    max_tokens=request.max_tokens,
                )
                
                # Create execution context
                context = ExecutionContext(
                    request_id=request_id,
                    correlation_id=request_id,
                    timestamp=datetime.utcnow(),
                )
                
                # Execute on provider
                start = time.time()
                result = await provider.execute(chat_request, context)
                latency_ms = (time.time() - start) * 1000
                
                if isinstance(result, Ok):
                    response_value = result.value
                    metrics.success_count += 1
                    metrics.total_latency_ms += latency_ms
                    
                    # Calculate cost
                    route = self._routes[provider_id]
                    cost = (
                        (response_value.prompt_tokens / 1000 * route.cost_per_1k_input) +
                        (response_value.completion_tokens / 1000 * route.cost_per_1k_output)
                    )
                    metrics.total_cost += cost
                    metrics.total_tokens += (
                        response_value.prompt_tokens + response_value.completion_tokens
                    )
                    
                    return GatewayResponse(
                        content=response_value.content,
                        provider=provider.provider_name,
                        model=request.model,
                        prompt_tokens=response_value.prompt_tokens,
                        completion_tokens=response_value.completion_tokens,
                        total_tokens=(
                            response_value.prompt_tokens + 
                            response_value.completion_tokens
                        ),
                        cost=cost,
                        latency_ms=latency_ms,
                        request_id=request_id,
                        fallback_used=fallback_used,
                    )
                else:
                    # Provider returned error
                    metrics.error_count += 1
                    metrics.last_error = datetime.utcnow()
                    last_error = result.error
                    excluded.add(provider_id)
                    
            except Exception as e:
                metrics.error_count += 1
                metrics.last_error = datetime.utcnow()
                last_error = e
                excluded.add(provider_id)
                logger.warning(f"Provider {provider.provider_name} failed: {e}")
                
            finally:
                metrics.active_requests -= 1
            
            # Retry delay
            if attempt < max_attempts - 1:
                await asyncio.sleep(self.config.retry_delay * (attempt + 1))
        
        raise ProviderUnavailableError(
            f"All providers failed. Last error: {last_error}"
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STREAMING (from S_TIER original)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def stream(
        self,
        messages: List[Dict[str, Any]],
        model: Optional[str] = None,
        provider: Optional[str] = None,
        **kwargs,
    ) -> AsyncIterator[StreamChunk]:
        """
        Stream completion response.
        
        Args:
            messages: List of conversation messages
            model: Optional specific model to use
            provider: Optional specific provider to use
            **kwargs: Additional parameters
        
        Yields:
            StreamChunk with incremental content
        """
        request = GatewayRequest(
            messages=messages,
            model=model or self.config.default_model,
            provider=provider,
            stream=True,
            **kwargs,
        )
        
        selected_provider = await self._select_provider(request)
        
        if selected_provider is None:
            raise ProviderUnavailableError("No available providers")
        
        chat_request = ChatRequest(
            messages=messages,
            model=request.model,
            temperature=kwargs.get("temperature", 0.7),
        )
        
        context = ExecutionContext(
            request_id=self._generate_request_id(),
            correlation_id=str(id(request)),
            timestamp=datetime.utcnow(),
        )
        
        async for chunk in selected_provider.stream(chat_request, context):
            yield chunk
    
    # ═══════════════════════════════════════════════════════════════════════════
    # AUDIT & STATS (from llm_framework + llm_logic)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _log_audit(self, event: AuditEvent) -> None:
        """Log an audit event."""
        if self.config.enable_audit_trail:
            self._audit_log.append(event)
            
            # Prune old events
            cutoff = datetime.utcnow().timestamp() - (
                self.config.audit_retention_days * 86400
            )
            self._audit_log = [
                e for e in self._audit_log 
                if e.timestamp.timestamp() > cutoff
            ]
    
    async def get_audit_logs(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        event_type: Optional[str] = None,
    ) -> List[AuditEvent]:
        """Get audit logs with optional filters (from llm_framework)."""
        logs = self._audit_log
        
        if start_time:
            logs = [e for e in logs if e.timestamp >= start_time]
        if end_time:
            logs = [e for e in logs if e.timestamp <= end_time]
        if event_type:
            logs = [e for e in logs if e.event_type == event_type]
        
        return logs
    
    async def get_usage_stats(self) -> Dict[str, Any]:
        """Get current usage statistics (from llm_logic)."""
        stats = {
            "total_requests": sum(m.request_count for m in self._route_metrics.values()),
            "total_successes": sum(m.success_count for m in self._route_metrics.values()),
            "total_errors": sum(m.error_count for m in self._route_metrics.values()),
            "total_tokens": sum(m.total_tokens for m in self._route_metrics.values()),
            "total_cost": sum(m.total_cost for m in self._route_metrics.values()),
            "providers": {},
        }
        
        for pid, metrics in self._route_metrics.items():
            route = self._routes.get(pid)
            if route:
                stats["providers"][route.provider.provider_name] = {
                    "request_count": metrics.request_count,
                    "success_rate": metrics.success_rate,
                    "average_latency_ms": metrics.average_latency_ms,
                    "total_cost": metrics.total_cost,
                }
        
        if self._cost_tracking:
            stats["budget"] = {
                "daily_total": self._cost_tracking.daily_total,
                "monthly_total": self._cost_tracking.monthly_total,
                "daily_limit": self.config.budget_limit_daily,
                "monthly_limit": self.config.budget_limit_monthly,
            }
        
        return stats
    
    def get_route_metrics(self) -> Dict[str, RouteMetrics]:
        """Get metrics for all routes (from S_TIER original)."""
        return self._route_metrics.copy()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # LIFECYCLE (from S_TIER original)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _on_initialize(self) -> None:
        """Initialize all registered providers."""
        for route in self._routes.values():
            if route.provider.status == ModuleStatus.UNINITIALIZED:
                await route.provider.initialize()
    
    async def _on_shutdown(self) -> None:
        """Shutdown all registered providers."""
        for route in self._routes.values():
            await route.provider.shutdown()
        
        # Clear caches
        self._cache.clear()
        self._cache_timestamps.clear()
    
    async def _execute(
        self,
        input: ChatRequest,
        context: ExecutionContext,
    ) -> Result[ChatResponse, Exception]:
        """BaseModule execution interface (from S_TIER original)."""
        try:
            response = await self.complete(
                messages=input.messages,
                model=input.model,
                temperature=input.temperature,
                max_tokens=input.max_tokens,
            )
            
            return Ok(ChatResponse(
                content=response.content,
                prompt_tokens=response.prompt_tokens,
                completion_tokens=response.completion_tokens,
                latency_ms=response.latency_ms,
            ))
        except Exception as e:
            return Err(e)
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check including all providers (from S_TIER original)."""
        base_health = await super().health_check()
        
        provider_health = {}
        for pid, route in self._routes.items():
            provider_health[pid] = {
                "provider_name": route.provider.provider_name,
                "enabled": route.enabled,
                "ready": route.provider.is_ready,
                "metrics": {
                    "request_count": self._route_metrics[pid].request_count,
                    "success_rate": self._route_metrics[pid].success_rate,
                    "avg_latency_ms": self._route_metrics[pid].average_latency_ms,
                    "active_requests": self._route_metrics[pid].active_requests,
                    "total_cost": self._route_metrics[pid].total_cost,
                },
            }
        
        base_health["providers"] = provider_health
        base_health["routing_strategy"] = self.config.routing_strategy.name
        base_health["failover_enabled"] = self.config.failover_enabled
        base_health["security_enabled"] = self._security is not None
        base_health["cost_tracking_enabled"] = self._cost_tracking is not None
        base_health["cache_size"] = len(self._cache)
        
        if self._cost_tracking:
            base_health["budget_status"] = {
                "daily_used": self._cost_tracking.daily_total,
                "daily_limit": self.config.budget_limit_daily,
                "monthly_used": self._cost_tracking.monthly_total,
                "monthly_limit": self.config.budget_limit_monthly,
            }
        
        return base_health


# ═══════════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════════

__all__ = [
    # Gateway
    "ProviderGateway",
    "GatewayConfig",
    "GatewayRequest",
    "GatewayResponse",
    
    # Errors
    "GatewayError",
    "ProviderUnavailableError",
    "BudgetExceededError",
    "SecurityViolationError",
    "RateLimitError",
    
    # Enums
    "RoutingStrategy",
    "RequestPriority",
    "QualityRequirement",
    
    # Components
    "SecurityManager",
    "ModelRouter",
    
    # Data structures
    "ProviderRoute",
    "RouteMetrics",
    "CostTracking",
    "AuditEvent",
    "SecurityCheckResult",
]

# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Base Provider
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation class for LLM provider adapters. Supports streaming, tool calling,
# rate limiting, and automatic failover.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import logging
import time
from abc import abstractmethod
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
    TypeVar,
)

from .base_module import BaseModule
from .protocols import LLMProvider
from .types import Result, Ok, Err, ExecutionContext
from .exceptions import (
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
    ProviderAuthenticationError,
    ErrorCode,
)

# ═══════════════════════════════════════════════════════════════════════════════
# TYPE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

T = TypeVar('T')


class ProviderStatus(Enum):
    """Provider health status."""
    HEALTHY = auto()
    DEGRADED = auto()
    RATE_LIMITED = auto()
    ERROR = auto()
    UNAVAILABLE = auto()


@dataclass
class Message:
    """Chat message."""
    role: str  # system, user, assistant, tool
    content: str
    name: Optional[str] = None
    tool_call_id: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None


@dataclass
class ToolDefinition:
    """Tool definition for LLM."""
    name: str
    description: str
    parameters: Dict[str, Any]
    strict: bool = False


@dataclass
class ChatRequest:
    """Chat completion request."""
    messages: List[Message]
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False
    tools: Optional[List[ToolDefinition]] = None
    tool_choice: Optional[str] = None  # none, auto, required
    stop: Optional[List[str]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Usage:
    """Token usage information."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    
    @property
    def estimated_cost(self) -> float:
        """Estimate cost (placeholder - actual cost depends on model)."""
        return (self.prompt_tokens * 0.00001) + (self.completion_tokens * 0.00003)


@dataclass
class ToolCall:
    """Tool call from LLM."""
    id: str
    name: str
    arguments: str  # JSON string


@dataclass
class ChatResponse:
    """Chat completion response."""
    id: str
    model: str
    content: Optional[str] = None
    tool_calls: Optional[List[ToolCall]] = None
    finish_reason: str = "stop"
    usage: Usage = field(default_factory=Usage)
    created_at: datetime = field(default_factory=datetime.utcnow)
    latency_ms: float = 0.0


@dataclass
class StreamChunk:
    """Streaming response chunk."""
    content: str = ""
    is_final: bool = False
    tool_call_delta: Optional[Dict[str, Any]] = None


@dataclass
class ProviderConfig:
    """Configuration for a provider."""
    provider_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    default_model: Optional[str] = None
    timeout_seconds: float = 60.0
    max_retries: int = 3
    rate_limit_rpm: int = 60
    rate_limit_tpm: int = 100000
    headers: Dict[str, str] = field(default_factory=dict)


@dataclass
class ProviderMetrics:
    """Provider-specific metrics."""
    request_count: int = 0
    success_count: int = 0
    error_count: int = 0
    total_tokens: int = 0
    total_latency_ms: float = 0.0
    rate_limit_hits: int = 0
    last_request: Optional[datetime] = None
    last_error: Optional[str] = None
    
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


# ═══════════════════════════════════════════════════════════════════════════════
# RATE LIMITER
# ═══════════════════════════════════════════════════════════════════════════════

class RateLimiter:
    """Token bucket rate limiter."""
    
    def __init__(
        self,
        requests_per_minute: int = 60,
        tokens_per_minute: int = 100000,
    ):
        self._rpm = requests_per_minute
        self._tpm = tokens_per_minute
        self._request_tokens = float(requests_per_minute)
        self._token_tokens = float(tokens_per_minute)
        self._last_update = time.monotonic()
        self._lock = asyncio.Lock()
    
    async def acquire(self, tokens: int = 0) -> bool:
        """
        Attempt to acquire rate limit tokens.
        
        Args:
            tokens: Number of tokens being used
            
        Returns:
            True if acquired, False if rate limited
        """
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_update
            
            # Refill buckets
            self._request_tokens = min(
                self._rpm,
                self._request_tokens + (elapsed * self._rpm / 60)
            )
            self._token_tokens = min(
                self._tpm,
                self._token_tokens + (elapsed * self._tpm / 60)
            )
            self._last_update = now
            
            # Check limits
            if self._request_tokens < 1:
                return False
            if tokens > 0 and self._token_tokens < tokens:
                return False
            
            # Consume
            self._request_tokens -= 1
            if tokens > 0:
                self._token_tokens -= tokens
            
            return True
    
    async def wait_for_capacity(self, tokens: int = 0) -> None:
        """Wait until capacity is available."""
        while not await self.acquire(tokens):
            await asyncio.sleep(0.1)


# ═══════════════════════════════════════════════════════════════════════════════
# CIRCUIT BREAKER
# ═══════════════════════════════════════════════════════════════════════════════

class CircuitBreaker:
    """Circuit breaker for provider protection."""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout_seconds: float = 60.0,
    ):
        self._failure_threshold = failure_threshold
        self._recovery_timeout = recovery_timeout_seconds
        self._failures = 0
        self._last_failure: Optional[float] = None
        self._state = "closed"  # closed, open, half-open
        self._lock = asyncio.Lock()
    
    @property
    def is_open(self) -> bool:
        """Check if circuit is open (blocking requests)."""
        return self._state == "open"
    
    async def record_success(self) -> None:
        """Record a successful request."""
        async with self._lock:
            self._failures = 0
            self._state = "closed"
    
    async def record_failure(self) -> None:
        """Record a failed request."""
        async with self._lock:
            self._failures += 1
            self._last_failure = time.monotonic()
            
            if self._failures >= self._failure_threshold:
                self._state = "open"
    
    async def can_proceed(self) -> bool:
        """Check if a request can proceed."""
        async with self._lock:
            if self._state == "closed":
                return True
            
            if self._state == "open":
                # Check if recovery timeout has passed
                if self._last_failure:
                    elapsed = time.monotonic() - self._last_failure
                    if elapsed >= self._recovery_timeout:
                        self._state = "half-open"
                        return True
                return False
            
            # half-open: allow one request to test
            return True


# ═══════════════════════════════════════════════════════════════════════════════
# BASE PROVIDER IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

class BaseProvider(BaseModule[ChatRequest, ChatResponse]):
    """
    Foundation base class for all LLM provider adapters.
    
    Provides:
    - Unified chat completion interface
    - Streaming support
    - Tool calling support
    - Rate limiting
    - Circuit breaker
    - Automatic retries
    - Full observability
    
    Subclasses must implement:
    - _do_chat: Execute the actual API call
    - _do_stream: Execute streaming API call
    
    Example:
        class OpenAIProvider(BaseProvider):
            async def _do_chat(self, request, context):
                # Call OpenAI API
                response = await self._client.chat.completions.create(...)
                return ChatResponse(...)
    """
    
    MODULE_NAME: ClassVar[str] = "BaseProvider"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"llm", "chat", "completion"}
    
    def __init__(
        self,
        provider_config: ProviderConfig,
        **kwargs,
    ):
        """
        Initialize the provider.
        
        Args:
            provider_config: Provider configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._provider_config = provider_config
        self._provider_metrics = ProviderMetrics()
        self._status = ProviderStatus.HEALTHY
        
        # Rate limiting
        self._rate_limiter = RateLimiter(
            requests_per_minute=provider_config.rate_limit_rpm,
            tokens_per_minute=provider_config.rate_limit_tpm,
        )
        
        # Circuit breaker
        self._circuit_breaker = CircuitBreaker()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROPERTIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def provider_name(self) -> str:
        """Get the provider name."""
        return self._provider_config.provider_name
    
    @property
    def provider_status(self) -> ProviderStatus:
        """Get the current provider status."""
        return self._status
    
    @property
    def provider_metrics(self) -> ProviderMetrics:
        """Get provider metrics."""
        return self._provider_metrics
    
    @property
    def default_model(self) -> Optional[str]:
        """Get the default model."""
        return self._provider_config.default_model
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MAIN EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute(
        self,
        input: ChatRequest,
        context: ExecutionContext,
    ) -> Result[ChatResponse, Exception]:
        """
        Execute a chat completion request.
        
        Args:
            input: The chat request
            context: Execution context
            
        Returns:
            Result containing the response or an error
        """
        # Check circuit breaker
        if not await self._circuit_breaker.can_proceed():
            self._status = ProviderStatus.UNAVAILABLE
            return Err(ProviderError(
                f"Provider '{self.provider_name}' circuit breaker is open",
                error_code=ErrorCode.PROVIDER_UNAVAILABLE,
            ))
        
        # Check rate limit
        if not await self._rate_limiter.acquire():
            self._provider_metrics.rate_limit_hits += 1
            self._status = ProviderStatus.RATE_LIMITED
            return Err(ProviderRateLimitError(
                f"Rate limit exceeded for provider '{self.provider_name}'"
            ))
        
        # Track metrics
        self._provider_metrics.request_count += 1
        self._provider_metrics.last_request = datetime.utcnow()
        start_time = time.perf_counter()
        
        # Apply defaults
        if input.model is None:
            input.model = self.default_model
        
        try:
            # Execute with retries
            response = await self._execute_with_retry(input, context)
            
            # Track success
            latency_ms = (time.perf_counter() - start_time) * 1000
            response.latency_ms = latency_ms
            
            self._provider_metrics.success_count += 1
            self._provider_metrics.total_tokens += response.usage.total_tokens
            self._provider_metrics.total_latency_ms += latency_ms
            
            await self._circuit_breaker.record_success()
            self._status = ProviderStatus.HEALTHY
            
            return Ok(response)
            
        except Exception as e:
            self._provider_metrics.error_count += 1
            self._provider_metrics.last_error = str(e)
            
            await self._circuit_breaker.record_failure()
            self._status = ProviderStatus.ERROR
            
            return Err(e)
    
    async def _execute_with_retry(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> ChatResponse:
        """Execute request with automatic retry."""
        last_error: Optional[Exception] = None
        
        for attempt in range(self._provider_config.max_retries + 1):
            try:
                async with asyncio.timeout(self._provider_config.timeout_seconds):
                    return await self._do_chat(request, context)
                    
            except asyncio.TimeoutError:
                last_error = ProviderTimeoutError(
                    f"Request to '{self.provider_name}' timed out"
                )
                
            except Exception as e:
                # Don't retry authentication errors
                if "auth" in str(e).lower() or "api key" in str(e).lower():
                    raise ProviderAuthenticationError(
                        f"Authentication failed for '{self.provider_name}': {e}",
                        cause=e,
                    )
                last_error = e
            
            # Exponential backoff
            if attempt < self._provider_config.max_retries:
                delay = min(2 ** attempt * 0.1, 10.0)
                await asyncio.sleep(delay)
        
        raise last_error or ProviderError(f"Request to '{self.provider_name}' failed")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STREAMING
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def stream(
        self,
        request: ChatRequest,
        context: Optional[ExecutionContext] = None,
    ) -> AsyncIterator[StreamChunk]:
        """
        Stream a chat completion response.
        
        Args:
            request: The chat request
            context: Optional execution context
            
        Yields:
            StreamChunk objects as they arrive
        """
        request.stream = True
        context = context or ExecutionContext(
            request_id=str(id(request)),
            correlation_id=str(id(request)),
            timestamp=datetime.utcnow(),
        )
        
        # Check circuit breaker
        if not await self._circuit_breaker.can_proceed():
            raise ProviderError(
                f"Provider '{self.provider_name}' circuit breaker is open"
            )
        
        # Check rate limit
        if not await self._rate_limiter.acquire():
            self._provider_metrics.rate_limit_hits += 1
            raise ProviderRateLimitError(
                f"Rate limit exceeded for provider '{self.provider_name}'"
            )
        
        try:
            async for chunk in self._do_stream(request, context):
                yield chunk
                
            await self._circuit_breaker.record_success()
            
        except Exception as e:
            await self._circuit_breaker.record_failure()
            raise
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ABSTRACT METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    @abstractmethod
    async def _do_chat(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> ChatResponse:
        """
        Execute the actual chat completion API call.
        
        This method must be implemented by subclasses.
        
        Args:
            request: The chat request
            context: Execution context
            
        Returns:
            The chat response
        """
        ...
    
    @abstractmethod
    async def _do_stream(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> AsyncIterator[StreamChunk]:
        """
        Execute the streaming chat completion API call.
        
        This method must be implemented by subclasses.
        
        Args:
            request: The chat request
            context: Execution context
            
        Yields:
            StreamChunk objects
        """
        ...
    
    # ═══════════════════════════════════════════════════════════════════════════
    # UTILITY METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def list_models(self) -> List[str]:
        """
        List available models.
        
        Override this method to provide model listing.
        
        Returns:
            List of model identifiers
        """
        return []
    
    async def validate_api_key(self) -> bool:
        """
        Validate the API key.
        
        Override this method to implement validation.
        
        Returns:
            True if the API key is valid
        """
        return True

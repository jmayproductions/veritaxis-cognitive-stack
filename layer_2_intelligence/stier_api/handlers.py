# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - API Handlers
# ═══════════════════════════════════════════════════════════════════════════════
# Request handlers for API endpoints.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, AsyncIterator, Dict, Optional

from .models import (
    ChatRequest,
    ChatResponse,
    StreamChunk,
    Choice,
    StreamChoice,
    MessageOutput,
    DeltaOutput,
    UsageInfo,
    ErrorResponse,
)
from ..core import Result, Ok, Err
from ..providers import BaseProvider, Message


# ═══════════════════════════════════════════════════════════════════════════════
# CHAT HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

class ChatHandler:
    """
    Handler for chat completion requests.
    
    Example:
        handler = ChatHandler(provider=my_provider)
        response = await handler.handle(request)
    """
    
    def __init__(
        self,
        provider: BaseProvider,
        default_model: Optional[str] = None,
    ):
        """
        Initialize the handler.
        
        Args:
            provider: LLM provider to use
            default_model: Default model if not specified in request
        """
        self._provider = provider
        self._default_model = default_model
    
    async def handle(
        self,
        request: ChatRequest,
    ) -> Result[ChatResponse, ErrorResponse]:
        """
        Handle a chat completion request.
        
        Args:
            request: The chat request
            
        Returns:
            Result containing response or error
        """
        try:
            # Convert messages
            messages = [
                Message(role=m.role, content=m.content)
                for m in request.messages
            ]
            
            # Build provider request
            from ..providers import ChatRequest as ProviderRequest
            
            provider_request = ProviderRequest(
                messages=messages,
                model=request.model or self._default_model,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                stop=request.stop,
            )
            
            # Call provider
            result = await self._provider.chat(provider_request)
            
            if result.is_err():
                return Err(ErrorResponse.create(
                    message=str(result.error),
                    type="provider_error",
                ))
            
            provider_response = result.value
            
            # Build response
            response = ChatResponse(
                id=f"chatcmpl-{uuid.uuid4().hex[:24]}",
                model=provider_response.model or request.model or "",
                choices=[
                    Choice(
                        index=0,
                        message=MessageOutput(
                            role="assistant",
                            content=provider_response.content,
                            tool_calls=[
                                {
                                    "id": tc.id,
                                    "type": "function",
                                    "function": {
                                        "name": tc.name,
                                        "arguments": json.dumps(tc.arguments),
                                    },
                                }
                                for tc in (provider_response.tool_calls or [])
                            ] if provider_response.tool_calls else None,
                        ),
                        finish_reason=provider_response.finish_reason or "stop",
                    ),
                ],
                usage=UsageInfo(
                    prompt_tokens=provider_response.usage.prompt_tokens if provider_response.usage else 0,
                    completion_tokens=provider_response.usage.completion_tokens if provider_response.usage else 0,
                    total_tokens=provider_response.usage.total_tokens if provider_response.usage else 0,
                ) if provider_response.usage else None,
            )
            
            return Ok(response)
            
        except Exception as e:
            return Err(ErrorResponse.create(
                message=str(e),
                type="internal_error",
            ))
    
    async def handle_stream(
        self,
        request: ChatRequest,
    ) -> AsyncIterator[StreamChunk]:
        """
        Handle a streaming chat completion request.
        
        Args:
            request: The chat request
            
        Yields:
            Stream chunks
        """
        chunk_id = f"chatcmpl-{uuid.uuid4().hex[:24]}"
        model = request.model or self._default_model or ""
        
        try:
            # Convert messages
            messages = [
                Message(role=m.role, content=m.content)
                for m in request.messages
            ]
            
            # Build provider request
            from ..providers import ChatRequest as ProviderRequest
            
            provider_request = ProviderRequest(
                messages=messages,
                model=request.model or self._default_model,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                stop=request.stop,
            )
            
            # First chunk with role
            yield StreamChunk(
                id=chunk_id,
                model=model,
                choices=[
                    StreamChoice(
                        index=0,
                        delta=DeltaOutput(role="assistant"),
                    ),
                ],
            )
            
            # Stream from provider
            async for provider_chunk in self._provider.stream(provider_request):
                yield StreamChunk(
                    id=chunk_id,
                    model=model,
                    choices=[
                        StreamChoice(
                            index=0,
                            delta=DeltaOutput(content=provider_chunk.content),
                        ),
                    ],
                )
            
            # Final chunk
            yield StreamChunk(
                id=chunk_id,
                model=model,
                choices=[
                    StreamChoice(
                        index=0,
                        delta=DeltaOutput(),
                        finish_reason="stop",
                    ),
                ],
            )
            
        except Exception as e:
            # Error chunk
            yield StreamChunk(
                id=chunk_id,
                model=model,
                choices=[
                    StreamChoice(
                        index=0,
                        delta=DeltaOutput(content=f"\n\nError: {e}"),
                        finish_reason="error",
                    ),
                ],
            )


# ═══════════════════════════════════════════════════════════════════════════════
# HEALTH HANDLER
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class HealthStatus:
    """Health check status."""
    status: str  # "healthy", "degraded", "unhealthy"
    version: str
    uptime_seconds: float
    checks: Dict[str, Dict[str, Any]]
    timestamp: str


class HealthHandler:
    """
    Handler for health check requests.
    
    Example:
        handler = HealthHandler(version="1.0.0")
        status = await handler.check()
    """
    
    def __init__(
        self,
        version: str = "1.0.0",
    ):
        """
        Initialize the handler.
        
        Args:
            version: Service version
        """
        self._version = version
        self._start_time = datetime.utcnow()
        self._checks: Dict[str, callable] = {}
    
    def add_check(self, name: str, check: callable) -> None:
        """Add a health check."""
        self._checks[name] = check
    
    async def check(self) -> HealthStatus:
        """
        Perform health check.
        
        Returns:
            Health status
        """
        checks = {}
        all_healthy = True
        
        for name, check_func in self._checks.items():
            try:
                result = check_func()
                if hasattr(result, '__await__'):
                    result = await result
                
                checks[name] = {
                    "status": "healthy" if result else "unhealthy",
                    "healthy": result,
                }
                if not result:
                    all_healthy = False
                    
            except Exception as e:
                checks[name] = {
                    "status": "unhealthy",
                    "healthy": False,
                    "error": str(e),
                }
                all_healthy = False
        
        uptime = (datetime.utcnow() - self._start_time).total_seconds()
        
        return HealthStatus(
            status="healthy" if all_healthy else "unhealthy",
            version=self._version,
            uptime_seconds=uptime,
            checks=checks,
            timestamp=datetime.utcnow().isoformat(),
        )

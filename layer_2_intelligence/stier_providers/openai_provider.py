# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - OpenAI Provider
# ═══════════════════════════════════════════════════════════════════════════════
# OpenAI API adapter supporting GPT-4, GPT-4o, and o1 models with full
# streaming and tool calling support.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import os
from typing import Any, AsyncIterator, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseProvider,
    ProviderConfig,
    ChatRequest,
    ChatResponse,
    StreamChunk,
    Message,
    ToolCall,
    Usage,
    ExecutionContext,
    ProviderAuthenticationError,
)


class OpenAIProvider(BaseProvider):
    """
    OpenAI API provider adapter.
    
    Supports:
    - GPT-4, GPT-4o, GPT-4o-mini
    - o1 and o1-mini reasoning models
    - Streaming responses
    - Tool/function calling
    - Vision (for supported models)
    
    Example:
        provider = OpenAIProvider(api_key="sk-...")
        async with provider.lifecycle() as p:
            response = await p.execute(ChatRequest(
                messages=[Message(role="user", content="Hello!")],
                model="gpt-4o",
            ), context)
    """
    
    MODULE_NAME: ClassVar[str] = "OpenAIProvider"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"llm", "chat", "completion", "openai"}
    
    # Available models
    MODELS = {
        "gpt-4o": {"context": 128000, "output": 16384, "supports_tools": True},
        "gpt-4o-mini": {"context": 128000, "output": 16384, "supports_tools": True},
        "gpt-4-turbo": {"context": 128000, "output": 4096, "supports_tools": True},
        "gpt-4": {"context": 8192, "output": 4096, "supports_tools": True},
        "o1": {"context": 200000, "output": 100000, "supports_tools": False},
        "o1-mini": {"context": 128000, "output": 65536, "supports_tools": False},
        "o1-preview": {"context": 128000, "output": 32768, "supports_tools": False},
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        organization: Optional[str] = None,
        default_model: str = "gpt-4o",
        **kwargs,
    ):
        """
        Initialize OpenAI provider.
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            base_url: Custom API base URL
            organization: OpenAI organization ID
            default_model: Default model to use
            **kwargs: Additional BaseProvider arguments
        """
        config = ProviderConfig(
            provider_name="openai",
            api_key=api_key or os.environ.get("OPENAI_API_KEY"),
            base_url=base_url or "https://api.openai.com/v1",
            default_model=default_model,
            rate_limit_rpm=500,
            rate_limit_tpm=200000,
        )
        
        super().__init__(provider_config=config, **kwargs)
        
        self._organization = organization
        self._client = None
    
    async def _on_initialize(self) -> None:
        """Initialize the OpenAI client."""
        try:
            import openai
            
            self._client = openai.AsyncOpenAI(
                api_key=self._provider_config.api_key,
                base_url=self._provider_config.base_url,
                organization=self._organization,
                timeout=self._provider_config.timeout_seconds,
            )
        except ImportError:
            # Fallback to httpx if openai package not installed
            self._logger.warning("openai package not installed, using httpx fallback")
            self._client = None
        except Exception as e:
            raise ProviderAuthenticationError(f"Failed to initialize OpenAI client: {e}")
    
    async def _do_chat(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> ChatResponse:
        """Execute chat completion request."""
        if self._client is None:
            return await self._do_chat_httpx(request, context)
        
        # Build messages
        messages = [
            {"role": m.role, "content": m.content, **({"name": m.name} if m.name else {})}
            for m in request.messages
        ]
        
        # Build request kwargs
        kwargs: Dict[str, Any] = {
            "model": request.model or self.default_model,
            "messages": messages,
            "temperature": request.temperature,
        }
        
        if request.max_tokens:
            kwargs["max_tokens"] = request.max_tokens
        
        if request.stop:
            kwargs["stop"] = request.stop
        
        # Add tools if supported and provided
        model_info = self.MODELS.get(kwargs["model"], {})
        if request.tools and model_info.get("supports_tools", True):
            kwargs["tools"] = [t.to_openai_format() if hasattr(t, 'to_openai_format') else {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                }
            } for t in request.tools]
            
            if request.tool_choice:
                kwargs["tool_choice"] = request.tool_choice
        
        # Make request
        response = await self._client.chat.completions.create(**kwargs)
        
        # Parse response
        choice = response.choices[0]
        message = choice.message
        
        tool_calls = None
        if message.tool_calls:
            tool_calls = [
                ToolCall(
                    id=tc.id,
                    name=tc.function.name,
                    arguments=tc.function.arguments,
                )
                for tc in message.tool_calls
            ]
        
        return ChatResponse(
            id=response.id,
            model=response.model,
            content=message.content,
            tool_calls=tool_calls,
            finish_reason=choice.finish_reason or "stop",
            usage=Usage(
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                total_tokens=response.usage.total_tokens,
            ),
        )
    
    async def _do_chat_httpx(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> ChatResponse:
        """Fallback implementation using httpx."""
        import httpx
        
        headers = {
            "Authorization": f"Bearer {self._provider_config.api_key}",
            "Content-Type": "application/json",
        }
        
        if self._organization:
            headers["OpenAI-Organization"] = self._organization
        
        messages = [
            {"role": m.role, "content": m.content}
            for m in request.messages
        ]
        
        data = {
            "model": request.model or self.default_model,
            "messages": messages,
            "temperature": request.temperature,
        }
        
        if request.max_tokens:
            data["max_tokens"] = request.max_tokens
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self._provider_config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self._provider_config.timeout_seconds,
            )
            response.raise_for_status()
            result = response.json()
        
        choice = result["choices"][0]
        usage = result.get("usage", {})
        
        return ChatResponse(
            id=result["id"],
            model=result["model"],
            content=choice["message"].get("content"),
            finish_reason=choice.get("finish_reason", "stop"),
            usage=Usage(
                prompt_tokens=usage.get("prompt_tokens", 0),
                completion_tokens=usage.get("completion_tokens", 0),
                total_tokens=usage.get("total_tokens", 0),
            ),
        )
    
    async def _do_stream(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> AsyncIterator[StreamChunk]:
        """Stream chat completion response."""
        if self._client is None:
            async for chunk in self._do_stream_httpx(request, context):
                yield chunk
            return
        
        messages = [
            {"role": m.role, "content": m.content}
            for m in request.messages
        ]
        
        kwargs: Dict[str, Any] = {
            "model": request.model or self.default_model,
            "messages": messages,
            "temperature": request.temperature,
            "stream": True,
        }
        
        if request.max_tokens:
            kwargs["max_tokens"] = request.max_tokens
        
        stream = await self._client.chat.completions.create(**kwargs)
        
        async for chunk in stream:
            if chunk.choices:
                delta = chunk.choices[0].delta
                content = delta.content if delta else ""
                is_final = chunk.choices[0].finish_reason is not None
                
                yield StreamChunk(
                    content=content or "",
                    is_final=is_final,
                )
    
    async def _do_stream_httpx(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> AsyncIterator[StreamChunk]:
        """Fallback streaming using httpx."""
        import httpx
        
        headers = {
            "Authorization": f"Bearer {self._provider_config.api_key}",
            "Content-Type": "application/json",
        }
        
        messages = [
            {"role": m.role, "content": m.content}
            for m in request.messages
        ]
        
        data = {
            "model": request.model or self.default_model,
            "messages": messages,
            "temperature": request.temperature,
            "stream": True,
        }
        
        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                f"{self._provider_config.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self._provider_config.timeout_seconds,
            ) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            yield StreamChunk(content="", is_final=True)
                            break
                        
                        try:
                            chunk_data = json.loads(data_str)
                            if chunk_data.get("choices"):
                                delta = chunk_data["choices"][0].get("delta", {})
                                content = delta.get("content", "")
                                is_final = chunk_data["choices"][0].get("finish_reason") is not None
                                yield StreamChunk(content=content, is_final=is_final)
                        except json.JSONDecodeError:
                            continue
    
    def list_models(self) -> List[str]:
        """List available models."""
        return list(self.MODELS.keys())
    
    async def validate_api_key(self) -> bool:
        """Validate the API key."""
        try:
            if self._client:
                await self._client.models.list()
                return True
        except Exception:
            return False
        return False

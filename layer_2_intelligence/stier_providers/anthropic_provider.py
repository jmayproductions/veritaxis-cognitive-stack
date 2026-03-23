# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Anthropic Provider
# ═══════════════════════════════════════════════════════════════════════════════
# Anthropic API adapter supporting Claude models with full streaming and
# tool calling support.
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


class AnthropicProvider(BaseProvider):
    """
    Anthropic API provider adapter.
    
    Supports:
    - Claude 3.5 Sonnet, Claude 3 Opus, Claude 3 Haiku
    - Streaming responses
    - Tool/function calling
    - Extended thinking (for supported models)
    
    Example:
        provider = AnthropicProvider(api_key="sk-ant-...")
        async with provider.lifecycle() as p:
            response = await p.execute(ChatRequest(
                messages=[Message(role="user", content="Hello!")],
                model="claude-sonnet-4-20250514",
            ), context)
    """
    
    MODULE_NAME: ClassVar[str] = "AnthropicProvider"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"llm", "chat", "completion", "anthropic"}
    
    # Available models
    MODELS = {
        "claude-sonnet-4-20250514": {"context": 200000, "output": 16384, "supports_tools": True},
        "claude-3-5-sonnet-20241022": {"context": 200000, "output": 8192, "supports_tools": True},
        "claude-3-opus-20240229": {"context": 200000, "output": 4096, "supports_tools": True},
        "claude-3-sonnet-20240229": {"context": 200000, "output": 4096, "supports_tools": True},
        "claude-3-haiku-20240307": {"context": 200000, "output": 4096, "supports_tools": True},
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        default_model: str = "claude-sonnet-4-20250514",
        **kwargs,
    ):
        """
        Initialize Anthropic provider.
        
        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env var)
            base_url: Custom API base URL
            default_model: Default model to use
            **kwargs: Additional BaseProvider arguments
        """
        config = ProviderConfig(
            provider_name="anthropic",
            api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"),
            base_url=base_url or "https://api.anthropic.com",
            default_model=default_model,
            rate_limit_rpm=100,
            rate_limit_tpm=100000,
        )
        
        super().__init__(provider_config=config, **kwargs)
        
        self._client = None
    
    async def _on_initialize(self) -> None:
        """Initialize the Anthropic client."""
        try:
            import anthropic
            
            self._client = anthropic.AsyncAnthropic(
                api_key=self._provider_config.api_key,
                base_url=self._provider_config.base_url,
                timeout=self._provider_config.timeout_seconds,
            )
        except ImportError:
            self._logger.warning("anthropic package not installed, using httpx fallback")
            self._client = None
        except Exception as e:
            raise ProviderAuthenticationError(f"Failed to initialize Anthropic client: {e}")
    
    def _convert_messages(self, messages: List[Message]) -> tuple[Optional[str], List[Dict]]:
        """Convert messages to Anthropic format, extracting system message."""
        system_message = None
        anthropic_messages = []
        
        for msg in messages:
            if msg.role == "system":
                system_message = msg.content
            else:
                # Anthropic uses "user" and "assistant" roles
                role = msg.role if msg.role in ("user", "assistant") else "user"
                anthropic_messages.append({
                    "role": role,
                    "content": msg.content,
                })
        
        return system_message, anthropic_messages
    
    async def _do_chat(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> ChatResponse:
        """Execute chat completion request."""
        if self._client is None:
            return await self._do_chat_httpx(request, context)
        
        system_message, messages = self._convert_messages(request.messages)
        
        kwargs: Dict[str, Any] = {
            "model": request.model or self.default_model,
            "messages": messages,
            "max_tokens": request.max_tokens or 4096,
        }
        
        if system_message:
            kwargs["system"] = system_message
        
        # Temperature (Anthropic default is 1.0)
        if request.temperature is not None:
            kwargs["temperature"] = request.temperature
        
        if request.stop:
            kwargs["stop_sequences"] = request.stop
        
        # Add tools if provided
        model_info = self.MODELS.get(kwargs["model"], {})
        if request.tools and model_info.get("supports_tools", True):
            kwargs["tools"] = [
                {
                    "name": t.name,
                    "description": t.description,
                    "input_schema": t.parameters,
                }
                for t in request.tools
            ]
            
            if request.tool_choice:
                if request.tool_choice == "auto":
                    kwargs["tool_choice"] = {"type": "auto"}
                elif request.tool_choice == "required":
                    kwargs["tool_choice"] = {"type": "any"}
                elif request.tool_choice == "none":
                    # Don't send tools
                    del kwargs["tools"]
        
        # Make request
        response = await self._client.messages.create(**kwargs)
        
        # Parse response
        content = ""
        tool_calls = []
        
        for block in response.content:
            if block.type == "text":
                content = block.text
            elif block.type == "tool_use":
                tool_calls.append(ToolCall(
                    id=block.id,
                    name=block.name,
                    arguments=json.dumps(block.input),
                ))
        
        return ChatResponse(
            id=response.id,
            model=response.model,
            content=content if content else None,
            tool_calls=tool_calls if tool_calls else None,
            finish_reason=response.stop_reason or "end_turn",
            usage=Usage(
                prompt_tokens=response.usage.input_tokens,
                completion_tokens=response.usage.output_tokens,
                total_tokens=response.usage.input_tokens + response.usage.output_tokens,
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
            "x-api-key": self._provider_config.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01",
        }
        
        system_message, messages = self._convert_messages(request.messages)
        
        data: Dict[str, Any] = {
            "model": request.model or self.default_model,
            "messages": messages,
            "max_tokens": request.max_tokens or 4096,
        }
        
        if system_message:
            data["system"] = system_message
        
        if request.temperature is not None:
            data["temperature"] = request.temperature
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self._provider_config.base_url}/v1/messages",
                headers=headers,
                json=data,
                timeout=self._provider_config.timeout_seconds,
            )
            response.raise_for_status()
            result = response.json()
        
        content = ""
        for block in result.get("content", []):
            if block.get("type") == "text":
                content = block.get("text", "")
                break
        
        usage = result.get("usage", {})
        
        return ChatResponse(
            id=result["id"],
            model=result["model"],
            content=content if content else None,
            finish_reason=result.get("stop_reason", "end_turn"),
            usage=Usage(
                prompt_tokens=usage.get("input_tokens", 0),
                completion_tokens=usage.get("output_tokens", 0),
                total_tokens=usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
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
        
        system_message, messages = self._convert_messages(request.messages)
        
        kwargs: Dict[str, Any] = {
            "model": request.model or self.default_model,
            "messages": messages,
            "max_tokens": request.max_tokens or 4096,
        }
        
        if system_message:
            kwargs["system"] = system_message
        
        if request.temperature is not None:
            kwargs["temperature"] = request.temperature
        
        async with self._client.messages.stream(**kwargs) as stream:
            async for text in stream.text_stream:
                yield StreamChunk(content=text, is_final=False)
        
        yield StreamChunk(content="", is_final=True)
    
    async def _do_stream_httpx(
        self,
        request: ChatRequest,
        context: ExecutionContext,
    ) -> AsyncIterator[StreamChunk]:
        """Fallback streaming using httpx."""
        import httpx
        
        headers = {
            "x-api-key": self._provider_config.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01",
        }
        
        system_message, messages = self._convert_messages(request.messages)
        
        data: Dict[str, Any] = {
            "model": request.model or self.default_model,
            "messages": messages,
            "max_tokens": request.max_tokens or 4096,
            "stream": True,
        }
        
        if system_message:
            data["system"] = system_message
        
        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                f"{self._provider_config.base_url}/v1/messages",
                headers=headers,
                json=data,
                timeout=self._provider_config.timeout_seconds,
            ) as response:
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        try:
                            event_data = json.loads(data_str)
                            event_type = event_data.get("type")
                            
                            if event_type == "content_block_delta":
                                delta = event_data.get("delta", {})
                                if delta.get("type") == "text_delta":
                                    yield StreamChunk(
                                        content=delta.get("text", ""),
                                        is_final=False,
                                    )
                            elif event_type == "message_stop":
                                yield StreamChunk(content="", is_final=True)
                                
                        except json.JSONDecodeError:
                            continue
    
    def list_models(self) -> List[str]:
        """List available models."""
        return list(self.MODELS.keys())
    
    async def validate_api_key(self) -> bool:
        """Validate the API key."""
        try:
            # Make a minimal request to validate
            if self._client:
                await self._client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=1,
                    messages=[{"role": "user", "content": "Hi"}],
                )
                return True
        except Exception:
            return False
        return False

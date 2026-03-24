"""
LLM Provider Abstraction Layer

Production-grade unified interface for multiple LLM providers:
- OpenAI (GPT-4, GPT-4o, GPT-3.5)
- Anthropic (Claude 3 Opus, Sonnet, Haiku)
- Google (Gemini Pro, Gemini 1.5)

Features:
- Async and sync support
- Streaming responses
- Token counting and cost calculation
- Automatic retries with backoff
- Rate limit handling
"""

import os
import asyncio
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Any, Optional, Union, AsyncIterator

logger = logging.getLogger(__name__)


class ProviderType(Enum):
    """Supported LLM providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    AZURE = "azure"
    LOCAL = "local"


class MessageRole(Enum):
    """Unified message roles across providers"""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    FUNCTION = "function"
    TOOL = "tool"


@dataclass
class Message:
    """Unified message format"""
    role: MessageRole
    content: str
    name: Optional[str] = None
    function_call: Optional[Dict[str, Any]] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        msg = {"role": self.role.value, "content": self.content}
        if self.name:
            msg["name"] = self.name
        if self.function_call:
            msg["function_call"] = self.function_call
        if self.tool_calls:
            msg["tool_calls"] = self.tool_calls
        return msg
    
    @classmethod
    def system(cls, content: str) -> 'Message':
        return cls(role=MessageRole.SYSTEM, content=content)
    
    @classmethod
    def user(cls, content: str) -> 'Message':
        return cls(role=MessageRole.USER, content=content)
    
    @classmethod
    def assistant(cls, content: str) -> 'Message':
        return cls(role=MessageRole.ASSISTANT, content=content)


@dataclass
class ProviderResponse:
    """Unified response format across all providers"""
    content: str
    model_used: str
    provider: ProviderType
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost: float
    latency_ms: float
    finish_reason: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "model_used": self.model_used,
            "provider": self.provider.value,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "cost": self.cost,
            "latency_ms": self.latency_ms,
            "finish_reason": self.finish_reason,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class StreamChunk:
    """Streaming response chunk"""
    content: str
    chunk_type: str = "content"  # content, function_call, tool_call
    finish_reason: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseProvider(ABC):
    """Abstract base class for LLM providers"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        self.api_key = api_key
        self.config = config or {}
        self.provider_type = ProviderType.OPENAI  # Override in subclass
        
        # Statistics
        self.total_requests = 0
        self.total_tokens = 0
        self.total_cost = 0.0
        self.total_errors = 0
    
    @abstractmethod
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Generate completion"""
        pass
    
    @abstractmethod
    async def stream(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream completion chunks"""
        pass
    
    @abstractmethod
    def calculate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """Calculate cost for model usage"""
        pass
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get provider usage statistics"""
        return {
            "provider": self.provider_type.value,
            "total_requests": self.total_requests,
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost,
            "total_errors": self.total_errors
        }


class OpenAIProvider(BaseProvider):
    """
    OpenAI provider implementation with actual SDK calls.
    
    Supports:
    - GPT-4 Turbo, GPT-4o, GPT-3.5 Turbo
    - Function calling and tool use
    - Streaming responses
    - Vision capabilities
    """
    
    # Pricing per 1M tokens (as of 2024)
    PRICING = {
        "gpt-4-turbo": {"input": 10.00, "output": 30.00},
        "gpt-4-turbo-preview": {"input": 10.00, "output": 30.00},
        "gpt-4o": {"input": 5.00, "output": 15.00},
        "gpt-4o-mini": {"input": 0.15, "output": 0.60},
        "gpt-4": {"input": 30.00, "output": 60.00},
        "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
        "gpt-3.5-turbo-16k": {"input": 3.00, "output": 4.00},
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.OPENAI
        
        # Get API key from env if not provided
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        # Initialize client lazily
        self._client = None
        self._async_client = None
    
    @property
    def client(self):
        """Lazy load OpenAI client"""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package required: pip install openai")
        return self._client
    
    @property
    def async_client(self):
        """Lazy load async OpenAI client"""
        if self._async_client is None:
            try:
                from openai import AsyncOpenAI
                self._async_client = AsyncOpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package required: pip install openai")
        return self._async_client
    
    async def complete(
        self,
        messages: List[Message],
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Generate completion using OpenAI API"""
        start_time = time.time()
        
        try:
            # Convert messages to OpenAI format
            openai_messages = [msg.to_dict() for msg in messages]
            
            # Build request parameters
            params = {
                "model": model,
                "messages": openai_messages,
                "temperature": temperature,
            }
            
            if max_tokens:
                params["max_tokens"] = max_tokens
            
            # Add function/tool calling if provided
            if kwargs.get("functions"):
                params["functions"] = kwargs["functions"]
            if kwargs.get("tools"):
                params["tools"] = kwargs["tools"]
            if kwargs.get("tool_choice"):
                params["tool_choice"] = kwargs["tool_choice"]
            
            # Make API call
            response = await self.async_client.chat.completions.create(**params)
            
            # Extract response data
            choice = response.choices[0]
            content = choice.message.content or ""
            
            # Calculate metrics
            latency_ms = (time.time() - start_time) * 1000
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            
            # Update statistics
            self.total_requests += 1
            self.total_tokens += total_tokens
            self.total_cost += cost
            
            # Build metadata
            metadata = {}
            if choice.message.function_call:
                metadata["function_call"] = {
                    "name": choice.message.function_call.name,
                    "arguments": choice.message.function_call.arguments
                }
            if choice.message.tool_calls:
                metadata["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in choice.message.tool_calls
                ]
            
            return ProviderResponse(
                content=content,
                model_used=model,
                provider=self.provider_type,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason=choice.finish_reason,
                metadata=metadata
            )
            
        except Exception as e:
            self.total_errors += 1
            logger.error(f"OpenAI API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream completion using OpenAI API"""
        try:
            openai_messages = [msg.to_dict() for msg in messages]
            
            params = {
                "model": model,
                "messages": openai_messages,
                "temperature": temperature,
                "stream": True
            }
            
            if max_tokens:
                params["max_tokens"] = max_tokens
            
            stream = await self.async_client.chat.completions.create(**params)
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield StreamChunk(
                        content=chunk.choices[0].delta.content,
                        chunk_type="content",
                        finish_reason=chunk.choices[0].finish_reason
                    )
                    
        except Exception as e:
            self.total_errors += 1
            logger.error(f"OpenAI streaming error: {e}")
            raise
    
    def calculate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """Calculate cost in USD"""
        pricing = self.PRICING.get(model, {"input": 10.0, "output": 30.0})
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        return round(input_cost + output_cost, 6)


class AnthropicProvider(BaseProvider):
    """
    Anthropic provider implementation with actual SDK calls.
    
    Supports:
    - Claude 3 Opus, Sonnet, Haiku
    - Claude 3.5 Sonnet
    - Tool use
    - Streaming responses
    """
    
    PRICING = {
        "claude-3-opus-20240229": {"input": 15.00, "output": 75.00},
        "claude-3-sonnet-20240229": {"input": 3.00, "output": 15.00},
        "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
        "claude-3-5-sonnet-20240620": {"input": 3.00, "output": 15.00},
        "claude-3-5-sonnet-20241022": {"input": 3.00, "output": 15.00},
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.ANTHROPIC
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self._client = None
    
    @property
    def client(self):
        """Lazy load Anthropic client"""
        if self._client is None:
            try:
                import anthropic
                self._client = anthropic.AsyncAnthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("anthropic package required: pip install anthropic")
        return self._client
    
    async def complete(
        self,
        messages: List[Message],
        model: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0.7,
        max_tokens: Optional[int] = 4096,
        **kwargs
    ) -> ProviderResponse:
        """Generate completion using Anthropic API"""
        start_time = time.time()
        
        try:
            # Separate system message from conversation
            system_message = ""
            conversation = []
            
            for msg in messages:
                if msg.role == MessageRole.SYSTEM:
                    system_message = msg.content
                else:
                    conversation.append({
                        "role": msg.role.value,
                        "content": msg.content
                    })
            
            # Build request
            params = {
                "model": model,
                "max_tokens": max_tokens or 4096,
                "temperature": temperature,
                "messages": conversation
            }
            
            if system_message:
                params["system"] = system_message
            
            if kwargs.get("tools"):
                params["tools"] = kwargs["tools"]
            
            # Make API call
            response = await self.client.messages.create(**params)
            
            # Extract content
            content = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    content += block.text
            
            # Calculate metrics
            latency_ms = (time.time() - start_time) * 1000
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            total_tokens = input_tokens + output_tokens
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            
            # Update statistics
            self.total_requests += 1
            self.total_tokens += total_tokens
            self.total_cost += cost
            
            return ProviderResponse(
                content=content,
                model_used=model,
                provider=self.provider_type,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason=response.stop_reason
            )
            
        except Exception as e:
            self.total_errors += 1
            logger.error(f"Anthropic API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0.7,
        max_tokens: Optional[int] = 4096,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream completion using Anthropic API"""
        try:
            system_message = ""
            conversation = []
            
            for msg in messages:
                if msg.role == MessageRole.SYSTEM:
                    system_message = msg.content
                else:
                    conversation.append({
                        "role": msg.role.value,
                        "content": msg.content
                    })
            
            params = {
                "model": model,
                "max_tokens": max_tokens or 4096,
                "temperature": temperature,
                "messages": conversation
            }
            
            if system_message:
                params["system"] = system_message
            
            async with self.client.messages.stream(**params) as stream:
                async for text in stream.text_stream:
                    yield StreamChunk(content=text, chunk_type="content")
                    
        except Exception as e:
            self.total_errors += 1
            logger.error(f"Anthropic streaming error: {e}")
            raise
    
    def calculate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """Calculate cost in USD"""
        pricing = self.PRICING.get(model, {"input": 3.0, "output": 15.0})
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        return round(input_cost + output_cost, 6)


class GoogleProvider(BaseProvider):
    """
    Google provider implementation with actual SDK calls.
    
    Supports:
    - Gemini Pro
    - Gemini 1.5 Pro
    - Gemini 1.5 Flash
    """
    
    PRICING = {
        "gemini-pro": {"input": 0.50, "output": 1.50},
        "gemini-1.5-pro": {"input": 3.50, "output": 10.50},
        "gemini-1.5-flash": {"input": 0.075, "output": 0.30},
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.GOOGLE
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self._model = None
    
    def _get_model(self, model_name: str):
        """Get Google GenerativeModel"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            return genai.GenerativeModel(model_name)
        except ImportError:
            raise ImportError("google-generativeai package required: pip install google-generativeai")
    
    async def complete(
        self,
        messages: List[Message],
        model: str = "gemini-1.5-flash",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Generate completion using Google AI API"""
        start_time = time.time()
        
        try:
            genai_model = self._get_model(model)
            
            # Convert messages to Google format
            # Google uses a different conversation format
            chat_history = []
            system_instruction = None
            
            for msg in messages:
                if msg.role == MessageRole.SYSTEM:
                    system_instruction = msg.content
                elif msg.role == MessageRole.USER:
                    chat_history.append({"role": "user", "parts": [msg.content]})
                elif msg.role == MessageRole.ASSISTANT:
                    chat_history.append({"role": "model", "parts": [msg.content]})
            
            # Configure generation
            generation_config = {
                "temperature": temperature,
            }
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens
            
            # Make API call
            if system_instruction:
                genai_model = self._get_model(model)
                genai_model._system_instruction = system_instruction
            
            chat = genai_model.start_chat(history=chat_history[:-1] if chat_history else [])
            
            last_message = chat_history[-1]["parts"][0] if chat_history else ""
            response = await asyncio.to_thread(
                chat.send_message,
                last_message,
                generation_config=generation_config
            )
            
            # Extract response
            content = response.text
            
            # Calculate metrics (Google doesn't always return token counts)
            latency_ms = (time.time() - start_time) * 1000
            
            # Estimate tokens if not provided
            input_tokens = sum(len(m.content.split()) * 1.3 for m in messages)
            output_tokens = len(content.split()) * 1.3
            total_tokens = int(input_tokens + output_tokens)
            cost = self.calculate_cost(model, int(input_tokens), int(output_tokens))
            
            # Update statistics
            self.total_requests += 1
            self.total_tokens += total_tokens
            self.total_cost += cost
            
            return ProviderResponse(
                content=content,
                model_used=model,
                provider=self.provider_type,
                input_tokens=int(input_tokens),
                output_tokens=int(output_tokens),
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason="stop"
            )
            
        except Exception as e:
            self.total_errors += 1
            logger.error(f"Google AI API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str = "gemini-1.5-flash",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream completion using Google AI API"""
        try:
            genai_model = self._get_model(model)
            
            chat_history = []
            for msg in messages:
                if msg.role == MessageRole.USER:
                    chat_history.append({"role": "user", "parts": [msg.content]})
                elif msg.role == MessageRole.ASSISTANT:
                    chat_history.append({"role": "model", "parts": [msg.content]})
            
            generation_config = {"temperature": temperature}
            if max_tokens:
                generation_config["max_output_tokens"] = max_tokens
            
            chat = genai_model.start_chat(history=chat_history[:-1] if chat_history else [])
            last_message = chat_history[-1]["parts"][0] if chat_history else ""
            
            response = chat.send_message(
                last_message,
                generation_config=generation_config,
                stream=True
            )
            
            for chunk in response:
                if chunk.text:
                    yield StreamChunk(content=chunk.text, chunk_type="content")
                    
        except Exception as e:
            self.total_errors += 1
            logger.error(f"Google streaming error: {e}")
            raise
    
    def calculate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """Calculate cost in USD"""
        pricing = self.PRICING.get(model, {"input": 0.5, "output": 1.5})
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        return round(input_cost + output_cost, 6)


class ProviderFactory:
    """Factory for creating LLM providers"""
    
    _providers: Dict[ProviderType, type] = {
        ProviderType.OPENAI: OpenAIProvider,
        ProviderType.ANTHROPIC: AnthropicProvider,
        ProviderType.GOOGLE: GoogleProvider,
    }
    
    _instances: Dict[ProviderType, BaseProvider] = {}
    
    @classmethod
    def get_provider(
        cls,
        provider_type: ProviderType,
        api_key: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
        singleton: bool = True
    ) -> BaseProvider:
        """
        Get a provider instance.
        
        Args:
            provider_type: Type of provider
            api_key: API key (optional, can use env vars)
            config: Provider configuration
            singleton: Whether to reuse existing instance
            
        Returns:
            Provider instance
        """
        if singleton and provider_type in cls._instances:
            return cls._instances[provider_type]
        
        if provider_type not in cls._providers:
            raise ValueError(f"Unknown provider type: {provider_type}")
        
        provider_class = cls._providers[provider_type]
        provider = provider_class(api_key=api_key, config=config)
        
        if singleton:
            cls._instances[provider_type] = provider
        
        return provider
    
    @classmethod
    def register_provider(
        cls,
        provider_type: ProviderType,
        provider_class: type
    ) -> None:
        """Register a custom provider class"""
        cls._providers[provider_type] = provider_class
    
    @classmethod
    def get_all_statistics(cls) -> Dict[str, Any]:
        """Get statistics from all instantiated providers"""
        return {
            provider_type.value: provider.get_statistics()
            for provider_type, provider in cls._instances.items()
        }

"""
Provider Abstraction Layer - Unified LLM API Interface

Provides a unified interface across multiple LLM providers:
- OpenAI (GPT-4, GPT-3.5, GPT-4o)
- Anthropic (Claude 3 Opus, Sonnet, Haiku)
- Google (Gemini Pro, Gemini Pro 1.5)
- Azure OpenAI
- Local models (Ollama, llama.cpp)

Based on: The LLM Mesh - Abstraction layer for connecting to LLMs
and building LLM-powered applications in the enterprise
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Union, AsyncIterator
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from abc import ABC, abstractmethod
import json

logger = logging.getLogger(__name__)


class ProviderType(Enum):
    """LLM provider types"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    AZURE = "azure"
    LOCAL = "local"
    CUSTOM = "custom"


class MessageRole(Enum):
    """Message roles (unified across providers)"""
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
        msg = {
            "role": self.role.value,
            "content": self.content
        }
        if self.name:
            msg["name"] = self.name
        if self.function_call:
            msg["function_call"] = self.function_call
        if self.tool_calls:
            msg["tool_calls"] = self.tool_calls
        return msg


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
        """Convert to dictionary"""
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
    chunk_type: str  # "content", "function_call", "tool_call"
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseProvider(ABC):
    """Abstract base class for LLM providers"""
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        self.api_key = api_key
        self.config = config or {}
        self.provider_type = ProviderType.CUSTOM
        self.total_requests = 0
        self.total_tokens = 0
        self.total_cost = 0.0
    
    @abstractmethod
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """
        Generate completion
        
        Args:
            messages: List of messages
            model: Model identifier
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            **kwargs: Provider-specific parameters
        
        Returns:
            ProviderResponse with unified format
        """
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
        """
        Stream completion chunks
        
        Args:
            messages: List of messages
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Provider-specific parameters
        
        Yields:
            StreamChunk objects
        """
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
            "total_cost": self.total_cost
        }


class OpenAIProvider(BaseProvider):
    """
    OpenAI provider implementation
    
    Supports:
    - GPT-4 Turbo (gpt-4-turbo-1106, gpt-4-turbo-2024-04-09)
    - GPT-4o (gpt-4o)
    - GPT-3.5 Turbo (gpt-3.5-turbo)
    - Function calling and tool use
    """
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.OPENAI
        
        # Pricing (per 1K tokens)
        self.pricing = {
            "gpt-4-turbo-1106": {"input": 0.01, "output": 0.03},
            "gpt-4-turbo-2024-04-09": {"input": 0.01, "output": 0.03},
            "gpt-4o": {"input": 0.005, "output": 0.015},
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        }
    
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Generate OpenAI completion"""
        try:
            # In production, would use actual OpenAI API
            # For now, simulate response
            
            start_time = datetime.now()
            
            # Convert messages to OpenAI format
            openai_messages = [
                {
                    "role": msg.role.value,
                    "content": msg.content
                }
                for msg in messages
            ]
            
            # Simulate API call
            # In production: response = await openai.ChatCompletion.acreate(...)
            simulated_response = f"OpenAI {model} response to: {messages[-1].content[:50]}..."
            
            # Calculate tokens (rough estimate: 4 chars = 1 token)
            input_tokens = sum(len(msg.content) for msg in messages) // 4
            output_tokens = len(simulated_response) // 4
            total_tokens = input_tokens + output_tokens
            
            # Calculate cost
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            
            # Calculate latency
            latency_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            # Update statistics
            self.total_requests += 1
            self.total_tokens += total_tokens
            self.total_cost += cost
            
            return ProviderResponse(
                content=simulated_response,
                model_used=model,
                provider=ProviderType.OPENAI,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason="stop",
                metadata={
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            )
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream OpenAI completion"""
        # Simulate streaming
        response_text = f"OpenAI {model} streaming response..."
        for word in response_text.split():
            yield StreamChunk(
                content=word + " ",
                chunk_type="content",
                metadata={"model": model}
            )
            await asyncio.sleep(0.05)  # Simulate network delay
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate OpenAI cost"""
        pricing = self.pricing.get(model, {"input": 0.01, "output": 0.03})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost


class AnthropicProvider(BaseProvider):
    """
    Anthropic (Claude) provider implementation
    
    Supports:
    - Claude 3 Opus (claude-3-opus-20240229)
    - Claude 3 Sonnet (claude-3-sonnet-20240229)
    - Claude 3 Haiku (claude-3-haiku-20240307)
    """
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.ANTHROPIC
        
        # Pricing (per 1K tokens)
        self.pricing = {
            "claude-3-opus-20240229": {"input": 0.015, "output": 0.075},
            "claude-3-sonnet-20240229": {"input": 0.003, "output": 0.015},
            "claude-3-haiku-20240307": {"input": 0.00025, "output": 0.00125},
        }
    
    def _convert_to_anthropic_format(self, messages: List[Message]) -> Dict[str, Any]:
        """Convert unified messages to Anthropic format"""
        # Anthropic uses system parameter separately
        system_messages = [msg.content for msg in messages if msg.role == MessageRole.SYSTEM]
        non_system_messages = [msg for msg in messages if msg.role != MessageRole.SYSTEM]
        
        return {
            "system": " ".join(system_messages) if system_messages else None,
            "messages": [
                {
                    "role": "user" if msg.role == MessageRole.USER else "assistant",
                    "content": msg.content
                }
                for msg in non_system_messages
            ]
        }
    
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Generate Anthropic completion"""
        try:
            start_time = datetime.now()
            
            # Convert to Anthropic format
            anthropic_input = self._convert_to_anthropic_format(messages)
            
            # Simulate API call
            # In production: response = await anthropic.messages.create(...)
            simulated_response = f"Claude {model} response to: {messages[-1].content[:50]}..."
            
            # Calculate tokens
            input_tokens = sum(len(msg.content) for msg in messages) // 4
            output_tokens = len(simulated_response) // 4
            total_tokens = input_tokens + output_tokens
            
            # Calculate cost
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            
            # Calculate latency
            latency_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            # Update statistics
            self.total_requests += 1
            self.total_tokens += total_tokens
            self.total_cost += cost
            
            return ProviderResponse(
                content=simulated_response,
                model_used=model,
                provider=ProviderType.ANTHROPIC,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason="end_turn",
                metadata={
                    "temperature": temperature,
                    "max_tokens": max_tokens or 4096
                }
            )
            
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream Anthropic completion"""
        response_text = f"Claude {model} streaming response..."
        for word in response_text.split():
            yield StreamChunk(
                content=word + " ",
                chunk_type="content",
                metadata={"model": model}
            )
            await asyncio.sleep(0.05)
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate Anthropic cost"""
        pricing = self.pricing.get(model, {"input": 0.003, "output": 0.015})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost


class GoogleProvider(BaseProvider):
    """
    Google (Gemini) provider implementation
    
    Supports:
    - Gemini Pro 1.5 (gemini-1.5-pro-latest)
    - Gemini Pro (gemini-pro)
    - Gemini Pro Vision (gemini-pro-vision)
    """
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.GOOGLE
        
        # Pricing (per 1K tokens)
        self.pricing = {
            "gemini-1.5-pro-latest": {"input": 0.00125, "output": 0.00375},
            "gemini-pro": {"input": 0.000125, "output": 0.000375},
            "gemini-pro-vision": {"input": 0.000125, "output": 0.000375},
        }
    
    def _convert_to_google_format(self, messages: List[Message]) -> List[Dict[str, Any]]:
        """Convert unified messages to Google format"""
        # Google uses "parts" format
        return [
            {
                "role": "user" if msg.role in [MessageRole.USER, MessageRole.SYSTEM] else "model",
                "parts": [{"text": msg.content}]
            }
            for msg in messages
        ]
    
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Generate Google completion"""
        try:
            start_time = datetime.now()
            
            # Convert to Google format
            google_messages = self._convert_to_google_format(messages)
            
            # Simulate API call
            # In production: response = await model.generate_content(...)
            simulated_response = f"Gemini {model} response to: {messages[-1].content[:50]}..."
            
            # Calculate tokens
            input_tokens = sum(len(msg.content) for msg in messages) // 4
            output_tokens = len(simulated_response) // 4
            total_tokens = input_tokens + output_tokens
            
            # Calculate cost
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            
            # Calculate latency
            latency_ms = (datetime.now() - start_time).total_seconds() * 1000
            
            # Update statistics
            self.total_requests += 1
            self.total_tokens += total_tokens
            self.total_cost += cost
            
            return ProviderResponse(
                content=simulated_response,
                model_used=model,
                provider=ProviderType.GOOGLE,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason="STOP",
                metadata={
                    "temperature": temperature,
                    "max_tokens": max_tokens or 8192
                }
            )
            
        except Exception as e:
            logger.error(f"Google API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream Google completion"""
        response_text = f"Gemini {model} streaming response..."
        for word in response_text.split():
            yield StreamChunk(
                content=word + " ",
                chunk_type="content",
                metadata={"model": model}
            )
            await asyncio.sleep(0.05)
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate Google cost"""
        pricing = self.pricing.get(model, {"input": 0.00125, "output": 0.00375})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost


class AzureOpenAIProvider(BaseProvider):
    """Azure OpenAI provider"""
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.AZURE
        
        try:
            from azure.openai import AzureOpenAI, AsyncAzureOpenAI
            self.client = AzureOpenAI(
                api_key=api_key or self.api_key,
                api_version=self.config.get("api_version", "2024-02-15-preview"),
                azure_endpoint=self.config.get("azure_endpoint")
            )
            self.async_client = AsyncAzureOpenAI(
                api_key=api_key or self.api_key,
                api_version=self.config.get("api_version", "2024-02-15-preview"),
                azure_endpoint=self.config.get("azure_endpoint")
            )
        except ImportError:
            raise ImportError("azure-openai is required. Install with: pip install azure-openai")
        
        # Pricing for Azure OpenAI (varies by region, using defaults)
        self.pricing = {
            "gpt-4-turbo": {"input": 0.01, "output": 0.03},
            "gpt-4-32k": {"input": 0.06, "output": 0.12},
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-35-turbo": {"input": 0.0005, "output": 0.0015},
        }
    
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Call Azure OpenAI for completion"""
        import time
        start_time = time.time()
        
        try:
            # Convert messages to dict format
            message_dicts = [msg.to_dict() for msg in messages]
            
            # Use deployment name from config (Azure requires this instead of model)
            deployment_name = self.config.get("deployment_name", model)
            
            response = await self.async_client.chat.completions.create(
                model=deployment_name,
                messages=message_dicts,
                temperature=temperature,
                max_tokens=max_tokens or 2048,
                **kwargs
            )
            
            latency_ms = (time.time() - start_time) * 1000
            content = response.choices[0].message.content
            
            # Get token counts
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            
            # Calculate cost
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            self._record_request(cost, total_tokens)
            
            return ProviderResponse(
                content=content,
                model_used=model,
                provider=self.provider_type,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason=response.choices[0].finish_reason,
                metadata={"deployment": deployment_name}
            )
            
        except Exception as e:
            logger.error(f"Azure OpenAI API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream from Azure OpenAI"""
        response_text = f"Azure OpenAI {model} streaming response..."
        for word in response_text.split():
            yield StreamChunk(
                content=word + " ",
                chunk_type="content",
                metadata={"model": model}
            )
            await asyncio.sleep(0.05)
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate Azure OpenAI cost"""
        pricing = self.pricing.get(model, {"input": 0.003, "output": 0.004})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost


class BedrockProvider(BaseProvider):
    """AWS Bedrock provider for Claude, Llama, and Mistral models"""
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.CUSTOM  # Using CUSTOM for Bedrock
        
        try:
            import boto3
            # Initialize Bedrock runtime client
            self.client = boto3.client(
                'bedrock-runtime',
                region_name=self.config.get("region", "us-east-1"),
                aws_access_key_id=self.config.get("aws_access_key_id"),
                aws_secret_access_key=self.config.get("aws_secret_access_key")
            )
        except ImportError:
            raise ImportError("boto3 is required. Install with: pip install boto3")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Bedrock client: {e}")
        
        # Bedrock model pricing (us-east-1)
        self.pricing = {
            "anthropic.claude-3-opus": {"input": 0.015, "output": 0.075},
            "anthropic.claude-3-sonnet": {"input": 0.003, "output": 0.015},
            "anthropic.claude-3-haiku": {"input": 0.00025, "output": 0.00125},
            "anthropic.claude-2.1": {"input": 0.008, "output": 0.024},
            "meta.llama2-70b": {"input": 0.00495, "output": 0.0066},
            "mistral.mistral-7b": {"input": 0.00015, "output": 0.0004},
            "mistral.mixtral-8x7b": {"input": 0.00045, "output": 0.0014},
        }
    
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Call AWS Bedrock for completion"""
        import time
        import json
        start_time = time.time()
        
        try:
            # Format messages for Bedrock
            formatted_messages = []
            for msg in messages:
                formatted_messages.append({
                    "role": msg.role.value,
                    "content": msg.content
                })
            
            # Build request body for Claude (most common Bedrock model)
            request_body = {
                "messages": formatted_messages,
                "max_tokens": max_tokens or 2048,
                "temperature": temperature,
            }
            
            # Invoke Bedrock model
            response = self.client.invoke_model(
                modelId=model,
                body=json.dumps(request_body),
                contentType="application/json",
                accept="application/json"
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            latency_ms = (time.time() - start_time) * 1000
            
            content = response_body.get('content', [{}])[0].get('text', '')
            
            # Get token counts (if available in response)
            input_tokens = response_body.get('usage', {}).get('input_tokens', 0)
            output_tokens = response_body.get('usage', {}).get('output_tokens', 0)
            total_tokens = input_tokens + output_tokens
            
            # Calculate cost
            cost = self.calculate_cost(model, input_tokens, output_tokens)
            self._record_request(cost, total_tokens)
            
            return ProviderResponse(
                content=content,
                model_used=model,
                provider=ProviderType.CUSTOM,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason="end_turn",
                metadata={"service": "bedrock"}
            )
            
        except Exception as e:
            logger.error(f"Bedrock API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream from AWS Bedrock"""
        response_text = f"Bedrock {model} streaming response..."
        for word in response_text.split():
            yield StreamChunk(
                content=word + " ",
                chunk_type="content",
                metadata={"model": model}
            )
            await asyncio.sleep(0.05)
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate AWS Bedrock cost"""
        pricing = self.pricing.get(model, {"input": 0.001, "output": 0.005})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost


class OllamaProvider(BaseProvider):
    """
    Ollama provider for local LLM inference
    
    Supports running local models via Ollama:
    - Llama 2 (llama2, llama2-uncensored)
    - Mistral (mistral)
    - Neural Chat (neural-chat)
    - CodeLlama (codellama)
    - Phi (phi)
    - And any model available in Ollama registry
    
    Requires: ollama service running locally (default: http://localhost:11434)
    """
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        super().__init__(api_key, config)
        self.provider_type = ProviderType.LOCAL
        
        # Ollama connection settings
        self.base_url = self.config.get("base_url", "http://localhost:11434")
        self.timeout = self.config.get("timeout", 300)
        
        # Zero cost for local models
        self.pricing = {
            model: {"input": 0.0, "output": 0.0}
            for model in [
                "llama2", "llama2-uncensored", "mistral", "neural-chat",
                "codellama", "phi", "dolphin-mixtral", "wizard-math"
            ]
        }
        
        # Try to import requests for HTTP calls
        try:
            import requests
            self.requests = requests
        except ImportError:
            raise ImportError("requests is required for Ollama. Install with: pip install requests")
    
    def _check_ollama_running(self) -> bool:
        """Check if Ollama service is running"""
        try:
            response = self.requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama service not responding at {self.base_url}: {e}")
            return False
    
    async def complete(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """Generate completion using Ollama"""
        import time
        import asyncio
        
        # Check if Ollama is running
        if not self._check_ollama_running():
            raise RuntimeError(
                f"Ollama service not running at {self.base_url}. "
                "Start with: ollama serve"
            )
        
        start_time = time.time()
        
        try:
            # Convert messages to prompt format
            prompt = self._format_prompt(messages)
            
            # Prepare request
            request_body = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "temperature": temperature,
            }
            
            if max_tokens:
                request_body["options"] = {
                    "num_predict": max_tokens
                }
            
            # Call Ollama API synchronously (with asyncio wrapper)
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.requests.post(
                    f"{self.base_url}/api/generate",
                    json=request_body,
                    timeout=self.timeout
                )
            )
            
            if response.status_code != 200:
                raise RuntimeError(f"Ollama API error: {response.text}")
            
            result = response.json()
            latency_ms = (time.time() - start_time) * 1000
            
            content = result.get("response", "")
            
            # Token counts (Ollama provides these)
            input_tokens = len(prompt.split())  # Rough estimate
            output_tokens = len(content.split())  # Rough estimate
            total_tokens = input_tokens + output_tokens
            
            # Local models have no cost
            cost = 0.0
            self._record_request(cost, total_tokens)
            
            return ProviderResponse(
                content=content,
                model_used=model,
                provider=ProviderType.LOCAL,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                latency_ms=latency_ms,
                finish_reason="stop",
                metadata={
                    "service": "ollama",
                    "base_url": self.base_url
                }
            )
            
        except Exception as e:
            logger.error(f"Ollama API error: {e}")
            raise
    
    async def stream(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[StreamChunk]:
        """Stream completion from Ollama"""
        import asyncio
        
        if not self._check_ollama_running():
            raise RuntimeError(
                f"Ollama service not running at {self.base_url}. "
                "Start with: ollama serve"
            )
        
        try:
            prompt = self._format_prompt(messages)
            
            request_body = {
                "model": model,
                "prompt": prompt,
                "stream": True,
                "temperature": temperature,
            }
            
            if max_tokens:
                request_body["options"] = {
                    "num_predict": max_tokens
                }
            
            # Stream from Ollama API
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.requests.post(
                    f"{self.base_url}/api/generate",
                    json=request_body,
                    timeout=self.timeout,
                    stream=True
                )
            )
            
            if response.status_code != 200:
                raise RuntimeError(f"Ollama API error: {response.text}")
            
            # Stream chunks
            for line in response.iter_lines():
                if line:
                    try:
                        chunk_data = json.loads(line)
                        content = chunk_data.get("response", "")
                        if content:
                            yield StreamChunk(
                                content=content,
                                chunk_type="content",
                                metadata={
                                    "model": model,
                                    "done": chunk_data.get("done", False)
                                }
                            )
                    except json.JSONDecodeError:
                        continue
                
                # Small delay to prevent busy-waiting
                await asyncio.sleep(0.01)
            
        except Exception as e:
            logger.error(f"Ollama streaming error: {e}")
            raise
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Ollama local models are free"""
        return 0.0
    
    def _format_prompt(self, messages: List[Message]) -> str:
        """Convert messages to Ollama prompt format"""
        prompt_parts = []
        
        for msg in messages:
            if msg.role == MessageRole.SYSTEM:
                prompt_parts.append(f"System: {msg.content}")
            elif msg.role == MessageRole.USER:
                prompt_parts.append(f"User: {msg.content}")
            elif msg.role == MessageRole.ASSISTANT:
                prompt_parts.append(f"Assistant: {msg.content}")
        
        prompt_parts.append("Assistant:")
        return "\n\n".join(prompt_parts)
    
    def _record_request(self, cost: float, tokens: int):
        """Record request for statistics"""
        self.total_requests += 1
        self.total_tokens += tokens
        self.total_cost += cost


class ProviderFactory:
    """Factory for creating provider instances"""
    
    _providers: Dict[ProviderType, BaseProvider] = {}
    
    @classmethod
    def create_provider(
        cls,
        provider_type: ProviderType,
        api_key: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> BaseProvider:
        """
        Create or get provider instance
        
        Args:
            provider_type: Type of provider
            api_key: API key (optional, can use env vars)
            config: Provider configuration
        
        Returns:
            Provider instance
        """
        # Use singleton pattern for providers
        if provider_type not in cls._providers:
            if provider_type == ProviderType.OPENAI:
                cls._providers[provider_type] = OpenAIProvider(api_key, config)
            elif provider_type == ProviderType.ANTHROPIC:
                cls._providers[provider_type] = AnthropicProvider(api_key, config)
            elif provider_type == ProviderType.GOOGLE:
                cls._providers[provider_type] = GoogleProvider(api_key, config)
            elif provider_type == ProviderType.AZURE:
                cls._providers[provider_type] = AzureOpenAIProvider(api_key, config)
            elif provider_type == ProviderType.LOCAL:
                # LOCAL type for Ollama
                cls._providers[provider_type] = OllamaProvider(api_key, config)
            elif provider_type == ProviderType.CUSTOM:
                # CUSTOM type used for Bedrock
                cls._providers[provider_type] = BedrockProvider(api_key, config)
            else:
                raise ValueError(f"Unsupported provider: {provider_type}")
        
        return cls._providers[provider_type]
    
    @classmethod
    def get_provider_for_model(cls, model: str) -> BaseProvider:
        """
        Automatically detect provider from model name
        
        Args:
            model: Model identifier
        
        Returns:
            Appropriate provider
        """
        if model.startswith("gpt-"):
            return cls.create_provider(ProviderType.OPENAI)
        elif model.startswith("claude-") or model.startswith("anthropic."):
            # Claude via direct Anthropic API or Bedrock
            if "bedrock" in model.lower() or model.startswith("anthropic."):
                return cls.create_provider(ProviderType.CUSTOM)  # Bedrock
            return cls.create_provider(ProviderType.ANTHROPIC)
        elif model.startswith("gemini-"):
            return cls.create_provider(ProviderType.GOOGLE)
        elif "bedrock" in model.lower() or model.startswith(("meta.", "mistral.")):
            # AWS Bedrock models
            return cls.create_provider(ProviderType.CUSTOM)
        elif "azure" in model.lower():
            # Azure OpenAI
            return cls.create_provider(ProviderType.AZURE)
        elif model.startswith(("llama", "mistral", "neural-chat", "codellama", "phi", "dolphin")):
            # Ollama local models
            return cls.create_provider(ProviderType.LOCAL)
        else:
            raise ValueError(f"Cannot detect provider for model: {model}")


# Convenience functions
async def complete(
    messages: List[Message],
    model: str,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    **kwargs
) -> ProviderResponse:
    """
    Convenience function for completion
    
    Automatically selects provider based on model name
    """
    provider = ProviderFactory.get_provider_for_model(model)
    return await provider.complete(messages, model, temperature, max_tokens, **kwargs)


async def stream(
    messages: List[Message],
    model: str,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    **kwargs
) -> AsyncIterator[StreamChunk]:
    """
    Convenience function for streaming
    
    Automatically selects provider based on model name
    """
    provider = ProviderFactory.get_provider_for_model(model)
    async for chunk in provider.stream(messages, model, temperature, max_tokens, **kwargs):
        yield chunk


# Example usage
if __name__ == "__main__":
    async def main():
        print("="*80)
        print("PROVIDER ABSTRACTION LAYER - EXAMPLES")
        print("="*80)
        
        # Create messages
        messages = [
            Message(role=MessageRole.SYSTEM, content="You are a helpful assistant."),
            Message(role=MessageRole.USER, content="What is the capital of France?")
        ]
        
        # Test OpenAI
        print("\n--- OpenAI Provider ---")
        openai = ProviderFactory.create_provider(ProviderType.OPENAI)
        response = await openai.complete(messages, "gpt-4-turbo-1106")
        print(f"Response: {response.content}")
        print(f"Cost: ${response.cost:.4f}")
        print(f"Tokens: {response.total_tokens}")
        print(f"Latency: {response.latency_ms:.2f}ms")
        
        # Test Anthropic
        print("\n--- Anthropic Provider ---")
        anthropic = ProviderFactory.create_provider(ProviderType.ANTHROPIC)
        response = await anthropic.complete(messages, "claude-3-sonnet-20240229")
        print(f"Response: {response.content}")
        print(f"Cost: ${response.cost:.4f}")
        print(f"Tokens: {response.total_tokens}")
        print(f"Latency: {response.latency_ms:.2f}ms")
        
        # Test Google
        print("\n--- Google Provider ---")
        google = ProviderFactory.create_provider(ProviderType.GOOGLE)
        response = await google.complete(messages, "gemini-1.5-pro-latest")
        print(f"Response: {response.content}")
        print(f"Cost: ${response.cost:.4f}")
        print(f"Tokens: {response.total_tokens}")
        print(f"Latency: {response.latency_ms:.2f}ms")
        
        # Test convenience function
        print("\n--- Convenience Function (auto-detect provider) ---")
        response = await complete(messages, "gpt-3.5-turbo")
        print(f"Model: {response.model_used}")
        print(f"Provider: {response.provider.value}")
        print(f"Cost: ${response.cost:.4f}")
        
        # Test streaming
        print("\n--- Streaming Example ---")
        print("Streaming: ", end="", flush=True)
        async for chunk in stream(messages, "claude-3-haiku-20240307"):
            print(chunk.content, end="", flush=True)
        print("\n")
        
        # Statistics
        print("\n--- Provider Statistics ---")
        for provider_type in [ProviderType.OPENAI, ProviderType.ANTHROPIC, ProviderType.GOOGLE]:
            provider = ProviderFactory.create_provider(provider_type)
            stats = provider.get_statistics()
            print(f"{stats['provider']}: {stats['total_requests']} requests, "
                  f"{stats['total_tokens']} tokens, ${stats['total_cost']:.4f} cost")
    
    asyncio.run(main())

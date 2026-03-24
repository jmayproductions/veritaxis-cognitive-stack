"""Unified LLM client with provider abstraction and retry logic."""

import asyncio
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional

from anthropic import Anthropic, AsyncAnthropic
from openai import OpenAI, AsyncOpenAI


class LLMProvider(Enum):
    """Supported LLM providers."""

    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    LOCAL = "local"  # For local models via Ollama, etc.


@dataclass
class LLMMessage:
    """LLM message."""

    role: str  # 'system', 'user', 'assistant'
    content: str


@dataclass
class LLMResponse:
    """LLM response."""

    content: str
    provider: LLMProvider
    model: str
    tokens_used: int
    finish_reason: str
    metadata: Dict[str, Any]


class UnifiedLLMClient:
    """
    Unified client for multiple LLM providers.

    Features:
    - Provider abstraction (Anthropic, OpenAI, local)
    - Automatic retry with exponential backoff
    - Fallback to alternate providers
    - Token counting and cost tracking
    - Streaming support
    """

    def __init__(
        self,
        primary_provider: LLMProvider = LLMProvider.ANTHROPIC,
        fallback_provider: Optional[LLMProvider] = None,
        anthropic_api_key: Optional[str] = None,
        openai_api_key: Optional[str] = None,
        default_model: Optional[str] = None,
        max_retries: int = 3,
    ) -> None:
        """
        Initialize LLM client.

        Args:
            primary_provider: Primary LLM provider
            fallback_provider: Fallback provider if primary fails
            anthropic_api_key: Anthropic API key
            openai_api_key: OpenAI API key
            default_model: Default model name
            max_retries: Maximum retry attempts
        """
        self.primary_provider = primary_provider
        self.fallback_provider = fallback_provider
        self.max_retries = max_retries

        # Initialize clients
        self.anthropic_client: Optional[AsyncAnthropic] = None
        self.openai_client: Optional[AsyncOpenAI] = None

        if anthropic_api_key:
            self.anthropic_client = AsyncAnthropic(api_key=anthropic_api_key)

        if openai_api_key:
            self.openai_client = AsyncOpenAI(api_key=openai_api_key)

        # Default models
        self.default_models = {
            LLMProvider.ANTHROPIC: default_model or "claude-sonnet-4-20250514",
            LLMProvider.OPENAI: default_model or "gpt-4-turbo-preview",
        }

    async def complete(
        self,
        messages: List[LLMMessage],
        model: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 8000,
        system: Optional[str] = None,
    ) -> LLMResponse:
        """
        Get completion from LLM.

        Args:
            messages: List of messages
            model: Model name (uses default if None)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            system: System prompt

        Returns:
            LLM response
        """
        provider = self.primary_provider
        attempt = 0

        while attempt < self.max_retries:
            try:
                if provider == LLMProvider.ANTHROPIC:
                    return await self._complete_anthropic(
                        messages, model, temperature, max_tokens, system
                    )
                elif provider == LLMProvider.OPENAI:
                    return await self._complete_openai(
                        messages, model, temperature, max_tokens, system
                    )
                else:
                    raise ValueError(f"Unsupported provider: {provider}")

            except Exception as e:
                attempt += 1

                # Try fallback provider
                if attempt < self.max_retries and self.fallback_provider:
                    provider = self.fallback_provider
                    continue

                # Exponential backoff
                if attempt < self.max_retries:
                    await asyncio.sleep(2**attempt)
                    continue

                raise RuntimeError(f"LLM completion failed after {self.max_retries} attempts: {e}")

        raise RuntimeError("Unreachable code reached")

    async def _complete_anthropic(
        self,
        messages: List[LLMMessage],
        model: Optional[str],
        temperature: float,
        max_tokens: int,
        system: Optional[str],
    ) -> LLMResponse:
        """Complete using Anthropic API."""
        if not self.anthropic_client:
            raise RuntimeError("Anthropic client not initialized")

        model = model or self.default_models[LLMProvider.ANTHROPIC]

        # Convert messages to Anthropic format
        anthropic_messages = [{"role": m.role, "content": m.content} for m in messages if m.role != "system"]

        # Extract system messages
        system_content = system or "\n".join(m.content for m in messages if m.role == "system")

        response = await self.anthropic_client.messages.create(
            model=model,
            messages=anthropic_messages,
            system=system_content if system_content else None,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return LLMResponse(
            content=response.content[0].text,
            provider=LLMProvider.ANTHROPIC,
            model=model,
            tokens_used=response.usage.input_tokens + response.usage.output_tokens,
            finish_reason=response.stop_reason or "complete",
            metadata={"usage": response.usage.model_dump()},
        )

    async def _complete_openai(
        self,
        messages: List[LLMMessage],
        model: Optional[str],
        temperature: float,
        max_tokens: int,
        system: Optional[str],
    ) -> LLMResponse:
        """Complete using OpenAI API."""
        if not self.openai_client:
            raise RuntimeError("OpenAI client not initialized")

        model = model or self.default_models[LLMProvider.OPENAI]

        # Convert messages to OpenAI format
        openai_messages = []

        # Add system message if provided
        if system:
            openai_messages.append({"role": "system", "content": system})

        # Add system messages from message list
        for m in messages:
            if m.role == "system" and not system:  # Don't duplicate if system param provided
                openai_messages.append({"role": "system", "content": m.content})
            elif m.role != "system":
                openai_messages.append({"role": m.role, "content": m.content})

        response = await self.openai_client.chat.completions.create(
            model=model,
            messages=openai_messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        choice = response.choices[0]

        return LLMResponse(
            content=choice.message.content or "",
            provider=LLMProvider.OPENAI,
            model=model,
            tokens_used=response.usage.total_tokens if response.usage else 0,
            finish_reason=choice.finish_reason or "complete",
            metadata={"usage": response.usage.model_dump() if response.usage else {}},
        )

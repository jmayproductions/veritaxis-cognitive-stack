"""
OpenAI API Runtime
===================

Inference via OpenAI API (or compatible endpoints like Azure, Together, Groq).
"""

import json
import os
from typing import Any, Dict, Generator, List, Optional, Union
import time

from .base import BaseRuntime, RuntimeConfig, GenerateResult, DeviceType


class OpenAIRuntime(BaseRuntime):
    """
    OpenAI API inference backend.
    
    Supports:
    - OpenAI (GPT-4, GPT-3.5, etc.)
    - Azure OpenAI
    - OpenAI-compatible APIs (Together, Groq, Fireworks, etc.)
    - Structured output via JSON mode / function calling
    - Streaming
    
    Usage:
        # OpenAI
        runtime = OpenAIRuntime(model_id="gpt-4o")
        result = runtime.generate("Explain LLMs")
        
        # Azure OpenAI
        runtime = OpenAIRuntime(
            model_id="gpt-4",
            base_url="https://your-resource.openai.azure.com",
            api_key="your-key",
            api_version="2024-02-15-preview"
        )
        
        # Compatible API (e.g., Together)
        runtime = OpenAIRuntime(
            model_id="meta-llama/Llama-3-70b-chat-hf",
            base_url="https://api.together.xyz/v1",
            api_key="your-key"
        )
    """
    
    def __init__(
        self,
        model_id: str = "gpt-4o-mini",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        api_version: Optional[str] = None,  # For Azure
        **kwargs
    ):
        config = RuntimeConfig(
            model_id=model_id,
            base_url=base_url or "https://api.openai.com/v1",
            api_key=api_key or os.environ.get("OPENAI_API_KEY"),
            device=DeviceType.CPU,  # API-based
            **kwargs
        )
        super().__init__(config)
        
        self.api_version = api_version
        self._client = None
    
    def _ensure_client(self):
        """Lazy initialize OpenAI client."""
        if self._client is not None:
            return
        
        try:
            from openai import OpenAI, AzureOpenAI
        except ImportError:
            raise ImportError("openai package required: pip install openai")
        
        if self.api_version:  # Azure
            self._client = AzureOpenAI(
                azure_endpoint=self.config.base_url,
                api_key=self.config.api_key,
                api_version=self.api_version
            )
        else:
            self._client = OpenAI(
                base_url=self.config.base_url,
                api_key=self.config.api_key
            )
    
    def generate(
        self,
        prompt: str,
        *,
        schema: Optional[Dict[str, Any]] = None,
        stream: bool = False,
        max_tokens: int = 512,
        temperature: float = 0.7,
        stop: Optional[List[str]] = None,
        system: Optional[str] = None,
        **kwargs
    ) -> Union[GenerateResult, Generator[str, None, GenerateResult]]:
        """Generate completion via OpenAI API."""
        
        if stream:
            return self.generate_stream(
                prompt, max_tokens=max_tokens, temperature=temperature,
                stop=stop, system=system, **kwargs
            )
        
        self._ensure_client()
        
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        # Build request
        request_kwargs = {
            "model": self.config.model_id,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        
        if stop:
            request_kwargs["stop"] = stop
        
        # Structured output via response_format
        if schema:
            request_kwargs["response_format"] = {"type": "json_object"}
            # Inject schema hint into prompt
            messages[-1]["content"] = f"{prompt}\n\nRespond with JSON matching: {json.dumps(schema)}"
        
        start_time = time.perf_counter()
        
        try:
            response = self._client.chat.completions.create(**request_kwargs)
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            text = response.choices[0].message.content or ""
            finish_reason = response.choices[0].finish_reason
            
            parsed = None
            if schema:
                try:
                    parsed = json.loads(text)
                except json.JSONDecodeError:
                    pass
            
            return GenerateResult(
                text=text,
                model=self.config.model_id,
                tokens_used=response.usage.total_tokens if response.usage else 0,
                latency_ms=latency_ms,
                finish_reason=finish_reason,
                parsed=parsed,
                metadata={
                    "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                    "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                    "id": response.id,
                }
            )
            
        except Exception as e:
            return GenerateResult(
                text=f"Error: {e}",
                model=self.config.model_id,
                tokens_used=0,
                latency_ms=0,
                finish_reason="error",
                metadata={"error": str(e)}
            )
    
    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int = 512,
        temperature: float = 0.7,
        stop: Optional[List[str]] = None,
        system: Optional[str] = None,
        **kwargs
    ) -> Generator[str, None, GenerateResult]:
        """Stream tokens from OpenAI API."""
        
        self._ensure_client()
        
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        start_time = time.perf_counter()
        full_text = ""
        
        try:
            stream = self._client.chat.completions.create(
                model=self.config.model_id,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                stop=stop,
                stream=True,
            )
            
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    token = chunk.choices[0].delta.content
                    full_text += token
                    yield token
            
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            return GenerateResult(
                text=full_text,
                model=self.config.model_id,
                tokens_used=len(full_text.split()),  # Approximate
                latency_ms=latency_ms,
                finish_reason="stop",
            )
            
        except Exception as e:
            return GenerateResult(
                text=full_text,
                model=self.config.model_id,
                tokens_used=0,
                latency_ms=0,
                finish_reason="error",
                metadata={"error": str(e)}
            )
    
    def embed(self, text: Union[str, List[str]]) -> List[List[float]]:
        """Generate embeddings via OpenAI API."""
        self._ensure_client()
        
        texts = [text] if isinstance(text, str) else text
        
        response = self._client.embeddings.create(
            model="text-embedding-3-small",  # Default embedding model
            input=texts
        )
        
        return [item.embedding for item in response.data]
    
    def health_check(self) -> bool:
        """Check if API is accessible."""
        try:
            self._ensure_client()
            # Simple models list call
            self._client.models.list()
            return True
        except Exception:
            return False

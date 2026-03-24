"""
vLLM Server Runtime
====================

High-throughput inference via vLLM server.
Best for: Production workloads, high concurrency, batching.
"""

import json
import requests
from typing import Any, Dict, Generator, List, Optional, Union
import time

from .base import BaseRuntime, RuntimeConfig, GenerateResult, DeviceType


class VLLMRuntime(BaseRuntime):
    """
    vLLM server inference backend.
    
    vLLM provides:
    - PagedAttention for efficient memory
    - Continuous batching
    - High throughput (10x+ vs naive)
    - Tensor parallelism for multi-GPU
    
    Usage:
        # Start vLLM server first:
        # python -m vllm.entrypoints.openai.api_server --model meta-llama/Llama-3-8B-Instruct
        
        runtime = VLLMRuntime(
            model_id="meta-llama/Llama-3-8B-Instruct",
            base_url="http://localhost:8000"
        )
        result = runtime.generate("Explain PagedAttention")
    """
    
    def __init__(
        self,
        model_id: str = "meta-llama/Llama-3-8B-Instruct",
        base_url: str = "http://localhost:8000",
        **kwargs
    ):
        config = RuntimeConfig(
            model_id=model_id,
            base_url=base_url,
            device=DeviceType.CUDA,  # vLLM requires GPU
            **kwargs
        )
        super().__init__(config)
        self.base_url = base_url
    
    def generate(
        self,
        prompt: str,
        *,
        schema: Optional[Dict[str, Any]] = None,
        stream: bool = False,
        max_tokens: int = 512,
        temperature: float = 0.7,
        stop: Optional[List[str]] = None,
        **kwargs
    ) -> Union[GenerateResult, Generator[str, None, GenerateResult]]:
        """Generate completion via vLLM OpenAI-compatible API."""
        
        if stream:
            return self.generate_stream(
                prompt, max_tokens=max_tokens, temperature=temperature,
                stop=stop, **kwargs
            )
        
        # vLLM exposes OpenAI-compatible API
        payload = {
            "model": self.config.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }
        
        if stop:
            payload["stop"] = stop
        
        if schema:
            # vLLM supports guided decoding
            payload["guided_json"] = schema
        
        start_time = time.perf_counter()
        
        try:
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
                timeout=self.config.timeout_seconds
            )
            response.raise_for_status()
            data = response.json()
            
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            text = data["choices"][0]["message"]["content"]
            finish_reason = data["choices"][0].get("finish_reason", "stop")
            
            parsed = None
            if schema:
                try:
                    parsed = json.loads(text)
                except json.JSONDecodeError:
                    pass
            
            usage = data.get("usage", {})
            
            return GenerateResult(
                text=text,
                model=self.config.model_id,
                tokens_used=usage.get("total_tokens", 0),
                latency_ms=latency_ms,
                finish_reason=finish_reason,
                parsed=parsed,
                metadata={
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                }
            )
            
        except requests.RequestException as e:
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
        **kwargs
    ) -> Generator[str, None, GenerateResult]:
        """Stream tokens from vLLM."""
        
        payload = {
            "model": self.config.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": True,
        }
        
        if stop:
            payload["stop"] = stop
        
        start_time = time.perf_counter()
        full_text = ""
        
        try:
            with requests.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
                stream=True,
                timeout=self.config.timeout_seconds
            ) as response:
                response.raise_for_status()
                
                for line in response.iter_lines():
                    if line:
                        line = line.decode("utf-8")
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                break
                            
                            try:
                                data = json.loads(data_str)
                                delta = data["choices"][0].get("delta", {})
                                token = delta.get("content", "")
                                if token:
                                    full_text += token
                                    yield token
                            except json.JSONDecodeError:
                                continue
            
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            return GenerateResult(
                text=full_text,
                model=self.config.model_id,
                tokens_used=len(full_text.split()),
                latency_ms=latency_ms,
                finish_reason="stop",
            )
            
        except requests.RequestException as e:
            return GenerateResult(
                text=full_text,
                model=self.config.model_id,
                tokens_used=0,
                latency_ms=0,
                finish_reason="error",
                metadata={"error": str(e)}
            )
    
    def health_check(self) -> bool:
        """Check if vLLM server is running."""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            # Try models endpoint as fallback
            try:
                response = requests.get(f"{self.base_url}/v1/models", timeout=5)
                return response.status_code == 200
            except requests.RequestException:
                return False
    
    def get_server_stats(self) -> Dict[str, Any]:
        """Get vLLM server statistics."""
        try:
            response = requests.get(f"{self.base_url}/stats", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            return {}

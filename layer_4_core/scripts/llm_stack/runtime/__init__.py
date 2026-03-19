"""
MaySkull LLM Runtime Layer
===========================

Unified inference abstraction for multiple backends:
- local_ollama: Local Ollama server
- hf_transformers: HuggingFace Transformers (GPU/CPU)
- openai_api: OpenAI/Azure OpenAI
- vllm_server: vLLM high-throughput server

All runtimes expose the same interface:
    generate(prompt, schema=None, stream=False, max_tokens=512, **kwargs)
"""

from .base import BaseRuntime, RuntimeConfig, GenerateResult
from .local_ollama import OllamaRuntime
from .hf_transformers import TransformersRuntime
from .openai_api import OpenAIRuntime
from .vllm_server import VLLMRuntime
from .router import RuntimeRouter

__all__ = [
    "BaseRuntime",
    "RuntimeConfig", 
    "GenerateResult",
    "OllamaRuntime",
    "TransformersRuntime",
    "OpenAIRuntime",
    "VLLMRuntime",
    "RuntimeRouter",
]

# Quick access
def get_runtime(backend: str = "ollama", **kwargs) -> BaseRuntime:
    """Factory for runtime backends."""
    runtimes = {
        "ollama": OllamaRuntime,
        "transformers": TransformersRuntime,
        "openai": OpenAIRuntime,
        "vllm": VLLMRuntime,
    }
    if backend not in runtimes:
        raise ValueError(f"Unknown backend: {backend}. Available: {list(runtimes.keys())}")
    return runtimes[backend](**kwargs)

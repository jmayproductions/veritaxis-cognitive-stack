"""
Base Runtime Interface
=======================

All inference backends must implement this contract.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Generator, List, Optional, Union
from enum import Enum
import time


class DeviceType(Enum):
    CPU = "cpu"
    CUDA = "cuda"
    MPS = "mps"  # Apple Silicon
    AUTO = "auto"


class QuantizationType(Enum):
    NONE = "none"
    INT8 = "int8"
    INT4 = "int4"
    FP16 = "fp16"
    BF16 = "bf16"


@dataclass
class RuntimeConfig:
    """Configuration for a runtime backend."""
    model_id: str
    device: DeviceType = DeviceType.AUTO
    quantization: QuantizationType = QuantizationType.NONE
    max_memory_gb: float = 8.0
    timeout_seconds: float = 120.0
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GenerateResult:
    """Unified result from any runtime."""
    text: str
    model: str
    tokens_used: int
    latency_ms: float
    finish_reason: str  # "stop", "length", "error"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # For structured output
    parsed: Optional[Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "text": self.text,
            "model": self.model,
            "tokens_used": self.tokens_used,
            "latency_ms": self.latency_ms,
            "finish_reason": self.finish_reason,
            "parsed": self.parsed,
            "metadata": self.metadata,
        }


class BaseRuntime(ABC):
    """
    Abstract base for all inference runtimes.
    
    Every backend must implement:
    - generate(): Single completion
    - generate_stream(): Streaming completion (generator)
    - embed(): Text embeddings (optional)
    - health_check(): Verify backend is available
    """
    
    def __init__(self, config: Optional[RuntimeConfig] = None):
        self.config = config or RuntimeConfig(model_id="default")
        self._initialized = False
    
    @abstractmethod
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
        """
        Generate completion from prompt.
        
        Args:
            prompt: Input text
            schema: JSON schema for structured output (if supported)
            stream: If True, yields tokens incrementally
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0=deterministic, 1=creative)
            stop: Stop sequences
            **kwargs: Backend-specific options
            
        Returns:
            GenerateResult or Generator yielding tokens then final result
        """
        pass
    
    @abstractmethod
    def generate_stream(
        self,
        prompt: str,
        **kwargs
    ) -> Generator[str, None, GenerateResult]:
        """
        Streaming generation - yields tokens as they arrive.
        
        Final yield is the complete GenerateResult.
        """
        pass
    
    def embed(self, text: Union[str, List[str]]) -> List[List[float]]:
        """
        Generate embeddings. Override if backend supports it.
        """
        raise NotImplementedError(f"{self.__class__.__name__} does not support embeddings")
    
    @abstractmethod
    def health_check(self) -> bool:
        """Check if backend is available and responsive."""
        pass
    
    def get_model_info(self) -> Dict[str, Any]:
        """Return info about the current model."""
        return {
            "model_id": self.config.model_id,
            "backend": self.__class__.__name__,
            "device": self.config.device.value,
            "quantization": self.config.quantization.value,
        }
    
    def _time_operation(self, func, *args, **kwargs):
        """Helper to time operations."""
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        return result, elapsed_ms

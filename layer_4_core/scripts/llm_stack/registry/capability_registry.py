"""
Model Capability Registry
==========================

Formal registry of model constraints, capabilities, and routing metadata.

The planner uses this to reason:
- "This task needs vision → LLaVA"
- "This needs JSON schema → GPT-4o or structured local"
- "This can be cheap → local 7B"
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set
from enum import Enum
import json
from pathlib import Path


class ModelCapability(Enum):
    """Capabilities a model may have."""
    TEXT = "text"
    VISION = "vision"
    AUDIO = "audio"
    CODE = "code"
    TOOLS = "tools"  # Function calling
    STRUCTURED = "structured"  # JSON mode
    STREAMING = "streaming"
    EMBEDDINGS = "embeddings"
    LONG_CONTEXT = "long_context"  # 32k+
    MULTILINGUAL = "multilingual"


class LatencyTier(Enum):
    """Expected latency tier."""
    ULTRA_LOW = "ultra_low"  # <100ms
    LOW = "low"  # 100-500ms
    MEDIUM = "medium"  # 500ms-2s
    HIGH = "high"  # 2s+


class CostTier(Enum):
    """Cost tier."""
    FREE = "free"  # Local models
    LOW = "low"  # <$0.001/1k tokens
    MEDIUM = "medium"  # $0.001-0.01/1k
    HIGH = "high"  # $0.01-0.1/1k
    PREMIUM = "premium"  # $0.1+/1k


@dataclass
class ModelSpec:
    """
    Complete specification of a model's capabilities and constraints.
    """
    model_id: str
    
    # Basic info
    display_name: str = ""
    provider: str = ""  # ollama, openai, anthropic, local, etc.
    runtime: str = ""  # Which runtime to use
    
    # Context and limits
    context_length: int = 4096
    max_output_tokens: int = 4096
    
    # Capabilities
    capabilities: Set[ModelCapability] = field(default_factory=set)
    
    # Performance
    latency_tier: LatencyTier = LatencyTier.MEDIUM
    throughput_tokens_per_sec: Optional[float] = None
    
    # Cost
    cost_tier: CostTier = CostTier.FREE
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0
    
    # Quantization/precision
    quantization: Optional[str] = None  # None, "int8", "int4", "fp16"
    precision: str = "fp32"
    
    # Requirements
    min_gpu_memory_gb: Optional[float] = None
    min_ram_gb: Optional[float] = None
    requires_gpu: bool = False
    
    # Quality metrics
    quality_score: float = 0.8  # 0-1 scale
    benchmark_scores: Dict[str, float] = field(default_factory=dict)
    
    # Metadata
    tags: List[str] = field(default_factory=list)
    notes: str = ""
    
    def __post_init__(self):
        if not self.display_name:
            self.display_name = self.model_id
    
    def has_capability(self, cap: ModelCapability) -> bool:
        return cap in self.capabilities
    
    def supports_vision(self) -> bool:
        return ModelCapability.VISION in self.capabilities
    
    def supports_tools(self) -> bool:
        return ModelCapability.TOOLS in self.capabilities
    
    def supports_structured(self) -> bool:
        return ModelCapability.STRUCTURED in self.capabilities
    
    def is_local(self) -> bool:
        return self.cost_tier == CostTier.FREE
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_id": self.model_id,
            "display_name": self.display_name,
            "provider": self.provider,
            "runtime": self.runtime,
            "context_length": self.context_length,
            "max_output_tokens": self.max_output_tokens,
            "capabilities": [c.value for c in self.capabilities],
            "latency_tier": self.latency_tier.value,
            "cost_tier": self.cost_tier.value,
            "cost_per_1k_input": self.cost_per_1k_input,
            "cost_per_1k_output": self.cost_per_1k_output,
            "quantization": self.quantization,
            "requires_gpu": self.requires_gpu,
            "quality_score": self.quality_score,
            "tags": self.tags,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ModelSpec":
        caps = {ModelCapability(c) for c in data.get("capabilities", [])}
        return cls(
            model_id=data["model_id"],
            display_name=data.get("display_name", ""),
            provider=data.get("provider", ""),
            runtime=data.get("runtime", ""),
            context_length=data.get("context_length", 4096),
            max_output_tokens=data.get("max_output_tokens", 4096),
            capabilities=caps,
            latency_tier=LatencyTier(data.get("latency_tier", "medium")),
            cost_tier=CostTier(data.get("cost_tier", "free")),
            cost_per_1k_input=data.get("cost_per_1k_input", 0.0),
            cost_per_1k_output=data.get("cost_per_1k_output", 0.0),
            quantization=data.get("quantization"),
            requires_gpu=data.get("requires_gpu", False),
            quality_score=data.get("quality_score", 0.8),
            tags=data.get("tags", []),
            notes=data.get("notes", ""),
        )


class CapabilityRegistry:
    """
    Central registry for model capabilities.
    
    Usage:
        registry = CapabilityRegistry()
        registry.load_defaults()
        
        # Find models by capability
        vision_models = registry.find(capabilities=[ModelCapability.VISION])
        
        # Find best model for task
        model = registry.select(
            require_vision=True,
            prefer_local=True,
            max_cost_tier=CostTier.LOW
        )
    """
    
    def __init__(self):
        self.models: Dict[str, ModelSpec] = {}
    
    def register(self, spec: ModelSpec):
        """Register a model specification."""
        self.models[spec.model_id] = spec
    
    def get(self, model_id: str) -> Optional[ModelSpec]:
        """Get model specification by ID."""
        return self.models.get(model_id)
    
    def find(
        self,
        capabilities: Optional[List[ModelCapability]] = None,
        provider: Optional[str] = None,
        max_cost_tier: Optional[CostTier] = None,
        max_latency_tier: Optional[LatencyTier] = None,
        min_context: Optional[int] = None,
        requires_local: bool = False,
        tags: Optional[List[str]] = None,
    ) -> List[ModelSpec]:
        """Find models matching criteria."""
        results = []
        
        cost_order = list(CostTier)
        latency_order = list(LatencyTier)
        
        for spec in self.models.values():
            # Check capabilities
            if capabilities:
                if not all(spec.has_capability(c) for c in capabilities):
                    continue
            
            # Check provider
            if provider and spec.provider != provider:
                continue
            
            # Check cost
            if max_cost_tier:
                if cost_order.index(spec.cost_tier) > cost_order.index(max_cost_tier):
                    continue
            
            # Check latency
            if max_latency_tier:
                if latency_order.index(spec.latency_tier) > latency_order.index(max_latency_tier):
                    continue
            
            # Check context
            if min_context and spec.context_length < min_context:
                continue
            
            # Check local requirement
            if requires_local and not spec.is_local():
                continue
            
            # Check tags
            if tags:
                if not any(t in spec.tags for t in tags):
                    continue
            
            results.append(spec)
        
        return results
    
    def select(
        self,
        require_vision: bool = False,
        require_tools: bool = False,
        require_structured: bool = False,
        prefer_local: bool = True,
        max_cost_tier: Optional[CostTier] = None,
        max_latency_tier: Optional[LatencyTier] = None,
        min_context: Optional[int] = None,
        min_quality: float = 0.0,
    ) -> Optional[ModelSpec]:
        """Select the best model for requirements."""
        
        # Build capability requirements
        caps = []
        if require_vision:
            caps.append(ModelCapability.VISION)
        if require_tools:
            caps.append(ModelCapability.TOOLS)
        if require_structured:
            caps.append(ModelCapability.STRUCTURED)
        
        candidates = self.find(
            capabilities=caps if caps else None,
            max_cost_tier=max_cost_tier,
            max_latency_tier=max_latency_tier,
            min_context=min_context,
            requires_local=prefer_local,
        )
        
        # Filter by quality
        candidates = [c for c in candidates if c.quality_score >= min_quality]
        
        if not candidates:
            # Fall back to non-local if needed
            if prefer_local:
                candidates = self.find(
                    capabilities=caps if caps else None,
                    max_cost_tier=max_cost_tier,
                    max_latency_tier=max_latency_tier,
                    min_context=min_context,
                )
                candidates = [c for c in candidates if c.quality_score >= min_quality]
        
        if not candidates:
            return None
        
        # Sort by preference:
        # 1. Local first (if prefer_local)
        # 2. Higher quality
        # 3. Lower cost
        # 4. Lower latency
        cost_order = list(CostTier)
        latency_order = list(LatencyTier)
        
        def score(spec: ModelSpec) -> tuple:
            return (
                0 if prefer_local and spec.is_local() else 1,
                -spec.quality_score,
                cost_order.index(spec.cost_tier),
                latency_order.index(spec.latency_tier),
            )
        
        candidates.sort(key=score)
        return candidates[0]
    
    def load_from_file(self, path: Path):
        """Load registry from JSON file."""
        with open(path) as f:
            data = json.load(f)
        
        for model_data in data.get("models", []):
            spec = ModelSpec.from_dict(model_data)
            self.register(spec)
    
    def save_to_file(self, path: Path):
        """Save registry to JSON file."""
        data = {
            "models": [spec.to_dict() for spec in self.models.values()]
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
    
    def load_defaults(self):
        """Load default model specifications."""
        defaults = [
            # Local Ollama models
            ModelSpec(
                model_id="llama3:8b",
                display_name="LLaMA 3 8B",
                provider="ollama",
                runtime="ollama",
                context_length=8192,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.CODE,
                    ModelCapability.STREAMING,
                },
                latency_tier=LatencyTier.LOW,
                cost_tier=CostTier.FREE,
                min_ram_gb=8,
                quality_score=0.82,
                tags=["chat", "general", "local"],
            ),
            ModelSpec(
                model_id="llama3:70b-q4",
                display_name="LLaMA 3 70B Q4",
                provider="ollama",
                runtime="ollama",
                context_length=8192,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.CODE,
                    ModelCapability.TOOLS,
                    ModelCapability.STREAMING,
                },
                latency_tier=LatencyTier.MEDIUM,
                cost_tier=CostTier.FREE,
                quantization="int4",
                min_gpu_memory_gb=40,
                requires_gpu=True,
                quality_score=0.90,
                tags=["chat", "reasoning", "local"],
            ),
            ModelSpec(
                model_id="llava:13b",
                display_name="LLaVA 13B",
                provider="ollama",
                runtime="ollama",
                context_length=4096,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.VISION,
                    ModelCapability.STREAMING,
                },
                latency_tier=LatencyTier.MEDIUM,
                cost_tier=CostTier.FREE,
                min_gpu_memory_gb=16,
                requires_gpu=True,
                quality_score=0.78,
                tags=["vision", "multimodal", "local"],
            ),
            ModelSpec(
                model_id="codellama:7b",
                display_name="CodeLlama 7B",
                provider="ollama",
                runtime="ollama",
                context_length=16384,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.CODE,
                    ModelCapability.STREAMING,
                    ModelCapability.LONG_CONTEXT,
                },
                latency_tier=LatencyTier.LOW,
                cost_tier=CostTier.FREE,
                min_ram_gb=8,
                quality_score=0.80,
                tags=["code", "programming", "local"],
            ),
            ModelSpec(
                model_id="mistral:7b",
                display_name="Mistral 7B",
                provider="ollama",
                runtime="ollama",
                context_length=8192,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.CODE,
                    ModelCapability.STREAMING,
                },
                latency_tier=LatencyTier.LOW,
                cost_tier=CostTier.FREE,
                min_ram_gb=8,
                quality_score=0.81,
                tags=["chat", "general", "local"],
            ),
            ModelSpec(
                model_id="phi3:mini",
                display_name="Phi-3 Mini",
                provider="ollama",
                runtime="ollama",
                context_length=4096,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.STREAMING,
                },
                latency_tier=LatencyTier.ULTRA_LOW,
                cost_tier=CostTier.FREE,
                min_ram_gb=4,
                quality_score=0.72,
                tags=["fast", "small", "local"],
            ),
            
            # OpenAI models
            ModelSpec(
                model_id="gpt-4o",
                display_name="GPT-4o",
                provider="openai",
                runtime="openai",
                context_length=128000,
                max_output_tokens=16384,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.VISION,
                    ModelCapability.AUDIO,
                    ModelCapability.CODE,
                    ModelCapability.TOOLS,
                    ModelCapability.STRUCTURED,
                    ModelCapability.STREAMING,
                    ModelCapability.LONG_CONTEXT,
                    ModelCapability.MULTILINGUAL,
                },
                latency_tier=LatencyTier.LOW,
                cost_tier=CostTier.MEDIUM,
                cost_per_1k_input=0.005,
                cost_per_1k_output=0.015,
                quality_score=0.95,
                tags=["flagship", "multimodal", "reasoning"],
            ),
            ModelSpec(
                model_id="gpt-4o-mini",
                display_name="GPT-4o Mini",
                provider="openai",
                runtime="openai",
                context_length=128000,
                max_output_tokens=16384,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.VISION,
                    ModelCapability.CODE,
                    ModelCapability.TOOLS,
                    ModelCapability.STRUCTURED,
                    ModelCapability.STREAMING,
                    ModelCapability.LONG_CONTEXT,
                },
                latency_tier=LatencyTier.ULTRA_LOW,
                cost_tier=CostTier.LOW,
                cost_per_1k_input=0.00015,
                cost_per_1k_output=0.0006,
                quality_score=0.88,
                tags=["fast", "cheap", "multimodal"],
            ),
            ModelSpec(
                model_id="gpt-3.5-turbo",
                display_name="GPT-3.5 Turbo",
                provider="openai",
                runtime="openai",
                context_length=16385,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.CODE,
                    ModelCapability.TOOLS,
                    ModelCapability.STRUCTURED,
                    ModelCapability.STREAMING,
                },
                latency_tier=LatencyTier.ULTRA_LOW,
                cost_tier=CostTier.LOW,
                cost_per_1k_input=0.0005,
                cost_per_1k_output=0.0015,
                quality_score=0.78,
                tags=["fast", "cheap", "legacy"],
            ),
            
            # Anthropic models
            ModelSpec(
                model_id="claude-3-5-sonnet-20241022",
                display_name="Claude 3.5 Sonnet",
                provider="anthropic",
                runtime="openai",  # Uses OpenAI-compatible API
                context_length=200000,
                max_output_tokens=8192,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.VISION,
                    ModelCapability.CODE,
                    ModelCapability.TOOLS,
                    ModelCapability.STRUCTURED,
                    ModelCapability.STREAMING,
                    ModelCapability.LONG_CONTEXT,
                },
                latency_tier=LatencyTier.LOW,
                cost_tier=CostTier.MEDIUM,
                cost_per_1k_input=0.003,
                cost_per_1k_output=0.015,
                quality_score=0.94,
                tags=["reasoning", "code", "analysis"],
            ),
            ModelSpec(
                model_id="claude-3-haiku-20240307",
                display_name="Claude 3 Haiku",
                provider="anthropic",
                runtime="openai",
                context_length=200000,
                max_output_tokens=4096,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.VISION,
                    ModelCapability.STREAMING,
                    ModelCapability.LONG_CONTEXT,
                },
                latency_tier=LatencyTier.ULTRA_LOW,
                cost_tier=CostTier.LOW,
                cost_per_1k_input=0.00025,
                cost_per_1k_output=0.00125,
                quality_score=0.82,
                tags=["fast", "cheap", "vision"],
            ),
            
            # Local HuggingFace models
            ModelSpec(
                model_id="meta-llama/Llama-3-8B-Instruct",
                display_name="LLaMA 3 8B (HF)",
                provider="huggingface",
                runtime="transformers",
                context_length=8192,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.CODE,
                    ModelCapability.STREAMING,
                },
                latency_tier=LatencyTier.MEDIUM,
                cost_tier=CostTier.FREE,
                min_gpu_memory_gb=16,
                requires_gpu=True,
                quality_score=0.82,
                tags=["local", "transformers"],
            ),
            ModelSpec(
                model_id="llava-hf/llava-1.5-7b-hf",
                display_name="LLaVA 1.5 7B",
                provider="huggingface",
                runtime="transformers",
                context_length=4096,
                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.VISION,
                },
                latency_tier=LatencyTier.MEDIUM,
                cost_tier=CostTier.FREE,
                min_gpu_memory_gb=16,
                requires_gpu=True,
                quality_score=0.76,
                tags=["local", "vision", "multimodal"],
            ),
            
            # Audio models
            ModelSpec(
                model_id="openai/whisper-large-v3",
                display_name="Whisper Large v3",
                provider="huggingface",
                runtime="transformers",
                context_length=448,  # 30 second chunks
                capabilities={
                    ModelCapability.AUDIO,
                },
                latency_tier=LatencyTier.MEDIUM,
                cost_tier=CostTier.FREE,
                min_gpu_memory_gb=8,
                quality_score=0.92,
                tags=["audio", "transcription", "local"],
            ),
            ModelSpec(
                model_id="facebook/wav2vec2-base",
                display_name="Wav2Vec2 Base",
                provider="huggingface",
                runtime="transformers",
                context_length=0,  # Audio samples
                capabilities={
                    ModelCapability.AUDIO,
                    ModelCapability.EMBEDDINGS,
                },
                latency_tier=LatencyTier.LOW,
                cost_tier=CostTier.FREE,
                min_ram_gb=4,
                quality_score=0.85,
                tags=["audio", "embeddings", "local"],
            ),
        ]
        
        for spec in defaults:
            self.register(spec)
    
    def __len__(self) -> int:
        return len(self.models)
    
    def __iter__(self):
        return iter(self.models.values())


# Convenience instance
_default_registry: Optional[CapabilityRegistry] = None


def get_registry() -> CapabilityRegistry:
    """Get the default capability registry."""
    global _default_registry
    if _default_registry is None:
        _default_registry = CapabilityRegistry()
        _default_registry.load_defaults()
    return _default_registry

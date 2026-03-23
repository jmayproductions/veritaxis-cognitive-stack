"""
Model Registry - Centralized catalog of all available LLM models

Provides comprehensive model information including:
- Pricing (input/output tokens)
- Capabilities (reasoning, coding, vision, etc.)
- Context windows
- Provider mapping
- Performance characteristics

Based on: The LLM Mesh - Central discovery and documentation for LLM-related objects
"""

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class ModelCapability(Enum):
    """Model capabilities"""
    REASONING = "reasoning"
    CODING = "coding"
    ANALYSIS = "analysis"
    CHAT = "chat"
    SUMMARY = "summary"
    VISION = "vision"
    MULTIMODAL = "multimodal"
    FUNCTION_CALLING = "function_calling"
    JSON_MODE = "json_mode"
    LONG_CONTEXT = "long_context"


class ModelTier(Enum):
    """Model tier/class"""
    FLAGSHIP = "flagship"      # Most capable, expensive (GPT-4, Claude Opus)
    BALANCED = "balanced"      # Balance of cost/performance (Claude Sonnet, GPT-4o)
    FAST = "fast"             # Fastest, cheapest (Claude Haiku, GPT-3.5)
    SPECIALIZED = "specialized"  # Specialized models (vision, embeddings)


@dataclass
class ModelPricing:
    """Model pricing information"""
    input_per_1k: float   # Cost per 1K input tokens
    output_per_1k: float  # Cost per 1K output tokens
    currency: str = "USD"
    
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate total cost"""
        input_cost = (input_tokens / 1000) * self.input_per_1k
        output_cost = (output_tokens / 1000) * self.output_per_1k
        return input_cost + output_cost


@dataclass
class ModelInfo:
    """Comprehensive model information"""
    model_id: str
    provider: str
    display_name: str
    tier: ModelTier
    pricing: ModelPricing
    context_window: int
    max_output_tokens: int
    capabilities: Set[ModelCapability]
    description: str
    release_date: Optional[str] = None
    deprecated: bool = False
    recommended_use_cases: List[str] = field(default_factory=list)
    avg_latency_ms: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def matches_requirements(
        self,
        required_capabilities: Optional[Set[ModelCapability]] = None,
        max_input_cost: Optional[float] = None,
        max_output_cost: Optional[float] = None,
        min_context_window: Optional[int] = None,
        max_latency_ms: Optional[float] = None
    ) -> bool:
        """Check if model meets requirements"""
        
        # Check capabilities
        if required_capabilities and not required_capabilities.issubset(self.capabilities):
            return False
        
        # Check cost constraints
        if max_input_cost and self.pricing.input_per_1k > max_input_cost:
            return False
        if max_output_cost and self.pricing.output_per_1k > max_output_cost:
            return False
        
        # Check context window
        if min_context_window and self.context_window < min_context_window:
            return False
        
        # Check latency
        if max_latency_ms and self.avg_latency_ms and self.avg_latency_ms > max_latency_ms:
            return False
        
        # Don't recommend deprecated models
        if self.deprecated:
            return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "model_id": self.model_id,
            "provider": self.provider,
            "display_name": self.display_name,
            "tier": self.tier.value,
            "pricing": {
                "input_per_1k": self.pricing.input_per_1k,
                "output_per_1k": self.pricing.output_per_1k,
                "currency": self.pricing.currency
            },
            "context_window": self.context_window,
            "max_output_tokens": self.max_output_tokens,
            "capabilities": [cap.value for cap in self.capabilities],
            "description": self.description,
            "release_date": self.release_date,
            "deprecated": self.deprecated,
            "recommended_use_cases": self.recommended_use_cases,
            "avg_latency_ms": self.avg_latency_ms
        }


class ModelRegistry:
    """
    Centralized registry of all available models
    
    Provides:
    - Model discovery and search
    - Capability matching
    - Cost comparison
    - Recommendation engine
    """
    
    def __init__(self):
        self.models: Dict[str, ModelInfo] = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize model registry with current models"""
        
        # OpenAI Models
        self.register_model(ModelInfo(
            model_id="gpt-4-turbo-1106",
            provider="openai",
            display_name="GPT-4 Turbo (Nov 2023)",
            tier=ModelTier.FLAGSHIP,
            pricing=ModelPricing(input_per_1k=0.01, output_per_1k=0.03),
            context_window=128000,
            max_output_tokens=4096,
            capabilities={
                ModelCapability.REASONING,
                ModelCapability.CODING,
                ModelCapability.ANALYSIS,
                ModelCapability.CHAT,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.JSON_MODE,
                ModelCapability.LONG_CONTEXT
            },
            description="Most capable GPT-4 variant with 128K context window",
            release_date="2023-11-06",
            recommended_use_cases=[
                "Complex reasoning tasks",
                "Long document analysis",
                "Code generation and review",
                "Multi-step problem solving"
            ],
            avg_latency_ms=1200.0
        ))
        
        self.register_model(ModelInfo(
            model_id="gpt-4o",
            provider="openai",
            display_name="GPT-4o",
            tier=ModelTier.BALANCED,
            pricing=ModelPricing(input_per_1k=0.005, output_per_1k=0.015),
            context_window=128000,
            max_output_tokens=4096,
            capabilities={
                ModelCapability.REASONING,
                ModelCapability.CODING,
                ModelCapability.ANALYSIS,
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.MULTIMODAL,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.JSON_MODE
            },
            description="Multimodal flagship model with vision, voice, and text",
            release_date="2024-05-13",
            recommended_use_cases=[
                "Multimodal tasks (image + text)",
                "Real-time interactions",
                "Vision tasks",
                "Cost-sensitive flagship applications"
            ],
            avg_latency_ms=800.0
        ))
        
        self.register_model(ModelInfo(
            model_id="gpt-3.5-turbo",
            provider="openai",
            display_name="GPT-3.5 Turbo",
            tier=ModelTier.FAST,
            pricing=ModelPricing(input_per_1k=0.0005, output_per_1k=0.0015),
            context_window=16385,
            max_output_tokens=4096,
            capabilities={
                ModelCapability.CHAT,
                ModelCapability.SUMMARY,
                ModelCapability.CODING,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.JSON_MODE
            },
            description="Fast and cost-effective model for simple tasks",
            release_date="2023-03-01",
            recommended_use_cases=[
                "Simple chat applications",
                "Text summarization",
                "Quick coding assistance",
                "High-volume, low-complexity tasks"
            ],
            avg_latency_ms=400.0
        ))
        
        # Anthropic Models
        self.register_model(ModelInfo(
            model_id="claude-3-opus-20240229",
            provider="anthropic",
            display_name="Claude 3 Opus",
            tier=ModelTier.FLAGSHIP,
            pricing=ModelPricing(input_per_1k=0.015, output_per_1k=0.075),
            context_window=200000,
            max_output_tokens=4096,
            capabilities={
                ModelCapability.REASONING,
                ModelCapability.CODING,
                ModelCapability.ANALYSIS,
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.LONG_CONTEXT
            },
            description="Most capable Claude model with 200K context window",
            release_date="2024-02-29",
            recommended_use_cases=[
                "Complex analysis and research",
                "Long document understanding",
                "Advanced coding tasks",
                "Nuanced content creation"
            ],
            avg_latency_ms=1500.0
        ))
        
        self.register_model(ModelInfo(
            model_id="claude-3-sonnet-20240229",
            provider="anthropic",
            display_name="Claude 3 Sonnet",
            tier=ModelTier.BALANCED,
            pricing=ModelPricing(input_per_1k=0.003, output_per_1k=0.015),
            context_window=200000,
            max_output_tokens=4096,
            capabilities={
                ModelCapability.REASONING,
                ModelCapability.CODING,
                ModelCapability.ANALYSIS,
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.LONG_CONTEXT
            },
            description="Balanced performance and cost with 200K context",
            release_date="2024-02-29",
            recommended_use_cases=[
                "Production RAG applications",
                "Code generation",
                "Data extraction and analysis",
                "Customer-facing chatbots"
            ],
            avg_latency_ms=1000.0
        ))
        
        self.register_model(ModelInfo(
            model_id="claude-3-haiku-20240307",
            provider="anthropic",
            display_name="Claude 3 Haiku",
            tier=ModelTier.FAST,
            pricing=ModelPricing(input_per_1k=0.00025, output_per_1k=0.00125),
            context_window=200000,
            max_output_tokens=4096,
            capabilities={
                ModelCapability.CHAT,
                ModelCapability.SUMMARY,
                ModelCapability.CODING,
                ModelCapability.ANALYSIS,
                ModelCapability.VISION,
                ModelCapability.LONG_CONTEXT
            },
            description="Fastest and most cost-effective Claude model",
            release_date="2024-03-07",
            recommended_use_cases=[
                "High-volume chat applications",
                "Real-time customer support",
                "Content moderation",
                "Simple classification tasks"
            ],
            avg_latency_ms=300.0
        ))
        
        # Google Models
        self.register_model(ModelInfo(
            model_id="gemini-1.5-pro-latest",
            provider="google",
            display_name="Gemini 1.5 Pro",
            tier=ModelTier.FLAGSHIP,
            pricing=ModelPricing(input_per_1k=0.00125, output_per_1k=0.00375),
            context_window=1000000,  # 1M tokens!
            max_output_tokens=8192,
            capabilities={
                ModelCapability.REASONING,
                ModelCapability.CODING,
                ModelCapability.ANALYSIS,
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.MULTIMODAL,
                ModelCapability.LONG_CONTEXT
            },
            description="Flagship model with 1M token context window",
            release_date="2024-05-14",
            recommended_use_cases=[
                "Entire codebase analysis",
                "Long video understanding",
                "Book-length document processing",
                "Complex multi-step reasoning"
            ],
            avg_latency_ms=2000.0
        ))
        
        self.register_model(ModelInfo(
            model_id="gemini-pro",
            provider="google",
            display_name="Gemini Pro",
            tier=ModelTier.BALANCED,
            pricing=ModelPricing(input_per_1k=0.000125, output_per_1k=0.000375),
            context_window=32768,
            max_output_tokens=8192,
            capabilities={
                ModelCapability.REASONING,
                ModelCapability.CODING,
                ModelCapability.CHAT,
                ModelCapability.ANALYSIS
            },
            description="Balanced Gemini model for general use",
            release_date="2023-12-13",
            recommended_use_cases=[
                "General chat applications",
                "Text analysis",
                "Code assistance",
                "Content generation"
            ],
            avg_latency_ms=800.0
        ))
    
    def register_model(self, model_info: ModelInfo) -> None:
        """Register a model in the registry"""
        self.models[model_info.model_id] = model_info
    
    def get_model(self, model_id: str) -> Optional[ModelInfo]:
        """Get model info by ID"""
        return self.models.get(model_id)
    
    def discover_models(
        self,
        provider: Optional[str] = None,
        tier: Optional[ModelTier] = None,
        required_capabilities: Optional[Set[ModelCapability]] = None,
        max_input_cost: Optional[float] = None,
        max_output_cost: Optional[float] = None,
        min_context_window: Optional[int] = None,
        max_latency_ms: Optional[float] = None,
        exclude_deprecated: bool = True
    ) -> List[ModelInfo]:
        """
        Discover models matching criteria
        
        Args:
            provider: Filter by provider (openai, anthropic, google)
            tier: Filter by tier (flagship, balanced, fast)
            required_capabilities: Required capabilities set
            max_input_cost: Maximum input cost per 1K tokens
            max_output_cost: Maximum output cost per 1K tokens
            min_context_window: Minimum context window size
            max_latency_ms: Maximum average latency
            exclude_deprecated: Exclude deprecated models
        
        Returns:
            List of matching models
        """
        results = []
        
        for model in self.models.values():
            # Provider filter
            if provider and model.provider != provider:
                continue
            
            # Tier filter
            if tier and model.tier != tier:
                continue
            
            # Deprecated filter
            if exclude_deprecated and model.deprecated:
                continue
            
            # Check requirements
            if model.matches_requirements(
                required_capabilities=required_capabilities,
                max_input_cost=max_input_cost,
                max_output_cost=max_output_cost,
                min_context_window=min_context_window,
                max_latency_ms=max_latency_ms
            ):
                results.append(model)
        
        return results
    
    def recommend_model(
        self,
        use_case: str,
        optimization: str = "balanced"  # "cost", "latency", "quality", "balanced"
    ) -> Optional[ModelInfo]:
        """
        Recommend best model for use case
        
        Args:
            use_case: Description of use case
            optimization: What to optimize for
        
        Returns:
            Recommended model
        """
        use_case_lower = use_case.lower()
        
        # Determine required capabilities from use case
        capabilities = set()
        
        if any(keyword in use_case_lower for keyword in ["code", "coding", "programming"]):
            capabilities.add(ModelCapability.CODING)
        if any(keyword in use_case_lower for keyword in ["reason", "complex", "analysis"]):
            capabilities.add(ModelCapability.REASONING)
        if any(keyword in use_case_lower for keyword in ["image", "vision", "visual"]):
            capabilities.add(ModelCapability.VISION)
        if any(keyword in use_case_lower for keyword in ["long", "document", "book"]):
            capabilities.add(ModelCapability.LONG_CONTEXT)
        
        # Get matching models
        candidates = self.discover_models(required_capabilities=capabilities if capabilities else None)
        
        if not candidates:
            return None
        
        # Sort by optimization criteria
        if optimization == "cost":
            # Cheapest model (output cost weighted more heavily)
            candidates.sort(key=lambda m: m.pricing.input_per_1k + (m.pricing.output_per_1k * 2))
        elif optimization == "latency":
            # Fastest model
            candidates.sort(key=lambda m: m.avg_latency_ms if m.avg_latency_ms else 1000)
        elif optimization == "quality":
            # Flagship models first
            tier_priority = {ModelTier.FLAGSHIP: 0, ModelTier.BALANCED: 1, ModelTier.FAST: 2}
            candidates.sort(key=lambda m: tier_priority[m.tier])
        else:  # balanced
            # Balance cost, latency, and tier
            def balanced_score(m):
                tier_score = {ModelTier.FLAGSHIP: 3, ModelTier.BALANCED: 2, ModelTier.FAST: 1}[m.tier]
                cost_score = 1 / (m.pricing.input_per_1k + m.pricing.output_per_1k + 0.001)
                latency_score = 1 / (m.avg_latency_ms if m.avg_latency_ms else 1000)
                return -(tier_score + cost_score * 10 + latency_score * 5)
            candidates.sort(key=balanced_score)
        
        return candidates[0] if candidates else None
    
    def compare_models(self, model_ids: List[str]) -> Dict[str, Any]:
        """
        Compare multiple models side-by-side
        
        Args:
            model_ids: List of model IDs to compare
        
        Returns:
            Comparison data
        """
        models = [self.get_model(mid) for mid in model_ids if self.get_model(mid)]
        
        if not models:
            return {}
        
        comparison = {
            "models": [m.model_id for m in models],
            "pricing": {
                "input_per_1k": {m.model_id: m.pricing.input_per_1k for m in models},
                "output_per_1k": {m.model_id: m.pricing.output_per_1k for m in models}
            },
            "context_window": {m.model_id: m.context_window for m in models},
            "capabilities": {m.model_id: [c.value for c in m.capabilities] for m in models},
            "avg_latency_ms": {m.model_id: m.avg_latency_ms for m in models},
            "tier": {m.model_id: m.tier.value for m in models}
        }
        
        # Calculate cost for 10K input, 1K output (typical usage)
        comparison["estimated_cost_10k_in_1k_out"] = {
            m.model_id: m.pricing.calculate_cost(10000, 1000)
            for m in models
        }
        
        return comparison
    
    def get_all_providers(self) -> List[str]:
        """Get list of all providers"""
        return list(set(m.provider for m in self.models.values()))
    
    def get_models_by_provider(self, provider: str) -> List[ModelInfo]:
        """Get all models from a specific provider"""
        return [m for m in self.models.values() if m.provider == provider]


# Global registry instance
_registry = None

def get_registry() -> ModelRegistry:
    """Get global model registry instance"""
    global _registry
    if _registry is None:
        _registry = ModelRegistry()
    return _registry


# Example usage
if __name__ == "__main__":
    print("="*80)
    print("MODEL REGISTRY - EXAMPLES")
    print("="*80)
    
    registry = get_registry()
    
    # List all providers
    print("\n--- Available Providers ---")
    for provider in registry.get_all_providers():
        models = registry.get_models_by_provider(provider)
        print(f"{provider}: {len(models)} models")
    
    # Discover models with specific requirements
    print("\n--- Find models with reasoning + coding + long context ---")
    models = registry.discover_models(
        required_capabilities={
            ModelCapability.REASONING,
            ModelCapability.CODING,
            ModelCapability.LONG_CONTEXT
        },
        max_input_cost=0.01
    )
    for model in models:
        print(f"  {model.display_name} ({model.model_id})")
        print(f"    Provider: {model.provider}")
        print(f"    Context: {model.context_window:,} tokens")
        print(f"    Cost: ${model.pricing.input_per_1k:.5f} in / ${model.pricing.output_per_1k:.5f} out")
    
    # Recommend model for use case
    print("\n--- Recommend model for 'long document code analysis' ---")
    model = registry.recommend_model(
        "Analyze long document with code examples",
        optimization="balanced"
    )
    if model:
        print(f"Recommended: {model.display_name}")
        print(f"  Provider: {model.provider}")
        print(f"  Tier: {model.tier.value}")
        print(f"  Context: {model.context_window:,} tokens")
        print(f"  Cost per 10K in + 1K out: ${model.pricing.calculate_cost(10000, 1000):.4f}")
    
    # Compare flagship models
    print("\n--- Compare Flagship Models ---")
    comparison = registry.compare_models([
        "gpt-4-turbo-1106",
        "claude-3-opus-20240229",
        "gemini-1.5-pro-latest"
    ])
    
    print("Cost for 10K input + 1K output:")
    for model_id, cost in comparison["estimated_cost_10k_in_1k_out"].items():
        print(f"  {model_id}: ${cost:.4f}")
    
    print("\nContext Windows:")
    for model_id, ctx in comparison["context_window"].items():
        print(f"  {model_id}: {ctx:,} tokens")
    
    print("\nLatency:")
    for model_id, latency in comparison["avg_latency_ms"].items():
        print(f"  {model_id}: {latency}ms")
    
    # Find cheapest model with coding
    print("\n--- Cheapest model with coding capability ---")
    models = registry.discover_models(
        required_capabilities={ModelCapability.CODING}
    )
    cheapest = min(models, key=lambda m: m.pricing.input_per_1k + m.pricing.output_per_1k)
    print(f"{cheapest.display_name}: ${cheapest.pricing.input_per_1k:.5f} in / ${cheapest.pricing.output_per_1k:.5f} out")
    
    # Find fastest model
    print("\n--- Fastest model ---")
    fastest = min(
        [m for m in registry.models.values() if m.avg_latency_ms],
        key=lambda m: m.avg_latency_ms
    )
    print(f"{fastest.display_name}: {fastest.avg_latency_ms}ms average latency")

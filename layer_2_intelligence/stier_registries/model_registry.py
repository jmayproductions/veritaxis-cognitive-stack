"""
Model Registry - Centralized LLM Model Catalog
===============================================

Programmatic registry for all available LLM models with YAML loading support.

Features:
- Load from model_registry.yaml
- Runtime model registration
- Capability-based discovery
- Cost optimization
- Provider routing
- Quality tier filtering

Usage:
    from S_TIER_LLM_CORE.registries import ModelRegistry, get_model_registry
    
    # Get singleton registry
    registry = get_model_registry()
    
    # Find models by capability
    vision_models = registry.find_by_capability("vision")
    
    # Find cheapest model
    cheapest = registry.find_cheapest(capabilities=["chat"])
    
    # Get model info
    model = registry.get_model("gpt-4o")
"""

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import yaml
import logging

from S_TIER_LLM_CORE.registries.base import SingletonRegistry, Registry

logger = logging.getLogger(__name__)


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
    """Model quality tier"""
    FLAGSHIP = "flagship"       # Most capable, expensive (GPT-4, Claude Opus)
    BALANCED = "balanced"       # Balance cost/performance (Sonnet, GPT-4o-mini)
    FAST = "fast"              # Fastest, cheapest (Haiku, GPT-3.5)
    RESEARCH = "research"      # Specialized research (O1)
    SPECIALIZED = "specialized"  # Specialized models


@dataclass
class ModelPricing:
    """Model pricing information"""
    input_per_1k: float   # Cost per 1K input tokens
    output_per_1k: float  # Cost per 1K output tokens
    currency: str = "USD"
    
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate total cost for token usage"""
        input_cost = (input_tokens / 1000) * self.input_per_1k
        output_cost = (output_tokens / 1000) * self.output_per_1k
        return input_cost + output_cost
    
    def total_per_1k(self) -> float:
        """Get average cost per 1K tokens (assuming 50/50 split)"""
        return (self.input_per_1k + self.output_per_1k) / 2


@dataclass
class ProviderInfo:
    """Provider configuration"""
    name: str
    adapter: str
    base_url: Optional[str] = None
    auth_type: str = "bearer"
    env_key: Optional[str] = None
    rate_limit: Dict[str, int] = field(default_factory=dict)
    deployment_required: bool = False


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
    description: str = ""
    release_date: Optional[str] = None
    deprecated: bool = False
    recommended_use_cases: List[str] = field(default_factory=list)
    avg_latency_ms: Optional[float] = None
    special_mode: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def matches_requirements(
        self,
        required_capabilities: Optional[Set[ModelCapability]] = None,
        max_input_cost: Optional[float] = None,
        max_output_cost: Optional[float] = None,
        min_context_window: Optional[int] = None,
        max_latency_ms: Optional[float] = None,
        tier: Optional[ModelTier] = None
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
        
        # Check tier
        if tier and self.tier != tier:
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
            "avg_latency_ms": self.avg_latency_ms,
            "special_mode": self.special_mode
        }


class ModelRegistry:
    """
    Centralized registry of all available LLM models.
    
    Provides:
    - Model discovery and search
    - Capability-based filtering
    - Cost optimization
    - Provider routing
    - Quality tier selection
    """
    
    def __init__(self, yaml_path: Optional[Path] = None):
        """
        Initialize model registry.
        
        Args:
            yaml_path: Optional path to model_registry.yaml (auto-detected if None)
        """
        self._models: Registry[ModelInfo] = Registry(
            name="models",
            factory=self._model_from_dict
        )
        self._providers: Dict[str, ProviderInfo] = {}
        self._routing: Dict[str, Any] = {}
        
        # Load from YAML
        if yaml_path is None:
            yaml_path = Path(__file__).parent / "model_registry.yaml"
        
        if yaml_path.exists():
            self.load_from_yaml(yaml_path)
        else:
            logger.warning(f"Model registry YAML not found: {yaml_path}")
    
    def _model_from_dict(self, data: Dict[str, Any]) -> ModelInfo:
        """Factory function to create ModelInfo from dict/YAML"""
        # Parse capabilities
        capabilities = set()
        for cap in data.get("capabilities", []):
            try:
                capabilities.add(ModelCapability(cap))
            except ValueError:
                logger.warning(f"Unknown capability: {cap}")
        
        # Parse tier
        tier_str = data.get("quality_tier", "balanced")
        try:
            tier = ModelTier(tier_str)
        except ValueError:
            tier = ModelTier.BALANCED
            logger.warning(f"Unknown tier '{tier_str}', using BALANCED")
        
        # Parse pricing
        cost = data.get("cost", {})
        pricing = ModelPricing(
            input_per_1k=cost.get("input_per_1k", 0.0),
            output_per_1k=cost.get("output_per_1k", 0.0)
        )
        
        return ModelInfo(
            model_id=data.get("name", data.get("model_id", "unknown")),
            provider=data.get("provider", "unknown"),
            display_name=data.get("display_name", data.get("name", "Unknown Model")),
            tier=tier,
            pricing=pricing,
            context_window=data.get("context_window", 4096),
            max_output_tokens=data.get("max_output_tokens", 4096),
            capabilities=capabilities,
            description=data.get("description", ""),
            release_date=data.get("release_date"),
            special_mode=data.get("special_mode"),
            metadata=data.get("metadata", {})
        )
    
    def load_from_yaml(self, yaml_path: Path) -> int:
        """Load models, providers, and routing from YAML file"""
        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        loaded = 0
        
        # Load providers
        providers = data.get("providers", {})
        for provider_id, provider_data in providers.items():
            self._providers[provider_id] = ProviderInfo(
                name=provider_data.get("name", provider_id),
                adapter=provider_data.get("adapter", ""),
                base_url=provider_data.get("base_url"),
                auth_type=provider_data.get("auth_type", "bearer"),
                env_key=provider_data.get("env_key"),
                rate_limit=provider_data.get("rate_limit", {}),
                deployment_required=provider_data.get("deployment_required", False)
            )
        
        # Load models
        models = data.get("models", {})
        for model_id, model_data in models.items():
            model_data["name"] = model_id  # Ensure model_id is set
            try:
                model_info = self._model_from_dict(model_data)
                # Tag with provider and tier for filtering
                tags = [model_info.provider, model_info.tier.value]
                self._models.register(
                    model_id,
                    model_info,
                    overwrite=True,
                    tags=tags
                )
                loaded += 1
            except Exception as e:
                logger.error(f"Failed to load model '{model_id}': {e}")
        
        # Load routing configuration
        self._routing = data.get("routing", {})
        
        logger.info(f"Loaded {loaded} models from {yaml_path}")
        return loaded
    
    def register_model(
        self,
        model_info: ModelInfo,
        overwrite: bool = False
    ) -> None:
        """
        Register a model at runtime.
        
        Args:
            model_info: ModelInfo instance
            overwrite: If True, allows overwriting existing model
        """
        self._models.register(
            model_info.model_id,
            model_info,
            overwrite=overwrite,
            tags=[model_info.provider, model_info.tier.value]
        )
    
    def get_model(self, model_id: str) -> Optional[ModelInfo]:
        """Get model by ID"""
        return self._models.get(model_id)
    
    def list_models(
        self,
        provider: Optional[str] = None,
        tier: Optional[ModelTier] = None
    ) -> List[str]:
        """
        List all model IDs, optionally filtered.
        
        Args:
            provider: Filter by provider
            tier: Filter by quality tier
        
        Returns:
            List of model IDs
        """
        tags = []
        if provider:
            tags.append(provider)
        if tier:
            tags.append(tier.value)
        
        return self._models.list(tags=tags if tags else None)
    
    def find_by_capability(
        self,
        *capabilities: str,
        provider: Optional[str] = None,
        tier: Optional[ModelTier] = None
    ) -> List[ModelInfo]:
        """
        Find models with specific capabilities.
        
        Args:
            *capabilities: Required capabilities (AND logic)
            provider: Optional provider filter
            tier: Optional tier filter
        
        Returns:
            List of matching ModelInfo objects
        """
        # Parse capability strings
        required_caps = set()
        for cap in capabilities:
            try:
                required_caps.add(ModelCapability(cap))
            except ValueError:
                logger.warning(f"Unknown capability: {cap}")
        
        results = []
        for model_id, model in self._models.items():
            # Check capabilities
            if required_caps and not required_caps.issubset(model.capabilities):
                continue
            
            # Check provider
            if provider and model.provider != provider:
                continue
            
            # Check tier
            if tier and model.tier != tier:
                continue
            
            results.append(model)
        
        return results
    
    def find_cheapest(
        self,
        capabilities: Optional[List[str]] = None,
        min_context_window: Optional[int] = None,
        provider: Optional[str] = None
    ) -> Optional[ModelInfo]:
        """
        Find the cheapest model meeting requirements.
        
        Args:
            capabilities: Required capabilities
            min_context_window: Minimum context window size
            provider: Optional provider filter
        
        Returns:
            Cheapest ModelInfo or None
        """
        candidates = []
        
        for model_id, model in self._models.items():
            # Check capabilities
            if capabilities:
                required_caps = {ModelCapability(c) for c in capabilities}
                if not required_caps.issubset(model.capabilities):
                    continue
            
            # Check context window
            if min_context_window and model.context_window < min_context_window:
                continue
            
            # Check provider
            if provider and model.provider != provider:
                continue
            
            # Skip deprecated
            if model.deprecated:
                continue
            
            candidates.append(model)
        
        if not candidates:
            return None
        
        # Sort by average cost per 1K tokens
        return min(candidates, key=lambda m: m.pricing.total_per_1k())
    
    def find_fastest(
        self,
        capabilities: Optional[List[str]] = None,
        max_cost_per_1k: Optional[float] = None
    ) -> Optional[ModelInfo]:
        """
        Find the fastest model meeting requirements.
        
        Args:
            capabilities: Required capabilities
            max_cost_per_1k: Maximum average cost per 1K tokens
        
        Returns:
            Fastest ModelInfo or None
        """
        candidates = []
        
        for model_id, model in self._models.items():
            # Check capabilities
            if capabilities:
                required_caps = {ModelCapability(c) for c in capabilities}
                if not required_caps.issubset(model.capabilities):
                    continue
            
            # Check cost
            if max_cost_per_1k and model.pricing.total_per_1k() > max_cost_per_1k:
                continue
            
            # Skip if no latency data
            if not model.avg_latency_ms:
                continue
            
            # Skip deprecated
            if model.deprecated:
                continue
            
            candidates.append(model)
        
        if not candidates:
            return None
        
        return min(candidates, key=lambda m: m.avg_latency_ms or float('inf'))
    
    def get_provider(self, provider_id: str) -> Optional[ProviderInfo]:
        """Get provider configuration"""
        return self._providers.get(provider_id)
    
    def list_providers(self) -> List[str]:
        """List all provider IDs"""
        return list(self._providers.keys())
    
    def get_routing_strategy(self, strategy_name: str) -> Optional[Dict[str, Any]]:
        """Get routing strategy configuration"""
        strategies = self._routing.get("strategies", {})
        return strategies.get(strategy_name)
    
    def get_default_model(self) -> Optional[str]:
        """Get default model ID from routing config"""
        return self._routing.get("default_model")
    
    def get_task_preferred_model(self, task_type: str) -> Optional[str]:
        """Get preferred model for a specific task type"""
        task_routing = self._routing.get("task_routing", {})
        task_config = task_routing.get(task_type, {})
        return task_config.get("preferred")
    
    def export_summary(self) -> Dict[str, Any]:
        """Export registry summary"""
        return {
            "total_models": len(self._models),
            "total_providers": len(self._providers),
            "providers": list(self._providers.keys()),
            "tiers": {
                tier.value: len(self.list_models(tier=tier))
                for tier in ModelTier
            },
            "default_model": self.get_default_model(),
            "routing_strategies": list(self._routing.get("strategies", {}).keys())
        }


# Singleton accessor
_model_registry_instance: Optional[ModelRegistry] = None


def get_model_registry(yaml_path: Optional[Path] = None) -> ModelRegistry:
    """
    Get the singleton ModelRegistry instance.
    
    Args:
        yaml_path: Optional path to model_registry.yaml (only used on first call)
    
    Returns:
        ModelRegistry singleton
    """
    global _model_registry_instance
    if _model_registry_instance is None:
        _model_registry_instance = ModelRegistry(yaml_path=yaml_path)
    return _model_registry_instance


def reset_model_registry() -> None:
    """Reset singleton instance (for testing)"""
    global _model_registry_instance
    _model_registry_instance = None

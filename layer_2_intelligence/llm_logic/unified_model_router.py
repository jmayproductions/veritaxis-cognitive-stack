"""
Unified Model Router - Intelligent routing across multiple LLM providers

Routes queries to the optimal model based on:
- Cost optimization (cheapest model that meets requirements)
- Quality optimization (best model regardless of cost)
- Latency optimization (fastest model)
- Balanced optimization (trade-off between cost, quality, latency)

Integrates with:
- provider_abstraction.py (for multi-provider support)
- model_registry.py (for model discovery and selection)
- conditional_routing.py (for condition-based routing)

Based on: The LLM Mesh - Routing and orchestration across LLM services
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

try:
    from .provider_abstraction import (
        Message, ProviderResponse, ProviderFactory, ProviderType, MessageRole
    )
except ImportError:
    class Message:
        pass
    class ProviderResponse:
        pass
    class ProviderFactory:
        pass
    class ProviderType:
        pass
    class MessageRole:
        pass

try:
    from .model_registry import (
        ModelRegistry, ModelInfo, ModelCapability, get_registry
    )
except ImportError:
    class ModelRegistry:
        pass
    class ModelInfo:
        pass
    class ModelCapability:
        pass
    def get_registry():
        pass

logger = logging.getLogger(__name__)


class RoutingStrategy(Enum):
    """Routing optimization strategies"""
    COST_OPTIMIZED = "cost_optimized"          # Minimize cost
    QUALITY_OPTIMIZED = "quality_optimized"    # Maximize quality
    LATENCY_OPTIMIZED = "latency_optimized"    # Minimize latency
    BALANCED = "balanced"                       # Balance all factors
    CUSTOM = "custom"                           # Custom logic


class QueryComplexity(Enum):
    """Estimated query complexity"""
    SIMPLE = "simple"          # Simple Q&A, classification
    MODERATE = "moderate"      # Summary, basic reasoning
    COMPLEX = "complex"        # Multi-step reasoning, analysis
    EXPERT = "expert"          # Advanced reasoning, coding


@dataclass
class RoutingContext:
    """Context for routing decision"""
    messages: List[Message]
    strategy: RoutingStrategy
    required_capabilities: Set[ModelCapability] = field(default_factory=set)
    max_cost: Optional[float] = None
    max_latency_ms: Optional[float] = None
    min_context_window: Optional[int] = None
    estimated_complexity: Optional[QueryComplexity] = None
    user_id: Optional[str] = None
    project_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RoutingDecision:
    """Result of routing decision"""
    selected_model: str
    provider: str
    reasoning: str
    alternatives: List[str] = field(default_factory=list)
    estimated_cost: Optional[float] = None
    estimated_latency_ms: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "selected_model": self.selected_model,
            "provider": self.provider,
            "reasoning": self.reasoning,
            "alternatives": self.alternatives,
            "estimated_cost": self.estimated_cost,
            "estimated_latency_ms": self.estimated_latency_ms,
            "timestamp": self.timestamp.isoformat()
        }


class UnifiedModelRouter:
    """
    Intelligent router for LLM requests across multiple providers
    
    Features:
    - Multi-provider support (OpenAI, Anthropic, Google)
    - Multiple optimization strategies
    - Automatic complexity estimation
    - Fallback model selection
    - Cost/latency/quality trade-offs
    """
    
    def __init__(
        self,
        model_registry: Optional[ModelRegistry] = None,
        **kwargs
    ):
        """Initialize router with flexible dependency injection."""
        registry_override = kwargs.get("registry")
        if model_registry and registry_override and model_registry is not registry_override:
            logger.debug("UnifiedModelRouter received both model_registry positional and registry keyword; using keyword override.")
        self.registry = registry_override or model_registry or get_registry()

        factory_override = kwargs.get("factory") or kwargs.get("provider_factory")
        self.provider_factory = factory_override or ProviderFactory()
        
        # Routing statistics
        self.total_routes = 0
        self.route_counts: Dict[str, int] = {}
        self.strategy_counts: Dict[str, int] = {}
        
        # Default constraints
        self.default_max_cost = 0.10  # $0.10 per query
        self.default_max_latency_ms = 3000  # 3 seconds
    
    def estimate_complexity(self, messages: List[Message]) -> QueryComplexity:
        """
        Estimate query complexity from messages
        
        Simple heuristics:
        - Word count
        - Presence of technical keywords
        - Multi-turn conversation depth
        """
        # Combine all message content
        combined_text = " ".join(msg.content for msg in messages).lower()
        word_count = len(combined_text.split())
        
        # Check for complexity indicators
        complex_keywords = [
            "analyze", "reasoning", "explain", "compare", "evaluate",
            "code", "programming", "algorithm", "debug", "refactor",
            "multi-step", "complex", "detailed", "comprehensive"
        ]
        
        expert_keywords = [
            "proof", "theorem", "mathematical", "scientific", "research",
            "architecture", "system design", "optimization", "performance"
        ]
        
        has_complex = any(keyword in combined_text for keyword in complex_keywords)
        has_expert = any(keyword in combined_text for keyword in expert_keywords)
        
        # Classify
        if has_expert or word_count > 500:
            return QueryComplexity.EXPERT
        elif has_complex or word_count > 200:
            return QueryComplexity.COMPLEX
        elif word_count > 50:
            return QueryComplexity.MODERATE
        else:
            return QueryComplexity.SIMPLE
    
    def infer_required_capabilities(self, messages: List[Message]) -> Set[ModelCapability]:
        """
        Infer required capabilities from messages
        """
        combined_text = " ".join(msg.content for msg in messages).lower()
        capabilities = set()
        
        # Check for capability keywords
        if any(keyword in combined_text for keyword in ["code", "programming", "function", "class"]):
            capabilities.add(ModelCapability.CODING)
        
        if any(keyword in combined_text for keyword in ["reason", "analyze", "think", "explain"]):
            capabilities.add(ModelCapability.REASONING)
        
        if any(keyword in combined_text for keyword in ["image", "picture", "visual", "photo"]):
            capabilities.add(ModelCapability.VISION)
        
        if any(keyword in combined_text for keyword in ["summarize", "summary", "tldr"]):
            capabilities.add(ModelCapability.SUMMARY)
        
        # Check total length for long context
        total_chars = sum(len(msg.content) for msg in messages)
        if total_chars > 50000:  # ~12K tokens
            capabilities.add(ModelCapability.LONG_CONTEXT)
        
        return capabilities
    
    def estimate_token_count(self, messages: List[Message]) -> int:
        """Estimate token count (rough: 4 chars = 1 token)"""
        total_chars = sum(len(msg.content) for msg in messages)
        return total_chars // 4
    
    def select_model_cost_optimized(
        self,
        context: RoutingContext
    ) -> Optional[ModelInfo]:
        """
        Select cheapest model that meets requirements
        
        Strategy:
        1. Find all models meeting requirements
        2. Sort by total cost (input + output weighted)
        3. Return cheapest
        """
        candidates = self.registry.discover_models(
            required_capabilities=context.required_capabilities if context.required_capabilities else None,
            max_input_cost=context.max_cost,
            max_latency_ms=context.max_latency_ms,
            min_context_window=context.min_context_window
        )
        
        if not candidates:
            return None
        
        # Sort by total cost (output tokens cost more, weight 2x)
        candidates.sort(key=lambda m: m.pricing.input_per_1k + (m.pricing.output_per_1k * 2))
        
        return candidates[0]
    
    def select_model_quality_optimized(
        self,
        context: RoutingContext
    ) -> Optional[ModelInfo]:
        """
        Select best quality model (flagship tier)
        
        Strategy:
        1. Filter to flagship tier
        2. Prefer models with most capabilities
        3. Consider context window size
        """
        from logic.taxist.modules.llm_logic.model_registry import ModelTier
        
        candidates = self.registry.discover_models(
            required_capabilities=context.required_capabilities if context.required_capabilities else None,
            tier=ModelTier.FLAGSHIP,
            min_context_window=context.min_context_window
        )
        
        if not candidates:
            # Fall back to balanced tier if no flagship available
            candidates = self.registry.discover_models(
                required_capabilities=context.required_capabilities if context.required_capabilities else None,
                tier=ModelTier.BALANCED,
                min_context_window=context.min_context_window
            )
        
        if not candidates:
            return None
        
        # Sort by capability count and context window
        candidates.sort(
            key=lambda m: (len(m.capabilities), m.context_window),
            reverse=True
        )
        
        return candidates[0]
    
    def select_model_latency_optimized(
        self,
        context: RoutingContext
    ) -> Optional[ModelInfo]:
        """
        Select fastest model
        
        Strategy:
        1. Find models with latency data
        2. Filter by requirements
        3. Return fastest
        """
        candidates = self.registry.discover_models(
            required_capabilities=context.required_capabilities if context.required_capabilities else None,
            max_latency_ms=context.max_latency_ms,
            min_context_window=context.min_context_window
        )
        
        # Filter to models with latency data
        candidates = [c for c in candidates if c.avg_latency_ms is not None]
        
        if not candidates:
            return None
        
        # Sort by latency
        candidates.sort(key=lambda m: m.avg_latency_ms)
        
        return candidates[0]
    
    def select_model_balanced(
        self,
        context: RoutingContext
    ) -> Optional[ModelInfo]:
        """
        Select balanced model (cost + quality + latency)
        
        Strategy:
        1. Score each model on multiple dimensions
        2. Normalize scores
        3. Return best overall score
        """
        candidates = self.registry.discover_models(
            required_capabilities=context.required_capabilities if context.required_capabilities else None,
            max_latency_ms=context.max_latency_ms,
            min_context_window=context.min_context_window
        )
        
        if not candidates:
            return None
        
        from logic.taxist.modules.llm_logic.model_registry import ModelTier
        
        def balanced_score(model: ModelInfo) -> float:
            """Calculate balanced score (higher is better)"""
            # Tier score (flagship=3, balanced=2, fast=1)
            tier_score = {
                ModelTier.FLAGSHIP: 3,
                ModelTier.BALANCED: 2,
                ModelTier.FAST: 1
            }[model.tier]
            
            # Cost score (inverse - lower cost is better)
            total_cost = model.pricing.input_per_1k + (model.pricing.output_per_1k * 2)
            cost_score = 1 / (total_cost + 0.001)  # Avoid division by zero
            
            # Latency score (inverse - lower latency is better)
            if model.avg_latency_ms:
                latency_score = 1 / (model.avg_latency_ms + 1)
            else:
                latency_score = 0.5  # Default for unknown
            
            # Capability score
            capability_score = len(model.capabilities) / 10.0
            
            # Weighted combination
            total = (
                tier_score * 2 +        # Quality weight: 2x
                cost_score * 10 +       # Cost weight: 10x
                latency_score * 5 +     # Latency weight: 5x
                capability_score * 3    # Capability weight: 3x
            )
            
            return total
        
        # Sort by balanced score
        candidates.sort(key=balanced_score, reverse=True)
        
        return candidates[0]
    
    def route(
        self,
        messages: List[Message],
        strategy: RoutingStrategy = RoutingStrategy.BALANCED,
        **kwargs
    ) -> RoutingDecision:
        """
        Route messages to optimal model
        
        Args:
            messages: Conversation messages
            strategy: Routing optimization strategy
            **kwargs: Additional routing parameters
        
        Returns:
            RoutingDecision with selected model and reasoning
        """
        # Build routing context
        context = RoutingContext(
            messages=messages,
            strategy=strategy,
            required_capabilities=kwargs.get('required_capabilities') or self.infer_required_capabilities(messages),
            max_cost=kwargs.get('max_cost', self.default_max_cost),
            max_latency_ms=kwargs.get('max_latency_ms', self.default_max_latency_ms),
            min_context_window=kwargs.get('min_context_window'),
            estimated_complexity=kwargs.get('complexity') or self.estimate_complexity(messages),
            user_id=kwargs.get('user_id'),
            project_id=kwargs.get('project_id'),
            metadata=kwargs.get('metadata', {})
        )
        
        # If no min context window specified, estimate from messages
        if not context.min_context_window:
            token_count = self.estimate_token_count(messages)
            # Add buffer for response (2x input)
            context.min_context_window = token_count * 3
        
        # Select model based on strategy
        selected_model = None
        
        if strategy == RoutingStrategy.COST_OPTIMIZED:
            selected_model = self.select_model_cost_optimized(context)
            reasoning = "Selected cheapest model meeting requirements"
        
        elif strategy == RoutingStrategy.QUALITY_OPTIMIZED:
            selected_model = self.select_model_quality_optimized(context)
            reasoning = "Selected highest quality model (flagship tier)"
        
        elif strategy == RoutingStrategy.LATENCY_OPTIMIZED:
            selected_model = self.select_model_latency_optimized(context)
            reasoning = "Selected fastest model"
        
        elif strategy == RoutingStrategy.BALANCED:
            selected_model = self.select_model_balanced(context)
            reasoning = "Selected balanced model (cost + quality + latency)"
        
        else:
            # Fallback to balanced
            selected_model = self.select_model_balanced(context)
            reasoning = "Fallback to balanced strategy"
        
        if not selected_model:
            # Emergency fallback - use GPT-3.5
            selected_model = self.registry.get_model("gpt-3.5-turbo")
            reasoning = "Emergency fallback to GPT-3.5 (no models matched criteria)"
        
        # Find alternatives (top 3 other options)
        all_candidates = self.registry.discover_models(
            required_capabilities=context.required_capabilities if context.required_capabilities else None
        )
        alternatives = [
            m.model_id for m in all_candidates 
            if m.model_id != selected_model.model_id
        ][:3]
        
        # Estimate cost for typical usage (assume 1K output)
        estimated_input_tokens = self.estimate_token_count(messages)
        estimated_output_tokens = 1000
        estimated_cost = selected_model.pricing.calculate_cost(
            estimated_input_tokens,
            estimated_output_tokens
        )
        
        # Create decision
        decision = RoutingDecision(
            selected_model=selected_model.model_id,
            provider=selected_model.provider,
            reasoning=reasoning,
            alternatives=alternatives,
            estimated_cost=estimated_cost,
            estimated_latency_ms=selected_model.avg_latency_ms
        )
        
        # Update statistics
        self.total_routes += 1
        self.route_counts[selected_model.model_id] = self.route_counts.get(selected_model.model_id, 0) + 1
        self.strategy_counts[strategy.value] = self.strategy_counts.get(strategy.value, 0) + 1
        
        logger.info(f"Routed to {selected_model.model_id} ({strategy.value}): {reasoning}")
        
        return decision
    
    async def route_and_execute(
        self,
        messages: List[Message],
        strategy: RoutingStrategy = RoutingStrategy.BALANCED,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ProviderResponse:
        """
        Route and execute in one call
        
        Args:
            messages: Conversation messages
            strategy: Routing strategy
            temperature: Model temperature
            max_tokens: Max output tokens
            **kwargs: Additional routing parameters
        
        Returns:
            ProviderResponse from selected model
        """
        # Route to model
        decision = self.route(messages, strategy, **kwargs)
        
        # Get provider
        provider = ProviderFactory.get_provider_for_model(decision.selected_model)
        
        # Execute
        response = await provider.complete(
            messages,
            decision.selected_model,
            temperature,
            max_tokens
        )
        
        # Add routing metadata to response
        response.metadata["routing_decision"] = decision.to_dict()
        
        return response
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get routing statistics"""
        return {
            "total_routes": self.total_routes,
            "route_counts": self.route_counts,
            "strategy_counts": self.strategy_counts,
            "most_used_model": max(self.route_counts.items(), key=lambda x: x[1])[0] if self.route_counts else None
        }


# Example usage
if __name__ == "__main__":
    async def main():
        print("="*80)
        print("UNIFIED MODEL ROUTER - EXAMPLES")
        print("="*80)
        
        router = UnifiedModelRouter()
        
        # Example 1: Simple query - cost optimized
        print("\n--- Example 1: Simple query (cost optimized) ---")
        messages = [
            Message(role=MessageRole.USER, content="What is the capital of France?")
        ]
        
        decision = router.route(messages, RoutingStrategy.COST_OPTIMIZED)
        print(f"Selected: {decision.selected_model}")
        print(f"Provider: {decision.provider}")
        print(f"Reasoning: {decision.reasoning}")
        print(f"Estimated cost: ${decision.estimated_cost:.4f}")
        print(f"Alternatives: {', '.join(decision.alternatives)}")
        
        # Example 2: Complex coding task - quality optimized
        print("\n--- Example 2: Complex coding task (quality optimized) ---")
        messages = [
            Message(role=MessageRole.USER, content="""
                I need help designing a distributed system architecture for a high-throughput
                data processing pipeline. The system needs to handle 1M+ events per second,
                provide fault tolerance, and support complex transformations. Can you provide
                a detailed architecture with code examples in Python?
            """)
        ]
        
        decision = router.route(messages, RoutingStrategy.QUALITY_OPTIMIZED)
        print(f"Selected: {decision.selected_model}")
        print(f"Provider: {decision.provider}")
        print(f"Reasoning: {decision.reasoning}")
        print(f"Estimated cost: ${decision.estimated_cost:.4f}")
        
        # Example 3: Real-time chat - latency optimized
        print("\n--- Example 3: Real-time chat (latency optimized) ---")
        messages = [
            Message(role=MessageRole.USER, content="Quick question: how do I sort a list in Python?")
        ]
        
        decision = router.route(messages, RoutingStrategy.LATENCY_OPTIMIZED)
        print(f"Selected: {decision.selected_model}")
        print(f"Provider: {decision.provider}")
        print(f"Reasoning: {decision.reasoning}")
        print(f"Estimated latency: {decision.estimated_latency_ms}ms")
        
        # Example 4: Long document analysis - balanced
        print("\n--- Example 4: Long document analysis (balanced) ---")
        messages = [
            Message(role=MessageRole.USER, content="[Very long document content...] " * 100 + "Analyze this document")
        ]
        
        decision = router.route(messages, RoutingStrategy.BALANCED)
        print(f"Selected: {decision.selected_model}")
        print(f"Provider: {decision.provider}")
        print(f"Reasoning: {decision.reasoning}")
        print(f"Estimated cost: ${decision.estimated_cost:.4f}")
        
        # Example 5: Execute query with automatic routing
        print("\n--- Example 5: Route and execute ---")
        messages = [
            Message(role=MessageRole.SYSTEM, content="You are a helpful coding assistant."),
            Message(role=MessageRole.USER, content="Write a Python function to calculate fibonacci numbers")
        ]
        
        response = await router.route_and_execute(messages, RoutingStrategy.BALANCED)
        print(f"Model used: {response.model_used}")
        print(f"Provider: {response.provider.value}")
        print(f"Response: {response.content}")
        print(f"Actual cost: ${response.cost:.4f}")
        print(f"Actual latency: {response.latency_ms:.2f}ms")
        
        # Statistics
        print("\n--- Routing Statistics ---")
        stats = router.get_statistics()
        print(f"Total routes: {stats['total_routes']}")
        print(f"Most used model: {stats['most_used_model']}")
        print(f"Strategy breakdown:")
        for strategy, count in stats['strategy_counts'].items():
            print(f"  {strategy}: {count}")
    
    asyncio.run(main())

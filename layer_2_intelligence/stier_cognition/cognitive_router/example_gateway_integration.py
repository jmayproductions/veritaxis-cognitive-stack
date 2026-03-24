#!/usr/bin/env python3
"""
CognitiveRouter - Gateway Integration Example
=============================================

Demonstrates integration with S_TIER_LLM_CORE ProviderGateway
using cognitive intelligence routing.
"""

import asyncio
from typing import Optional
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.cognition.cognitive_router import (
    CognitiveRoutingEngine,
    RoutingRequest,
)
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
)


class CognitiveProviderGateway:
    """
    Enhanced Provider Gateway with cognitive routing.
    
    Replaces traditional model routing with cognitive intelligence.
    """
    
    def __init__(self):
        """Initialize cognitive gateway."""
        # Setup model registry
        self.registry = ModelRegistry()
        self.profiler = StaticProfiler()
        
        # Build model profiles
        for model_id, provider in [
            ("gpt-4o", "openai"),
            ("gpt-4o-mini", "openai"),
            ("claude-3-5-sonnet-20241022", "anthropic"),
        ]:
            profile = self.profiler.build_profile(model_id, provider)
            if profile:
                self.registry.register(profile)
        
        # Create cognitive router
        self.router = CognitiveRoutingEngine(self.registry)
    
    async def execute(self, messages: list, **kwargs):
        """
        Execute request with cognitive routing.
        
        Args:
            messages: Conversation messages
            **kwargs: Additional parameters
            
        Returns:
            Response with cognitive routing metadata
        """
        # Build routing request
        routing_request = RoutingRequest(
            messages=messages,
            weight_quality=kwargs.get("weight_quality", 0.30),
            weight_speed=kwargs.get("weight_speed", 0.25),
            weight_cost=kwargs.get("weight_cost", 0.25),
            weight_safety=kwargs.get("weight_safety", 0.20),
            max_latency_ms=kwargs.get("max_latency_ms"),
            max_cost_usd=kwargs.get("max_cost_usd"),
        )
        
        # Cognitive routing
        decision = await self.router.route(routing_request)
        
        print(f"\n🧠 Cognitive Routing Decision:")
        print(f"   Model: {decision.selected_model_id}")
        print(f"   Cognitive Mode: {decision.routing_method}")
        print(f"   Score: {decision.selection_score:.3f}")
        print(f"   Reasoning: {decision.selection_reasoning[:100]}...")
        print(f"\n   Execution Parameters:")
        print(f"     Temperature: {decision.temperature}")
        print(f"     Max Tokens: {decision.max_tokens}")
        print(f"     Streaming: {decision.streaming_enabled}")
        print(f"\n   Quality Assessment:")
        print(f"     Quality: {decision.quality_score:.3f}")
        print(f"     Speed: {decision.speed_score:.3f}")
        print(f"     Cost: {decision.cost_score:.3f}")
        print(f"     Safety: {decision.safety_score:.3f}")
        
        # In production, this would execute the actual model call
        # For demo, we return the routing decision
        return {
            "model": decision.selected_model_id,
            "temperature": decision.temperature,
            "max_tokens": decision.max_tokens,
            "streaming": decision.streaming_enabled,
            "routing_confidence": decision.routing_confidence,
            "alternatives": decision.alternative_models,
            "fallback_chain": decision.fallback_chain,
        }


async def main():
    """Demonstrate cognitive gateway integration."""
    print("=" * 80)
    print("CognitiveRouter - Gateway Integration")
    print("=" * 80)
    
    gateway = CognitiveProviderGateway()
    
    # Example 1: Code generation request
    print("\n[Example 1] Code Generation Request")
    print("-" * 80)
    
    response = await gateway.execute(
        messages=[
            {"role": "user", "content": "Write a Python function to implement quicksort"}
        ],
        weight_quality=0.50,  # Emphasize quality for code
    )
    
    # Example 2: Simple question (cost-optimized)
    print("\n\n[Example 2] Simple Question (Cost-Optimized)")
    print("-" * 80)
    
    response = await gateway.execute(
        messages=[
            {"role": "user", "content": "What is the capital of Japan?"}
        ],
        weight_cost=0.50,  # Emphasize cost
    )
    
    # Example 3: Safety-critical request
    print("\n\n[Example 3] Safety-Critical Request")
    print("-" * 80)
    
    response = await gateway.execute(
        messages=[
            {"role": "user", "content": "Provide medical advice for these symptoms"}
        ],
        weight_safety=0.60,  # Maximum safety
    )
    
    # Example 4: Latency-constrained request
    print("\n\n[Example 4] Latency-Constrained Request")
    print("-" * 80)
    
    response = await gateway.execute(
        messages=[
            {"role": "user", "content": "Classify this sentiment: 'Great product!'"}
        ],
        max_latency_ms=500.0,  # 500ms hard limit
        weight_speed=0.50,
    )
    
    # Statistics
    print("\n\n[Statistics] Gateway Performance")
    print("=" * 80)
    stats = gateway.router.get_statistics()
    print(f"Total Requests: {stats.total_requests}")
    print(f"Success Rate: {stats.successful_routes / stats.total_requests:.1%}")
    print(f"\nModel Selection:")
    for model, count in stats.model_usage_counts.items():
        print(f"  {model}: {count}")
    
    print("\n" + "=" * 80)
    print("✓ Gateway Integration Complete")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

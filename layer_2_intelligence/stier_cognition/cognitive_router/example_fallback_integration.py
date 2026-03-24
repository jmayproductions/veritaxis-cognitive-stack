#!/usr/bin/env python3
"""
CognitiveRouter - Fallback Integration Example
==============================================

Demonstrates intelligent fallback using cognitive routing.
"""

import asyncio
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
    CapabilityGraph,
)


class CognitiveFallbackSystem:
    """
    Intelligent fallback system using cognitive routing.
    
    When a model fails, uses cognitive intelligence to select
    the optimal fallback from the routing decision.
    """
    
    def __init__(self):
        """Initialize fallback system."""
        # Setup registry and router
        self.registry = ModelRegistry()
        self.profiler = StaticProfiler()
        self.graph = CapabilityGraph()
        
        for model_id, provider in [
            ("gpt-4o", "openai"),
            ("gpt-4o-mini", "openai"),
            ("claude-3-5-sonnet-20241022", "anthropic"),
        ]:
            profile = self.profiler.build_profile(model_id, provider)
            if profile:
                self.registry.register(profile)
        
        # Build capability graph
        self.graph.build_from_profiles(self.registry.get_all())
        
        self.router = CognitiveRoutingEngine(self.registry)
    
    async def execute_with_fallback(
        self,
        messages: list,
        max_attempts: int = 3
    ):
        """
        Execute request with intelligent fallback.
        
        Args:
            messages: Conversation messages
            max_attempts: Maximum retry attempts
            
        Returns:
            Response from successful execution
        """
        # Cognitive routing
        routing_request = RoutingRequest(messages=messages)
        decision = await self.router.route(routing_request)
        
        print(f"\n🧠 Cognitive Routing:")
        print(f"   Primary: {decision.selected_model_id}")
        print(f"   Fallback Chain: {decision.fallback_chain}")
        print(f"   Routing Confidence: {decision.routing_confidence:.2f}")
        
        # Try primary and fallbacks
        attempt_models = [decision.selected_model_id] + decision.fallback_chain
        
        for attempt, model_id in enumerate(attempt_models[:max_attempts], 1):
            print(f"\n🔄 Attempt {attempt}/{max_attempts}: {model_id}")
            
            try:
                # Simulate execution (would be actual model call in production)
                result = await self._simulate_execution(model_id, messages, attempt)
                
                print(f"   ✓ Success with {model_id}")
                return result
            
            except Exception as e:
                print(f"   ✗ Failed: {e}")
                
                if attempt < max_attempts:
                    # Get next fallback from capability graph
                    next_model = attempt_models[attempt] if attempt < len(attempt_models) else None
                    
                    if next_model:
                        # Check relationship
                        relationship = self._get_relationship(model_id, next_model)
                        print(f"   → Fallback strategy: {relationship}")
                else:
                    print(f"   ✗ All fallbacks exhausted")
                    raise
    
    async def _simulate_execution(self, model_id: str, messages: list, attempt: int):
        """Simulate model execution (for demo purposes)."""
        # Simulate failure for first attempt to demonstrate fallback
        if attempt == 1:
            raise Exception("Simulated primary model failure")
        
        return {
            "model": model_id,
            "response": f"Response from {model_id}",
            "attempt": attempt,
        }
    
    def _get_relationship(self, from_model: str, to_model: str) -> str:
        """Determine relationship between models."""
        # Check capability graph for relationship
        downgrades = self.graph.find_downgrades(from_model)
        alternatives = [alt[0] for alt in self.graph.find_alternatives(from_model)]
        
        if to_model in downgrades:
            return "downgrade (cheaper/faster alternative)"
        elif to_model in alternatives:
            return "alternative (similar capability, different provider)"
        else:
            return "cognitive re-selection"


async def main():
    """Demonstrate cognitive fallback."""
    print("=" * 80)
    print("CognitiveRouter - Fallback Integration")
    print("=" * 80)
    
    fallback_system = CognitiveFallbackSystem()
    
    # Example 1: Complex reasoning with fallback
    print("\n[Example 1] Complex Reasoning with Automatic Fallback")
    print("-" * 80)
    
    try:
        result = await fallback_system.execute_with_fallback(
            messages=[
                {"role": "user", "content": "Explain the theory of relativity in detail"}
            ],
            max_attempts=3
        )
        
        print(f"\n✓ Final Result:")
        print(f"   Model: {result['model']}")
        print(f"   Attempt: {result['attempt']}")
    
    except Exception as e:
        print(f"\n✗ Failed: {e}")
    
    # Example 2: Code generation with fallback
    print("\n\n[Example 2] Code Generation with Fallback")
    print("-" * 80)
    
    try:
        result = await fallback_system.execute_with_fallback(
            messages=[
                {"role": "user", "content": "Write a REST API in Python"}
            ],
            max_attempts=3
        )
        
        print(f"\n✓ Final Result:")
        print(f"   Model: {result['model']}")
        print(f"   Attempt: {result['attempt']}")
    
    except Exception as e:
        print(f"\n✗ Failed: {e}")
    
    print("\n" + "=" * 80)
    print("✓ Fallback Integration Complete")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

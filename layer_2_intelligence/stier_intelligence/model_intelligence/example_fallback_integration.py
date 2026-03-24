#!/usr/bin/env python3
"""
ModelIntelligenceCore - Fallback Integration Example
====================================================

Demonstrates intelligent fallback using capability graph.
"""

import asyncio
from typing import Optional, List
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
    IntelligentSelector,
    CapabilityGraph,
    SelectionRequest,
    TaskType,
)


class IntelligentFallbackSystem:
    """
    Intelligent fallback system using capability graph.
    
    When a model fails, intelligently selects fallback using:
    - Capability graph relationships (downgrades, alternatives)
    - Re-selection with updated constraints
    - Risk assessment
    """
    
    def __init__(self, registry: ModelRegistry):
        self.registry = registry
        self.graph = CapabilityGraph()
        self.selector = IntelligentSelector(registry)
        
        # Build capability graph
        self.graph.build_from_profiles(registry.get_all())
    
    async def get_fallback_chain(
        self,
        failed_model_id: str,
        original_request: SelectionRequest,
        max_fallbacks: int = 3,
    ) -> List[str]:
        """
        Get intelligent fallback chain when a model fails.
        
        Args:
            failed_model_id: Model that failed
            original_request: Original selection request
            max_fallbacks: Maximum number of fallbacks to return
            
        Returns:
            List of fallback model IDs in priority order
        """
        fallbacks = []
        
        # Strategy 1: Try downgrades (cheaper, faster alternatives in same family)
        print(f"\n🔍 Finding fallbacks for {failed_model_id}...")
        print("  Strategy 1: Checking downgrades...")
        
        downgrades = self.graph.find_downgrades(failed_model_id)
        if downgrades:
            print(f"    ✓ Found downgrades: {downgrades}")
            fallbacks.extend(downgrades[:max_fallbacks])
        
        # Strategy 2: Try alternatives (similar models from other providers)
        if len(fallbacks) < max_fallbacks:
            print("  Strategy 2: Checking alternatives...")
            alternatives = self.graph.find_alternatives(failed_model_id)
            if alternatives:
                alt_ids = [alt[0] for alt in alternatives]
                print(f"    ✓ Found alternatives: {alt_ids}")
                fallbacks.extend(alt_ids[:max_fallbacks - len(fallbacks)])
        
        # Strategy 3: Re-select with updated constraints
        if len(fallbacks) < max_fallbacks:
            print("  Strategy 3: Re-selecting with relaxed constraints...")
            
            # Clone request and exclude failed model
            relaxed_request = SelectionRequest(
                task_type=original_request.task_type,
                weight_quality=original_request.weight_quality,
                weight_speed=original_request.weight_speed,
                weight_cost=original_request.weight_cost,
                weight_safety=original_request.weight_safety,
                required_capabilities=original_request.required_capabilities,
                excluded_models={failed_model_id} | (original_request.excluded_models or set()),
                # Relax constraints slightly
                max_latency_ms=original_request.max_latency_ms * 1.5 if original_request.max_latency_ms else None,
                max_cost_usd=original_request.max_cost_usd * 1.5 if original_request.max_cost_usd else None,
            )
            
            result = await self.selector.select(relaxed_request)
            if result:
                print(f"    ✓ Re-selected: {result.selected_model_id}")
                if result.selected_model_id not in fallbacks:
                    fallbacks.append(result.selected_model_id)
        
        print(f"  → Final fallback chain: {fallbacks}")
        return fallbacks[:max_fallbacks]
    
    async def execute_with_fallback(
        self,
        request: SelectionRequest,
        execution_fn,
        max_retries: int = 3,
    ):
        """
        Execute request with intelligent fallback.
        
        Args:
            request: Selection request
            execution_fn: Async function to execute (model_id) -> result
            max_retries: Maximum retry attempts
            
        Returns:
            Result from successful execution
        """
        # Initial selection
        result = await self.selector.select(request)
        if not result:
            raise ValueError("No model selected")
        
        model_id = result.selected_model_id
        
        # Try execution with fallback chain
        for attempt in range(max_retries):
            try:
                print(f"\n🔄 Attempt {attempt + 1}/{max_retries}: {model_id}")
                response = await execution_fn(model_id)
                print(f"  ✓ Success with {model_id}")
                return response
            
            except Exception as e:
                print(f"  ✗ Failed with {model_id}: {e}")
                
                if attempt < max_retries - 1:
                    # Get fallback chain
                    fallbacks = await self.get_fallback_chain(model_id, request, max_fallbacks=1)
                    
                    if fallbacks:
                        model_id = fallbacks[0]
                    else:
                        raise ValueError("No fallback available")
                else:
                    raise


async def main():
    """Demonstrate intelligent fallback."""
    print("=" * 80)
    print("ModelIntelligenceCore - Fallback Integration")
    print("=" * 80)
    
    # Initialize registry
    registry = ModelRegistry()
    profiler = StaticProfiler()
    
    for model_id, provider in [
        ("gpt-4o", "openai"),
        ("gpt-4o-mini", "openai"),
        ("claude-3-5-sonnet-20241022", "anthropic"),
    ]:
        profile = profiler.build_profile(model_id, provider)
        if profile:
            registry.register(profile)
    
    print(f"✓ Registered {registry.count()} models\n")
    
    # Create fallback system
    fallback_system = IntelligentFallbackSystem(registry)
    
    # Example 1: Get fallback chain for gpt-4o
    print("[Example 1] Fallback Chain for gpt-4o")
    print("-" * 80)
    
    request = SelectionRequest(
        task_type=TaskType.CODE_GENERATION,
        weight_quality=0.4,
        weight_speed=0.3,
        weight_cost=0.2,
        weight_safety=0.1,
    )
    
    fallbacks = await fallback_system.get_fallback_chain("gpt-4o", request)
    print()
    
    # Example 2: Get fallback chain for claude
    print("\n[Example 2] Fallback Chain for claude-3-5-sonnet-20241022")
    print("-" * 80)
    
    fallbacks = await fallback_system.get_fallback_chain(
        "claude-3-5-sonnet-20241022",
        request
    )
    print()
    
    # Example 3: Execute with fallback (simulated)
    print("\n[Example 3] Execute with Automatic Fallback")
    print("-" * 80)
    
    async def mock_execution(model_id: str):
        """Mock execution that fails for first model."""
        if model_id == "gpt-4o":
            raise Exception("Simulated failure")
        return f"Success response from {model_id}"
    
    try:
        response = await fallback_system.execute_with_fallback(
            request,
            mock_execution,
            max_retries=3
        )
        print(f"\n✓ Final result: {response}")
    except Exception as e:
        print(f"\n✗ All fallbacks exhausted: {e}")
    
    print("\n" + "=" * 80)
    print("✓ Fallback Demonstration Complete")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

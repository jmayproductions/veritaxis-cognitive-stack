#!/usr/bin/env python3
"""
ModelIntelligenceCore - Gateway Integration Example
===================================================

Demonstrates integration with S_TIER_LLM_CORE ProviderGateway.
"""

import asyncio
from typing import Optional
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.providers import (
    ProviderGateway,
    GatewayConfig,
    GatewayRequest,
    RoutingStrategy,
)
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
    IntelligentSelector,
    SelectionRequest,
    TaskType,
)


class IntelligentGateway(ProviderGateway):
    """
    Enhanced ProviderGateway with intelligent model selection.
    
    Overrides routing logic to use ModelIntelligenceCore instead of
    simple rule-based routing.
    """
    
    def __init__(self, config: Optional[GatewayConfig] = None):
        super().__init__(config or GatewayConfig())
        
        # Initialize model intelligence
        self.registry = ModelRegistry()
        self.profiler = StaticProfiler()
        self.selector = IntelligentSelector(self.registry)
        
        # Build profiles for available models
        self._initialize_intelligence()
    
    def _initialize_intelligence(self):
        """Build intelligence profiles for all available models."""
        known_models = [
            ("gpt-4o", "openai"),
            ("gpt-4o-mini", "openai"),
            ("claude-3-5-sonnet-20241022", "anthropic"),
        ]
        
        for model_id, provider in known_models:
            profile = self.profiler.build_profile(model_id, provider)
            if profile:
                self.registry.register(profile)
                print(f"✓ Intelligence profile built: {model_id}")
    
    async def route_request_intelligently(
        self,
        request: GatewayRequest
    ) -> str:
        """
        Intelligent routing using ModelIntelligenceCore.
        
        Replaces simple routing with multi-dimensional semantic selection.
        """
        # Convert GatewayRequest to SelectionRequest
        task_type = self._infer_task_type(request)
        
        selection_request = SelectionRequest(
            task_type=task_type,
            weight_quality=0.30,
            weight_speed=0.30,
            weight_cost=0.25,
            weight_safety=0.15,
            max_latency_ms=self.config.timeout * 1000 if self.config.timeout else None,
            required_capabilities=set(request.required_capabilities) if hasattr(request, 'required_capabilities') else set(),
        )
        
        # Intelligent selection
        result = await self.selector.select(selection_request)
        
        if result:
            print(f"🎯 Intelligent Selection:")
            print(f"   Model: {result.selected_model_id}")
            print(f"   Score: {result.selection_score:.3f}")
            print(f"   Reasoning: {result.reasoning[:80]}...")
            return result.selected_model_id
        else:
            # Fallback to default routing
            print("⚠️  No intelligent match, using default routing")
            return self.config.default_model
    
    def _infer_task_type(self, request: GatewayRequest) -> TaskType:
        """
        Infer task type from request characteristics.
        
        In production, this would use NLP/pattern matching on messages.
        """
        # Check for explicit task type hint
        if hasattr(request, 'task_type') and request.task_type:
            try:
                return TaskType(request.task_type)
            except ValueError:
                pass
        
        # Analyze messages for keywords
        if request.messages:
            last_message = request.messages[-1].get('content', '').lower()
            
            if any(kw in last_message for kw in ['code', 'function', 'implement', 'debug']):
                return TaskType.CODE_GENERATION
            elif any(kw in last_message for kw in ['explain', 'analyze', 'why']):
                return TaskType.ANALYSIS
            elif any(kw in last_message for kw in ['summarize', 'summary']):
                return TaskType.SUMMARIZATION
            elif any(kw in last_message for kw in ['classify', 'categorize']):
                return TaskType.CLASSIFICATION
        
        # Default to chat
        return TaskType.CHAT


async def main():
    """Demonstrate intelligent gateway."""
    print("=" * 80)
    print("ModelIntelligenceCore - Gateway Integration")
    print("=" * 80)
    print()
    
    # Create intelligent gateway
    gateway = IntelligentGateway()
    print()
    
    # Example 1: Code generation request
    print("[Example 1] Code Generation Request")
    print("-" * 80)
    request = GatewayRequest(
        messages=[
            {"role": "user", "content": "Write a Python function to calculate fibonacci numbers"}
        ],
        task_type="code_generation",
    )
    model = await gateway.route_request_intelligently(request)
    print()
    
    # Example 2: Chat request
    print("[Example 2] Chat Request")
    print("-" * 80)
    request = GatewayRequest(
        messages=[
            {"role": "user", "content": "What's the weather like today?"}
        ],
    )
    model = await gateway.route_request_intelligently(request)
    print()
    
    # Example 3: Analysis request
    print("[Example 3] Analysis Request")
    print("-" * 80)
    request = GatewayRequest(
        messages=[
            {"role": "user", "content": "Analyze the trade-offs between microservices and monolithic architecture"}
        ],
        task_type="analysis",
    )
    model = await gateway.route_request_intelligently(request)
    print()
    
    print("=" * 80)
    print("✓ Integration Demonstration Complete")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

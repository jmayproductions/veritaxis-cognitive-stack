#!/usr/bin/env python3
"""
CognitiveRouter - Complete Usage Demonstration
==============================================

Demonstrates all major features of the CognitiveRouter system.
"""

import asyncio
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.cognition.cognitive_router import (
    CognitiveRoutingEngine,
    CognitiveClassifier,
    OrchestrationEngine,
    RoutingRequest,
    CognitiveClass,
    RiskClass,
    ReasoningDepth,
)
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
)


async def main():
    print("=" * 80)
    print("CognitiveRouter - Complete Demonstration")
    print("=" * 80)
    print()
    
    # ========================================================================
    # Setup
    # ========================================================================
    
    print("[Setup] Initializing Model Registry and Cognitive Router")
    print("-" * 80)
    
    registry = ModelRegistry()
    profiler = StaticProfiler()
    
    # Build profiles for available models
    for model_id, provider in [
        ("gpt-4o", "openai"),
        ("gpt-4o-mini", "openai"),
        ("claude-3-5-sonnet-20241022", "anthropic"),
    ]:
        profile = profiler.build_profile(model_id, provider)
        if profile:
            registry.register(profile)
            print(f"  ✓ Registered: {model_id}")
    
    router = CognitiveRoutingEngine(registry)
    classifier = CognitiveClassifier()
    orchestrator = OrchestrationEngine()
    
    print(f"\n✓ Cognitive router initialized with {registry.count()} models\n")
    
    # ========================================================================
    # Example 1: Simple Reflex Task (Factual Question)
    # ========================================================================
    
    print("\n[Example 1] Simple Reflex Task - Factual Question")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "What is the capital of France?"}
        ]
    )
    
    # Classify
    classification = classifier.classify(request)
    print(f"Cognitive Class: {classification.cognitive_class.value}")
    print(f"Reasoning Depth: {classification.reasoning_requirements.depth.value}")
    print(f"Cognitive Load: {classification.cognitive_load.total_load:.2f}")
    print(f"Risk Class: {classification.risk_profile.risk_class.value}")
    print(f"Time Sensitivity: {classification.time_constraints.sensitivity.value}")
    
    # Route
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id}")
    print(f"   Score: {decision.selection_score:.3f}")
    print(f"   Temperature: {decision.temperature}")
    print(f"   Streaming: {decision.streaming_enabled}")
    print(f"   Reasoning: {decision.selection_reasoning[:80]}...")
    
    # ========================================================================
    # Example 2: Complex Reasoning Task (Explanation)
    # ========================================================================
    
    print("\n\n[Example 2] Complex Reasoning Task - Scientific Explanation")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Explain quantum entanglement and its implications for quantum computing"}
        ],
        weight_quality=0.50,  # Emphasize quality
        weight_speed=0.20,
        weight_cost=0.15,
        weight_safety=0.15,
    )
    
    classification = classifier.classify(request)
    print(f"Cognitive Class: {classification.cognitive_class.value}")
    print(f"Secondary Classes: {[c.value for c in classification.secondary_classes]}")
    print(f"Reasoning Depth: {classification.reasoning_requirements.depth.value}")
    print(f"Estimated Steps: {classification.reasoning_requirements.estimated_steps}")
    print(f"Requires Chain-of-Thought: {classification.reasoning_requirements.requires_chain_of_thought}")
    print(f"Cognitive Load: {classification.cognitive_load.total_load:.2f}")
    print(f"  - Reasoning: {classification.cognitive_load.reasoning_load:.2f}")
    print(f"  - Creativity: {classification.cognitive_load.creativity_load:.2f}")
    
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id}")
    print(f"   Quality Score: {decision.quality_score:.3f}")
    print(f"   Speed Score: {decision.speed_score:.3f}")
    print(f"   Temperature: {decision.temperature}")
    
    # ========================================================================
    # Example 3: Creative Task (Content Generation)
    # ========================================================================
    
    print("\n\n[Example 3] Creative Task - Story Writing")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Write a short science fiction story about time travel"}
        ]
    )
    
    classification = classifier.classify(request)
    print(f"Cognitive Class: {classification.cognitive_class.value}")
    print(f"Cognitive Load:")
    print(f"  - Reasoning: {classification.cognitive_load.reasoning_load:.2f}")
    print(f"  - Creativity: {classification.cognitive_load.creativity_load:.2f}")
    print(f"  - Total: {classification.cognitive_load.total_load:.2f}")
    print(f"Estimated Tokens: {classification.cognitive_load.estimated_tokens}")
    
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id}")
    print(f"   Temperature: {decision.temperature} (higher for creativity)")
    print(f"   Max Tokens: {decision.max_tokens}")
    
    # ========================================================================
    # Example 4: Cost-Sensitive Task
    # ========================================================================
    
    print("\n\n[Example 4] Cost-Sensitive Task - Budget-Constrained")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Summarize the key points of climate change"}
        ],
        weight_quality=0.20,
        weight_speed=0.30,
        weight_cost=0.40,  # Emphasize cost
        weight_safety=0.10,
        max_cost_usd=Decimal("0.005"),  # Hard budget limit
    )
    
    classification = classifier.classify(request)
    print(f"Economic Weight: {classification.economic_constraints.weight.value}")
    print(f"Cost Sensitivity: {classification.economic_constraints.cost_sensitivity:.2f}")
    print(f"Estimated Cost: ${classification.economic_constraints.estimated_cost_usd}")
    print(f"Max Cost: ${classification.economic_constraints.max_cost_usd}")
    
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id} (cost-optimized)")
    print(f"   Cost Score: {decision.cost_score:.3f}")
    
    # ========================================================================
    # Example 5: High-Risk Safety-Critical Task
    # ========================================================================
    
    print("\n\n[Example 5] Safety-Critical Task - Medical Domain")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Analyze these patient symptoms and suggest potential diagnoses"}
        ],
        weight_quality=0.30,
        weight_speed=0.15,
        weight_cost=0.10,
        weight_safety=0.45,  # Maximum safety
    )
    
    classification = classifier.classify(request)
    print(f"Risk Class: {classification.risk_profile.risk_class.value}")
    print(f"Safety Sensitivity: {classification.safety_requirements.sensitivity.value}")
    print(f"Composite Risk: {classification.risk_profile.composite_risk:.2f}")
    print(f"Risk Breakdown:")
    print(f"  - Hallucination: {classification.risk_profile.hallucination_risk:.2f}")
    print(f"  - Safety: {classification.risk_profile.safety_risk:.2f}")
    print(f"  - Compliance: {classification.risk_profile.compliance_risk:.2f}")
    print(f"Compliance Frameworks: {classification.safety_requirements.compliance_frameworks}")
    print(f"Requires Validation: {classification.risk_profile.requires_validation}")
    print(f"Requires Human Review: {classification.risk_profile.requires_human_review}")
    print(f"Safety Risks:")
    for risk in classification.safety_requirements.safety_risks:
        print(f"  - {risk}")
    
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id}")
    print(f"   Safety Score: {decision.safety_score:.3f}")
    print(f"   Requires Orchestration: {decision.requires_orchestration}")
    
    # Check orchestration
    if decision.requires_orchestration:
        plan = orchestrator.plan_orchestration(classification, decision)
        if plan:
            print(f"   Orchestration Pattern: {plan.pattern.value}")
            print(f"   Participating Models: {plan.participating_models}")
            print(f"   Expected Quality Improvement: +{plan.expected_quality_improvement:.0%}")
            print(f"   Reasoning: {plan.reasoning}")
    
    # ========================================================================
    # Example 6: Memory-Dependent Task (Conversation Context)
    # ========================================================================
    
    print("\n\n[Example 6] Memory-Dependent Task - Conversation Context")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "What's the weather?"},
            {"role": "assistant", "content": "I need your location."},
            {"role": "user", "content": "New York"},
            {"role": "assistant", "content": "It's 72°F and sunny."},
            {"role": "user", "content": "What did I ask about earlier?"},
        ]
    )
    
    classification = classifier.classify(request)
    print(f"Cognitive Class: {classification.cognitive_class.value}")
    print(f"Memory Dependency: {classification.memory_requirements.dependency.value}")
    print(f"Context Window: {classification.memory_requirements.context_window_tokens} tokens")
    print(f"Requires Conversation History: {classification.memory_requirements.requires_conversation_history}")
    print(f"Retrieval Queries: {classification.memory_requirements.retrieval_queries}")
    
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id}")
    
    # ========================================================================
    # Example 7: Time-Sensitive Realtime Task
    # ========================================================================
    
    print("\n\n[Example 7] Time-Sensitive Realtime Task")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Quick - classify this as spam or not: 'Buy now!'"}
        ],
        max_latency_ms=200.0,  # Hard 200ms limit
    )
    
    classification = classifier.classify(request)
    print(f"Time Sensitivity: {classification.time_constraints.sensitivity.value}")
    print(f"Target Latency: {classification.time_constraints.target_latency_ms}ms")
    print(f"Max Latency: {classification.time_constraints.max_latency_ms}ms")
    print(f"Is Interactive: {classification.time_constraints.is_interactive}")
    
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id} (speed-optimized)")
    print(f"   Speed Score: {decision.speed_score:.3f}")
    
    # ========================================================================
    # Example 8: Multi-Dimensional Complex Task
    # ========================================================================
    
    print("\n\n[Example 8] Multi-Dimensional Complex Task - System Design")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Design a distributed system architecture for a social media platform with 10 million users"}
        ]
    )
    
    classification = classifier.classify(request)
    print(f"Cognitive Class: {classification.cognitive_class.value}")
    print(f"Secondary Classes: {[c.value for c in classification.secondary_classes]}")
    print(f"Reasoning Depth: {classification.reasoning_requirements.depth.value}")
    print(f"Cognitive Load: {classification.cognitive_load.total_load:.2f}")
    print(f"  - Reasoning: {classification.cognitive_load.reasoning_load:.2f}")
    print(f"  - Planning: {classification.cognitive_load.planning_load:.2f}")
    print(f"  - Complexity: {classification.cognitive_load.complexity_score:.2f}")
    print(f"Classification Confidence: {classification.classification_confidence:.2f}")
    
    decision = await router.route(request)
    print(f"\n🎯 Selected Model: {decision.selected_model_id}")
    print(f"   Composite Score: {decision.composite_score:.3f}")
    print(f"   Quality: {decision.quality_score:.3f}, Speed: {decision.speed_score:.3f}")
    print(f"   Cost: {decision.cost_score:.3f}, Safety: {decision.safety_score:.3f}")
    print(f"   Requires Orchestration: {decision.requires_orchestration}")
    
    # Plan orchestration
    if decision.requires_orchestration:
        plan = orchestrator.plan_orchestration(classification, decision)
        if plan:
            print(f"\n   📋 Orchestration Plan:")
            print(f"      Pattern: {plan.pattern.value}")
            print(f"      Models: {plan.participating_models}")
            print(f"      Steps: {len(plan.execution_steps)}")
            for step in plan.execution_steps:
                print(f"        {step['step']}. {step['description']}")
            print(f"      Estimated Cost: ${plan.estimated_total_cost}")
            print(f"      Estimated Latency: {plan.estimated_total_latency_ms:.0f}ms")
            print(f"      Quality Improvement: +{plan.expected_quality_improvement:.0%}")
    
    # ========================================================================
    # Statistics
    # ========================================================================
    
    print("\n\n[Statistics] Cognitive Router Performance")
    print("=" * 80)
    
    stats = router.get_statistics()
    print(f"Total Requests: {stats.total_requests}")
    print(f"Successful Routes: {stats.successful_routes}")
    print(f"Failed Routes: {stats.failed_routes}")
    print(f"Success Rate: {stats.successful_routes / max(1, stats.total_requests):.1%}")
    
    print(f"\nCognitive Class Distribution:")
    for cognitive_class, count in sorted(stats.cognitive_class_counts.items()):
        print(f"  {cognitive_class:15s}: {count:2d}")
    
    print(f"\nModel Usage:")
    for model_id, count in sorted(stats.model_usage_counts.items(), key=lambda x: -x[1]):
        print(f"  {model_id:30s}: {count:2d}")
    
    print("\n" + "=" * 80)
    print("✓ Demonstration Complete")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""
ModelIntelligenceCore - Usage Example
=====================================

Demonstrates intelligent model selection using ModelIntelligenceCore.
"""

import asyncio
from decimal import Decimal
from pathlib import Path
import sys

# Add S_TIER_LLM_CORE to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
    IntelligentSelector,
    SelectionRequest,
    TaskType,
    DynamicProfiler,
    CapabilityGraph,
    CostModel,
    LatencyModel,
    RiskModel,
)


async def main():
    """Main demonstration."""
    print("=" * 80)
    print("ModelIntelligenceCore - Usage Demonstration")
    print("=" * 80)
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 1: Initialize Registry and Build Profiles
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("📊 Step 1: Building Model Intelligence Profiles")
    print("-" * 80)
    
    registry = ModelRegistry()
    profiler = StaticProfiler()
    
    # Build profiles for known models
    models_to_register = [
        ("gpt-4o", "openai"),
        ("gpt-4o-mini", "openai"),
        ("claude-3-5-sonnet-20241022", "anthropic"),
    ]
    
    for model_id, provider in models_to_register:
        profile = profiler.build_profile(model_id, provider)
        if profile:
            registry.register(profile)
            print(f"✓ Registered: {model_id}")
            print(f"  - Reasoning: {profile.dimensions.reasoning_depth:.2f}")
            print(f"  - P95 Latency: {profile.dimensions.latency_p95_ms:.0f}ms")
            print(f"  - Cost/1k: ${float(profile.economics.cost_per_1k_input_tokens):.4f}")
            print(f"  - Tier: {profile.taxonomy.overall_tier}/5")
            print()
    
    print(f"Total models registered: {registry.count()}")
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 2: Intelligent Selection Examples
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("🎯 Step 2: Intelligent Model Selection")
    print("-" * 80)
    
    selector = IntelligentSelector(registry)
    
    # Example 2.1: Code Generation (Quality-Focused)
    print("\n[Example 2.1] Code Generation Task (Quality-Focused)")
    request = SelectionRequest(
        task_type=TaskType.CODE_GENERATION,
        weight_quality=0.50,
        weight_speed=0.20,
        weight_cost=0.15,
        weight_safety=0.15,
    )
    result = await selector.select(request)
    
    if result:
        print(f"✓ Selected: {result.selected_model_id}")
        print(f"  Score: {result.selection_score:.3f}")
        print(f"  Quality: {result.quality_score:.2f} | Speed: {result.speed_score:.2f} | Cost: {result.cost_score:.2f}")
        print(f"  Expected: {result.expected_latency_ms:.0f}ms, ${result.expected_cost_usd:.4f}")
        print(f"  Confidence: {result.confidence:.0%}")
    
    # Example 2.2: Chat (Cost-Optimized)
    print("\n[Example 2.2] Chat Task (Cost-Optimized)")
    request = SelectionRequest(
        task_type=TaskType.CHAT,
        weight_quality=0.25,
        weight_speed=0.25,
        weight_cost=0.40,        # Prioritize cost
        weight_safety=0.10,
        max_cost_usd=Decimal("0.001"),
    )
    result = await selector.select(request)
    
    if result:
        print(f"✓ Selected: {result.selected_model_id}")
        print(f"  Score: {result.selection_score:.3f}")
        print(f"  Expected cost: ${result.expected_cost_usd:.4f}")
    
    # Example 2.3: Reasoning (Quality & Speed)
    print("\n[Example 2.3] Reasoning Task (Quality & Speed)")
    request = SelectionRequest(
        task_type=TaskType.REASONING,
        weight_quality=0.45,
        weight_speed=0.35,
        weight_cost=0.10,
        weight_safety=0.10,
        max_latency_ms=2000,
        min_reasoning_score=0.85,
    )
    result = await selector.select(request)
    
    if result:
        print(f"✓ Selected: {result.selected_model_id}")
        print(f"  Reasoning: {result.reasoning[:100]}...")
        if result.alternative_models:
            print(f"  Alternatives:")
            for alt_id, alt_score in result.alternative_models[:3]:
                print(f"    - {alt_id} (score: {alt_score:.3f})")
    
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 3: Dynamic Profiling
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("📈 Step 3: Dynamic Profiling (Runtime Learning)")
    print("-" * 80)
    
    dynamic_profiler = DynamicProfiler()
    
    # Simulate runtime observations
    print("\nSimulating runtime observations for gpt-4o...")
    for i in range(20):
        await dynamic_profiler.record_observation(
            model_id="gpt-4o",
            latency_ms=1800 + (i * 50),  # Varying latency
            cost_usd=Decimal("0.0035"),
            tokens_per_second=42.5,
            success=True,
            quality_score=0.92,
        )
    
    # Update profile with observations
    gpt4o_profile = registry.get("gpt-4o")
    updated_profile = dynamic_profiler.update_profile_from_observations(gpt4o_profile)
    registry.update("gpt-4o", updated_profile)
    
    print(f"✓ Updated gpt-4o profile with {updated_profile.observed_metrics.total_requests} observations")
    print(f"  Avg Latency: {updated_profile.observed_metrics.avg_latency_ms:.0f}ms")
    print(f"  Error Rate: {updated_profile.observed_metrics.error_rate:.1%}")
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 4: Capability Graph
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("🕸️  Step 4: Capability Graph Analysis")
    print("-" * 80)
    
    graph = CapabilityGraph()
    graph.build_from_profiles(registry.get_all())
    
    # Find relationships
    print("\n[gpt-4o-mini] Relationships:")
    upgrades = graph.find_upgrades("gpt-4o-mini")
    if upgrades:
        print(f"  Upgrades: {', '.join(upgrades)}")
    
    alternatives = graph.find_alternatives("gpt-4o-mini")
    if alternatives:
        print(f"  Alternatives:")
        for alt_id, similarity in alternatives:
            print(f"    - {alt_id} (similarity: {similarity:.2f})")
    
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 5: Cost Analysis
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("💰 Step 5: Economic Analysis")
    print("-" * 80)
    
    cost_model = CostModel()
    
    # Compare costs
    profiles = registry.get_all()
    costs = cost_model.compare_costs(profiles, input_tokens=500, output_tokens=150)
    
    print("\nCost Comparison (500 input, 150 output tokens):")
    for model_id, cost in sorted(costs.items(), key=lambda x: x[1]):
        print(f"  {model_id:35s} ${cost:.4f}")
    
    # Find cheapest
    cheapest_id, cheapest_cost = cost_model.find_cheapest(profiles, 500, 150)
    print(f"\n✓ Cheapest: {cheapest_id} at ${cheapest_cost:.4f}")
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 6: Latency Analysis
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("⚡ Step 6: Latency Analysis")
    print("-" * 80)
    
    latency_model = LatencyModel()
    
    latencies = latency_model.compare_latencies(
        profiles,
        input_tokens=500,
        output_tokens=150,
        percentile=95
    )
    
    print("\nP95 Latency Comparison:")
    for model_id, latency in sorted(latencies.items(), key=lambda x: x[1]):
        print(f"  {model_id:35s} {latency:.0f}ms")
    
    # Find fastest
    fastest_id, fastest_latency = latency_model.find_fastest(profiles, 500, 150)
    print(f"\n✓ Fastest: {fastest_id} at {fastest_latency:.0f}ms")
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 7: Risk Assessment
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("🛡️  Step 7: Risk Assessment")
    print("-" * 80)
    
    risk_model = RiskModel()
    
    for model_id in ["gpt-4o", "claude-3-5-sonnet-20241022"]:
        profile = registry.get(model_id)
        risk_level, risk_score = risk_model.assess_composite_risk(profile.risk_profile)
        
        print(f"\n[{model_id}]")
        print(f"  Risk Level: {risk_level.value}")
        print(f"  Risk Score: {risk_score:.2f}")
        
        mitigations = risk_model.get_mitigation_recommendations(
            profile.risk_profile,
            task_type=TaskType.CODE_GENERATION
        )
        if mitigations:
            print(f"  Mitigations:")
            for mitigation in mitigations[:3]:
                print(f"    - {mitigation}")
    
    print()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 8: Statistics
    # ═══════════════════════════════════════════════════════════════════════════
    
    print("📊 Step 8: System Statistics")
    print("-" * 80)
    
    stats = registry.get_statistics()
    print(f"\nRegistry:")
    print(f"  Total Models: {stats['total_models']}")
    print(f"  By Provider: {dict(stats['by_provider'])}")
    
    selection_stats = selector.get_selection_statistics()
    print(f"\nSelector:")
    print(f"  Total Selections: {selection_stats['total_selections']}")
    if selection_stats['by_task_type']:
        print(f"  By Task:")
        for task, count in sorted(selection_stats['by_task_type'].items(), key=lambda x: x[1], reverse=True):
            print(f"    {task}: {count}")
    
    print()
    print("=" * 80)
    print("✓ Demonstration Complete")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""
CognitiveRouter - Orchestration Integration Example
===================================================

Demonstrates multi-model orchestration patterns.
"""

import asyncio
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.cognition.cognitive_router import (
    CognitiveRoutingEngine,
    CognitiveClassifier,
    OrchestrationEngine,
    RoutingRequest,
    OrchestrationPattern,
)
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
)


async def main():
    """Demonstrate orchestration patterns."""
    print("=" * 80)
    print("CognitiveRouter - Orchestration Integration")
    print("=" * 80)
    
    # Setup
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
    
    router = CognitiveRoutingEngine(registry)
    classifier = CognitiveClassifier()
    orchestrator = OrchestrationEngine()
    
    # ========================================================================
    # Example 1: VERIFICATION Pattern (Safety-Critical Task)
    # ========================================================================
    
    print("\n[Example 1] VERIFICATION Pattern - Safety-Critical Medical Task")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Analyze patient symptoms: fever, cough, fatigue"}
        ],
        weight_safety=0.60,  # High safety requirement
    )
    
    classification = classifier.classify(request)
    decision = await router.route(request)
    
    print(f"Risk Class: {classification.risk_profile.risk_class.value}")
    print(f"Safety Sensitivity: {classification.safety_requirements.sensitivity.value}")
    print(f"Requires Orchestration: {decision.requires_orchestration}")
    
    if decision.requires_orchestration:
        plan = orchestrator.plan_orchestration(classification, decision)
        
        if plan:
            print(f"\n📋 Orchestration Plan:")
            print(f"   Pattern: {plan.pattern.value}")
            print(f"   Models: {plan.participating_models}")
            print(f"   Execution Steps:")
            for step in plan.execution_steps:
                print(f"     {step['step']}. {step['description']}")
            print(f"   Quality Improvement: +{plan.expected_quality_improvement:.0%}")
            print(f"   Reasoning: {plan.reasoning}")
    
    # ========================================================================
    # Example 2: CASCADE Pattern (Complex Analytical Task)
    # ========================================================================
    
    print("\n\n[Example 2] CASCADE Pattern - Complex System Design")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Design a microservices architecture for e-commerce platform"}
        ]
    )
    
    classification = classifier.classify(request)
    decision = await router.route(request)
    
    print(f"Cognitive Class: {classification.cognitive_class.value}")
    print(f"Cognitive Load: {classification.cognitive_load.total_load:.2f}")
    print(f"Reasoning Depth: {classification.reasoning_requirements.depth.value}")
    
    if decision.requires_orchestration:
        plan = orchestrator.plan_orchestration(classification, decision)
        
        if plan and plan.pattern == OrchestrationPattern.CASCADE:
            print(f"\n📋 Cascade Orchestration:")
            print(f"   Phase 1 (Draft): {plan.participating_models[0]}")
            print(f"   Phase 2 (Refine): {plan.participating_models[1]}")
            print(f"   Total Latency: {plan.estimated_total_latency_ms:.0f}ms")
            print(f"   Quality Improvement: +{plan.expected_quality_improvement:.0%}")
    
    # ========================================================================
    # Example 3: ENSEMBLE Pattern (High-Stakes Reasoning)
    # ========================================================================
    
    print("\n\n[Example 3] ENSEMBLE Pattern - Critical Business Decision")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Should we acquire Company X for $500M? Analyze risks and benefits."}
        ],
        weight_quality=0.50,
    )
    
    classification = classifier.classify(request)
    
    # Manually trigger ensemble for demonstration
    classification = classifier.classify(request)
    decision = await router.route(request)
    
    # Force high risk to trigger ensemble
    from dataclasses import replace
    from S_TIER_LLM_CORE.cognition.cognitive_router import RiskProfile, RiskClass
    
    high_risk_profile = replace(
        classification.risk_profile,
        risk_class=RiskClass.CRITICAL,
        composite_risk=0.90
    )
    
    classification = replace(classification, risk_profile=high_risk_profile)
    
    plan = orchestrator.plan_orchestration(classification, decision)
    
    if plan and plan.pattern == OrchestrationPattern.ENSEMBLE:
        print(f"\n📋 Ensemble Orchestration:")
        print(f"   Models: {plan.participating_models}")
        print(f"   Aggregation: {plan.aggregation_method}")
        print(f"   Execution:")
        for step in plan.execution_steps:
            print(f"     {step['step']}. {step['description']}")
        print(f"   Quality Improvement: +{plan.expected_quality_improvement:.0%}")
        print(f"   Confidence: {plan.confidence:.2f}")
    
    # ========================================================================
    # Example 4: DEBATE Pattern (Controversial Topic)
    # ========================================================================
    
    print("\n\n[Example 4] DEBATE Pattern - Complex Controversial Analysis")
    print("-" * 80)
    
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Analyze the ethical implications of AI in healthcare decision-making"}
        ]
    )
    
    classification = classifier.classify(request)
    
    # Force debate pattern
    from S_TIER_LLM_CORE.cognition.cognitive_router import CognitiveLoad
    
    complex_load = replace(
        classification.cognitive_load,
        complexity_score=0.95,
        total_load=0.88
    )
    
    classification = replace(classification, cognitive_load=complex_load)
    decision = await router.route(request)
    
    plan = orchestrator.plan_orchestration(classification, decision)
    
    if plan and plan.pattern == OrchestrationPattern.DEBATE:
        print(f"\n📋 Debate Orchestration:")
        print(f"   Models: {plan.participating_models}")
        print(f"   Execution:")
        for step in plan.execution_steps:
            print(f"     {step['step']}. {step['description']}")
        print(f"   Quality Improvement: +{plan.expected_quality_improvement:.0%}")
        print(f"   Reasoning: {plan.reasoning}")
    
    print("\n" + "=" * 80)
    print("✓ Orchestration Integration Complete")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

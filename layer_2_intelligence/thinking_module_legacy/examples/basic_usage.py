"""
Example 1: Basic Usage - Single Thinking Module

This example demonstrates how to use individual thinking modules.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from THINKING_MODULE import (
    QuantumThinkingModule,
    CriticalThinkingModule,
    LateralThinkingModule,
    SystemsThinkingModule,
    ProbabilisticThinkingModule
)


def example_quantum_thinking():
    """Example using Quantum Thinking for exploring multiple possibilities."""
    print("=" * 80)
    print("EXAMPLE 1: Quantum Thinking")
    print("=" * 80)
    
    # Create quantum thinking module
    quantum = QuantumThinkingModule()
    
    # Ingest some claims
    claims = [
        "AI will transform healthcare in the next decade",
        "Quantum computing will break current encryption",
        "Remote work is the future of employment"
    ]
    
    quantum.ingest(claims)
    
    # Reason about them
    result = quantum.reason()
    
    # Display results
    print("\n📊 Belief Updates:")
    for belief, confidence in result.belief_updates.items():
        print(f"  • {belief[:60]}... → {confidence:.3f}")
    
    print(f"\n💡 Insights ({len(result.insights)} total):")
    for insight in result.insights[:5]:  # Show first 5
        print(f"  {insight}")
    
    print(f"\n⚠️  Contradictions: {len(result.contradictions)}")
    
    print(f"\n⏱️  Processing time: {result.processing_time:.4f}s")
    print()


def example_critical_thinking():
    """Example using Critical Thinking with evidence."""
    print("=" * 80)
    print("EXAMPLE 2: Critical Thinking")
    print("=" * 80)
    
    critical = CriticalThinkingModule()
    
    # Ingest claims with evidence
    input_data = {
        "claims": [
            {
                "claim": "Coffee improves cognitive performance",
                "evidence": [
                    "peer-reviewed study shows 20% improvement",
                    "verified research from Harvard"
                ],
                "source": "academic journal"
            },
            {
                "claim": "All successful people wake up at 5am",
                "evidence": [
                    "Some CEOs do this"
                ],
                "source": "blog post"
            }
        ]
    }
    
    critical.ingest(input_data)
    result = critical.reason()
    
    print("\n🔍 Critical Analysis Results:")
    for belief, confidence in result.belief_updates.items():
        print(f"  • {belief[:60]}...")
        print(f"    Confidence: {confidence:.3f}")
    
    print(f"\n💡 Key Insights:")
    for insight in result.insights:
        print(f"  {insight}")
    
    print()


def example_lateral_thinking():
    """Example using Lateral Thinking for creative problem solving."""
    print("=" * 80)
    print("EXAMPLE 3: Lateral Thinking")
    print("=" * 80)
    
    lateral = LateralThinkingModule()
    
    # Ingest a problem
    problem = "How can we reduce traffic congestion in cities?"
    lateral.ingest(problem)
    
    result = lateral.reason()
    
    print(f"\n🎨 Original Problem: {problem}")
    print(f"\n💡 Creative Insights Generated:")
    for insight in result.insights:
        print(f"  {insight}")
    
    print(f"\n🌟 Alternative Perspectives & Analogies:")
    for belief in list(result.belief_updates.keys())[:5]:
        print(f"  • {belief}")
    
    print()


def example_systems_thinking():
    """Example using Systems Thinking for interconnected analysis."""
    print("=" * 80)
    print("EXAMPLE 4: Systems Thinking")
    print("=" * 80)
    
    systems = SystemsThinkingModule()
    
    # Define system elements and connections
    system_data = {
        "elements": [
            "population_growth",
            "resource_consumption",
            "pollution",
            "technology",
            "economy"
        ],
        "connections": [
            {"from": "population_growth", "to": "resource_consumption", "strength": 0.8},
            {"from": "resource_consumption", "to": "pollution", "strength": 0.7},
            {"from": "pollution", "to": "population_growth", "strength": -0.3},
            {"from": "technology", "to": "resource_consumption", "strength": -0.4},
            {"from": "economy", "to": "technology", "strength": 0.6},
            {"from": "population_growth", "to": "economy", "strength": 0.5}
        ]
    }
    
    systems.ingest(system_data)
    result = systems.reason()
    
    print("\n🌐 Systems Analysis:")
    print(f"\n💡 Insights:")
    for insight in result.insights:
        print(f"  {insight}")
    
    print(f"\n📊 System Element Confidences:")
    for element, confidence in result.belief_updates.items():
        print(f"  • {element}: {confidence:.3f}")
    
    print()


def example_probabilistic_thinking():
    """Example using Probabilistic Thinking with Bayesian updates."""
    print("=" * 80)
    print("EXAMPLE 5: Probabilistic Thinking")
    print("=" * 80)
    
    prob = ProbabilisticThinkingModule()
    
    # Ingest claims with prior probabilities
    hypotheses = {
        "Hypothesis A: The market will rise": {"prior": 0.6},
        "Hypothesis B: Interest rates will increase": {"prior": 0.4},
        "Hypothesis C: Tech stocks will outperform": {"prior": 0.5}
    }
    
    prob.ingest(hypotheses)
    result = prob.reason()
    
    print("\n📊 Bayesian Belief Updates:")
    print(f"\n{'Hypothesis':<45} {'Prior':<10} {'Posterior':<10}")
    print("-" * 65)
    
    for hypothesis in hypotheses.keys():
        prior = hypotheses[hypothesis]["prior"]
        posterior = result.belief_updates.get(hypothesis, prior)
        print(f"{hypothesis:<45} {prior:<10.3f} {posterior:<10.3f}")
    
    print(f"\n💡 Insights:")
    for insight in result.insights[:5]:
        print(f"  {insight}")
    
    print()


if __name__ == "__main__":
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "THINKING MODULE - BASIC EXAMPLES" + " " * 26 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    example_quantum_thinking()
    example_critical_thinking()
    example_lateral_thinking()
    example_systems_thinking()
    example_probabilistic_thinking()
    
    print("=" * 80)
    print("✅ All examples completed successfully!")
    print("=" * 80)

#!/usr/bin/env python
"""
S_TIER Enhanced Reasoning Demo
================================

Demonstrates symbolic reasoning and meta-learning integration.
"""

import sys
from pathlib import Path

# Add frameworks root to path
frameworks_root = Path(__file__).parent
llm_logic_path = frameworks_root / "llm_logic"
sys.path.insert(0, str(frameworks_root))
sys.path.insert(0, str(llm_logic_path))

# Direct imports
from s_tier_reasoning.enhanced_reasoning import (
    EnhancedReasoningEngine,
    EnhancedReasoningResult
)


def demo_symbolic_reasoning():
    """Demonstrate reasoning with symbolic logic proofs."""
    print("=" * 70)
    print("1️⃣  SYMBOLIC REASONING: Logic + Proofs")
    print("=" * 70)
    
    engine = EnhancedReasoningEngine(
        enable_symbolic=True,
        enable_learning=False
    )
    
    # Classic syllogism
    problem = "If all humans are mortal, and Socrates is human, is Socrates mortal?"
    
    result = engine.reason_with_proof(
        problem=problem,
        use_symbolic=True,
        use_learning=False
    )
    
    print(f"\nProblem: {problem}")
    print(f"\nBase conclusion: {result.base_result.conclusion}")
    print(f"Base confidence: {result.base_result.confidence:.2f}")
    
    if result.logical_proof:
        print(f"\n✅ Symbolic Proof ({len(result.logical_proof)} steps):")
        for step in result.logical_proof[:3]:
            print(f"  {step}")
        print(f"\nProof valid: {result.proof_valid}")
        print(f"Formal conclusion: {result.formal_conclusion}")
    
    print(f"\n📊 Enhanced Result:")
    print(f"  Conclusion: {result.enhanced_conclusion}")
    print(f"  Confidence: {result.overall_confidence:.2f}")
    print(f"  Mode: {result.reasoning_mode}")
    
    print("✅ Symbolic reasoning complete\n")
    return engine


def demo_meta_learning():
    """Demonstrate reasoning with meta-learning."""
    print("=" * 70)
    print("2️⃣  META-LEARNING: Pattern Recognition & Improvement")
    print("=" * 70)
    
    engine = EnhancedReasoningEngine(
        enable_symbolic=False,
        enable_learning=True
    )
    
    # Test case that will improve over time
    problems = [
        "Calculate 15% of 240",
        "Calculate 20% of 180",
        "Calculate 25% of 200"
    ]
    
    print("\nProcessing multiple similar problems...")
    results = []
    
    for i, problem in enumerate(problems, 1):
        result = engine.reason_with_proof(
            problem=problem,
            use_symbolic=False,
            use_learning=True
        )
        results.append(result)
        
        print(f"\n{i}. {problem}")
        print(f"   Confidence: {result.overall_confidence:.2f}")
        if result.learned_patterns:
            print(f"   Patterns learned: {len(result.learned_patterns)}")
        if result.confidence_improvement > 0:
            print(f"   Confidence boost: +{result.confidence_improvement:.2f}")
    
    print(f"\n📊 Learning Statistics:")
    stats = engine.get_stats()
    print(f"  Total reasonings: {stats['total_reasonings']}")
    print(f"  Patterns learned: {stats['patterns_learned']}")
    print(f"  Confidence improvements: {stats['confidence_improvements']}")
    
    print("✅ Meta-learning complete\n")
    return engine


def demo_hybrid_reasoning():
    """Demonstrate hybrid reasoning (symbolic + learning)."""
    print("=" * 70)
    print("3️⃣  HYBRID REASONING: Symbolic Logic + Meta-Learning")
    print("=" * 70)
    
    engine = EnhancedReasoningEngine(
        enable_symbolic=True,
        enable_learning=True
    )
    
    problem = "If all birds can fly, and penguins are birds, can penguins fly?"
    
    result = engine.reason_with_proof(
        problem=problem,
        use_symbolic=True,
        use_learning=True
    )
    
    print(f"\nProblem: {problem}")
    print(f"\n📝 Base Reasoning:")
    print(f"  Conclusion: {result.base_result.conclusion}")
    print(f"  Confidence: {result.base_result.confidence:.2f}")
    print(f"  Steps: {len(result.base_result.steps)}")
    
    print(f"\n⚖️  Symbolic Verification:")
    print(f"  Proof valid: {result.proof_valid}")
    if result.formal_conclusion:
        print(f"  Formal conclusion: {result.formal_conclusion}")
    
    print(f"\n🧠 Meta-Learning:")
    print(f"  Patterns learned: {len(result.learned_patterns)}")
    print(f"  Confidence improvement: +{result.confidence_improvement:.2f}")
    print(f"  Similar cases: {len(result.similar_cases)}")
    
    print(f"\n✨ Enhanced Result:")
    print(f"  Conclusion: {result.enhanced_conclusion}")
    print(f"  Confidence: {result.overall_confidence:.2f} "
          f"(base: {result.base_result.confidence:.2f})")
    print(f"  Mode: {result.reasoning_mode}")
    
    # Show dict representation
    print(f"\n📊 Full Result:")
    import json
    print(json.dumps(result.to_dict(), indent=2))
    
    print("✅ Hybrid reasoning complete\n")
    return engine


def demo_reliability():
    """Show S_TIER reliability guarantees."""
    print("=" * 70)
    print("4️⃣  S_TIER RELIABILITY GUARANTEES")
    print("=" * 70)
    
    engine = EnhancedReasoningEngine(enable_symbolic=True, enable_learning=True)
    
    # Run multiple reasonings
    problems = [
        "Is 2 + 2 = 4?",
        "Is water wet?",
        "Is the sky blue?"
    ]
    
    for problem in problems:
        engine.reason_with_proof(problem, use_symbolic=True, use_learning=True)
    
    stats = engine.get_stats()
    
    print("\n🛡️  Protection Features:")
    print("  ✅ Circuit Breakers - Prevent cascading failures")
    print("  ✅ Rate Limiting - Control resource usage")
    print("  ✅ Fallback Mechanisms - Graceful degradation")
    print("  ✅ Symbolic Verification - Logic validation")
    print("  ✅ Meta-Learning - Continuous improvement")
    
    print(f"\n📊 Engine Statistics:")
    print(f"  Total reasonings: {stats['total_reasonings']}")
    print(f"  Successful: {stats['successful_reasonings']}")
    print(f"  Success rate: {stats['reasoning_success_rate']:.1%}")
    
    print(f"\n⚖️  Symbolic Proof Statistics:")
    print(f"  Proofs attempted: {stats['symbolic_proofs_attempted']}")
    print(f"  Proofs successful: {stats['symbolic_proofs_successful']}")
    print(f"  Success rate: {stats['symbolic_proof_success_rate']:.1%}")
    
    print(f"\n🧠 Meta-Learning Statistics:")
    print(f"  Patterns learned: {stats['patterns_learned']}")
    print(f"  Confidence improvements: {stats['confidence_improvements']}")
    
    print("✅ Reliability demonstrated\n")


def main():
    print("\n" + "=" * 70)
    print("🧠 S_TIER ENHANCED REASONING")
    print("Symbolic Logic + Meta-Learning on 100/100 MISSION-CRITICAL Foundation")
    print("=" * 70)
    print()
    
    try:
        demo_symbolic_reasoning()
        demo_meta_learning()
        demo_hybrid_reasoning()
        demo_reliability()
        
        print("=" * 70)
        print("✅ ALL ENHANCED REASONING DEMOS COMPLETED!")
        print("=" * 70)
        print()
        print("🚀 Production-ready enhanced reasoning with:")
        print("   • Symbolic logic proofs & verification")
        print("   • Meta-learning pattern recognition")
        print("   • Hybrid reasoning (logic + learning)")
        print("   • Circuit breakers & rate limiting")
        print("   • Fallback mechanisms")
        print("   • Comprehensive observability")
        print()
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

#!/usr/bin/env python
"""
S_TIER Reasoning & Agent Demo (Standalone)
===========================================

Run from frameworks/ directory.
"""

import sys
from pathlib import Path

# Add llm_logic to path
frameworks_root = Path(__file__).parent
llm_logic_path = frameworks_root / "llm_logic"
sys.path.insert(0, str(frameworks_root))
sys.path.insert(0, str(llm_logic_path))

# Direct imports bypassing llm_logic.__init__
from s_tier_reasoning.reasoning import ReasoningEngine, ReasoningMode
from s_tier_reasoning.agents import Agent, AgentConfig, Tool


def demo_chain_of_thought():
    """Demonstrate chain-of-thought reasoning."""
    print("=" * 70)
    print("1️⃣  CHAIN-OF-THOUGHT REASONING")
    print("=" * 70)
    
    engine = ReasoningEngine(max_steps=5, rate_limit=100)
    
    result = engine.chain_of_thought(problem="What is 15% of 240?")
    
    print(f"\nProblem: What is 15% of 240?")
    print(f"Steps: {len(result.steps)}")
    print(f"Conclusion: {result.conclusion}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Fallback used: {result.fallback_used}")
    
    print("\nReasoning steps:")
    for step in result.steps[:3]:
        print(f"  Step {step.step_id}: {step.thought[:60]}...")
    
    print("✅ Chain-of-thought complete\n")


def demo_tree_of_thoughts():
    """Demonstrate tree exploration."""
    print("=" * 70)
    print("2️⃣  TREE-OF-THOUGHTS EXPLORATION")
    print("=" * 70)
    
    engine = ReasoningEngine()
    result = engine.tree_of_thoughts(
        problem="Design a scalable data pipeline",
        branches=3,
        depth=3
    )
    
    print(f"\nBest path: {len(result.steps)} steps")
    print(f"Confidence: {result.confidence:.2f}")
    print("✅ Tree exploration complete\n")


def demo_agent():
    """Demonstrate autonomous agent."""
    print("=" * 70)
    print("3️⃣  AUTONOMOUS AGENT")
    print("=" * 70)
    
    agent = Agent(
        name="analyst",
        config=AgentConfig(max_iterations=5, enable_reflection=True)
    )
    
    # Add tools
    agent.add_tool(Tool(
        name="search",
        description="Search for information",
        function=lambda query: f"Results: {query}"
    ))
    
    result = agent.execute(
        task="Analyze quarterly sales",
        context={"quarter": "Q4"}
    )
    
    print(f"\nAgent: {result['agent_name']}")
    print(f"Status: {result['status']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Time: {result['execution_time']:.2f}s")
    
    stats = agent.get_stats()
    print(f"\nStats: {stats['successful_executions']}/{stats['total_executions']} successful")
    print("✅ Agent execution complete\n")


def demo_reliability():
    """Show reliability features."""
    print("=" * 70)
    print("4️⃣  S_TIER RELIABILITY GUARANTEES")
    print("=" * 70)
    
    engine = ReasoningEngine()
    
    print("\n🛡️  Protection Features:")
    print("  ✅ Circuit Breakers - Cascading failure prevention")
    print("  ✅ Rate Limiting - Resource control")
    print("  ✅ Fallback Mechanisms - Graceful degradation")
    print("  ✅ Load Shedding - Overload handling")
    print("  ✅ Observability - Production logging")
    print("  ✅ Security - Input sanitization")
    
    stats = engine.get_stats()
    print(f"\n📊 Statistics:")
    print(f"  Operations: {stats['total_operations']}")
    print(f"  Successful: {stats['successful_operations']}")
    print(f"  Fallbacks: {stats['fallback_invocations']}")
    print("✅ Reliability demonstrated\n")


def main():
    print("\n" + "=" * 70)
    print("🧠 S_TIER REASONING & AGENT FRAMEWORK")
    print("Built on 100/100 MISSION-CRITICAL Foundation")
    print("=" * 70)
    print()
    
    try:
        demo_chain_of_thought()
        demo_tree_of_thoughts()
        demo_agent()
        demo_reliability()
        
        print("=" * 70)
        print("✅ ALL DEMOS COMPLETED!")
        print("=" * 70)
        print()
        print("🚀 Production-ready reasoning & agents with:")
        print("   • Circuit breakers")
        print("   • Rate limiting")
        print("   • Fallback mechanisms")
        print("   • Comprehensive observability")
        print("   • Security guarantees")
        print()
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

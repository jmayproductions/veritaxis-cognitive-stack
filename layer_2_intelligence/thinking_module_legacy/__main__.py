"""
Quick Start Demo - Run this to see THINKING_MODULE in action!
"""

import sys
sys.path.append('..')

from THINKING_MODULE import (
    create_thinking_mesh,
    quick_think,
    QuantumThinkingModule
)


def demo():
    """Quick demonstration of key features."""
    
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 25 + "THINKING MODULE DEMO" + " " * 33 + "║")
    print("╚" + "═" * 78 + "╝\n")
    
    # Demo 1: Quick Think
    print("1️⃣  QUICK THINK - One-liner for simple use cases\n")
    print("   Code: quick_think('Is AI beneficial?', 'quantum')\n")
    
    result = quick_think("Is AI beneficial for humanity?", "quantum")
    print(f"   ✓ Generated {len(result['insights'])} insights")
    print(f"   ✓ Analyzed {len(result['belief_updates'])} beliefs")
    print(f"   ✓ First insight: {result['insights'][0]}\n")
    
    # Demo 2: Single Module
    print("2️⃣  SINGLE MODULE - Quantum thinking in detail\n")
    
    quantum = QuantumThinkingModule()
    quantum.ingest([
        "Quantum computing will revolutionize cryptography",
        "Current quantum computers are still experimental"
    ])
    result = quantum.reason()
    
    print(f"   ✓ Module: {result.module_name}")
    print(f"   ✓ Processing time: {result.processing_time:.4f}s")
    print(f"   ✓ Beliefs in superposition: {len(result.belief_updates)}")
    print(f"   ✓ Quantum measurement insights:\n")
    for insight in result.insights[:3]:
        print(f"      • {insight}")
    print()
    
    # Demo 3: Thinking Mesh
    print("3️⃣  THINKING MESH - Multiple perspectives combined\n")
    print("   Combining: Quantum + Critical + Lateral thinking\n")
    
    mesh = create_thinking_mesh("quantum", "critical", "lateral")
    mesh.ingest_all("How should we approach climate change?")
    result = mesh.reason_mesh()
    
    print(f"   ✓ Fusion strategy: {result.metadata['fusion_strategy']}")
    print(f"   ✓ Modules used: {', '.join(result.metadata['modules_used'])}")
    print(f"   ✓ Total time: {result.metadata['total_time']:.4f}s")
    print(f"   ✓ Fused insights generated: {len(result.insights)}")
    print(f"\n   Top 3 insights:\n")
    for i, insight in enumerate(result.insights[:3], 1):
        print(f"      {i}. {insight}")
    print()
    
    # Demo 4: Integration Example
    print("4️⃣  INTEGRATION - Easy to add to any system\n")
    print("   Example: Enhancing an LLM response\n")
    
    llm_response = "Based on analysis, AI will transform industries"
    mesh = create_thinking_mesh("critical")
    mesh.ingest_all(llm_response)
    enhanced = mesh.reason_mesh()
    
    print(f"   Original: {llm_response}")
    print(f"   Enhanced with: Critical thinking validation")
    print(f"   ✓ Belief confidence: {list(enhanced.belief_updates.values())[0]:.2f}")
    print(f"   ✓ Ready for integration into your pipeline!\n")
    
    # Summary
    print("=" * 80)
    print("\n🎯 WHAT YOU CAN DO:\n")
    print("   • Use quick_think() for one-liners")
    print("   • Use individual modules for specific thinking types")
    print("   • Use mesh engine to combine multiple perspectives")
    print("   • Integrate into LLMs, APIs, agents, or data pipelines")
    print("   • Create custom thinking modules for your domain\n")
    
    print("📚 NEXT STEPS:\n")
    print("   • Check examples/basic_usage.py for more examples")
    print("   • Check examples/mesh_engine_demo.py for advanced usage")
    print("   • Check examples/integration_examples.py for integration patterns")
    print("   • Read README.md for complete documentation\n")
    
    print("=" * 80)


if __name__ == "__main__":
    demo()

"""
Example 2: Advanced Usage - Thinking Mesh Engine

This example demonstrates how to combine multiple thinking modules
using the Thinking Mesh Engine for more robust reasoning.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from THINKING_MODULE import (
    create_thinking_mesh,
    ThinkingMeshEngine,
    QuantumThinkingModule,
    CriticalThinkingModule,
    LateralThinkingModule,
    quick_think
)


def example_mesh_basic():
    """Basic mesh engine usage."""
    print("=" * 80)
    print("EXAMPLE 1: Basic Mesh Engine")
    print("=" * 80)
    
    # Create a mesh with multiple thinking types
    mesh = create_thinking_mesh("quantum", "critical", "lateral")
    
    # Ingest input into all modules
    problem = "Should we invest in renewable energy infrastructure?"
    mesh.ingest_all(problem)
    
    # Run the mesh
    result = mesh.reason_mesh(execution_mode="parallel")
    
    print(f"\n🔀 Mesh Engine Results:")
    print(f"   Modules used: {', '.join(result.metadata['modules_used'])}")
    print(f"   Fusion strategy: {result.metadata['fusion_strategy']}")
    print(f"   Total processing time: {result.metadata['total_time']:.4f}s")
    
    print(f"\n📊 Fused Beliefs:")
    for belief, confidence in list(result.belief_updates.items())[:5]:
        print(f"  • {belief[:60]}...")
        print(f"    Confidence: {confidence:.3f}")
    
    print(f"\n💡 Top Insights:")
    for insight in result.insights[:8]:
        print(f"  {insight}")
    
    print()


def example_mesh_fusion_strategies():
    """Compare different fusion strategies."""
    print("=" * 80)
    print("EXAMPLE 2: Comparing Fusion Strategies")
    print("=" * 80)
    
    strategies = ["weighted_average", "max_confidence", "min_confidence", "consensus"]
    
    problem = {
        "claims": [
            {
                "claim": "Climate change requires immediate action",
                "evidence": ["IPCC reports", "peer-reviewed studies"],
                "source": "scientific consensus"
            }
        ]
    }
    
    for strategy in strategies:
        print(f"\n🔀 Strategy: {strategy}")
        print("-" * 60)
        
        mesh = create_thinking_mesh("quantum", "critical", "probabilistic",
                                   fusion_strategy=strategy)
        mesh.ingest_all(problem)
        result = mesh.reason_mesh()
        
        # Show top belief
        if result.belief_updates:
            top_belief = max(result.belief_updates.items(), key=lambda x: abs(x[1]))
            print(f"  Top belief: {top_belief[0][:50]}...")
            print(f"  Confidence: {top_belief[1]:.3f}")
    
    print()


def example_mesh_sequential():
    """Sequential execution where modules build on each other."""
    print("=" * 80)
    print("EXAMPLE 3: Sequential Mesh Execution")
    print("=" * 80)
    
    mesh = create_thinking_mesh("lateral", "critical", "systems")
    
    problem = "How can we improve online education effectiveness?"
    mesh.ingest_all(problem)
    
    # Run sequentially
    result = mesh.reason_mesh(execution_mode="sequential")
    
    print(f"\n🔄 Sequential Processing:")
    print(f"   First module generates creative ideas (lateral)")
    print(f"   Second module evaluates them critically (critical)")
    print(f"   Third module analyzes interconnections (systems)")
    
    print(f"\n📊 Final Result:")
    print(f"   Total modules: {result.metadata['total_modules']}")
    print(f"   Execution mode: {result.metadata['execution_mode']}")
    
    print(f"\n💡 Insights from each stage:")
    for insight in result.insights[:10]:
        print(f"  {insight}")
    
    print()


def example_mesh_weights():
    """Customize module weights for expert weighting."""
    print("=" * 80)
    print("EXAMPLE 4: Custom Module Weights")
    print("=" * 80)
    
    # Create mesh with custom weights
    # Give more weight to critical thinking
    mesh = create_thinking_mesh(
        "quantum", "critical", "lateral",
        weights={
            "QuantumThinking": 0.2,
            "CriticalThinking": 0.6,  # Highest weight
            "LateralThinking": 0.2
        }
    )
    
    problem = "Is this medical treatment effective?"
    mesh.ingest_all(problem)
    result = mesh.reason_mesh()
    
    print(f"\n⚖️  Module Weights:")
    for module_name, weight in result.metadata['weights'].items():
        print(f"  • {module_name}: {weight:.2f}")
    
    print(f"\n📊 Weighted Result:")
    print(f"   Critical thinking has highest influence")
    print(f"   Total contradictions found: {len(result.contradictions)}")
    
    print()


def example_quick_think():
    """Use the quick_think helper function."""
    print("=" * 80)
    print("EXAMPLE 5: Quick Think Helper")
    print("=" * 80)
    
    questions = [
        ("What are the implications of AGI?", "quantum"),
        ("Is this claim scientifically valid?", "critical"),
        ("How can we solve urban housing shortage?", "lateral"),
    ]
    
    for question, thinking_type in questions:
        print(f"\n❓ Question: {question}")
        print(f"   Thinking Type: {thinking_type}")
        
        result = quick_think(question, thinking_type)
        
        print(f"   Confidence Range: {min(result['belief_updates'].values() or [0]):.2f} - "
              f"{max(result['belief_updates'].values() or [0]):.2f}")
        print(f"   Insights Generated: {len(result['insights'])}")
        print(f"   First Insight: {result['insights'][0] if result['insights'] else 'None'}")
    
    print()


def example_mesh_performance():
    """Demonstrate performance tracking and statistics."""
    print("=" * 80)
    print("EXAMPLE 6: Mesh Performance Tracking")
    print("=" * 80)
    
    mesh = create_thinking_mesh("quantum", "critical", "systems")
    
    # Run multiple times
    problems = [
        "Problem 1: Resource allocation",
        "Problem 2: Risk assessment",
        "Problem 3: Strategic planning"
    ]
    
    for problem in problems:
        mesh.ingest_all(problem)
        mesh.reason_mesh()
    
    # Get statistics
    stats = mesh.get_statistics()
    
    print(f"\n📈 Mesh Engine Statistics:")
    print(f"   Total executions: {stats['total_executions']}")
    print(f"   Avg processing time: {stats['avg_processing_time']:.4f}s")
    print(f"   Total contradictions found: {stats['total_contradictions_found']}")
    print(f"   Active modules: {stats['active_modules']}")
    print(f"   Current weights: {stats['current_weights']}")
    print(f"   Fusion strategy: {stats['fusion_strategy']}")
    
    print()


if __name__ == "__main__":
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 18 + "THINKING MODULE - MESH ENGINE EXAMPLES" + " " * 21 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    example_mesh_basic()
    example_mesh_fusion_strategies()
    example_mesh_sequential()
    example_mesh_weights()
    example_quick_think()
    example_mesh_performance()
    
    print("=" * 80)
    print("✅ All mesh engine examples completed successfully!")
    print("=" * 80)

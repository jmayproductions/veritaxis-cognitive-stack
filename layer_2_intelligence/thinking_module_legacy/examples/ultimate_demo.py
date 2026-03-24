"""
Ultimate Demo: All 10 Thinking Types Working Together

This demonstration shows how all 10 thinking types can collaborate
to solve a complex, multifaceted problem.
"""

import sys
import os

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
grandparent_dir = os.path.dirname(parent_dir)
sys.path.insert(0, grandparent_dir)

from THINKING_MODULE import (
    QuantumThinkingModule,
    CriticalThinkingModule,
    LateralThinkingModule,
    SystemsThinkingModule,
    ProbabilisticThinkingModule,
    BinaryThinkingModule,
    RecursiveThinkingModule,
    DialecticalThinkingModule,
    AbductiveThinkingModule,
    AnalogicalThinkingModule,
    ThinkingMeshEngine,
    create_thinking_mesh,
)


def ultimate_demo():
    """Demonstrate all 10 thinking types on a complex problem."""
    
    print("\n" + "🌟" * 40)
    print("ULTIMATE DEMO: ALL 10 THINKING TYPES")
    print("🌟" * 40)
    
    problem = """
    Complex Problem: Universal Basic Income (UBI)
    
    Context: Should society implement a Universal Basic Income where every
    citizen receives a regular, unconditional sum of money from the government?
    
    Consider:
    - Economic impacts (inflation, labor supply, productivity)
    - Social effects (poverty, inequality, dignity)
    - Political feasibility (funding, public support)
    - Ethical dimensions (fairness, freedom, responsibility)
    - Practical implementation (pilot programs, phase-in)
    - Long-term consequences (automation, social cohesion)
    """
    
    print("\n" + "="*80)
    print("PROBLEM STATEMENT")
    print("="*80)
    print(problem)
    
    # Create all 10 thinking modules
    print("\n" + "="*80)
    print("ANALYZING WITH 10 DIFFERENT THINKING TYPES...")
    print("="*80)
    
    results = {}
    
    # 1. Quantum Thinking
    print("\n1️⃣  QUANTUM THINKING 🔬")
    print("-" * 80)
    quantum = QuantumThinkingModule()
    quantum.ingest("UBI could succeed AND fail simultaneously until we measure outcomes")
    results['quantum'] = quantum.reason()
    print(f"✓ Superposed {len(results['quantum'].belief_updates)} possibility states")
    print(f"✓ Generated {len(results['quantum'].insights)} quantum insights")
    if results['quantum'].insights:
        print(f"  Key insight: {results['quantum'].insights[0][:80]}...")
    
    # 2. Critical Thinking
    print("\n2️⃣  CRITICAL THINKING 🔍")
    print("-" * 80)
    critical = CriticalThinkingModule()
    critical.ingest({
        "claims": [
            {
                "claim": "UBI reduces poverty",
                "evidence": ["Finland pilot showed mixed results", "Alaska has UBI-like dividend"],
                "source": "peer-reviewed studies"
            },
            {
                "claim": "UBI causes inflation",
                "evidence": ["Economic theory suggests demand increase"],
                "source": "economic textbooks"
            }
        ]
    })
    results['critical'] = critical.reason()
    print(f"✓ Evaluated {len(results['critical'].belief_updates)} evidence-based claims")
    print(f"✓ Detected potential fallacies and biases")
    if results['critical'].insights:
        print(f"  Key insight: {results['critical'].insights[0][:80]}...")
    
    # 3. Lateral Thinking
    print("\n3️⃣  LATERAL THINKING 🎨")
    print("-" * 80)
    lateral = LateralThinkingModule()
    lateral.ingest("How might we fund UBI without traditional taxation?")
    results['lateral'] = lateral.reason()
    print(f"✓ Generated {len(results['lateral'].insights)} creative alternatives")
    if results['lateral'].insights:
        for i, insight in enumerate(results['lateral'].insights[:3], 1):
            print(f"  {i}. {insight[:76]}...")
    
    # 4. Systems Thinking
    print("\n4️⃣  SYSTEMS THINKING 🌐")
    print("-" * 80)
    systems = SystemsThinkingModule()
    systems.ingest({
        "elements": ["UBI_payments", "labor_supply", "automation", "economy", "inequality"],
        "connections": [
            {"from": "UBI_payments", "to": "inequality", "strength": -0.7},
            {"from": "automation", "to": "labor_supply", "strength": -0.8},
            {"from": "labor_supply", "to": "economy", "strength": 0.6}
        ]
    })
    results['systems'] = systems.reason()
    print(f"✓ Mapped {len(results['systems'].belief_updates)} system interconnections")
    print(f"✓ Identified feedback loops and emergent properties")
    
    # 5. Probabilistic Thinking
    print("\n5️⃣  PROBABILISTIC THINKING 📊")
    print("-" * 80)
    prob = ProbabilisticThinkingModule()
    prob.ingest({
        "UBI_succeeds_economically": {"prior": 0.5},
        "UBI_succeeds_socially": {"prior": 0.6},
        "Political_support_achievable": {"prior": 0.4}
    })
    results['probabilistic'] = prob.reason()
    print("✓ Updated belief probabilities with uncertainty:")
    for belief, conf in list(results['probabilistic'].belief_updates.items())[:3]:
        print(f"  {belief[:40]}: {conf:.2%}")
    
    # 6. Binary Thinking
    print("\n6️⃣  BINARY THINKING ⚫")
    print("-" * 80)
    binary = BinaryThinkingModule()
    binary.ingest({"claims": [
        {"claim": "UBI is implementable", "confidence": 0.65},
        {"claim": "Society can afford UBI", "confidence": 0.55},
        {"claim": "Public supports UBI", "confidence": 0.45}
    ]})
    results['binary'] = binary.reason()
    print("✓ Binary classifications:")
    for claim, value in results['binary'].belief_updates.items():
        status = "✓ TRUE" if value > 0.5 else "✗ FALSE"
        print(f"  {status}: {claim[:60]}")
    
    # 7. Recursive Thinking
    print("\n7️⃣  RECURSIVE THINKING 🔄")
    print("-" * 80)
    recursive = RecursiveThinkingModule()
    recursive.ingest("What does it mean for a society to value UBI?")
    results['recursive'] = recursive.reason()
    print(f"✓ Recursive depth: {results['recursive'].metadata.get('recursion_depth', 0)}")
    print(f"✓ Meta-cognitive layers analyzed")
    if results['recursive'].insights:
        print(f"  Meta-insight: {results['recursive'].insights[0][:80]}...")
    
    # 8. Dialectical Thinking
    print("\n8️⃣  DIALECTICAL THINKING ⚖️")
    print("-" * 80)
    dialectical = DialecticalThinkingModule()
    dialectical.ingest(problem)
    results['dialectical'] = dialectical.reason()
    print("✓ Dialectical synthesis:")
    print(f"  Thesis: {results['dialectical'].metadata.get('thesis', 'N/A')[:70]}...")
    print(f"  Antithesis: {results['dialectical'].metadata.get('antithesis', 'N/A')[:70]}...")
    print(f"  Synthesis: {results['dialectical'].metadata.get('synthesis', 'N/A')[:70]}...")
    
    # 9. Abductive Thinking
    print("\n9️⃣  ABDUCTIVE THINKING 🔎")
    print("-" * 80)
    abductive = AbductiveThinkingModule()
    abductive.ingest("""
    Observation: Some countries trial UBI, others reject it.
    What explains the different outcomes?
    """)
    results['abductive'] = abductive.reason()
    hypotheses = results['abductive'].metadata.get('hypotheses', [])
    print(f"✓ Generated {len(hypotheses)} hypotheses")
    best = results['abductive'].metadata.get('best_hypothesis', {})
    if best:
        print(f"  Best explanation: {best.get('explanation', 'N/A')[:70]}...")
    
    # 10. Analogical Thinking
    print("\n🔟 ANALOGICAL THINKING 🔗")
    print("-" * 80)
    analogical = AnalogicalThinkingModule()
    analogical.ingest("UBI implementation is analogous to...")
    results['analogical'] = analogical.reason()
    analogies = results['analogical'].metadata.get('analogies', [])
    print(f"✓ Found {len(analogies)} cross-domain analogies")
    if analogies:
        for i, analogy in enumerate(analogies[:2], 1):
            print(f"  {i}. {analogy['source_domain']}: {analogy['structural_mapping'][:60]}...")
    
    # MESH ENGINE INTEGRATION
    print("\n" + "="*80)
    print("MESH ENGINE: FUSING ALL 10 PERSPECTIVES")
    print("="*80)
    
    mesh = ThinkingMeshEngine()
    
    # Add all modules to mesh
    mesh.add_module(quantum)
    mesh.add_module(critical)
    mesh.add_module(lateral)
    mesh.add_module(systems)
    mesh.add_module(prob)
    mesh.add_module(binary)
    mesh.add_module(recursive)
    mesh.add_module(dialectical)
    mesh.add_module(abductive)
    mesh.add_module(analogical)
    
    # Get fused result
    print("\n⚡ Running parallel fusion across all 10 thinking types...")
    mesh.fusion_strategy = "adaptive"  # Set fusion strategy
    fused = mesh.reason_mesh(execution_mode="parallel")
    
    print(f"\n✓ Fused {len(mesh.modules)} thinking types successfully")
    print(f"✓ Total belief updates: {len(fused.belief_updates)}")
    print(f"✓ Total insights: {len(fused.insights)}")
    print(f"✓ Contradictions resolved: {len(fused.contradictions)}")
    print(f"✓ Processing time: {fused.processing_time:.3f}s")
    
    # FINAL SYNTHESIS
    print("\n" + "="*80)
    print("SYNTHESIZED CONCLUSION")
    print("="*80)
    
    print("\n🎯 Multi-Perspective Analysis Complete:")
    print("\nEach thinking type contributed unique insights:")
    print("  • Quantum: Explored superposed possibilities")
    print("  • Critical: Evaluated evidence rigorously")
    print("  • Lateral: Generated creative alternatives")
    print("  • Systems: Mapped interconnections")
    print("  • Probabilistic: Quantified uncertainties")
    print("  • Binary: Made clear-cut classifications")
    print("  • Recursive: Explored meta-cognitive layers")
    print("  • Dialectical: Synthesized opposing views")
    print("  • Abductive: Inferred best explanations")
    print("  • Analogical: Found cross-domain patterns")
    
    print("\n💡 Key Fused Insights:")
    for i, insight in enumerate(fused.insights[:5], 1):
        print(f"  {i}. {insight[:76]}...")
    
    print("\n" + "="*80)
    print("✨ The power of combining multiple thinking types:")
    print("   More robust, comprehensive, and nuanced than any single approach!")
    print("="*80)
    
    return results, fused


def quick_comparison():
    """Quick comparison showing how different types approach the same question."""
    
    print("\n" + "📊" * 40)
    print("QUICK COMPARISON: SAME QUESTION, DIFFERENT THINKING TYPES")
    print("📊" * 40)
    
    question = "Is artificial general intelligence (AGI) achievable in 20 years?"
    
    print(f"\nQuestion: {question}\n")
    
    # Binary
    binary = BinaryThinkingModule()
    binary.ingest({"claims": [{"claim": question, "confidence": 0.6}]})
    binary_result = binary.reason()
    binary_val = list(binary_result.belief_updates.values())[0] if binary_result.belief_updates else 0.5
    print(f"⚫ Binary:        {'YES' if binary_val > 0.5 else 'NO'} (confidence: {abs(binary_val - 0.5) * 200:.0f}%)")
    
    # Probabilistic
    prob = ProbabilisticThinkingModule()
    prob.ingest({"AGI_in_20_years": {"prior": 0.3}})
    prob_result = prob.reason()
    prob_val = list(prob_result.belief_updates.values())[0] if prob_result.belief_updates else 0.5
    print(f"📊 Probabilistic: {prob_val:.1%} probability")
    
    # Quantum
    quantum = QuantumThinkingModule()
    quantum.ingest([question])
    quantum_result = quantum.reason()
    print(f"🔬 Quantum:       Superposed states until measured")
    
    # Dialectical
    dialectical = DialecticalThinkingModule()
    dialectical.ingest(question)
    dialectical_result = dialectical.reason()
    synth = dialectical_result.metadata.get('synthesis', 'Synthesis needed')
    print(f"⚖️  Dialectical:   {synth[:60]}...")
    
    # Abductive
    abductive = AbductiveThinkingModule()
    abductive.ingest(question)
    abductive_result = abductive.reason()
    best_hyp = abductive_result.metadata.get('best_hypothesis', {})
    if best_hyp:
        print(f"🔎 Abductive:     {best_hyp.get('explanation', 'N/A')[:60]}...")
    
    print("\n💡 Insight: Different thinking types provide different perspectives,")
    print("   enriching our understanding beyond any single viewpoint!")


if __name__ == "__main__":
    # Run ultimate demo
    results, fused = ultimate_demo()
    
    # Run quick comparison
    quick_comparison()
    
    print("\n" + "🏁" * 40)
    print("DEMO COMPLETE - All 10 thinking types demonstrated!")
    print("🏁" * 40)
    print("\nNext steps:")
    print("  • Explore examples/extended_thinking.py for more examples")
    print("  • Check EXTENDED_MODULES_SUMMARY.md for detailed documentation")
    print("  • Run tests/test_modules.py to verify all systems")
    print("  • Integrate into your own projects!")
    print()

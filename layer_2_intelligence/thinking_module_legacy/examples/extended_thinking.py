"""
Examples demonstrating extended thinking types:
- Binary Thinking
- Recursive Thinking
- Dialectical Thinking
- Abductive Thinking
- Analogical Thinking
"""

import sys
import os

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
grandparent_dir = os.path.dirname(parent_dir)
sys.path.insert(0, grandparent_dir)

from THINKING_MODULE import (
    BinaryThinkingModule,
    RecursiveThinkingModule,
    DialecticalThinkingModule,
    AbductiveThinkingModule,
    AnalogicalThinkingModule,
)


def example_binary_thinking():
    """Example: Using binary thinking for clear-cut decisions."""
    print("\n" + "="*80)
    print("EXAMPLE 1: Binary Thinking - Classification Task")
    print("="*80)
    
    binary = BinaryThinkingModule()
    
    # Classify several statements as true/false
    statements = [
        {"claim": "The earth orbits the sun", "confidence": 0.95},
        {"claim": "2 + 2 = 5", "confidence": 0.05},
        {"claim": "Python is a programming language", "confidence": 0.99},
        {"claim": "Water boils at 0°C at standard pressure", "confidence": 0.1}
    ]
    
    binary.ingest({"claims": statements})
    result = binary.reason()
    
    print(f"\nBinary Classification Results:")
    print(f"Module: {result.module_name}")
    print(f"Processing time: {result.processing_time:.3f}s")
    
    print("\nClassifications:")
    for claim, value in result.belief_updates.items():
        classification = "TRUE" if value > 0.5 else "FALSE"
        print(f"  {'✓' if value > 0.5 else '✗'} {claim[:60]}... = {classification}")
    
    if result.insights:
        print(f"\nKey Insights:")
        for insight in result.insights[:3]:
            print(f"  - {insight}")


def example_recursive_thinking():
    """Example: Using recursive thinking for self-referential problems."""
    print("\n" + "="*80)
    print("EXAMPLE 2: Recursive Thinking - Meta-Cognitive Analysis")
    print("="*80)
    
    recursive = RecursiveThinkingModule()
    
    # Analyze a self-referential problem
    problem = "What is the nature of consciousness and self-awareness?"
    
    recursive.ingest(problem)
    result = recursive.reason()
    
    print(f"\nProblem: {problem}")
    print(f"Module: {result.module_name}")
    print(f"Processing time: {result.processing_time:.3f}s")
    print(f"Recursion depth reached: {result.metadata.get('recursion_depth', 0)}")
    print(f"Converged: {result.metadata.get('converged', False)}")
    
    print("\nInsights by depth level:")
    for i, insight in enumerate(result.insights[:5], 1):  # Show first 5
        print(f"  {i}. {insight}")
    
    if result.metadata.get('meta_levels'):
        print("\nMeta-cognitive layers:")
        for level, content in result.metadata['meta_levels'].items():
            print(f"  {level}: {content[:80]}...")


def example_dialectical_thinking():
    """Example: Using dialectical thinking for conflict resolution."""
    print("\n" + "="*80)
    print("EXAMPLE 3: Dialectical Thinking - Resolving Paradoxes")
    print("="*80)
    
    dialectical = DialecticalThinkingModule()
    
    # Analyze a philosophical paradox
    paradox = "Freedom vs. Security: How can society maximize both individual liberty and collective safety?"
    
    dialectical.ingest(paradox)
    result = dialectical.reason()
    
    print(f"\nProblem: {paradox}")
    print(f"Module: {result.module_name}")
    print(f"\nThesis: {result.metadata.get('thesis', 'N/A')}")
    print(f"\nAntithesis: {result.metadata.get('antithesis', 'N/A')}")
    print(f"\nSynthesis: {result.metadata.get('synthesis', 'N/A')}")
    
    if result.contradictions:
        print(f"\nResolved {len(result.contradictions)} contradictions")
    
    print("\nDialectical insights:")
    for insight in result.insights[:3]:
        print(f"  - {insight}")


def example_abductive_thinking():
    """Example: Using abductive thinking for hypothesis generation."""
    print("\n" + "="*80)
    print("EXAMPLE 4: Abductive Thinking - Mystery Solving")
    print("="*80)
    
    abductive = AbductiveThinkingModule()
    
    # Investigate an observation
    observation = """
    Evidence:
    - The project deadline was missed
    - Several team members were absent
    - Communication logs show decreased activity
    - Recent company restructuring occurred
    What explains this situation?
    """
    
    abductive.ingest(observation)
    result = abductive.reason()
    
    print("\nObservation analyzed:")
    print(observation)
    
    print(f"\nModule: {result.module_name}")
    print(f"Processing time: {result.processing_time:.3f}s")
    
    print("\nHypotheses generated:")
    hypotheses = result.metadata.get("hypotheses", [])
    for i, hyp in enumerate(hypotheses[:5], 1):
        print(f"\n{i}. {hyp['explanation']}")
        print(f"   Complexity: {hyp['complexity']:.2f}")
        print(f"   Fit: {hyp['explanatory_fit']:.2f}")
        print(f"   Score: {hyp['score']:.2f}")
    
    print(f"\nBest explanation (Occam's Razor):")
    best = result.metadata.get("best_hypothesis", {})
    print(f"  {best.get('explanation', 'N/A')}")


def example_analogical_thinking():
    """Example: Using analogical thinking for cross-domain insights."""
    print("\n" + "="*80)
    print("EXAMPLE 5: Analogical Thinking - Cross-Domain Learning")
    print("="*80)
    
    analogical = AnalogicalThinkingModule()
    
    # Find analogies between different domains
    problem = """
    Target domain: Managing a software project
    Context: We need to coordinate multiple developers, handle dependencies,
    and ensure timely delivery while maintaining quality.
    
    Find analogies from other domains that could provide insights.
    """
    
    analogical.ingest(problem)
    result = analogical.reason()
    
    print("\nProblem:")
    print(problem)
    
    print(f"\nModule: {result.module_name}")
    print(f"Processing time: {result.processing_time:.3f}s")
    
    print("\nAnalogies found:")
    analogies = result.metadata.get("analogies", [])
    for i, analogy in enumerate(analogies[:4], 1):
        print(f"\n{i}. Source Domain: {analogy['source_domain']}")
        print(f"   Mapping: {analogy['structural_mapping']}")
        print(f"   Similarity: {analogy['similarity_score']:.2f}")
    
    print("\nTransferred insights:")
    for insight in result.insights[:3]:
        print(f"  - {insight}")


def example_combined_extended():
    """Example: Using multiple extended thinking types together."""
    print("\n" + "="*80)
    print("EXAMPLE 6: Combined Extended Thinking - Complex Problem")
    print("="*80)
    
    # Create multiple modules
    binary = BinaryThinkingModule()
    recursive = RecursiveThinkingModule()
    dialectical = DialecticalThinkingModule()
    abductive = AbductiveThinkingModule()
    analogical = AnalogicalThinkingModule()
    
    problem = "Should AI systems be given decision-making authority in critical infrastructure?"
    
    print(f"\nComplex Problem: {problem}\n")
    
    # Binary: Is this a clear-cut decision?
    print("1. Binary Analysis:")
    binary.ingest({"claims": [{"claim": problem, "confidence": 0.5}]})
    binary_result = binary.reason()
    binary_val = list(binary_result.belief_updates.values())[0] if binary_result.belief_updates else 0.5
    print(f"   Clear binary decision: {binary_val > 0.5}")
    print(f"   Confidence: {abs(binary_val - 0.5) * 200:.0f}%")
    
    # Recursive: Meta-level considerations
    print("\n2. Recursive Meta-Analysis:")
    recursive.ingest(problem)
    recursive_result = recursive.reason()
    print(f"   Recursion depth: {recursive_result.metadata.get('recursion_depth', 0)}")
    if recursive_result.insights:
        print(f"   Key insight: {recursive_result.insights[0][:80]}...")
    
    # Dialectical: Find synthesis
    print("\n3. Dialectical Synthesis:")
    dialectical.ingest(problem)
    dialectical_result = dialectical.reason()
    print(f"   Thesis: {dialectical_result.metadata.get('thesis', 'N/A')[:80]}...")
    print(f"   Antithesis: {dialectical_result.metadata.get('antithesis', 'N/A')[:80]}...")
    print(f"   Synthesis: {dialectical_result.metadata.get('synthesis', 'N/A')[:80]}...")
    
    # Abductive: Best explanations
    print("\n4. Abductive Hypotheses:")
    abductive.ingest(problem)
    abductive_result = abductive.reason()
    best_hyp = abductive_result.metadata.get("best_hypothesis", {})
    if best_hyp:
        print(f"   Best approach: {best_hyp.get('explanation', 'N/A')[:80]}...")
    
    # Analogical: Cross-domain insights
    print("\n5. Analogical Insights:")
    analogical.ingest(problem)
    analogical_result = analogical.reason()
    if analogical_result.insights:
        print(f"   Key analogy: {analogical_result.insights[0][:80]}...")
    
    print("\n" + "-"*80)
    print("Combined conclusion: Multiple thinking types reveal different facets")
    print("of the problem, enabling more comprehensive analysis than any single approach.")


def example_binary_logic_operations():
    """Example: Using binary logic operations."""
    print("\n" + "="*80)
    print("EXAMPLE 7: Binary Logic Operations")
    print("="*80)
    
    binary = BinaryThinkingModule()
    
    # Set up some binary beliefs
    claims = [
        {"claim": "System A is operational", "confidence": 0.9},
        {"claim": "System B is operational", "confidence": 0.85},
        {"claim": "System C is NOT operational", "confidence": 0.1}
    ]
    
    binary.ingest({"claims": claims})
    result = binary.reason()
    
    print("\nInitial System States:")
    for claim, value in result.belief_updates.items():
        state = "OPERATIONAL" if value > 0.5 else "NOT OPERATIONAL"
        print(f"  {claim}: {state} (confidence: {value:.2f})")
    
    if result.insights:
        print("\nLogic Operations Performed:")
        for insight in result.insights[-5:]:  # Show last 5 insights (logic operations)
            if "AND" in insight or "OR" in insight or "XOR" in insight:
                print(f"  {insight}")


def run_all_examples():
    """Run all extended thinking examples."""
    examples = [
        ("Binary Thinking", example_binary_thinking),
        ("Recursive Thinking", example_recursive_thinking),
        ("Dialectical Thinking", example_dialectical_thinking),
        ("Abductive Thinking", example_abductive_thinking),
        ("Analogical Thinking", example_analogical_thinking),
        ("Combined Extended", example_combined_extended),
        ("Binary Logic Operations", example_binary_logic_operations),
    ]
    
    print("\n" + "🧠"*40)
    print("EXTENDED THINKING MODULE - DEMONSTRATION")
    print("🧠"*40)
    print("\nThis demonstration showcases 5 additional thinking types:")
    print("  1. Binary Thinking - True/false classification with logic operations")
    print("  2. Recursive Thinking - Self-referential meta-cognitive reasoning")
    print("  3. Dialectical Thinking - Thesis-antithesis-synthesis resolution")
    print("  4. Abductive Thinking - Inference to best explanation")
    print("  5. Analogical Thinking - Cross-domain reasoning through analogies")
    
    for name, func in examples:
        try:
            func()
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*80)
    print("EXTENDED THINKING DEMONSTRATION COMPLETE")
    print("="*80)
    print("\nYou now have 10 different thinking types to work with:")
    print("  Set 1: Quantum, Critical, Lateral, Systems, Probabilistic")
    print("  Set 2: Binary, Recursive, Dialectical, Abductive, Analogical")
    print("\nThese can be used individually or combined via ThinkingMeshEngine!")


if __name__ == "__main__":
    run_all_examples()

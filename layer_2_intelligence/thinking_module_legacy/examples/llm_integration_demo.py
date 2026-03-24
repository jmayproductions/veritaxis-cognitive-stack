"""
LLM-Enhanced Thinking Module Examples

Demonstrates how to use the LLM_FRAMEWORK integration with THINKING_MODULE.
"""

import asyncio
import sys
import os

# Add parent paths
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from THINKING_MODULE import (
    QuantumThinkingModule,
    CriticalThinkingModule,
    SystemsThinkingModule,
    ThinkingMeshEngine,
)
from THINKING_MODULE.integration import (
    LLMMeshEngine,
    LLMThinkingConfig,
    create_llm_mesh,
    RAGCriticalThinkingModule,
    RAGSystemsThinkingModule,
    RAGEthicalThinkingModule,
)


async def basic_llm_mesh_example():
    """Basic LLM-enhanced mesh engine usage."""
    print("\n" + "=" * 60)
    print("Example 1: LLM-Enhanced Mesh Engine")
    print("=" * 60)
    
    # Create standard thinking modules
    modules = [
        QuantumThinkingModule(),
        CriticalThinkingModule(),
        SystemsThinkingModule(),
    ]
    
    # Create LLM mesh
    llm_config = LLMThinkingConfig(
        provider="openai",
        model="gpt-4o-mini",
        temperature=0.7,
    )
    
    mesh = LLMMeshEngine(modules=modules, llm_config=llm_config)
    
    # Ingest a complex problem
    problem = """
    A social media platform is experiencing a rapid spread of misinformation.
    Users are sharing false health claims that could lead to harmful behavior.
    The platform must balance free speech with user safety.
    Traditional fact-checking is too slow for viral content.
    """
    
    print(f"\nProblem:\n{problem}")
    
    # Feed to all modules
    mesh.ingest_all(problem)
    
    # Get fused analysis with LLM
    print("\nAnalyzing with LLM-enhanced fusion...")
    result = await mesh.reason_mesh_async(execution_mode="parallel")
    
    print(f"\n{'='*40}")
    print("Fused Analysis Result:")
    print(f"{'='*40}")
    print(f"\nBeliefs ({len(result.belief_updates)}):")
    for belief, confidence in list(result.belief_updates.items())[:5]:
        print(f"  [{confidence:.2f}] {belief[:60]}...")
    
    print(f"\nInsights ({len(result.insights)}):")
    for insight in result.insights[:3]:
        print(f"  • {insight[:100]}...")
    
    print(f"\nContradictions: {len(result.contradictions)}")


async def semantic_routing_example():
    """Demonstrate semantic routing to best modules."""
    print("\n" + "=" * 60)
    print("Example 2: Semantic Module Routing")
    print("=" * 60)
    
    # Create mesh with various modules
    mesh = create_llm_mesh(
        "quantum", "critical", "systems", "dialectical", "probabilistic"
    )
    
    queries = [
        "What are the logical flaws in this argument?",
        "How do the components of this ecosystem interact?",
        "What are the chances of success with uncertainty?",
        "Consider both thesis and antithesis perspectives",
    ]
    
    print("\nRouting queries to best-matching modules:\n")
    
    for query in queries:
        print(f"Query: \"{query}\"")
        best_modules = await mesh.route_to_best_module(query, top_k=2)
        
        for module, score in best_modules:
            print(f"  → {module.name}: {score:.3f}")
        print()


async def rag_thinking_example():
    """Demonstrate RAG-enhanced thinking modules."""
    print("\n" + "=" * 60)
    print("Example 3: RAG-Enhanced Critical Thinking")
    print("=" * 60)
    
    # Create RAG critical thinking module
    critical = RAGCriticalThinkingModule()
    
    # Index some knowledge (in practice, load from files)
    knowledge = [
        "Misinformation spreads 6x faster than accurate information on social media.",
        "Algorithmic content recommendation optimizes for engagement, not accuracy.",
        "Fact-checking organizations can verify claims but face scalability challenges.",
        "Platform moderation policies vary widely and are inconsistently enforced.",
        "Media literacy education has been shown to reduce susceptibility to misinformation.",
        "Deepfake technology makes visual verification increasingly unreliable.",
    ]
    
    print("\nIndexing knowledge base...")
    await critical.index_knowledge(knowledge)
    
    # Analyze a claim
    claim = """
    Social media platforms should use AI to automatically remove all 
    content that might be misinformation, without human review, to 
    protect users from harmful false information.
    """
    
    print(f"\nClaim to analyze:\n{claim}")
    
    critical.ingest(claim)
    
    print("\nPerforming RAG-enhanced critical analysis...")
    result = await critical.reason_async()
    
    print(f"\n{'='*40}")
    print("Critical Analysis Result:")
    print(f"{'='*40}")
    
    print(f"\nProcessing time: {result.processing_time:.2f}s")
    
    print(f"\nBeliefs:")
    for belief, confidence in result.belief_updates.items():
        verdict = "STRONG" if confidence > 0.7 else "WEAK" if confidence < 0.3 else "MODERATE"
        print(f"  [{confidence:.2f}] {verdict}: {belief[:70]}...")
    
    print(f"\nInsights:")
    for insight in result.insights:
        print(f"  • {insight[:100]}...")
    
    if result.contradictions:
        print(f"\nContradictions found:")
        for c in result.contradictions:
            print(f"  ⚠ {c.belief_a[:40]} vs {c.belief_b[:40]}")


async def ethical_analysis_example():
    """Demonstrate ethical thinking with RAG."""
    print("\n" + "=" * 60)
    print("Example 4: RAG-Enhanced Ethical Thinking")
    print("=" * 60)
    
    ethical = RAGEthicalThinkingModule()
    
    # Index ethical frameworks
    ethical_knowledge = [
        "Kant's categorical imperative: Act only according to maxims you could will as universal laws.",
        "Mill's utilitarianism: The right action maximizes overall happiness for all affected.",
        "Aristotle's virtue ethics: Character and moral virtues are central to ethical action.",
        "Care ethics emphasizes relationships, empathy, and responsibility for the vulnerable.",
        "Rawls' veil of ignorance: Design systems as if you don't know your position in them.",
        "The trolley problem illustrates tensions between deontological and consequentialist ethics.",
    ]
    
    print("\nIndexing ethical frameworks...")
    await ethical.index_knowledge(ethical_knowledge)
    
    dilemma = """
    A self-driving car must choose between two unavoidable outcomes:
    1. Swerve left and hit one elderly pedestrian
    2. Continue straight and hit three young children
    
    How should the car's AI be programmed to decide?
    """
    
    print(f"\nEthical dilemma:\n{dilemma}")
    
    ethical.ingest(dilemma)
    
    print("\nPerforming multi-framework ethical analysis...")
    result = await ethical.reason_async()
    
    print(f"\n{'='*40}")
    print("Ethical Analysis Result:")
    print(f"{'='*40}")
    
    print(f"\nFramework Assessments:")
    for belief, confidence in result.belief_updates.items():
        print(f"  [{confidence:.2f}] {belief[:80]}")
    
    print(f"\nInsights:")
    for insight in result.insights:
        print(f"  • {insight[:100]}")
    
    if result.contradictions:
        print(f"\nEthical Tensions:")
        for c in result.contradictions:
            print(f"  ⚖ {c.explanation}")


async def adversarial_analysis_example():
    """Demonstrate adversarial thinking with RAG."""
    print("\n" + "=" * 60)
    print("Example 5: RAG-Enhanced Adversarial Thinking")
    print("=" * 60)
    
    adversarial = RAGAdversarialThinkingModule()
    
    # Index threat patterns
    threat_knowledge = [
        "Phishing attacks often use urgency and authority to bypass critical thinking.",
        "Social engineering exploits human psychology rather than technical vulnerabilities.",
        "Supply chain attacks compromise trusted software update mechanisms.",
        "Deepfakes can impersonate executives for business email compromise.",
        "Insider threats account for a significant portion of security breaches.",
        "Zero-day exploits target unknown vulnerabilities before patches exist.",
    ]
    
    print("\nIndexing threat intelligence...")
    await adversarial.index_knowledge(threat_knowledge)
    
    scenario = """
    A CEO receives an urgent email from the CFO requesting an immediate 
    wire transfer of $500,000 to a new vendor. The email includes:
    - The CFO's correct email address
    - Reference to a real ongoing project
    - A deadline of 2 hours
    - Instructions to keep the transfer confidential
    """
    
    print(f"\nScenario to analyze:\n{scenario}")
    
    adversarial.ingest(scenario)
    
    print("\nPerforming adversarial threat analysis...")
    result = await adversarial.reason_async()
    
    print(f"\n{'='*40}")
    print("Threat Analysis Result:")
    print(f"{'='*40}")
    
    print(f"\nThreat Indicators:")
    for belief, confidence in result.belief_updates.items():
        severity = "🔴" if confidence > 0.7 else "🟡" if confidence > 0.4 else "🟢"
        print(f"  {severity} [{confidence:.2f}] {belief}")
    
    print(f"\nSecurity Insights:")
    for insight in result.insights:
        print(f"  • {insight}")


async def contradiction_resolution_example():
    """Demonstrate LLM-based contradiction resolution."""
    print("\n" + "=" * 60)
    print("Example 6: LLM Contradiction Resolution")
    print("=" * 60)
    
    from THINKING_MODULE.core.base import Contradiction
    
    mesh = LLMMeshEngine()
    
    # A contradiction to resolve
    contradiction = Contradiction(
        belief_a="AI should be transparent and explainable to build trust",
        belief_b="AI models are too complex to fully explain, making full transparency impossible",
        severity=0.7,
        explanation="Tension between transparency goals and technical limitations"
    )
    
    print(f"\nContradiction to resolve:")
    print(f"  A: {contradiction.belief_a}")
    print(f"  B: {contradiction.belief_b}")
    print(f"  Severity: {contradiction.severity}")
    
    print("\nResolving with LLM...")
    resolution = await mesh.resolve_contradiction(
        contradiction,
        context="Designing AI governance policies for enterprise deployment"
    )
    
    print(f"\n{'='*40}")
    print("Resolution:")
    print(f"{'='*40}")
    
    print(f"\nTruly contradictory: {resolution.get('truly_contradictory', 'unknown')}")
    print(f"Preferred belief: {resolution.get('preferred_belief', 'unknown')}")
    print(f"\nExplanation: {resolution.get('explanation', 'N/A')[:300]}...")
    
    if resolution.get('synthesis'):
        print(f"\nSynthesis: {resolution['synthesis']}")


async def main():
    """Run all examples."""
    print("=" * 60)
    print("LLM_FRAMEWORK + THINKING_MODULE Integration Examples")
    print("=" * 60)
    print("\nNote: Examples requiring API calls will only work with valid API keys.")
    print("Set OPENAI_API_KEY environment variable to run LLM examples.")
    
    # Check for API key
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        print("\n⚠ No OPENAI_API_KEY found. Running demo mode with placeholders.")
        print("  Set the environment variable to run full examples.")
        
        # Show what would be demonstrated
        print("\nExamples that would be run:")
        print("  1. LLM-Enhanced Mesh Engine")
        print("  2. Semantic Module Routing")
        print("  3. RAG-Enhanced Critical Thinking")
        print("  4. RAG-Enhanced Ethical Thinking")
        print("  5. RAG-Enhanced Adversarial Thinking")
        print("  6. LLM Contradiction Resolution")
        return
    
    try:
        await basic_llm_mesh_example()
        await semantic_routing_example()
        await rag_thinking_example()
        await ethical_analysis_example()
        await adversarial_analysis_example()
        await contradiction_resolution_example()
    except Exception as e:
        print(f"\nError running example: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("All examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

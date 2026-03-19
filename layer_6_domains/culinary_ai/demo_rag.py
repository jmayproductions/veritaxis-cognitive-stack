"""
YES_CHEF RAG System Demo
Demonstrates the S-tier recipe and cooking intelligence RAG capabilities
"""
import sys
sys.path.insert(0, '.')

from engines.rag_seeder import initialize_rag_system
from engines.rag_engine import RAGQuery, RetrievalStrategy, KnowledgeType
from engines.rag_recipe_generator import RAGRecipeGenerator, RAGCookingAssistant


def print_section(title: str):
    """Print a formatted section header"""
    print(f"\n{'='*70}")
    print(f"{title:^70}")
    print(f"{'='*70}\n")


def demo_semantic_search(rag):
    """Demonstrate semantic recipe search"""
    print_section("SEMANTIC RECIPE SEARCH")
    
    queries = [
        ("pasta dish", "italian"),
        ("umami sauce", "japanese"),
        ("butter sauce", "french"),
    ]
    
    for query_text, cuisine in queries:
        query = RAGQuery(
            query_text=query_text,
            strategy=RetrievalStrategy.SEMANTIC,
            cuisine_filter=cuisine,
            max_results=3,
            min_relevance=0.2  # Lower threshold for TF-IDF
        )
        
        results = rag.retrieve(query)
        print(f"Query: '{query_text}' ({cuisine})")
        print(f"Found {len(results.documents)} results in {results.retrieval_time_ms:.1f}ms:")
        
        for doc in results.documents:
            print(f"  • {doc.title}")
            print(f"    Relevance: {doc.relevance_score:.3f}")
            if hasattr(doc, 'ingredients') and doc.ingredients:
                print(f"    Key ingredients: {', '.join(doc.ingredients[:3])}")
        print()


def demo_technique_search(rag):
    """Demonstrate technique retrieval"""
    print_section("TECHNIQUE KNOWLEDGE RETRIEVAL")
    
    queries = ["emulsification", "maillard", "reduction"]
    
    for query_text in queries:
        query = RAGQuery(
            query_text=query_text,
            strategy=RetrievalStrategy.KEYWORD,
            knowledge_types=[KnowledgeType.TECHNIQUE],
            max_results=2,
            min_relevance=0.3
        )
        
        results = rag.retrieve(query)
        print(f"Query: '{query_text}'")
        
        if results.documents:
            doc = results.documents[0]
            print(f"  Technique: {doc.title}")
            print(f"  Description: {doc.content[:120]}...")
            if hasattr(doc, 'required_equipment') and doc.required_equipment:
                print(f"  Equipment: {', '.join(doc.required_equipment)}")
        else:
            print(f"  No results found")
        print()


def demo_hybrid_search(rag):
    """Demonstrate hybrid semantic + keyword search"""
    print_section("HYBRID SEARCH (Semantic + Keyword)")
    
    query = RAGQuery(
        query_text="cheese pepper pasta italian",
        strategy=RetrievalStrategy.HYBRID,
        cuisine_filter="italian",
        max_results=3,
        min_relevance=0.25
    )
    
    results = rag.retrieve(query)
    print(f"Query: '{query.query_text}'")
    print(f"Strategy: Hybrid (70% semantic, 30% keyword)")
    print(f"Found {len(results.documents)} results:\n")
    
    for doc in results.documents:
        print(f"  • {doc.title}")
        print(f"    Relevance: {doc.relevance_score:.3f}")
        print(f"    Content: {doc.content[:100]}...")
        print()


def demo_cooking_assistant(rag):
    """Demonstrate RAG-powered cooking assistant"""
    print_section("RAG COOKING ASSISTANT Q&A")
    
    assistant = RAGCookingAssistant(rag)
    
    questions = [
        "How do I make a proper emulsion?",
        "What is miso paste used for?",
        "Tell me about deglazing",
        "What should I know about confit?",
    ]
    
    for question in questions:
        print(f"Q: {question}")
        
        # Retrieve with lower threshold
        query = RAGQuery(
            query_text=question,
            strategy=RetrievalStrategy.HYBRID,
            max_results=3,
            min_relevance=0.2
        )
        
        results = rag.retrieve(query)
        
        if results.documents:
            doc = results.documents[0]
            print(f"A: {doc.content}")
            print(f"   Source: {doc.title} ({doc.knowledge_type.value})")
            print(f"   Relevance: {doc.relevance_score:.3f}")
        else:
            print(f"A: No specific knowledge found.")
        
        print()


def demo_knowledge_graph(rag):
    """Demonstrate knowledge graph relationships"""
    print_section("KNOWLEDGE GRAPH RELATIONSHIPS")
    
    # Show recipe connections
    print("Recipe Relationships:")
    
    for recipe_id in list(rag.knowledge_graph.graph.keys())[:5]:
        doc = rag.vector_store.get_document(recipe_id)
        if doc and doc.knowledge_type == KnowledgeType.RECIPE:
            print(f"\n  {doc.title}:")
            
            # Get relationships from graph directly
            if recipe_id in rag.knowledge_graph.graph:
                relations = rag.knowledge_graph.graph[recipe_id]
                
                if 'uses_ingredient' in relations:
                    ingredients = relations['uses_ingredient'][:3]
                    print(f"    Ingredients: {', '.join(ingredients)}")
                
                if 'uses_technique' in relations:
                    techniques = relations['uses_technique']
                    print(f"    Techniques: {', '.join(techniques)}")


def demo_rag_stats(rag):
    """Show RAG system statistics"""
    print_section("RAG SYSTEM STATISTICS")
    
    stats = rag.get_stats()
    
    print(f"Total Documents: {stats['total_documents']}")
    print(f"\nBy Type:")
    for k_type, count in stats['by_type'].items():
        print(f"  • {k_type}: {count}")
    
    print(f"\nBy Cuisine:")
    for cuisine, count in stats['by_cuisine'].items():
        print(f"  • {cuisine}: {count}")
    
    print(f"\nQuery Cache Size: {stats['cache_size']}")
    print(f"Knowledge Graph Nodes: {stats['graph_nodes']}")


def main():
    """Run complete RAG demo"""
    print("\n" + "="*70)
    print("YES_CHEF RAG SYSTEM DEMONSTRATION".center(70))
    print("S-Tier Recipe & Cooking Intelligence".center(70))
    print("="*70 + "\n")
    
    print("Initializing RAG system...")
    rag = initialize_rag_system()
    print("✓ RAG system ready!\n")
    
    # Run all demos
    demo_rag_stats(rag)
    demo_semantic_search(rag)
    demo_technique_search(rag)
    demo_hybrid_search(rag)
    demo_knowledge_graph(rag)
    demo_cooking_assistant(rag)
    
    print_section("DEMO COMPLETE")
    print("The RAG system is ready for integration with YES_CHEF v1.2.0")
    print("\nKey Features:")
    print("  ✓ Semantic recipe search across multiple cuisines")
    print("  ✓ Technique knowledge retrieval")
    print("  ✓ Hybrid search combining semantic + keyword matching")
    print("  ✓ Knowledge graph for ingredient/technique relationships")
    print("  ✓ Context-aware cooking Q&A assistant")
    print("  ✓ Query caching for performance")
    print("  ✓ 29 curated S-tier culinary knowledge documents")
    print("\nNext Steps:")
    print("  → Integrate with main YesChef class")
    print("  → Add RAG-powered recipe generation")
    print("  → Upgrade to production embeddings (sentence-transformers)")
    print()


if __name__ == "__main__":
    main()

"""
Quick test for Kitchen Copilot
Tests the natural language interface without starting the full API server
"""
import sys
sys.path.insert(0, ".")

from services.kitchen_copilot import KitchenCopilot

def test_copilot():
    """Test Kitchen Copilot with sample queries"""
    print("=" * 70)
    print("KITCHEN COPILOT TEST")
    print("=" * 70)
    
    copilot = KitchenCopilot()
    
    # Test queries
    test_queries = [
        "What can I make with chicken and garlic?",
        "Show me easy Italian recipes under 30 minutes",
        "I'm vegan, what should I cook tonight?",
        "How do I properly sear a steak?",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n[TEST {i}] Query: {query}")
        print("-" * 70)
        
        try:
            response = copilot.ask(query)
            print(f"Answer: {response.answer[:200]}...")
            print(f"Recipes Found: {len(response.recipes)}")
            if response.recipes:
                print(f"Top Recipe: {response.recipes[0].get('recipe_name', 'N/A')}")
            print(f"Suggestions: {', '.join(response.suggestions[:2])}")
        except Exception as e:
            print(f"ERROR: {e}")
        
        print("-" * 70)
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    test_copilot()

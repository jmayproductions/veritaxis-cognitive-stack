#!/usr/bin/env python3
"""
Test Kitchen Copilot with debug output
"""
from services.kitchen_copilot import KitchenCopilot

copilot = KitchenCopilot()

# Test technique question
query = "How do I properly sear a steak?"
print(f"Query: {query}")
print(f"RAG documents available: {len(copilot.rag.vector_store.documents)}")

# Call RAG directly
from engines.rag_engine import RAGQuery, RetrievalStrategy
rag_query = RAGQuery(
    query_text=query,
    max_results=3,
    strategy=RetrievalStrategy.SEMANTIC
)

rag_result = copilot.rag.retrieve(rag_query)
print(f"\nDirect RAG Result:")
print(f"  Documents found: {len(rag_result.documents)}")
for i, doc in enumerate(rag_result.documents[:3], 1):
    print(f"  {i}. {doc.title[:50]}: {doc.relevance_score:.4f}")

# Now call copilot
print(f"\nCopilot Response:")
response = copilot.ask(query)
print(f"  Answer: {response.answer[:100]}")
print(f"  Recipes: {len(response.recipes)}")
print(f"  Suggestions: {response.suggestions}")

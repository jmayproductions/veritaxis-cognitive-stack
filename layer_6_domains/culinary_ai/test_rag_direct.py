#!/usr/bin/env python3
"""
Test RAG engine directly
"""
from engines.rag_engine import RAGEngine, RAGQuery, RetrievalStrategy

rag = RAGEngine()

# Test technique search
query = RAGQuery(
    query_text="how to sear steak",
    strategy=RetrievalStrategy.SEMANTIC,
    max_results=5
)

print("Testing RAG Query: 'how to sear steak'")
print("="*60)

result = rag.retrieve(query)
print(f"Results found: {len(result.documents)}")
print(f"Total available: {result.total_found}")

for i, doc in enumerate(result.documents, 1):
    print(f"\n[Result {i}]")
    print(f"Type: {doc.knowledge_type}")
    print(f"Title: {doc.title}")
    print(f"Relevance: {doc.relevance_score}")
    print(f"Content preview: {doc.content[:100]}...")


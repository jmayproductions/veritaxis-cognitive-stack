#!/usr/bin/env python3
"""
Debug RAG search
"""
from engines.rag_engine import RAGEngine
import numpy as np

rag = RAGEngine()

# Check vector store directly
vs = rag.vector_store
print(f"Documents in store: {len(vs.documents)}")
print(f"Embeddings in store: {len(vs.embeddings)}")
print(f"Type index: {len(vs.index_by_type)}")

# List all types
for t, ids in vs.index_by_type.items():
    print(f"  {t}: {len(ids)} docs")

# Try manual search
query_text = "how to sear steak"
query_emb = rag.embedding_engine.embed(query_text)
print(f"\nQuery embedding shape: {query_emb.shape}")
print(f"Query embedding sample: {query_emb[:5]}")

# Search manually
results = vs.search(query_emb, top_k=5)
print(f"\nManual search results: {len(results)}")
for doc_id, score in results:
    doc = vs.get_document(doc_id)
    print(f"  {doc.title[:50]}: {score:.4f}")

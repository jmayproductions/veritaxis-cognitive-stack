"""Check current vector store status"""
from engines.rag_engine import VectorStore, SimpleEmbeddingEngine

try:
    engine = SimpleEmbeddingEngine()
    vs = VectorStore(engine)
    print(f"Vector store loaded: {len(vs.documents)} documents")
    print(f"Knowledge types: {list(vs.index_by_type.keys())}")
    
    # Count by type
    for k_type, doc_ids in vs.index_by_type.items():
        print(f"  {k_type}: {len(doc_ids)} documents")
    
    print(f"\nCuisines indexed: {len(vs.index_by_cuisine)}")
    for cuisine, doc_ids in list(vs.index_by_cuisine.items())[:10]:
        print(f"  {cuisine}: {len(doc_ids)} documents")
        
except Exception as e:
    print(f"Error: {e}")

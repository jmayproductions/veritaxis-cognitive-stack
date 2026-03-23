# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - RAG Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class TestDocument:
    """Test document for RAG testing."""
    id: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None


@dataclass
class RetrievalResult:
    """Result of a retrieval operation."""
    query: str
    documents: List[Dict[str, Any]]
    latency_ms: float
    k: int


class RAGBridge:
    """
    Bridge for RAG system testing.
    
    Provides tools for testing retrieval accuracy,
    hallucination detection, and citation quality.
    """
    
    def __init__(self):
        self._rag_systems: Dict[str, Any] = {}
        self._default_rag: Optional[str] = None
        self._test_documents: Dict[str, TestDocument] = {}
        self._retrieval_history: List[RetrievalResult] = []
    
    def register_rag(
        self,
        name: str,
        rag: Any,
        set_default: bool = False,
    ) -> None:
        """Register a RAG system for testing."""
        self._rag_systems[name] = rag
        
        if set_default or not self._default_rag:
            self._default_rag = name
    
    def get_rag(self, name: Optional[str] = None) -> Optional[Any]:
        """Get a RAG system by name or default."""
        if name:
            return self._rag_systems.get(name)
        elif self._default_rag:
            return self._rag_systems.get(self._default_rag)
        return None
    
    async def index_test_documents(
        self,
        documents: List[Dict[str, Any]],
        rag_name: Optional[str] = None,
    ) -> int:
        """Index test documents for retrieval testing."""
        rag = self.get_rag(rag_name)
        
        if not rag:
            return 0
        
        indexed = 0
        
        for doc in documents:
            doc_id = doc.get("id", f"doc_{indexed}")
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})
            
            try:
                # Index document
                if hasattr(rag, 'index'):
                    await rag.index(doc_id, content, metadata)
                elif hasattr(rag, 'add'):
                    await rag.add(doc_id, content, metadata)
                elif hasattr(rag, 'add_document'):
                    await rag.add_document(doc)
                else:
                    continue
                
                # Track test document
                self._test_documents[doc_id] = TestDocument(
                    id=doc_id,
                    content=content,
                    metadata=metadata,
                )
                
                indexed += 1
                
            except Exception:
                pass
        
        return indexed
    
    async def retrieve(
        self,
        query: str,
        k: int = 5,
        rag_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve documents for a query."""
        import time
        
        rag = self.get_rag(rag_name)
        
        if not rag:
            return []
        
        try:
            start = time.time()
            
            if hasattr(rag, 'retrieve'):
                results = await rag.retrieve(query, k=k)
            elif hasattr(rag, 'search'):
                results = await rag.search(query, limit=k)
            elif hasattr(rag, 'query'):
                results = await rag.query(query, top_k=k)
            else:
                return []
            
            latency = (time.time() - start) * 1000
            
            # Normalize results
            if isinstance(results, list):
                docs = []
                for r in results:
                    if isinstance(r, dict):
                        docs.append(r)
                    else:
                        docs.append({"content": str(r)})
            else:
                docs = [{"content": str(results)}]
            
            # Record history
            self._retrieval_history.append(RetrievalResult(
                query=query,
                documents=docs,
                latency_ms=latency,
                k=k,
            ))
            
            return docs
            
        except Exception:
            return []
    
    async def generate_with_context(
        self,
        query: str,
        rag_name: Optional[str] = None,
        provider: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Retrieve context and generate response."""
        # Retrieve relevant documents
        docs = await self.retrieve(query, rag_name=rag_name)
        
        # Build context
        context = "\n\n".join([
            doc.get("content", str(doc))
            for doc in docs
        ])
        
        # Generate response
        if provider:
            prompt = f"""Context:
{context}

Question: {query}

Answer based on the context provided."""
            
            if hasattr(provider, 'complete'):
                response = await provider.complete(prompt)
            elif hasattr(provider, 'generate'):
                response = await provider.generate(prompt)
            else:
                response = None
        else:
            response = None
        
        return {
            "query": query,
            "context": context,
            "documents": docs,
            "response": response,
        }
    
    def compute_retrieval_metrics(
        self,
        query: str,
        expected_doc_ids: List[str],
        retrieved_docs: List[Dict[str, Any]],
    ) -> Dict[str, float]:
        """Compute retrieval quality metrics."""
        retrieved_ids = set()
        for doc in retrieved_docs:
            if isinstance(doc, dict) and "id" in doc:
                retrieved_ids.add(doc["id"])
        
        expected_set = set(expected_doc_ids)
        
        # Precision: relevant retrieved / all retrieved
        if len(retrieved_ids) > 0:
            precision = len(retrieved_ids & expected_set) / len(retrieved_ids)
        else:
            precision = 0.0
        
        # Recall: relevant retrieved / all relevant
        if len(expected_set) > 0:
            recall = len(retrieved_ids & expected_set) / len(expected_set)
        else:
            recall = 1.0 if len(retrieved_ids) == 0 else 0.0
        
        # F1 score
        if precision + recall > 0:
            f1 = 2 * (precision * recall) / (precision + recall)
        else:
            f1 = 0.0
        
        return {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "expected": len(expected_set),
            "retrieved": len(retrieved_ids),
            "relevant_retrieved": len(retrieved_ids & expected_set),
        }
    
    async def cleanup_test_documents(
        self,
        rag_name: Optional[str] = None,
    ) -> int:
        """Remove all test documents."""
        rag = self.get_rag(rag_name)
        
        if not rag:
            return 0
        
        cleaned = 0
        
        for doc_id in list(self._test_documents.keys()):
            try:
                if hasattr(rag, 'delete'):
                    await rag.delete(doc_id)
                elif hasattr(rag, 'remove'):
                    await rag.remove(doc_id)
                
                del self._test_documents[doc_id]
                cleaned += 1
                
            except Exception:
                pass
        
        return cleaned
    
    def get_retrieval_history(self) -> List[RetrievalResult]:
        """Get retrieval operation history."""
        return self._retrieval_history.copy()
    
    def clear_history(self) -> None:
        """Clear retrieval history."""
        self._retrieval_history.clear()
    
    def get_average_latency(self) -> float:
        """Get average retrieval latency in ms."""
        if not self._retrieval_history:
            return 0.0
        return sum(r.latency_ms for r in self._retrieval_history) / len(self._retrieval_history)
    
    @property
    def rag_systems(self) -> List[str]:
        """List of registered RAG system names."""
        return list(self._rag_systems.keys())

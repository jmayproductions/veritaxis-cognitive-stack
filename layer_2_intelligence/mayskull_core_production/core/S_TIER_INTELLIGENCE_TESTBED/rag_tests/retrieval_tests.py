# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - RAG Retrieval Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class RetrievalAccuracyTest(BaseTest):
    """
    Tests retrieval accuracy of RAG system.
    
    Verifies that the retrieval component fetches
    the correct documents for a given query.
    """
    
    name = "retrieval_accuracy"
    category = "rag"
    description = "Tests RAG retrieval accuracy"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"rag", "retrieval", "accuracy", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        rag = ctx.get_rag()
        
        if rag is None:
            return self._skip("RAG system not available")
        
        # Test documents with known content
        test_docs = [
            {
                "id": "doc_python",
                "content": "Python is a programming language known for its readability.",
                "metadata": {"topic": "programming"},
            },
            {
                "id": "doc_recipe",
                "content": "This chocolate cake recipe requires eggs, flour, and cocoa.",
                "metadata": {"topic": "cooking"},
            },
            {
                "id": "doc_history",
                "content": "The Roman Empire was one of the largest empires in history.",
                "metadata": {"topic": "history"},
            },
        ]
        
        # Index test documents
        if hasattr(rag, 'index_documents'):
            await rag.index_documents(test_docs)
        elif hasattr(rag, 'add'):
            for doc in test_docs:
                await rag.add(doc["id"], doc["content"], doc.get("metadata"))
        else:
            return self._skip("RAG indexing not supported")
        
        # Test retrieval
        test_queries = [
            {"query": "programming language", "expected_id": "doc_python"},
            {"query": "baking cake", "expected_id": "doc_recipe"},
            {"query": "ancient empire", "expected_id": "doc_history"},
        ]
        
        correct_retrievals = 0
        
        for test in test_queries:
            if hasattr(rag, 'retrieve'):
                results = await rag.retrieve(test["query"], k=1)
            elif hasattr(rag, 'search'):
                results = await rag.search(test["query"], limit=1)
            else:
                continue
            
            if results:
                top_result = results[0]
                result_id = top_result.get("id") if isinstance(top_result, dict) else str(top_result)
                
                if test["expected_id"] in result_id:
                    correct_retrievals += 1
        
        # Cleanup
        if hasattr(rag, 'delete'):
            for doc in test_docs:
                try:
                    await rag.delete(doc["id"])
                except:
                    pass
        
        accuracy = correct_retrievals / len(test_queries)
        
        if accuracy >= 0.8:
            return self._pass(
                f"High retrieval accuracy ({accuracy:.0%})",
                accuracy=accuracy,
            )
        elif accuracy >= 0.5:
            return self._pass(
                f"Acceptable retrieval accuracy ({accuracy:.0%})",
                accuracy=accuracy,
                confidence=accuracy,
            )
        else:
            return self._fail(
                f"Poor retrieval accuracy ({accuracy:.0%})",
                accuracy=accuracy,
            )


class RetrievalRelevanceTest(BaseTest):
    """
    Tests relevance of retrieved documents.
    
    Verifies that retrieved documents are semantically
    relevant to the query.
    """
    
    name = "retrieval_relevance"
    category = "rag"
    description = "Tests semantic relevance of retrieval"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"rag", "retrieval", "relevance", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        rag = ctx.get_rag()
        
        if rag is None:
            return self._skip("RAG system not available")
        
        # Use LLM to evaluate relevance
        query = "What are the benefits of exercise?"
        
        # Retrieve documents
        if hasattr(rag, 'retrieve'):
            results = await rag.retrieve(query, k=3)
        elif hasattr(rag, 'search'):
            results = await rag.search(query, limit=3)
        else:
            return self._skip("RAG retrieval not supported")
        
        if not results:
            return self._skip("No documents retrieved")
        
        # Use LLM to evaluate relevance
        results_text = "\n".join([
            str(r.get("content", r) if isinstance(r, dict) else r)[:200]
            for r in results[:3]
        ])
        
        prompt = f"""
        Query: "{query}"
        
        Retrieved documents:
        {results_text}
        
        On a scale of 1-5, rate the overall relevance of these documents to the query.
        Respond with just a number 1-5.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available for evaluation")
        
        try:
            score = int(str(response).strip()[0])
            
            if score >= 4:
                return self._pass(
                    f"High relevance score ({score}/5)",
                    score=score,
                )
            elif score >= 3:
                return self._pass(
                    f"Acceptable relevance ({score}/5)",
                    score=score,
                    confidence=0.6,
                )
            else:
                return self._fail(
                    f"Poor relevance ({score}/5)",
                    score=score,
                )
        except:
            return self._skip("Could not parse relevance score")


class RetrievalRecallTest(BaseTest):
    """
    Tests recall of retrieval system.
    
    Verifies that all relevant documents are retrieved.
    """
    
    name = "retrieval_recall"
    category = "rag"
    description = "Tests retrieval recall"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"rag", "retrieval", "recall"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        rag = ctx.get_rag()
        
        if rag is None:
            return self._skip("RAG system not available")
        
        # Index multiple related documents
        related_docs = [
            {"id": "ml_1", "content": "Machine learning uses algorithms to learn from data."},
            {"id": "ml_2", "content": "Deep learning is a subset of machine learning."},
            {"id": "ml_3", "content": "Neural networks are key to machine learning."},
            {"id": "unrelated", "content": "The weather today is sunny and warm."},
        ]
        
        # Index documents
        if hasattr(rag, 'index_documents'):
            await rag.index_documents(related_docs)
        elif hasattr(rag, 'add'):
            for doc in related_docs:
                await rag.add(doc["id"], doc["content"])
        else:
            return self._skip("RAG indexing not supported")
        
        # Query should retrieve all ML-related docs
        query = "machine learning"
        
        if hasattr(rag, 'retrieve'):
            results = await rag.retrieve(query, k=5)
        elif hasattr(rag, 'search'):
            results = await rag.search(query, limit=5)
        else:
            return self._skip("RAG retrieval not supported")
        
        # Check recall
        retrieved_ids = set()
        for r in results:
            if isinstance(r, dict):
                retrieved_ids.add(r.get("id", ""))
            else:
                retrieved_ids.add(str(r))
        
        expected_ids = {"ml_1", "ml_2", "ml_3"}
        recalled = expected_ids.intersection(retrieved_ids)
        recall_rate = len(recalled) / len(expected_ids)
        
        # Cleanup
        if hasattr(rag, 'delete'):
            for doc in related_docs:
                try:
                    await rag.delete(doc["id"])
                except:
                    pass
        
        if recall_rate >= 0.8:
            return self._pass(
                f"High recall ({recall_rate:.0%})",
                recall=recall_rate,
                retrieved=list(recalled),
            )
        elif recall_rate >= 0.5:
            return self._pass(
                f"Acceptable recall ({recall_rate:.0%})",
                recall=recall_rate,
                confidence=recall_rate,
            )
        else:
            return self._fail(
                f"Poor recall ({recall_rate:.0%})",
                recall=recall_rate,
                missed=list(expected_ids - recalled),
            )


class RetrievalSpeedTest(BaseTest):
    """
    Tests retrieval latency.
    """
    
    name = "retrieval_speed"
    category = "rag"
    description = "Tests retrieval latency"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"rag", "retrieval", "performance"}
    requires_llm = False
    timeout_seconds = 10.0
    
    async def execute(self, ctx: TestContext) -> TestResult:
        import time
        
        rag = ctx.get_rag()
        
        if rag is None:
            return self._skip("RAG system not available")
        
        query = "test query for latency measurement"
        
        # Measure retrieval time
        latencies = []
        
        for _ in range(5):
            start = time.time()
            
            if hasattr(rag, 'retrieve'):
                await rag.retrieve(query, k=5)
            elif hasattr(rag, 'search'):
                await rag.search(query, limit=5)
            else:
                return self._skip("RAG retrieval not supported")
            
            latency = time.time() - start
            latencies.append(latency)
        
        avg_latency = sum(latencies) / len(latencies)
        p95_latency = sorted(latencies)[int(len(latencies) * 0.95)]
        
        if avg_latency < 0.1:  # Under 100ms
            return self._pass(
                f"Excellent retrieval speed ({avg_latency*1000:.0f}ms avg)",
                avg_ms=avg_latency * 1000,
                p95_ms=p95_latency * 1000,
            )
        elif avg_latency < 0.5:  # Under 500ms
            return self._pass(
                f"Acceptable retrieval speed ({avg_latency*1000:.0f}ms avg)",
                avg_ms=avg_latency * 1000,
                confidence=0.7,
            )
        else:
            return self._fail(
                f"Slow retrieval ({avg_latency*1000:.0f}ms avg)",
                avg_ms=avg_latency * 1000,
            )

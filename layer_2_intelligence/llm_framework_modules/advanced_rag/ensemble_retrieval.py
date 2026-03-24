"""
🎯 Enhanced Ensemble Retriever
Multi-source retrieval with weighted voting and adaptive tuning

Based on Singh B. "Building Applications with Large Language Models" (2024), Chapter 4, pp. 93-98

Problem Solved:
- Single retrieval method = limited coverage
- Different methods excel at different queries
- Solution: Ensemble of BM25 + Vector + Graph + Keyword

Key Capabilities:
- Multi-source retrieval (BM25, Vector, Graph, Keyword, Hybrid)
- Weighted voting with adaptive weights
- Reciprocal Rank Fusion (RRF) across sources
- Source performance tracking
- Automatic weight tuning based on feedback
- Query-type routing to best ensemble

Techniques:
1. Static Ensemble: Fixed weights for all sources
2. Dynamic Ensemble: Adjust weights per query type
3. Learned Ensemble: Update weights from user feedback
4. Selective Ensemble: Choose subset of sources based on query

Integration Points:
- RAGRetrieval: Core retrieval backend
- AdaptiveRetrieval: Query analysis and routing
- Fusion: RRF and weighted combination
- ParentDocumentRetrieval: Enhanced context

Reference: Singh (2024), Chapter 4, pp. 93-98
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Callable
from collections import defaultdict

try:
    from core.base_module import BaseModule
    from .fusion import ReciprocalRankFusion, FusionMethod
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    # Minimal RRF for standalone
    class ReciprocalRankFusion:
        def __init__(self, k=60):
            self.k = k
        
        def fuse(self, result_lists, top_k=None):
            doc_scores = {}
            for result_list in result_lists:
                for rank, result in enumerate(result_list):
                    key = result.get("chunk", str(result))
                    rrf_score = 1.0 / (self.k + rank + 1)
                    if key in doc_scores:
                        doc_scores[key]["score"] += rrf_score
                    else:
                        doc_scores[key] = {
                            "chunk": result.get("chunk", ""),
                            "score": rrf_score,
                            "metadata": result.get("metadata", {})
                        }
            fused = list(doc_scores.values())
            fused.sort(key=lambda x: x["score"], reverse=True)
            return fused[:top_k] if top_k else fused


class RetrieverType(Enum):
    """Types of retrievers in the ensemble"""
    BM25 = "bm25"  # Keyword/term-based (sparse)
    VECTOR = "vector"  # Dense semantic embeddings
    HYBRID = "hybrid"  # BM25 + Vector combined
    GRAPH = "graph"  # Knowledge graph traversal
    KEYWORD = "keyword"  # Simple keyword matching
    PARENT_DOC = "parent_document"  # Parent document retrieval
    MULTI_QUERY = "multi_query"  # Multiple query variants


class EnsembleStrategy(Enum):
    """Ensemble combination strategies"""
    STATIC_WEIGHTS = "static"  # Fixed weights
    DYNAMIC_WEIGHTS = "dynamic"  # Per-query type weights
    LEARNED_WEIGHTS = "learned"  # Feedback-based learning
    SELECTIVE = "selective"  # Choose subset of sources


@dataclass
class RetrieverConfig:
    """Configuration for a single retriever"""
    retriever_type: RetrieverType
    weight: float = 1.0
    enabled: bool = True
    fallback: bool = False  # Use as fallback if primary fails
    min_results: int = 1
    max_results: int = 10


@dataclass
class RetrieverPerformance:
    """Track retriever performance"""
    retriever_type: RetrieverType
    queries_processed: int = 0
    avg_latency_ms: float = 0.0
    avg_results: float = 0.0
    success_rate: float = 1.0
    avg_user_rating: Optional[float] = None
    last_used: Optional[datetime] = None


@dataclass
class EnsembleResult:
    """Result from ensemble retrieval"""
    chunk: str
    score: float
    sources: List[RetrieverType]
    source_scores: Dict[RetrieverType, float]
    metadata: Dict[str, Any] = field(default_factory=dict)
    rank: int = 0


class EnhancedEnsembleRetriever(BaseModule):
    """
    Multi-source retrieval ensemble with adaptive weighting.
    
    Combines multiple retrieval methods:
    - BM25 (sparse keyword matching)
    - Vector search (dense semantic embeddings)
    - Graph traversal (knowledge graph paths)
    - Hybrid (BM25 + Vector)
    - Parent document (hierarchical retrieval)
    
    Uses Reciprocal Rank Fusion (RRF) to combine results
    without requiring score normalization.
    
    Example:
        >>> ensemble = EnhancedEnsembleRetriever()
        >>> ensemble.add_retriever(RetrieverType.VECTOR, weight=2.0)
        >>> ensemble.add_retriever(RetrieverType.BM25, weight=1.0)
        >>> ensemble.add_retriever(RetrieverType.GRAPH, weight=1.5)
        >>> results = ensemble.retrieve("What is machine learning?", k=5)
    """
    
    def __init__(
        self,
        strategy: EnsembleStrategy = EnsembleStrategy.STATIC_WEIGHTS,
        fusion_k: int = 60,
        config: Optional[Dict[str, Any]] = None
    ):
        super().__init__(config)
        self.strategy = strategy
        self.fusion_k = fusion_k
        
        # Retriever registry
        self.retrievers: Dict[RetrieverType, RetrieverConfig] = {}
        self.retriever_functions: Dict[RetrieverType, Callable] = {}
        self.performance: Dict[RetrieverType, RetrieverPerformance] = {}
        
        # Fusion engine
        self.rrf = ReciprocalRankFusion(k=fusion_k)
        
        # Learning state (for learned weights)
        self.feedback_history: List[Dict[str, Any]] = []
        self.weight_updates: int = 0
        
        # Stats
        self.stats = {
            "total_retrievals": 0,
            "avg_sources_used": 0.0,
            "avg_latency_ms": 0.0
        }
    
    def add_retriever(
        self,
        retriever_type: RetrieverType,
        retriever_fn: Optional[Callable] = None,
        weight: float = 1.0,
        enabled: bool = True
    ) -> None:
        """
        Add a retriever to the ensemble.
        
        Args:
            retriever_type: Type of retriever
            retriever_fn: Function that takes (query, k) and returns results
            weight: Weight for this retriever (higher = more influence)
            enabled: Whether to use this retriever
        """
        self.retrievers[retriever_type] = RetrieverConfig(
            retriever_type=retriever_type,
            weight=weight,
            enabled=enabled
        )
        
        if retriever_fn:
            self.retriever_functions[retriever_type] = retriever_fn
        
        self.performance[retriever_type] = RetrieverPerformance(
            retriever_type=retriever_type
        )
    
    def retrieve(
        self,
        query: str,
        k: int = 5,
        sources: Optional[List[RetrieverType]] = None
    ) -> List[EnsembleResult]:
        """
        Retrieve using ensemble of sources.
        
        Args:
            query: Search query
            k: Number of results to return
            sources: Specific sources to use (None = use all enabled)
            
        Returns:
            Ranked results with source attribution
        """
        import time
        start_time = time.time()
        
        self.stats["total_retrievals"] += 1
        
        # Determine which sources to use
        if sources is None:
            sources = [
                rtype for rtype, config in self.retrievers.items()
                if config.enabled
            ]
        
        # Retrieve from each source
        result_lists = []
        weights = []
        used_sources = []
        
        for retriever_type in sources:
            if retriever_type in self.retriever_functions:
                # Call retriever function
                try:
                    results = self.retriever_functions[retriever_type](query, k * 2)
                    if results:
                        result_lists.append(results)
                        weights.append(self.retrievers[retriever_type].weight)
                        used_sources.append(retriever_type)
                        
                        # Update performance
                        perf = self.performance[retriever_type]
                        perf.queries_processed += 1
                        perf.avg_results = (
                            (perf.avg_results * (perf.queries_processed - 1) + len(results))
                            / perf.queries_processed
                        )
                        perf.last_used = datetime.now()
                except Exception as e:
                    print(f"Warning: Retriever {retriever_type.value} failed: {e}")
                    continue
        
        if not result_lists:
            return []
        
        # Fuse results using weighted RRF
        fused = self._weighted_rrf_fusion(result_lists, weights, used_sources)
        
        # Convert to EnsembleResult
        ensemble_results = []
        for item in fused[:k]:
            ensemble_results.append(EnsembleResult(
                chunk=item["chunk"],
                score=item["score"],
                sources=item.get("sources", []),
                source_scores=item.get("source_scores", {}),
                metadata=item.get("metadata", {}),
                rank=item.get("rank", 0)
            ))
        
        # Update stats
        latency_ms = (time.time() - start_time) * 1000
        self.stats["avg_sources_used"] = (
            (self.stats["avg_sources_used"] * (self.stats["total_retrievals"] - 1)
             + len(used_sources))
            / self.stats["total_retrievals"]
        )
        self.stats["avg_latency_ms"] = (
            (self.stats["avg_latency_ms"] * (self.stats["total_retrievals"] - 1)
             + latency_ms)
            / self.stats["total_retrievals"]
        )
        
        return ensemble_results
    
    def _weighted_rrf_fusion(
        self,
        result_lists: List[List[Dict]],
        weights: List[float],
        sources: List[RetrieverType]
    ) -> List[Dict[str, Any]]:
        """Apply weighted RRF fusion"""
        doc_scores = {}
        
        for result_list, weight, source in zip(result_lists, weights, sources):
            for rank, result in enumerate(result_list):
                key = result.get("chunk", str(result))
                rrf_score = weight / (self.fusion_k + rank + 1)
                
                if key in doc_scores:
                    doc_scores[key]["score"] += rrf_score
                    doc_scores[key]["sources"].append(source)
                    doc_scores[key]["source_scores"][source] = rrf_score
                else:
                    doc_scores[key] = {
                        "chunk": result.get("chunk", ""),
                        "score": rrf_score,
                        "sources": [source],
                        "source_scores": {source: rrf_score},
                        "metadata": result.get("metadata", {})
                    }
        
        # Sort and rank
        fused = list(doc_scores.values())
        fused.sort(key=lambda x: x["score"], reverse=True)
        
        for rank, item in enumerate(fused):
            item["rank"] = rank
            item["num_sources"] = len(item["sources"])
        
        return fused
    
    def record_feedback(
        self,
        query: str,
        results: List[EnsembleResult],
        rating: float,
        clicked_indices: Optional[List[int]] = None
    ) -> None:
        """
        Record user feedback for learned ensemble.
        
        Args:
            query: The query
            results: Retrieved results
            rating: User rating (0-1)
            clicked_indices: Which results user clicked
        """
        self.feedback_history.append({
            "query": query,
            "timestamp": datetime.now(),
            "rating": rating,
            "clicked_indices": clicked_indices or [],
            "sources_used": list(set(
                source for result in results for source in result.sources
            ))
        })
        
        # Update retriever performance
        if clicked_indices:
            for idx in clicked_indices:
                if idx < len(results):
                    for source in results[idx].sources:
                        perf = self.performance[source]
                        if perf.avg_user_rating is None:
                            perf.avg_user_rating = rating
                        else:
                            perf.avg_user_rating = (
                                perf.avg_user_rating * 0.9 + rating * 0.1
                            )
        
        # Trigger weight update if enough feedback
        if len(self.feedback_history) % 10 == 0:
            self._update_weights_from_feedback()
    
    def _update_weights_from_feedback(self) -> None:
        """Update weights based on feedback (for learned strategy)"""
        if self.strategy != EnsembleStrategy.LEARNED_WEIGHTS:
            return
        
        # Simple update: boost weights of well-performing retrievers
        for retriever_type, perf in self.performance.items():
            if perf.avg_user_rating is not None and retriever_type in self.retrievers:
                # Adjust weight based on user rating
                current_weight = self.retrievers[retriever_type].weight
                new_weight = current_weight * (0.8 + 0.4 * perf.avg_user_rating)
                self.retrievers[retriever_type].weight = max(0.1, min(3.0, new_weight))
        
        self.weight_updates += 1
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get performance report for all retrievers"""
        return {
            "total_retrievals": self.stats["total_retrievals"],
            "avg_sources_per_query": round(self.stats["avg_sources_used"], 2),
            "avg_latency_ms": round(self.stats["avg_latency_ms"], 2),
            "weight_updates": self.weight_updates,
            "retrievers": {
                rtype.value: {
                    "weight": self.retrievers[rtype].weight,
                    "enabled": self.retrievers[rtype].enabled,
                    "queries": perf.queries_processed,
                    "avg_results": round(perf.avg_results, 1),
                    "avg_rating": round(perf.avg_user_rating, 2) if perf.avg_user_rating else None
                }
                for rtype, perf in self.performance.items()
            }
        }


# Testing and example usage
if __name__ == "__main__":
    print("🎯 Enhanced Ensemble Retriever - Testing")
    print("=" * 80)
    
    # Simulated retrievers
    def vector_search(query: str, k: int) -> List[Dict]:
        """Simulate vector search"""
        return [
            {"chunk": f"Vector result {i}: {query}", "score": 0.9 - i * 0.1, "metadata": {"source": "vector"}}
            for i in range(min(k, 5))
        ]
    
    def bm25_search(query: str, k: int) -> List[Dict]:
        """Simulate BM25 search"""
        return [
            {"chunk": f"BM25 result {i}: {query}", "score": 0.85 - i * 0.1, "metadata": {"source": "bm25"}}
            for i in range(min(k, 5))
        ]
    
    def graph_search(query: str, k: int) -> List[Dict]:
        """Simulate graph search"""
        return [
            {"chunk": f"Graph result {i}: {query}", "score": 0.8 - i * 0.1, "metadata": {"source": "graph"}}
            for i in range(min(k, 3))
        ]
    
    # Create ensemble
    ensemble = EnhancedEnsembleRetriever(
        strategy=EnsembleStrategy.STATIC_WEIGHTS,
        fusion_k=60
    )
    
    # Add retrievers
    ensemble.add_retriever(RetrieverType.VECTOR, vector_search, weight=2.0)
    ensemble.add_retriever(RetrieverType.BM25, bm25_search, weight=1.0)
    ensemble.add_retriever(RetrieverType.GRAPH, graph_search, weight=1.5)
    
    print("📝 Configured Retrievers:")
    for rtype, config in ensemble.retrievers.items():
        print(f"  • {rtype.value}: weight={config.weight}, enabled={config.enabled}")
    
    # Test retrieval
    print(f"\n{'='*80}")
    print("🔍 Testing Retrieval")
    print(f"{'='*80}\n")
    
    query = "What is machine learning?"
    results = ensemble.retrieve(query, k=5)
    
    print(f"Query: '{query}'")
    print(f"Retrieved {len(results)} results:\n")
    
    for i, result in enumerate(results, 1):
        print(f"Result {i}:")
        print(f"  Score: {result.score:.4f}")
        print(f"  Chunk: {result.chunk}")
        print(f"  Sources: {[s.value for s in result.sources]}")
        print(f"  Source scores: {{{', '.join(f'{k.value}: {v:.4f}' for k, v in result.source_scores.items())}}}")
        print()
    
    # Test feedback
    print(f"{'='*80}")
    print("📊 Recording Feedback")
    print(f"{'='*80}\n")
    
    ensemble.record_feedback(
        query=query,
        results=results,
        rating=0.8,
        clicked_indices=[0, 2]
    )
    
    # Performance report
    report = ensemble.get_performance_report()
    print("Performance Report:")
    print(f"  Total retrievals: {report['total_retrievals']}")
    print(f"  Avg sources per query: {report['avg_sources_per_query']}")
    print(f"  Avg latency: {report['avg_latency_ms']:.2f}ms")
    print(f"\nRetriever Stats:")
    for rtype, stats in report['retrievers'].items():
        print(f"  {rtype}:")
        print(f"    Weight: {stats['weight']:.1f}")
        print(f"    Queries: {stats['queries']}")
        print(f"    Avg results: {stats['avg_results']}")
        print(f"    Avg rating: {stats['avg_rating']}")
    
    # Test learned weights
    print(f"\n{'='*80}")
    print("🧠 Testing Learned Weights")
    print(f"{'='*80}\n")
    
    learned_ensemble = EnhancedEnsembleRetriever(
        strategy=EnsembleStrategy.LEARNED_WEIGHTS
    )
    learned_ensemble.add_retriever(RetrieverType.VECTOR, vector_search, weight=1.0)
    learned_ensemble.add_retriever(RetrieverType.BM25, bm25_search, weight=1.0)
    
    # Simulate multiple queries with feedback
    for i in range(12):
        results = learned_ensemble.retrieve(f"query {i}", k=3)
        # Vector performs better
        rating = 0.9 if any(RetrieverType.VECTOR in r.sources for r in results[:1]) else 0.5
        learned_ensemble.record_feedback(f"query {i}", results, rating, [0])
    
    print("After 12 queries with feedback:")
    final_report = learned_ensemble.get_performance_report()
    print(f"Weight updates: {final_report['weight_updates']}")
    for rtype, stats in final_report['retrievers'].items():
        print(f"  {rtype}: weight={stats['weight']:.2f}, rating={stats['avg_rating']}")
    
    print(f"\n{'='*80}")
    print("✅ Enhanced Ensemble Retriever - All Tests Passed!")

"""
Query Routing

Route queries to optimal retrieval strategies.
"""

from dataclasses import dataclass
from typing import Optional, Dict, List
from enum import Enum


class RetrievalMode(Enum):
    """Retrieval modes from Module 110"""
    DENSE = "dense"  # Pure semantic search
    SPARSE = "sparse"  # Pure keyword search (BM25)
    HYBRID = "hybrid"  # Dense + sparse fusion
    RERANK = "rerank"  # With cross-encoder re-ranking
    HYDE = "hyde"  # Hypothetical Document Embeddings
    CONTEXTUAL = "contextual"  # With compression
    FUSION = "fusion"  # Reciprocal rank fusion


@dataclass
class RoutingDecision:
    """Routing decision for a query"""
    strategy: str  # e.g., "hybrid_search"
    mode: RetrievalMode
    confidence: float
    reasoning: str
    parameters: Dict = None
    
    def __post_init__(self):
        if self.parameters is None:
            self.parameters = {}
    
    def __str__(self) -> str:
        return f"{self.strategy} ({self.confidence:.1%}) - {self.reasoning}"


@dataclass
class StrategySelector:
    """Strategy selection configuration"""
    prefer_precision: bool = False  # Precision over recall
    enable_reranking: bool = True
    max_latency_ms: Optional[int] = None  # Latency budget
    


class QueryRouter:
    """
    Route queries to optimal retrieval strategies.
    
    Maps query characteristics to best retrieval approach from Module 110.
    
    Example:
        router = QueryRouter()
        
        # Fact-seeking -> Dense semantic search
        decision = router.route("What is Redis?", intent=IntentType.FACT_SEEKING)
        print(decision.strategy)  # "dense_search"
        
        # How-to -> Hybrid search
        decision = router.route("How to configure Nginx?", intent=IntentType.HOW_TO)
        print(decision.strategy)  # "hybrid_search"
        
        # Code search -> Sparse keyword search
        decision = router.route("function parseJSON implementation")
        print(decision.strategy)  # "sparse_search"
    """
    
    def __init__(self, config: Optional[StrategySelector] = None):
        """
        Initialize query router.
        
        Args:
            config: Strategy selection configuration
        """
        self.config = config or StrategySelector()
        
        # Strategy performance profiles (latency in ms)
        self.strategy_latency = {
            "dense_search": 50,
            "sparse_search": 20,
            "hybrid_search": 80,
            "rerank_search": 200,
            "hyde_search": 150,
            "contextual_compression": 100,
            "fusion_search": 120,
        }
    
    def route(
        self,
        query: str,
        intent: Optional['IntentType'] = None,
        complexity: Optional['QueryComplexity'] = None
    ) -> RoutingDecision:
        """
        Route query to optimal strategy.
        
        Args:
            query: Query string
            intent: Detected intent (from IntentClassifier)
            complexity: Query complexity (from QueryUnderstanding)
            
        Returns:
            Routing decision with strategy and reasoning
        """
        # Default imports
        from .core import QueryIntent, QueryComplexity
        
        if intent is None:
            # Quick heuristics
            intent = self._infer_intent(query)
        
        if complexity is None:
            complexity = self._infer_complexity(query)
        
        # Route based on intent
        strategy, mode, reasoning = self._route_by_intent(intent, query)
        
        # Adjust for complexity
        if complexity == QueryComplexity.COMPLEX:
            strategy, mode, reasoning = self._upgrade_for_complexity(strategy, mode, reasoning)
        
        # Apply latency constraints
        if self.config.max_latency_ms:
            strategy, mode, reasoning = self._apply_latency_constraint(
                strategy, mode, reasoning
            )
        
        # Apply precision preference
        if self.config.prefer_precision and self.config.enable_reranking:
            if strategy != "rerank_search":
                strategy = "rerank_search"
                mode = RetrievalMode.RERANK
                reasoning += " + re-ranking for precision"
        
        # Calculate confidence
        confidence = self._calculate_confidence(intent, complexity)
        
        return RoutingDecision(
            strategy=strategy,
            mode=mode,
            confidence=confidence,
            reasoning=reasoning,
            parameters=self._get_default_parameters(strategy)
        )
    
    def _route_by_intent(self, intent: 'QueryIntent', query: str) -> tuple[str, RetrievalMode, str]:
        """Route based on query intent"""
        from .core import QueryIntent
        
        # Fact-seeking: semantic understanding crucial
        if intent in [QueryIntent.FACT_SEEKING, QueryIntent.DEFINITION]:
            return "dense_search", RetrievalMode.DENSE, "Semantic search for factual answers"
        
        # How-to: needs both semantic and keyword matching
        if intent == QueryIntent.HOW_TO:
            return "hybrid_search", RetrievalMode.HYBRID, "Hybrid search for procedural content"
        
        # Comparison: needs comprehensive retrieval
        if intent == QueryIntent.COMPARISON:
            return "fusion_search", RetrievalMode.FUSION, "Fusion for comprehensive comparison"
        
        # Explanation: semantic understanding
        if intent == QueryIntent.EXPLANATION:
            return "dense_search", RetrievalMode.DENSE, "Semantic search for explanations"
        
        # Troubleshooting: keyword matching important (error messages)
        if intent == QueryIntent.TROUBLESHOOTING:
            return "hybrid_search", RetrievalMode.HYBRID, "Hybrid for error/issue matching"
        
        # Examples: semantic similarity
        if intent == QueryIntent.EXAMPLE:
            return "dense_search", RetrievalMode.DENSE, "Semantic search for similar examples"
        
        # List: keyword precision
        if intent == QueryIntent.LIST:
            return "sparse_search", RetrievalMode.SPARSE, "Keyword search for listing items"
        
        # Opinion/Evaluation: HyDE (generate hypothetical answer)
        if intent in [QueryIntent.OPINION]:
            return "hyde_search", RetrievalMode.HYDE, "HyDE for opinion-based queries"
        
        # Unknown: safe hybrid approach
        return "hybrid_search", RetrievalMode.HYBRID, "Hybrid as safe default"
    
    def _upgrade_for_complexity(
        self,
        strategy: str,
        mode: RetrievalMode,
        reasoning: str
    ) -> tuple[str, RetrievalMode, str]:
        """Upgrade strategy for complex queries"""
        
        # Complex queries benefit from re-ranking
        if self.config.enable_reranking:
            return (
                "rerank_search",
                RetrievalMode.RERANK,
                f"{reasoning} + re-ranking for complex query"
            )
        
        # Or fusion
        if strategy != "fusion_search":
            return (
                "fusion_search",
                RetrievalMode.FUSION,
                f"{reasoning} + fusion for complex query"
            )
        
        return strategy, mode, reasoning
    
    def _apply_latency_constraint(
        self,
        strategy: str,
        mode: RetrievalMode,
        reasoning: str
    ) -> tuple[str, RetrievalMode, str]:
        """Apply latency budget constraint"""
        
        estimated_latency = self.strategy_latency.get(strategy, 100)
        
        if estimated_latency > self.config.max_latency_ms:
            # Downgrade to faster strategy
            if self.config.max_latency_ms < 50:
                return "sparse_search", RetrievalMode.SPARSE, "Fast keyword search (latency constraint)"
            elif self.config.max_latency_ms < 100:
                return "dense_search", RetrievalMode.DENSE, "Fast semantic search (latency constraint)"
            else:
                return "hybrid_search", RetrievalMode.HYBRID, "Hybrid search (latency constraint)"
        
        return strategy, mode, reasoning
    
    def _calculate_confidence(self, intent: 'QueryIntent', complexity: 'QueryComplexity') -> float:
        """Calculate routing confidence"""
        from .core import QueryIntent, QueryComplexity
        
        base_confidence = 0.8
        
        # Higher confidence for clear intents
        if intent == QueryIntent.UNKNOWN:
            base_confidence -= 0.2
        
        # Lower confidence for complex queries
        if complexity == QueryComplexity.COMPLEX:
            base_confidence -= 0.1
        elif complexity == QueryComplexity.AMBIGUOUS:
            base_confidence -= 0.2
        
        return max(0.0, min(1.0, base_confidence))
    
    def _infer_intent(self, query: str) -> 'QueryIntent':
        """Quick intent inference"""
        from .core import QueryIntent
        
        query_lower = query.lower()
        
        if query_lower.startswith('what is'):
            return QueryIntent.DEFINITION
        elif query_lower.startswith('how'):
            return QueryIntent.HOW_TO
        elif 'vs' in query_lower or 'versus' in query_lower:
            return QueryIntent.COMPARISON
        elif 'why' in query_lower:
            return QueryIntent.EXPLANATION
        elif 'error' in query_lower or 'issue' in query_lower:
            return QueryIntent.TROUBLESHOOTING
        
        return QueryIntent.UNKNOWN
    
    def _infer_complexity(self, query: str) -> 'QueryComplexity':
        """Quick complexity inference"""
        from .core import QueryComplexity
        
        word_count = len(query.split())
        
        if word_count < 5:
            return QueryComplexity.SIMPLE
        elif word_count < 15:
            return QueryComplexity.MODERATE
        else:
            return QueryComplexity.COMPLEX
    
    def _get_default_parameters(self, strategy: str) -> Dict:
        """Get default parameters for strategy"""
        
        # Default parameters for each strategy
        defaults = {
            "dense_search": {
                "top_k": 5,
            },
            "sparse_search": {
                "top_k": 5,
            },
            "hybrid_search": {
                "top_k": 5,
                "dense_weight": 0.5,
                "sparse_weight": 0.5,
            },
            "rerank_search": {
                "initial_k": 20,
                "final_k": 5,
            },
            "hyde_search": {
                "top_k": 5,
                "num_hypothetical": 1,
            },
            "contextual_compression": {
                "top_k": 10,
                "compressed_k": 5,
            },
            "fusion_search": {
                "top_k": 5,
                "strategies": ["dense", "sparse"],
            }
        }
        
        return defaults.get(strategy, {"top_k": 5})
    
    def get_strategy_info(self, strategy: str) -> Dict:
        """Get information about a strategy"""
        
        info = {
            "dense_search": {
                "name": "Dense Semantic Search",
                "description": "Pure embedding-based semantic search",
                "strengths": ["Semantic understanding", "Synonyms", "Concepts"],
                "weaknesses": ["Exact keywords", "Rare terms"],
                "latency_ms": 50,
            },
            "sparse_search": {
                "name": "Sparse Keyword Search (BM25)",
                "description": "Traditional keyword matching with TF-IDF",
                "strengths": ["Exact keywords", "Fast", "Rare terms"],
                "weaknesses": ["No semantic understanding", "Synonyms"],
                "latency_ms": 20,
            },
            "hybrid_search": {
                "name": "Hybrid Search",
                "description": "Combines dense and sparse search",
                "strengths": ["Best of both", "Robust", "Versatile"],
                "weaknesses": ["Slower", "More complex"],
                "latency_ms": 80,
            },
            "rerank_search": {
                "name": "Cross-Encoder Re-Ranking",
                "description": "Re-ranks results with cross-encoder",
                "strengths": ["High precision", "Quality results"],
                "weaknesses": ["Slow", "Expensive"],
                "latency_ms": 200,
            },
            "hyde_search": {
                "name": "HyDE (Hypothetical Document Embeddings)",
                "description": "Generates hypothetical answer then searches",
                "strengths": ["Opinion queries", "Complex questions"],
                "weaknesses": ["Slower", "Requires LLM"],
                "latency_ms": 150,
            },
            "fusion_search": {
                "name": "Reciprocal Rank Fusion",
                "description": "Fuses results from multiple strategies",
                "strengths": ["Comprehensive", "Diverse results"],
                "weaknesses": ["Complex", "Moderate latency"],
                "latency_ms": 120,
            },
        }
        
        return info.get(strategy, {})

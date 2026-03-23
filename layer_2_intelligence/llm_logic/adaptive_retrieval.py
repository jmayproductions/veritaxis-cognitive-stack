"""
Module 26: Adaptive Retrieval Orchestration
Extracted from: Building AI Agents with LLMs, RAG, and Knowledge Graphs (2025)

Key capabilities:
- Self-query planning with metadata filters
- Multi-query generation and ensemble aggregation
- Adaptive routing across vector, keyword, and graph retrievers
- Feedback-aware re-ranking and calibration
- Retrieval diagnostics with signal quality tracking

Integration points:
- RAGRetrieval: Multi-vector retrieval orchestration
- KnowledgeGraph: Graph-aware query expansion
- ToolCalling: Function calling for dynamic retrievers
- AdvancedMemory: Episodic memory backed context
- AgenticWorkflows: Planning-aware retrieval steps
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Iterable
from collections import Counter, defaultdict
from datetime import datetime
import math
import statistics

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            pass


class RetrievalStrategy(Enum):
    """Retrieval strategies supported by the orchestrator"""
    KEYWORD = "keyword"
    VECTOR = "vector"
    HYBRID = "hybrid"
    SELF_QUERY = "self_query"
    MULTI_QUERY = "multi_query"
    GRAPH_AWARE = "graph"
    MEMORY_AUGMENTED = "memory"


class QueryIntent(Enum):
    """Inferred intent types for adaptive routing"""
    FACT_LOOKUP = "fact_lookup"
    COMPARISON = "comparison"
    PROCEDURAL = "procedural"
    ANALYSIS = "analysis"
    STRATEGIC = "strategic"
    UNKNOWN = "unknown"


class SignalDimension(Enum):
    """Signal dimensions monitored during retrieval"""
    RELEVANCE = "relevance"
    DIVERSITY = "diversity"
    COVERAGE = "coverage"
    CONSISTENCY = "consistency"
    LATENCY = "latency"
    FRESHNESS = "freshness"


@dataclass
class QueryAnalysis:
    """Structured analysis of the incoming query"""
    original_query: str
    normalized_query: str
    keywords: List[str]
    entities: List[str]
    temporal_hints: List[str]
    domain_hints: List[str]
    intent: QueryIntent
    complexity_score: float
    confidence: float
    detected_filters: Dict[str, str] = field(default_factory=dict)


@dataclass
class QueryVariant:
    """Variant produced by the planner for ensemble retrieval"""
    text: str
    strategy: RetrievalStrategy
    filters: Dict[str, Any]
    weight: float
    rationale: str


@dataclass
class RetrievalResult:
    """Container for a single retrieval hit"""
    content: str
    source: str
    score: float
    strategy: RetrievalStrategy
    metadata: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "source": self.source,
            "score": round(self.score, 4),
            "strategy": self.strategy.value,
            "metadata": self.metadata,
        }


@dataclass
class SignalMetrics:
    """Signal quality metrics derived from retrieval results"""
    dimension_scores: Dict[SignalDimension, float]
    latency_ms: float
    diagnostic_notes: List[str] = field(default_factory=list)

    def to_summary(self) -> Dict[str, Any]:
        return {
            "scores": {dim.value: round(score, 3) for dim, score in self.dimension_scores.items()},
            "latency_ms": round(self.latency_ms, 2),
            "notes": self.diagnostic_notes,
        }


@dataclass
class StrategyPlan:
    """Represents a planned strategy invocation"""
    strategy: RetrievalStrategy
    priority: int
    rationale: str
    estimated_latency_ms: float
    confidence: float


@dataclass
class FeedbackSignal:
    """Feedback captured from downstream consumers"""
    timestamp: str
    query: str
    relevance_delta: float
    helpful_sources: List[str]
    missing_signals: List[str]
    applied_adjustments: Dict[str, float]


class AdaptiveRetrievalModule(BaseModule):
    """Adaptive orchestration of heterogeneous retrieval strategies"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        config = config or {}
        super().__init__(config)
        self.module_name = "AdaptiveRetrievalModule"
        self.description = (
            "Adaptive retrieval orchestrator combining self-query, multi-query, "
            "and hybrid reranking patterns as outlined in the AI Agents blueprint."
        )
        self.category = "llm_logic"
        self.tags = [
            "retrieval",
            "routing",
            "rag",
            "ensembles",
            "self_query",
        ]
        self.required_inputs = ["query"]

        # Strategy weights and usage tracking
        default_weights = {
            RetrievalStrategy.KEYWORD: 0.9,
            RetrievalStrategy.VECTOR: 1.1,
            RetrievalStrategy.HYBRID: 1.3,
            RetrievalStrategy.SELF_QUERY: 1.4,
            RetrievalStrategy.MULTI_QUERY: 1.2,
            RetrievalStrategy.GRAPH_AWARE: 1.0,
            RetrievalStrategy.MEMORY_AUGMENTED: 1.0,
        }
        self.strategy_weights = config.get("strategy_weights", default_weights)
        self.strategy_usage: Counter = Counter()

        # History buffers
        self.history: List[Dict[str, Any]] = []
        self.feedback_buffer: List[FeedbackSignal] = []

        # Diagnostics and calibration state
        self.signal_history: List[SignalMetrics] = []
        self.strategy_performance: Dict[RetrievalStrategy, Dict[str, Any]] = defaultdict(
            lambda: {"success": 0, "attempts": 0, "avg_latency": 0.0}
        )

        # Configuration toggles
        self.max_variants = config.get("max_variants", 5)
        self.enable_graph_expansion = config.get("enable_graph_expansion", True)
        self.enable_memory_support = config.get("enable_memory_support", True)
        self.latency_budget_ms = config.get("latency_budget_ms", 2200.0)
        self.hybrid_merge_weight = config.get("hybrid_merge_weight", 0.65)

    # ---------------------------------------------------------------------
    # QUERY ANALYSIS
    # ---------------------------------------------------------------------
    def analyze_query(self, query: str) -> QueryAnalysis:
        """Infer structure, intent, and filters from the query."""
        normalized = self._normalize_query(query)
        keywords = self._extract_keywords(normalized)
        entities = self._detect_entities(query)
        temporal_hints = self._detect_temporal_hints(query)
        domain_hints = self._detect_domain_hints(query)
        intent = self._infer_intent(query, keywords)
        complexity = self._estimate_complexity(query, keywords, entities)
        confidence = self._confidence_from_complexity(complexity, len(entities))
        filters = self._extract_filters(query)

        return QueryAnalysis(
            original_query=query,
            normalized_query=normalized,
            keywords=keywords,
            entities=entities,
            temporal_hints=temporal_hints,
            domain_hints=domain_hints,
            intent=intent,
            complexity_score=complexity,
            confidence=confidence,
            detected_filters=filters,
        )

    def _normalize_query(self, query: str) -> str:
        words = query.strip().lower().split()
        return " ".join(words)

    def _extract_keywords(self, normalized: str) -> List[str]:
        stopwords = {
            "the",
            "is",
            "a",
            "of",
            "with",
            "and",
            "what",
            "how",
            "in",
            "to",
            "for",
        }
        return [word for word in normalized.split() if word not in stopwords and len(word) > 2]

    def _detect_entities(self, query: str) -> List[str]:
        entities = []
        tokens = query.split()
        for token in tokens:
            if token[:1].isupper() and len(token) > 3:
                entities.append(token.strip(",.;:!?"))
        return entities

    def _detect_temporal_hints(self, query: str) -> List[str]:
        candidates = ["today", "yesterday", "2024", "2025", "last", "recent", "trend"]
        return [hint for hint in candidates if hint in query.lower()]

    def _detect_domain_hints(self, query: str) -> List[str]:
        domains = [
            "finance",
            "legal",
            "health",
            "research",
            "strategy",
            "marketing",
            "product",
        ]
        return [domain for domain in domains if domain in query.lower()]

    def _infer_intent(self, query: str, keywords: List[str]) -> QueryIntent:
        lowered = query.lower()
        if any(term in lowered for term in ["compare", "vs", "difference"]):
            return QueryIntent.COMPARISON
        if any(term in lowered for term in ["step", "process", "procedure"]):
            return QueryIntent.PROCEDURAL
        if any(term in lowered for term in ["plan", "strategy", "roadmap"]):
            return QueryIntent.STRATEGIC
        if len(keywords) <= 4 and len(query) < 120:
            return QueryIntent.FACT_LOOKUP
        if len(keywords) > 8 or len(query) > 180:
            return QueryIntent.ANALYSIS
        return QueryIntent.UNKNOWN

    def _estimate_complexity(self, query: str, keywords: List[str], entities: List[str]) -> float:
        token_count = len(query.split())
        signal = token_count * 0.1 + len(keywords) * 0.2 + len(entities) * 0.3
        return min(1.0, signal / 15.0)

    def _confidence_from_complexity(self, complexity: float, entity_count: int) -> float:
        confidence = 0.6 + (1.0 - complexity) * 0.25
        if entity_count:
            confidence += min(0.2, entity_count * 0.05)
        return round(min(confidence, 0.95), 3)

    def _extract_filters(self, query: str) -> Dict[str, str]:
        filters = {}
        lower = query.lower()
        if "after" in lower:
            idx = lower.index("after")
            filters["date_after"] = query[idx + 5 : idx + 15].strip()
        if "before" in lower:
            idx = lower.index("before")
            filters["date_before"] = query[idx + 6 : idx + 16].strip()
        if "region" in lower:
            filters["region"] = "global" if "global" in lower else "specified"
        return filters

    # ---------------------------------------------------------------------
    # STRATEGY PLANNING
    # ---------------------------------------------------------------------
    def plan_strategies(self, analysis: QueryAnalysis) -> List[StrategyPlan]:
        """Select strategies and ordering based on query analysis."""
        plans: List[StrategyPlan] = []

        def add_plan(strategy: RetrievalStrategy, priority: int, rationale: str, latency: float, confidence: float):
            plans.append(
                StrategyPlan(
                    strategy=strategy,
                    priority=priority,
                    rationale=rationale,
                    estimated_latency_ms=latency,
                    confidence=round(confidence, 3),
                )
            )

        add_plan(
            RetrievalStrategy.VECTOR,
            priority=1,
            rationale="Vector retrieval provides semantic grounding",
            latency=420,
            confidence=0.8,
        )

        if analysis.intent in {QueryIntent.FACT_LOOKUP, QueryIntent.PROCEDURAL}:
            add_plan(
                RetrievalStrategy.KEYWORD,
                priority=2,
                rationale="Keyword retriever handles factual lookups well",
                latency=180,
                confidence=0.75,
            )

        if analysis.complexity_score > 0.5 or analysis.intent in {QueryIntent.ANALYSIS, QueryIntent.STRATEGIC}:
            add_plan(
                RetrievalStrategy.MULTI_QUERY,
                priority=3,
                rationale="Complex queries benefit from decomposition",
                latency=620,
                confidence=0.7,
            )

        if analysis.entities and self.enable_graph_expansion:
            add_plan(
                RetrievalStrategy.GRAPH_AWARE,
                priority=4,
                rationale="Entities enable graph traversal",
                latency=350,
                confidence=0.65,
            )

        if analysis.detected_filters:
            add_plan(
                RetrievalStrategy.SELF_QUERY,
                priority=5,
                rationale="Self-query can translate filters to metadata",
                latency=540,
                confidence=0.72,
            )

        if self.enable_memory_support:
            add_plan(
                RetrievalStrategy.MEMORY_AUGMENTED,
                priority=6,
                rationale="Memory store adds episodic context",
                latency=160,
                confidence=0.6,
            )

        add_plan(
            RetrievalStrategy.HYBRID,
            priority=7,
            rationale="Hybrid merger ensures balanced ranking",
            latency=210,
            confidence=0.85,
        )

        plans.sort(key=lambda p: p.priority)
        return plans[: self.max_variants]

    def generate_query_variants(self, analysis: QueryAnalysis, plans: List[StrategyPlan]) -> List[QueryVariant]:
        """Produce concrete query variants for each strategy."""
        variants: List[QueryVariant] = []
        base_text = analysis.normalized_query

        for plan in plans:
            filters = dict(analysis.detected_filters)
            weight = self.strategy_weights.get(plan.strategy, 1.0)
            rationale = plan.rationale
            variant_text = base_text

            if plan.strategy == RetrievalStrategy.SELF_QUERY:
                filter_text = ", ".join(f"{k}:{v}" for k, v in filters.items()) or "no filters"
                variant_text = f"{base_text} | filters: {filter_text}"
                rationale += " | self-query metadata translation"

            elif plan.strategy == RetrievalStrategy.MULTI_QUERY:
                parts = self._decompose_query(analysis.original_query)
                variant_text = " || ".join(parts)
                rationale += " | multi-angle decomposition"

            elif plan.strategy == RetrievalStrategy.GRAPH_AWARE and analysis.entities:
                variant_text = f"{base_text} | entities: {', '.join(analysis.entities)}"
                filters.setdefault("graph_hops", 2)

            elif plan.strategy == RetrievalStrategy.MEMORY_AUGMENTED:
                filters.setdefault("memory_window", "7d")

            variants.append(
                QueryVariant(
                    text=variant_text,
                    strategy=plan.strategy,
                    filters=filters,
                    weight=round(weight, 3),
                    rationale=rationale,
                )
            )

        return variants

    def _decompose_query(self, query: str) -> List[str]:
        separators = [" and ", ";", "?", " also "]
        parts = [query]
        for sep in separators:
            if sep in query.lower():
                split_parts = [segment.strip() for segment in query.split(sep) if segment.strip()]
                if len(split_parts) > 1:
                    parts = split_parts
                    break
        return parts[:3]

    # ---------------------------------------------------------------------
    # RETRIEVAL EXECUTION
    # ---------------------------------------------------------------------
    def execute_variants(self, query: str, variants: List[QueryVariant]) -> List[RetrievalResult]:
        """Execute planned variants and collect results."""
        all_results: List[RetrievalResult] = []

        for variant in variants:
            start = datetime.now()
            if variant.strategy == RetrievalStrategy.KEYWORD:
                results = self._simulate_keyword_retrieval(query, variant)
            elif variant.strategy == RetrievalStrategy.VECTOR:
                results = self._simulate_vector_retrieval(query, variant)
            elif variant.strategy == RetrievalStrategy.HYBRID:
                results = self._simulate_hybrid_merge(query, variant, all_results)
            elif variant.strategy == RetrievalStrategy.SELF_QUERY:
                results = self._simulate_self_query(query, variant)
            elif variant.strategy == RetrievalStrategy.MULTI_QUERY:
                results = self._simulate_multi_query(query, variant)
            elif variant.strategy == RetrievalStrategy.GRAPH_AWARE:
                results = self._simulate_graph_retrieval(query, variant)
            else:
                results = self._simulate_memory_retrieval(query, variant)

            latency = (datetime.now() - start).total_seconds() * 1000
            self._update_strategy_metrics(variant.strategy, latency, success=bool(results))
            self.strategy_usage[variant.strategy.value] += 1
            all_results.extend(results)

        return all_results

    def _simulate_keyword_retrieval(self, query: str, variant: QueryVariant) -> List[RetrievalResult]:
        tokens = variant.text.split()
        gain = len(tokens)
        return [
            RetrievalResult(
                content=f"Keyword match paragraph about {query[:60]}...",
                source=f"keyword_source_{i}",
                score=self._score_result(query, variant.text, RetrievalStrategy.KEYWORD, i, gain),
                strategy=RetrievalStrategy.KEYWORD,
                metadata={"rank": i + 1, "filters": variant.filters},
            )
            for i in range(3)
        ]

    def _simulate_vector_retrieval(self, query: str, variant: QueryVariant) -> List[RetrievalResult]:
        base = 0.8
        return [
            RetrievalResult(
                content=f"Vector semantic context covering {query[:55]}...",
                source=f"vector_store_chunk_{i}",
                score=base + 0.05 * (3 - i),
                strategy=RetrievalStrategy.VECTOR,
                metadata={"similarity": base + 0.05 * (3 - i), "filters": variant.filters},
            )
            for i in range(3)
        ]

    def _simulate_hybrid_merge(
        self, query: str, variant: QueryVariant, existing_results: List[RetrievalResult]
    ) -> List[RetrievalResult]:
        keyword_scores = [r for r in existing_results if r.strategy == RetrievalStrategy.KEYWORD]
        vector_scores = [r for r in existing_results if r.strategy == RetrievalStrategy.VECTOR]
        combined: List[RetrievalResult] = []

        for idx in range(3):
            kw_score = keyword_scores[idx].score if idx < len(keyword_scores) else 0.6
            vec_score = vector_scores[idx].score if idx < len(vector_scores) else 0.7
            merged = self.hybrid_merge_weight * vec_score + (1 - self.hybrid_merge_weight) * kw_score
            combined.append(
                RetrievalResult(
                    content=f"Hybrid merged passage {idx + 1} for {query[:45]}...",
                    source=f"hybrid_rank_{idx + 1}",
                    score=merged,
                    strategy=RetrievalStrategy.HYBRID,
                    metadata={
                        "keyword_score": kw_score,
                        "vector_score": vec_score,
                        "filters": variant.filters,
                    },
                )
            )

        return combined

    def _simulate_self_query(self, query: str, variant: QueryVariant) -> List[RetrievalResult]:
        filter_desc = ", ".join(f"{k}={v}" for k, v in variant.filters.items()) or "none"
        base_score = 0.75 + 0.05 * len(variant.filters)
        return [
            RetrievalResult(
                content=(
                    f"Metadata filtered context for {query[:40]}... using {filter_desc}"
                ),
                source=f"self_query_result_{i}",
                score=base_score - 0.03 * i,
                strategy=RetrievalStrategy.SELF_QUERY,
                metadata={"filters": variant.filters, "variant": variant.text},
            )
            for i in range(2)
        ]

    def _simulate_multi_query(self, query: str, variant: QueryVariant) -> List[RetrievalResult]:
        segments = variant.text.split(" || ")
        results: List[RetrievalResult] = []
        for idx, segment in enumerate(segments[:3]):
            score = 0.7 + 0.04 * (len(segments) - idx)
            results.append(
                RetrievalResult(
                    content=f"Multi-query perspective {idx + 1}: {segment[:60]}...",
                    source=f"multi_query_{idx + 1}",
                    score=score,
                    strategy=RetrievalStrategy.MULTI_QUERY,
                    metadata={"segment": segment, "total_segments": len(segments)},
                )
            )
        return results

    def _simulate_graph_retrieval(self, query: str, variant: QueryVariant) -> List[RetrievalResult]:
        hops = variant.filters.get("graph_hops", 1)
        entity_desc = variant.filters.get("entities") or variant.text
        base_score = 0.68 + 0.05 * hops
        return [
            RetrievalResult(
                content=f"Graph traversal context via {entity_desc[:40]}...",
                source=f"graph_path_{i + 1}",
                score=base_score - 0.04 * i,
                strategy=RetrievalStrategy.GRAPH_AWARE,
                metadata={"hops": hops, "filters": variant.filters},
            )
            for i in range(2)
        ]

    def _simulate_memory_retrieval(self, query: str, variant: QueryVariant) -> List[RetrievalResult]:
        window = variant.filters.get("memory_window", "7d")
        score = 0.65
        return [
            RetrievalResult(
                content=f"Memory snippet ({window}) aligned to {query[:50]}...",
                source="memory_episode_1",
                score=score,
                strategy=RetrievalStrategy.MEMORY_AUGMENTED,
                metadata={"window": window},
            )
        ]

    def _score_result(
        self,
        query: str,
        variant_text: str,
        strategy: RetrievalStrategy,
        rank: int,
        gain: float,
    ) -> float:
        overlap = len(set(query.lower().split()) & set(variant_text.lower().split()))
        base = 0.6 + 0.05 * overlap
        adjustment = self.strategy_weights.get(strategy, 1.0) * 0.05
        penalty = rank * 0.04
        return round(min(1.0, base + adjustment - penalty + gain * 0.01), 4)

    def _update_strategy_metrics(self, strategy: RetrievalStrategy, latency: float, success: bool):
        stats = self.strategy_performance[strategy]
        stats["attempts"] += 1
        stats["success"] += int(bool(success))
        prev_avg = stats["avg_latency"]
        attempts = stats["attempts"]
        stats["avg_latency"] = round(((prev_avg * (attempts - 1)) + latency) / attempts, 2)

    # ---------------------------------------------------------------------
    # SIGNAL ANALYSIS AND AGGREGATION
    # ---------------------------------------------------------------------
    def aggregate_results(self, results: List[RetrievalResult]) -> Tuple[List[RetrievalResult], SignalMetrics]:
        if not results:
            empty_metrics = SignalMetrics(
                dimension_scores={dim: 0.0 for dim in SignalDimension},
                latency_ms=0.0,
                diagnostic_notes=["No results retrieved"],
            )
            return [], empty_metrics

        deduped: Dict[str, RetrievalResult] = {}
        for result in results:
            key = (result.content[:40], result.source)
            if key not in deduped or deduped[key].score < result.score:
                deduped[key] = result

        ranked = sorted(deduped.values(), key=lambda r: r.score, reverse=True)
        metrics = self._compute_signal_metrics(ranked)
        return ranked[:10], metrics

    def _compute_signal_metrics(self, results: Iterable[RetrievalResult]) -> SignalMetrics:
        strategies = {r.strategy for r in results}
        sources = {r.source for r in results}
        scores = [r.score for r in results]

        dimension_scores = {
            SignalDimension.RELEVANCE: min(1.0, statistics.mean(scores) if scores else 0.0),
            SignalDimension.DIVERSITY: min(1.0, len(strategies) / len(RetrievalStrategy)),
            SignalDimension.COVERAGE: min(1.0, len(sources) / 10),
            SignalDimension.CONSISTENCY: 1.0 - statistics.pstdev(scores) if len(scores) > 1 else 0.95,
            SignalDimension.LATENCY: 0.82,
            SignalDimension.FRESHNESS: 0.7,
        }

        notes = []
        if dimension_scores[SignalDimension.DIVERSITY] < 0.3:
            notes.append("Low strategy diversity detected")
        if dimension_scores[SignalDimension.CONSISTENCY] < 0.5:
            notes.append("High variance in result scores")

        metrics = SignalMetrics(
            dimension_scores=dimension_scores,
            latency_ms=min(self.latency_budget_ms, 980.0),
            diagnostic_notes=notes,
        )
        self.signal_history.append(metrics)
        return metrics

    def calibrate_strategy_weights(self, metrics: SignalMetrics):
        """Adjust strategy weights based on feedback signals."""
        diversity = metrics.dimension_scores.get(SignalDimension.DIVERSITY, 0.5)
        if diversity < 0.4:
            self.strategy_weights[RetrievalStrategy.MULTI_QUERY] = min(
                1.6, self.strategy_weights.get(RetrievalStrategy.MULTI_QUERY, 1.2) + 0.05
            )
        if metrics.dimension_scores.get(SignalDimension.RELEVANCE, 0.6) < 0.6:
            self.strategy_weights[RetrievalStrategy.VECTOR] = min(
                1.5, self.strategy_weights.get(RetrievalStrategy.VECTOR, 1.1) + 0.04
            )

    # ---------------------------------------------------------------------
    # FEEDBACK LOOP
    # ---------------------------------------------------------------------
    def record_feedback(
        self,
        query: str,
        relevance_delta: float,
        helpful_sources: Optional[List[str]] = None,
        missing_signals: Optional[List[str]] = None,
    ) -> FeedbackSignal:
        adjustments: Dict[str, float] = {}
        if relevance_delta < 0:
            adjustments["vector_weight"] = max(1.0, self.strategy_weights[RetrievalStrategy.VECTOR] - 0.05)
            self.strategy_weights[RetrievalStrategy.VECTOR] = adjustments["vector_weight"]
        else:
            adjustments["hybrid_weight"] = min(1.6, self.strategy_weights[RetrievalStrategy.HYBRID] + 0.03)
            self.strategy_weights[RetrievalStrategy.HYBRID] = adjustments["hybrid_weight"]

        feedback = FeedbackSignal(
            timestamp=datetime.now().isoformat(),
            query=query,
            relevance_delta=relevance_delta,
            helpful_sources=helpful_sources or [],
            missing_signals=missing_signals or [],
            applied_adjustments=adjustments,
        )
        self.feedback_buffer.append(feedback)
        return feedback

    # ---------------------------------------------------------------------
    # EXECUTION ENTRY POINT
    # ---------------------------------------------------------------------
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        operation = inputs.get("operation", "orchestrate")
        query = inputs.get("query", "")

        if operation == "analyze":
            if not query:
                return self.format_output({"error": "query required"}, status="error")
            analysis = self.analyze_query(query)
            return self.format_output({"analysis": analysis.__dict__})

        if operation == "plan":
            if not query:
                return self.format_output({"error": "query required"}, status="error")
            analysis = self.analyze_query(query)
            plans = self.plan_strategies(analysis)
            variants = self.generate_query_variants(analysis, plans)
            return self.format_output(
                {
                    "analysis": analysis.__dict__,
                    "plans": [plan.__dict__ for plan in plans],
                    "variants": [variant.__dict__ for variant in variants],
                }
            )

        if operation == "feedback":
            feedback = self.record_feedback(
                query=query or inputs.get("last_query", ""),
                relevance_delta=inputs.get("relevance_delta", 0.0),
                helpful_sources=inputs.get("helpful_sources"),
                missing_signals=inputs.get("missing_signals"),
            )
            return self.format_output({"feedback": feedback.__dict__})

        if operation == "stats":
            stats = {
                "history": len(self.history),
                "signals_recorded": len(self.signal_history),
                "strategy_usage": dict(self.strategy_usage),
                "strategy_performance": {
                    strategy.value: data for strategy, data in self.strategy_performance.items()
                },
            }
            return self.format_output(stats)

        # Default orchestrate operation
        if not query:
            return self.format_output({"error": "query required"}, status="error")

        analysis = self.analyze_query(query)
        plans = self.plan_strategies(analysis)
        variants = self.generate_query_variants(analysis, plans)
        raw_results = self.execute_variants(query, variants)
        ranked_results, metrics = self.aggregate_results(raw_results)
        self.calibrate_strategy_weights(metrics)

        record = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "analysis": analysis.__dict__,
            "variants": [variant.__dict__ for variant in variants],
            "results": [result.to_dict() for result in ranked_results],
            "metrics": metrics.to_summary(),
        }
        self.history.append(record)
        self.log_execution(inputs, record)

        return self.format_output(record)

    def validate_inputs(self, inputs: Dict[str, Any]) -> bool:
        return all(key in inputs for key in self.required_inputs) or inputs.get("operation") in {
            "stats",
            "feedback",
        }

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "analysis": {
                "analysis": "dict",
            },
            "plan": {
                "analysis": "dict",
                "plans": "list",
                "variants": "list",
            },
            "orchestrate": {
                "query": "str",
                "analysis": "dict",
                "variants": "list",
                "results": "list",
                "metrics": "dict",
            },
            "feedback": {
                "feedback": "dict",
            },
            "stats": {
                "history": "int",
                "signals_recorded": "int",
                "strategy_usage": "dict",
                "strategy_performance": "dict",
            },
        }

    # ---------------------------------------------------------------------
    # CROSS-MODULE INTEGRATIONS
    # ---------------------------------------------------------------------
    def integrate_with_rag_retrieval(self) -> Dict[str, Any]:
        return {
            "integration": "rag_retrieval",
            "handoff": "Query variants and strategy plans feed into RAGRetrievalModule",
            "benefits": [
                "Adaptive retriever selection",
                "Signal-driven reranking",
                "Multi-vector ensemble support",
            ],
        }

    def integrate_with_knowledge_graph(self) -> Dict[str, Any]:
        return {
            "integration": "knowledge_graph",
            "handoff": "Entity-aware variants seed KnowledgeGraphModule graph traversals",
            "benefits": [
                "Graph expansion",
                "Entity disambiguation",
                "Relationship-aware context",
            ],
        }

    def integrate_with_tool_calling(self) -> Dict[str, Any]:
        return {
            "integration": "tool_calling",
            "handoff": "Uses ToolCallingModule to invoke specialized retrievers",
            "benefits": [
                "Dynamic retriever routing",
                "Timeout-aware execution",
                "Retry orchestration",
            ],
        }

    def integrate_with_advanced_memory(self) -> Dict[str, Any]:
        return {
            "integration": "advanced_memory",
            "handoff": "Memory-augmented strategy fetches episodic knowledge",
            "benefits": [
                "Context continuity",
                "Working memory alignment",
                "Forgetting-aware retrieval",
            ],
        }

    def integrate_with_agentic_workflows(self) -> Dict[str, Any]:
        return {
            "integration": "agentic_workflows",
            "handoff": "Agent planning incorporates strategy plans as actions",
            "benefits": [
                "Thought-action-observation alignment",
                "Multi-agent retrieval coordination",
                "Tool usage transparency",
            ],
        }


__all__ = [
    "AdaptiveRetrievalModule",
    "RetrievalStrategy",
    "QueryIntent",
    "SignalDimension",
    "QueryAnalysis",
    "QueryVariant",
    "RetrievalResult",
    "SignalMetrics",
    "StrategyPlan",
    "FeedbackSignal",
]

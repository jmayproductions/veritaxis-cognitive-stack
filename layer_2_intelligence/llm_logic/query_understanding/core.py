"""
Query Understanding Core

Main orchestrator for query analysis and understanding.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


class QueryIntent(Enum):
    """Primary query intents"""
    FACT_SEEKING = "fact_seeking"  # "What is X?"
    HOW_TO = "how_to"  # "How do I X?"
    COMPARISON = "comparison"  # "X vs Y"
    EXPLANATION = "explanation"  # "Why does X?"
    TROUBLESHOOTING = "troubleshooting"  # "X doesn't work"
    OPINION = "opinion"  # "Is X good?"
    DEFINITION = "definition"  # "Define X"
    EXAMPLE = "example"  # "Show me examples"
    LIST = "list"  # "List all X"
    NAVIGATION = "navigation"  # "Where is X?"
    UNKNOWN = "unknown"


class QueryComplexity(Enum):
    """Query complexity levels"""
    SIMPLE = "simple"  # Single intent, clear
    MODERATE = "moderate"  # Single intent, may need decomposition
    COMPLEX = "complex"  # Multiple intents or parts
    AMBIGUOUS = "ambiguous"  # Unclear intent


@dataclass
class AnalysisConfig:
    """Configuration for query analysis"""
    detect_intent: bool = True
    decompose_complex: bool = True
    resolve_ambiguity: bool = True
    extract_entities: bool = True
    enable_routing: bool = True
    min_confidence: float = 0.6  # Minimum confidence for intent
    


@dataclass
class QueryAnalysis:
    """Complete query analysis result"""
    original_query: str
    primary_intent: QueryIntent = QueryIntent.UNKNOWN
    intent_confidence: float = 0.0
    complexity: QueryComplexity = QueryComplexity.SIMPLE
    
    # Decomposition
    sub_queries: List['SubQuery'] = field(default_factory=list)
    is_decomposed: bool = False
    
    # Entities
    entities: List['QueryEntity'] = field(default_factory=list)
    
    # Ambiguity
    is_ambiguous: bool = False
    clarifications_needed: List[str] = field(default_factory=list)
    
    # Routing
    recommended_strategy: Optional[str] = None
    routing_confidence: float = 0.0
    
    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.now)
    processing_time_ms: float = 0.0
    
    def __str__(self) -> str:
        """String representation"""
        lines = [
            f"Query: {self.original_query}",
            f"Intent: {self.primary_intent.value} ({self.intent_confidence:.1%})",
            f"Complexity: {self.complexity.value}",
        ]
        
        if self.sub_queries:
            lines.append(f"Sub-queries: {len(self.sub_queries)}")
        
        if self.entities:
            lines.append(f"Entities: {', '.join(e.text for e in self.entities[:3])}")
        
        if self.is_ambiguous:
            lines.append(f"⚠️ Ambiguous - needs clarification")
        
        return "\n".join(lines)


class QueryUnderstanding:
    """
    Main orchestrator for query understanding.
    
    Analyzes queries to understand intent, complexity, and optimal
    retrieval strategy.
    
    Example:
        analyzer = QueryUnderstanding()
        
        analysis = analyzer.analyze("How do I optimize PostgreSQL for writes?")
        
        print(f"Intent: {analysis.primary_intent}")
        # Intent: HOW_TO
        
        print(f"Recommended: {analysis.recommended_strategy}")
        # Recommended: hybrid_search
        
        if analysis.sub_queries:
            for sub in analysis.sub_queries:
                print(f"  - {sub.query}")
    """
    
    def __init__(self, config: Optional[AnalysisConfig] = None):
        """
        Initialize query understanding.
        
        Args:
            config: Analysis configuration
        """
        self.config = config or AnalysisConfig()
        
        # Lazy-load components
        self._intent_classifier = None
        self._query_decomposer = None
        self._ambiguity_resolver = None
        self._query_router = None
        self._entity_recognizer = None
    
    @property
    def intent_classifier(self):
        """Lazy-load intent classifier"""
        if self._intent_classifier is None:
            from .intent import IntentClassifier
            self._intent_classifier = IntentClassifier()
        return self._intent_classifier
    
    @property
    def query_decomposer(self):
        """Lazy-load query decomposer"""
        if self._query_decomposer is None:
            from .decomposition import QueryDecomposer
            self._query_decomposer = QueryDecomposer()
        return self._query_decomposer
    
    @property
    def ambiguity_resolver(self):
        """Lazy-load ambiguity resolver"""
        if self._ambiguity_resolver is None:
            from .ambiguity import AmbiguityResolver
            self._ambiguity_resolver = AmbiguityResolver()
        return self._ambiguity_resolver
    
    @property
    def query_router(self):
        """Lazy-load query router"""
        if self._query_router is None:
            from .routing import QueryRouter
            self._query_router = QueryRouter()
        return self._query_router
    
    @property
    def entity_recognizer(self):
        """Lazy-load entity recognizer"""
        if self._entity_recognizer is None:
            from .entities import EntityRecognizer
            self._entity_recognizer = EntityRecognizer()
        return self._entity_recognizer
    
    def analyze(self, query: str) -> QueryAnalysis:
        """
        Analyze query completely.
        
        Args:
            query: Query string
            
        Returns:
            Complete query analysis
        """
        import time
        start = time.time()
        
        analysis = QueryAnalysis(original_query=query)
        
        # Step 1: Intent classification
        if self.config.detect_intent:
            intent_result = self.intent_classifier.classify(query)
            analysis.primary_intent = intent_result.primary_intent
            analysis.intent_confidence = intent_result.confidence
        
        # Step 2: Complexity assessment
        analysis.complexity = self._assess_complexity(query, analysis.intent_confidence)
        
        # Step 3: Query decomposition (if complex)
        if self.config.decompose_complex and analysis.complexity == QueryComplexity.COMPLEX:
            decomposed = self.query_decomposer.decompose(query)
            analysis.sub_queries = decomposed.sub_queries
            analysis.is_decomposed = len(analysis.sub_queries) > 1
        
        # Step 4: Entity extraction
        if self.config.extract_entities:
            analysis.entities = self.entity_recognizer.extract(query)
        
        # Step 5: Ambiguity detection
        if self.config.resolve_ambiguity:
            ambiguity_check = self.ambiguity_resolver.check(query, analysis.entities)
            analysis.is_ambiguous = ambiguity_check.is_ambiguous
            analysis.clarifications_needed = ambiguity_check.clarifications
        
        # Step 6: Routing decision
        if self.config.enable_routing:
            routing = self.query_router.route(query, analysis.primary_intent, analysis.complexity)
            analysis.recommended_strategy = routing.strategy
            analysis.routing_confidence = routing.confidence
        
        analysis.processing_time_ms = (time.time() - start) * 1000
        
        return analysis
    
    def _assess_complexity(self, query: str, intent_confidence: float) -> QueryComplexity:
        """Assess query complexity"""
        # Simple heuristics
        word_count = len(query.split())
        
        # Low confidence = ambiguous
        if intent_confidence < self.config.min_confidence:
            return QueryComplexity.AMBIGUOUS
        
        # Multiple questions = complex
        if query.count('?') > 1:
            return QueryComplexity.COMPLEX
        
        # Conjunctions suggest complexity
        conjunctions = ['and', 'or', 'but', 'also', 'additionally']
        if any(f' {conj} ' in query.lower() for conj in conjunctions):
            return QueryComplexity.COMPLEX
        
        # Long queries may be complex
        if word_count > 15:
            return QueryComplexity.MODERATE
        
        return QueryComplexity.SIMPLE
    
    def quick_intent(self, query: str) -> QueryIntent:
        """Quick intent detection without full analysis"""
        result = self.intent_classifier.classify(query)
        return result.primary_intent
    
    def quick_decompose(self, query: str) -> List[str]:
        """Quick decomposition without full analysis"""
        decomposed = self.query_decomposer.decompose(query)
        return [sq.query for sq in decomposed.sub_queries]

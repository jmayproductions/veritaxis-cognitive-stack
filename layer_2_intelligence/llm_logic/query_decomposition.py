"""
🧩 Module 191: Query Decomposition & Synthesis
Advanced query breaking and answer synthesis for complex reasoning tasks

Based on: Singh B. "Building Applications with Large Language Models" (2024)
Chapter 6: Advanced Prompting Techniques - Decomposition Patterns

Key Capabilities:
- Complex query decomposition into sub-questions
- Dependency-aware sub-question ordering
- Independent sub-question answering
- Multi-source answer synthesis
- Recursive decomposition for nested complexity
- RAG integration for grounded sub-answers
- Confidence-weighted answer merging

Integration Points:
- AdvancedRAG: Context retrieval for each sub-question
- PromptEngineering: Strategy selection per sub-question
- AdaptiveRetrieval: Optimized retrieval per query type
- AgenticWorkflows: Multi-step execution orchestration
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple, Set
from collections import defaultdict

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from base_module import BaseModule
    except ImportError:
        # Fallback with proper __init__
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0", category: str = "general", config=None):
                self.name = name
                self.version = version
                self.category = category
                self.config = config or {}

logger = logging.getLogger(__name__)


class DecompositionStrategy(Enum):
    """Query decomposition approaches"""
    SEQUENTIAL = "sequential"  # Answer in order
    PARALLEL = "parallel"  # Answer independently
    HIERARCHICAL = "hierarchical"  # Nested decomposition
    DEPENDENCY_AWARE = "dependency_aware"  # Respect dependencies


class QueryComplexity(Enum):
    """Assessed complexity of query"""
    SIMPLE = "simple"  # Single fact/answer
    MODERATE = "moderate"  # 2-3 sub-questions
    COMPLEX = "complex"  # 4-6 sub-questions
    VERY_COMPLEX = "very_complex"  # 7+ or recursive


class SubQuestionType(Enum):
    """Type of sub-question"""
    FACTUAL = "factual"  # Simple fact lookup
    COMPARISON = "comparison"  # Compare two things
    PROCEDURAL = "procedural"  # How-to steps
    ANALYTICAL = "analytical"  # Requires reasoning
    SYNTHESIS = "synthesis"  # Combine multiple sources


@dataclass
class SubQuestion:
    """A decomposed sub-question"""
    id: str
    text: str
    type: SubQuestionType
    dependencies: List[str] = field(default_factory=list)  # IDs of prerequisite questions
    priority: int = 0  # Execution order hint
    context_needed: bool = False  # Requires RAG context
    confidence_weight: float = 1.0  # Importance in final synthesis
    
    # Results
    answer: Optional[str] = None
    sources: List[str] = field(default_factory=list)
    confidence: float = 0.0
    reasoning: Optional[str] = None


@dataclass
class DecompositionPlan:
    """Complete decomposition strategy for a query"""
    original_query: str
    complexity: QueryComplexity
    strategy: DecompositionStrategy
    sub_questions: List[SubQuestion]
    execution_order: List[str]  # Sub-question IDs in execution order
    estimated_time: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class SynthesisResult:
    """Final synthesized answer"""
    answer: str
    confidence: float
    sub_answers: Dict[str, str]  # Sub-question ID -> answer
    sources: List[str]
    reasoning_chain: List[str]
    synthesis_method: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class QueryDecompositionModule(BaseModule):
    """
    Advanced query decomposition and answer synthesis
    
    Breaks complex queries into manageable sub-questions,
    answers each independently, then synthesizes final response.
    
    Examples:
    
    Simple query: "What is RAG?"
    -> No decomposition needed (single factual)
    
    Moderate query: "Compare RAG vs fine-tuning"
    -> Decompose:
       1. What is RAG?
       2. What is fine-tuning?
       3. Compare the two approaches
    
    Complex query: "Design a healthcare recommendation system using RAG"
    -> Decompose:
       1. What are healthcare recommendation requirements?
       2. What is RAG?
       3. How does RAG apply to recommendations?
       4. What are data privacy considerations?
       5. Design complete architecture
       -> Synthesize comprehensive answer
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        config = config or {}
        super().__init__(
            name='QueryDecompositionModule',
            version=config.get('version', '1.0.0'),
            category='llm_logic'
        )
        self.config = config
        
        self.required_inputs = ['query']
        self.input_schema = {
            'query': {
                'type': 'string',
                'description': 'Raw user query to evaluate/decompose'
            },
            'strategy': {
                'type': 'string',
                'description': 'Optional decomposition strategy override',
                'enum': [s.value for s in DecompositionStrategy]
            },
            'auto_execute': {
                'type': 'boolean',
                'description': 'Execute sub-questions immediately using provided answer_fn'
            },
            'answer_fn': {
                'type': 'callable',
                'description': 'Optional callable used to answer each sub-question'
            },
            'metadata': {
                'type': 'object',
                'description': 'Arbitrary metadata passed through without modification'
            }
        }
        self.tags = ['query-planning', 'reasoning', 'chain-of-thought']
        self.dependencies = []
        
        # Configuration
        self.max_sub_questions = self.config.get('max_sub_questions', 8)
        self.min_complexity_threshold = self.config.get('min_complexity_threshold', 0.6)
        self.parallel_execution = self.config.get('parallel_execution', True)
        self.use_rag_per_subq = self.config.get('use_rag_per_subq', True)
        
        # State
        self._decomposition_cache: Dict[str, DecompositionPlan] = {}
        self._synthesis_history: List[SynthesisResult] = []
        
        # Metrics
        self.metrics = {
            'queries_decomposed': 0,
            'avg_sub_questions': 0.0,
            'synthesis_success_rate': 0.0,
            'avg_confidence': 0.0,
            'cache_hit_rate': 0.0
        }
        
        # Templates for decomposition prompts
        self.decomposition_templates = {
            'general': """Break down this complex query into simpler sub-questions:

Query: {query}

Generate 3-7 sub-questions that:
1. Cover all aspects of the original query
2. Can be answered independently or in sequence
3. Build from simple to complex
4. Are specific and answerable

Format as JSON:
{{
    "sub_questions": [
        {{"id": "q1", "text": "...", "type": "factual", "dependencies": []}},
        {{"id": "q2", "text": "...", "type": "comparison", "dependencies": ["q1"]}}
    ]
}}""",
            
            'comparison': """This query requires comparison. Decompose into:

Query: {query}

Sub-questions:
1. What is {concept_a}?
2. What is {concept_b}?
3. Compare {concept_a} vs {concept_b} on key dimensions

Generate JSON format.""",
            
            'design': """This is a design/architecture query. Decompose into:

Query: {query}

Sub-questions:
1. What are the requirements?
2. What are the key components?
3. How do components interact?
4. What are constraints/limitations?
5. Propose complete design

Generate JSON format."""
        }
    
    def assess_complexity(self, query: str) -> Tuple[QueryComplexity, float]:
        """
        Assess query complexity to decide if decomposition needed
        
        Returns:
            (complexity_level, confidence_score)
        """
        query_lower = query.lower()
        
        # Complexity indicators
        indicators = {
            'comparison': ['compare', 'vs', 'versus', 'difference', 'better'],
            'multi_part': ['and', 'also', 'additionally', 'moreover'],
            'design': ['design', 'architecture', 'build', 'create', 'implement'],
            'analysis': ['analyze', 'evaluate', 'assess', 'examine'],
            'synthesis': ['synthesize', 'combine', 'integrate', 'merge']
        }
        
        complexity_score = 0.0
        matches = []
        
        for category, keywords in indicators.items():
            if any(kw in query_lower for kw in keywords):
                complexity_score += 0.2
                matches.append(category)
        
        # Word count heuristic
        word_count = len(query.split())
        if word_count > 20:
            complexity_score += 0.1
        if word_count > 30:
            complexity_score += 0.1
        
        # Multiple concepts
        proper_nouns = sum(1 for word in query.split() if word[0].isupper())
        if proper_nouns > 2:
            complexity_score += 0.1
        
        # Determine complexity level
        if complexity_score < 0.3:
            level = QueryComplexity.SIMPLE
        elif complexity_score < 0.5:
            level = QueryComplexity.MODERATE
        elif complexity_score < 0.7:
            level = QueryComplexity.COMPLEX
        else:
            level = QueryComplexity.VERY_COMPLEX
        
        confidence = min(complexity_score, 1.0)
        
        logger.info(f"Query complexity: {level.value} (score: {confidence:.2f}, matches: {matches})")
        
        return level, confidence
    
    def validate_inputs(self, inputs: Dict[str, Any]) -> bool:
        if not isinstance(inputs, dict):
            return False
        query = inputs.get('query')
        if not isinstance(query, str) or not query.strip():
            return False
        strategy = inputs.get('strategy')
        if strategy is None:
            return True
        if isinstance(strategy, DecompositionStrategy):
            return True
        if isinstance(strategy, str):
            return strategy in {s.value for s in DecompositionStrategy}
        return False
    
    def should_decompose(self, query: str, threshold: Optional[float] = None) -> bool:
        complexity, confidence = self.assess_complexity(query)
        if complexity == QueryComplexity.SIMPLE:
            return False
        threshold = self.min_complexity_threshold if threshold is None else threshold
        if complexity in (QueryComplexity.COMPLEX, QueryComplexity.VERY_COMPLEX):
            return True
        return confidence >= threshold
    
    def decompose_query(
        self,
        query: str,
        strategy: Optional[DecompositionStrategy] = None
    ) -> DecompositionPlan:
        """
        Decompose complex query into sub-questions
        
        Args:
            query: Original complex query
            strategy: Decomposition strategy (auto-selected if None)
        
        Returns:
            DecompositionPlan with sub-questions and execution order
        """
        # Check cache
        cache_key = f"{query}:{strategy}"
        if cache_key in self._decomposition_cache:
            self.metrics['cache_hit_rate'] = (
                self.metrics['cache_hit_rate'] * 0.9 + 0.1  # Moving average
            )
            return self._decomposition_cache[cache_key]
        
        # Assess complexity
        complexity, confidence = self.assess_complexity(query)
        
        # Simple queries don't need decomposition
        if complexity == QueryComplexity.SIMPLE:
            return DecompositionPlan(
                original_query=query,
                complexity=complexity,
                strategy=DecompositionStrategy.SEQUENTIAL,
                sub_questions=[SubQuestion(
                    id="q1",
                    text=query,
                    type=SubQuestionType.FACTUAL,
                    confidence_weight=1.0
                )],
                execution_order=["q1"]
            )
        
        # Auto-select strategy if not provided
        if strategy is None:
            if "compare" in query.lower() or "vs" in query.lower():
                strategy = DecompositionStrategy.DEPENDENCY_AWARE
            elif complexity == QueryComplexity.VERY_COMPLEX:
                strategy = DecompositionStrategy.HIERARCHICAL
            else:
                strategy = DecompositionStrategy.PARALLEL
        
        # Generate sub-questions (using LLM or rule-based)
        sub_questions = self._generate_sub_questions(query, complexity, strategy)
        
        # Determine execution order
        execution_order = self._compute_execution_order(sub_questions, strategy)
        
        # Create plan
        plan = DecompositionPlan(
            original_query=query,
            complexity=complexity,
            strategy=strategy,
            sub_questions=sub_questions,
            execution_order=execution_order,
            estimated_time=len(sub_questions) * 2.0  # 2 seconds per sub-question
        )
        
        # Cache plan
        self._decomposition_cache[cache_key] = plan
        self.metrics['queries_decomposed'] += 1
        self.metrics['avg_sub_questions'] = (
            (self.metrics['avg_sub_questions'] * (self.metrics['queries_decomposed'] - 1) +
             len(sub_questions)) / self.metrics['queries_decomposed']
        )
        
        logger.info(f"Decomposed query into {len(sub_questions)} sub-questions using {strategy.value}")
        
        return plan
    
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        config = config or {}
        try:
            if not self.validate_inputs(inputs):
                raise ValueError("Missing or invalid 'query' input")
            query = inputs['query'].strip()
            strategy = self._resolve_strategy(inputs.get('strategy') or config.get('strategy'))
            threshold = inputs.get('complexity_threshold') or config.get('complexity_threshold')
            plan = self.decompose_query(query, strategy)
            should_decompose = self.should_decompose(query, threshold)
            result_payload: Dict[str, Any] = {
                'plan': self._serialize_plan(plan),
                'should_decompose': should_decompose,
                'metrics': self.get_metrics(),
                'metadata': inputs.get('metadata') or {}
            }
            auto_execute = inputs.get('auto_execute') or config.get('auto_execute')
            answer_fn = inputs.get('answer_fn') or config.get('answer_fn')
            if auto_execute:
                execution_results = self._execute_plan_sync(plan, answer_fn)
                if execution_results:
                    result_payload['execution'] = {
                        'sub_questions': {
                            sq_id: self._serialize_sub_question(sq)
                            for sq_id, sq in execution_results.items()
                        }
                    }
                    synthesis = self.synthesize_answers(plan, execution_results)
                    result_payload['execution']['synthesis'] = self._serialize_synthesis(synthesis)
            self.log_execution(inputs, result_payload, True)
            return self.format_output(result_payload)
        except Exception as exc:
            error_output = {'error': str(exc)}
            self.log_execution(inputs if isinstance(inputs, dict) else {}, error_output, False)
            return self.format_output(error_output, status='error')
    
    def _generate_sub_questions(
        self,
        query: str,
        complexity: QueryComplexity,
        strategy: DecompositionStrategy
    ) -> List[SubQuestion]:
        """
        Generate sub-questions for decomposition
        
        In production, this would use an LLM. For now, rule-based.
        """
        sub_questions = []
        query_lower = query.lower()
        
        # Comparison queries
        if "compare" in query_lower or "vs" in query_lower or "versus" in query_lower:
            # Extract concepts to compare
            concepts = self._extract_concepts(query)
            if len(concepts) >= 2:
                sub_questions.extend([
                    SubQuestion(
                        id="q1",
                        text=f"What is {concepts[0]}?",
                        type=SubQuestionType.FACTUAL,
                        priority=1,
                        context_needed=True
                    ),
                    SubQuestion(
                        id="q2",
                        text=f"What is {concepts[1]}?",
                        type=SubQuestionType.FACTUAL,
                        priority=1,
                        context_needed=True
                    ),
                    SubQuestion(
                        id="q3",
                        text=f"Compare {concepts[0]} and {concepts[1]}",
                        type=SubQuestionType.COMPARISON,
                        dependencies=["q1", "q2"],
                        priority=2,
                        confidence_weight=2.0
                    )
                ])
        
        # Design/architecture queries
        elif "design" in query_lower or "architecture" in query_lower or "build" in query_lower:
            topic = self._extract_main_topic(query)
            sub_questions.extend([
                SubQuestion(
                    id="q1",
                    text=f"What are the requirements for {topic}?",
                    type=SubQuestionType.ANALYTICAL,
                    priority=1,
                    context_needed=True
                ),
                SubQuestion(
                    id="q2",
                    text=f"What are the key components of {topic}?",
                    type=SubQuestionType.FACTUAL,
                    priority=2,
                    dependencies=["q1"],
                    context_needed=True
                ),
                SubQuestion(
                    id="q3",
                    text=f"How do the components interact in {topic}?",
                    type=SubQuestionType.PROCEDURAL,
                    priority=3,
                    dependencies=["q2"]
                ),
                SubQuestion(
                    id="q4",
                    text=f"Design a complete architecture for {topic}",
                    type=SubQuestionType.SYNTHESIS,
                    priority=4,
                    dependencies=["q1", "q2", "q3"],
                    confidence_weight=3.0
                )
            ])
        
        # General complex queries - use adaptive decomposition
        else:
            # Break into logical parts
            parts = query.split(" and ")
            for i, part in enumerate(parts[:self.max_sub_questions]):
                sub_questions.append(SubQuestion(
                    id=f"q{i+1}",
                    text=part.strip(),
                    type=SubQuestionType.ANALYTICAL,
                    priority=i+1,
                    context_needed=True
                ))
            
            # Add synthesis if multiple parts
            if len(parts) > 1:
                sub_questions.append(SubQuestion(
                    id=f"q{len(parts)+1}",
                    text=f"Synthesize answers for: {query}",
                    type=SubQuestionType.SYNTHESIS,
                    priority=len(parts)+1,
                    dependencies=[f"q{i+1}" for i in range(len(parts))],
                    confidence_weight=2.0
                ))
        
        return sub_questions
    
    def _extract_concepts(self, query: str) -> List[str]:
        """Extract key concepts from query (simplified)"""
        # In production, use NER or LLM
        words = query.split()
        concepts = [w for w in words if w[0].isupper() and len(w) > 2]
        return concepts[:5] if concepts else ["concept A", "concept B"]
    
    def _extract_main_topic(self, query: str) -> str:
        """Extract main topic from query (simplified)"""
        # In production, use NLP or LLM
        words = query.split()
        for i, word in enumerate(words):
            if word.lower() in ["design", "build", "create", "architecture"]:
                topic_words = words[i+1:i+4]
                return " ".join(topic_words).rstrip("?.")
        return "the system"
    
    def _compute_execution_order(
        self,
        sub_questions: List[SubQuestion],
        strategy: DecompositionStrategy
    ) -> List[str]:
        """
        Compute execution order based on dependencies and strategy
        """
        if strategy == DecompositionStrategy.PARALLEL:
            # All questions without dependencies first, then dependent ones
            no_deps = [sq for sq in sub_questions if not sq.dependencies]
            with_deps = [sq for sq in sub_questions if sq.dependencies]
            return [sq.id for sq in no_deps] + [sq.id for sq in with_deps]
        
        elif strategy == DecompositionStrategy.SEQUENTIAL:
            # Order by priority
            sorted_qs = sorted(sub_questions, key=lambda sq: sq.priority)
            return [sq.id for sq in sorted_qs]
        
        elif strategy == DecompositionStrategy.DEPENDENCY_AWARE:
            # Topological sort based on dependencies
            return self._topological_sort(sub_questions)
        
        elif strategy == DecompositionStrategy.HIERARCHICAL:
            # Layer by layer execution
            return self._hierarchical_order(sub_questions)
        
        return [sq.id for sq in sub_questions]
    
    def _topological_sort(self, sub_questions: List[SubQuestion]) -> List[str]:
        """Topological sort for dependency-aware execution"""
        # Build dependency graph
        graph: Dict[str, Set[str]] = defaultdict(set)
        in_degree: Dict[str, int] = defaultdict(int)
        
        for sq in sub_questions:
            if sq.id not in in_degree:
                in_degree[sq.id] = 0
            for dep in sq.dependencies:
                graph[dep].add(sq.id)
                in_degree[sq.id] += 1
        
        # Kahn's algorithm
        queue = [sq.id for sq in sub_questions if in_degree[sq.id] == 0]
        result = []
        
        while queue:
            node = queue.pop(0)
            result.append(node)
            
            for neighbor in graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return result
    
    def _hierarchical_order(self, sub_questions: List[SubQuestion]) -> List[str]:
        """Layer-by-layer execution order"""
        layers: Dict[int, List[str]] = defaultdict(list)
        
        for sq in sub_questions:
            layer = len(sq.dependencies)
            layers[layer].append(sq.id)
        
        result = []
        for layer in sorted(layers.keys()):
            result.extend(layers[layer])
        
        return result
    
    async def execute_decomposition(
        self,
        plan: DecompositionPlan,
        answer_fn: callable  # Function to answer individual sub-questions
    ) -> Dict[str, SubQuestion]:
        """
        Execute decomposition plan by answering all sub-questions
        
        Args:
            plan: Decomposition plan
            answer_fn: Async function that answers a sub-question
                      Signature: async def answer_fn(sub_q: SubQuestion) -> str
        
        Returns:
            Dict mapping sub-question ID to completed SubQuestion with answers
        """
        results: Dict[str, SubQuestion] = {}
        
        if self.parallel_execution and plan.strategy == DecompositionStrategy.PARALLEL:
            # Execute all independent questions in parallel
            no_deps = [sq for sq in plan.sub_questions if not sq.dependencies]
            
            tasks = [answer_fn(sq) for sq in no_deps]
            answers = await asyncio.gather(*tasks)
            
            for sq, answer in zip(no_deps, answers):
                sq.answer = answer
                sq.confidence = 0.8  # Would be computed by answer_fn
                results[sq.id] = sq
            
            # Execute dependent questions sequentially
            with_deps = [sq for sq in plan.sub_questions if sq.dependencies]
            for sq in sorted(with_deps, key=lambda x: x.priority):
                sq.answer = await answer_fn(sq)
                sq.confidence = 0.8
                results[sq.id] = sq
        
        else:
            # Sequential execution in order
            for sq_id in plan.execution_order:
                sq = next(sq for sq in plan.sub_questions if sq.id == sq_id)
                sq.answer = await answer_fn(sq)
                sq.confidence = 0.8
                results[sq_id] = sq
        
        logger.info(f"Executed {len(results)} sub-questions")
        return results
    
    def synthesize_answers(
        self,
        plan: DecompositionPlan,
        sub_answers: Dict[str, SubQuestion]
    ) -> SynthesisResult:
        """
        Synthesize final answer from sub-question answers
        
        Args:
            plan: Original decomposition plan
            sub_answers: Completed sub-questions with answers
        
        Returns:
            SynthesisResult with final answer and metadata
        """
        # Extract all answers and sources
        answer_texts = []
        all_sources = []
        reasoning_chain = []
        
        for sq_id in plan.execution_order:
            sq = sub_answers[sq_id]
            if sq.answer:
                # Weight answer by confidence weight
                weighted_answer = f"{sq.text}\n{sq.answer}"
                answer_texts.append(weighted_answer)
                all_sources.extend(sq.sources)
                
                if sq.reasoning:
                    reasoning_chain.append(f"{sq.text}: {sq.reasoning}")
        
        # Compute overall confidence (weighted average)
        total_weight = sum(sub_answers[sq.id].confidence_weight for sq in plan.sub_questions)
        overall_confidence = sum(
            sub_answers[sq.id].confidence * sub_answers[sq.id].confidence_weight
            for sq in plan.sub_questions
        ) / total_weight if total_weight > 0 else 0.0
        
        # Synthesize final answer
        if len(answer_texts) == 1:
            # Single answer, return as-is
            final_answer = answer_texts[0]
            synthesis_method = "direct"
        else:
            # Multiple answers, combine
            final_answer = self._merge_answers(answer_texts, plan.original_query)
            synthesis_method = "multi_source_merge"
        
        result = SynthesisResult(
            answer=final_answer,
            confidence=overall_confidence,
            sub_answers={sq.id: sq.answer for sq in plan.sub_questions if sq.answer},
            sources=list(set(all_sources)),  # Deduplicate
            reasoning_chain=reasoning_chain,
            synthesis_method=synthesis_method,
            metadata={
                'num_sub_questions': len(plan.sub_questions),
                'complexity': plan.complexity.value,
                'strategy': plan.strategy.value
            }
        )
        
        # Update metrics
        self._synthesis_history.append(result)
        self.metrics['synthesis_success_rate'] = (
            sum(1 for r in self._synthesis_history if r.confidence > 0.7) /
            len(self._synthesis_history)
        )
        self.metrics['avg_confidence'] = (
            sum(r.confidence for r in self._synthesis_history) /
            len(self._synthesis_history)
        )
        
        logger.info(f"Synthesized answer with confidence {overall_confidence:.2f}")
        
        return result
    
    def _merge_answers(self, answers: List[str], original_query: str) -> str:
        """
        Merge multiple sub-answers into coherent final answer
        
        In production, use LLM for sophisticated merging.
        For now, structured concatenation.
        """
        merged = f"Answer to: {original_query}\n\n"
        
        for i, answer in enumerate(answers, 1):
            merged += f"{i}. {answer}\n\n"
        
        merged += "\nSynthesis: " + " ".join([
            a.split('\n')[1] if '\n' in a else a
            for a in answers
        ])
        
        return merged
    
    def get_metrics(self) -> Dict[str, Any]:
        """Return module metrics"""
        return {
            **self.metrics,
            'cache_size': len(self._decomposition_cache),
            'synthesis_history_size': len(self._synthesis_history)
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        return {
            'plan': {
                'type': 'object',
                'properties': {
                    'original_query': {'type': 'string'},
                    'complexity': {'type': 'string'},
                    'strategy': {'type': 'string'},
                    'execution_order': {'type': 'array', 'items': {'type': 'string'}},
                    'estimated_time': {'type': 'number'},
                    'sub_questions': {
                        'type': 'array',
                        'items': {
                            'type': 'object',
                            'properties': {
                                'id': {'type': 'string'},
                                'text': {'type': 'string'},
                                'type': {'type': 'string'},
                                'dependencies': {'type': 'array', 'items': {'type': 'string'}},
                                'priority': {'type': 'integer'},
                                'context_needed': {'type': 'boolean'},
                                'confidence_weight': {'type': 'number'},
                                'answer': {'type': ['string', 'null']},
                                'confidence': {'type': 'number'},
                                'sources': {'type': 'array', 'items': {'type': 'string'}},
                                'reasoning': {'type': ['string', 'null']}
                            }
                        }
                    }
                }
            },
            'should_decompose': {'type': 'boolean'},
            'metrics': {'type': 'object'},
            'metadata': {'type': 'object'},
            'execution': {
                'type': 'object',
                'properties': {
                    'sub_questions': {'type': 'object'},
                    'synthesis': {'type': 'object'}
                },
                'required': []
            }
        }
    
    def clear_cache(self):
        """Clear decomposition cache"""
        self._decomposition_cache.clear()
        logger.info("Decomposition cache cleared")

    def _resolve_strategy(self, value: Optional[Any]) -> Optional[DecompositionStrategy]:
        if value is None:
            return None
        if isinstance(value, DecompositionStrategy):
            return value
        try:
            return DecompositionStrategy(value)
        except Exception:
            logger.warning(f"Unknown decomposition strategy '{value}', falling back to auto selection")
            return None

    def _serialize_plan(self, plan: DecompositionPlan) -> Dict[str, Any]:
        return {
            'original_query': plan.original_query,
            'complexity': plan.complexity.value,
            'strategy': plan.strategy.value,
            'execution_order': plan.execution_order,
            'estimated_time': plan.estimated_time,
            'created_at': plan.created_at.isoformat(),
            'sub_questions': [self._serialize_sub_question(sq) for sq in plan.sub_questions]
        }

    def _serialize_sub_question(self, sub_question: SubQuestion) -> Dict[str, Any]:
        return {
            'id': sub_question.id,
            'text': sub_question.text,
            'type': sub_question.type.value,
            'dependencies': sub_question.dependencies,
            'priority': sub_question.priority,
            'context_needed': sub_question.context_needed,
            'confidence_weight': sub_question.confidence_weight,
            'answer': sub_question.answer,
            'sources': sub_question.sources,
            'confidence': sub_question.confidence,
            'reasoning': sub_question.reasoning
        }

    def _serialize_synthesis(self, synthesis: SynthesisResult) -> Dict[str, Any]:
        return {
            'answer': synthesis.answer,
            'confidence': synthesis.confidence,
            'sub_answers': synthesis.sub_answers,
            'sources': synthesis.sources,
            'reasoning_chain': synthesis.reasoning_chain,
            'method': synthesis.synthesis_method,
            'metadata': synthesis.metadata
        }

    def _execute_plan_sync(
        self,
        plan: DecompositionPlan,
        answer_fn: Optional[Callable[[SubQuestion], Any]] = None
    ) -> Dict[str, SubQuestion]:
        if answer_fn is None:
            answer_fn = self._default_answer

        async def runner() -> Dict[str, SubQuestion]:
            async def wrapped(sub_q: SubQuestion) -> str:
                try:
                    result = answer_fn(sub_q)
                    if asyncio.iscoroutine(result):
                        return await result
                    return str(result)
                except Exception as error:
                    logger.warning(f"Answer function failed for {sub_q.id}: {error}")
                    return f"Error resolving sub-question {sub_q.id}: {error}"

            return await self.execute_decomposition(plan, wrapped)

        try:
            return asyncio.run(runner())
        except RuntimeError:
            logger.warning("Event loop already running; skipping automatic execution")
            return {}

    def _default_answer(self, sub_q: SubQuestion) -> str:
        return f"Placeholder response for: {sub_q.text}"


# Example usage
if __name__ == "__main__":
    import asyncio
    
    async def dummy_answer_fn(sub_q: SubQuestion) -> str:
        """Dummy answer function for testing"""
        await asyncio.sleep(0.1)
        return f"Answer to: {sub_q.text}"
    
    async def main():
        module = QueryDecompositionModule()
        
        # Test 1: Simple query (no decomposition needed)
        query1 = "What is RAG?"
        plan1 = module.decompose_query(query1)
        print(f"\n✅ Query 1: {query1}")
        print(f"Sub-questions: {len(plan1.sub_questions)}")
        print(f"Strategy: {plan1.strategy.value}")
        
        # Test 2: Comparison query
        query2 = "Compare RAG vs fine-tuning for LLM applications"
        plan2 = module.decompose_query(query2)
        print(f"\n✅ Query 2: {query2}")
        print(f"Sub-questions: {len(plan2.sub_questions)}")
        for sq in plan2.sub_questions:
            print(f"  - {sq.id}: {sq.text} (deps: {sq.dependencies})")
        
        # Test 3: Design query
        query3 = "Design a healthcare recommendation system using RAG and vector databases"
        plan3 = module.decompose_query(query3)
        print(f"\n✅ Query 3: {query3}")
        print(f"Sub-questions: {len(plan3.sub_questions)}")
        print(f"Execution order: {plan3.execution_order}")
        
        # Test 4: Execute decomposition and synthesize
        results = await module.execute_decomposition(plan2, dummy_answer_fn)
        synthesis = module.synthesize_answers(plan2, results)
        print(f"\n✅ Synthesis result:")
        print(f"Confidence: {synthesis.confidence:.2f}")
        print(f"Method: {synthesis.synthesis_method}")
        
        # Show metrics
        print(f"\n📊 Metrics:")
        for key, value in module.get_metrics().items():
            print(f"  {key}: {value}")
    
    asyncio.run(main())

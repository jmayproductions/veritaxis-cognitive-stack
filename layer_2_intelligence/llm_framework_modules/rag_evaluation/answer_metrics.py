"""
Answer Metrics

Calculate answer quality metrics: Correctness, Relevance, Completeness, Fluency.
"""

from dataclasses import dataclass
from typing import List, Optional, Any, Dict
from enum import Enum


class AnswerQuality(Enum):
    """Overall answer quality levels"""
    POOR = 1
    FAIR = 2
    GOOD = 3
    EXCELLENT = 4


@dataclass
class CorrectnessScore:
    """Correctness evaluation"""
    score: float  # 0.0 to 1.0
    factual_accuracy: float  # Facts match reference
    no_hallucinations: float  # No false info
    
    def __str__(self) -> str:
        return f"Correctness: {self.score:.1%} (accuracy: {self.factual_accuracy:.1%}, no halluc: {self.no_hallucinations:.1%})"


@dataclass
class RelevanceScore:
    """Relevance to query"""
    score: float  # 0.0 to 1.0
    addresses_query: float  # Answers the question
    on_topic: float  # Stays on topic
    
    def __str__(self) -> str:
        return f"Relevance: {self.score:.1%} (addresses query: {self.addresses_query:.1%}, on topic: {self.on_topic:.1%})"


@dataclass
class CompletenessScore:
    """Completeness of answer"""
    score: float  # 0.0 to 1.0
    coverage: float  # Covers key points
    depth: float  # Sufficient detail
    
    def __str__(self) -> str:
        return f"Completeness: {self.score:.1%} (coverage: {self.coverage:.1%}, depth: {self.depth:.1%})"


@dataclass
class FluencyScore:
    """Language quality"""
    score: float  # 0.0 to 1.0
    grammar: float  # Grammatical correctness
    coherence: float  # Logical flow
    clarity: float  # Easy to understand
    
    def __str__(self) -> str:
        return f"Fluency: {self.score:.1%} (grammar: {self.grammar:.1%}, coherence: {self.coherence:.1%}, clarity: {self.clarity:.1%})"


@dataclass
class AnswerScore:
    """Complete answer evaluation"""
    correctness: float
    relevance: float
    completeness: float
    fluency: float
    
    overall: float = 0.0
    
    def __post_init__(self):
        """Calculate overall score"""
        if self.overall == 0.0:
            self.overall = (self.correctness + self.relevance + 
                          self.completeness + self.fluency) / 4.0


class AnswerMetrics:
    """
    Calculate answer quality metrics.
    
    Evaluates generated answers on multiple dimensions:
    - Correctness: Factual accuracy, no hallucinations
    - Relevance: Addresses query, stays on topic
    - Completeness: Coverage, depth
    - Fluency: Grammar, coherence, clarity
    
    Example:
        metrics = AnswerMetrics()
        
        score = metrics.evaluate(
            query="What is Redis?",
            answer="Redis is an in-memory data structure store...",
            reference="Redis is an in-memory key-value database...",
            context=retrieved_docs
        )
        
        print(f"Correctness: {score.correctness:.1%}")
        print(f"Relevance: {score.relevance:.1%}")
        print(f"Completeness: {score.completeness:.1%}")
        print(f"Fluency: {score.fluency:.1%}")
        print(f"Overall: {score.overall:.1%}")
    """
    
    def __init__(self):
        """Initialize answer metrics"""
        pass
    
    def evaluate(
        self,
        query: str,
        answer: str,
        reference: Optional[str] = None,
        context: Optional[List[Any]] = None,
        config: Optional[Any] = None
    ) -> AnswerScore:
        """
        Evaluate answer quality.
        
        Args:
            query: Original query
            answer: Generated answer
            reference: Reference/gold answer (optional)
            context: Retrieved documents (optional)
            config: Evaluation config (optional)
            
        Returns:
            Complete answer score
        """
        # Evaluate correctness
        correctness = self.correctness(
            answer=answer,
            reference=reference,
            context=context
        )
        
        # Evaluate relevance
        relevance = self.relevance(
            query=query,
            answer=answer
        )
        
        # Evaluate completeness
        completeness = self.completeness(
            answer=answer,
            reference=reference,
            context=context
        )
        
        # Evaluate fluency
        fluency = self.fluency(answer=answer)
        
        return AnswerScore(
            correctness=correctness.score,
            relevance=relevance.score,
            completeness=completeness.score,
            fluency=fluency.score
        )
    
    def correctness(
        self,
        answer: str,
        reference: Optional[str] = None,
        context: Optional[List[Any]] = None
    ) -> CorrectnessScore:
        """
        Evaluate factual correctness.
        
        Args:
            answer: Generated answer
            reference: Reference answer
            context: Source documents
            
        Returns:
            Correctness score
        """
        # Check factual accuracy vs reference
        if reference:
            factual_accuracy = self._token_overlap(answer, reference)
        else:
            factual_accuracy = 0.8  # Default if no reference
        
        # Check for hallucinations vs context
        if context:
            no_hallucinations = self._check_grounding(answer, context)
        else:
            no_hallucinations = 0.9  # Default if no context
        
        score = (factual_accuracy + no_hallucinations) / 2.0
        
        return CorrectnessScore(
            score=score,
            factual_accuracy=factual_accuracy,
            no_hallucinations=no_hallucinations
        )
    
    def relevance(
        self,
        query: str,
        answer: str
    ) -> RelevanceScore:
        """
        Evaluate relevance to query.
        
        Args:
            query: Original query
            answer: Generated answer
            
        Returns:
            Relevance score
        """
        # Check if answer addresses query
        addresses_query = self._token_overlap(query, answer)
        
        # Check if answer stays on topic
        # (Simple heuristic: check for query keywords)
        query_words = set(query.lower().split())
        answer_words = set(answer.lower().split())
        on_topic = len(query_words & answer_words) / len(query_words) if query_words else 0.0
        
        score = (addresses_query + on_topic) / 2.0
        
        return RelevanceScore(
            score=score,
            addresses_query=addresses_query,
            on_topic=on_topic
        )
    
    def completeness(
        self,
        answer: str,
        reference: Optional[str] = None,
        context: Optional[List[Any]] = None
    ) -> CompletenessScore:
        """
        Evaluate completeness of answer.
        
        Args:
            answer: Generated answer
            reference: Reference answer
            context: Source documents
            
        Returns:
            Completeness score
        """
        # Check coverage of reference key points
        if reference:
            coverage = self._token_overlap(reference, answer)
        else:
            coverage = 0.7  # Default if no reference
        
        # Check depth (answer length vs reference)
        if reference:
            answer_len = len(answer.split())
            ref_len = len(reference.split())
            depth = min(answer_len / ref_len, 1.0) if ref_len > 0 else 0.5
        else:
            depth = 0.7  # Default if no reference
        
        score = (coverage + depth) / 2.0
        
        return CompletenessScore(
            score=score,
            coverage=coverage,
            depth=depth
        )
    
    def fluency(
        self,
        answer: str
    ) -> FluencyScore:
        """
        Evaluate language quality.
        
        Args:
            answer: Generated answer
            
        Returns:
            Fluency score
        """
        # Grammar check (simple heuristics)
        grammar = self._check_grammar(answer)
        
        # Coherence check (sentence flow)
        coherence = self._check_coherence(answer)
        
        # Clarity check (readability)
        clarity = self._check_clarity(answer)
        
        score = (grammar + coherence + clarity) / 3.0
        
        return FluencyScore(
            score=score,
            grammar=grammar,
            coherence=coherence,
            clarity=clarity
        )
    
    def _token_overlap(self, text1: str, text2: str) -> float:
        """Calculate token overlap between two texts"""
        if not text1 or not text2:
            return 0.0
        
        tokens1 = set(text1.lower().split())
        tokens2 = set(text2.lower().split())
        
        if not tokens1 or not tokens2:
            return 0.0
        
        overlap = len(tokens1 & tokens2)
        return overlap / max(len(tokens1), len(tokens2))
    
    def _check_grounding(self, answer: str, context: List[Any]) -> float:
        """Check if answer is grounded in context (no hallucinations)"""
        if not context:
            return 0.9  # Default
        
        # Extract text from context
        context_text = " ".join([self._get_text(doc) for doc in context])
        
        # Check overlap
        overlap = self._token_overlap(answer, context_text)
        
        # High overlap = well grounded
        return overlap
    
    def _check_grammar(self, text: str) -> float:
        """Simple grammar check"""
        if not text:
            return 0.0
        
        # Basic heuristics
        score = 0.9  # Start high
        
        # Check for incomplete sentences
        if not text.strip().endswith(('.', '!', '?')):
            score -= 0.1
        
        # Check for all caps (yelling)
        if text.isupper():
            score -= 0.2
        
        # Check for repeated punctuation
        if '!!!' in text or '???' in text:
            score -= 0.1
        
        return max(score, 0.0)
    
    def _check_coherence(self, text: str) -> float:
        """Check logical flow"""
        if not text:
            return 0.0
        
        sentences = text.split('.')
        if len(sentences) < 2:
            return 0.8  # Single sentence is coherent
        
        # Check for transition words
        transitions = {'however', 'therefore', 'thus', 'moreover', 
                      'furthermore', 'additionally', 'consequently'}
        
        has_transitions = any(word in text.lower() for word in transitions)
        
        return 0.9 if has_transitions else 0.7
    
    def _check_clarity(self, text: str) -> float:
        """Check readability"""
        if not text:
            return 0.0
        
        words = text.split()
        if not words:
            return 0.0
        
        # Average word length (shorter = clearer)
        avg_word_len = sum(len(w) for w in words) / len(words)
        
        # Penalize very long words
        if avg_word_len > 8:
            return 0.6
        elif avg_word_len > 6:
            return 0.8
        else:
            return 0.9
    
    def _get_text(self, doc: Any) -> str:
        """Extract text from document"""
        if isinstance(doc, str):
            return doc
        elif isinstance(doc, dict):
            return doc.get('text', doc.get('content', ''))
        elif hasattr(doc, 'text'):
            return doc.text
        elif hasattr(doc, 'content'):
            return doc.content
        else:
            return str(doc)
    
    def bleu_score(
        self,
        reference: str,
        answer: str,
        n: int = 4
    ) -> float:
        """
        Calculate BLEU score (n-gram overlap).
        
        Simple implementation for answer evaluation.
        """
        if not reference or not answer:
            return 0.0
        
        ref_tokens = reference.lower().split()
        ans_tokens = answer.lower().split()
        
        if not ref_tokens or not ans_tokens:
            return 0.0
        
        # Calculate n-gram overlap
        scores = []
        for i in range(1, n + 1):
            ref_ngrams = self._get_ngrams(ref_tokens, i)
            ans_ngrams = self._get_ngrams(ans_tokens, i)
            
            if not ref_ngrams or not ans_ngrams:
                continue
            
            overlap = len(ref_ngrams & ans_ngrams)
            score = overlap / len(ans_ngrams)
            scores.append(score)
        
        if not scores:
            return 0.0
        
        # Geometric mean
        import math
        return math.exp(sum(math.log(s + 1e-10) for s in scores) / len(scores))
    
    def _get_ngrams(self, tokens: List[str], n: int) -> set:
        """Extract n-grams from tokens"""
        ngrams = set()
        for i in range(len(tokens) - n + 1):
            ngram = tuple(tokens[i:i+n])
            ngrams.add(ngram)
        return ngrams

"""
Confidence Scoring

Calculate confidence scores for generated answers.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class ConfidenceFactor(Enum):
    """Factors that affect confidence"""
    SOURCE_QUALITY = "source_quality"  # Quality of sources
    SOURCE_AGREEMENT = "source_agreement"  # Agreement between sources
    QUERY_MATCH = "query_match"  # How well sources match query
    ANSWER_COMPLETENESS = "answer_completeness"  # Answer covers question
    FACTUAL_CONSISTENCY = "factual_consistency"  # No contradictions
    SOURCE_COUNT = "source_count"  # Number of sources
    RECENCY = "recency"  # How recent the sources are


@dataclass
class ScoreBreakdown:
    """Breakdown of confidence score by factor"""
    source_quality: float = 0.0
    source_agreement: float = 0.0
    query_match: float = 0.0
    answer_completeness: float = 0.0
    factual_consistency: float = 0.0
    source_count: float = 0.0
    recency: float = 0.0
    
    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary"""
        return {
            'source_quality': self.source_quality,
            'source_agreement': self.source_agreement,
            'query_match': self.query_match,
            'answer_completeness': self.answer_completeness,
            'factual_consistency': self.factual_consistency,
            'source_count': self.source_count,
            'recency': self.recency,
        }


@dataclass
class ConfidenceScore:
    """Complete confidence score with breakdown"""
    overall: float  # 0-1 overall confidence
    breakdown: ScoreBreakdown
    factors_used: List[ConfidenceFactor] = field(default_factory=list)
    explanation: str = ""
    
    def __str__(self) -> str:
        return f"Confidence: {self.overall:.1%} ({self.explanation})"


class ConfidenceScorer:
    """
    Calculate confidence scores for generated answers.
    
    Considers multiple factors:
    - Source quality and agreement
    - Query-source match
    - Answer completeness
    - Factual consistency
    
    Example:
        scorer = ConfidenceScorer()
        
        score = scorer.score(
            query="What is Redis?",
            answer="Redis is an in-memory data store...",
            sources=retrieved_chunks
        )
        
        print(score.overall)  # 0.85
        print(score.breakdown.source_quality)  # 0.9
        print(score.explanation)  # "High quality sources with good agreement"
    """
    
    def __init__(self):
        """Initialize confidence scorer"""
        # Weights for each factor (must sum to 1.0)
        self.weights = {
            ConfidenceFactor.SOURCE_QUALITY: 0.25,
            ConfidenceFactor.SOURCE_AGREEMENT: 0.20,
            ConfidenceFactor.QUERY_MATCH: 0.20,
            ConfidenceFactor.ANSWER_COMPLETENESS: 0.15,
            ConfidenceFactor.FACTUAL_CONSISTENCY: 0.10,
            ConfidenceFactor.SOURCE_COUNT: 0.05,
            ConfidenceFactor.RECENCY: 0.05,
        }
    
    def score(
        self,
        query: str,
        answer: str,
        sources: List[Any]
    ) -> ConfidenceScore:
        """
        Calculate confidence score.
        
        Args:
            query: Original query
            answer: Generated answer
            sources: Source chunks used
            
        Returns:
            Confidence score with breakdown
        """
        breakdown = ScoreBreakdown()
        
        # Calculate each factor
        breakdown.source_quality = self._score_source_quality(sources)
        breakdown.source_agreement = self._score_source_agreement(sources)
        breakdown.query_match = self._score_query_match(query, sources)
        breakdown.answer_completeness = self._score_completeness(query, answer)
        breakdown.factual_consistency = self._score_consistency(answer, sources)
        breakdown.source_count = self._score_source_count(sources)
        breakdown.recency = self._score_recency(sources)
        
        # Calculate weighted overall score
        overall = (
            breakdown.source_quality * self.weights[ConfidenceFactor.SOURCE_QUALITY] +
            breakdown.source_agreement * self.weights[ConfidenceFactor.SOURCE_AGREEMENT] +
            breakdown.query_match * self.weights[ConfidenceFactor.QUERY_MATCH] +
            breakdown.answer_completeness * self.weights[ConfidenceFactor.ANSWER_COMPLETENESS] +
            breakdown.factual_consistency * self.weights[ConfidenceFactor.FACTUAL_CONSISTENCY] +
            breakdown.source_count * self.weights[ConfidenceFactor.SOURCE_COUNT] +
            breakdown.recency * self.weights[ConfidenceFactor.RECENCY]
        )
        
        # Generate explanation
        explanation = self._generate_explanation(breakdown, overall)
        
        return ConfidenceScore(
            overall=overall,
            breakdown=breakdown,
            factors_used=list(self.weights.keys()),
            explanation=explanation
        )
    
    def _score_source_quality(self, sources: List[Any]) -> float:
        """Score source quality (0-1)"""
        if not sources:
            return 0.0
        
        # Check for quality indicators
        qualities = []
        
        for source in sources:
            quality = 0.5  # Baseline
            
            # Higher quality if has metadata
            if self._has_metadata(source):
                quality += 0.2
            
            # Higher quality if from known domain
            if self._is_known_domain(source):
                quality += 0.2
            
            # Higher quality if has author
            if self._has_author(source):
                quality += 0.1
            
            qualities.append(min(quality, 1.0))
        
        return sum(qualities) / len(qualities)
    
    def _score_source_agreement(self, sources: List[Any]) -> float:
        """Score agreement between sources (0-1)"""
        if len(sources) <= 1:
            return 1.0  # Single source = perfect agreement
        
        # Simple heuristic: check text similarity
        texts = [self._get_text(s) for s in sources]
        
        # Count common words
        all_words = set()
        word_counts = []
        
        for text in texts:
            words = set(text.lower().split())
            all_words.update(words)
            word_counts.append(words)
        
        # Calculate pairwise overlap
        overlaps = []
        for i in range(len(word_counts)):
            for j in range(i + 1, len(word_counts)):
                overlap = len(word_counts[i] & word_counts[j])
                union = len(word_counts[i] | word_counts[j])
                if union > 0:
                    overlaps.append(overlap / union)
        
        return sum(overlaps) / len(overlaps) if overlaps else 0.5
    
    def _score_query_match(self, query: str, sources: List[Any]) -> float:
        """Score how well sources match query (0-1)"""
        if not sources:
            return 0.0
        
        query_words = set(query.lower().split())
        
        matches = []
        for source in sources:
            text = self._get_text(source).lower()
            source_words = set(text.split())
            
            # Calculate word overlap
            overlap = len(query_words & source_words)
            match_score = overlap / len(query_words) if query_words else 0.0
            matches.append(min(match_score, 1.0))
        
        return sum(matches) / len(matches)
    
    def _score_completeness(self, query: str, answer: str) -> float:
        """Score answer completeness (0-1)"""
        # Check if answer is long enough
        word_count = len(answer.split())
        
        if word_count < 10:
            return 0.3  # Too short
        elif word_count < 30:
            return 0.6  # Moderate
        elif word_count < 100:
            return 0.9  # Good length
        else:
            return 0.95  # Comprehensive
    
    def _score_consistency(self, answer: str, sources: List[Any]) -> float:
        """Score factual consistency (0-1)"""
        # Check for contradiction indicators
        answer_lower = answer.lower()
        
        # Look for hedging language (may indicate uncertainty)
        hedging_words = ['maybe', 'possibly', 'might', 'could', 'perhaps', 'unclear']
        hedging_count = sum(1 for word in hedging_words if word in answer_lower)
        
        if hedging_count > 2:
            return 0.5  # Lots of uncertainty
        elif hedging_count > 0:
            return 0.7  # Some uncertainty
        else:
            return 0.9  # Confident
    
    def _score_source_count(self, sources: List[Any]) -> float:
        """Score based on number of sources (0-1)"""
        count = len(sources)
        
        if count == 0:
            return 0.0
        elif count == 1:
            return 0.5  # Single source
        elif count == 2:
            return 0.7  # Two sources
        elif count >= 3:
            return 1.0  # Multiple sources
        
        return 0.5
    
    def _score_recency(self, sources: List[Any]) -> float:
        """Score source recency (0-1)"""
        # Check for date metadata
        dates = []
        
        for source in sources:
            date = self._get_date(source)
            if date:
                dates.append(date)
        
        if not dates:
            return 0.5  # No date info
        
        # In production, would parse and compare dates
        # For now, assume recent
        return 0.8
    
    def _has_metadata(self, source: Any) -> bool:
        """Check if source has metadata"""
        if isinstance(source, dict):
            return 'metadata' in source or 'title' in source
        return hasattr(source, 'metadata')
    
    def _is_known_domain(self, source: Any) -> bool:
        """Check if source is from known domain"""
        url = self._get_url(source)
        if not url:
            return False
        
        # Known reliable domains
        known = [
            'wikipedia.org', 'stackoverflow.com', 'github.com',
            'docs.python.org', 'developer.mozilla.org', '.edu', '.gov'
        ]
        
        return any(domain in url.lower() for domain in known)
    
    def _has_author(self, source: Any) -> bool:
        """Check if source has author"""
        if isinstance(source, dict):
            return 'author' in source
        elif hasattr(source, 'metadata'):
            meta = source.metadata
            if isinstance(meta, dict):
                return 'author' in meta
        return False
    
    def _get_text(self, source: Any) -> str:
        """Extract text from source"""
        if isinstance(source, dict):
            return source.get('text', source.get('content', ''))
        elif hasattr(source, 'text'):
            return source.text
        elif hasattr(source, 'content'):
            return source.content
        return str(source)
    
    def _get_url(self, source: Any) -> Optional[str]:
        """Get URL from source"""
        if isinstance(source, dict):
            return source.get('url', source.get('source'))
        elif hasattr(source, 'metadata'):
            meta = source.metadata
            if isinstance(meta, dict):
                return meta.get('url', meta.get('source'))
        return None
    
    def _get_date(self, source: Any) -> Optional[str]:
        """Get date from source"""
        if isinstance(source, dict):
            return source.get('date')
        elif hasattr(source, 'metadata'):
            meta = source.metadata
            if isinstance(meta, dict):
                return meta.get('date')
        return None
    
    def _generate_explanation(self, breakdown: ScoreBreakdown, overall: float) -> str:
        """Generate human-readable explanation"""
        if overall >= 0.9:
            return "Very high confidence - excellent sources with strong agreement"
        elif overall >= 0.8:
            return "High confidence - good quality sources"
        elif overall >= 0.7:
            return "Moderate confidence - acceptable sources"
        elif overall >= 0.6:
            return "Low confidence - limited source quality or agreement"
        else:
            return "Very low confidence - poor sources or significant uncertainty"

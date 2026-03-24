"""
Source Fusion

Combine information from multiple sources intelligently.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class FusionStrategy(Enum):
    """Strategies for fusing sources"""
    CONCATENATE = "concatenate"  # Simple concatenation
    RANK_BASED = "rank_based"  # Use highest ranked sources
    AGREEMENT_BASED = "agreement_based"  # Prioritize agreeing sources
    DIVERSITY = "diversity"  # Maximize source diversity
    TEMPORAL = "temporal"  # Prefer recent sources


class SourceAgreement(Enum):
    """Level of agreement between sources"""
    FULL = "full"  # Complete agreement
    PARTIAL = "partial"  # Mostly agree
    CONFLICTING = "conflicting"  # Contradictory
    INDEPENDENT = "independent"  # Cover different aspects


class ConflictResolution(Enum):
    """How to resolve conflicting sources"""
    MAJORITY = "majority"  # Go with majority
    HIGHEST_QUALITY = "highest_quality"  # Use best source
    ALL_PERSPECTIVES = "all_perspectives"  # Include all views
    MOST_RECENT = "most_recent"  # Use newest


@dataclass
class FusedSource:
    """Result of source fusion"""
    sources: List[Any]
    fused_text: str
    agreement: float  # 0-1, how much sources agree
    strategy: FusionStrategy
    conflicts: List[str] = field(default_factory=list)
    
    def __str__(self) -> str:
        return f"Fused {len(self.sources)} sources (agreement: {self.agreement:.1%})"


class SourceFusion:
    """
    Combine information from multiple sources.
    
    Handles conflicting information, ranks sources by quality,
    and creates cohesive merged content.
    
    Example:
        fusion = SourceFusion()
        
        sources = [chunk1, chunk2, chunk3]
        
        fused = fusion.fuse(sources, query="What is Redis?")
        
        print(fused.fused_text)
        # Combined text from all sources
        
        print(f"Agreement: {fused.agreement}")
        # 0.85 - sources mostly agree
        
        if fused.conflicts:
            print("Conflicts found:")
            for conflict in fused.conflicts:
                print(f"  - {conflict}")
    """
    
    def __init__(
        self,
        strategy: FusionStrategy = FusionStrategy.RANK_BASED,
        conflict_resolution: ConflictResolution = ConflictResolution.HIGHEST_QUALITY
    ):
        """
        Initialize source fusion.
        
        Args:
            strategy: Fusion strategy to use
            conflict_resolution: How to resolve conflicts
        """
        self.strategy = strategy
        self.conflict_resolution = conflict_resolution
    
    def fuse(self, sources: List[Any], query: str = "") -> FusedSource:
        """
        Fuse multiple sources.
        
        Args:
            sources: Source chunks to fuse
            query: Original query (for relevance)
            
        Returns:
            Fused source with combined text
        """
        if not sources:
            return FusedSource(
                sources=[],
                fused_text="",
                agreement=0.0,
                strategy=self.strategy
            )
        
        if len(sources) == 1:
            return FusedSource(
                sources=sources,
                fused_text=self._get_text(sources[0]),
                agreement=1.0,
                strategy=self.strategy
            )
        
        # Apply fusion strategy
        if self.strategy == FusionStrategy.CONCATENATE:
            fused_text = self._concatenate(sources)
        elif self.strategy == FusionStrategy.RANK_BASED:
            fused_text = self._rank_based(sources)
        elif self.strategy == FusionStrategy.AGREEMENT_BASED:
            fused_text = self._agreement_based(sources)
        elif self.strategy == FusionStrategy.DIVERSITY:
            fused_text = self._diversity_based(sources)
        elif self.strategy == FusionStrategy.TEMPORAL:
            fused_text = self._temporal_based(sources)
        else:
            fused_text = self._concatenate(sources)
        
        # Calculate agreement
        agreement = self._calculate_agreement(sources)
        
        # Detect conflicts
        conflicts = self._detect_conflicts(sources)
        
        return FusedSource(
            sources=sources,
            fused_text=fused_text,
            agreement=agreement,
            strategy=self.strategy,
            conflicts=conflicts
        )
    
    def _concatenate(self, sources: List[Any]) -> str:
        """Simple concatenation"""
        texts = [self._get_text(s) for s in sources]
        return " ".join(texts)
    
    def _rank_based(self, sources: List[Any]) -> str:
        """Use highest ranked sources"""
        # Assume sources are already ranked by retrieval
        # Use top 3
        top_sources = sources[:3]
        texts = [self._get_text(s) for s in top_sources]
        return " ".join(texts)
    
    def _agreement_based(self, sources: List[Any]) -> str:
        """Prioritize agreeing sources"""
        # Find sources with high overlap
        texts = [self._get_text(s) for s in sources]
        
        # Calculate pairwise agreement
        agreements = []
        for i, text in enumerate(texts):
            words = set(text.lower().split())
            agreement_scores = []
            
            for j, other_text in enumerate(texts):
                if i != j:
                    other_words = set(other_text.lower().split())
                    overlap = len(words & other_words)
                    union = len(words | other_words)
                    score = overlap / union if union > 0 else 0.0
                    agreement_scores.append(score)
            
            avg_agreement = sum(agreement_scores) / len(agreement_scores) if agreement_scores else 0.0
            agreements.append((i, avg_agreement))
        
        # Sort by agreement
        agreements.sort(key=lambda x: x[1], reverse=True)
        
        # Use top agreeing sources
        top_indices = [i for i, _ in agreements[:3]]
        selected_texts = [texts[i] for i in top_indices]
        
        return " ".join(selected_texts)
    
    def _diversity_based(self, sources: List[Any]) -> str:
        """Maximize diversity"""
        # Select sources with minimal overlap
        texts = [self._get_text(s) for s in sources]
        
        if not texts:
            return ""
        
        # Start with first source
        selected = [texts[0]]
        selected_words = set(texts[0].lower().split())
        
        # Add sources that add new information
        for text in texts[1:]:
            words = set(text.lower().split())
            new_words = words - selected_words
            
            # Add if adds significant new content
            if len(new_words) > len(words) * 0.3:
                selected.append(text)
                selected_words.update(words)
        
        return " ".join(selected)
    
    def _temporal_based(self, sources: List[Any]) -> str:
        """Prefer recent sources"""
        # Sort by date if available
        dated_sources = []
        undated_sources = []
        
        for source in sources:
            date = self._get_date(source)
            if date:
                dated_sources.append((source, date))
            else:
                undated_sources.append(source)
        
        # Sort by date (newest first)
        dated_sources.sort(key=lambda x: x[1], reverse=True)
        
        # Use recent sources first
        sorted_sources = [s for s, _ in dated_sources] + undated_sources
        texts = [self._get_text(s) for s in sorted_sources[:3]]
        
        return " ".join(texts)
    
    def _calculate_agreement(self, sources: List[Any]) -> float:
        """Calculate agreement between sources"""
        if len(sources) <= 1:
            return 1.0
        
        texts = [self._get_text(s) for s in sources]
        
        # Calculate pairwise word overlap
        overlaps = []
        for i in range(len(texts)):
            words_i = set(texts[i].lower().split())
            for j in range(i + 1, len(texts)):
                words_j = set(texts[j].lower().split())
                overlap = len(words_i & words_j)
                union = len(words_i | words_j)
                if union > 0:
                    overlaps.append(overlap / union)
        
        return sum(overlaps) / len(overlaps) if overlaps else 0.0
    
    def _detect_conflicts(self, sources: List[Any]) -> List[str]:
        """Detect conflicting information"""
        conflicts = []
        
        # Look for numerical contradictions
        texts = [self._get_text(s) for s in sources]
        
        # Extract numbers from each source
        import re
        numbers_by_source = []
        for text in texts:
            numbers = re.findall(r'\b\d+(?:\.\d+)?\b', text)
            numbers_by_source.append(set(numbers))
        
        # Check for different numbers (potential conflict)
        all_numbers = set()
        for numbers in numbers_by_source:
            all_numbers.update(numbers)
        
        # If sources have different numbers, may be conflict
        if len(all_numbers) > len(numbers_by_source):
            conflicts.append("Sources contain different numerical values")
        
        # Look for negation patterns
        negation_patterns = [
            r'\bnot\b', r'\bno\b', r'\bnever\b',
            r'\bdoesn\'t\b', r'\bdon\'t\b', r'\bisn\'t\b'
        ]
        
        negation_counts = []
        for text in texts:
            count = sum(1 for pattern in negation_patterns if re.search(pattern, text, re.I))
            negation_counts.append(count)
        
        # If some sources have negations and others don't
        if max(negation_counts) > 0 and min(negation_counts) == 0:
            conflicts.append("Sources may contain contradictory statements")
        
        return conflicts
    
    def _get_text(self, source: Any) -> str:
        """Extract text from source"""
        if isinstance(source, dict):
            return source.get('text', source.get('content', ''))
        elif hasattr(source, 'text'):
            return source.text
        elif hasattr(source, 'content'):
            return source.content
        return str(source)
    
    def _get_date(self, source: Any) -> Optional[str]:
        """Get date from source"""
        if isinstance(source, dict):
            return source.get('date')
        elif hasattr(source, 'metadata'):
            meta = source.metadata
            if isinstance(meta, dict):
                return meta.get('date')
        return None

"""
Query Expansion
===============

Expands queries with synonyms, related terms, and variants to improve retrieval recall.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
import re


class ExpansionStrategy(Enum):
    """Query expansion strategies."""
    SYNONYMS = "synonyms"  # Add synonyms
    RELATED_TERMS = "related_terms"  # Add related concepts
    SPELLING_VARIANTS = "spelling_variants"  # Handle typos
    ENTITY_EXPANSION = "entity_expansion"  # Expand entities
    MULTI_LANGUAGE = "multi_language"  # Multi-language expansion
    LLM_BASED = "llm_based"  # Use LLM to generate variants


@dataclass
class ExpandedQuery:
    """Query expansion result."""
    original_query: str
    expanded_terms: List[str]
    synonyms: List[str] = field(default_factory=list)
    related_terms: List[str] = field(default_factory=list)
    spelling_corrections: List[str] = field(default_factory=list)
    
    @property
    def combined_query(self) -> str:
        """Combine all expansions into single query."""
        all_terms = [self.original_query]
        all_terms.extend(self.expanded_terms)
        all_terms.extend(self.synonyms)
        all_terms.extend(self.related_terms)
        
        # Deduplicate while preserving order
        seen = set()
        unique_terms = []
        for term in all_terms:
            term_lower = term.lower()
            if term_lower not in seen:
                seen.add(term_lower)
                unique_terms.append(term)
        
        return " ".join(unique_terms)
    
    @property
    def all_variants(self) -> List[str]:
        """Get all query variants."""
        variants = [
            self.original_query,
            self.combined_query
        ]
        
        # Add synonym-only variants
        if self.synonyms:
            variants.append(f"{self.original_query} {' '.join(self.synonyms)}")
        
        return variants


class QueryExpander:
    """
    Expands queries with synonyms, related terms, and variants.
    
    Example:
        ```python
        expander = QueryExpander()
        
        expanded = expander.expand(
            "machine learning algorithm",
            strategies=[ExpansionStrategy.SYNONYMS, ExpansionStrategy.RELATED_TERMS],
            max_expansions=5
        )
        
        print(expanded.combined_query)
        # "machine learning algorithm ML model training procedure method"
        ```
    """
    
    def __init__(self):
        # Simple synonym dictionary (can be replaced with WordNet, embeddings, etc.)
        self.synonyms = self._build_synonym_dict()
        
        # Common spelling corrections
        self.spelling_corrections = {}
        
        # Related terms (domain-specific)
        self.related_terms = {}
    
    def _build_synonym_dict(self) -> Dict[str, List[str]]:
        """
        Build synonym dictionary.
        
        In production, use:
        - WordNet
        - Word2Vec/GloVe embeddings
        - Domain-specific thesaurus
        - LLM-generated synonyms
        """
        return {
            # Technical terms
            "algorithm": ["method", "procedure", "technique", "approach"],
            "function": ["method", "procedure", "routine", "subroutine"],
            "error": ["bug", "issue", "problem", "exception"],
            "data": ["information", "dataset", "records", "values"],
            "model": ["architecture", "framework", "structure"],
            "train": ["fit", "learn", "optimize"],
            "predict": ["infer", "forecast", "estimate"],
            "machine learning": ["ML", "artificial intelligence", "AI"],
            
            # General terms
            "build": ["create", "construct", "develop", "make"],
            "use": ["utilize", "employ", "apply", "leverage"],
            "improve": ["enhance", "optimize", "refine", "better"],
            "find": ["locate", "discover", "identify", "search"],
            "show": ["display", "present", "demonstrate", "illustrate"],
            "fast": ["quick", "rapid", "speedy", "swift"],
            "large": ["big", "huge", "massive", "extensive"],
        }
    
    def expand(
        self,
        query: str,
        strategies: Optional[List[ExpansionStrategy]] = None,
        max_expansions: int = 5
    ) -> ExpandedQuery:
        """
        Expand query with multiple strategies.
        
        Args:
            query: Original query
            strategies: Expansion strategies to use (default: synonyms + related terms)
            max_expansions: Maximum number of expansion terms
            
        Returns:
            ExpandedQuery with all expansions
        """
        if strategies is None:
            strategies = [
                ExpansionStrategy.SYNONYMS,
                ExpansionStrategy.RELATED_TERMS,
            ]
        
        result = ExpandedQuery(
            original_query=query,
            expanded_terms=[]
        )
        
        # Apply each strategy
        if ExpansionStrategy.SYNONYMS in strategies:
            result.synonyms = self._get_synonyms(query)[:max_expansions]
        
        if ExpansionStrategy.RELATED_TERMS in strategies:
            result.related_terms = self._get_related_terms(query)[:max_expansions]
        
        if ExpansionStrategy.SPELLING_VARIANTS in strategies:
            result.spelling_corrections = self._get_spelling_variants(query)[:max_expansions]
        
        # Combine all expansions
        result.expanded_terms = (
            result.synonyms[:max_expansions//2] +
            result.related_terms[:max_expansions//2]
        )[:max_expansions]
        
        return result
    
    def _get_synonyms(self, query: str) -> List[str]:
        """Extract synonyms for query terms."""
        synonyms_found = []
        
        # Tokenize query (simple word split)
        terms = query.lower().split()
        
        # Check multi-word phrases first
        for phrase_len in range(3, 0, -1):
            for i in range(len(terms) - phrase_len + 1):
                phrase = " ".join(terms[i:i+phrase_len])
                if phrase in self.synonyms:
                    synonyms_found.extend(self.synonyms[phrase])
        
        # Check individual terms
        for term in terms:
            if term in self.synonyms:
                synonyms_found.extend(self.synonyms[term])
        
        # Deduplicate
        seen = set(query.lower().split())
        unique_synonyms = []
        for syn in synonyms_found:
            if syn.lower() not in seen:
                unique_synonyms.append(syn)
                seen.add(syn.lower())
        
        return unique_synonyms
    
    def _get_related_terms(self, query: str) -> List[str]:
        """Get related terms for query."""
        related = []
        
        # In production, use:
        # - Knowledge graph
        # - Embedding similarity
        # - Co-occurrence analysis
        # - LLM suggestions
        
        terms = query.lower().split()
        for term in terms:
            if term in self.related_terms:
                related.extend(self.related_terms[term])
        
        return related
    
    def _get_spelling_variants(self, query: str) -> List[str]:
        """Get spelling corrections/variants."""
        variants = []
        
        # In production, use:
        # - Spell checker (PySpellChecker, SymSpell)
        # - Edit distance algorithms
        # - Phonetic matching
        
        terms = query.lower().split()
        for term in terms:
            if term in self.spelling_corrections:
                variants.append(self.spelling_corrections[term])
        
        return variants


__all__ = ['QueryExpander', 'ExpandedQuery', 'ExpansionStrategy']

"""
Query expansion and rewriting to improve retrieval recall.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set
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
    """
    
    def __init__(self):
        # Simple synonym dictionary (can be replaced with WordNet, etc.)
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
        - Word2Vec/GloVe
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
            
            # General terms
            "build": ["create", "construct", "develop", "make"],
            "use": ["utilize", "employ", "apply", "leverage"],
            "improve": ["enhance", "optimize", "refine", "better"],
            "find": ["locate", "discover", "identify", "search"],
            "show": ["display", "present", "demonstrate", "illustrate"],
            
            # Add more as needed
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
            strategies: Expansion strategies to use (default: all)
            max_expansions: Maximum number of expansion terms
            
        Returns:
            ExpandedQuery with all expansions
        """
        if strategies is None:
            strategies = [
                ExpansionStrategy.SYNONYMS,
                ExpansionStrategy.RELATED_TERMS,
                ExpansionStrategy.SPELLING_VARIANTS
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
        )
        
        return result
    
    def _get_synonyms(self, query: str) -> List[str]:
        """Get synonyms for query terms."""
        synonyms = []
        terms = query.lower().split()
        
        for term in terms:
            if term in self.synonyms:
                synonyms.extend(self.synonyms[term])
        
        return list(set(synonyms))  # Deduplicate
    
    def _get_related_terms(self, query: str) -> List[str]:
        """Get related terms."""
        # Placeholder - could use:
        # - Co-occurrence statistics
        # - Word embeddings
        # - Knowledge graphs
        # - LLM generation
        
        related = []
        terms = query.lower().split()
        
        for term in terms:
            if term in self.related_terms:
                related.extend(self.related_terms[term])
        
        return related
    
    def _get_spelling_variants(self, query: str) -> List[str]:
        """Get spelling corrections."""
        # Simple correction (could use spell checker library)
        variants = []
        
        for term, correction in self.spelling_corrections.items():
            if term in query.lower():
                variants.append(query.lower().replace(term, correction))
        
        return variants
    
    def add_synonyms(self, term: str, synonyms: List[str]):
        """Add custom synonyms."""
        if term not in self.synonyms:
            self.synonyms[term] = []
        self.synonyms[term].extend(synonyms)
    
    def add_related_terms(self, term: str, related: List[str]):
        """Add custom related terms."""
        if term not in self.related_terms:
            self.related_terms[term] = []
        self.related_terms[term].extend(related)


class QueryRewriter:
    """
    Rewrites queries for better retrieval.
    
    Strategies:
    - Remove stop words
    - Extract key entities
    - Decompose complex queries
    - Standardize format
    """
    
    def __init__(self):
        self.stop_words = self._get_stop_words()
    
    def _get_stop_words(self) -> Set[str]:
        """Get common stop words."""
        return {
            "a", "an", "and", "are", "as", "at", "be", "by", "for",
            "from", "has", "he", "in", "is", "it", "its", "of", "on",
            "that", "the", "to", "was", "will", "with", "the", "this"
        }
    
    def rewrite(
        self,
        query: str,
        remove_stop_words: bool = True,
        extract_entities: bool = True,
        standardize: bool = True
    ) -> str:
        """
        Rewrite query for better retrieval.
        
        Args:
            query: Original query
            remove_stop_words: Remove common stop words
            extract_entities: Focus on key entities
            standardize: Standardize formatting
            
        Returns:
            Rewritten query
        """
        rewritten = query
        
        if standardize:
            # Remove extra whitespace
            rewritten = " ".join(rewritten.split())
            
            # Remove punctuation (except for important cases)
            rewritten = re.sub(r'[^\w\s\-]', ' ', rewritten)
        
        if remove_stop_words:
            terms = rewritten.lower().split()
            filtered_terms = [t for t in terms if t not in self.stop_words]
            rewritten = " ".join(filtered_terms)
        
        if extract_entities:
            # Simple entity extraction (could use NER)
            entities = self._extract_entities(rewritten)
            if entities:
                # Prioritize entities in query
                rewritten = " ".join(entities) + " " + rewritten
        
        return rewritten.strip()
    
    def _extract_entities(self, query: str) -> List[str]:
        """
        Extract key entities (capitalized words, technical terms).
        
        In production, use:
        - Named Entity Recognition (spaCy, etc.)
        - Technical term extraction
        - Domain-specific entity recognizers
        """
        # Simple extraction: find capitalized words
        words = query.split()
        entities = [w for w in words if w and w[0].isupper()]
        
        return entities
    
    def decompose(self, query: str) -> List[str]:
        """
        Decompose complex query into sub-queries.
        
        Example:
        "How to train a model and evaluate performance?"
        -> ["How to train a model", "How to evaluate performance"]
        """
        # Split on conjunctions
        conjunctions = [" and ", " or ", ", "]
        
        sub_queries = [query]
        for conj in conjunctions:
            new_queries = []
            for q in sub_queries:
                if conj in q.lower():
                    new_queries.extend([s.strip() for s in q.split(conj)])
                else:
                    new_queries.append(q)
            sub_queries = new_queries
        
        return [q for q in sub_queries if len(q.split()) > 2]  # Filter very short


class MultiQueryGenerator:
    """
    Generate multiple query variants for multi-query retrieval.
    """
    
    def __init__(self, expander: Optional[QueryExpander] = None):
        self.expander = expander or QueryExpander()
    
    def generate_variants(
        self,
        query: str,
        num_variants: int = 3,
        strategy: str = "diverse"
    ) -> List[str]:
        """
        Generate query variants.
        
        Args:
            query: Original query
            num_variants: Number of variants to generate
            strategy: "diverse" or "similar"
            
        Returns:
            List of query variants
        """
        variants = [query]  # Always include original
        
        # Synonym-based variants
        expanded = self.expander.expand(query)
        
        if strategy == "diverse":
            # Different combinations
            if expanded.synonyms:
                variants.append(f"{query} {expanded.synonyms[0]}")
            
            if expanded.related_terms:
                variants.append(f"{query} {expanded.related_terms[0]}")
            
            # Rewritten version
            rewriter = QueryRewriter()
            variants.append(rewriter.rewrite(query))
        
        elif strategy == "similar":
            # Similar variants with small changes
            for i, syn in enumerate(expanded.synonyms[:num_variants-1]):
                variants.append(f"{query} {syn}")
        
        # Deduplicate and limit
        seen = set()
        unique_variants = []
        for v in variants:
            v_lower = v.lower()
            if v_lower not in seen:
                seen.add(v_lower)
                unique_variants.append(v)
        
        return unique_variants[:num_variants]

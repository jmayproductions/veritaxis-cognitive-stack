"""
Query Decomposition

Break complex queries into simpler sub-queries.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Set
from enum import Enum
import re


class DecompositionStrategy(Enum):
    """Strategies for decomposing queries"""
    SEQUENTIAL = "sequential"  # Must be answered in order
    PARALLEL = "parallel"  # Can be answered independently
    HIERARCHICAL = "hierarchical"  # Parent-child relationships


class QueryRelation(Enum):
    """Relationships between sub-queries"""
    INDEPENDENT = "independent"  # No dependency
    REQUIRES = "requires"  # Depends on another query
    REFINES = "refines"  # Narrows scope of another
    ALTERNATIVES = "alternatives"  # Either/or relationship


@dataclass
class SubQuery:
    """A sub-query extracted from a complex query"""
    query: str
    index: int  # Order in decomposition
    relation: QueryRelation = QueryRelation.INDEPENDENT
    depends_on: Optional[int] = None  # Index of query this depends on
    importance: float = 1.0  # 0-1, higher = more important
    
    def __str__(self) -> str:
        dep = f" (requires #{self.depends_on})" if self.depends_on is not None else ""
        return f"#{self.index}: {self.query}{dep}"


@dataclass
class DecomposedQuery:
    """Result of query decomposition"""
    original_query: str
    sub_queries: List[SubQuery] = field(default_factory=list)
    strategy: DecompositionStrategy = DecompositionStrategy.PARALLEL
    
    @property
    def is_decomposed(self) -> bool:
        """Check if query was decomposed"""
        return len(self.sub_queries) > 1
    
    @property
    def dependencies(self) -> List[tuple[int, int]]:
        """Get dependency graph as (from, to) pairs"""
        deps = []
        for sq in self.sub_queries:
            if sq.depends_on is not None:
                deps.append((sq.depends_on, sq.index))
        return deps
    
    def get_execution_order(self) -> List[List[int]]:
        """Get sub-queries grouped by execution order"""
        if self.strategy == DecompositionStrategy.PARALLEL:
            # All at once
            return [[sq.index for sq in self.sub_queries]]
        
        if self.strategy == DecompositionStrategy.SEQUENTIAL:
            # One at a time
            return [[sq.index] for sq in self.sub_queries]
        
        # Hierarchical - topological sort
        return self._topological_sort()
    
    def _topological_sort(self) -> List[List[int]]:
        """Sort sub-queries by dependencies"""
        levels = []
        processed: Set[int] = set()
        
        while len(processed) < len(self.sub_queries):
            # Find queries with no unprocessed dependencies
            current_level = []
            for sq in self.sub_queries:
                if sq.index in processed:
                    continue
                
                if sq.depends_on is None or sq.depends_on in processed:
                    current_level.append(sq.index)
            
            if not current_level:
                # Circular dependency - break it
                remaining = [sq.index for sq in self.sub_queries if sq.index not in processed]
                current_level = remaining
            
            levels.append(current_level)
            processed.update(current_level)
        
        return levels


class QueryDecomposer:
    """
    Decompose complex queries into simpler sub-queries.
    
    Detects conjunctions, multiple questions, and sequential queries.
    
    Example:
        decomposer = QueryDecomposer()
        
        result = decomposer.decompose(
            "What is Redis and how does it compare to Memcached?"
        )
        
        for sq in result.sub_queries:
            print(sq)
        # #0: What is Redis?
        # #1: What is Memcached?
        # #2: How does Redis compare to Memcached? (requires #0, #1)
    """
    
    def __init__(self):
        """Initialize decomposer"""
        self.conjunction_patterns = [
            re.compile(r'\band\s+', re.I),
            re.compile(r'\bor\s+', re.I),
            re.compile(r'\balso\s+', re.I),
            re.compile(r'\badditionally\s+', re.I),
        ]
        
        self.sequential_markers = [
            'then', 'next', 'after', 'subsequently',
            'first', 'second', 'finally'
        ]
    
    def decompose(self, query: str) -> DecomposedQuery:
        """
        Decompose a complex query.
        
        Args:
            query: Query string
            
        Returns:
            Decomposed query with sub-queries
        """
        result = DecomposedQuery(original_query=query)
        
        # Check if query needs decomposition
        if not self._needs_decomposition(query):
            # Return as-is
            result.sub_queries = [
                SubQuery(query=query, index=0, importance=1.0)
            ]
            return result
        
        # Try different decomposition strategies
        
        # 1. Multiple question marks
        if query.count('?') > 1:
            sub_queries = self._split_by_questions(query)
            if sub_queries:
                result.sub_queries = sub_queries
                result.strategy = DecompositionStrategy.SEQUENTIAL
                return result
        
        # 2. Conjunctions (and, or)
        sub_queries = self._split_by_conjunctions(query)
        if sub_queries:
            result.sub_queries = sub_queries
            result.strategy = self._detect_strategy(query, sub_queries)
            return result
        
        # 3. Comparison decomposition
        if self._is_comparison(query):
            sub_queries = self._decompose_comparison(query)
            if sub_queries:
                result.sub_queries = sub_queries
                result.strategy = DecompositionStrategy.HIERARCHICAL
                return result
        
        # No decomposition possible
        result.sub_queries = [
            SubQuery(query=query, index=0, importance=1.0)
        ]
        
        return result
    
    def _needs_decomposition(self, query: str) -> bool:
        """Check if query needs decomposition"""
        # Multiple questions
        if query.count('?') > 1:
            return True
        
        # Has conjunctions
        if any(p.search(query) for p in self.conjunction_patterns):
            return True
        
        # Long query (heuristic)
        if len(query.split()) > 15:
            return True
        
        return False
    
    def _split_by_questions(self, query: str) -> List[SubQuery]:
        """Split by question marks"""
        parts = query.split('?')
        parts = [p.strip() + '?' for p in parts if p.strip()]
        
        return [
            SubQuery(query=q, index=i, importance=1.0)
            for i, q in enumerate(parts)
        ]
    
    def _split_by_conjunctions(self, query: str) -> List[SubQuery]:
        """Split by conjunctions"""
        # Find all conjunction positions
        conjunctions = []
        for pattern in self.conjunction_patterns:
            for match in pattern.finditer(query):
                conjunctions.append((match.start(), match.end(), match.group()))
        
        if not conjunctions:
            return []
        
        # Sort by position
        conjunctions.sort(key=lambda x: x[0])
        
        # Split at conjunctions
        parts = []
        last_end = 0
        
        for start, end, conj in conjunctions:
            if start > last_end:
                parts.append(query[last_end:start].strip())
            last_end = end
        
        # Add final part
        if last_end < len(query):
            parts.append(query[last_end:].strip())
        
        # Clean up parts
        parts = [p for p in parts if p and len(p) > 3]
        
        if len(parts) <= 1:
            return []
        
        # Create sub-queries
        sub_queries = []
        for i, part in enumerate(parts):
            # Add question mark if missing
            if not part.endswith('?') and '?' in query:
                part = part + '?'
            
            sub_queries.append(
                SubQuery(query=part, index=i, importance=1.0)
            )
        
        return sub_queries
    
    def _detect_strategy(self, query: str, sub_queries: List[SubQuery]) -> DecompositionStrategy:
        """Detect decomposition strategy"""
        query_lower = query.lower()
        
        # Check for sequential markers
        if any(marker in query_lower for marker in self.sequential_markers):
            return DecompositionStrategy.SEQUENTIAL
        
        # Check for dependencies
        has_deps = any(sq.depends_on is not None for sq in sub_queries)
        if has_deps:
            return DecompositionStrategy.HIERARCHICAL
        
        return DecompositionStrategy.PARALLEL
    
    def _is_comparison(self, query: str) -> bool:
        """Check if query is a comparison"""
        comparison_patterns = [
            r'\bvs\b',
            r'\bversus\b',
            r'\bcompared?\s+to\b',
            r'\bdifferen(ce|t)\s+between\b',
        ]
        
        return any(re.search(p, query, re.I) for p in comparison_patterns)
    
    def _decompose_comparison(self, query: str) -> List[SubQuery]:
        """Decompose comparison query"""
        # Extract entities being compared
        # This is simplified - real implementation would use NER
        
        # Try to find "X vs Y" or "X and Y"
        vs_pattern = re.compile(r'(.+?)\s+(vs|versus|compared\s+to)\s+(.+?)(?:\?|$)', re.I)
        match = vs_pattern.search(query)
        
        if match:
            entity1 = match.group(1).strip()
            entity2 = match.group(3).strip()
            
            # Create sub-queries
            sub_queries = [
                SubQuery(
                    query=f"What is {entity1}?",
                    index=0,
                    importance=0.8
                ),
                SubQuery(
                    query=f"What is {entity2}?",
                    index=1,
                    importance=0.8
                ),
                SubQuery(
                    query=f"How does {entity1} compare to {entity2}?",
                    index=2,
                    relation=QueryRelation.REQUIRES,
                    depends_on=0,  # Requires understanding both entities
                    importance=1.0
                )
            ]
            
            return sub_queries
        
        # Try "difference between X and Y"
        diff_pattern = re.compile(r'differen(?:ce|t)\s+between\s+(.+?)\s+and\s+(.+?)(?:\?|$)', re.I)
        match = diff_pattern.search(query)
        
        if match:
            entity1 = match.group(1).strip()
            entity2 = match.group(2).strip()
            
            sub_queries = [
                SubQuery(
                    query=f"What is {entity1}?",
                    index=0,
                    importance=0.8
                ),
                SubQuery(
                    query=f"What is {entity2}?",
                    index=1,
                    importance=0.8
                ),
                SubQuery(
                    query=f"What is the difference between {entity1} and {entity2}?",
                    index=2,
                    relation=QueryRelation.REQUIRES,
                    depends_on=0,
                    importance=1.0
                )
            ]
            
            return sub_queries
        
        return []
    
    def merge_results(self, sub_results: List[str]) -> str:
        """
        Merge results from sub-queries.
        
        Args:
            sub_results: Results from each sub-query
            
        Returns:
            Merged result
        """
        if len(sub_results) == 1:
            return sub_results[0]
        
        # Simple concatenation with numbering
        merged = []
        for i, result in enumerate(sub_results, 1):
            merged.append(f"{i}. {result}")
        
        return "\n\n".join(merged)

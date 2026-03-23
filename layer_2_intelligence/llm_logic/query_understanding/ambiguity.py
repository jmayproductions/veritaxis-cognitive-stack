"""
Ambiguity Resolution

Detect and resolve ambiguous queries.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict
from enum import Enum


class AmbiguityType(Enum):
    """Types of ambiguity in queries"""
    PRONOUN = "pronoun"  # "it", "they", "this"
    TEMPORAL = "temporal"  # "recent", "latest", "current"
    ENTITY = "entity"  # Unclear entity reference
    SCOPE = "scope"  # Unclear scope (all? some? specific?)
    TERM = "term"  # Ambiguous technical term
    CONTEXT = "context"  # Missing context


@dataclass
class Clarification:
    """A clarification needed for ambiguous query"""
    ambiguity_type: AmbiguityType
    question: str  # Question to ask user
    suggestions: List[str] = field(default_factory=list)  # Possible answers
    is_critical: bool = True  # Must be answered vs optional
    
    def __str__(self) -> str:
        q = f"❓ {self.question}"
        if self.suggestions:
            q += f"\n  Options: {', '.join(self.suggestions)}"
        return q


@dataclass
class AmbiguityCheck:
    """Result of ambiguity detection"""
    is_ambiguous: bool
    clarifications: List[str] = field(default_factory=list)
    ambiguity_types: List[AmbiguityType] = field(default_factory=list)
    confidence: float = 1.0  # 0 = very ambiguous, 1 = clear


@dataclass
class ResolvedQuery:
    """Query with ambiguity resolved"""
    original_query: str
    resolved_query: str
    resolutions: Dict[str, str] = field(default_factory=dict)  # what -> resolved value
    confidence: float = 1.0


class AmbiguityResolver:
    """
    Detect and resolve query ambiguity.
    
    Identifies unclear references, missing context, and vague terms.
    
    Example:
        resolver = AmbiguityResolver()
        
        check = resolver.check("How do I fix it?")
        if check.is_ambiguous:
            print(check.clarifications)
            # ["What are you trying to fix?"]
        
        # With context
        resolved = resolver.resolve(
            "How do I fix it?",
            context={"it": "the database connection"}
        )
        print(resolved.resolved_query)
        # "How do I fix the database connection?"
    """
    
    def __init__(self):
        """Initialize ambiguity resolver"""
        self.pronoun_patterns = [
            'it', 'this', 'that', 'these', 'those',
            'they', 'them', 'their',
            'he', 'she', 'his', 'her'
        ]
        
        self.temporal_vague = [
            'recent', 'latest', 'current', 'new',
            'old', 'previous', 'last'
        ]
        
        self.scope_vague = [
            'some', 'any', 'several', 'few', 'many'
        ]
    
    def check(self, query: str, entities: Optional[List] = None) -> AmbiguityCheck:
        """
        Check if query is ambiguous.
        
        Args:
            query: Query string
            entities: Extracted entities (optional)
            
        Returns:
            Ambiguity check result
        """
        clarifications = []
        ambiguity_types = []
        
        # Check for pronouns without clear antecedent
        if self._has_ambiguous_pronouns(query):
            clarifications.append("What does 'it' or 'this' refer to?")
            ambiguity_types.append(AmbiguityType.PRONOUN)
        
        # Check for vague temporal references
        if self._has_vague_temporal(query):
            clarifications.append("What time period are you asking about?")
            ambiguity_types.append(AmbiguityType.TEMPORAL)
        
        # Check for missing entities
        if self._has_missing_entities(query, entities):
            clarifications.append("Which specific entity are you asking about?")
            ambiguity_types.append(AmbiguityType.ENTITY)
        
        # Check for unclear scope
        if self._has_unclear_scope(query):
            clarifications.append("Are you asking about all cases or specific ones?")
            ambiguity_types.append(AmbiguityType.SCOPE)
        
        # Calculate confidence
        confidence = max(0.0, 1.0 - (len(ambiguity_types) * 0.25))
        
        return AmbiguityCheck(
            is_ambiguous=len(clarifications) > 0,
            clarifications=clarifications,
            ambiguity_types=ambiguity_types,
            confidence=confidence
        )
    
    def _has_ambiguous_pronouns(self, query: str) -> bool:
        """Check for ambiguous pronouns"""
        words = query.lower().split()
        
        # Pronouns at start are often ambiguous
        if words and words[0] in self.pronoun_patterns:
            return True
        
        # Check for pronouns without clear antecedent
        # This is simplified - real implementation would parse dependencies
        for pronoun in self.pronoun_patterns:
            if f' {pronoun} ' in f' {query.lower()} ':
                # Check if there's a clear antecedent nearby
                # (very simplified heuristic)
                return True
        
        return False
    
    def _has_vague_temporal(self, query: str) -> bool:
        """Check for vague temporal references"""
        query_lower = query.lower()
        
        # Check for vague temporal words without specific dates
        has_vague = any(word in query_lower for word in self.temporal_vague)
        has_specific = any(word in query_lower for word in ['2023', '2024', 'january', 'monday'])
        
        return has_vague and not has_specific
    
    def _has_missing_entities(self, query: str, entities: Optional[List]) -> bool:
        """Check for missing or unclear entities"""
        # Very short queries often lack context
        if len(query.split()) < 4:
            return True
        
        # No specific entities mentioned
        if entities is not None and len(entities) == 0:
            # But query seems to reference something
            if any(word in query.lower() for word in ['the', 'that', 'which']):
                return True
        
        return False
    
    def _has_unclear_scope(self, query: str) -> bool:
        """Check for unclear scope"""
        query_lower = query.lower()
        
        return any(word in query_lower for word in self.scope_vague)
    
    def resolve(
        self,
        query: str,
        context: Optional[Dict[str, str]] = None
    ) -> ResolvedQuery:
        """
        Resolve ambiguity using context.
        
        Args:
            query: Query string
            context: Context for resolution (e.g., {"it": "Redis"})
            
        Returns:
            Resolved query
        """
        if context is None:
            context = {}
        
        resolved_query = query
        resolutions = {}
        
        # Replace pronouns
        for pronoun in self.pronoun_patterns:
            if pronoun in context:
                # Simple replacement
                pattern = f' {pronoun} '
                replacement = f' {context[pronoun]} '
                if pattern in f' {resolved_query.lower()} ':
                    resolved_query = resolved_query.replace(pattern, replacement)
                    resolutions[pronoun] = context[pronoun]
        
        # Resolve temporal references
        for temporal in self.temporal_vague:
            if temporal in context:
                resolved_query = resolved_query.replace(temporal, context[temporal])
                resolutions[temporal] = context[temporal]
        
        # Calculate confidence based on how much was resolved
        confidence = 1.0 if resolutions else 0.5
        
        return ResolvedQuery(
            original_query=query,
            resolved_query=resolved_query,
            resolutions=resolutions,
            confidence=confidence
        )
    
    def suggest_clarifications(self, query: str) -> List[Clarification]:
        """
        Suggest specific clarifications for ambiguous query.
        
        Args:
            query: Query string
            
        Returns:
            List of clarifications
        """
        clarifications = []
        
        # Pronoun ambiguity
        if self._has_ambiguous_pronouns(query):
            clarifications.append(Clarification(
                ambiguity_type=AmbiguityType.PRONOUN,
                question="What does 'it' or 'this' refer to?",
                is_critical=True
            ))
        
        # Temporal ambiguity
        if self._has_vague_temporal(query):
            clarifications.append(Clarification(
                ambiguity_type=AmbiguityType.TEMPORAL,
                question="What time period?",
                suggestions=["Current/Latest", "Last month", "Last year", "Specific date"],
                is_critical=False
            ))
        
        # Scope ambiguity
        if self._has_unclear_scope(query):
            clarifications.append(Clarification(
                ambiguity_type=AmbiguityType.SCOPE,
                question="Which specific items?",
                suggestions=["All", "Most common", "Specific examples"],
                is_critical=False
            ))
        
        return clarifications
    
    def interactive_resolve(self, query: str) -> ResolvedQuery:
        """
        Interactively resolve ambiguity.
        
        This would prompt user for clarifications.
        Simplified version just returns the original query.
        
        Args:
            query: Query string
            
        Returns:
            Resolved query
        """
        # In a real implementation, this would:
        # 1. Detect ambiguities
        # 2. Ask user for clarifications
        # 3. Build context from answers
        # 4. Resolve using context
        
        check = self.check(query)
        
        if not check.is_ambiguous:
            return ResolvedQuery(
                original_query=query,
                resolved_query=query,
                confidence=1.0
            )
        
        # For now, just return original
        return ResolvedQuery(
            original_query=query,
            resolved_query=query,
            confidence=check.confidence
        )

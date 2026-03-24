"""
Conflict resolution strategies for ITT++ Engine
"""

from abc import ABC, abstractmethod
from typing import List, Tuple

from .models import Decision, Rule


class ConflictResolver(ABC):
    """Base class for conflict resolution strategies"""
    
    @abstractmethod
    def resolve(
        self,
        conflict_group: List[Tuple[Rule, Decision, float]]
    ) -> Tuple[Decision, List[Tuple[Rule, Decision, float]]]:
        """
        Resolve a conflict between multiple rules
        
        Args:
            conflict_group: List of (rule, decision, confidence) tuples
        
        Returns:
            (winning_decision, losing_rules)
        """
        pass


class PriorityWinsResolver(ConflictResolver):
    """Highest priority rule wins"""
    
    def resolve(
        self,
        conflict_group: List[Tuple[Rule, Decision, float]]
    ) -> Tuple[Decision, List[Tuple[Rule, Decision, float]]]:
        # Sort by priority group first, then by numeric priority
        sorted_group = sorted(
            conflict_group,
            key=lambda x: (x[0].priority_group.value, x[0].priority),
            reverse=True
        )
        
        winner = sorted_group[0]
        losers = sorted_group[1:]
        
        return winner[1], losers


class ConfidenceWinsResolver(ConflictResolver):
    """Highest confidence rule wins"""
    
    def resolve(
        self,
        conflict_group: List[Tuple[Rule, Decision, float]]
    ) -> Tuple[Decision, List[Tuple[Rule, Decision, float]]]:
        sorted_group = sorted(
            conflict_group,
            key=lambda x: x[2],  # confidence
            reverse=True
        )
        
        winner = sorted_group[0]
        losers = sorted_group[1:]
        
        return winner[1], losers


class WeightedResolver(ConflictResolver):
    """Score = priority × confidence, highest wins"""
    
    def resolve(
        self,
        conflict_group: List[Tuple[Rule, Decision, float]]
    ) -> Tuple[Decision, List[Tuple[Rule, Decision, float]]]:
        def score(item: Tuple[Rule, Decision, float]) -> float:
            rule, _, confidence = item
            return rule.priority * confidence
        
        sorted_group = sorted(
            conflict_group,
            key=score,
            reverse=True
        )
        
        winner = sorted_group[0]
        losers = sorted_group[1:]
        
        return winner[1], losers


class MultiWinnerResolver(ConflictResolver):
    """Allow multiple winners (non-conflicting decisions)"""
    
    def resolve(
        self,
        conflict_group: List[Tuple[Rule, Decision, float]]
    ) -> Tuple[Decision, List[Tuple[Rule, Decision, float]]]:
        # For multi-winner, return highest priority as "primary" winner
        # But this is a special case - caller should handle multiple decisions
        sorted_group = sorted(
            conflict_group,
            key=lambda x: (x[0].priority_group.value, x[0].priority),
            reverse=True
        )
        
        # Return primary winner, but losers aren't really suppressed
        return sorted_group[0][1], []


class DomainSpecificResolver(ConflictResolver):
    """
    Custom domain-specific logic
    Subclass this for your specific use case
    """
    
    def resolve(
        self,
        conflict_group: List[Tuple[Rule, Decision, float]]
    ) -> Tuple[Decision, List[Tuple[Rule, Decision, float]]]:
        # Default implementation: delegate to priority wins
        return PriorityWinsResolver().resolve(conflict_group)

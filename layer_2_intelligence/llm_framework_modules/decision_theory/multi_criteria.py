"""
Multi-Criteria Decision Making
================================

Decisions with multiple objectives and criteria.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import Alternative


@dataclass
class Criterion:
    """
    Decision criterion (objective)
    
    Dimension along which alternatives evaluated
    """
    
    criterion_id: str
    name: str
    description: str = ""
    
    # Weight/importance
    weight: float = 1.0
    
    # Higher is better?
    maximize: bool = True
    
    def __post_init__(self):
        if not self.criterion_id:
            self.criterion_id = f"criterion_{uuid.uuid4().hex[:8]}"


@dataclass
class MultiCriteriaDecision:
    """
    Multi-criteria decision problem
    
    Alternatives evaluated on multiple criteria
    """
    
    mcd_id: str
    
    # Alternatives
    alternatives: Set[Alternative] = field(default_factory=set)
    
    # Criteria
    criteria: List[Criterion] = field(default_factory=list)
    
    # Performance matrix: (alternative, criterion) → score
    performance: Dict[Tuple[Alternative, Criterion], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.mcd_id:
            self.mcd_id = f"MCD_{uuid.uuid4().hex[:8]}"
    
    def add_criterion(self, criterion: Criterion):
        """Add decision criterion"""
        self.criteria.append(criterion)
    
    def set_performance(self, alternative: Alternative, criterion: Criterion, score: float):
        """Set performance score"""
        self.performance[(alternative, criterion)] = score
    
    def normalize_criterion(self, criterion: Criterion) -> Dict[Alternative, float]:
        """
        Normalize scores for criterion
        
        x'_ij = (x_ij - min) / (max - min)
        """
        scores = [
            self.performance.get((alt, criterion), 0.0)
            for alt in self.alternatives
        ]
        
        if not scores:
            return {}
        
        min_score = min(scores)
        max_score = max(scores)
        range_score = max_score - min_score
        
        normalized = {}
        for alt in self.alternatives:
            score = self.performance.get((alt, criterion), 0.0)
            if range_score > 0:
                normalized[alt] = (score - min_score) / range_score
            else:
                normalized[alt] = 0.5
        
        return normalized


@dataclass
class WeightedSum:
    """
    Weighted sum method
    
    Score(a) = Σ w_i · x_i(a)
    """
    
    ws_id: str
    
    def __post_init__(self):
        if not self.ws_id:
            self.ws_id = f"weighted_sum_{uuid.uuid4().hex[:8]}"
    
    def score(
        self,
        mcd: MultiCriteriaDecision,
        alternative: Alternative
    ) -> float:
        """
        Compute weighted sum score
        """
        total_score = 0.0
        total_weight = 0.0
        
        for criterion in mcd.criteria:
            # Get normalized score
            normalized = mcd.normalize_criterion(criterion)
            score = normalized.get(alternative, 0.0)
            
            # Weight by importance
            total_score += criterion.weight * score
            total_weight += criterion.weight
        
        return total_score / total_weight if total_weight > 0 else 0.0
    
    def rank(self, mcd: MultiCriteriaDecision) -> List[Alternative]:
        """
        Rank alternatives by weighted sum
        """
        scores = {alt: self.score(mcd, alt) for alt in mcd.alternatives}
        return sorted(mcd.alternatives, key=lambda a: scores[a], reverse=True)


@dataclass
class ParetoOptimality:
    """
    Pareto optimality
    
    a is Pareto optimal if no b dominates a
    """
    
    pareto_id: str
    
    def __post_init__(self):
        if not self.pareto_id:
            self.pareto_id = f"pareto_{uuid.uuid4().hex[:8]}"
    
    def dominates(
        self,
        a1: Alternative,
        a2: Alternative,
        mcd: MultiCriteriaDecision
    ) -> bool:
        """
        a1 dominates a2 if
        a1 ≥ a2 on all criteria and a1 > a2 on at least one
        """
        at_least_one_better = False
        
        for criterion in mcd.criteria:
            score1 = mcd.performance.get((a1, criterion), 0.0)
            score2 = mcd.performance.get((a2, criterion), 0.0)
            
            if criterion.maximize:
                if score1 < score2:
                    return False
                if score1 > score2:
                    at_least_one_better = True
            else:
                if score1 > score2:
                    return False
                if score1 < score2:
                    at_least_one_better = True
        
        return at_least_one_better
    
    def pareto_frontier(self, mcd: MultiCriteriaDecision) -> Set[Alternative]:
        """
        Find Pareto frontier
        
        Set of non-dominated alternatives
        """
        frontier = set()
        
        for a1 in mcd.alternatives:
            is_dominated = False
            for a2 in mcd.alternatives:
                if a1 != a2 and self.dominates(a2, a1, mcd):
                    is_dominated = True
                    break
            
            if not is_dominated:
                frontier.add(a1)
        
        return frontier


@dataclass
class DominanceRelation:
    """
    Dominance relation
    
    a ≻ b: a dominates b on all criteria
    """
    
    dom_id: str
    
    def __post_init__(self):
        if not self.dom_id:
            self.dom_id = f"dominance_{uuid.uuid4().hex[:8]}"
    
    def strict_dominance(
        self,
        a1: Alternative,
        a2: Alternative,
        mcd: MultiCriteriaDecision
    ) -> bool:
        """
        Strict dominance: a1 > a2 on all criteria
        """
        for criterion in mcd.criteria:
            score1 = mcd.performance.get((a1, criterion), 0.0)
            score2 = mcd.performance.get((a2, criterion), 0.0)
            
            if criterion.maximize:
                if score1 <= score2:
                    return False
            else:
                if score1 >= score2:
                    return False
        
        return True


@dataclass
class TradeoffAnalysis:
    """
    Tradeoff analysis
    
    Analyze sacrifices on one criterion for gains on another
    """
    
    tradeoff_id: str
    
    def __post_init__(self):
        if not self.tradeoff_id:
            self.tradeoff_id = f"tradeoff_{uuid.uuid4().hex[:8]}"
    
    def marginal_rate_of_substitution(
        self,
        criterion1: Criterion,
        criterion2: Criterion
    ) -> float:
        """
        MRS: willingness to trade criterion1 for criterion2
        
        MRS = w₁/w₂ (in weighted sum)
        """
        if criterion2.weight > 0:
            return criterion1.weight / criterion2.weight
        return 0.0
    
    def indifference_curve(self) -> str:
        """
        Indifference curve
        
        Combinations giving same total value
        """
        return "Set of (x₁, x₂) with constant Σ w_i x_i"


__all__ = [
    'MultiCriteriaDecision',
    'Criterion',
    'WeightedSum',
    'ParetoOptimality',
    'DominanceRelation',
    'TradeoffAnalysis',
]

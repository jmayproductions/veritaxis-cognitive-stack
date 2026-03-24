"""
Decision Under Uncertainty
===========================

Decisions when probabilities unknown or ambiguous.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import Alternative, Outcome, State


@dataclass
class DecisionUnderUncertainty:
    """
    Decision under uncertainty
    
    States have unknown probabilities
    """
    
    uncertainty_id: str
    
    # Decision matrix
    payoff_matrix: Dict[Tuple[Alternative, State], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.uncertainty_id:
            self.uncertainty_id = f"uncertainty_{uuid.uuid4().hex[:8]}"
    
    def maximin(self, alternatives: Set[Alternative], states: Set[State]) -> Optional[Alternative]:
        """
        Maximin criterion (Wald)
        
        Choose alternative with best worst-case outcome
        max_a min_s u(a,s)
        """
        if not alternatives or not states:
            return None
        
        best_alternative = None
        best_min = float('-inf')
        
        for alt in alternatives:
            min_payoff = min(
                self.payoff_matrix.get((alt, s), float('-inf'))
                for s in states
            )
            if min_payoff > best_min:
                best_min = min_payoff
                best_alternative = alt
        
        return best_alternative
    
    def maximax(self, alternatives: Set[Alternative], states: Set[State]) -> Optional[Alternative]:
        """
        Maximax criterion
        
        Optimistic: best best-case outcome
        max_a max_s u(a,s)
        """
        if not alternatives or not states:
            return None
        
        best_alternative = None
        best_max = float('-inf')
        
        for alt in alternatives:
            max_payoff = max(
                self.payoff_matrix.get((alt, s), float('-inf'))
                for s in states
            )
            if max_payoff > best_max:
                best_max = max_payoff
                best_alternative = alt
        
        return best_alternative
    
    def minimax_regret(self, alternatives: Set[Alternative], states: Set[State]) -> Optional[Alternative]:
        """
        Minimax regret (Savage)
        
        Minimize maximum regret
        Regret = best possible - chosen
        """
        if not alternatives or not states:
            return None
        
        # Compute regret matrix
        regret = {}
        for s in states:
            best_in_state = max(
                self.payoff_matrix.get((a, s), float('-inf'))
                for a in alternatives
            )
            for alt in alternatives:
                regret[(alt, s)] = best_in_state - self.payoff_matrix.get((alt, s), 0)
        
        # Minimax over regret
        best_alternative = None
        best_max_regret = float('inf')
        
        for alt in alternatives:
            max_regret = max(regret.get((alt, s), 0) for s in states)
            if max_regret < best_max_regret:
                best_max_regret = max_regret
                best_alternative = alt
        
        return best_alternative
    
    def hurwicz(
        self,
        alternatives: Set[Alternative],
        states: Set[State],
        alpha: float = 0.5
    ) -> Optional[Alternative]:
        """
        Hurwicz criterion
        
        Weighted optimism-pessimism
        H(a) = α·max_s u(a,s) + (1-α)·min_s u(a,s)
        """
        if not alternatives or not states:
            return None
        
        best_alternative = None
        best_score = float('-inf')
        
        for alt in alternatives:
            max_payoff = max(self.payoff_matrix.get((alt, s), 0) for s in states)
            min_payoff = min(self.payoff_matrix.get((alt, s), 0) for s in states)
            
            score = alpha * max_payoff + (1 - alpha) * min_payoff
            
            if score > best_score:
                best_score = score
                best_alternative = alt
        
        return best_alternative


@dataclass
class DecisionUnderRisk:
    """
    Decision under risk
    
    States have known probabilities
    """
    
    risk_id: str
    
    def __post_init__(self):
        if not self.risk_id:
            self.risk_id = f"risk_{uuid.uuid4().hex[:8]}"
    
    def expected_value_criterion(self, alternative: Alternative) -> float:
        """
        Expected value
        
        EV(a) = Σ P(s) · V(a,s)
        """
        ev = alternative.expected_value()
        return ev if ev is not None else 0.0


@dataclass
class Lottery:
    """
    Lottery (probability distribution over outcomes)
    
    L = {(p₁, x₁), (p₂, x₂), ...}
    """
    
    lottery_id: str
    
    # Probability distribution
    distribution: Dict[Outcome, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.lottery_id:
            self.lottery_id = f"lottery_{uuid.uuid4().hex[:8]}"
    
    def is_valid(self) -> bool:
        """
        Valid lottery: probabilities sum to 1
        """
        return abs(sum(self.distribution.values()) - 1.0) < 1e-6
    
    def expected_value(self) -> float:
        """
        Expected value of lottery
        """
        ev = 0.0
        for outcome, prob in self.distribution.items():
            if outcome.value is not None:
                ev += prob * outcome.value
        return ev
    
    def compound_lottery(self, other: 'Lottery', alpha: float) -> 'Lottery':
        """
        Compound lottery
        
        L = α·L₁ + (1-α)·L₂
        """
        compound = Lottery(lottery_id=f"compound_{uuid.uuid4().hex[:8]}")
        
        for outcome, prob in self.distribution.items():
            compound.distribution[outcome] = alpha * prob
        
        for outcome, prob in other.distribution.items():
            if outcome in compound.distribution:
                compound.distribution[outcome] += (1 - alpha) * prob
            else:
                compound.distribution[outcome] = (1 - alpha) * prob
        
        return compound


@dataclass
class ProbabilityDistribution:
    """
    Probability distribution over states
    
    P(S) where Σ P(s) = 1
    """
    
    dist_id: str
    
    # State probabilities
    probabilities: Dict[State, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.dist_id:
            self.dist_id = f"dist_{uuid.uuid4().hex[:8]}"
    
    def is_valid(self) -> bool:
        """Valid probability distribution"""
        total = sum(self.probabilities.values())
        return abs(total - 1.0) < 1e-6 and all(0 <= p <= 1 for p in self.probabilities.values())
    
    def entropy(self) -> float:
        """
        Shannon entropy
        
        H(P) = -Σ P(s) log P(s)
        """
        import math
        h = 0.0
        for p in self.probabilities.values():
            if p > 0:
                h -= p * math.log2(p)
        return h


@dataclass
class ExpectedValue:
    """
    Expected value calculation
    """
    
    ev_id: str
    
    def __post_init__(self):
        if not self.ev_id:
            self.ev_id = f"ev_{uuid.uuid4().hex[:8]}"
    
    def compute(self, distribution: Dict[Any, float], values: Dict[Any, float]) -> float:
        """
        E[X] = Σ P(x) · V(x)
        """
        ev = 0.0
        for outcome, prob in distribution.items():
            value = values.get(outcome, 0.0)
            ev += prob * value
        return ev


@dataclass
class RiskAttitude:
    """
    Risk attitude
    
    Risk averse, neutral, or seeking
    """
    
    attitude_id: str
    attitude_type: str = "neutral"  # averse, neutral, seeking
    
    def __post_init__(self):
        if not self.attitude_id:
            self.attitude_id = f"attitude_{uuid.uuid4().hex[:8]}"
    
    def utility_curvature(self) -> str:
        """
        Utility function curvature
        
        Averse: concave (u'' < 0)
        Neutral: linear (u'' = 0)
        Seeking: convex (u'' > 0)
        """
        if self.attitude_type == "averse":
            return "Concave: u''(x) < 0"
        elif self.attitude_type == "seeking":
            return "Convex: u''(x) > 0"
        else:
            return "Linear: u''(x) = 0"
    
    def certainty_equivalent_relation(self) -> str:
        """
        CE vs EV relation
        """
        if self.attitude_type == "averse":
            return "CE < EV (risk premium > 0)"
        elif self.attitude_type == "seeking":
            return "CE > EV (risk premium < 0)"
        else:
            return "CE = EV (risk premium = 0)"


__all__ = [
    'DecisionUnderUncertainty',
    'DecisionUnderRisk',
    'ProbabilityDistribution',
    'ExpectedValue',
    'Lottery',
    'RiskAttitude',
]

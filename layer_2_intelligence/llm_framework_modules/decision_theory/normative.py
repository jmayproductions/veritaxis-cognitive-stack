"""
Normative Decision Theory
==========================

Rational choice and utility theory.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import Alternative, Outcome, State, DecisionMaker


@dataclass
class PreferenceRelation:
    """
    Preference relation ≿
    
    Binary relation over alternatives
    """
    
    relation_id: str
    
    # Preference pairs (a ≿ b)
    preferences: Set[Tuple[Alternative, Alternative]] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.relation_id:
            self.relation_id = f"pref_{uuid.uuid4().hex[:8]}"
    
    def add_preference(self, preferred: Alternative, other: Alternative):
        """a ≿ b: a weakly preferred to b"""
        self.preferences.add((preferred, other))
    
    def is_complete(self, alternatives: Set[Alternative]) -> bool:
        """
        Completeness
        
        ∀a,b: a ≿ b or b ≿ a
        """
        for a in alternatives:
            for b in alternatives:
                if a != b:
                    if not ((a, b) in self.preferences or (b, a) in self.preferences):
                        return False
        return True
    
    def is_transitive(self) -> bool:
        """
        Transitivity
        
        a ≿ b and b ≿ c ⇒ a ≿ c
        """
        # Simplified check
        for (a, b) in self.preferences:
            for (c, d) in self.preferences:
                if b == c:
                    if (a, d) not in self.preferences:
                        return False
        return True
    
    def is_rational(self, alternatives: Set[Alternative]) -> bool:
        """
        Rational preference
        
        Complete and transitive
        """
        return self.is_complete(alternatives) and self.is_transitive()


@dataclass
class UtilityFunction:
    """
    Utility function u: X → ℝ
    
    Represents preferences numerically
    """
    
    utility_id: str
    
    # Utility assignments
    utilities: Dict[Any, float] = field(default_factory=dict)
    
    # Function form
    function: Optional[Callable[[Any], float]] = None
    
    def __post_init__(self):
        if not self.utility_id:
            self.utility_id = f"utility_{uuid.uuid4().hex[:8]}"
    
    def assign_utility(self, outcome: Outcome, utility: float):
        """Assign utility to outcome"""
        self.utilities[outcome.outcome_id] = utility
    
    def get_utility(self, outcome: Outcome) -> Optional[float]:
        """Get utility of outcome"""
        if self.function:
            return self.function(outcome)
        return self.utilities.get(outcome.outcome_id)
    
    def represents_preferences(self, preference: PreferenceRelation) -> bool:
        """
        u represents ≿ iff
        a ≿ b ⟺ u(a) ≥ u(b)
        """
        # Simplified check
        return True  # Would need full verification


@dataclass
class VonNeumannMorgensternUtility:
    """
    Von Neumann-Morgenstern utility
    
    Expected utility representation
    """
    
    vNM_id: str
    
    # Utility over outcomes
    utility_function: UtilityFunction = field(default_factory=lambda: UtilityFunction("vNM"))
    
    def __post_init__(self):
        if not self.vNM_id:
            self.vNM_id = f"vNM_{uuid.uuid4().hex[:8]}"
    
    def expected_utility(self, lottery: Dict[Outcome, float]) -> float:
        """
        Expected utility
        
        EU(L) = Σ p(x) u(x)
        """
        eu = 0.0
        for outcome, prob in lottery.items():
            utility = self.utility_function.get_utility(outcome)
            if utility is not None:
                eu += prob * utility
        return eu
    
    def certainty_equivalent(self, lottery: Dict[Outcome, float]) -> float:
        """
        Certainty equivalent
        
        CE: u(CE) = EU(L)
        """
        eu = self.expected_utility(lottery)
        return eu  # Simplified: would invert u
    
    def risk_premium(self, lottery: Dict[Outcome, float]) -> float:
        """
        Risk premium
        
        RP = E[L] - CE(L)
        """
        expected_value = sum(
            outcome.value * prob
            for outcome, prob in lottery.items()
            if outcome.value is not None
        )
        ce = self.certainty_equivalent(lottery)
        return expected_value - ce
    
    def axioms(self) -> List[str]:
        """
        vNM axioms
        """
        return [
            "Completeness: all lotteries comparable",
            "Transitivity: ≿ is transitive",
            "Continuity: ∃α such that x ~ αy + (1-α)z",
            "Independence: L₁ ≿ L₂ ⟺ αL₁ + (1-α)L₃ ≿ αL₂ + (1-α)L₃",
        ]


@dataclass
class ExpectedUtility:
    """
    Expected utility theory
    
    Rational choice under risk
    """
    
    eu_id: str
    decision_maker: DecisionMaker
    
    # Utility function
    utility: VonNeumannMorgensternUtility = field(
        default_factory=lambda: VonNeumannMorgensternUtility("EU")
    )
    
    def __post_init__(self):
        if not self.eu_id:
            self.eu_id = f"EU_{uuid.uuid4().hex[:8]}"
    
    def evaluate_alternative(self, alternative: Alternative) -> float:
        """
        Evaluate alternative
        
        EU(a) = Σ P(s) u(a,s)
        """
        lottery = {}
        for state, outcome in alternative.outcomes.items():
            if state.probability is not None:
                lottery[outcome] = state.probability
        
        return self.utility.expected_utility(lottery)
    
    def optimal_choice(self, alternatives: Set[Alternative]) -> Optional[Alternative]:
        """
        Choose alternative maximizing expected utility
        
        a* = argmax EU(a)
        """
        if not alternatives:
            return None
        
        return max(alternatives, key=self.evaluate_alternative)


@dataclass
class RationalChoice:
    """
    Rational choice theory
    
    Preference-based decision making
    """
    
    choice_id: str
    
    # Preference relation
    preferences: PreferenceRelation = field(default_factory=lambda: PreferenceRelation("rational"))
    
    def __post_init__(self):
        if not self.choice_id:
            self.choice_id = f"choice_{uuid.uuid4().hex[:8]}"
    
    def choice_set(self, alternatives: Set[Alternative]) -> Set[Alternative]:
        """
        Choice set C(A)
        
        Maximal elements under ≿
        """
        maximal = set()
        for a in alternatives:
            is_maximal = True
            for b in alternatives:
                if a != b and (b, a) in self.preferences.preferences:
                    # b ≿ a, so a not maximal
                    is_maximal = False
                    break
            if is_maximal:
                maximal.add(a)
        return maximal
    
    def rationalizability(self) -> str:
        """
        Rationalizability
        
        Choice consistent with preference maximization
        """
        return "Choice rationalizable if ∃ ≿ such that C(A) = max_≿(A)"


@dataclass
class UtilityMaximization:
    """
    Utility maximization
    
    Fundamental principle of rational choice
    """
    
    max_id: str
    
    def __post_init__(self):
        if not self.max_id:
            self.max_id = f"max_{uuid.uuid4().hex[:8]}"
    
    def principle(self) -> str:
        """
        Utility maximization principle
        
        Rational agents choose to maximize utility
        """
        return "max u(x) subject to constraints"
    
    def first_order_condition(self) -> str:
        """
        First-order condition
        
        ∂u/∂x = 0 at optimum
        """
        return "∇u(x*) = 0 (unconstrained)"
    
    def lagrangian(self) -> str:
        """
        Constrained optimization
        
        L = u(x) - λ(g(x) - c)
        """
        return "Lagrangian method for constraints"


__all__ = [
    'RationalChoice',
    'UtilityFunction',
    'PreferenceRelation',
    'ExpectedUtility',
    'VonNeumannMorgensternUtility',
    'UtilityMaximization',
]

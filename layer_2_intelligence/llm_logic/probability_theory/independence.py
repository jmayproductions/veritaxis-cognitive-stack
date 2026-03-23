"""
Independence and Conditioning
==============================

Independence, conditional expectation, and Bayes' theorem.
"""

from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class Independence:
    """
    Independence X ⊥ Y
    
    P(X ∈ A, Y ∈ B) = P(X ∈ A)P(Y ∈ B)
    """
    
    independence_id: str
    
    def __post_init__(self):
        if not self.independence_id:
            self.independence_id = f"independence_{uuid.uuid4().hex[:8]}"
    
    def pairwise_definition(self) -> str:
        """
        X ⊥ Y ⟺ P(X ∈ A, Y ∈ B) = P(X ∈ A)P(Y ∈ B)
        """
        return "Events are independent if joint equals product"
    
    def factorization(self) -> str:
        """
        X ⊥ Y ⟺ f_{X,Y}(x,y) = f_X(x)f_Y(y)
        """
        return "Joint density/pmf factors"
    
    def expectation_product(self) -> str:
        """
        X ⊥ Y ⟹ E[XY] = E[X]E[Y]
        """
        return "Expectation of product is product of expectations"
    
    def mutual_independence(self) -> str:
        """
        X₁,...,Xₙ mutually independent if
        P(X₁ ∈ A₁,...,Xₙ ∈ Aₙ) = ∏P(Xᵢ ∈ Aᵢ)
        """
        return "Mutual independence requires all subsets"


@dataclass
class ConditionalExpectation:
    """
    Conditional expectation E[X|Y]
    
    Best predictor of X given Y
    """
    
    ce_id: str
    
    def __post_init__(self):
        if not self.ce_id:
            self.ce_id = f"cond_exp_{uuid.uuid4().hex[:8]}"
    
    def discrete_definition(self) -> str:
        """
        E[X|Y=y] = Σ x P(X=x|Y=y)
        """
        return "Expectation under conditional distribution"
    
    def tower_property(self) -> str:
        """
        E[E[X|Y]] = E[X]
        """
        return "Iterated expectation equals unconditional expectation"
    
    def linearity(self) -> str:
        """
        E[aX + bY|Z] = aE[X|Z] + bE[Y|Z]
        """
        return "Conditional expectation is linear"
    
    def taking_out_known(self) -> str:
        """
        E[g(Y)X|Y] = g(Y)E[X|Y]
        """
        return "Known factors can be taken out"
    
    def independence_simplification(self) -> str:
        """
        X ⊥ Y ⟹ E[X|Y] = E[X]
        """
        return "Conditioning on independent variable does nothing"


@dataclass
class LawOfTotalProbability:
    """
    Law of total probability
    
    P(A) = Σ P(A|Bᵢ)P(Bᵢ) for partition {Bᵢ}
    """
    
    ltp_id: str
    
    def __post_init__(self):
        if not self.ltp_id:
            self.ltp_id = f"ltp_{uuid.uuid4().hex[:8]}"
    
    def discrete_version(self) -> str:
        """
        P(A) = Σᵢ P(A|Bᵢ)P(Bᵢ)
        
        where {Bᵢ} partition Ω
        """
        return "Partition sample space and sum"
    
    def continuous_version(self) -> str:
        """
        f_X(x) = ∫ f_{X|Y}(x|y)f_Y(y)dy
        """
        return "Marginal from conditional and marginal"
    
    def expectation_version(self) -> str:
        """
        E[X] = E[E[X|Y]]
        """
        return "Tower property / law of total expectation"


@dataclass
class BayesTheorem:
    """
    Bayes' theorem
    
    P(A|B) = P(B|A)P(A) / P(B)
    """
    
    bayes_id: str
    
    def __post_init__(self):
        if not self.bayes_id:
            self.bayes_id = f"bayes_{uuid.uuid4().hex[:8]}"
    
    def basic_form(self) -> str:
        """
        P(A|B) = P(B|A)P(A) / P(B)
        """
        return "Posterior = Likelihood × Prior / Evidence"
    
    def with_partition(self) -> str:
        """
        P(Aᵢ|B) = P(B|Aᵢ)P(Aᵢ) / Σⱼ P(B|Aⱼ)P(Aⱼ)
        """
        return "Bayes with law of total probability in denominator"
    
    def continuous_version(self) -> str:
        """
        f_{Y|X}(y|x) = f_{X|Y}(x|y)f_Y(y) / f_X(x)
        """
        return "Bayes for densities"
    
    def odds_form(self) -> str:
        """
        O(A|B) = O(A) × P(B|A)/P(B|A^c)
        """
        return "Posterior odds = prior odds × likelihood ratio"


@dataclass
class ConditionalIndependence:
    """
    Conditional independence X ⊥ Y | Z
    
    P(X,Y|Z) = P(X|Z)P(Y|Z)
    """
    
    ci_id: str
    
    def __post_init__(self):
        if not self.ci_id:
            self.ci_id = f"cond_indep_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        X ⊥ Y | Z ⟺ P(X ∈ A, Y ∈ B | Z ∈ C) = P(X ∈ A|Z ∈ C)P(Y ∈ B|Z ∈ C)
        """
        return "Independent given third variable"
    
    def factorization(self) -> str:
        """
        f_{X,Y|Z}(x,y|z) = f_{X|Z}(x|z)f_{Y|Z}(y|z)
        """
        return "Conditional density factors"
    
    def does_not_imply_unconditional(self) -> str:
        """
        X ⊥ Y | Z ⇏ X ⊥ Y
        """
        return "Conditional independence ≠ unconditional independence"
    
    def graphical_models(self) -> str:
        """
        Used in Bayesian networks and graphical models
        """
        return "Key concept for probabilistic graphical models"


@dataclass
class MarkovProperty:
    """
    Markov property
    
    Future independent of past given present
    """
    
    markov_id: str
    
    def __post_init__(self):
        if not self.markov_id:
            self.markov_id = f"markov_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        P(Xₙ₊₁|X₀,...,Xₙ) = P(Xₙ₊₁|Xₙ)
        """
        return "Future depends only on present, not on past"
    
    def strong_markov_property(self) -> str:
        """
        Markov property holds at stopping times
        """
        return "Extension to random times"
    
    def time_homogeneous(self) -> str:
        """
        P(Xₙ₊₁|Xₙ) independent of n
        """
        return "Transition probabilities constant over time"
    
    def chapman_kolmogorov(self) -> str:
        """
        P^{(n+m)} = P^{(n)}P^{(m)}
        """
        return "n-step transitions via matrix multiplication"


__all__ = [
    'Independence',
    'ConditionalExpectation',
    'LawOfTotalProbability',
    'BayesTheorem',
    'ConditionalIndependence',
    'MarkovProperty',
]

"""
Bayesian Decision Theory
=========================

Decision making with belief updating and information acquisition.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import State, Alternative, Outcome


@dataclass
class PriorBelief:
    """
    Prior belief P(θ)
    
    Initial probability distribution over states
    """
    
    prior_id: str
    
    # Prior probabilities
    beliefs: Dict[State, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.prior_id:
            self.prior_id = f"prior_{uuid.uuid4().hex[:8]}"
    
    def is_valid(self) -> bool:
        """Valid probability distribution"""
        total = sum(self.beliefs.values())
        return abs(total - 1.0) < 1e-6
    
    def uniform(self, states: Set[State]):
        """Set uniform prior"""
        n = len(states)
        for state in states:
            self.beliefs[state] = 1.0 / n


@dataclass
class PosteriorBelief:
    """
    Posterior belief P(θ|e)
    
    Updated beliefs after observing evidence
    """
    
    posterior_id: str
    
    # Posterior probabilities
    beliefs: Dict[State, float] = field(default_factory=dict)
    
    # Evidence observed
    evidence: Optional[Any] = None
    
    def __post_init__(self):
        if not self.posterior_id:
            self.posterior_id = f"posterior_{uuid.uuid4().hex[:8]}"


@dataclass
class BayesianUpdating:
    """
    Bayesian updating
    
    P(θ|e) = P(e|θ) P(θ) / P(e)
    """
    
    update_id: str
    
    def __post_init__(self):
        if not self.update_id:
            self.update_id = f"update_{uuid.uuid4().hex[:8]}"
    
    def bayes_rule(
        self,
        prior: PriorBelief,
        likelihood: Dict[Tuple[Any, State], float],
        evidence: Any
    ) -> PosteriorBelief:
        """
        Apply Bayes' rule
        
        P(θ|e) ∝ P(e|θ) P(θ)
        """
        posterior = PosteriorBelief(posterior_id=f"post_{uuid.uuid4().hex[:8]}")
        posterior.evidence = evidence
        
        # Compute unnormalized posterior
        unnormalized = {}
        for state, prior_prob in prior.beliefs.items():
            likelihood_prob = likelihood.get((evidence, state), 0.0)
            unnormalized[state] = likelihood_prob * prior_prob
        
        # Normalize
        total = sum(unnormalized.values())
        if total > 0:
            for state, prob in unnormalized.items():
                posterior.beliefs[state] = prob / total
        
        return posterior
    
    def sequential_updating(
        self,
        prior: PriorBelief,
        likelihood: Dict[Tuple[Any, State], float],
        evidence_sequence: List[Any]
    ) -> PosteriorBelief:
        """
        Sequential Bayesian updating
        
        Update with each piece of evidence in sequence
        """
        current_belief = prior
        
        for evidence in evidence_sequence:
            # Create PriorBelief from current beliefs
            temp_prior = PriorBelief(prior_id="temp")
            temp_prior.beliefs = current_belief.beliefs.copy()
            
            # Update
            posterior = self.bayes_rule(temp_prior, likelihood, evidence)
            current_belief = posterior
        
        return current_belief


@dataclass
class BayesianDecision:
    """
    Bayesian decision theory
    
    Combines beliefs and utilities
    """
    
    bayes_id: str
    
    # Prior beliefs
    prior: PriorBelief = field(default_factory=lambda: PriorBelief("default"))
    
    def __post_init__(self):
        if not self.bayes_id:
            self.bayes_id = f"bayes_decision_{uuid.uuid4().hex[:8]}"
    
    def expected_utility(
        self,
        alternative: Alternative,
        utility: Dict[Outcome, float]
    ) -> float:
        """
        Expected utility given beliefs
        
        EU(a) = Σ P(θ) u(a,θ)
        """
        eu = 0.0
        for state, prob in self.prior.beliefs.items():
            outcome = alternative.get_outcome(state)
            if outcome and outcome in utility:
                eu += prob * utility[outcome]
        return eu
    
    def optimal_decision(
        self,
        alternatives: Set[Alternative],
        utility: Dict[Outcome, float]
    ) -> Optional[Alternative]:
        """
        Choose alternative maximizing expected utility
        """
        if not alternatives:
            return None
        
        return max(alternatives, key=lambda a: self.expected_utility(a, utility))


@dataclass
class ValueOfInformation:
    """
    Value of information (VOI)
    
    How much worth paying for information
    """
    
    voi_id: str
    
    def __post_init__(self):
        if not self.voi_id:
            self.voi_id = f"VOI_{uuid.uuid4().hex[:8]}"
    
    def expected_value_with_information(
        self,
        alternatives: Set[Alternative],
        states: Set[State],
        payoffs: Dict[Tuple[Alternative, State], float],
        probabilities: Dict[State, float]
    ) -> float:
        """
        Expected value with perfect information
        
        EVWPI = Σ P(θ) max_a u(a,θ)
        """
        evwpi = 0.0
        for state in states:
            prob = probabilities.get(state, 0.0)
            best_payoff = max(
                payoffs.get((alt, state), 0.0)
                for alt in alternatives
            )
            evwpi += prob * best_payoff
        return evwpi
    
    def expected_value_without_information(
        self,
        alternatives: Set[Alternative],
        states: Set[State],
        payoffs: Dict[Tuple[Alternative, State], float],
        probabilities: Dict[State, float]
    ) -> float:
        """
        Expected value without information
        
        EVWOI = max_a Σ P(θ) u(a,θ)
        """
        best_ev = float('-inf')
        
        for alt in alternatives:
            ev = sum(
                probabilities.get(state, 0.0) * payoffs.get((alt, state), 0.0)
                for state in states
            )
            best_ev = max(best_ev, ev)
        
        return best_ev
    
    def value_of_perfect_information(
        self,
        alternatives: Set[Alternative],
        states: Set[State],
        payoffs: Dict[Tuple[Alternative, State], float],
        probabilities: Dict[State, float]
    ) -> float:
        """
        Value of perfect information
        
        EVPI = EVWPI - EVWOI
        """
        evwpi = self.expected_value_with_information(
            alternatives, states, payoffs, probabilities
        )
        evwoi = self.expected_value_without_information(
            alternatives, states, payoffs, probabilities
        )
        return evwpi - evwoi


@dataclass
class InformationAcquisition:
    """
    Information acquisition
    
    Deciding whether to gather information
    """
    
    ia_id: str
    
    def __post_init__(self):
        if not self.ia_id:
            self.ia_id = f"info_acq_{uuid.uuid4().hex[:8]}"
    
    def should_acquire(self, voi: float, cost: float) -> bool:
        """
        Acquire information if VOI > cost
        """
        return voi > cost
    
    def optimal_search(self) -> str:
        """
        Optimal sequential search
        
        Continue searching while marginal VOI > marginal cost
        """
        return "Search until ΔVOI ≤ Δcost"


__all__ = [
    'BayesianDecision',
    'PriorBelief',
    'PosteriorBelief',
    'ValueOfInformation',
    'BayesianUpdating',
    'InformationAcquisition',
]

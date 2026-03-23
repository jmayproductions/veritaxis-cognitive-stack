"""
Conjugate Priors
================

Conjugate prior-likelihood pairs for analytical posteriors.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class ConjugatePrior:
    """
    Conjugate prior family
    
    Prior in same family as posterior
    """
    
    conjugate_id: str
    
    # Prior family name
    family: str = ""
    
    # Compatible likelihood
    likelihood_family: str = ""
    
    def __post_init__(self):
        if not self.conjugate_id:
            self.conjugate_id = f"conjugate_{uuid.uuid4().hex[:8]}"
    
    def is_conjugate(self) -> bool:
        """
        If p(θ) in family F and p(x|θ) is compatible,
        then p(θ|x) also in F
        """
        return True
    
    def posterior_parameters(self, prior_params: Dict, data: List) -> Dict:
        """
        Update hyperparameters analytically
        """
        return {}
    
    def analytical_form(self) -> str:
        """
        Closed-form posterior
        """
        return "Analytical posterior available"


@dataclass
class BetaBinomialConjugate:
    """
    Beta-Binomial conjugacy
    
    Prior: θ ~ Beta(α, β)
    Likelihood: x ~ Binomial(n, θ)
    Posterior: θ|x ~ Beta(α + x, β + n - x)
    """
    
    bb_id: str
    
    # Prior parameters
    alpha_prior: float = 1.0
    beta_prior: float = 1.0
    
    def __post_init__(self):
        if not self.bb_id:
            self.bb_id = f"beta_binom_{uuid.uuid4().hex[:8]}"
    
    def prior(self) -> str:
        """
        θ ~ Beta(α, β)
        """
        return f"Beta({self.alpha_prior}, {self.beta_prior})"
    
    def update(self, successes: int, trials: int) -> Tuple[float, float]:
        """
        Posterior: Beta(α + x, β + n - x)
        """
        alpha_post = self.alpha_prior + successes
        beta_post = self.beta_prior + (trials - successes)
        return (alpha_post, beta_post)
    
    def posterior_mean(self, successes: int, trials: int) -> float:
        """
        E[θ|x] = (α + x) / (α + β + n)
        """
        alpha_post, beta_post = self.update(successes, trials)
        return alpha_post / (alpha_post + beta_post)
    
    def uniform_prior(self) -> str:
        """
        Beta(1,1) = Uniform(0,1)
        """
        return "Beta(1,1) is uniform prior"


@dataclass
class GammaPoisson:
    """
    Gamma-Poisson conjugacy
    
    Prior: λ ~ Gamma(α, β)
    Likelihood: x ~ Poisson(λ)
    Posterior: λ|x ~ Gamma(α + Σxᵢ, β + n)
    """
    
    gp_id: str
    
    # Prior shape and rate
    alpha: float = 1.0
    beta: float = 1.0
    
    def __post_init__(self):
        if not self.gp_id:
            self.gp_id = f"gamma_poisson_{uuid.uuid4().hex[:8]}"
    
    def prior(self) -> str:
        """
        λ ~ Gamma(α, β)
        """
        return f"Gamma({self.alpha}, {self.beta})"
    
    def update(self, data: List[int]) -> Tuple[float, float]:
        """
        Posterior: Gamma(α + Σx, β + n)
        """
        n = len(data)
        sum_x = sum(data)
        alpha_post = self.alpha + sum_x
        beta_post = self.beta + n
        return (alpha_post, beta_post)
    
    def posterior_mean(self, data: List[int]) -> float:
        """
        E[λ|x] = (α + Σx) / (β + n)
        """
        alpha_post, beta_post = self.update(data)
        return alpha_post / beta_post


@dataclass
class NormalNormalConjugate:
    """
    Normal-Normal conjugacy (known variance)
    
    Prior: μ ~ N(μ₀, σ₀²)
    Likelihood: x ~ N(μ, σ²) with known σ²
    Posterior: μ|x ~ N(μₙ, σₙ²)
    """
    
    nn_id: str
    
    # Prior mean and variance
    mu_0: float = 0.0
    sigma_0_sq: float = 1.0
    
    # Known data variance
    sigma_sq: float = 1.0
    
    def __post_init__(self):
        if not self.nn_id:
            self.nn_id = f"normal_normal_{uuid.uuid4().hex[:8]}"
    
    def update(self, data: List[float]) -> Tuple[float, float]:
        """
        Posterior: N(μₙ, σₙ²)
        
        Precision: τ = 1/σ²
        τₙ = τ₀ + nτ
        μₙ = (τ₀μ₀ + nτx̄) / τₙ
        """
        n = len(data)
        x_bar = sum(data) / n if n > 0 else 0
        
        tau_0 = 1.0 / self.sigma_0_sq
        tau = 1.0 / self.sigma_sq
        tau_n = tau_0 + n * tau
        
        mu_n = (tau_0 * self.mu_0 + n * tau * x_bar) / tau_n
        sigma_n_sq = 1.0 / tau_n
        
        return (mu_n, sigma_n_sq)
    
    def posterior_mean(self, data: List[float]) -> float:
        """
        Weighted average of prior mean and sample mean
        """
        mu_n, _ = self.update(data)
        return mu_n


@dataclass
class DirichletMultinomial:
    """
    Dirichlet-Multinomial conjugacy
    
    Prior: θ ~ Dirichlet(α₁,...,αₖ)
    Likelihood: x ~ Multinomial(n, θ)
    Posterior: θ|x ~ Dirichlet(α₁+n₁,...,αₖ+nₖ)
    """
    
    dm_id: str
    
    # Prior concentration parameters
    alpha: List[float] = field(default_factory=lambda: [1.0])
    
    def __post_init__(self):
        if not self.dm_id:
            self.dm_id = f"dirichlet_multi_{uuid.uuid4().hex[:8]}"
    
    def update(self, counts: List[int]) -> List[float]:
        """
        Posterior: Dirichlet(α + n)
        """
        return [a + n for a, n in zip(self.alpha, counts)]
    
    def posterior_mean(self, counts: List[int]) -> List[float]:
        """
        E[θᵢ|x] = (αᵢ + nᵢ) / (Σαⱼ + Σnⱼ)
        """
        alpha_post = self.update(counts)
        total = sum(alpha_post)
        return [a / total for a in alpha_post]


@dataclass
class InverseGammaNormal:
    """
    Inverse-Gamma-Normal conjugacy (unknown variance)
    
    Prior: σ² ~ InvGamma(α, β)
    Posterior: σ²|x ~ InvGamma(α + n/2, β + SS/2)
    """
    
    ign_id: str
    
    # Prior shape and scale
    alpha: float = 1.0
    beta: float = 1.0
    
    def __post_init__(self):
        if not self.ign_id:
            self.ign_id = f"inv_gamma_normal_{uuid.uuid4().hex[:8]}"
    
    def update(self, data: List[float], mean: float) -> Tuple[float, float]:
        """
        Posterior: InvGamma(α + n/2, β + SS/2)
        
        SS = Σ(xᵢ - μ)²
        """
        n = len(data)
        ss = sum((x - mean) ** 2 for x in data)
        
        alpha_post = self.alpha + n / 2.0
        beta_post = self.beta + ss / 2.0
        
        return (alpha_post, beta_post)


@dataclass
class ConjugacyTable:
    """
    Table of conjugate prior-likelihood pairs
    """
    
    table_id: str
    
    # Mapping likelihood -> conjugate prior
    pairs: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.table_id:
            self.table_id = f"conjugacy_table_{uuid.uuid4().hex[:8]}"
        
        # Initialize common pairs
        self.pairs = {
            'Binomial': 'Beta',
            'Poisson': 'Gamma',
            'Normal (known variance)': 'Normal',
            'Normal (known mean)': 'Inverse-Gamma',
            'Multinomial': 'Dirichlet',
            'Exponential': 'Gamma',
            'Geometric': 'Beta',
            'Negative Binomial': 'Beta',
        }
    
    def lookup(self, likelihood: str) -> Optional[str]:
        """Find conjugate prior for likelihood"""
        return self.pairs.get(likelihood)
    
    def is_conjugate_pair(self, prior: str, likelihood: str) -> bool:
        """Check if prior-likelihood form conjugate pair"""
        return self.pairs.get(likelihood) == prior


__all__ = [
    'ConjugatePrior',
    'BetaBinomialConjugate',
    'GammaPoisson',
    'NormalNormalConjugate',
    'DirichletMultinomial',
    'InverseGammaNormal',
    'ConjugacyTable',
]

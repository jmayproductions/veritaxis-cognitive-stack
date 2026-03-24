"""
Bayesian Model Selection
=========================

Model comparison and selection using Bayesian methods.
"""

from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
import uuid
import math


@dataclass
class BayesianModelSelection:
    """
    Model selection framework
    
    Compare models M₁, M₂, ... using posterior probabilities
    """
    
    bms_id: str
    
    # Models under consideration
    models: List[str] = field(default_factory=list)
    
    # Model evidences
    evidences: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.bms_id:
            self.bms_id = f"bms_{uuid.uuid4().hex[:8]}"
    
    def posterior_model_probability(self, model: str) -> float:
        """
        P(M|x) ∝ P(x|M)P(M)
        
        Posterior probability of model
        """
        return 0.0
    
    def model_averaging(self) -> str:
        """
        Prediction: ∑ₘ P(x_new|x,M)P(M|x)
        
        Average over models weighted by posterior
        """
        return "Bayesian model averaging (BMA)"
    
    def occams_razor(self) -> str:
        """
        Evidence automatically penalizes complexity
        """
        return "Bayesian Occam's razor built into evidence"


@dataclass
class BayesFactor:
    """
    Bayes factor for model comparison
    
    BF₁₂ = P(x|M₁) / P(x|M₂)
    """
    
    bf_id: str
    
    # Evidence for model 1
    evidence_1: float = 1.0
    
    # Evidence for model 2
    evidence_2: float = 1.0
    
    def __post_init__(self):
        if not self.bf_id:
            self.bf_id = f"bayes_factor_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> float:
        """
        BF₁₂ = p(x|M₁) / p(x|M₂)
        """
        if self.evidence_2 == 0:
            return float('inf')
        return self.evidence_1 / self.evidence_2
    
    def log_bayes_factor(self) -> float:
        """
        log BF₁₂ = log p(x|M₁) - log p(x|M₂)
        """
        return math.log(self.evidence_1) - math.log(self.evidence_2)
    
    def interpretation(self) -> Dict[str, str]:
        """
        Kass-Raftery scale for BF interpretation
        """
        return {
            "< 1": "Evidence for M₂",
            "1-3": "Barely worth mentioning",
            "3-20": "Positive evidence for M₁",
            "20-150": "Strong evidence for M₁",
            "> 150": "Very strong evidence for M₁",
        }
    
    def posterior_odds(self, prior_odds: float) -> float:
        """
        Posterior odds = BF × Prior odds
        
        O(M₁|x) = BF₁₂ × O(M₁)
        """
        return self.compute() * prior_odds


@dataclass
class ModelEvidence:
    """
    Model evidence (marginal likelihood)
    
    p(x|M) = ∫ p(x|θ,M)p(θ|M)dθ
    """
    
    me_id: str
    
    def __post_init__(self):
        if not self.me_id:
            self.me_id = f"model_evidence_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Integral of likelihood times prior
        """
        return "p(x|M) = ∫ p(x|θ,M)p(θ|M)dθ"
    
    def laplace_approximation(self) -> str:
        """
        log p(x) ≈ log p(x|θ̂) + log p(θ̂) + d/2 log(2π) - 1/2 log|H|
        
        Gaussian approximation around MAP θ̂
        """
        return "Laplace approximation to evidence"
    
    def importance_sampling(self) -> str:
        """
        p(x) ≈ (1/S)Σ p(x|θₛ)p(θₛ)/q(θₛ)
        
        where θₛ ~ q
        """
        return "Monte Carlo estimate of evidence"
    
    def thermodynamic_integration(self) -> str:
        """
        log p(x) = ∫₀¹ E_{p_β}[log p(x|θ)]dβ
        
        Path sampling from prior to posterior
        """
        return "Path sampling for evidence estimation"


@dataclass
class DevianeeInformationCriterion:
    """
    Deviance Information Criterion (DIC)
    
    DIC = D̄ + pD
    
    Bayesian alternative to AIC
    """
    
    dic_id: str
    
    def __post_init__(self):
        if not self.dic_id:
            self.dic_id = f"dic_{uuid.uuid4().hex[:8]}"
    
    def deviance(self, likelihood: float) -> float:
        """
        D(θ) = -2 log p(x|θ)
        """
        return -2 * math.log(likelihood) if likelihood > 0 else float('inf')
    
    def effective_parameters(self) -> str:
        """
        pD = D̄ - D(θ̄)
        
        Complexity penalty
        """
        return "Effective number of parameters"
    
    def compute(self, d_bar: float, p_d: float) -> float:
        """
        DIC = D̄ + pD
        
        Lower is better
        """
        return d_bar + p_d


@dataclass
class WatanabeAIC:
    """
    Watanabe-Akaike Information Criterion (WAIC)
    
    Fully Bayesian information criterion
    """
    
    waic_id: str
    
    def __post_init__(self):
        if not self.waic_id:
            self.waic_id = f"waic_{uuid.uuid4().hex[:8]}"
    
    def pointwise_predictive_density(self) -> str:
        """
        lppd = Σᵢ log E_post[p(xᵢ|θ)]
        """
        return "Log pointwise predictive density"
    
    def penalty(self) -> str:
        """
        pWAIC = Σᵢ Var_post[log p(xᵢ|θ)]
        
        Effective number of parameters
        """
        return "Variance-based complexity penalty"
    
    def compute(self, lppd: float, p_waic: float) -> float:
        """
        WAIC = -2(lppd - pWAIC)
        
        Lower is better
        """
        return -2 * (lppd - p_waic)


@dataclass
class PosteriorPredictiveCheck:
    """
    Posterior predictive checks (PPC)
    
    Model validation via simulation
    """
    
    ppc_id: str
    
    def __post_init__(self):
        if not self.ppc_id:
            self.ppc_id = f"ppc_{uuid.uuid4().hex[:8]}"
    
    def simulate(self) -> str:
        """
        Generate x_rep ~ p(x_rep|x)
        
        Replicate data from posterior predictive
        """
        return "Simulate replicated datasets"
    
    def test_statistic(self) -> str:
        """
        Compare T(x_rep) to T(x)
        
        Check if model captures features
        """
        return "Posterior predictive p-value"
    
    def graphical_checks(self) -> List[str]:
        """
        Visual model checks
        """
        return [
            "Overlay x_rep on observed x",
            "QQ plots",
            "Residual plots",
            "Density comparisons",
        ]


__all__ = [
    'BayesianModelSelection',
    'BayesFactor',
    'ModelEvidence',
    'DevianeeInformationCriterion',
    'WatanabeAIC',
    'PosteriorPredictiveCheck',
]

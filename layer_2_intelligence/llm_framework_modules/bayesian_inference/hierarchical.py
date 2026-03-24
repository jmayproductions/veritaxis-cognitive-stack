"""
Hierarchical Bayesian Models
=============================

Multi-level models and hierarchical priors.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class HierarchicalModel:
    """
    Hierarchical Bayesian model
    
    Parameters have distributions with hyperparameters
    """
    
    hierarchical_id: str
    
    # Number of levels
    levels: int = 2
    
    # Groups
    groups: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.hierarchical_id:
            self.hierarchical_id = f"hierarchical_{uuid.uuid4().hex[:8]}"
    
    def structure(self) -> str:
        """
        Level 1: xᵢⱼ ~ p(x|θⱼ)
        Level 2: θⱼ ~ p(θ|φ)
        Level 3: φ ~ p(φ)
        """
        return "Multi-level structure with hyperpriors"
    
    def partial_pooling(self) -> str:
        """
        Compromise between complete pooling and no pooling
        """
        return "Shrinkage toward group mean"
    
    def benefits(self) -> List[str]:
        """
        Why use hierarchical models
        """
        return [
            "Borrow strength across groups",
            "Handle unbalanced data",
            "Natural regularization",
            "Estimate group and population parameters",
        ]


@dataclass
class Hyperparameter:
    """
    Hyperparameter φ
    
    Parameter of prior distribution
    """
    
    hyper_id: str
    
    # Name
    name: str = ""
    
    # Value
    value: float = 0.0
    
    def __post_init__(self):
        if not self.hyper_id:
            self.hyper_id = f"hyperparameter_{uuid.uuid4().hex[:8]}"
    
    def learned_from_data(self) -> bool:
        """
        Hyperparameters can be learned (empirical Bayes)
        or fixed (full Bayes)
        """
        return True
    
    def hierarchy(self) -> str:
        """
        Can have hyperpriors on hyperparameters
        """
        return "Hyperparameters can themselves have priors"


@dataclass
class Hyperprior:
    """
    Hyperprior p(φ)
    
    Prior on hyperparameters
    """
    
    hyperprior_id: str
    
    # Distribution type
    distribution: str = ""
    
    def __post_init__(self):
        if not self.hyperprior_id:
            self.hyperprior_id = f"hyperprior_{uuid.uuid4().hex[:8]}"
    
    def vague_hyperprior(self) -> str:
        """
        Weakly informative to let data speak
        """
        return "Use vague hyperpriors for flexibility"
    
    def full_bayes(self) -> str:
        """
        Place priors on all levels
        """
        return "Fully Bayesian hierarchical model"


@dataclass
class PartialPooling:
    """
    Partial pooling in hierarchical models
    
    θⱼ shrunk toward overall mean μ
    """
    
    pp_id: str
    
    def __post_init__(self):
        if not self.pp_id:
            self.pp_id = f"partial_pool_{uuid.uuid4().hex[:8]}"
    
    def complete_pooling(self) -> str:
        """
        θ₁ = θ₂ = ... = θⱼ = θ
        
        Ignore group structure
        """
        return "All groups share same parameter"
    
    def no_pooling(self) -> str:
        """
        θⱼ independent
        
        Separate analysis per group
        """
        return "Each group has independent parameter"
    
    def partial_pooling_advantage(self) -> str:
        """
        θⱼ ~ N(μ, τ²)
        
        Shrinkage provides regularization
        """
        return "Compromise: groups similar but not identical"


@dataclass
class ShrinkageEstimator:
    """
    Shrinkage toward group mean
    
    θ̂ⱼ = wⱼȳⱼ + (1-wⱼ)ȳ
    """
    
    shrink_id: str
    
    # Shrinkage weight
    weight: float = 0.5
    
    def __post_init__(self):
        if not self.shrink_id:
            self.shrink_id = f"shrinkage_{uuid.uuid4().hex[:8]}"
    
    def james_stein(self) -> str:
        """
        James-Stein estimator
        
        Dominates MLE in squared error
        """
        return "Shrinkage improves estimation"
    
    def bayesian_interpretation(self) -> str:
        """
        Posterior mean is shrunken estimate
        """
        return "Hierarchical Bayes produces shrinkage"
    
    def weight_depends_on(self) -> List[str]:
        """
        Factors affecting shrinkage
        """
        return [
            "Group sample size",
            "Within-group variance",
            "Between-group variance",
        ]


@dataclass
class EmpiricalBayes:
    """
    Empirical Bayes
    
    Estimate hyperparameters from data
    """
    
    eb_id: str
    
    def __post_init__(self):
        if not self.eb_id:
            self.eb_id = f"empirical_bayes_{uuid.uuid4().hex[:8]}"
    
    def two_stage(self) -> str:
        """
        1. Estimate φ̂ from data
        2. Use φ̂ in Bayesian analysis
        """
        return "Plug-in empirical Bayes"
    
    def marginal_likelihood(self) -> str:
        """
        φ̂ = argmax_φ p(x|φ) = argmax_φ ∫p(x|θ)p(θ|φ)dθ
        """
        return "Type II maximum likelihood"
    
    def vs_full_bayes(self) -> str:
        """
        EB: faster, ignores hyperparameter uncertainty
        FB: slower, accounts for all uncertainty
        """
        return "EB point estimate vs FB distribution"
    
    def examples(self) -> List[str]:
        """
        Common applications
        """
        return [
            "Baseball batting averages (Efron-Morris)",
            "Small area estimation",
            "Meta-analysis",
        ]


__all__ = [
    'HierarchicalModel',
    'Hyperparameter',
    'Hyperprior',
    'PartialPooling',
    'ShrinkageEstimator',
    'EmpiricalBayes',
]

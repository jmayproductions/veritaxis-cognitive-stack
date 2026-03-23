"""
Bayesian Inference Adapter
===========================

Adapter for Bayesian inference functionality from llm_logic/integrations.

This adapter provides lazy loading of Bayesian inference capabilities including:
- Hypothesis testing with probability ranking
- Sequential belief updating
- Credible interval estimation
- Conjugate prior updates
- Uncertainty quantification

Usage:
    from S_TIER_LLM_CORE.adapters import BayesianAdapter
    
    adapter = BayesianAdapter()
    if adapter.is_available():
        result = adapter.infer(hypotheses, evidence, priors)
"""

from typing import Dict, List, Any, Optional
import logging

from .base import BaseAdapter, DependencyNotFoundError, InitializationError

logger = logging.getLogger(__name__)


class BayesianAdapter(BaseAdapter):
    """
    Adapter for Bayesian inference from integrations.
    
    Provides Bayesian uncertainty quantification and hypothesis testing.
    """
    
    def _get_module_name(self) -> str:
        """Return module name for error messages"""
        return "integrations.bayesian_confidence_adapter"
    
    def _load_implementation(self):
        """
        Load Bayesian inference implementation.
        
        Returns:
            BayesianConfidenceAdapter instance
        
        Raises:
            DependencyNotFoundError: If integrations not available
            InitializationError: If instantiation fails
        """
        try:
            from integrations.bayesian_confidence_adapter import BayesianConfidenceAdapter
        except ImportError as e:
            raise DependencyNotFoundError(
                message=str(e),
                module_name=self._get_module_name(),
                install_cmd="Ensure integrations module is available",
            )
        
        try:
            return BayesianConfidenceAdapter(**self.get_config())
        except Exception as e:
            raise InitializationError(
                message=f"Failed to initialize BayesianConfidenceAdapter",
                original_error=e,
            )
    
    # ═══════════════════════════════════════════════════════════════════════
    # Bayesian Inference Methods
    # ═══════════════════════════════════════════════════════════════════════
    
    def infer(
        self,
        hypotheses: List[str],
        evidence: List[str],
        priors: Optional[Dict[str, float]] = None,
        likelihoods: Optional[Dict[str, Dict[str, float]]] = None,
        evidence_strengths: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Perform Bayesian inference over hypotheses given evidence.
        
        Args:
            hypotheses: List of hypothesis names to test
            evidence: List of evidence items
            priors: Optional prior probabilities for hypotheses
            likelihoods: Optional likelihood P(E|H) for each evidence-hypothesis pair
            evidence_strengths: Optional strength categorization for evidence
        
        Returns:
            BayesianInferenceResult as dict
        
        Raises:
            DependencyNotFoundError: If integrations not available
        """
        impl = self._get_implementation()
        
        result = impl.infer(
            hypotheses=hypotheses,
            evidence=evidence,
            priors=priors,
            likelihoods=likelihoods,
            evidence_strengths=evidence_strengths,
        )
        
        # Convert result to dict for cross-compatibility
        return result.to_dict() if hasattr(result, 'to_dict') else result
    
    def update_belief(
        self,
        prior: float,
        likelihood_ratio: float,
    ) -> float:
        """
        Perform single Bayesian belief update.
        
        Args:
            prior: Prior probability
            likelihood_ratio: P(E|H) / P(E|~H)
        
        Returns:
            Updated posterior probability
        
        Raises:
            DependencyNotFoundError: If integrations not available
        """
        impl = self._get_implementation()
        return impl.update_belief(prior=prior, likelihood_ratio=likelihood_ratio)
    
    def credible_interval(
        self,
        posterior_samples: List[float],
        alpha: float = 0.95,
        interval_type: str = "equal-tailed",
    ) -> Dict[str, Any]:
        """
        Calculate Bayesian credible interval.
        
        Args:
            posterior_samples: Samples from posterior distribution
            alpha: Credibility level (default 95%)
            interval_type: "equal-tailed", "hpd", or "one-sided"
        
        Returns:
            CredibleInterval as dict
        
        Raises:
            DependencyNotFoundError: If integrations not available
        """
        impl = self._get_implementation()
        
        result = impl.credible_interval(
            posterior_samples=posterior_samples,
            alpha=alpha,
            interval_type=interval_type,
        )
        
        # Convert to dict
        if hasattr(result, '__dict__'):
            return vars(result)
        return result
    
    def conjugate_update(
        self,
        prior_type: str,
        prior_params: Dict[str, float],
        data: List[Any],
    ) -> Dict[str, float]:
        """
        Perform conjugate prior update (analytical Bayesian update).
        
        Args:
            prior_type: "beta-binomial", "gamma-poisson", or "normal-normal"
            prior_params: Prior parameters (e.g., {"alpha": 2, "beta": 2} for Beta)
            data: Observed data
        
        Returns:
            Updated posterior parameters
        
        Raises:
            DependencyNotFoundError: If integrations not available
        """
        impl = self._get_implementation()
        
        return impl.conjugate_update(
            prior_type=prior_type,
            prior_params=prior_params,
            data=data,
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics from Bayesian adapter.
        
        Returns:
            Dictionary of statistics
        """
        impl = self._get_implementation()
        
        if hasattr(impl, 'stats'):
            stats = impl.stats
            if hasattr(stats, '__dict__'):
                return vars(stats)
            return stats
        return {}

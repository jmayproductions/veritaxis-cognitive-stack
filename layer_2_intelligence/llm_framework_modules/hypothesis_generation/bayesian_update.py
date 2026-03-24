"""
Bayesian Update
===============

Bayesian belief updating and inference.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
import math


@dataclass
class PriorDistribution:
    """Prior probability distribution"""
    distribution_type: str  # 'discrete', 'continuous', 'beta', 'normal'
    
    # For discrete distributions
    probabilities: Optional[Dict[Any, float]] = None
    
    # For continuous distributions
    mean: Optional[float] = None
    variance: Optional[float] = None
    
    # For Beta distribution (common for probabilities)
    alpha: Optional[float] = None
    beta: Optional[float] = None
    
    def __post_init__(self):
        # Validate discrete probabilities sum to 1
        if self.probabilities:
            total = sum(self.probabilities.values())
            if not math.isclose(total, 1.0, rel_tol=1e-5):
                # Normalize
                self.probabilities = {
                    k: v/total for k, v in self.probabilities.items()
                }


@dataclass
class PosteriorDistribution:
    """Posterior probability distribution after evidence"""
    distribution_type: str
    
    # Updated probabilities
    probabilities: Optional[Dict[Any, float]] = None
    
    # Updated parameters
    mean: Optional[float] = None
    variance: Optional[float] = None
    alpha: Optional[float] = None
    beta: Optional[float] = None
    
    # Evidence that led to this posterior
    evidence_ids: List[str] = field(default_factory=list)


@dataclass
class BeliefState:
    """Current belief state for a hypothesis"""
    hypothesis_id: str
    
    # Probability
    probability: float
    confidence_interval: Tuple[float, float] = (0.0, 1.0)
    
    # Distribution
    distribution: Optional[PosteriorDistribution] = None
    
    # Update history
    updates: List[Dict[str, Any]] = field(default_factory=list)
    
    # Metadata
    last_updated: Optional[str] = None  # Would use datetime
    num_updates: int = 0


@dataclass
class EvidenceUpdate:
    """Evidence for Bayesian update"""
    evidence_id: str
    
    # Likelihood: P(evidence | hypothesis)
    likelihood_if_true: float
    likelihood_if_false: float
    
    # Evidence description
    description: str
    strength: float = 1.0  # Weight of this evidence
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConfidenceInterval:
    """Confidence/credible interval"""
    lower_bound: float
    upper_bound: float
    confidence_level: float  # e.g., 0.95 for 95% interval
    
    def contains(self, value: float) -> bool:
        """Check if value is in interval"""
        return self.lower_bound <= value <= self.upper_bound
    
    def width(self) -> float:
        """Width of interval"""
        return self.upper_bound - self.lower_bound


class BayesianNetwork:
    """
    Simple Bayesian network for modeling dependencies
    """
    
    def __init__(self):
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: List[Tuple[str, str]] = []  # (parent, child)
    
    def add_node(
        self,
        node_id: str,
        prior_probability: float,
        conditional_probabilities: Optional[Dict[str, float]] = None
    ):
        """Add node to network"""
        self.nodes[node_id] = {
            'prior': prior_probability,
            'conditional': conditional_probabilities or {},
            'parents': [],
            'children': []
        }
    
    def add_edge(self, parent_id: str, child_id: str):
        """Add dependency edge"""
        if parent_id not in self.nodes or child_id not in self.nodes:
            raise ValueError("Both nodes must exist")
        
        self.edges.append((parent_id, child_id))
        self.nodes[parent_id]['children'].append(child_id)
        self.nodes[child_id]['parents'].append(parent_id)
    
    def get_probability(
        self,
        node_id: str,
        evidence: Optional[Dict[str, bool]] = None
    ) -> float:
        """
        Get probability of node given evidence
        
        Simplified inference (exact inference for small networks)
        """
        if node_id not in self.nodes:
            return 0.0
        
        node = self.nodes[node_id]
        
        # No evidence: return prior
        if not evidence:
            return node['prior']
        
        # Simple case: use conditional probabilities if available
        if evidence and node['conditional']:
            # Create key from evidence
            evidence_key = tuple(sorted(evidence.items()))
            if evidence_key in node['conditional']:
                return node['conditional'][evidence_key]
        
        # Default: return prior (simplified)
        return node['prior']


class BayesianUpdater:
    """
    Bayesian Update Engine
    
    Updates beliefs using Bayes' theorem
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Belief states
        self.beliefs: Dict[str, BeliefState] = {}
        
        # Bayesian networks
        self.networks: Dict[str, BayesianNetwork] = {}
    
    def initialize_belief(
        self,
        hypothesis_id: str,
        prior_probability: float,
        prior_distribution: Optional[PriorDistribution] = None
    ) -> BeliefState:
        """Initialize belief state for hypothesis"""
        belief = BeliefState(
            hypothesis_id=hypothesis_id,
            probability=prior_probability,
            num_updates=0
        )
        
        if prior_distribution:
            # Convert prior to posterior format
            belief.distribution = PosteriorDistribution(
                distribution_type=prior_distribution.distribution_type,
                probabilities=prior_distribution.probabilities,
                mean=prior_distribution.mean,
                variance=prior_distribution.variance,
                alpha=prior_distribution.alpha,
                beta=prior_distribution.beta
            )
        
        self.beliefs[hypothesis_id] = belief
        return belief
    
    def update_belief(
        self,
        hypothesis_id: str,
        evidence: EvidenceUpdate
    ) -> BeliefState:
        """
        Update belief using Bayes' theorem
        
        P(H|E) = P(E|H) * P(H) / P(E)
        
        Where:
        - P(H|E) is posterior (updated belief)
        - P(E|H) is likelihood (from evidence)
        - P(H) is prior (current belief)
        - P(E) is marginal probability of evidence
        """
        if hypothesis_id not in self.beliefs:
            # Initialize with neutral prior
            self.initialize_belief(hypothesis_id, 0.5)
        
        belief = self.beliefs[hypothesis_id]
        
        # Current probability (prior)
        prior = belief.probability
        
        # Likelihoods from evidence
        p_evidence_if_true = evidence.likelihood_if_true
        p_evidence_if_false = evidence.likelihood_if_false
        
        # Calculate marginal probability: P(E) = P(E|H)*P(H) + P(E|~H)*P(~H)
        p_evidence = (p_evidence_if_true * prior) + (p_evidence_if_false * (1 - prior))
        
        # Bayes' theorem
        if p_evidence > 0:
            posterior = (p_evidence_if_true * prior) / p_evidence
        else:
            posterior = prior  # No update if evidence probability is 0
        
        # Weight by evidence strength
        weighted_posterior = (evidence.strength * posterior) + ((1 - evidence.strength) * prior)
        
        # Update belief
        belief.probability = weighted_posterior
        belief.num_updates += 1
        
        # Record update
        belief.updates.append({
            'evidence_id': evidence.evidence_id,
            'prior': prior,
            'posterior': weighted_posterior,
            'likelihood_ratio': p_evidence_if_true / p_evidence_if_false if p_evidence_if_false > 0 else float('inf')
        })
        
        return belief
    
    def update_with_multiple_evidence(
        self,
        hypothesis_id: str,
        evidence_list: List[EvidenceUpdate]
    ) -> BeliefState:
        """Update belief with multiple pieces of evidence"""
        for evidence in evidence_list:
            self.update_belief(hypothesis_id, evidence)
        
        return self.beliefs[hypothesis_id]
    
    def calculate_confidence_interval(
        self,
        hypothesis_id: str,
        confidence_level: float = 0.95
    ) -> ConfidenceInterval:
        """
        Calculate confidence interval for hypothesis probability
        
        Uses Beta distribution approximation
        """
        if hypothesis_id not in self.beliefs:
            return ConfidenceInterval(0.0, 1.0, confidence_level)
        
        belief = self.beliefs[hypothesis_id]
        
        # Simple approximation using probability and number of updates
        p = belief.probability
        n = belief.num_updates
        
        if n == 0:
            # No evidence: wide interval
            return ConfidenceInterval(0.0, 1.0, confidence_level)
        
        # Standard error approximation
        se = math.sqrt(p * (1 - p) / (n + 1))
        
        # Z-score for confidence level (e.g., 1.96 for 95%)
        z_score = 1.96 if confidence_level == 0.95 else 2.576
        
        # Confidence interval
        lower = max(0.0, p - z_score * se)
        upper = min(1.0, p + z_score * se)
        
        interval = ConfidenceInterval(
            lower_bound=lower,
            upper_bound=upper,
            confidence_level=confidence_level
        )
        
        belief.confidence_interval = (lower, upper)
        
        return interval
    
    def compare_hypotheses(
        self,
        hypothesis_ids: List[str]
    ) -> Dict[str, Any]:
        """
        Compare posterior probabilities of multiple hypotheses
        
        Returns ranking and Bayes factors
        """
        probabilities = []
        
        for hyp_id in hypothesis_ids:
            if hyp_id in self.beliefs:
                prob = self.beliefs[hyp_id].probability
                probabilities.append((hyp_id, prob))
        
        # Sort by probability (descending)
        probabilities.sort(key=lambda x: x[1], reverse=True)
        
        # Calculate Bayes factors (relative to most probable)
        bayes_factors = {}
        if probabilities:
            best_prob = probabilities[0][1]
            for hyp_id, prob in probabilities[1:]:
                if prob > 0:
                    # Bayes factor: P(H1) / P(H2)
                    bf = best_prob / prob
                    bayes_factors[hyp_id] = bf
        
        return {
            'ranking': probabilities,
            'most_probable': probabilities[0][0] if probabilities else None,
            'bayes_factors': bayes_factors
        }
    
    def create_network(self, network_id: str) -> BayesianNetwork:
        """Create Bayesian network"""
        network = BayesianNetwork()
        self.networks[network_id] = network
        return network
    
    def get_belief(self, hypothesis_id: str) -> Optional[BeliefState]:
        """Get current belief state"""
        return self.beliefs.get(hypothesis_id)
    
    def get_probability(self, hypothesis_id: str) -> float:
        """Get current probability for hypothesis"""
        belief = self.beliefs.get(hypothesis_id)
        return belief.probability if belief else 0.5
    
    def reset_belief(self, hypothesis_id: str, prior_probability: float = 0.5):
        """Reset belief to prior"""
        if hypothesis_id in self.beliefs:
            self.beliefs[hypothesis_id].probability = prior_probability
            self.beliefs[hypothesis_id].updates = []
            self.beliefs[hypothesis_id].num_updates = 0

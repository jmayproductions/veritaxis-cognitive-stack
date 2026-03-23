"""
Bayesian Inference for Forensic Science
========================================

Bayesian framework for updating probabilities based on evidence.

Bayes' Theorem:
    P(H|E) = P(E|H) × P(H) / P(E)

Where:
- P(H|E) = Posterior probability (probability of hypothesis after seeing evidence)
- P(E|H) = Likelihood (probability of evidence given hypothesis)
- P(H) = Prior probability (probability of hypothesis before evidence)
- P(E) = Marginal probability of evidence

In terms of odds:
    Posterior Odds = Likelihood Ratio × Prior Odds

This allows sequential updating as new evidence arrives.

Usage:
    from core.intelligence.forensics.statistics import BayesianInference

    bayes = BayesianInference()
    result = bayes.update_probability(
        prior_probability=0.10,
        likelihood_ratio=1000.0
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


@dataclass
class PriorPosterior:
    """Prior and posterior probabilities."""
    
    # Prior
    prior_probability: float  # P(H)
    prior_odds: float  # P(H) / P(¬H)
    
    # Evidence
    likelihood_ratio: float  # LR = P(E|H) / P(E|¬H)
    
    # Posterior
    posterior_probability: float  # P(H|E)
    posterior_odds: float  # P(H|E) / P(¬H|E)
    
    # Change
    probability_increase: float  # Posterior - Prior
    odds_multiplier: float  # Posterior Odds / Prior Odds (= LR)


@dataclass
class BayesianUpdate:
    """Record of Bayesian update."""
    update_id: str
    
    # Prior state
    prior_prob: float
    prior_odds: float
    
    # Evidence
    evidence_id: str
    evidence_description: str
    likelihood_ratio: float
    log10_lr: float
    
    # Posterior state
    posterior_prob: float
    posterior_odds: float
    
    # Context
    case_id: str = ""
    hypothesis: str = "Defendant is source"
    
    # Metadata
    analyst: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    notes: str = ""


class BayesianInference(BaseModule):
    """
    Bayesian inference for forensic evidence evaluation.
    
    The Bayesian framework provides a principled way to update
    beliefs based on evidence. It separates:
    
    1. Prior probability: What we believe before seeing evidence
    2. Likelihood: How likely the evidence is under each hypothesis
    3. Posterior probability: Updated belief after seeing evidence
    
    Key advantages:
    - Transparent about prior assumptions
    - Allows sequential updates as new evidence arrives
    - Combines multiple pieces of evidence naturally
    - Distinguishes evidence evaluation from decision threshold
    
    Important note: The prior probability P(H) is NOT the job
    of the forensic scientist - it should be determined by the
    fact-finder (judge/jury) based on all case circumstances.
    The scientist provides the likelihood ratio.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Update history
        self.updates: List[BayesianUpdate] = []
        
        # Statistics
        self.total_updates: int = 0

    def probability_to_odds(self, probability: float) -> float:
        """
        Convert probability to odds.
        
        Odds = P / (1 - P)
        
        Examples:
        - P = 0.5 → Odds = 1:1
        - P = 0.9 → Odds = 9:1
        - P = 0.01 → Odds = 1:99
        """
        if probability <= 0:
            return 0.0
        if probability >= 1:
            return float('inf')
        
        return probability / (1 - probability)

    def odds_to_probability(self, odds: float) -> float:
        """
        Convert odds to probability.
        
        P = Odds / (1 + Odds)
        
        Examples:
        - Odds = 1 → P = 0.5
        - Odds = 9 → P = 0.9
        - Odds = 0.01 → P = 0.01
        """
        if math.isinf(odds):
            return 1.0
        if odds <= 0:
            return 0.0
        
        return odds / (1 + odds)

    def update_probability(
        self,
        update_id: str,
        prior_probability: float,
        likelihood_ratio: float,
        evidence_id: str = "",
        evidence_description: str = "",
        hypothesis: str = "Defendant is source",
    ) -> BayesianUpdate:
        """
        Update probability using Bayes' theorem.
        
        Args:
            update_id: Identifier for this update
            prior_probability: P(H) before seeing evidence
            likelihood_ratio: LR = P(E|H) / P(E|¬H)
            evidence_id: Evidence identifier
            evidence_description: Description of evidence
            hypothesis: Description of hypothesis
        
        Returns:
            BayesianUpdate with prior, LR, and posterior
        """
        self.total_updates += 1
        
        # Validate inputs
        if not (0 <= prior_probability <= 1):
            raise ValueError("Prior probability must be between 0 and 1")
        if likelihood_ratio < 0:
            raise ValueError("Likelihood ratio must be non-negative")
        
        # Convert to odds
        prior_odds = self.probability_to_odds(prior_probability)
        
        # Apply Bayes' rule in odds form
        posterior_odds = likelihood_ratio * prior_odds
        
        # Convert back to probability
        posterior_probability = self.odds_to_probability(posterior_odds)
        
        # Calculate log10 LR
        log10_lr = math.log10(likelihood_ratio) if likelihood_ratio > 0 else float('-inf')
        
        update = BayesianUpdate(
            update_id=update_id,
            prior_prob=prior_probability,
            prior_odds=prior_odds,
            evidence_id=evidence_id,
            evidence_description=evidence_description,
            likelihood_ratio=likelihood_ratio,
            log10_lr=log10_lr,
            posterior_prob=posterior_probability,
            posterior_odds=posterior_odds,
            hypothesis=hypothesis,
        )
        
        self.updates.append(update)
        
        return update

    def sequential_update(
        self,
        initial_prior: float,
        likelihood_ratios: List[float],
        evidence_ids: Optional[List[str]] = None,
        hypothesis: str = "Defendant is source",
    ) -> List[BayesianUpdate]:
        """
        Perform sequential Bayesian updates.
        
        Each piece of evidence updates the probability, which
        becomes the prior for the next piece of evidence.
        
        Args:
            initial_prior: Initial P(H) before any evidence
            likelihood_ratios: List of LR values for each evidence
            evidence_ids: Optional identifiers for each evidence
            hypothesis: Hypothesis description
        
        Returns:
            List of BayesianUpdate objects showing evolution
        """
        if evidence_ids is None:
            evidence_ids = [f"evidence_{i}" for i in range(len(likelihood_ratios))]
        
        if len(evidence_ids) != len(likelihood_ratios):
            raise ValueError("Must have same number of evidence_ids and likelihood_ratios")
        
        updates = []
        current_prob = initial_prior
        
        for i, (lr, eid) in enumerate(zip(likelihood_ratios, evidence_ids)):
            update = self.update_probability(
                update_id=f"sequential_{i+1}",
                prior_probability=current_prob,
                likelihood_ratio=lr,
                evidence_id=eid,
                evidence_description=f"Evidence {i+1}",
                hypothesis=hypothesis,
            )
            
            updates.append(update)
            current_prob = update.posterior_prob
        
        return updates

    def calculate_bayes_factor(
        self,
        p_evidence_given_h1: float,
        p_evidence_given_h2: float,
    ) -> float:
        """
        Calculate Bayes factor (same as likelihood ratio).
        
        BF = P(E|H1) / P(E|H2)
        
        This is just another name for likelihood ratio.
        """
        if p_evidence_given_h2 == 0:
            return float('inf') if p_evidence_given_h1 > 0 else 1.0
        
        return p_evidence_given_h1 / p_evidence_given_h2

    def calculate_posterior_from_likelihoods(
        self,
        prior_probability: float,
        p_evidence_given_h: float,
        p_evidence_given_not_h: float,
    ) -> Tuple[float, float]:
        """
        Calculate posterior directly from prior and likelihoods.
        
        P(H|E) = P(E|H) × P(H) / P(E)
        
        Where P(E) = P(E|H)×P(H) + P(E|¬H)×P(¬H)
        
        Args:
            prior_probability: P(H)
            p_evidence_given_h: P(E|H)
            p_evidence_given_not_h: P(E|¬H)
        
        Returns:
            (posterior_probability, likelihood_ratio)
        """
        # Calculate marginal probability P(E)
        p_not_h = 1 - prior_probability
        p_evidence = (p_evidence_given_h * prior_probability + 
                     p_evidence_given_not_h * p_not_h)
        
        # Bayes' theorem
        if p_evidence == 0:
            posterior = 0.0
        else:
            posterior = (p_evidence_given_h * prior_probability) / p_evidence
        
        # Also calculate LR
        lr = self.calculate_bayes_factor(p_evidence_given_h, p_evidence_given_not_h)
        
        return (posterior, lr)

    def get_statistics(self) -> Dict[str, Any]:
        """Get inference statistics."""
        if not self.updates:
            return {
                "total_updates": 0,
                "average_prior": 0.0,
                "average_posterior": 0.0,
                "average_lr": 0.0,
            }
        
        avg_prior = sum(u.prior_prob for u in self.updates) / len(self.updates)
        avg_posterior = sum(u.posterior_prob for u in self.updates) / len(self.updates)
        
        # Average LR (excluding inf)
        finite_lrs = [u.likelihood_ratio for u in self.updates 
                     if not math.isinf(u.likelihood_ratio)]
        avg_lr = sum(finite_lrs) / len(finite_lrs) if finite_lrs else 0.0
        
        return {
            "total_updates": self.total_updates,
            "average_prior": avg_prior,
            "average_posterior": avg_posterior,
            "average_lr": avg_lr,
        }


# Example usage
if __name__ == "__main__":
    print("=== BAYESIAN INFERENCE DEMO ===\n")
    
    bayes = BayesianInference()
    
    # Scenario 1: Single evidence update
    print("=== SCENARIO 1: DNA Evidence Update ===")
    print("Prior: 10% probability defendant is source")
    print("Evidence: DNA match with LR = 10 billion")
    print()
    
    dna_update = bayes.update_probability(
        update_id="DNA_001",
        prior_probability=0.10,
        likelihood_ratio=10_000_000_000,
        evidence_id="DNA_PROFILE",
        evidence_description="13-loci STR match",
        hypothesis="Defendant left DNA at crime scene",
    )
    
    print(f"Prior probability: {dna_update.prior_prob:.4f} ({dna_update.prior_prob*100:.2f}%)")
    print(f"Prior odds: {dna_update.prior_odds:.4f} (about 1:{1/dna_update.prior_odds:.1f})")
    print(f"\nLikelihood ratio: {dna_update.likelihood_ratio:.2e}")
    print(f"log10(LR): {dna_update.log10_lr:.2f}")
    print(f"\nPosterior probability: {dna_update.posterior_prob:.8f} ({dna_update.posterior_prob*100:.6f}%)")
    print(f"Posterior odds: {dna_update.posterior_odds:.2e}")
    
    # Scenario 2: Sequential updates
    print("\n\n=== SCENARIO 2: Sequential Evidence ===")
    print("Starting prior: 5% probability")
    print("Evidence arrives sequentially:")
    print("  1. Witness identification (LR = 10)")
    print("  2. Fingerprint match (LR = 100,000)")
    print("  3. DNA match (LR = 1,000,000)")
    print()
    
    sequential = bayes.sequential_update(
        initial_prior=0.05,
        likelihood_ratios=[10, 100_000, 1_000_000],
        evidence_ids=["WITNESS", "FINGERPRINT", "DNA"],
        hypothesis="Defendant committed crime",
    )
    
    for i, update in enumerate(sequential, 1):
        print(f"After Evidence {i} ({update.evidence_id}):")
        print(f"  LR: {update.likelihood_ratio:.2e}, log10(LR): {update.log10_lr:.2f}")
        print(f"  Prior: {update.prior_prob*100:.4f}%")
        print(f"  Posterior: {update.posterior_prob*100:.6f}%")
        print()
    
    # Scenario 3: Odds conversion
    print("\n=== SCENARIO 3: Probability ↔ Odds Conversion ===")
    
    test_probs = [0.01, 0.10, 0.50, 0.90, 0.99]
    print("Probability → Odds:")
    for p in test_probs:
        odds = bayes.probability_to_odds(p)
        print(f"  P = {p:.2f} → Odds = {odds:.4f} (or {1/odds if odds > 1 else odds:.4f}:1)")
    
    print("\nOdds → Probability:")
    test_odds = [0.01, 0.1, 1.0, 9.0, 99.0]
    for odds in test_odds:
        prob = bayes.odds_to_probability(odds)
        print(f"  Odds = {odds:.2f} → P = {prob:.4f}")
    
    # Scenario 4: Full Bayes' theorem
    print("\n\n=== SCENARIO 4: Full Bayes' Theorem ===")
    print("Glass evidence scenario:")
    print("  Prior: 20% probability glass from defendant's car")
    print("  P(RI match | same source) = 0.90")
    print("  P(RI match | different source) = 0.005")
    print()
    
    posterior, lr = bayes.calculate_posterior_from_likelihoods(
        prior_probability=0.20,
        p_evidence_given_h=0.90,
        p_evidence_given_not_h=0.005,
    )
    
    print(f"Likelihood ratio: {lr:.2f}")
    print(f"log10(LR): {math.log10(lr):.2f}")
    print(f"\nPosterior probability: {posterior:.4f} ({posterior*100:.2f}%)")
    
    # Scenario 5: Weak prior, strong evidence
    print("\n\n=== SCENARIO 5: Very Low Prior, Very Strong Evidence ===")
    print("Rare event scenario:")
    print("  Prior: 0.01% probability (1 in 10,000)")
    print("  Evidence LR: 1,000,000 (very strong)")
    print()
    
    rare_update = bayes.update_probability(
        update_id="RARE_001",
        prior_probability=0.0001,
        likelihood_ratio=1_000_000,
        hypothesis="Defendant is source",
    )
    
    print(f"Prior: {rare_update.prior_prob:.6f} ({rare_update.prior_prob*100:.4f}%)")
    print(f"Prior odds: {rare_update.prior_odds:.6f} (1:{1/rare_update.prior_odds:.0f})")
    print(f"\nLR: {rare_update.likelihood_ratio:.2e}")
    print(f"\nPosterior: {rare_update.posterior_prob:.6f} ({rare_update.posterior_prob*100:.4f}%)")
    print(f"Posterior odds: {rare_update.posterior_odds:.2f} ({rare_update.posterior_odds:.2f}:1)")
    print(f"\nNote: Even with LR=1M, posterior is only {rare_update.posterior_prob*100:.2f}%")
    print("      because prior was so low (base rate effect)")
    
    # Scenario 6: Exculpatory evidence
    print("\n\n=== SCENARIO 6: Exculpatory Evidence ===")
    print("Prior: 80% probability defendant is guilty")
    print("Evidence: Alibi confirmed by video (LR = 0.05)")
    print()
    
    exculpatory = bayes.update_probability(
        update_id="ALIBI_001",
        prior_probability=0.80,
        likelihood_ratio=0.05,
        evidence_description="Video alibi evidence",
        hypothesis="Defendant is guilty",
    )
    
    print(f"Prior: {exculpatory.prior_prob*100:.2f}%")
    print(f"LR: {exculpatory.likelihood_ratio:.4f} (< 1, supports innocence)")
    print(f"Posterior: {exculpatory.posterior_prob*100:.2f}%")
    print(f"\nProbability decreased from {exculpatory.prior_prob*100:.0f}% to {exculpatory.posterior_prob*100:.0f}%")
    
    # Statistics
    print("\n\n=== INFERENCE STATISTICS ===")
    stats = bayes.get_statistics()
    print(f"Total updates: {stats['total_updates']}")
    print(f"Average prior: {stats['average_prior']*100:.2f}%")
    print(f"Average posterior: {stats['average_posterior']*100:.2f}%")
    print(f"Average LR: {stats['average_lr']:.2e}")

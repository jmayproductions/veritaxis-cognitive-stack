"""
Likelihood Ratio Analysis
==========================

Likelihood ratio calculation for forensic evidence evaluation.

The likelihood ratio (LR) is the preferred framework for expressing
the weight of evidence in modern forensic science.

LR = P(E | H1) / P(E | H2)

Where:
- E = Evidence observed
- H1 = Prosecution hypothesis (e.g., defendant is source)
- H2 = Defense hypothesis (e.g., someone else is source)

Interpretation (Verbal Scale):
- LR > 1,000,000: Extremely strong support for H1
- LR > 10,000: Very strong support for H1
- LR > 100: Strong support for H1
- LR > 10: Moderate support for H1
- LR 1-10: Limited support for H1
- LR = 1: No support for either hypothesis
- LR < 1: Support for H2

Usage:
    from core.intelligence.forensics.statistics import LikelihoodRatioCalculator

    calculator = LikelihoodRatioCalculator()
    lr = calculator.calculate_lr(
        p_evidence_given_h1=0.95,
        p_evidence_given_h2=0.001
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class EvidenceStrength(Enum):
    """Verbal scale for likelihood ratio interpretation."""
    EXTREMELY_STRONG_H1 = "extremely_strong_support_h1"  # LR > 1,000,000
    VERY_STRONG_H1 = "very_strong_support_h1"  # LR > 10,000
    STRONG_H1 = "strong_support_h1"  # LR > 100
    MODERATELY_STRONG_H1 = "moderately_strong_support_h1"  # LR > 10
    LIMITED_H1 = "limited_support_h1"  # LR > 1
    NO_SUPPORT = "no_support_either"  # LR ≈ 1
    LIMITED_H2 = "limited_support_h2"  # LR < 1
    MODERATELY_STRONG_H2 = "moderately_strong_support_h2"  # LR < 0.1
    STRONG_H2 = "strong_support_h2"  # LR < 0.01
    VERY_STRONG_H2 = "very_strong_support_h2"  # LR < 0.0001
    EXTREMELY_STRONG_H2 = "extremely_strong_support_h2"  # LR < 0.000001


@dataclass
class EvidenceWeight:
    """Weight of evidence in log scale."""
    log10_lr: float  # log10(LR)
    base_e_lr: float  # ln(LR) 
    
    def __str__(self) -> str:
        return f"Weight of Evidence: {self.log10_lr:.2f} (log10 scale)"


@dataclass
class LRResult:
    """Likelihood ratio calculation result."""
    evidence_id: str
    
    # Probabilities
    p_e_given_h1: float  # P(E|H1)
    p_e_given_h2: float  # P(E|H2)
    
    # Likelihood ratio
    lr_value: float  # Raw LR
    log10_lr: float  # log10(LR) for easier interpretation
    
    # Interpretation
    strength: EvidenceStrength
    verbal_conclusion: str
    
    # Hypotheses
    h1_description: str = "Defendant is source"
    h2_description: str = "Someone else is source"
    
    # Context
    case_id: str = ""
    evidence_type: str = "unknown"
    
    # Metadata
    analyst: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    notes: str = ""


class LikelihoodRatioCalculator(BaseModule):
    """
    Likelihood ratio calculator for forensic evidence.
    
    The LR framework allows forensic scientists to express
    the weight of evidence without making source conclusions.
    Instead of stating "match" or "exclusion", the examiner
    reports how much more (or less) likely the evidence is
    under one hypothesis versus another.
    
    Advantages:
    - Transparent about uncertainty
    - Separates evidence evaluation from decision-making
    - Allows for degrees of support
    - Compatible with Bayesian inference
    
    Key principle: The forensic scientist evaluates evidence,
    the court decides guilt/innocence based on all evidence.
    """

    # Verbal scale thresholds (log10 LR)
    VERBAL_THRESHOLDS = {
        6.0: EvidenceStrength.EXTREMELY_STRONG_H1,
        4.0: EvidenceStrength.VERY_STRONG_H1,
        2.0: EvidenceStrength.STRONG_H1,
        1.0: EvidenceStrength.MODERATELY_STRONG_H1,
        0.0: EvidenceStrength.LIMITED_H1,
        -1.0: EvidenceStrength.LIMITED_H2,
        -2.0: EvidenceStrength.MODERATELY_STRONG_H2,
        -4.0: EvidenceStrength.STRONG_H2,
        -6.0: EvidenceStrength.VERY_STRONG_H2,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Calculation history
        self.lr_calculations: List[LRResult] = []
        
        # Statistics
        self.total_calculations: int = 0

    def calculate_lr(
        self,
        evidence_id: str,
        p_evidence_given_h1: float,
        p_evidence_given_h2: float,
        h1_description: str = "Defendant is source",
        h2_description: str = "Someone else is source",
        evidence_type: str = "unknown",
    ) -> LRResult:
        """
        Calculate likelihood ratio for evidence.
        
        Args:
            evidence_id: Identifier for evidence
            p_evidence_given_h1: P(E|H1) - probability of evidence if H1 true
            p_evidence_given_h2: P(E|H2) - probability of evidence if H2 true
            h1_description: Description of prosecution hypothesis
            h2_description: Description of defense hypothesis
            evidence_type: Type of evidence (DNA, fingerprint, etc.)
        
        Returns:
            LRResult with LR value and interpretation
        """
        self.total_calculations += 1
        
        # Validate probabilities
        if not (0 <= p_evidence_given_h1 <= 1):
            raise ValueError("P(E|H1) must be between 0 and 1")
        if not (0 <= p_evidence_given_h2 <= 1):
            raise ValueError("P(E|H2) must be between 0 and 1")
        
        # Handle edge cases
        if p_evidence_given_h2 == 0:
            if p_evidence_given_h1 == 0:
                lr_value = 1.0  # No evidence
                log10_lr = 0.0
            else:
                lr_value = float('inf')
                log10_lr = float('inf')
        else:
            lr_value = p_evidence_given_h1 / p_evidence_given_h2
            log10_lr = math.log10(lr_value) if lr_value > 0 else float('-inf')
        
        # Interpret strength
        strength = self._interpret_strength(log10_lr)
        
        # Generate verbal conclusion
        verbal_conclusion = self._generate_verbal_conclusion(
            lr_value, log10_lr, strength,
            h1_description, h2_description
        )
        
        result = LRResult(
            evidence_id=evidence_id,
            p_e_given_h1=p_evidence_given_h1,
            p_e_given_h2=p_evidence_given_h2,
            lr_value=lr_value,
            log10_lr=log10_lr,
            strength=strength,
            verbal_conclusion=verbal_conclusion,
            h1_description=h1_description,
            h2_description=h2_description,
            evidence_type=evidence_type,
        )
        
        self.lr_calculations.append(result)
        
        return result

    def calculate_lr_from_frequencies(
        self,
        evidence_id: str,
        match_probability_if_same_source: float,
        random_match_probability: float,
        evidence_type: str = "unknown",
    ) -> LRResult:
        """
        Calculate LR from match probabilities.
        
        Common for DNA, fingerprints, and other pattern evidence.
        
        Args:
            evidence_id: Identifier
            match_probability_if_same_source: P(match|same source) - typically ~0.95-1.0
            random_match_probability: P(match|different source) - population frequency
        """
        return self.calculate_lr(
            evidence_id=evidence_id,
            p_evidence_given_h1=match_probability_if_same_source,
            p_evidence_given_h2=random_match_probability,
            h1_description="Evidence from defendant",
            h2_description="Evidence from random unrelated person",
            evidence_type=evidence_type,
        )

    def combine_independent_lr(
        self,
        lr_values: List[float],
        evidence_ids: Optional[List[str]] = None,
    ) -> Tuple[float, float]:
        """
        Combine multiple independent likelihood ratios.
        
        For independent evidence: LR_combined = LR1 × LR2 × ... × LRn
        
        Args:
            lr_values: List of individual LR values
            evidence_ids: Optional identifiers for tracking
        
        Returns:
            (combined_lr, log10_combined_lr)
        """
        if not lr_values:
            return (1.0, 0.0)
        
        # Multiply LRs (or add log10 LRs)
        combined_lr = 1.0
        for lr in lr_values:
            combined_lr *= lr
        
        log10_combined = math.log10(combined_lr) if combined_lr > 0 else float('-inf')
        
        return (combined_lr, log10_combined)

    def _interpret_strength(self, log10_lr: float) -> EvidenceStrength:
        """Interpret LR strength using verbal scale."""
        if math.isinf(log10_lr):
            return EvidenceStrength.EXTREMELY_STRONG_H1 if log10_lr > 0 else EvidenceStrength.EXTREMELY_STRONG_H2
        
        # Find appropriate threshold
        for threshold, strength in sorted(self.VERBAL_THRESHOLDS.items(), reverse=True):
            if log10_lr >= threshold:
                return strength
        
        return EvidenceStrength.EXTREMELY_STRONG_H2

    def _generate_verbal_conclusion(
        self,
        lr_value: float,
        log10_lr: float,
        strength: EvidenceStrength,
        h1_desc: str,
        h2_desc: str,
    ) -> str:
        """Generate verbal conclusion for LR."""
        if math.isinf(lr_value):
            if lr_value > 0:
                return f"Evidence provides overwhelming support for '{h1_desc}'"
            else:
                return f"Evidence provides overwhelming support for '{h2_desc}'"
        
        if lr_value > 1:
            if strength == EvidenceStrength.EXTREMELY_STRONG_H1:
                descriptor = "extremely strong"
            elif strength == EvidenceStrength.VERY_STRONG_H1:
                descriptor = "very strong"
            elif strength == EvidenceStrength.STRONG_H1:
                descriptor = "strong"
            elif strength == EvidenceStrength.MODERATELY_STRONG_H1:
                descriptor = "moderately strong"
            else:
                descriptor = "limited"
            
            return (f"Evidence provides {descriptor} support for '{h1_desc}' "
                   f"(LR = {lr_value:.2e}, log10(LR) = {log10_lr:.2f})")
        
        elif lr_value < 1:
            inv_lr = 1 / lr_value
            inv_log10 = -log10_lr
            
            if strength == EvidenceStrength.EXTREMELY_STRONG_H2:
                descriptor = "extremely strong"
            elif strength == EvidenceStrength.VERY_STRONG_H2:
                descriptor = "very strong"
            elif strength == EvidenceStrength.STRONG_H2:
                descriptor = "strong"
            elif strength == EvidenceStrength.MODERATELY_STRONG_H2:
                descriptor = "moderately strong"
            else:
                descriptor = "limited"
            
            return (f"Evidence provides {descriptor} support for '{h2_desc}' "
                   f"(LR = {lr_value:.2e}, log10(LR) = {log10_lr:.2f})")
        
        else:
            return "Evidence provides no support for either hypothesis (LR = 1)"

    def convert_lr_to_posterior_odds(
        self,
        lr_value: float,
        prior_odds: float = 1.0,
    ) -> Tuple[float, float]:
        """
        Convert LR to posterior odds given prior odds.
        
        Posterior Odds = LR × Prior Odds
        Posterior Probability = Posterior Odds / (1 + Posterior Odds)
        
        Args:
            lr_value: Likelihood ratio
            prior_odds: Prior odds (default 1.0 = 50% prior probability)
        
        Returns:
            (posterior_odds, posterior_probability)
        """
        posterior_odds = lr_value * prior_odds
        posterior_prob = posterior_odds / (1 + posterior_odds)
        
        return (posterior_odds, posterior_prob)

    def get_statistics(self) -> Dict[str, Any]:
        """Get calculator statistics."""
        if not self.lr_calculations:
            return {
                "total_calculations": 0,
                "strength_distribution": {},
                "average_log10_lr": 0.0,
            }
        
        # Strength distribution
        strength_dist = {}
        for calc in self.lr_calculations:
            strength = calc.strength.value
            strength_dist[strength] = strength_dist.get(strength, 0) + 1
        
        # Average log10 LR (excluding inf)
        finite_log10_lrs = [
            c.log10_lr for c in self.lr_calculations
            if not math.isinf(c.log10_lr)
        ]
        avg_log10 = sum(finite_log10_lrs) / len(finite_log10_lrs) if finite_log10_lrs else 0.0
        
        return {
            "total_calculations": self.total_calculations,
            "strength_distribution": strength_dist,
            "average_log10_lr": avg_log10,
        }


# Example usage
if __name__ == "__main__":
    print("=== LIKELIHOOD RATIO CALCULATOR DEMO ===\n")
    
    calculator = LikelihoodRatioCalculator()
    
    # Scenario 1: DNA evidence
    print("=== SCENARIO 1: DNA Profile Match ===")
    print("H1: DNA from defendant")
    print("H2: DNA from random unrelated person")
    print()
    
    # DNA match probability if same source: ~0.99 (accounting for lab error)
    # Random match probability: 1 in 10 billion
    dna_lr = calculator.calculate_lr_from_frequencies(
        evidence_id="DNA_001",
        match_probability_if_same_source=0.99,
        random_match_probability=1 / 10_000_000_000,
        evidence_type="DNA",
    )
    
    print(f"P(match|same source) = {dna_lr.p_e_given_h1}")
    print(f"P(match|random) = {dna_lr.p_e_given_h2:.2e}")
    print(f"\nLikelihood Ratio: {dna_lr.lr_value:.2e}")
    print(f"log10(LR): {dna_lr.log10_lr:.2f}")
    print(f"Strength: {dna_lr.strength.value}")
    print(f"\nConclusion: {dna_lr.verbal_conclusion}")
    
    # Convert to posterior probability
    posterior_odds, posterior_prob = calculator.convert_lr_to_posterior_odds(
        dna_lr.lr_value,
        prior_odds=1.0  # 50% prior
    )
    print(f"\nIf prior probability = 50%:")
    print(f"  Posterior probability = {posterior_prob:.6f} ({posterior_prob*100:.4f}%)")
    
    # Scenario 2: Fingerprint evidence
    print("\n\n=== SCENARIO 2: Fingerprint Match ===")
    
    # Fingerprint match if same source: 0.98
    # Random match in population: ~1 in 64 billion
    fingerprint_lr = calculator.calculate_lr_from_frequencies(
        evidence_id="PRINT_001",
        match_probability_if_same_source=0.98,
        random_match_probability=1 / 64_000_000_000,
        evidence_type="fingerprint",
    )
    
    print(f"LR: {fingerprint_lr.lr_value:.2e}")
    print(f"log10(LR): {fingerprint_lr.log10_lr:.2f}")
    print(f"Strength: {fingerprint_lr.strength.value}")
    
    # Scenario 3: Glass evidence (much weaker)
    print("\n\n=== SCENARIO 3: Glass Fragment Match ===")
    
    # Glass with matching RI: 0.90 if same source
    # Random match in population: ~1 in 200 (common glass type)
    glass_lr = calculator.calculate_lr(
        evidence_id="GLASS_001",
        p_evidence_given_h1=0.90,
        p_evidence_given_h2=1 / 200,
        h1_description="Glass from crime scene vehicle",
        h2_description="Glass from random vehicle",
        evidence_type="glass_refractive_index",
    )
    
    print(f"LR: {glass_lr.lr_value:.2f}")
    print(f"log10(LR): {glass_lr.log10_lr:.2f}")
    print(f"Strength: {glass_lr.strength.value}")
    print(f"\nConclusion: {glass_lr.verbal_conclusion}")
    
    # Scenario 4: Combining independent evidence
    print("\n\n=== SCENARIO 4: Combining Multiple Evidence ===")
    print("Case with DNA + Fingerprint + Glass evidence")
    
    combined_lr, combined_log10 = calculator.combine_independent_lr([
        dna_lr.lr_value,
        fingerprint_lr.lr_value,
        glass_lr.lr_value,
    ])
    
    print(f"\nIndividual LRs:")
    print(f"  DNA: {dna_lr.log10_lr:.2f} (log10)")
    print(f"  Fingerprint: {fingerprint_lr.log10_lr:.2f} (log10)")
    print(f"  Glass: {glass_lr.log10_lr:.2f} (log10)")
    print(f"\nCombined LR: {combined_lr:.2e}")
    print(f"Combined log10(LR): {combined_log10:.2f}")
    
    strength = calculator._interpret_strength(combined_log10)
    print(f"Combined Strength: {strength.value}")
    
    # Posterior with combined evidence
    _, combined_posterior = calculator.convert_lr_to_posterior_odds(
        combined_lr,
        prior_odds=0.1  # 9% prior (1:10 odds)
    )
    print(f"\nWith 9% prior probability:")
    print(f"  Combined posterior probability = {combined_posterior*100:.8f}%")
    
    # Scenario 5: Exculpatory evidence (LR < 1)
    print("\n\n=== SCENARIO 5: Exculpatory Evidence ===")
    
    # Suspect has alibi, confirmed by video
    # P(alibi|innocent) = 0.95
    # P(alibi|guilty) = 0.05
    alibi_lr = calculator.calculate_lr(
        evidence_id="ALIBI_001",
        p_evidence_given_h1=0.05,  # H1: Guilty
        p_evidence_given_h2=0.95,  # H2: Innocent
        h1_description="Defendant is guilty",
        h2_description="Defendant is innocent",
        evidence_type="alibi_evidence",
    )
    
    print(f"LR: {alibi_lr.lr_value:.4f}")
    print(f"log10(LR): {alibi_lr.log10_lr:.2f}")
    print(f"Strength: {alibi_lr.strength.value}")
    print(f"\nConclusion: {alibi_lr.verbal_conclusion}")
    
    # Statistics
    print("\n\n=== CALCULATOR STATISTICS ===")
    stats = calculator.get_statistics()
    print(f"Total calculations: {stats['total_calculations']}")
    print(f"Average log10(LR): {stats['average_log10_lr']:.2f}")
    print(f"\nStrength distribution:")
    for strength, count in stats['strength_distribution'].items():
        print(f"  {strength}: {count}")

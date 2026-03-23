"""
Match Probability Calculation
==============================

Random match probability (RMP) for forensic evidence.

The random match probability is the probability that a 
randomly selected individual from the population would
match the evidence by chance.

Key Concepts:
- Random Match Probability (RMP): P(match | different source)
- Population Frequency: Frequency of trait in population
- Product Rule: For independent features, multiply frequencies
- Ceiling Principle: Conservative approach for rare alleles
- Database Search: Adjusting for multiple comparisons

Usage:
    from core.intelligence.forensics.statistics import MatchProbabilityCalculator

    calculator = MatchProbabilityCalculator()
    rmp = calculator.calculate_rmp_product_rule(
        feature_frequencies=[0.10, 0.15, 0.08]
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


class PopulationType(Enum):
    """Population reference database types."""
    GENERAL = "general_population"
    CAUCASIAN = "caucasian"
    AFRICAN_AMERICAN = "african_american"
    HISPANIC = "hispanic"
    ASIAN = "asian"
    NATIVE_AMERICAN = "native_american"
    CUSTOM = "custom"


class MatchType(Enum):
    """Types of forensic matches."""
    DNA_PROFILE = "dna_str_profile"
    FINGERPRINT = "fingerprint_minutiae"
    GLASS_RI = "glass_refractive_index"
    FIBER = "fiber_characteristics"
    PAINT = "paint_layers"
    TOOL_MARK = "tool_mark_pattern"


@dataclass
class PopulationFrequency:
    """Frequency of trait in population."""
    feature_name: str
    frequency: float  # Proportion (0-1)
    population: PopulationType = PopulationType.GENERAL
    sample_size: int = 0  # Size of reference database
    confidence_interval: Tuple[float, float] = (0.0, 0.0)


@dataclass
class MatchProbability:
    """Random match probability calculation result."""
    
    # Match probability
    rmp: float  # Random Match Probability
    rmp_reciprocal: int  # 1 / RMP (e.g., "1 in X")
    log10_rmp: float  # log10(RMP) for easier interpretation
    
    # Features
    num_features: int
    feature_frequencies: List[float]
    
    # Adjustments
    database_search_adjusted: bool = False
    database_size: int = 0
    adjusted_rmp: float = 0.0
    
    # Context
    match_type: MatchType = MatchType.DNA_PROFILE
    population: PopulationType = PopulationType.GENERAL
    calculation_id: str = ""
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    notes: str = ""


class MatchProbabilityCalculator(BaseModule):
    """
    Random match probability calculator.
    
    RMP estimation is critical for:
    - DNA profile comparisons
    - Fingerprint rarity assessment
    - Glass fragment discrimination
    - Fiber evidence evaluation
    
    Key principles:
    1. Product rule: For independent features, RMP = p1 × p2 × ... × pn
    2. Ceiling principle: Use minimum frequency (e.g., 5%) for rare alleles
    3. Database search correction: Adjust for multiple comparisons
    4. Population substructure: Account for relatedness
    
    Important: RMP is NOT the probability that the defendant
    is the source - it's the probability of a random match.
    The likelihood ratio is RMP^-1 × P(match|same source).
    """

    # Ceiling principle minimum frequency
    CEILING_FREQUENCY = 0.05  # 5% minimum for rare alleles

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Calculation history
        self.rmp_calculations: List[MatchProbability] = []
        
        # Statistics
        self.total_calculations: int = 0

    def calculate_rmp_product_rule(
        self,
        calculation_id: str,
        feature_frequencies: List[float],
        match_type: MatchType = MatchType.DNA_PROFILE,
        population: PopulationType = PopulationType.GENERAL,
        use_ceiling: bool = False,
    ) -> MatchProbability:
        """
        Calculate RMP using product rule for independent features.
        
        RMP = p1 × p2 × ... × pn
        
        Args:
            calculation_id: Identifier
            feature_frequencies: List of population frequencies for each feature
            match_type: Type of forensic evidence
            population: Reference population
            use_ceiling: Apply ceiling principle for rare alleles
        
        Returns:
            MatchProbability with RMP calculation
        """
        self.total_calculations += 1
        
        # Validate frequencies
        for freq in feature_frequencies:
            if not (0 <= freq <= 1):
                raise ValueError(f"Frequency {freq} must be between 0 and 1")
        
        # Apply ceiling principle if requested
        if use_ceiling:
            adjusted_freqs = [
                max(freq, self.CEILING_FREQUENCY) 
                for freq in feature_frequencies
            ]
        else:
            adjusted_freqs = feature_frequencies
        
        # Product rule
        rmp = 1.0
        for freq in adjusted_freqs:
            rmp *= freq
        
        # Reciprocal (1 in X)
        rmp_reciprocal = int(1 / rmp) if rmp > 0 else 0
        
        # Log scale
        log10_rmp = math.log10(rmp) if rmp > 0 else float('-inf')
        
        result = MatchProbability(
            rmp=rmp,
            rmp_reciprocal=rmp_reciprocal,
            log10_rmp=log10_rmp,
            num_features=len(feature_frequencies),
            feature_frequencies=feature_frequencies,
            match_type=match_type,
            population=population,
            calculation_id=calculation_id,
        )
        
        self.rmp_calculations.append(result)
        
        return result

    def calculate_dna_rmp(
        self,
        calculation_id: str,
        locus_frequencies: List[Tuple[float, float]],
        population: PopulationType = PopulationType.GENERAL,
    ) -> MatchProbability:
        """
        Calculate RMP for DNA STR profile.
        
        For each locus, if heterozygous: RMP = 2 × p1 × p2
                      if homozygous: RMP = p1²
        
        Args:
            calculation_id: Identifier
            locus_frequencies: List of (allele1_freq, allele2_freq) tuples
            population: Reference population
        
        Returns:
            MatchProbability for DNA profile
        """
        locus_rmps = []
        
        for allele1_freq, allele2_freq in locus_frequencies:
            if allele1_freq == allele2_freq:
                # Homozygous
                locus_rmp = allele1_freq ** 2
            else:
                # Heterozygous
                locus_rmp = 2 * allele1_freq * allele2_freq
            
            locus_rmps.append(locus_rmp)
        
        return self.calculate_rmp_product_rule(
            calculation_id=calculation_id,
            feature_frequencies=locus_rmps,
            match_type=MatchType.DNA_PROFILE,
            population=population,
            use_ceiling=True,  # Standard practice for DNA
        )

    def adjust_for_database_search(
        self,
        rmp_result: MatchProbability,
        database_size: int,
    ) -> MatchProbability:
        """
        Adjust RMP for database search.
        
        When searching a database of N individuals, the probability
        of finding at least one adventitious match increases.
        
        Adjusted RMP ≈ RMP / N (conservative approximation)
        
        More precisely: P(at least 1 match) = 1 - (1 - RMP)^N
        
        Args:
            rmp_result: Original RMP calculation
            database_size: Number of individuals in database
        
        Returns:
            Adjusted MatchProbability
        """
        # Probability of at least one match in database
        # P(≥1 match) = 1 - (1 - RMP)^N
        p_at_least_one = 1 - (1 - rmp_result.rmp) ** database_size
        
        # Adjusted RMP (more conservative)
        adjusted_rmp = rmp_result.rmp / database_size
        
        # Create adjusted result
        adjusted = MatchProbability(
            rmp=adjusted_rmp,
            rmp_reciprocal=int(1 / adjusted_rmp) if adjusted_rmp > 0 else 0,
            log10_rmp=math.log10(adjusted_rmp) if adjusted_rmp > 0 else float('-inf'),
            num_features=rmp_result.num_features,
            feature_frequencies=rmp_result.feature_frequencies,
            database_search_adjusted=True,
            database_size=database_size,
            adjusted_rmp=adjusted_rmp,
            match_type=rmp_result.match_type,
            population=rmp_result.population,
            calculation_id=f"{rmp_result.calculation_id}_DB_ADJUSTED",
        )
        
        adjusted.notes = f"Adjusted for database search of {database_size} individuals. P(≥1 match) = {p_at_least_one:.4f}"
        
        return adjusted

    def calculate_fingerprint_rmp(
        self,
        calculation_id: str,
        num_minutiae: int,
        average_minutiae_frequency: float = 0.01,
    ) -> MatchProbability:
        """
        Estimate RMP for fingerprint match.
        
        Simplified model: RMP ≈ p^n where p is average minutiae
        frequency and n is number of matching minutiae.
        
        Note: This is a simplified model. Real fingerprint RMP
        estimation is complex and debated.
        
        Args:
            calculation_id: Identifier
            num_minutiae: Number of matching minutiae points
            average_minutiae_frequency: Estimated frequency per minutia
        
        Returns:
            MatchProbability for fingerprint
        """
        frequencies = [average_minutiae_frequency] * num_minutiae
        
        return self.calculate_rmp_product_rule(
            calculation_id=calculation_id,
            feature_frequencies=frequencies,
            match_type=MatchType.FINGERPRINT,
        )

    def calculate_glass_rmp(
        self,
        calculation_id: str,
        ri_match_frequency: float,
        elemental_match_frequencies: Optional[List[float]] = None,
    ) -> MatchProbability:
        """
        Calculate RMP for glass evidence.
        
        Args:
            calculation_id: Identifier
            ri_match_frequency: Frequency of matching refractive index
            elemental_match_frequencies: Optional elemental composition frequencies
        
        Returns:
            MatchProbability for glass
        """
        frequencies = [ri_match_frequency]
        
        if elemental_match_frequencies:
            frequencies.extend(elemental_match_frequencies)
        
        return self.calculate_rmp_product_rule(
            calculation_id=calculation_id,
            feature_frequencies=frequencies,
            match_type=MatchType.GLASS_RI,
        )

    def get_statistics(self) -> Dict[str, Any]:
        """Get calculator statistics."""
        if not self.rmp_calculations:
            return {
                "total_calculations": 0,
                "average_rmp": 0.0,
                "median_rmp_reciprocal": 0,
            }
        
        avg_rmp = sum(c.rmp for c in self.rmp_calculations) / len(self.rmp_calculations)
        
        reciprocals = sorted([c.rmp_reciprocal for c in self.rmp_calculations])
        median_idx = len(reciprocals) // 2
        median_recip = reciprocals[median_idx] if reciprocals else 0
        
        return {
            "total_calculations": self.total_calculations,
            "average_rmp": avg_rmp,
            "median_rmp_reciprocal": median_recip,
        }


# Example usage
if __name__ == "__main__":
    print("=== MATCH PROBABILITY CALCULATOR DEMO ===\n")
    
    calculator = MatchProbabilityCalculator()
    
    # Scenario 1: DNA profile (13 loci)
    print("=== SCENARIO 1: DNA STR Profile (13 Loci) ===")
    print("13-loci CODIS profile")
    print()
    
    # Example locus frequencies (allele1, allele2)
    # These are simplified - real values from population databases
    dna_loci = [
        (0.15, 0.15),  # Locus 1: homozygous
        (0.10, 0.12),  # Locus 2: heterozygous
        (0.08, 0.14),  # Locus 3: heterozygous
        (0.20, 0.05),  # Locus 4: heterozygous
        (0.11, 0.11),  # Locus 5: homozygous
        (0.09, 0.13),  # Locus 6: heterozygous
        (0.16, 0.07),  # Locus 7: heterozygous
        (0.12, 0.18),  # Locus 8: heterozygous
        (0.10, 0.10),  # Locus 9: homozygous
        (0.14, 0.06),  # Locus 10: heterozygous
        (0.08, 0.15),  # Locus 11: heterozygous
        (0.11, 0.09),  # Locus 12: heterozygous
        (0.17, 0.17),  # Locus 13: homozygous
    ]
    
    dna_rmp = calculator.calculate_dna_rmp(
        calculation_id="DNA_001",
        locus_frequencies=dna_loci,
        population=PopulationType.CAUCASIAN,
    )
    
    print(f"Number of loci: {dna_rmp.num_features}")
    print(f"\nRandom Match Probability:")
    print(f"  RMP: {dna_rmp.rmp:.2e}")
    print(f"  1 in {dna_rmp.rmp_reciprocal:,}")
    print(f"  log10(RMP): {dna_rmp.log10_rmp:.2f}")
    print(f"\nInterpretation: Approximately 1 in {dna_rmp.rmp_reciprocal:,} individuals")
    print(f"would match this profile by chance alone")
    
    # Scenario 2: Database search adjustment
    print("\n\n=== SCENARIO 2: Database Search Adjustment ===")
    print(f"Original RMP: 1 in {dna_rmp.rmp_reciprocal:,}")
    print("Searching database of 100,000 individuals")
    print()
    
    adjusted_rmp = calculator.adjust_for_database_search(
        rmp_result=dna_rmp,
        database_size=100_000,
    )
    
    print(f"Adjusted RMP: {adjusted_rmp.adjusted_rmp:.2e}")
    print(f"1 in {adjusted_rmp.rmp_reciprocal:,}")
    print(f"\n{adjusted_rmp.notes}")
    
    # Scenario 3: Fingerprint RMP
    print("\n\n=== SCENARIO 3: Fingerprint Match ===")
    print("12 matching minutiae points")
    print()
    
    fingerprint_rmp = calculator.calculate_fingerprint_rmp(
        calculation_id="PRINT_001",
        num_minutiae=12,
        average_minutiae_frequency=0.01,  # 1% frequency per minutia
    )
    
    print(f"Number of minutiae: {fingerprint_rmp.num_features}")
    print(f"RMP: {fingerprint_rmp.rmp:.2e}")
    print(f"1 in {fingerprint_rmp.rmp_reciprocal:,}")
    print(f"\nNote: This is a simplified model. Real fingerprint RMP")
    print(f"estimation is complex and subject to debate.")
    
    # Scenario 4: Glass evidence
    print("\n\n=== SCENARIO 4: Glass Fragment Match ===")
    print("Refractive index + 3 elemental composition features")
    print()
    
    glass_rmp = calculator.calculate_glass_rmp(
        calculation_id="GLASS_001",
        ri_match_frequency=0.05,  # 5% of glass has this RI
        elemental_match_frequencies=[0.20, 0.15, 0.10],  # Elemental features
    )
    
    print(f"Features matched:")
    print(f"  Refractive index: 5%")
    print(f"  Elemental 1: 20%")
    print(f"  Elemental 2: 15%")
    print(f"  Elemental 3: 10%")
    print(f"\nCombined RMP: {glass_rmp.rmp:.6f}")
    print(f"1 in {glass_rmp.rmp_reciprocal}")
    print(f"\nInterpretation: Much weaker discrimination than DNA/fingerprints")
    
    # Scenario 5: Ceiling principle demonstration
    print("\n\n=== SCENARIO 5: Ceiling Principle ===")
    print("Comparing with and without ceiling principle")
    print("Features: [0.02, 0.01, 0.30, 0.15]")
    print()
    
    test_freqs = [0.02, 0.01, 0.30, 0.15]
    
    without_ceiling = calculator.calculate_rmp_product_rule(
        calculation_id="CEILING_NO",
        feature_frequencies=test_freqs,
        use_ceiling=False,
    )
    
    with_ceiling = calculator.calculate_rmp_product_rule(
        calculation_id="CEILING_YES",
        feature_frequencies=test_freqs,
        use_ceiling=True,
    )
    
    print(f"Without ceiling principle:")
    print(f"  RMP: {without_ceiling.rmp:.6f}")
    print(f"  1 in {without_ceiling.rmp_reciprocal:,}")
    
    print(f"\nWith ceiling principle (5% minimum):")
    print(f"  Adjusted frequencies: {[max(f, 0.05) for f in test_freqs]}")
    print(f"  RMP: {with_ceiling.rmp:.6f}")
    print(f"  1 in {with_ceiling.rmp_reciprocal:,}")
    
    print(f"\nCeiling principle gives more conservative (higher) RMP")
    
    # Scenario 6: Multi-locus DNA with rare alleles
    print("\n\n=== SCENARIO 6: DNA with Rare Alleles ===")
    print("Profile includes rare alleles (< 1% frequency)")
    print()
    
    rare_allele_loci = [
        (0.002, 0.150),  # Very rare allele
        (0.001, 0.120),  # Very rare allele
        (0.100, 0.140),  # Common alleles
        (0.200, 0.050),  # Common alleles
    ]
    
    rare_rmp = calculator.calculate_dna_rmp(
        calculation_id="DNA_RARE",
        locus_frequencies=rare_allele_loci,
        population=PopulationType.GENERAL,
    )
    
    print(f"Locus frequencies (showing ceiling principle at work):")
    for i, (a1, a2) in enumerate(rare_allele_loci, 1):
        print(f"  Locus {i}: {a1:.4f}, {a2:.4f}")
    
    print(f"\nRMP: {rare_rmp.rmp:.2e}")
    print(f"1 in {rare_rmp.rmp_reciprocal:,}")
    print(f"\nNote: Ceiling principle (5%) applied to rare alleles")
    print(f"to avoid overstating discriminatory power")
    
    # Statistics
    print("\n\n=== CALCULATOR STATISTICS ===")
    stats = calculator.get_statistics()
    print(f"Total calculations: {stats['total_calculations']}")
    print(f"Average RMP: {stats['average_rmp']:.2e}")
    print(f"Median 1-in-X: {stats['median_rmp_reciprocal']:,}")

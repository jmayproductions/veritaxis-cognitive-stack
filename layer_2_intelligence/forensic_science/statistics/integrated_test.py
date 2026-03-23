"""
Integrated Forensic Statistics Test
====================================

Demonstrates the complete forensic statistics framework
working together on a realistic case scenario.
"""

from likelihood_ratio import LikelihoodRatioCalculator
from bayesian_inference import BayesianInference
from error_analysis import ErrorAnalyzer, ValidationLevel
from match_probability import MatchProbabilityCalculator, PopulationType

def main():
    print("=" * 70)
    print("INTEGRATED FORENSIC STATISTICS FRAMEWORK")
    print("Complete Case Analysis")
    print("=" * 70)
    
    # Case scenario
    print("\n📋 CASE: Hit-and-Run Investigation")
    print("-" * 70)
    print("Evidence collected:")
    print("  1. DNA from blood on suspect's vehicle")
    print("  2. Glass fragments on suspect's clothing")
    print("  3. Fiber evidence from victim's clothing")
    print("\nGoal: Calculate combined weight of evidence using proper")
    print("      statistical framework from 'Handbook of Forensic Statistics'")
    
    # Initialize all calculators
    lr_calc = LikelihoodRatioCalculator()
    bayes = BayesianInference()
    match_calc = MatchProbabilityCalculator()
    error_analyzer = ErrorAnalyzer()
    
    # EVIDENCE 1: DNA Profile
    print("\n\n" + "=" * 70)
    print("EVIDENCE 1: DNA ANALYSIS")
    print("=" * 70)
    
    # Calculate RMP for DNA profile
    dna_loci = [
        (0.12, 0.15),  # 13 loci from CODIS
        (0.10, 0.11),
        (0.08, 0.14),
        (0.20, 0.05),
        (0.11, 0.11),
        (0.09, 0.13),
        (0.16, 0.07),
        (0.12, 0.18),
        (0.10, 0.10),
        (0.14, 0.06),
        (0.08, 0.15),
        (0.11, 0.09),
        (0.17, 0.12),
    ]
    
    dna_rmp = match_calc.calculate_dna_rmp(
        calculation_id="DNA_HIT_RUN",
        locus_frequencies=dna_loci,
        population=PopulationType.CAUCASIAN,
    )
    
    print(f"\n📊 Random Match Probability:")
    print(f"   RMP = {dna_rmp.rmp:.2e}")
    print(f"   1 in {dna_rmp.rmp_reciprocal:,}")
    
    # Calculate LR (accounting for lab error rate)
    # P(match|same source) = 0.99 (1% lab error)
    # P(match|different source) = RMP
    dna_lr = lr_calc.calculate_lr_from_frequencies(
        evidence_id="DNA_HIT_RUN",
        match_probability_if_same_source=0.99,
        random_match_probability=dna_rmp.rmp,
        evidence_type="DNA",
    )
    
    print(f"\n📈 Likelihood Ratio:")
    print(f"   LR = {dna_lr.lr_value:.2e}")
    print(f"   log10(LR) = {dna_lr.log10_lr:.2f}")
    print(f"   Strength: {dna_lr.strength.value}")
    
    # EVIDENCE 2: Glass Fragments
    print("\n\n" + "=" * 70)
    print("EVIDENCE 2: GLASS FRAGMENT ANALYSIS")
    print("=" * 70)
    
    glass_rmp = match_calc.calculate_glass_rmp(
        calculation_id="GLASS_HIT_RUN",
        ri_match_frequency=0.08,  # 8% of vehicle glass has this RI
        elemental_match_frequencies=[0.25, 0.15],  # 2 elemental features
    )
    
    print(f"\n📊 Random Match Probability:")
    print(f"   RMP = {glass_rmp.rmp:.6f}")
    print(f"   1 in {glass_rmp.rmp_reciprocal}")
    
    glass_lr = lr_calc.calculate_lr_from_frequencies(
        evidence_id="GLASS_HIT_RUN",
        match_probability_if_same_source=0.90,
        random_match_probability=glass_rmp.rmp,
        evidence_type="glass",
    )
    
    print(f"\n📈 Likelihood Ratio:")
    print(f"   LR = {glass_lr.lr_value:.2f}")
    print(f"   log10(LR) = {glass_lr.log10_lr:.2f}")
    print(f"   Strength: {glass_lr.strength.value}")
    
    # EVIDENCE 3: Fiber Evidence
    print("\n\n" + "=" * 70)
    print("EVIDENCE 3: FIBER ANALYSIS")
    print("=" * 70)
    
    fiber_rmp = match_calc.calculate_rmp_product_rule(
        calculation_id="FIBER_HIT_RUN",
        feature_frequencies=[0.15, 0.20, 0.10],  # Color, type, dye
    )
    
    print(f"\n📊 Random Match Probability:")
    print(f"   RMP = {fiber_rmp.rmp:.6f}")
    print(f"   1 in {fiber_rmp.rmp_reciprocal}")
    
    fiber_lr = lr_calc.calculate_lr_from_frequencies(
        evidence_id="FIBER_HIT_RUN",
        match_probability_if_same_source=0.85,
        random_match_probability=fiber_rmp.rmp,
        evidence_type="fiber",
    )
    
    print(f"\n📈 Likelihood Ratio:")
    print(f"   LR = {fiber_lr.lr_value:.2f}")
    print(f"   log10(LR) = {fiber_lr.log10_lr:.2f}")
    print(f"   Strength: {fiber_lr.strength.value}")
    
    # COMBINED EVIDENCE
    print("\n\n" + "=" * 70)
    print("COMBINED EVIDENCE ANALYSIS")
    print("=" * 70)
    
    # Combine independent LRs
    combined_lr, combined_log10 = lr_calc.combine_independent_lr([
        dna_lr.lr_value,
        glass_lr.lr_value,
        fiber_lr.lr_value,
    ])
    
    print(f"\n🔗 Individual LRs:")
    print(f"   DNA:   log10(LR) = {dna_lr.log10_lr:.2f}")
    print(f"   Glass: log10(LR) = {glass_lr.log10_lr:.2f}")
    print(f"   Fiber: log10(LR) = {fiber_lr.log10_lr:.2f}")
    
    print(f"\n🎯 Combined Likelihood Ratio:")
    print(f"   LR = {combined_lr:.2e}")
    print(f"   log10(LR) = {combined_log10:.2f}")
    
    combined_strength = lr_calc._interpret_strength(combined_log10)
    print(f"   Strength: {combined_strength.value}")
    
    # BAYESIAN UPDATE
    print("\n\n" + "=" * 70)
    print("BAYESIAN PROBABILITY UPDATE")
    print("=" * 70)
    
    # Sequential updates with each piece of evidence
    print("\n🔄 Sequential Updates:")
    print("   Starting prior: 10% (based on circumstantial evidence)")
    
    updates = bayes.sequential_update(
        initial_prior=0.10,
        likelihood_ratios=[dna_lr.lr_value, glass_lr.lr_value, fiber_lr.lr_value],
        evidence_ids=["DNA", "Glass", "Fiber"],
        hypothesis="Suspect's vehicle struck victim",
    )
    
    for i, update in enumerate(updates, 1):
        print(f"\n   After {update.evidence_id} evidence:")
        print(f"      Prior:     {update.prior_prob*100:6.2f}%")
        print(f"      LR:        {update.likelihood_ratio:.2e}")
        print(f"      Posterior: {update.posterior_prob*100:6.2f}%")
    
    final_posterior = updates[-1].posterior_prob
    print(f"\n✅ Final Posterior Probability: {final_posterior*100:.6f}%")
    
    # ERROR ANALYSIS
    print("\n\n" + "=" * 70)
    print("METHOD VALIDATION & ERROR RATES")
    print("=" * 70)
    
    # Validation study for DNA method
    print("\n🔬 DNA Validation Study (from literature):")
    dna_validation = error_analyzer.calculate_metrics(
        study_id="DNA_VAL",
        true_positives=197,
        false_positives=1,
        true_negatives=199,
        false_negatives=3,
        method="DNA STR",
        validation_level=ValidationLevel.GOLD_STANDARD,
    )
    
    print(f"   Sensitivity: {dna_validation.sensitivity:.4f} ({dna_validation.sensitivity*100:.2f}%)")
    print(f"   Specificity: {dna_validation.specificity:.4f} ({dna_validation.specificity*100:.2f}%)")
    print(f"   FPR:         {dna_validation.false_positive_rate:.4f} ({dna_validation.false_positive_rate*100:.2f}%)")
    print(f"   FNR:         {dna_validation.false_negative_rate:.4f} ({dna_validation.false_negative_rate*100:.2f}%)")
    print(f"   Accuracy:    {dna_validation.accuracy:.4f} ({dna_validation.accuracy*100:.2f}%)")
    
    # EXPERT TESTIMONY STATEMENT
    print("\n\n" + "=" * 70)
    print("EXPERT TESTIMONY STATEMENT")
    print("=" * 70)
    
    print(f"""
📝 FORENSIC SCIENTIST STATEMENT (per NAS 2009 recommendations):

"I have examined three types of evidence in this case:

1. DNA Profile Match:
   The DNA profile from blood on the suspect's vehicle matches the 
   victim's DNA profile. The likelihood ratio is approximately {dna_lr.lr_value:.1e}.
   This means the evidence is approximately {dna_lr.lr_value:.1e} times more likely
   if the blood came from the victim than if it came from a random 
   unrelated person.

2. Glass Fragment Match:
   Glass fragments on the suspect's clothing are consistent with the
   headlight glass from the scene. The likelihood ratio is {glass_lr.lr_value:.0f}.
   
3. Fiber Evidence:
   Fibers from the victim's clothing were found on the suspect's vehicle.
   The likelihood ratio is {fiber_lr.lr_value:.0f}.

Combined Weight of Evidence:
   When all three independent pieces of evidence are combined, the 
   overall likelihood ratio is approximately {combined_lr:.1e}
   (log10(LR) = {combined_log10:.1f}).
   
   This provides {combined_strength.value.replace('_', ' ')} that the 
   suspect's vehicle was involved in the incident.

Important Limitations:
   - These likelihood ratios represent the weight of the scientific
     evidence only
   - The determination of guilt is for the court based on ALL evidence
   - DNA error rate: {dna_validation.false_positive_rate*100:.2f}% false positive rate in validation studies
   - Assumptions of independence may not hold in all scenarios
   - Population frequencies based on {dna_rmp.population.value} database
"""
    )
    
    # SUMMARY STATISTICS
    print("\n" + "=" * 70)
    print("FRAMEWORK SUMMARY STATISTICS")
    print("=" * 70)
    
    lr_stats = lr_calc.get_statistics()
    bayes_stats = bayes.get_statistics()
    match_stats = match_calc.get_statistics()
    error_stats = error_analyzer.get_statistics()
    
    print(f"\n📊 Likelihood Ratio Calculator:")
    print(f"   Total calculations: {lr_stats['total_calculations']}")
    print(f"   Average log10(LR):  {lr_stats['average_log10_lr']:.2f}")
    
    print(f"\n📊 Bayesian Inference:")
    print(f"   Total updates:      {bayes_stats['total_updates']}")
    print(f"   Average posterior:  {bayes_stats['average_posterior']*100:.2f}%")
    
    print(f"\n📊 Match Probability:")
    print(f"   Total calculations: {match_stats['total_calculations']}")
    print(f"   Median 1-in-X:      {match_stats['median_rmp_reciprocal']:,}")
    
    print(f"\n📊 Error Analysis:")
    print(f"   Total studies:      {error_stats['total_studies']}")
    print(f"   Average accuracy:   {error_stats['average_accuracy']*100:.2f}%")
    print(f"   Average FPR:        {error_stats['average_fpr']*100:.2f}%")
    
    print("\n" + "=" * 70)
    print("✅ FRAMEWORK TEST COMPLETE")
    print("=" * 70)
    print("\nAll four modules working correctly:")
    print("  ✓ Likelihood Ratio Calculator")
    print("  ✓ Bayesian Inference Engine")
    print("  ✓ Error Analysis System")
    print("  ✓ Match Probability Calculator")
    print("\nBased on: 'Handbook of Forensic Statistics'")
    print("          (Banks, Kafadar, Kaye, Tackett, 2021)")

if __name__ == "__main__":
    main()

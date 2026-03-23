"""
Error Analysis for Forensic Science
====================================

Error rate estimation and validation metrics for forensic methods.

Key Concepts:
- Type I Error (False Positive): Concluding match when sources are different
- Type II Error (False Negative): Concluding exclusion when sources are same
- Sensitivity: Proportion of true positives correctly identified
- Specificity: Proportion of true negatives correctly identified
- False Positive Rate (FPR): Type I error rate
- False Negative Rate (FNR): Type II error rate

Performance Metrics:
- Positive Predictive Value (PPV): P(same source | match conclusion)
- Negative Predictive Value (NPV): P(different source | exclusion)
- Accuracy: Proportion of correct conclusions
- ROC Curve: Trade-off between sensitivity and specificity

Usage:
    from core.intelligence.forensics.statistics import ErrorAnalyzer

    analyzer = ErrorAnalyzer()
    metrics = analyzer.calculate_metrics(
        true_positives=95,
        false_positives=2,
        true_negatives=98,
        false_negatives=5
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


class ErrorType(Enum):
    """Types of forensic errors."""
    TYPE_I = "false_positive"  # Match conclusion when different sources
    TYPE_II = "false_negative"  # Exclusion when same source
    INCONCLUSIVE = "inconclusive"  # No conclusion reached


class ValidationLevel(Enum):
    """Validation study quality levels."""
    GOLD_STANDARD = "gold_standard"  # Blind testing, known ground truth
    HIGH_QUALITY = "high_quality"  # Proficiency testing
    MEDIUM_QUALITY = "medium_quality"  # Internal validation
    LOW_QUALITY = "low_quality"  # Examiner estimates


@dataclass
class ErrorRates:
    """Error rates for forensic method."""
    
    # Type I error (False Positive)
    false_positive_rate: float  # FPR = FP / (FP + TN)
    type_i_error_rate: float  # Same as FPR
    
    # Type II error (False Negative)
    false_negative_rate: float  # FNR = FN / (FN + TP)
    type_ii_error_rate: float  # Same as FNR
    
    # Inconclusive rate
    inconclusive_rate: float = 0.0
    
    # Confidence intervals (95% CI)
    fpr_lower_ci: float = 0.0
    fpr_upper_ci: float = 0.0
    fnr_lower_ci: float = 0.0
    fnr_upper_ci: float = 0.0


@dataclass
class ValidationMetrics:
    """Comprehensive validation metrics."""
    
    # Confusion matrix
    true_positives: int  # Correct match conclusions
    false_positives: int  # Incorrect match conclusions
    true_negatives: int  # Correct exclusions
    false_negatives: int  # Incorrect exclusions
    inconclusives: int = 0  # No conclusion reached
    
    # Total samples
    total_same_source: int = 0  # TP + FN
    total_different_source: int = 0  # TN + FP
    total_samples: int = 0  # Total tested
    
    # Sensitivity & Specificity
    sensitivity: float = 0.0  # TP / (TP + FN) - True Positive Rate
    specificity: float = 0.0  # TN / (TN + FP) - True Negative Rate
    
    # Predictive values
    positive_predictive_value: float = 0.0  # TP / (TP + FP) - PPV/Precision
    negative_predictive_value: float = 0.0  # TN / (TN + FN) - NPV
    
    # Error rates
    false_positive_rate: float = 0.0  # FP / (FP + TN) - Type I
    false_negative_rate: float = 0.0  # FN / (FN + TP) - Type II
    
    # Overall metrics
    accuracy: float = 0.0  # (TP + TN) / Total
    
    # Context
    method: str = "unknown"
    validation_level: ValidationLevel = ValidationLevel.LOW_QUALITY
    study_id: str = ""
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)


class ErrorAnalyzer(BaseModule):
    """
    Error rate analyzer for forensic methods.
    
    The 2009 NAS report "Strengthening Forensic Science" 
    highlighted the lack of error rate data for many forensic
    disciplines. This analyzer helps:
    
    1. Calculate error rates from validation studies
    2. Estimate confidence intervals for error rates
    3. Track validation study quality
    4. Compare methods across disciplines
    
    Critical principle: Error rates should be established
    through BLACK BOX studies where examiners don't know
    the ground truth, simulating real casework conditions.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Validation studies
        self.validation_studies: List[ValidationMetrics] = []
        
        # Statistics
        self.total_studies: int = 0

    def calculate_metrics(
        self,
        study_id: str,
        true_positives: int,
        false_positives: int,
        true_negatives: int,
        false_negatives: int,
        inconclusives: int = 0,
        method: str = "unknown",
        validation_level: ValidationLevel = ValidationLevel.MEDIUM_QUALITY,
    ) -> ValidationMetrics:
        """
        Calculate comprehensive validation metrics.
        
        Args:
            study_id: Study identifier
            true_positives: Correct match conclusions
            false_positives: Incorrect match conclusions
            true_negatives: Correct exclusions
            false_negatives: Incorrect exclusions
            inconclusives: Inconclusive results
            method: Forensic method being validated
            validation_level: Quality of validation study
        
        Returns:
            ValidationMetrics with all calculated metrics
        """
        self.total_studies += 1
        
        # Total counts
        total_same_source = true_positives + false_negatives
        total_different_source = true_negatives + false_positives
        total_conclusions = true_positives + false_positives + true_negatives + false_negatives
        total_samples = total_conclusions + inconclusives
        
        # Sensitivity (True Positive Rate)
        sensitivity = (true_positives / total_same_source) if total_same_source > 0 else 0.0
        
        # Specificity (True Negative Rate)
        specificity = (true_negatives / total_different_source) if total_different_source > 0 else 0.0
        
        # Predictive values
        total_positive_conclusions = true_positives + false_positives
        ppv = (true_positives / total_positive_conclusions) if total_positive_conclusions > 0 else 0.0
        
        total_negative_conclusions = true_negatives + false_negatives
        npv = (true_negatives / total_negative_conclusions) if total_negative_conclusions > 0 else 0.0
        
        # Error rates
        fpr = (false_positives / total_different_source) if total_different_source > 0 else 0.0
        fnr = (false_negatives / total_same_source) if total_same_source > 0 else 0.0
        
        # Accuracy
        accuracy = ((true_positives + true_negatives) / total_conclusions) if total_conclusions > 0 else 0.0
        
        metrics = ValidationMetrics(
            true_positives=true_positives,
            false_positives=false_positives,
            true_negatives=true_negatives,
            false_negatives=false_negatives,
            inconclusives=inconclusives,
            total_same_source=total_same_source,
            total_different_source=total_different_source,
            total_samples=total_samples,
            sensitivity=sensitivity,
            specificity=specificity,
            positive_predictive_value=ppv,
            negative_predictive_value=npv,
            false_positive_rate=fpr,
            false_negative_rate=fnr,
            accuracy=accuracy,
            method=method,
            validation_level=validation_level,
            study_id=study_id,
        )
        
        self.validation_studies.append(metrics)
        
        return metrics

    def calculate_error_rate_ci(
        self,
        errors: int,
        total: int,
        confidence_level: float = 0.95,
    ) -> Tuple[float, float, float]:
        """
        Calculate error rate with confidence interval.
        
        Uses Wilson score interval (better than normal approximation
        for small samples or extreme proportions).
        
        Args:
            errors: Number of errors observed
            total: Total samples
            confidence_level: Confidence level (default 95%)
        
        Returns:
            (error_rate, lower_ci, upper_ci)
        """
        if total == 0:
            return (0.0, 0.0, 0.0)
        
        p = errors / total
        
        # Z-score for confidence level
        if confidence_level == 0.95:
            z = 1.96
        elif confidence_level == 0.99:
            z = 2.576
        else:
            # Approximate z-score
            z = 1.96
        
        # Wilson score interval
        denominator = 1 + (z**2 / total)
        center = (p + (z**2 / (2 * total))) / denominator
        margin = (z / denominator) * math.sqrt((p * (1 - p) / total) + (z**2 / (4 * total**2)))
        
        lower = max(0.0, center - margin)
        upper = min(1.0, center + margin)
        
        return (p, lower, upper)

    def estimate_proficiency_error_rate(
        self,
        proficiency_tests: List[Tuple[int, int]],
        method: str = "unknown",
    ) -> ErrorRates:
        """
        Estimate error rates from proficiency testing results.
        
        Args:
            proficiency_tests: List of (errors, total_tests) tuples
            method: Forensic method
        
        Returns:
            ErrorRates with aggregated estimates
        """
        total_errors = sum(errors for errors, _ in proficiency_tests)
        total_tests = sum(total for _, total in proficiency_tests)
        
        error_rate, lower_ci, upper_ci = self.calculate_error_rate_ci(
            total_errors, total_tests
        )
        
        # Assume errors are mostly false positives (common in forensic science)
        return ErrorRates(
            false_positive_rate=error_rate,
            type_i_error_rate=error_rate,
            false_negative_rate=0.0,  # Unknown without ground truth
            type_ii_error_rate=0.0,
            fpr_lower_ci=lower_ci,
            fpr_upper_ci=upper_ci,
        )

    def calculate_roc_point(
        self,
        metrics: ValidationMetrics,
    ) -> Tuple[float, float]:
        """
        Calculate ROC curve point (FPR, TPR).
        
        ROC (Receiver Operating Characteristic) curves show
        the trade-off between sensitivity and specificity.
        
        Args:
            metrics: ValidationMetrics
        
        Returns:
            (false_positive_rate, true_positive_rate)
        """
        fpr = metrics.false_positive_rate
        tpr = metrics.sensitivity  # Same as True Positive Rate
        
        return (fpr, tpr)

    def compare_methods(
        self,
        method1_metrics: ValidationMetrics,
        method2_metrics: ValidationMetrics,
    ) -> Dict[str, Any]:
        """
        Compare validation metrics between two methods.
        
        Args:
            method1_metrics: Metrics for first method
            method2_metrics: Metrics for second method
        
        Returns:
            Comparison summary
        """
        comparison = {
            "method1": method1_metrics.method,
            "method2": method2_metrics.method,
            "sensitivity_diff": method1_metrics.sensitivity - method2_metrics.sensitivity,
            "specificity_diff": method1_metrics.specificity - method2_metrics.specificity,
            "fpr_diff": method1_metrics.false_positive_rate - method2_metrics.false_positive_rate,
            "fnr_diff": method1_metrics.false_negative_rate - method2_metrics.false_negative_rate,
            "accuracy_diff": method1_metrics.accuracy - method2_metrics.accuracy,
            "better_method": None,
        }
        
        # Determine better method (higher sensitivity + specificity)
        score1 = method1_metrics.sensitivity + method1_metrics.specificity
        score2 = method2_metrics.sensitivity + method2_metrics.specificity
        
        if score1 > score2:
            comparison["better_method"] = method1_metrics.method
        elif score2 > score1:
            comparison["better_method"] = method2_metrics.method
        else:
            comparison["better_method"] = "tie"
        
        return comparison

    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics."""
        if not self.validation_studies:
            return {
                "total_studies": 0,
                "average_accuracy": 0.0,
                "average_fpr": 0.0,
                "average_fnr": 0.0,
            }
        
        avg_accuracy = sum(s.accuracy for s in self.validation_studies) / len(self.validation_studies)
        avg_fpr = sum(s.false_positive_rate for s in self.validation_studies) / len(self.validation_studies)
        avg_fnr = sum(s.false_negative_rate for s in self.validation_studies) / len(self.validation_studies)
        
        return {
            "total_studies": self.total_studies,
            "average_accuracy": avg_accuracy,
            "average_fpr": avg_fpr,
            "average_fnr": avg_fnr,
        }


# Example usage
if __name__ == "__main__":
    print("=== ERROR ANALYSIS DEMO ===\n")
    
    analyzer = ErrorAnalyzer()
    
    # Scenario 1: DNA profiling validation
    print("=== SCENARIO 1: DNA Profiling Validation Study ===")
    print("Black box study: 200 samples (100 same source, 100 different)")
    print()
    
    dna_metrics = analyzer.calculate_metrics(
        study_id="DNA_VAL_2024",
        true_positives=98,  # Correct matches
        false_positives=1,  # False match
        true_negatives=99,  # Correct exclusions
        false_negatives=2,  # Missed matches
        method="DNA STR profiling",
        validation_level=ValidationLevel.GOLD_STANDARD,
    )
    
    print(f"Total samples: {dna_metrics.total_samples}")
    print(f"  Same source: {dna_metrics.total_same_source}")
    print(f"  Different source: {dna_metrics.total_different_source}")
    print(f"\nConfusion Matrix:")
    print(f"  True Positives: {dna_metrics.true_positives}")
    print(f"  False Positives: {dna_metrics.false_positives}")
    print(f"  True Negatives: {dna_metrics.true_negatives}")
    print(f"  False Negatives: {dna_metrics.false_negatives}")
    print(f"\nPerformance Metrics:")
    print(f"  Sensitivity (TPR): {dna_metrics.sensitivity:.4f} ({dna_metrics.sensitivity*100:.2f}%)")
    print(f"  Specificity (TNR): {dna_metrics.specificity:.4f} ({dna_metrics.specificity*100:.2f}%)")
    print(f"  PPV (Precision): {dna_metrics.positive_predictive_value:.4f}")
    print(f"  NPV: {dna_metrics.negative_predictive_value:.4f}")
    print(f"  Accuracy: {dna_metrics.accuracy:.4f} ({dna_metrics.accuracy*100:.2f}%)")
    print(f"\nError Rates:")
    print(f"  False Positive Rate: {dna_metrics.false_positive_rate:.4f} ({dna_metrics.false_positive_rate*100:.2f}%)")
    print(f"  False Negative Rate: {dna_metrics.false_negative_rate:.4f} ({dna_metrics.false_negative_rate*100:.2f}%)")
    
    # Scenario 2: Fingerprint examination
    print("\n\n=== SCENARIO 2: Fingerprint Examination Study ===")
    print("Proficiency testing: 150 comparisons")
    print()
    
    fingerprint_metrics = analyzer.calculate_metrics(
        study_id="PRINT_VAL_2024",
        true_positives=68,
        false_positives=3,
        true_negatives=72,
        false_negatives=5,
        inconclusives=2,
        method="Fingerprint ACE-V",
        validation_level=ValidationLevel.HIGH_QUALITY,
    )
    
    print(f"Sensitivity: {fingerprint_metrics.sensitivity:.4f}")
    print(f"Specificity: {fingerprint_metrics.specificity:.4f}")
    print(f"FPR: {fingerprint_metrics.false_positive_rate:.4f}")
    print(f"FNR: {fingerprint_metrics.false_negative_rate:.4f}")
    print(f"Accuracy: {fingerprint_metrics.accuracy:.4f}")
    print(f"Inconclusives: {fingerprint_metrics.inconclusives} ({fingerprint_metrics.inconclusives/fingerprint_metrics.total_samples*100:.1f}%)")
    
    # Scenario 3: Error rate confidence intervals
    print("\n\n=== SCENARIO 3: Error Rate Confidence Intervals ===")
    print("Observed: 5 errors in 200 tests")
    print()
    
    error_rate, lower_ci, upper_ci = analyzer.calculate_error_rate_ci(
        errors=5,
        total=200,
        confidence_level=0.95,
    )
    
    print(f"Error rate: {error_rate:.4f} ({error_rate*100:.2f}%)")
    print(f"95% CI: [{lower_ci:.4f}, {upper_ci:.4f}]")
    print(f"        [{lower_ci*100:.2f}%, {upper_ci*100:.2f}%]")
    
    # Scenario 4: Method comparison
    print("\n\n=== SCENARIO 4: Method Comparison ===")
    print("Comparing DNA vs Fingerprint performance")
    print()
    
    comparison = analyzer.compare_methods(dna_metrics, fingerprint_metrics)
    
    print(f"Method 1: {comparison['method1']}")
    print(f"Method 2: {comparison['method2']}")
    print(f"\nSensitivity difference: {comparison['sensitivity_diff']:+.4f}")
    print(f"Specificity difference: {comparison['specificity_diff']:+.4f}")
    print(f"FPR difference: {comparison['fpr_diff']:+.4f}")
    print(f"FNR difference: {comparison['fnr_diff']:+.4f}")
    print(f"Accuracy difference: {comparison['accuracy_diff']:+.4f}")
    print(f"\nBetter method: {comparison['better_method']}")
    
    # Scenario 5: ROC analysis
    print("\n\n=== SCENARIO 5: ROC Curve Points ===")
    
    dna_fpr, dna_tpr = analyzer.calculate_roc_point(dna_metrics)
    print(f"DNA STR: FPR={dna_fpr:.4f}, TPR={dna_tpr:.4f}")
    
    fp_fpr, fp_tpr = analyzer.calculate_roc_point(fingerprint_metrics)
    print(f"Fingerprint: FPR={fp_fpr:.4f}, TPR={fp_tpr:.4f}")
    
    print(f"\nCloser to (0,1) is better (perfect classifier at top-left)")
    
    # Scenario 6: Proficiency testing aggregation
    print("\n\n=== SCENARIO 6: Proficiency Testing Analysis ===")
    print("Aggregating 5 years of proficiency tests")
    print()
    
    # (errors, total_tests) for each year
    proficiency_data = [
        (2, 50),   # Year 1
        (1, 50),   # Year 2
        (3, 50),   # Year 3
        (2, 50),   # Year 4
        (1, 50),   # Year 5
    ]
    
    proficiency_errors = analyzer.estimate_proficiency_error_rate(
        proficiency_data,
        method="Bite mark analysis",
    )
    
    total_errors = sum(e for e, _ in proficiency_data)
    total_tests = sum(t for _, t in proficiency_data)
    
    print(f"Total tests: {total_tests}")
    print(f"Total errors: {total_errors}")
    print(f"Error rate: {proficiency_errors.false_positive_rate:.4f} ({proficiency_errors.false_positive_rate*100:.2f}%)")
    print(f"95% CI: [{proficiency_errors.fpr_lower_ci:.4f}, {proficiency_errors.fpr_upper_ci:.4f}]")
    
    # Statistics
    print("\n\n=== ANALYZER STATISTICS ===")
    stats = analyzer.get_statistics()
    print(f"Total studies: {stats['total_studies']}")
    print(f"Average accuracy: {stats['average_accuracy']:.4f}")
    print(f"Average FPR: {stats['average_fpr']:.4f}")
    print(f"Average FNR: {stats['average_fnr']:.4f}")

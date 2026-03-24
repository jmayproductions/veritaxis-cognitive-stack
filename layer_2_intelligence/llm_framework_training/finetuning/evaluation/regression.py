"""
Regression Detection - Prevent Model Degradation

Detects when fine-tuned models regress vs baseline:
- Per-metric regression analysis
- Distribution shift detection
- Edge case performance
- Failure mode analysis
"""

import numpy as np
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict
from scipy import stats


class RegressionSeverity(Enum):
    """Severity of detected regression"""
    NONE = "none"
    MINOR = "minor"  # <5% degradation
    MODERATE = "moderate"  # 5-10% degradation
    SEVERE = "severe"  # 10-20% degradation
    CRITICAL = "critical"  # >20% degradation


@dataclass
class MetricRegression:
    """Regression analysis for single metric"""
    metric_name: str
    
    # Values
    baseline_value: float
    candidate_value: float
    delta: float  # candidate - baseline
    delta_percent: float  # (delta / baseline) * 100
    
    # Statistical significance
    is_significant: bool
    p_value: float
    
    # Severity
    severity: RegressionSeverity
    
    # Distribution analysis
    baseline_distribution: Optional[List[float]] = None
    candidate_distribution: Optional[List[float]] = None
    distribution_shift: Optional[float] = None  # KL divergence
    
    def is_regression(self) -> bool:
        """Check if this is a regression (lower = worse)"""
        return self.delta < 0 and self.is_significant


@dataclass
class RegressionResult:
    """Complete regression detection result"""
    
    baseline_model_id: str
    candidate_model_id: str
    
    # Overall assessment
    has_regression: bool
    overall_severity: RegressionSeverity
    regression_score: float  # 0.0 (no regression) to 1.0 (critical)
    
    # Per-metric regressions
    metric_regressions: Dict[str, MetricRegression] = field(default_factory=dict)
    
    # Edge case analysis
    edge_case_failures: List[Dict[str, Any]] = field(default_factory=list)
    
    # Failure modes
    new_failure_modes: List[str] = field(default_factory=list)
    fixed_failure_modes: List[str] = field(default_factory=list)
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    
    def summary(self) -> str:
        """Human-readable summary"""
        status = "REGRESSION DETECTED" if self.has_regression else "NO REGRESSION"
        
        lines = [
            f"Regression Analysis: {status}",
            f"  Severity: {self.overall_severity.value.upper()}",
            f"  Score: {self.regression_score:.2%}",
            f"",
            f"Baseline: {self.baseline_model_id[:12]}",
            f"Candidate: {self.candidate_model_id[:12]}",
            f"",
            "Metric Changes:"
        ]
        
        for metric_name, regression in self.metric_regressions.items():
            symbol = "📉" if regression.is_regression() else "📈" if regression.delta > 0 else "➡️"
            lines.append(
                f"  {symbol} {metric_name}: {regression.baseline_value:.4f} → "
                f"{regression.candidate_value:.4f} ({regression.delta_percent:+.2f}%)"
            )
        
        if self.new_failure_modes:
            lines.append(f"\nNew failures: {len(self.new_failure_modes)}")
            for mode in self.new_failure_modes[:3]:
                lines.append(f"  • {mode}")
        
        if self.fixed_failure_modes:
            lines.append(f"\nFixed failures: {len(self.fixed_failure_modes)}")
        
        if self.recommendations:
            lines.append(f"\nRecommendations:")
            for rec in self.recommendations:
                lines.append(f"  • {rec}")
        
        return "\n".join(lines)


class RegressionDetector:
    """
    Detect model regressions by comparing to baseline.
    
    Comprehensive analysis:
    1. Aggregate metric comparison
    2. Per-sample performance tracking
    3. Edge case identification
    4. Distribution shift detection
    5. Failure mode analysis
    """
    
    def __init__(
        self,
        regression_threshold: float = 0.05,  # 5% regression triggers warning
        significance_level: float = 0.05,  # p-value threshold
        min_samples: int = 30  # Minimum for statistical tests
    ):
        self.regression_threshold = regression_threshold
        self.significance_level = significance_level
        self.min_samples = min_samples
    
    def detect(
        self,
        baseline_model_id: str,
        candidate_model_id: str,
        baseline_results: Dict[str, Any],
        candidate_results: Dict[str, Any],
        baseline_predictions: Optional[List[Dict]] = None,
        candidate_predictions: Optional[List[Dict]] = None
    ) -> RegressionResult:
        """
        Detect regressions between baseline and candidate models.
        
        Args:
            baseline_model_id: Baseline model identifier
            candidate_model_id: Candidate model identifier
            baseline_results: Baseline eval results with metrics
            candidate_results: Candidate eval results with metrics
            baseline_predictions: Optional per-sample predictions
            candidate_predictions: Optional per-sample predictions
            
        Returns:
            RegressionResult with detected regressions
        """
        result = RegressionResult(
            baseline_model_id=baseline_model_id,
            candidate_model_id=candidate_model_id,
            has_regression=False,
            overall_severity=RegressionSeverity.NONE,
            regression_score=0.0
        )
        
        # Analyze each metric
        baseline_metrics = baseline_results.get('metrics', {})
        candidate_metrics = candidate_results.get('metrics', {})
        
        for metric_name in baseline_metrics.keys():
            if metric_name not in candidate_metrics:
                continue
            
            metric_regression = self._analyze_metric(
                metric_name,
                baseline_metrics[metric_name],
                candidate_metrics[metric_name],
                baseline_results.get('per_sample_metrics', {}).get(metric_name),
                candidate_results.get('per_sample_metrics', {}).get(metric_name)
            )
            
            result.metric_regressions[metric_name] = metric_regression
            
            if metric_regression.is_regression():
                result.has_regression = True
        
        # Analyze per-sample changes
        if baseline_predictions and candidate_predictions:
            self._analyze_per_sample_changes(
                baseline_predictions,
                candidate_predictions,
                result
            )
        
        # Compute overall severity
        result.overall_severity = self._compute_overall_severity(result)
        result.regression_score = self._compute_regression_score(result)
        
        # Generate recommendations
        result.recommendations = self._generate_recommendations(result)
        
        return result
    
    def _analyze_metric(
        self,
        metric_name: str,
        baseline_value: float,
        candidate_value: float,
        baseline_samples: Optional[List[float]] = None,
        candidate_samples: Optional[List[float]] = None
    ) -> MetricRegression:
        """Analyze single metric for regression"""
        
        delta = candidate_value - baseline_value
        delta_percent = (delta / baseline_value * 100) if baseline_value != 0 else 0.0
        
        # Statistical significance test
        is_significant = False
        p_value = 1.0
        
        if baseline_samples and candidate_samples and len(baseline_samples) >= self.min_samples:
            # Paired t-test if samples are paired, otherwise independent
            if len(baseline_samples) == len(candidate_samples):
                # Paired t-test
                statistic, p_value = stats.ttest_rel(candidate_samples, baseline_samples)
            else:
                # Independent t-test
                statistic, p_value = stats.ttest_ind(candidate_samples, baseline_samples)
            
            is_significant = p_value < self.significance_level
        else:
            # For aggregate metrics, assume significant if change > threshold
            is_significant = abs(delta_percent) > self.regression_threshold * 100
        
        # Determine severity
        severity = self._classify_severity(delta_percent, is_significant)
        
        # Distribution shift (KL divergence)
        distribution_shift = None
        if baseline_samples and candidate_samples:
            distribution_shift = self._compute_distribution_shift(
                baseline_samples,
                candidate_samples
            )
        
        return MetricRegression(
            metric_name=metric_name,
            baseline_value=baseline_value,
            candidate_value=candidate_value,
            delta=delta,
            delta_percent=delta_percent,
            is_significant=is_significant,
            p_value=p_value,
            severity=severity,
            baseline_distribution=baseline_samples,
            candidate_distribution=candidate_samples,
            distribution_shift=distribution_shift
        )
    
    def _classify_severity(
        self,
        delta_percent: float,
        is_significant: bool
    ) -> RegressionSeverity:
        """Classify regression severity"""
        if not is_significant or delta_percent >= 0:
            return RegressionSeverity.NONE
        
        abs_delta = abs(delta_percent)
        
        if abs_delta < 5:
            return RegressionSeverity.MINOR
        elif abs_delta < 10:
            return RegressionSeverity.MODERATE
        elif abs_delta < 20:
            return RegressionSeverity.SEVERE
        else:
            return RegressionSeverity.CRITICAL
    
    def _compute_distribution_shift(
        self,
        baseline_samples: List[float],
        candidate_samples: List[float]
    ) -> float:
        """
        Compute distribution shift using KL divergence.
        
        Returns normalized shift score (0.0 to 1.0)
        """
        # Create histograms
        bins = 20
        min_val = min(min(baseline_samples), min(candidate_samples))
        max_val = max(max(baseline_samples), max(candidate_samples))
        
        baseline_hist, _ = np.histogram(baseline_samples, bins=bins, range=(min_val, max_val))
        candidate_hist, _ = np.histogram(candidate_samples, bins=bins, range=(min_val, max_val))
        
        # Normalize to probabilities
        baseline_prob = baseline_hist / (np.sum(baseline_hist) + 1e-10)
        candidate_prob = candidate_hist / (np.sum(candidate_hist) + 1e-10)
        
        # Add epsilon to avoid log(0)
        baseline_prob = baseline_prob + 1e-10
        candidate_prob = candidate_prob + 1e-10
        
        # KL divergence
        kl_div = np.sum(candidate_prob * np.log(candidate_prob / baseline_prob))
        
        # Normalize to [0, 1]
        normalized_shift = min(kl_div / 2.0, 1.0)
        
        return normalized_shift
    
    def _analyze_per_sample_changes(
        self,
        baseline_predictions: List[Dict],
        candidate_predictions: List[Dict],
        result: RegressionResult
    ):
        """Analyze per-sample performance changes"""
        
        # Build sample maps
        baseline_map = {p['id']: p for p in baseline_predictions}
        candidate_map = {p['id']: p for p in candidate_predictions}
        
        # Track samples that changed from correct to incorrect
        newly_failed = []
        newly_correct = []
        
        for sample_id in baseline_map.keys():
            if sample_id not in candidate_map:
                continue
            
            baseline_correct = baseline_map[sample_id].get('correct', False)
            candidate_correct = candidate_map[sample_id].get('correct', False)
            
            if baseline_correct and not candidate_correct:
                # Regression: was correct, now incorrect
                newly_failed.append({
                    'id': sample_id,
                    'baseline': baseline_map[sample_id],
                    'candidate': candidate_map[sample_id]
                })
            elif not baseline_correct and candidate_correct:
                # Improvement: was incorrect, now correct
                newly_correct.append(sample_id)
        
        # Identify edge cases (samples that consistently fail)
        edge_cases = []
        for sample_id in baseline_map.keys():
            if sample_id not in candidate_map:
                continue
            
            baseline_correct = baseline_map[sample_id].get('correct', False)
            candidate_correct = candidate_map[sample_id].get('correct', False)
            
            if not baseline_correct and not candidate_correct:
                # Failed in both models
                edge_cases.append({
                    'id': sample_id,
                    'difficulty': 'edge_case',
                    'baseline': baseline_map[sample_id],
                    'candidate': candidate_map[sample_id]
                })
        
        result.edge_case_failures = edge_cases
        
        # Categorize failure modes
        if newly_failed:
            failure_categories = self._categorize_failures(newly_failed)
            result.new_failure_modes = failure_categories
    
    def _categorize_failures(
        self,
        failed_samples: List[Dict]
    ) -> List[str]:
        """Categorize types of failures"""
        categories = []
        
        # Simple pattern-based categorization
        # In production, use more sophisticated analysis
        
        for sample in failed_samples[:10]:  # Limit to first 10
            candidate_output = sample['candidate'].get('prediction', '')
            expected_output = sample['candidate'].get('expected', '')
            
            if not candidate_output:
                categories.append("Empty/no response")
            elif len(candidate_output) < len(expected_output) / 2:
                categories.append("Truncated response")
            elif candidate_output == expected_output[:len(candidate_output)]:
                categories.append("Incomplete but correct prefix")
            else:
                categories.append("Incorrect reasoning")
        
        return list(set(categories))
    
    def _compute_overall_severity(
        self,
        result: RegressionResult
    ) -> RegressionSeverity:
        """Compute overall severity from all metric regressions"""
        if not result.metric_regressions:
            return RegressionSeverity.NONE
        
        severities = [r.severity for r in result.metric_regressions.values()]
        
        # Take worst severity
        severity_order = [
            RegressionSeverity.NONE,
            RegressionSeverity.MINOR,
            RegressionSeverity.MODERATE,
            RegressionSeverity.SEVERE,
            RegressionSeverity.CRITICAL
        ]
        
        for severity in reversed(severity_order):
            if severity in severities:
                return severity
        
        return RegressionSeverity.NONE
    
    def _compute_regression_score(
        self,
        result: RegressionResult
    ) -> float:
        """
        Compute overall regression score.
        
        Combines:
        - Number of regressed metrics
        - Severity of regressions
        - Edge case performance
        """
        if not result.metric_regressions:
            return 0.0
        
        # Count regressions by severity
        severity_weights = {
            RegressionSeverity.NONE: 0.0,
            RegressionSeverity.MINOR: 0.2,
            RegressionSeverity.MODERATE: 0.5,
            RegressionSeverity.SEVERE: 0.8,
            RegressionSeverity.CRITICAL: 1.0
        }
        
        regression_scores = [
            severity_weights[r.severity]
            for r in result.metric_regressions.values()
            if r.is_regression()
        ]
        
        if not regression_scores:
            return 0.0
        
        # Average severity-weighted score
        avg_score = np.mean(regression_scores)
        
        # Penalty for new failure modes
        failure_penalty = min(len(result.new_failure_modes) * 0.1, 0.3)
        
        overall_score = min(avg_score + failure_penalty, 1.0)
        
        return overall_score
    
    def _generate_recommendations(
        self,
        result: RegressionResult
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if not result.has_regression:
            recommendations.append("No significant regressions detected. Safe to promote.")
            return recommendations
        
        # Severity-based recommendations
        if result.overall_severity == RegressionSeverity.CRITICAL:
            recommendations.append(
                "CRITICAL REGRESSION: DO NOT PROMOTE. Retrain with adjusted hyperparameters."
            )
        elif result.overall_severity == RegressionSeverity.SEVERE:
            recommendations.append(
                "SEVERE REGRESSION: Investigate root cause before promotion."
            )
        elif result.overall_severity == RegressionSeverity.MODERATE:
            recommendations.append(
                "MODERATE REGRESSION: Consider trade-offs. May proceed with caution."
            )
        else:
            recommendations.append(
                "MINOR REGRESSION: Monitor in canary deployment."
            )
        
        # Metric-specific recommendations
        for metric_name, regression in result.metric_regressions.items():
            if regression.is_regression():
                if regression.severity in [RegressionSeverity.SEVERE, RegressionSeverity.CRITICAL]:
                    recommendations.append(
                        f"Fix {metric_name} regression (-{abs(regression.delta_percent):.1f}%)"
                    )
        
        # Failure mode recommendations
        if result.new_failure_modes:
            recommendations.append(
                f"Address {len(result.new_failure_modes)} new failure mode(s)"
            )
        
        # Edge case recommendations
        if len(result.edge_case_failures) > 10:
            recommendations.append(
                f"High edge case count ({len(result.edge_case_failures)}). "
                "Consider data augmentation."
            )
        
        return recommendations


def compare_models_regression(
    baseline_results: Dict[str, Any],
    candidate_results: Dict[str, Any],
    detector: Optional[RegressionDetector] = None
) -> RegressionResult:
    """
    Convenience function for regression detection.
    
    Args:
        baseline_results: Baseline eval results
        candidate_results: Candidate eval results
        detector: Optional custom detector
        
    Returns:
        RegressionResult
    """
    if detector is None:
        detector = RegressionDetector()
    
    return detector.detect(
        baseline_model_id=baseline_results.get('model_id', 'baseline'),
        candidate_model_id=candidate_results.get('model_id', 'candidate'),
        baseline_results=baseline_results,
        candidate_results=candidate_results,
        baseline_predictions=baseline_results.get('predictions'),
        candidate_predictions=candidate_results.get('predictions')
    )

"""
Module 170: Hypothesis Testing & Inference

Provides comprehensive hypothesis testing capabilities including:
- t-tests (one-sample, two-sample independent/paired)
- z-tests for proportions and means
- Confidence intervals
- Effect sizes (Cohen's d, Hedges' g)
- p-value calculations
"""

from typing import List, Union, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import math
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.intelligence.data_manipulation.data_structures import Series
from core.intelligence.statistical_analysis.descriptive_statistics import mean, std, variance
from core.intelligence.statistical_analysis.probability_distributions import norm


# ============================================================================
# ENUMERATIONS
# ============================================================================

class AlternativeHypothesis(Enum):
    """Alternative hypothesis type"""
    TWO_SIDED = "two-sided"  # H1: μ ≠ μ0
    LESS = "less"  # H1: μ < μ0
    GREATER = "greater"  # H1: μ > μ0


class TestType(Enum):
    """Type of statistical test"""
    T_TEST = "t-test"
    Z_TEST = "z-test"
    PAIRED_T_TEST = "paired t-test"
    PROPORTION_TEST = "proportion test"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class HypothesisTestResult:
    """Results from a hypothesis test"""
    test_type: TestType
    statistic: float
    p_value: float
    df: Optional[int]  # Degrees of freedom (for t-tests)
    alpha: float
    reject_null: bool
    ci_lower: Optional[float]
    ci_upper: Optional[float]
    alternative: AlternativeHypothesis


@dataclass
class EffectSize:
    """Effect size measures"""
    cohens_d: Optional[float] = None
    hedges_g: Optional[float] = None
    glass_delta: Optional[float] = None


# ============================================================================
# T-DISTRIBUTION FUNCTIONS
# ============================================================================

class TDistribution:
    """
    Student's t-distribution functions.
    
    Approximations for PDF, CDF, and quantile of t-distribution.
    """
    
    @staticmethod
    def pdf(t: float, df: int) -> float:
        """
        Probability density function of t-distribution.
        
        Args:
            t: t-value
            df: Degrees of freedom
            
        Returns:
            PDF value
        """
        from math import gamma as math_gamma, pi
        
        # PDF = Γ((df+1)/2) / (√(df*π) * Γ(df/2)) * (1 + t²/df)^(-(df+1)/2)
        
        try:
            numerator = math_gamma((df + 1) / 2)
            denominator = math.sqrt(df * pi) * math_gamma(df / 2)
            coefficient = numerator / denominator
            
            power_term = (1 + (t * t) / df) ** (-(df + 1) / 2)
            
            return coefficient * power_term
        except:
            return 0.0
    
    @staticmethod
    def cdf(t: float, df: int) -> float:
        """
        Cumulative distribution function of t-distribution.
        
        Uses incomplete beta function for exact calculation.
        
        Args:
            t: t-value
            df: Degrees of freedom
            
        Returns:
            CDF value (probability)
        """
        # For large df (>30), use normal approximation
        if df > 30:
            return norm(0, 1).cdf(t)
        
        # For smaller df, use incomplete beta function
        # P(T <= t) = 1/2 + sign(t) * (1/2) * I_x(df/2, 1/2)
        # where x = df / (df + t²) and I is the regularized incomplete beta
        
        if t == 0:
            return 0.5
        
        x = df / (df + t * t)
        
        # Calculate incomplete beta I_x(a, b)
        # This is the regularized incomplete beta function
        beta_val = TDistribution._incomplete_beta(x, df/2, 0.5)
        
        # Apply formula for t-distribution CDF
        if t > 0:
            p = 1 - 0.5 * beta_val
        else:
            p = 0.5 * beta_val
        
        # Clamp to [0, 1] to avoid numerical issues
        return max(0.0, min(1.0, p))
    
    @staticmethod
    def quantile(p: float, df: int, alpha: float = 0.05) -> float:
        """
        Quantile function (inverse CDF) for t-distribution.
        
        Args:
            p: Probability level
            df: Degrees of freedom
            alpha: Significance level
            
        Returns:
            t-value
        """
        # For large df, use normal approximation
        if df > 30:
            return norm(0, 1).quantile(p)
        
        # Critical values approximation using iterative method
        # Start with normal approximation
        t = norm(0, 1).quantile(p)
        
        # Refine using Newton-Raphson
        for _ in range(10):
            cdf_val = TDistribution.cdf(t, df)
            pdf_val = TDistribution.pdf(t, df)
            
            if abs(pdf_val) < 1e-10:
                break
                
            t = t - (cdf_val - p) / pdf_val
        
        return t
    
    @staticmethod
    def _incomplete_beta(x: float, a: float, b: float) -> float:
        """
        Regularized incomplete beta function approximation.
        
        Returns I_x(a,b) = B_x(a,b) / B(a,b)
        where B_x(a,b) is incomplete beta and B(a,b) is complete beta.
        
        Uses continued fraction expansion for better accuracy.
        """
        if x <= 0:
            return 0.0
        if x >= 1:
            return 1.0
        
        # Use symmetry relation if x > 0.5
        if x > 0.5:
            return 1.0 - TDistribution._incomplete_beta(1 - x, b, a)
        
        # Calculate log of beta function normalization factor
        # ln B(a,b) = ln Γ(a) + ln Γ(b) - ln Γ(a+b)
        from math import gamma as math_gamma, log, exp
        
        try:
            ln_beta = log(math_gamma(a)) + log(math_gamma(b)) - log(math_gamma(a + b))
            
            # Calculate x^a * (1-x)^b / B(a,b)
            ln_prefix = a * log(x) + b * log(1 - x) - ln_beta
            prefix = exp(ln_prefix)
            
            # Use continued fraction for efficiency
            # Lentz's algorithm for continued fraction
            eps = 1e-10
            tiny = 1e-30
            
            # Continued fraction coefficients
            qab = a + b
            qap = a + 1
            qam = a - 1
            c = 1.0
            d = 1.0 - qab * x / qap
            
            if abs(d) < tiny:
                d = tiny
            d = 1.0 / d
            h = d
            
            for m in range(1, 100):
                m2 = 2 * m
                aa = m * (b - m) * x / ((qam + m2) * (a + m2))
                d = 1.0 + aa * d
                if abs(d) < tiny:
                    d = tiny
                c = 1.0 + aa / c
                if abs(c) < tiny:
                    c = tiny
                d = 1.0 / d
                h *= d * c
                
                aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
                d = 1.0 + aa * d
                if abs(d) < tiny:
                    d = tiny
                c = 1.0 + aa / c
                if abs(c) < tiny:
                    c = tiny
                d = 1.0 / d
                delta = d * c
                h *= delta
                
                if abs(delta - 1.0) < eps:
                    break
            
            return prefix * h / a
        except:
            # Fallback to simple approximation
            result = 0.0
            term = x ** a
            
            for n in range(50):
                result += term / (a + n)
                term *= x * (a + b + n) / (a + n + 1)
                if abs(term) < 1e-10:
                    break
            
            return result


# ============================================================================
# T-TESTS
# ============================================================================

class TTest:
    """
    T-tests for comparing means.
    """
    
    @staticmethod
    def one_sample(
        data: Union[List[float], Series],
        population_mean: float,
        alternative: AlternativeHypothesis = AlternativeHypothesis.TWO_SIDED,
        alpha: float = 0.05
    ) -> HypothesisTestResult:
        """
        One-sample t-test.
        
        Tests whether sample mean differs from population mean.
        
        Args:
            data: Sample data
            population_mean: Hypothesized population mean
            alternative: Alternative hypothesis
            alpha: Significance level
            
        Returns:
            Test results
        """
        values = data.values if isinstance(data, Series) else data
        n = len(values)
        
        # Calculate statistics
        sample_mean = mean(values)
        sample_std = std(values, ddof=1)  # Sample standard deviation
        
        # Handle zero variance case
        if sample_std == 0:
            # If std is 0, all values are identical
            if abs(sample_mean - population_mean) < 1e-10:
                # Sample mean equals population mean - fail to reject
                return HypothesisTestResult(
                    test_type=TestType.T_TEST,
                    statistic=0.0,
                    p_value=1.0,
                    df=n - 1,
                    alpha=alpha,
                    reject_null=False,
                    ci_lower=sample_mean,
                    ci_upper=sample_mean,
                    alternative=alternative
                )
            else:
                # Sample mean differs from population mean - reject
                return HypothesisTestResult(
                    test_type=TestType.T_TEST,
                    statistic=float('inf') if sample_mean > population_mean else float('-inf'),
                    p_value=0.0,
                    df=n - 1,
                    alpha=alpha,
                    reject_null=True,
                    ci_lower=sample_mean,
                    ci_upper=sample_mean,
                    alternative=alternative
                )
        
        # Calculate t-statistic
        se = sample_std / math.sqrt(n)
        t_stat = (sample_mean - population_mean) / se
        
        # Degrees of freedom
        df = n - 1
        
        # Calculate p-value based on alternative hypothesis
        if alternative == AlternativeHypothesis.TWO_SIDED:
            p_value = 2 * (1 - TDistribution.cdf(abs(t_stat), df))
        elif alternative == AlternativeHypothesis.GREATER:
            p_value = 1 - TDistribution.cdf(t_stat, df)
        else:  # LESS
            p_value = TDistribution.cdf(t_stat, df)
        
        # Confidence interval
        t_critical = TDistribution.quantile(1 - alpha/2, df)
        margin = t_critical * se
        ci_lower = sample_mean - margin
        ci_upper = sample_mean + margin
        
        return HypothesisTestResult(
            test_type=TestType.T_TEST,
            statistic=t_stat,
            p_value=p_value,
            df=df,
            alpha=alpha,
            reject_null=p_value < alpha,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            alternative=alternative
        )
    
    @staticmethod
    def two_sample_independent(
        data1: Union[List[float], Series],
        data2: Union[List[float], Series],
        equal_var: bool = True,
        alternative: AlternativeHypothesis = AlternativeHypothesis.TWO_SIDED,
        alpha: float = 0.05
    ) -> Tuple[HypothesisTestResult, EffectSize]:
        """
        Two-sample independent t-test.
        
        Tests whether two independent samples have different means.
        
        Args:
            data1: First sample
            data2: Second sample
            equal_var: Assume equal variances (pooled t-test vs Welch's t-test)
            alternative: Alternative hypothesis
            alpha: Significance level
            
        Returns:
            Tuple of (test results, effect size)
        """
        values1 = data1.values if isinstance(data1, Series) else data1
        values2 = data2.values if isinstance(data2, Series) else data2
        
        n1 = len(values1)
        n2 = len(values2)
        
        mean1 = mean(values1)
        mean2 = mean(values2)
        var1 = variance(values1, ddof=1)
        var2 = variance(values2, ddof=1)
        std1 = math.sqrt(var1)
        std2 = math.sqrt(var2)
        
        if equal_var:
            # Pooled t-test (Student's t-test)
            # Pooled variance
            pooled_var = ((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2)
            pooled_std = math.sqrt(pooled_var)
            
            # Standard error
            se = pooled_std * math.sqrt(1/n1 + 1/n2)
            
            # t-statistic
            t_stat = (mean1 - mean2) / se
            
            # Degrees of freedom
            df = n1 + n2 - 2
        else:
            # Welch's t-test (unequal variances)
            se = math.sqrt(var1/n1 + var2/n2)
            t_stat = (mean1 - mean2) / se
            
            # Welch-Satterthwaite degrees of freedom
            numerator = (var1/n1 + var2/n2) ** 2
            denominator = (var1/n1)**2 / (n1 - 1) + (var2/n2)**2 / (n2 - 1)
            df = int(numerator / denominator)
        
        # Calculate p-value
        if alternative == AlternativeHypothesis.TWO_SIDED:
            p_value = 2 * (1 - TDistribution.cdf(abs(t_stat), df))
        elif alternative == AlternativeHypothesis.GREATER:
            p_value = 1 - TDistribution.cdf(t_stat, df)
        else:  # LESS
            p_value = TDistribution.cdf(t_stat, df)
        
        # Confidence interval
        t_critical = TDistribution.quantile(1 - alpha/2, df)
        margin = t_critical * se
        mean_diff = mean1 - mean2
        ci_lower = mean_diff - margin
        ci_upper = mean_diff + margin
        
        # Effect sizes
        if equal_var:
            pooled_std = math.sqrt(pooled_var)
            cohens_d = (mean1 - mean2) / pooled_std
            
            # Hedges' g correction for small samples
            correction = 1 - 3 / (4 * (n1 + n2) - 9)
            hedges_g = cohens_d * correction
        else:
            cohens_d = (mean1 - mean2) / math.sqrt((var1 + var2) / 2)
            hedges_g = None
        
        effect_size = EffectSize(cohens_d=cohens_d, hedges_g=hedges_g)
        
        result = HypothesisTestResult(
            test_type=TestType.T_TEST,
            statistic=t_stat,
            p_value=p_value,
            df=df,
            alpha=alpha,
            reject_null=p_value < alpha,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            alternative=alternative
        )
        
        return result, effect_size
    
    @staticmethod
    def paired(
        data1: Union[List[float], Series],
        data2: Union[List[float], Series],
        alternative: AlternativeHypothesis = AlternativeHypothesis.TWO_SIDED,
        alpha: float = 0.05
    ) -> Tuple[HypothesisTestResult, EffectSize]:
        """
        Paired t-test.
        
        Tests whether paired samples have different means.
        
        Args:
            data1: First set of measurements
            data2: Second set of measurements (paired with data1)
            alternative: Alternative hypothesis
            alpha: Significance level
            
        Returns:
            Tuple of (test results, effect size)
        """
        values1 = data1.values if isinstance(data1, Series) else data1
        values2 = data2.values if isinstance(data2, Series) else data2
        
        if len(values1) != len(values2):
            raise ValueError("Paired samples must have equal length")
        
        # Calculate differences
        differences = [v1 - v2 for v1, v2 in zip(values1, values2)]
        
        # Perform one-sample t-test on differences
        result = TTest.one_sample(differences, 0, alternative, alpha)
        result.test_type = TestType.PAIRED_T_TEST
        
        # Effect size (Cohen's d for paired samples)
        mean_diff = mean(differences)
        std_diff = std(differences, ddof=1)
        cohens_d = mean_diff / std_diff if std_diff > 0 else 0.0
        
        effect_size = EffectSize(cohens_d=cohens_d)
        
        return result, effect_size


# ============================================================================
# Z-TESTS
# ============================================================================

class ZTest:
    """
    Z-tests for large samples or known population variance.
    """
    
    @staticmethod
    def one_sample(
        data: Union[List[float], Series],
        population_mean: float,
        population_std: float,
        alternative: AlternativeHypothesis = AlternativeHypothesis.TWO_SIDED,
        alpha: float = 0.05
    ) -> HypothesisTestResult:
        """
        One-sample z-test.
        
        Tests whether sample mean differs from population mean
        when population standard deviation is known.
        
        Args:
            data: Sample data
            population_mean: Hypothesized population mean
            population_std: Known population standard deviation
            alternative: Alternative hypothesis
            alpha: Significance level
            
        Returns:
            Test results
        """
        values = data.values if isinstance(data, Series) else data
        n = len(values)
        
        sample_mean = mean(values)
        se = population_std / math.sqrt(n)
        
        # Calculate z-statistic
        z_stat = (sample_mean - population_mean) / se
        
        # Calculate p-value
        dist = norm(0, 1)
        if alternative == AlternativeHypothesis.TWO_SIDED:
            p_value = 2 * (1 - dist.cdf(abs(z_stat)))
        elif alternative == AlternativeHypothesis.GREATER:
            p_value = 1 - dist.cdf(z_stat)
        else:  # LESS
            p_value = dist.cdf(z_stat)
        
        # Confidence interval
        z_critical = dist.quantile(1 - alpha/2)
        margin = z_critical * se
        ci_lower = sample_mean - margin
        ci_upper = sample_mean + margin
        
        return HypothesisTestResult(
            test_type=TestType.Z_TEST,
            statistic=z_stat,
            p_value=p_value,
            df=None,
            alpha=alpha,
            reject_null=p_value < alpha,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            alternative=alternative
        )
    
    @staticmethod
    def proportion(
        successes: int,
        n: int,
        hypothesized_p: float,
        alternative: AlternativeHypothesis = AlternativeHypothesis.TWO_SIDED,
        alpha: float = 0.05
    ) -> HypothesisTestResult:
        """
        One-sample z-test for proportions.
        
        Tests whether sample proportion differs from hypothesized proportion.
        
        Args:
            successes: Number of successes
            n: Sample size
            hypothesized_p: Hypothesized population proportion
            alternative: Alternative hypothesis
            alpha: Significance level
            
        Returns:
            Test results
        """
        # Sample proportion
        p_hat = successes / n
        
        # Standard error under null hypothesis
        se = math.sqrt(hypothesized_p * (1 - hypothesized_p) / n)
        
        # z-statistic
        z_stat = (p_hat - hypothesized_p) / se
        
        # Calculate p-value
        dist = norm(0, 1)
        if alternative == AlternativeHypothesis.TWO_SIDED:
            p_value = 2 * (1 - dist.cdf(abs(z_stat)))
        elif alternative == AlternativeHypothesis.GREATER:
            p_value = 1 - dist.cdf(z_stat)
        else:  # LESS
            p_value = dist.cdf(z_stat)
        
        # Confidence interval (using sample proportion for SE)
        se_ci = math.sqrt(p_hat * (1 - p_hat) / n)
        z_critical = dist.quantile(1 - alpha/2)
        margin = z_critical * se_ci
        ci_lower = max(0, p_hat - margin)
        ci_upper = min(1, p_hat + margin)
        
        return HypothesisTestResult(
            test_type=TestType.PROPORTION_TEST,
            statistic=z_stat,
            p_value=p_value,
            df=None,
            alpha=alpha,
            reject_null=p_value < alpha,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            alternative=alternative
        )


# ============================================================================
# CONFIDENCE INTERVALS
# ============================================================================

class ConfidenceInterval:
    """
    Confidence interval calculations.
    """
    
    @staticmethod
    def mean_t(
        data: Union[List[float], Series],
        confidence_level: float = 0.95
    ) -> Tuple[float, float]:
        """
        Confidence interval for mean using t-distribution.
        
        Args:
            data: Sample data
            confidence_level: Confidence level (e.g., 0.95 for 95%)
            
        Returns:
            Tuple of (lower bound, upper bound)
        """
        values = data.values if isinstance(data, Series) else data
        n = len(values)
        
        sample_mean = mean(values)
        sample_std = std(values, ddof=1)
        se = sample_std / math.sqrt(n)
        
        alpha = 1 - confidence_level
        df = n - 1
        t_critical = TDistribution.quantile(1 - alpha/2, df)
        
        margin = t_critical * se
        
        return (sample_mean - margin, sample_mean + margin)
    
    @staticmethod
    def mean_z(
        data: Union[List[float], Series],
        population_std: float,
        confidence_level: float = 0.95
    ) -> Tuple[float, float]:
        """
        Confidence interval for mean using z-distribution.
        
        Args:
            data: Sample data
            population_std: Known population standard deviation
            confidence_level: Confidence level
            
        Returns:
            Tuple of (lower bound, upper bound)
        """
        values = data.values if isinstance(data, Series) else data
        n = len(values)
        
        sample_mean = mean(values)
        se = population_std / math.sqrt(n)
        
        alpha = 1 - confidence_level
        z_critical = norm(0, 1).quantile(1 - alpha/2)
        
        margin = z_critical * se
        
        return (sample_mean - margin, sample_mean + margin)
    
    @staticmethod
    def proportion(
        successes: int,
        n: int,
        confidence_level: float = 0.95
    ) -> Tuple[float, float]:
        """
        Confidence interval for proportion.
        
        Args:
            successes: Number of successes
            n: Sample size
            confidence_level: Confidence level
            
        Returns:
            Tuple of (lower bound, upper bound)
        """
        p_hat = successes / n
        se = math.sqrt(p_hat * (1 - p_hat) / n)
        
        alpha = 1 - confidence_level
        z_critical = norm(0, 1).quantile(1 - alpha/2)
        
        margin = z_critical * se
        
        lower = max(0, p_hat - margin)
        upper = min(1, p_hat + margin)
        
        return (lower, upper)


# ============================================================================
# EFFECT SIZE CALCULATIONS
# ============================================================================

class EffectSizeCalculator:
    """
    Calculate effect size measures.
    """
    
    @staticmethod
    def cohens_d(
        data1: Union[List[float], Series],
        data2: Union[List[float], Series],
        pooled: bool = True
    ) -> float:
        """
        Calculate Cohen's d effect size.
        
        Args:
            data1: First sample
            data2: Second sample
            pooled: Use pooled standard deviation
            
        Returns:
            Cohen's d value
        """
        values1 = data1.values if isinstance(data1, Series) else data1
        values2 = data2.values if isinstance(data2, Series) else data2
        
        mean1 = mean(values1)
        mean2 = mean(values2)
        
        if pooled:
            n1 = len(values1)
            n2 = len(values2)
            var1 = variance(values1, ddof=1)
            var2 = variance(values2, ddof=1)
            
            pooled_var = ((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2)
            pooled_std = math.sqrt(pooled_var)
            
            return (mean1 - mean2) / pooled_std
        else:
            std1 = std(values1, ddof=1)
            std2 = std(values2, ddof=1)
            combined_std = math.sqrt((std1**2 + std2**2) / 2)
            
            return (mean1 - mean2) / combined_std
    
    @staticmethod
    def interpret_cohens_d(d: float) -> str:
        """
        Interpret Cohen's d effect size.
        
        Args:
            d: Cohen's d value
            
        Returns:
            Interpretation string
        """
        abs_d = abs(d)
        
        if abs_d < 0.2:
            return "negligible"
        elif abs_d < 0.5:
            return "small"
        elif abs_d < 0.8:
            return "medium"
        else:
            return "large"


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def ttest_1samp(
    data: Union[List[float], Series],
    population_mean: float,
    alpha: float = 0.05
) -> HypothesisTestResult:
    """
    One-sample t-test (helper function).
    
    Args:
        data: Sample data
        population_mean: Hypothesized population mean
        alpha: Significance level
        
    Returns:
        Test results
    """
    return TTest.one_sample(data, population_mean, alpha=alpha)


def ttest_ind(
    data1: Union[List[float], Series],
    data2: Union[List[float], Series],
    equal_var: bool = True,
    alpha: float = 0.05
) -> Tuple[HypothesisTestResult, EffectSize]:
    """
    Two-sample independent t-test (helper function).
    
    Args:
        data1: First sample
        data2: Second sample
        equal_var: Assume equal variances
        alpha: Significance level
        
    Returns:
        Tuple of (test results, effect size)
    """
    return TTest.two_sample_independent(data1, data2, equal_var, alpha=alpha)


def ttest_rel(
    data1: Union[List[float], Series],
    data2: Union[List[float], Series],
    alpha: float = 0.05
) -> Tuple[HypothesisTestResult, EffectSize]:
    """
    Paired t-test (helper function).
    
    Args:
        data1: First set of measurements
        data2: Second set of measurements
        alpha: Significance level
        
    Returns:
        Tuple of (test results, effect size)
    """
    return TTest.paired(data1, data2, alpha=alpha)

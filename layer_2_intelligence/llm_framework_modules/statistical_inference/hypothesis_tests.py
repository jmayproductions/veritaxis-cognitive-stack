"""
Hypothesis Testing Module
==========================

Comprehensive hypothesis testing framework.

⚠️  PRODUCTION WARNING ⚠️
This module contains interface definitions only. All test methods raise NotImplementedError.
To use hypothesis testing, install scipy:
    pip install scipy statsmodels
Then use scipy.stats functions directly (ttest_ind, chi2_contingency, f_oneway, etc.)

This module may be deprecated in future versions.
"""

import warnings
from enum import Enum
from typing import Any, Optional, Tuple
from dataclasses import dataclass

# Issue deprecation warning on import
warnings.warn(
    "statistical_inference.hypothesis_tests module is not implemented. "
    "All methods raise NotImplementedError. "
    "Use scipy.stats functions instead.",
    DeprecationWarning,
    stacklevel=2
)


class NullHypothesis(Enum):
    """Types of null hypotheses"""
    EQUAL = "equal"  # H0: μ1 = μ2
    LESS_OR_EQUAL = "less_or_equal"  # H0: μ1 <= μ2
    GREATER_OR_EQUAL = "greater_or_equal"  # H0: μ1 >= μ2
    INDEPENDENCE = "independence"  # H0: variables are independent
    GOODNESS_OF_FIT = "goodness_of_fit"  # H0: data follows distribution


class AlternativeHypothesis(Enum):
    """Types of alternative hypotheses"""
    NOT_EQUAL = "not_equal"  # Ha: μ1 != μ2 (two-tailed)
    LESS = "less"  # Ha: μ1 < μ2 (one-tailed)
    GREATER = "greater"  # Ha: μ1 > μ2 (one-tailed)
    DEPENDENCE = "dependence"  # Ha: variables are dependent
    DIFFERENT_DISTRIBUTION = "different_distribution"


@dataclass
class PValue:
    """p-value from hypothesis test"""
    value: float
    interpretation: str = ""
    
    def __post_init__(self):
        if not self.interpretation:
            if self.value < 0.001:
                self.interpretation = "Very strong evidence against H0"
            elif self.value < 0.01:
                self.interpretation = "Strong evidence against H0"
            elif self.value < 0.05:
                self.interpretation = "Moderate evidence against H0"
            elif self.value < 0.10:
                self.interpretation = "Weak evidence against H0"
            else:
                self.interpretation = "Insufficient evidence against H0"
    
    def is_significant(self, alpha: float = 0.05) -> bool:
        """Check if result is statistically significant"""
        return self.value < alpha


@dataclass
class SignificanceLevel:
    """Significance level (alpha) for hypothesis test"""
    alpha: float = 0.05
    
    @property
    def confidence_level(self) -> float:
        """Corresponding confidence level"""
        return 1 - self.alpha


@dataclass
class TestStatistic:
    """Test statistic from hypothesis test"""
    value: float
    statistic_type: str  # 't', 'z', 'chi2', 'F'
    degrees_of_freedom: Optional[Tuple[int, ...]] = None


@dataclass
class CriticalValue:
    """Critical value for hypothesis test"""
    value: float
    alpha: float
    tails: int = 2  # 1 or 2


class HypothesisTest:
    """Base class for hypothesis tests"""
    
    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha
        self.result = None
        
    def test(self, *args, **kwargs) -> Tuple[TestStatistic, PValue]:
        """Run hypothesis test"""
        raise NotImplementedError(
            "Hypothesis test implementation required. "
            "Subclass must override this method or use scipy.stats functions"
        )
        
    def interpret_result(self, p_value: PValue) -> str:
        """Interpret test result"""
        if p_value.is_significant(self.alpha):
            return f"Reject H0 (p={p_value.value:.4f} < {self.alpha})"
        else:
            return f"Fail to reject H0 (p={p_value.value:.4f} >= {self.alpha})"


class TTest(HypothesisTest):
    """T-test for comparing means"""
    
    def __init__(self, alpha: float = 0.05, alternative: str = "two-sided"):
        super().__init__(alpha)
        self.alternative = alternative


class OneSampleTTest(TTest):
    """One-sample t-test"""
    
    def test(self, sample: list, mu0: float) -> Tuple[TestStatistic, PValue]:
        """Test if sample mean equals population mean"""
        raise NotImplementedError(
            "One-sample t-test not implemented. "
            "Use scipy.stats.ttest_1samp(sample, popmean=mu0)"
        )


class TwoSampleTTest(TTest):
    """Two-sample t-test"""
    
    def __init__(self, alpha: float = 0.05, equal_var: bool = True, alternative: str = "two-sided"):
        super().__init__(alpha, alternative)
        self.equal_var = equal_var
        
    def test(self, sample1: list, sample2: list) -> Tuple[TestStatistic, PValue]:
        """Test if two sample means are equal"""
        raise NotImplementedError(
            "Two-sample t-test not implemented. "
            "Use scipy.stats.ttest_ind(sample1, sample2, equal_var=self.equal_var)"
        )


class PairedTTest(TTest):
    """Paired t-test for dependent samples"""
    
    def test(self, before: list, after: list) -> Tuple[TestStatistic, PValue]:
        """Test if paired samples have equal means"""
        raise NotImplementedError(
            "Paired t-test not implemented. "
            "Use scipy.stats.ttest_rel(before, after)"
        )


class ChiSquareTest(HypothesisTest):
    """Chi-square test"""
    pass


class GoodnessOfFit(ChiSquareTest):
    """Chi-square goodness-of-fit test"""
    
    def test(self, observed: list, expected: list) -> Tuple[TestStatistic, PValue]:
        """Test if observed frequencies match expected"""
        raise NotImplementedError(
            "Chi-square goodness-of-fit test not implemented. "
            "Use scipy.stats.chisquare(f_obs=observed, f_exp=expected)"
        )


class TestOfIndependence(ChiSquareTest):
    """Chi-square test of independence"""
    
    def test(self, contingency_table: list) -> Tuple[TestStatistic, PValue]:
        """Test if two categorical variables are independent"""
        raise NotImplementedError(
            "Chi-square independence test not implemented. "
            "Use scipy.stats.chi2_contingency(contingency_table)"
        )


class ANOVA(HypothesisTest):
    """Analysis of Variance (ANOVA)"""
    pass


class OneWayANOVA(ANOVA):
    """One-way ANOVA"""
    
    def test(self, *groups) -> Tuple[TestStatistic, PValue]:
        """Test if multiple group means are equal"""
        raise NotImplementedError(
            "One-way ANOVA not implemented. "
            "Use scipy.stats.f_oneway(*groups)"
        )


class TwoWayANOVA(ANOVA):
    """Two-way ANOVA"""
    
    def test(self, data, factor1, factor2, interaction=True) -> dict:
        """Test main effects and interaction"""
        raise NotImplementedError(
            "Two-way ANOVA not implemented. "
            "Use statsmodels.formula.api.ols with ANOVA table"
        )


class KruskalWallis(HypothesisTest):
    """Kruskal-Wallis H-test (non-parametric alternative to ANOVA)"""
    
    def test(self, *groups) -> Tuple[TestStatistic, PValue]:
        """Test if samples come from same distribution"""
        raise NotImplementedError(
            "Kruskal-Wallis test not implemented. "
            "Use scipy.stats.kruskal(*groups)"
        )


class MannWhitneyU(HypothesisTest):
    """Mann-Whitney U test (non-parametric alternative to t-test)"""
    
    def test(self, sample1: list, sample2: list) -> Tuple[TestStatistic, PValue]:
        """Test if two samples have same distribution"""
        raise NotImplementedError(
            "Mann-Whitney U test not implemented. "
            "Use scipy.stats.mannwhitneyu(sample1, sample2)"
        )


class WilcoxonSignedRank(HypothesisTest):
    """Wilcoxon signed-rank test (non-parametric paired test)"""
    
    def test(self, sample1: list, sample2: list) -> Tuple[TestStatistic, PValue]:
        """Test if paired samples have same distribution"""
        raise NotImplementedError(
            "Wilcoxon signed-rank test not implemented. "
            "Use scipy.stats.wilcoxon(sample1, sample2)"
        )

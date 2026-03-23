"""
Effect Size Module
==================

Measures of effect size and practical significance.
"""

from enum import Enum
from typing import Optional
from dataclasses import dataclass


class EffectSize(Enum):
    """Types of effect size measures"""
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    VERY_LARGE = "very_large"


@dataclass
class CohensD:
    """
    Cohen's d - standardized mean difference.
    
    Rules of thumb:
    - Small: d = 0.2
    - Medium: d = 0.5
    - Large: d = 0.8
    """
    value: float
    
    @property
    def magnitude(self) -> EffectSize:
        """Interpret magnitude of effect"""
        abs_d = abs(self.value)
        if abs_d < 0.2:
            return EffectSize.SMALL
        elif abs_d < 0.5:
            return EffectSize.SMALL
        elif abs_d < 0.8:
            return EffectSize.MEDIUM
        else:
            return EffectSize.LARGE
    
    @staticmethod
    def compute(mean1: float, mean2: float, pooled_std: float) -> 'CohensD':
        """Compute Cohen's d"""
        d = (mean1 - mean2) / pooled_std
        return CohensD(value=d)


@dataclass
class HedgesG:
    """
    Hedges' g - bias-corrected standardized mean difference.
    
    Similar to Cohen's d but with correction for small samples.
    """
    value: float
    n1: int
    n2: int
    
    @property
    def correction_factor(self) -> float:
        """Compute correction factor"""
        n = self.n1 + self.n2
        return 1 - (3 / (4 * n - 9))
    
    @staticmethod
    def from_cohens_d(cohens_d: float, n1: int, n2: int) -> 'HedgesG':
        """Convert Cohen's d to Hedges' g"""
        n = n1 + n2
        correction = 1 - (3 / (4 * n - 9))
        return HedgesG(value=cohens_d * correction, n1=n1, n2=n2)


@dataclass
class GlasssDelta:
    """
    Glass's Δ - standardized mean difference using control group SD.
    
    Useful when group variances are different.
    """
    value: float
    
    @staticmethod
    def compute(mean_treatment: float, mean_control: float, sd_control: float) -> 'GlasssDelta':
        """Compute Glass's delta"""
        delta = (mean_treatment - mean_control) / sd_control
        return GlasssDelta(value=delta)


@dataclass
class CorrelationCoefficient:
    """
    Correlation coefficient (Pearson's r).
    
    Rules of thumb:
    - Small: r = 0.1
    - Medium: r = 0.3
    - Large: r = 0.5
    """
    value: float
    
    @property
    def magnitude(self) -> EffectSize:
        """Interpret magnitude of correlation"""
        abs_r = abs(self.value)
        if abs_r < 0.1:
            return EffectSize.SMALL
        elif abs_r < 0.3:
            return EffectSize.SMALL
        elif abs_r < 0.5:
            return EffectSize.MEDIUM
        else:
            return EffectSize.LARGE
    
    @property
    def r_squared(self) -> float:
        """Coefficient of determination"""
        return self.value ** 2


@dataclass
class OddsRatio:
    """
    Odds ratio for 2x2 contingency tables.
    
    OR = (a/b) / (c/d) = (a*d) / (b*c)
    """
    value: float
    
    @property
    def interpretation(self) -> str:
        """Interpret odds ratio"""
        if self.value > 1:
            return f"Odds are {self.value:.2f}x higher in group 1"
        elif self.value < 1:
            return f"Odds are {1/self.value:.2f}x lower in group 1"
        else:
            return "No difference in odds"
    
    @staticmethod
    def compute(a: int, b: int, c: int, d: int) -> 'OddsRatio':
        """
        Compute odds ratio from 2x2 table.
        
        Args:
            a: Group1 + Outcome+
            b: Group1 + Outcome-
            c: Group2 + Outcome+
            d: Group2 + Outcome-
        """
        or_value = (a * d) / (b * c) if b * c > 0 else float('inf')
        return OddsRatio(value=or_value)


@dataclass
class RiskRatio:
    """
    Risk ratio (relative risk) for comparing proportions.
    
    RR = (a/(a+b)) / (c/(c+d))
    """
    value: float
    
    @property
    def interpretation(self) -> str:
        """Interpret risk ratio"""
        if self.value > 1:
            return f"Risk is {self.value:.2f}x higher in group 1"
        elif self.value < 1:
            return f"Risk is {1/self.value:.2f}x lower in group 1"
        else:
            return "No difference in risk"
    
    @staticmethod
    def compute(a: int, b: int, c: int, d: int) -> 'RiskRatio':
        """Compute risk ratio from 2x2 table"""
        risk1 = a / (a + b)
        risk2 = c / (c + d)
        rr = risk1 / risk2 if risk2 > 0 else float('inf')
        return RiskRatio(value=rr)


@dataclass
class R2Coefficient:
    """
    R-squared (coefficient of determination).
    
    Proportion of variance explained by the model.
    """
    value: float
    adjusted: bool = False
    
    @property
    def interpretation(self) -> str:
        """Interpret R-squared"""
        pct = self.value * 100
        adj_str = "Adjusted " if self.adjusted else ""
        return f"{adj_str}R²: {pct:.1f}% of variance explained"
    
    @staticmethod
    def compute_adjusted(r2: float, n: int, p: int) -> 'R2Coefficient':
        """
        Compute adjusted R-squared.
        
        Args:
            r2: Unadjusted R-squared
            n: Sample size
            p: Number of predictors
        """
        adj_r2 = 1 - (1 - r2) * (n - 1) / (n - p - 1)
        return R2Coefficient(value=adj_r2, adjusted=True)

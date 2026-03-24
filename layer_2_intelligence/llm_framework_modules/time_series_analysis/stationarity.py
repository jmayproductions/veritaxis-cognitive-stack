"""
Stationarity Testing Module
============================

Test for stationarity and apply transformations.

⚠️  PRODUCTION WARNING ⚠️
Statistical tests (ADF, KPSS, PP) are not implemented and raise NotImplementedError.
Transformation methods (Differencing, LogTransform) ARE FUNCTIONAL.

For statistical tests, use statsmodels:
    from statsmodels.tsa.stattools import adfuller, kpss
"""

import warnings
from enum import Enum
from typing import List, Optional, Tuple
from dataclasses import dataclass
import math

# Issue warning on import
warnings.warn(
    "time_series_analysis.stationarity: Statistical tests (ADF, KPSS, PP) not implemented. "
    "Use statsmodels.tsa.stattools instead.",
    UserWarning,
    stacklevel=2
)


class StationarityTest(Enum):
    """Types of stationarity tests"""
    ADF = "adf"  # Augmented Dickey-Fuller
    KPSS = "kpss"  # Kwiatkowski-Phillips-Schmidt-Shin
    PP = "pp"  # Phillips-Perron


@dataclass
class AugmentedDickeyFuller:
    """
    Augmented Dickey-Fuller test for unit root.
    
    H0: Series has a unit root (non-stationary)
    Ha: Series is stationary
    """
    statistic: float
    p_value: float
    critical_values: dict
    lags_used: int
    
    def is_stationary(self, alpha: float = 0.05) -> bool:
        """Check if series is stationary"""
        return self.p_value < alpha
    
    @staticmethod
    def test(series: List[float], maxlag: Optional[int] = None) -> 'AugmentedDickeyFuller':
        """
        Perform ADF test.
        
        Args:
            series: Time series data
            maxlag: Maximum number of lags
            
        Returns:
            Test result
        """
        raise NotImplementedError(
            "ADF test not implemented. "
            "Use statsmodels.tsa.stattools.adfuller(series, maxlag=maxlag) "
            "Returns: (adf_stat, p_value, usedlag, nobs, critical_values, icbest)"
        )


@dataclass
class KPSS:
    """
    KPSS test for stationarity.
    
    H0: Series is stationary
    Ha: Series has a unit root
    
    Note: Opposite hypotheses from ADF!
    """
    statistic: float
    p_value: float
    critical_values: dict
    lags_used: int
    
    def is_stationary(self, alpha: float = 0.05) -> bool:
        """Check if series is stationary"""
        return self.p_value > alpha  # Fail to reject H0
    
    @staticmethod
    def test(series: List[float], regression: str = "c") -> 'KPSS':
        """
        Perform KPSS test.
        
        Args:
            series: Time series data
            regression: 'c' (constant) or 'ct' (constant + trend)
            
        Returns:
            Test result
        """
        raise NotImplementedError(
            "KPSS test not implemented. "
            "Use statsmodels.tsa.stattools.kpss(series, regression=regression) "
            "Returns: (kpss_stat, p_value, lags, critical_values)"
        )


@dataclass
class PhillipsPerron:
    """
    Phillips-Perron test for unit root.
    
    Similar to ADF but uses different approach for serial correlation.
    """
    statistic: float
    p_value: float
    critical_values: dict
    
    def is_stationary(self, alpha: float = 0.05) -> bool:
        """Check if series is stationary"""
        return self.p_value < alpha
    
    @staticmethod
    def test(series: List[float]) -> 'PhillipsPerron':
        """
        Perform PP test.
        
        Args:
            series: Time series data
            
        Returns:
            Test result
        """
        raise NotImplementedError(
            "Phillips-Perron test not implemented. "
            "statsmodels does not have built-in PP test. "
            "Use ADF test or implement PP manually with newey-west correction"
        )


class Differencing:
    """
    Differencing transformations for achieving stationarity.
    
    First difference: Y'_t = Y_t - Y_{t-1}
    Seasonal difference: Y'_t = Y_t - Y_{t-s}
    """
    
    @staticmethod
    def first_difference(series: List[float]) -> List[float]:
        """
        Apply first differencing.
        
        Args:
            series: Time series data
            
        Returns:
            Differenced series
        """
        if len(series) < 2:
            return []
        return [series[i] - series[i-1] for i in range(1, len(series))]
    
    @staticmethod
    def seasonal_difference(series: List[float], period: int) -> List[float]:
        """
        Apply seasonal differencing.
        
        Args:
            series: Time series data
            period: Seasonal period
            
        Returns:
            Seasonally differenced series
        """
        if len(series) < period + 1:
            return []
        return [series[i] - series[i-period] for i in range(period, len(series))]
    
    @staticmethod
    def nth_difference(series: List[float], n: int) -> List[float]:
        """
        Apply nth order differencing.
        
        Args:
            series: Time series data
            n: Order of differencing
            
        Returns:
            Differenced series
        """
        result = series
        for _ in range(n):
            result = Differencing.first_difference(result)
        return result


class LogTransform:
    """
    Logarithmic transformation.
    
    Stabilizes variance when it grows with level.
    """
    
    @staticmethod
    def transform(series: List[float], base: str = "e") -> List[float]:
        """
        Apply log transformation.
        
        Args:
            series: Time series data
            base: 'e' (natural log) or '10'
            
        Returns:
            Log-transformed series
        """
        if base == "e":
            return [math.log(x) if x > 0 else None for x in series]
        else:
            return [math.log10(x) if x > 0 else None for x in series]
    
    @staticmethod
    def inverse_transform(series: List[float], base: str = "e") -> List[float]:
        """
        Reverse log transformation.
        
        Args:
            series: Log-transformed data
            base: 'e' or '10'
            
        Returns:
            Original scale series
        """
        if base == "e":
            return [math.exp(x) if x is not None else None for x in series]
        else:
            return [10 ** x if x is not None else None for x in series]


class BoxCoxTransform:
    """
    Box-Cox power transformation.
    
    Y^(λ) = (Y^λ - 1) / λ  if λ ≠ 0
           = log(Y)        if λ = 0
    
    Finds optimal λ to make series more normal and stabilize variance.
    """
    
    def __init__(self, lambda_param: Optional[float] = None):
        """
        Initialize Box-Cox transform.
        
        Args:
            lambda_param: Transformation parameter (auto-selected if None)
        """
        self.lambda_param = lambda_param
        
    def fit(self, series: List[float]) -> 'BoxCoxTransform':
        """
        Find optimal lambda.
        
        Args:
            series: Time series data
            
        Returns:
            Fitted transformer
        """
        raise NotImplementedError(
            "Box-Cox fitting not implemented. "
            "Use scipy.stats.boxcox(series) which returns (transformed_data, lambda_param)"
        )
        
    def transform(self, series: List[float]) -> List[float]:
        """
        Apply Box-Cox transformation.
        
        Args:
            series: Time series data
            
        Returns:
            Transformed series
        """
        if self.lambda_param is None:
            raise ValueError("Must fit transformer first")
            
        if abs(self.lambda_param) < 1e-10:
            return LogTransform.transform(series)
        else:
            return [(x ** self.lambda_param - 1) / self.lambda_param for x in series]
    
    def inverse_transform(self, series: List[float]) -> List[float]:
        """
        Reverse Box-Cox transformation.
        
        Args:
            series: Transformed data
            
        Returns:
            Original scale series
        """
        if self.lambda_param is None:
            raise ValueError("Must fit transformer first")
            
        if abs(self.lambda_param) < 1e-10:
            return LogTransform.inverse_transform(series)
        else:
            return [(x * self.lambda_param + 1) ** (1 / self.lambda_param) for x in series]

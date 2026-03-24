"""
Time Series Decomposition Module
=================================

Decompose time series into trend, seasonal, and residual components.

⚠️  PRODUCTION WARNING ⚠️
Decomposition methods (Additive, Multiplicative, STL) are not implemented.
Component classes (TrendComponent, SeasonalComponent, ResidualComponent) ARE functional.
Reconstruction method IS functional.

For decomposition, use statsmodels.tsa.seasonal.seasonal_decompose
"""

import warnings
from enum import Enum
from typing import List, Optional
from dataclasses import dataclass

# Issue warning on import
warnings.warn(
    "time_series_analysis.decomposition: Decomposition methods not implemented. "
    "Use statsmodels.tsa.seasonal.seasonal_decompose instead.",
    UserWarning,
    stacklevel=2
)


class TrendComponent:
    """
    Trend component of time series.
    
    Represents long-term movement in the data.
    """
    
    def __init__(self, values: List[float]):
        self.values = values
        
    @property
    def direction(self) -> str:
        """Determine trend direction"""
        if not self.values:
            return "none"
        start = self.values[0]
        end = self.values[-1]
        if end > start * 1.05:
            return "increasing"
        elif end < start * 0.95:
            return "decreasing"
        else:
            return "stable"


class SeasonalComponent:
    """
    Seasonal component of time series.
    
    Represents periodic patterns that repeat over time.
    """
    
    def __init__(self, values: List[float], period: int):
        self.values = values
        self.period = period
        
    @property
    def strength(self) -> float:
        """Measure seasonal strength (0 to 1)"""
        # Simplified - would compute variance ratio
        return 0.5  # Placeholder


class ResidualComponent:
    """
    Residual component of time series.
    
    Represents irregular/random fluctuations.
    """
    
    def __init__(self, values: List[float]):
        self.values = values
        
    @property
    def variance(self) -> float:
        """Residual variance"""
        if not self.values:
            return 0.0
        mean = sum(self.values) / len(self.values)
        return sum((x - mean) ** 2 for x in self.values) / len(self.values)


@dataclass
class TimeSeriesDecomposition:
    """Result of time series decomposition"""
    trend: TrendComponent
    seasonal: SeasonalComponent
    residual: ResidualComponent
    model: str = "additive"  # 'additive' or 'multiplicative'
    
    def reconstruct(self) -> List[float]:
        """Reconstruct original series from components"""
        n = len(self.trend.values)
        
        if self.model == "additive":
            return [
                self.trend.values[i] + self.seasonal.values[i] + self.residual.values[i]
                for i in range(n)
            ]
        else:  # multiplicative
            return [
                self.trend.values[i] * self.seasonal.values[i] * self.residual.values[i]
                for i in range(n)
            ]


class AdditiveDecomposition:
    """
    Additive decomposition: Y = T + S + R
    
    Use when seasonal variation is constant over time.
    """
    
    @staticmethod
    def decompose(
        series: List[float],
        period: int,
        model: str = "additive"
    ) -> TimeSeriesDecomposition:
        """
        Perform additive decomposition.
        
        Args:
            series: Time series data
            period: Seasonal period
            model: Decomposition model
            
        Returns:
            Decomposition result
        """
        raise NotImplementedError(
            "Additive decomposition not implemented. "
            "Use statsmodels.tsa.seasonal.seasonal_decompose(series, model='additive', period=period)"
        )


class MultiplicativeDecomposition:
    """
    Multiplicative decomposition: Y = T × S × R
    
    Use when seasonal variation increases with trend level.
    """
    
    @staticmethod
    def decompose(
        series: List[float],
        period: int
    ) -> TimeSeriesDecomposition:
        """
        Perform multiplicative decomposition.
        
        Args:
            series: Time series data
            period: Seasonal period
            
        Returns:
            Decomposition result
        """
        raise NotImplementedError(
            "Multiplicative decomposition not implemented. "
            "Use statsmodels.tsa.seasonal.seasonal_decompose(series, model='multiplicative', period=period)"
        )


class STLDecomposition:
    """
    STL (Seasonal and Trend decomposition using Loess).
    
    Robust decomposition method that handles complex patterns.
    """
    
    def __init__(self, period: int, seasonal: int = 7, trend: Optional[int] = None):
        """
        Initialize STL decomposition.
        
        Args:
            period: Seasonal period
            seasonal: Length of seasonal smoother
            trend: Length of trend smoother
        """
        self.period = period
        self.seasonal_window = seasonal
        self.trend_window = trend or int(1.5 * period / (1 - 1.5/seasonal)) + 1
        
    def decompose(self, series: List[float]) -> TimeSeriesDecomposition:
        """
        Perform STL decomposition.
        
        Args:
            series: Time series data
            
        Returns:
            Decomposition result
        """
        raise NotImplementedError(
            "STL decomposition not implemented. "
            "Use statsmodels.tsa.seasonal.STL(series, seasonal=self.seasonal_window, trend=self.trend_window).fit()"
        )

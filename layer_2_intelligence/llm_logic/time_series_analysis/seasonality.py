"""
Seasonality Module
==================

Seasonal pattern detection and adjustment.
"""

from enum import Enum
from typing import List, Optional
from dataclasses import dataclass


class SeasonalPeriod(Enum):
    """Common seasonal periods"""
    HOURLY = 24
    DAILY = 7
    WEEKLY = 52
    MONTHLY = 12
    QUARTERLY = 4


@dataclass
class SeasonalStrength:
    """Measure of seasonal strength"""
    value: float  # 0 to 1
    period: int
    
    @property
    def is_strong(self) -> bool:
        """Check if seasonality is strong"""
        return self.value > 0.6
    
    @property
    def interpretation(self) -> str:
        """Interpret strength"""
        if self.value > 0.8:
            return "Very strong seasonality"
        elif self.value > 0.6:
            return "Strong seasonality"
        elif self.value > 0.4:
            return "Moderate seasonality"
        elif self.value > 0.2:
            return "Weak seasonality"
        else:
            return "No significant seasonality"


class SeasonalityDetector:
    """
    Detect seasonal patterns in time series.
    
    Uses autocorrelation, spectral analysis, and other methods.
    """
    
    def __init__(self, max_period: int = 365):
        """
        Initialize detector.
        
        Args:
            max_period: Maximum period to test
        """
        self.max_period = max_period
        
    def detect(self, series: List[float]) -> List[tuple]:
        """
        Detect seasonal periods.
        
        Args:
            series: Time series data
            
        Returns:
            List of (period, strength) tuples
        """
        raise NotImplementedError("Seasonality detection pending")
        
    def test_period(self, series: List[float], period: int) -> SeasonalStrength:
        """
        Test for specific seasonal period.
        
        Args:
            series: Time series data
            period: Period to test
            
        Returns:
            Seasonal strength
        """
        raise NotImplementedError("Period testing pending")
        
    def autocorrelation_test(self, series: List[float]) -> List[int]:
        """Find peaks in ACF suggesting seasonality"""
        raise NotImplementedError("ACF test pending")


class SeasonalAdjustment:
    """
    Seasonal adjustment methods.
    
    Remove seasonal component from time series.
    """
    
    @staticmethod
    def x11_adjustment(series: List[float], period: int) -> List[float]:
        """
        X-11 seasonal adjustment.
        
        Args:
            series: Time series data
            period: Seasonal period
            
        Returns:
            Seasonally adjusted series
        """
        raise NotImplementedError("X-11 adjustment pending")
        
    @staticmethod
    def seats_adjustment(series: List[float], period: int) -> List[float]:
        """
        SEATS seasonal adjustment.
        
        Args:
            series: Time series data
            period: Seasonal period
            
        Returns:
            Seasonally adjusted series
        """
        raise NotImplementedError("SEATS adjustment pending")
        
    @staticmethod
    def moving_average_adjustment(series: List[float], period: int) -> List[float]:
        """
        Moving average seasonal adjustment.
        
        Args:
            series: Time series data
            period: Seasonal period
            
        Returns:
            Seasonally adjusted series
        """
        if len(series) < period:
            return series
            
        adjusted = []
        half_period = period // 2
        
        for i in range(len(series)):
            start = max(0, i - half_period)
            end = min(len(series), i + half_period + 1)
            window = series[start:end]
            ma = sum(window) / len(window)
            adjusted.append(series[i] - ma)
            
        return adjusted


class FourierTerms:
    """
    Fourier terms for modeling seasonality.
    
    Represents seasonality as sum of sine and cosine terms.
    """
    
    def __init__(self, period: int, order: int):
        """
        Initialize Fourier terms.
        
        Args:
            period: Seasonal period
            order: Number of Fourier pairs
        """
        self.period = period
        self.order = order
        
    def generate(self, n: int) -> List[List[float]]:
        """
        Generate Fourier term matrix.
        
        Args:
            n: Number of observations
            
        Returns:
            Matrix of Fourier terms
        """
        import math
        terms = []
        
        for k in range(1, self.order + 1):
            sin_term = [math.sin(2 * math.pi * k * t / self.period) for t in range(n)]
            cos_term = [math.cos(2 * math.pi * k * t / self.period) for t in range(n)]
            terms.extend([sin_term, cos_term])
            
        return terms


class SeasonalDummy:
    """
    Seasonal dummy variables.
    
    Binary indicators for each season.
    """
    
    def __init__(self, period: int):
        """
        Initialize seasonal dummies.
        
        Args:
            period: Seasonal period
        """
        self.period = period
        
    def generate(self, n: int) -> List[List[int]]:
        """
        Generate dummy variable matrix.
        
        Args:
            n: Number of observations
            
        Returns:
            Matrix of dummy variables
        """
        dummies = []
        
        for season in range(self.period):
            dummy = [1 if t % self.period == season else 0 for t in range(n)]
            dummies.append(dummy)
            
        return dummies[:-1]  # Drop last to avoid multicollinearity

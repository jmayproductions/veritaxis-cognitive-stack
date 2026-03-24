"""
Forecasting Module
==================

Time series forecasting methods and validation.

⚠️  PRODUCTION WARNING ⚠️
Advanced forecasting methods (ES forecast, Holt-Winters, Prophet) are not implemented.
Basic ExponentialSmoothing.simple_smoothing() IS FUNCTIONAL.

For production forecasting, use:
    - statsmodels.tsa.holtwinters.ExponentialSmoothing
    - prophet (Facebook Prophet library)
"""

import warnings
from enum import Enum
from typing import List, Optional, Tuple
from dataclasses import dataclass

# Issue warning on import
warnings.warn(
    "time_series_analysis.forecasting: Advanced methods not implemented. "
    "Use statsmodels or prophet library.",
    UserWarning,
    stacklevel=2
)


class ForecastHorizon(Enum):
    """Forecast horizon types"""
    SHORT_TERM = "short"  # 1-7 steps
    MEDIUM_TERM = "medium"  # 8-30 steps
    LONG_TERM = "long"  # 30+ steps


@dataclass
class PointForecast:
    """Point forecast (single value prediction)"""
    value: float
    horizon: int  # Steps ahead
    timestamp: Optional[str] = None


@dataclass
class IntervalForecast:
    """Interval forecast with uncertainty"""
    point: float
    lower: float
    upper: float
    confidence_level: float = 0.95
    horizon: int = 1
    
    @property
    def width(self) -> float:
        """Forecast interval width"""
        return self.upper - self.lower


@dataclass
class Forecast:
    """
    Complete forecast with point estimates and intervals.
    """
    points: List[float]
    lower_bounds: Optional[List[float]] = None
    upper_bounds: Optional[List[float]] = None
    confidence_level: float = 0.95
    method: str = "unknown"
    
    def __post_init__(self):
        n = len(self.points)
        if self.lower_bounds is None:
            self.lower_bounds = self.points  # No interval
        if self.upper_bounds is None:
            self.upper_bounds = self.points
            
    @property
    def horizon(self) -> int:
        """Forecast horizon"""
        return len(self.points)
    
    def get_interval(self, step: int) -> IntervalForecast:
        """Get interval forecast for specific step"""
        return IntervalForecast(
            point=self.points[step],
            lower=self.lower_bounds[step],
            upper=self.upper_bounds[step],
            confidence_level=self.confidence_level,
            horizon=step + 1
        )


class ExponentialSmoothing:
    """
    Exponential Smoothing methods.
    
    Simple, Double, Triple exponential smoothing.
    """
    
    def __init__(self, alpha: float = 0.3, beta: Optional[float] = None, gamma: Optional[float] = None):
        """
        Initialize exponential smoothing.
        
        Args:
            alpha: Level smoothing parameter
            beta: Trend smoothing parameter (optional)
            gamma: Seasonal smoothing parameter (optional)
        """
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        
    def simple_smoothing(self, series: List[float]) -> List[float]:
        """
        Simple exponential smoothing (SES).
        
        Args:
            series: Time series data
            
        Returns:
            Smoothed values
        """
        if not series:
            return []
            
        smoothed = [series[0]]
        for i in range(1, len(series)):
            s = self.alpha * series[i] + (1 - self.alpha) * smoothed[-1]
            smoothed.append(s)
        return smoothed
    
    def forecast(self, series: List[float], steps: int = 1) -> Forecast:
        """
        Generate forecast.
        
        Args:
            series: Historical data
            steps: Number of steps ahead
            
        Returns:
            Forecast object
        """
        raise NotImplementedError(
            "Exponential Smoothing forecast not implemented. "
            "Use statsmodels.tsa.holtwinters.SimpleExpSmoothing for SES, "
            "or ExponentialSmoothing for more advanced methods"
        )


class HoltWinters:
    """
    Holt-Winters exponential smoothing.
    
    Handles trend and seasonality.
    """
    
    def __init__(
        self,
        alpha: float = 0.3,
        beta: float = 0.1,
        gamma: float = 0.1,
        seasonal_periods: int = 12,
        seasonal: str = "additive"
    ):
        """
        Initialize Holt-Winters.
        
        Args:
            alpha: Level smoothing
            beta: Trend smoothing
            gamma: Seasonal smoothing
            seasonal_periods: Length of season
            seasonal: 'additive' or 'multiplicative'
        """
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.seasonal_periods = seasonal_periods
        self.seasonal = seasonal
        
    def fit(self, series: List[float]) -> 'HoltWinters':
        """Fit Holt-Winters model"""
        raise NotImplementedError(
            "Holt-Winters fitting not implemented. "
            "Use statsmodels.tsa.holtwinters.ExponentialSmoothing with trend and seasonal params"
        )
        
    def forecast(self, steps: int = 1) -> Forecast:
        """Generate forecast with trend and seasonality"""
        raise NotImplementedError(
            "Holt-Winters forecasting not implemented. "
            "After fitting with statsmodels, call .forecast(steps) on the result"
        )


class Prophet:
    """
    Prophet forecasting model.
    
    Additive model for time series with multiple seasonality.
    Developed by Facebook (Meta).
    """
    
    def __init__(
        self,
        growth: str = "linear",
        yearly_seasonality: bool = True,
        weekly_seasonality: bool = True,
        daily_seasonality: bool = False,
        seasonality_mode: str = "additive"
    ):
        """
        Initialize Prophet model.
        
        Args:
            growth: 'linear' or 'logistic'
            yearly_seasonality: Include yearly seasonality
            weekly_seasonality: Include weekly seasonality
            daily_seasonality: Include daily seasonality
            seasonality_mode: 'additive' or 'multiplicative'
        """
        self.growth = growth
        self.yearly_seasonality = yearly_seasonality
        self.weekly_seasonality = weekly_seasonality
        self.daily_seasonality = daily_seasonality
        self.seasonality_mode = seasonality_mode
        self.fitted = False
        
    def fit(self, timestamps: List, values: List[float]) -> 'Prophet':
        """
        Fit Prophet model.
        
        Args:
            timestamps: Timestamps
            values: Values
            
        Returns:
            Fitted model
        """
        raise NotImplementedError(
            "Prophet not implemented. "
            "Install: pip install prophet "
            "Use: from prophet import Prophet; m = Prophet(); m.fit(df)"
        )
        
    def predict(self, periods: int) -> Forecast:
        """
        Generate forecast.
        
        Args:
            periods: Number of periods ahead
            
        Returns:
            Forecast with uncertainty intervals
        """
        if not self.fitted:
            raise RuntimeError("Prophet model must be fitted before prediction")
        raise NotImplementedError(
            "Prophet prediction not implemented. "
            "Use prophet.Prophet.predict(future_df)"
        )
        
    def add_regressor(self, name: str, data: List[float]) -> None:
        """Add external regressor"""
        raise NotImplementedError(
            "Prophet add_regressor not implemented. "
            "Use prophet.Prophet.add_regressor(name) before fitting"
        )
        
    def add_seasonality(self, name: str, period: float, fourier_order: int) -> None:
        """Add custom seasonality"""
        raise NotImplementedError(
            "Prophet add_seasonality not implemented. "
            "Use prophet.Prophet.add_seasonality(name, period, fourier_order) before fitting"
        )

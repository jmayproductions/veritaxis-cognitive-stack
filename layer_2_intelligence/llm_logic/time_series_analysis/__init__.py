"""
Module 97: Time Series Analysis
================================

Comprehensive time series analysis module for forecasting, trend detection,
seasonality analysis, and temporal pattern recognition.

Categories:
-----------
- Core Time Series: Fundamental time series concepts
- Decomposition: Trend, seasonal, residual components
- ARIMA Models: AutoRegressive Integrated Moving Average
- Forecasting: Prediction methods and validation
- Seasonality: Seasonal pattern detection and adjustment
- Stationarity: Tests and transformations
"""

# Core time series
from .core import (
    TimeSeriesModule,
    TimeSeries,
    TimeSeriesData,
    Timestamp,
    Frequency,
    Lag,
    Autocorrelation,
)

# Decomposition
from .decomposition import (
    TimeSeriesDecomposition,
    TrendComponent,
    SeasonalComponent,
    ResidualComponent,
    AdditiveDecomposition,
    MultiplicativeDecomposition,
    STLDecomposition,
)

# ARIMA models
from .arima import (
    ARIMAModel,
    AutoRegressive,
    MovingAverage,
    ARMA,
    ARIMA,
    SARIMA,
    AutoARIMA,
)

# Forecasting
from .forecasting import (
    Forecast,
    ForecastHorizon,
    PointForecast,
    IntervalForecast,
    ExponentialSmoothing,
    HoltWinters,
    Prophet,
)

# Seasonality
from .seasonality import (
    SeasonalityDetector,
    SeasonalPeriod,
    SeasonalStrength,
    SeasonalAdjustment,
    FourierTerms,
    SeasonalDummy,
)

# Stationarity
from .stationarity import (
    StationarityTest,
    AugmentedDickeyFuller,
    KPSS,
    PhillipsPerron,
    Differencing,
    LogTransform,
    BoxCoxTransform,
)

__all__ = [
    # Core time series (7 exports)
    'TimeSeriesModule',
    'TimeSeries',
    'TimeSeriesData',
    'Timestamp',
    'Frequency',
    'Lag',
    'Autocorrelation',
    
    # Decomposition (7 exports)
    'TimeSeriesDecomposition',
    'TrendComponent',
    'SeasonalComponent',
    'ResidualComponent',
    'AdditiveDecomposition',
    'MultiplicativeDecomposition',
    'STLDecomposition',
    
    # ARIMA models (7 exports)
    'ARIMAModel',
    'AutoRegressive',
    'MovingAverage',
    'ARMA',
    'ARIMA',
    'SARIMA',
    'AutoARIMA',
    
    # Forecasting (7 exports)
    'Forecast',
    'ForecastHorizon',
    'PointForecast',
    'IntervalForecast',
    'ExponentialSmoothing',
    'HoltWinters',
    'Prophet',
    
    # Seasonality (6 exports)
    'SeasonalityDetector',
    'SeasonalPeriod',
    'SeasonalStrength',
    'SeasonalAdjustment',
    'FourierTerms',
    'SeasonalDummy',
    
    # Stationarity (7 exports)
    'StationarityTest',
    'AugmentedDickeyFuller',
    'KPSS',
    'PhillipsPerron',
    'Differencing',
    'LogTransform',
    'BoxCoxTransform',
]

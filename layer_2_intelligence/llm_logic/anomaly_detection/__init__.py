"""
Module 100: Anomaly Detection
==============================

Comprehensive anomaly detection module for outlier detection,
novelty detection, and quality monitoring.

🎉 THE FINAL MODULE - COMPLETING THE 100-MODULE STACK! 🎉

Categories:
-----------
- Core Detection: Fundamental anomaly detection concepts
- Statistical Methods: Z-score, IQR, statistical tests
- Proximity-Based: LOF, KNN-based detection
- Projection-Based: PCA-based, isolation-based
- Ensemble Methods: Isolation Forest, feature bagging
- Time Series: Temporal anomaly detection
"""

# Core detection
from .core import (
    AnomalyDetectionModule,
    Anomaly,
    AnomalyScore,
    OutlierDetector,
    NoveltyDetector,
    AnomalyLabel,
)

# Statistical methods
from .statistical import (
    ZScore,
    ModifiedZScore,
    IQRMethod,
    GrubbsTest,
    GeneralizedESD,
    StatisticalOutlierDetection,
)

# Proximity-based methods
from .proximity import (
    LocalOutlierFactor,
    KNNOutlierDetection,
    DistanceBasedOutlier,
    CBLOF,
    LDOF,
)

# Projection-based methods
from .projection import (
    PCAOutlierDetection,
    AutoencoderAnomaly,
    OneClassSVM,
    SVDD,
    MinimumCovarianceDeterminant,
)

# Ensemble methods
from .ensemble import (
    IsolationForest,
    FeatureBagging,
    LSCP,
    AnomalyEnsemble,
)

# Time series anomaly detection
from .time_series import (
    TimeSeriesAnomalyDetector,
    ChangePointDetection,
    SeasonalHybridESD,
    ARIMA_Anomaly,
    STLDecompositionAnomaly,
)

__all__ = [
    # Core detection (6 exports)
    'AnomalyDetectionModule',
    'Anomaly',
    'AnomalyScore',
    'OutlierDetector',
    'NoveltyDetector',
    'AnomalyLabel',
    
    # Statistical methods (6 exports)
    'ZScore',
    'ModifiedZScore',
    'IQRMethod',
    'GrubbsTest',
    'GeneralizedESD',
    'StatisticalOutlierDetection',
    
    # Proximity-based methods (5 exports)
    'LocalOutlierFactor',
    'KNNOutlierDetection',
    'DistanceBasedOutlier',
    'CBLOF',
    'LDOF',
    
    # Projection-based methods (5 exports)
    'PCAOutlierDetection',
    'AutoencoderAnomaly',
    'OneClassSVM',
    'SVDD',
    'MinimumCovarianceDeterminant',
    
    # Ensemble methods (4 exports)
    'IsolationForest',
    'FeatureBagging',
    'LSCP',
    'AnomalyEnsemble',
    
    # Time series anomaly detection (5 exports)
    'TimeSeriesAnomalyDetector',
    'ChangePointDetection',
    'SeasonalHybridESD',
    'ARIMA_Anomaly',
    'STLDecompositionAnomaly',
]

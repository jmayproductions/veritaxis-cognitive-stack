"""
Statistical Anomaly Detection Module
======================================

Statistical methods for outlier detection.
"""

from typing import Optional, Any, List, Tuple
from dataclasses import dataclass
import math


@dataclass
class ZScore:
    """
    Z-Score (Standard Score) outlier detection.
    
    Identifies points that are many standard deviations
    from the mean.
    """
    threshold: float = 3.0  # Number of std devs
    
    def fit_predict(self, X: Any) -> List[int]:
        """
        Detect outliers using Z-score.
        
        Args:
            X: Data array
            
        Returns:
            Outlier labels (1 = outlier, 0 = normal)
        """
        raise NotImplementedError("Z-score detection pending")
        
    def compute_scores(self, X: Any) -> List[float]:
        """
        Compute Z-scores.
        
        Z = (x - μ) / σ
        
        Args:
            X: Data
            
        Returns:
            Z-scores
        """
        raise NotImplementedError("Z-score computation pending")


@dataclass
class ModifiedZScore:
    """
    Modified Z-Score using Median Absolute Deviation (MAD).
    
    More robust to outliers than standard Z-score.
    Modified Z = 0.6745 * (x - median) / MAD
    """
    threshold: float = 3.5
    
    def fit_predict(self, X: Any) -> List[int]:
        """Detect outliers using modified Z-score"""
        raise NotImplementedError("Modified Z-score detection pending")
        
    def compute_mad(self, X: Any) -> float:
        """
        Compute Median Absolute Deviation.
        
        MAD = median(|X - median(X)|)
        
        Args:
            X: Data
            
        Returns:
            MAD value
        """
        raise NotImplementedError("MAD computation pending")


@dataclass
class IQRMethod:
    """
    Interquartile Range (IQR) method.
    
    Identifies outliers as points beyond:
    Q1 - k*IQR or Q3 + k*IQR
    where IQR = Q3 - Q1
    """
    k: float = 1.5  # Multiplier (1.5 for outliers, 3 for extreme outliers)
    
    def fit_predict(self, X: Any) -> List[int]:
        """
        Detect outliers using IQR method.
        
        Args:
            X: Data array
            
        Returns:
            Outlier labels
        """
        raise NotImplementedError("IQR detection pending")
        
    def compute_bounds(self, X: Any) -> Tuple[float, float]:
        """
        Compute outlier bounds.
        
        Args:
            X: Data
            
        Returns:
            (lower_bound, upper_bound)
        """
        raise NotImplementedError("Bounds computation pending")


@dataclass
class GrubbsTest:
    """
    Grubbs' Test for outliers.
    
    Statistical test for detecting a single outlier
    in a univariate dataset assumed to be normally distributed.
    """
    alpha: float = 0.05  # Significance level
    
    def test(self, X: Any) -> Tuple[bool, int, float]:
        """
        Perform Grubbs' test.
        
        Args:
            X: Data array
            
        Returns:
            (is_outlier, outlier_index, test_statistic)
        """
        raise NotImplementedError("Grubbs test pending")
        
    def compute_test_statistic(self, X: Any, idx: int) -> float:
        """
        Compute Grubbs test statistic.
        
        G = |x_i - mean(X)| / std(X)
        
        Args:
            X: Data
            idx: Index to test
            
        Returns:
            Test statistic
        """
        raise NotImplementedError("Test statistic computation pending")


@dataclass
class GeneralizedESD:
    """
    Generalized Extreme Studentized Deviate (ESD) test.
    
    Extension of Grubbs' test for detecting multiple outliers.
    """
    max_outliers: int = 10
    alpha: float = 0.05
    
    def fit_predict(self, X: Any) -> List[int]:
        """
        Detect multiple outliers using generalized ESD.
        
        Args:
            X: Data array
            
        Returns:
            Outlier labels
        """
        raise NotImplementedError("Generalized ESD pending")
        
    def compute_critical_value(self, n: int, i: int) -> float:
        """
        Compute critical value for iteration i.
        
        Args:
            n: Sample size
            i: Iteration number
            
        Returns:
            Critical value
        """
        raise NotImplementedError("Critical value computation pending")


class StatisticalOutlierDetection:
    """
    Unified statistical outlier detection.
    """
    
    def __init__(self, method: str = "zscore", **kwargs):
        """
        Initialize statistical detector.
        
        Args:
            method: 'zscore', 'modified_zscore', 'iqr', 'grubbs', 'esd'
            **kwargs: Method-specific parameters
        """
        self.method = method
        self.params = kwargs
        self.detector = None
        
    def fit_predict(self, X: Any) -> List[int]:
        """
        Detect outliers using selected method.
        
        Args:
            X: Data array
            
        Returns:
            Outlier labels
        """
        if self.method == "zscore":
            self.detector = ZScore(**self.params)
        elif self.method == "modified_zscore":
            self.detector = ModifiedZScore(**self.params)
        elif self.method == "iqr":
            self.detector = IQRMethod(**self.params)
        elif self.method == "grubbs":
            self.detector = GrubbsTest(**self.params)
        elif self.method == "esd":
            self.detector = GeneralizedESD(**self.params)
        else:
            raise ValueError(f"Unknown method: {self.method}")
            
        return self.detector.fit_predict(X)

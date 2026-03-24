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
        scores = self.compute_scores(X)
        return [1 if abs(score) > self.threshold else 0 for score in scores]
        
    def compute_scores(self, X: Any) -> List[float]:
        """
        Compute Z-scores.
        
        Z = (x - μ) / σ
        
        Args:
            X: Data
            
        Returns:
            Z-scores
        """
        # Convert to list if needed
        if hasattr(X, 'tolist'):
            X = X.tolist()
        elif not isinstance(X, list):
            X = list(X)
        
        # Compute mean and std
        n = len(X)
        if n == 0:
            return []
        
        mean = sum(X) / n
        variance = sum((x - mean) ** 2 for x in X) / n
        std = math.sqrt(variance) if variance > 0 else 1e-10
        
        # Compute Z-scores
        return [(x - mean) / std for x in X]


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
        # Convert to list
        if hasattr(X, 'tolist'):
            X = X.tolist()
        elif not isinstance(X, list):
            X = list(X)
        
        if len(X) == 0:
            return []
        
        # Compute median
        sorted_X = sorted(X)
        n = len(sorted_X)
        median = sorted_X[n // 2] if n % 2 == 1 else (sorted_X[n // 2 - 1] + sorted_X[n // 2]) / 2
        
        # Compute MAD
        mad = self.compute_mad(X)
        
        # Compute modified Z-scores
        # Modified Z = 0.6745 * (x - median) / MAD
        labels = []
        for x in X:
            if mad > 0:
                mod_z = 0.6745 * abs(x - median) / mad
                labels.append(1 if mod_z > self.threshold else 0)
            else:
                labels.append(0)
        
        return labels
        
    def compute_mad(self, X: Any) -> float:
        """
        Compute Median Absolute Deviation.
        
        MAD = median(|X - median(X)|)
        
        Args:
            X: Data
            
        Returns:
            MAD value
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X = X.tolist()
        elif not isinstance(X, list):
            X = list(X)
        
        if len(X) == 0:
            return 0.0
        
        # Compute median
        sorted_X = sorted(X)
        n = len(sorted_X)
        median = sorted_X[n // 2] if n % 2 == 1 else (sorted_X[n // 2 - 1] + sorted_X[n // 2]) / 2
        
        # Compute absolute deviations
        abs_devs = sorted([abs(x - median) for x in X])
        
        # Return median of absolute deviations
        n_devs = len(abs_devs)
        if n_devs % 2 == 1:
            return abs_devs[n_devs // 2]
        else:
            return (abs_devs[n_devs // 2 - 1] + abs_devs[n_devs // 2]) / 2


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
        # Convert to list
        if hasattr(X, 'tolist'):
            X = X.tolist()
        elif not isinstance(X, list):
            X = list(X)
        
        if len(X) == 0:
            return []
        
        lower_bound, upper_bound = self.compute_bounds(X)
        
        return [1 if x < lower_bound or x > upper_bound else 0 for x in X]
        
    def compute_bounds(self, X: Any) -> Tuple[float, float]:
        """
        Compute outlier bounds.
        
        Args:
            X: Data
            
        Returns:
            (lower_bound, upper_bound)
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X = X.tolist()
        elif not isinstance(X, list):
            X = list(X)
        
        if len(X) == 0:
            return (0.0, 0.0)
        
        # Sort data
        sorted_X = sorted(X)
        n = len(sorted_X)
        
        # Compute Q1 (25th percentile)
        q1_idx = n // 4
        q1 = sorted_X[q1_idx]
        
        # Compute Q3 (75th percentile)
        q3_idx = 3 * n // 4
        q3 = sorted_X[q3_idx]
        
        # Compute IQR
        iqr = q3 - q1
        
        # Compute bounds
        lower_bound = q1 - self.k * iqr
        upper_bound = q3 + self.k * iqr
        
        return (lower_bound, upper_bound)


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
        # Convert to list
        if hasattr(X, 'tolist'):
            X = X.tolist()
        elif not isinstance(X, list):
            X = list(X)
        
        n = len(X)
        if n < 3:
            return (False, -1, 0.0)
        
        # Compute mean and std
        mean = sum(X) / n
        variance = sum((x - mean) ** 2 for x in X) / n
        std = math.sqrt(variance) if variance > 0 else 1e-10
        
        # Find point with maximum deviation
        max_deviation = 0.0
        max_idx = 0
        
        for i, x in enumerate(X):
            deviation = abs(x - mean)
            if deviation > max_deviation:
                max_deviation = deviation
                max_idx = i
        
        # Compute test statistic
        G = max_deviation / std
        
        # Compute critical value (approximate)
        # G_critical ≈ ((n-1) / sqrt(n)) * sqrt(t²_{α/(2n), n-2} / (n - 2 + t²_{α/(2n), n-2}))
        # Simplified approximation for α = 0.05
        t_crit = 2.0  # Approximation
        G_critical = ((n - 1) / math.sqrt(n)) * math.sqrt(t_crit**2 / (n - 2 + t_crit**2))
        
        is_outlier = G > G_critical
        
        return (is_outlier, max_idx, G)
        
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
        # Convert to list
        if hasattr(X, 'tolist'):
            X = X.tolist()
        elif not isinstance(X, list):
            X = list(X)
        
        if idx < 0 or idx >= len(X):
            return 0.0
        
        # Compute mean and std
        n = len(X)
        mean = sum(X) / n
        variance = sum((x - mean) ** 2 for x in X) / n
        std = math.sqrt(variance) if variance > 0 else 1e-10
        
        # Compute test statistic
        return abs(X[idx] - mean) / std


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
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        elif not isinstance(X, list):
            X_list = list(X)
        else:
            X_list = X[:]
        
        n = len(X_list)
        if n < 3:
            return [0] * n
        
        # Track outlier indices
        outlier_indices = set()
        working_data = X_list[:]
        original_indices = list(range(n))
        
        # Perform up to max_outliers iterations
        for i in range(min(self.max_outliers, n - 2)):
            if len(working_data) < 3:
                break
            
            # Compute mean and std
            mean = sum(working_data) / len(working_data)
            variance = sum((x - mean) ** 2 for x in working_data) / len(working_data)
            std = math.sqrt(variance) if variance > 0 else 1e-10
            
            # Find point with maximum deviation
            max_deviation = 0.0
            max_local_idx = 0
            
            for j, x in enumerate(working_data):
                deviation = abs(x - mean)
                if deviation > max_deviation:
                    max_deviation = deviation
                    max_local_idx = j
            
            # Compute test statistic
            R = max_deviation / std
            
            # Compute critical value
            critical_val = self.compute_critical_value(len(working_data), i + 1)
            
            # Check if outlier
            if R > critical_val:
                # Mark as outlier
                original_idx = original_indices[max_local_idx]
                outlier_indices.add(original_idx)
                
                # Remove from working data
                working_data.pop(max_local_idx)
                original_indices.pop(max_local_idx)
            else:
                # No more outliers found
                break
        
        # Create labels
        return [1 if i in outlier_indices else 0 for i in range(n)]
        
    def compute_critical_value(self, n: int, i: int) -> float:
        """
        Compute critical value for iteration i.
        
        Args:
            n: Sample size
            i: Iteration number
            
        Returns:
            Critical value
        """
        if n < 3:
            return 0.0
        
        # Approximate critical value
        # λ = ((n-i) / sqrt(n-i+1)) * sqrt(t²_{α/(2(n-i+1)), n-i-1} / (n - i - 1 + t²))
        # Using simplified approximation
        p = self.alpha / (2 * (n - i + 1))
        t_crit = 2.0 + 0.5 * math.log(1 / p)  # Rough approximation
        
        lambda_crit = ((n - i) / math.sqrt(n - i + 1)) * math.sqrt(
            t_crit**2 / (n - i - 1 + t_crit**2)
        )
        
        return lambda_crit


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

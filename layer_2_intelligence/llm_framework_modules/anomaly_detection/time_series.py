"""
Time Series Anomaly Detection Module
======================================

Specialized methods for detecting anomalies in time series data.
"""

from typing import Optional, Any, List, Tuple
from dataclasses import dataclass


@dataclass
class TimeSeriesAnomalyDetector:
    """
    General time series anomaly detector.
    """
    window_size: int = 10
    contamination: float = 0.1
    
    def fit(self, ts: Any) -> 'TimeSeriesAnomalyDetector':
        """
        Fit detector on time series.
        
        Args:
            ts: Time series data
            
        Returns:
            Fitted detector
        """
        # Convert to list
        if hasattr(ts, 'tolist'):
            self.ts_train_ = ts.tolist()
        elif isinstance(ts, list):
            self.ts_train_ = ts
        else:
            self.ts_train_ = list(ts)
        
        # Compute statistics on training data
        if len(self.ts_train_) > 0:
            self.mean_ = sum(self.ts_train_) / len(self.ts_train_)
            variance = sum((x - self.mean_) ** 2 for x in self.ts_train_) / len(self.ts_train_)
            self.std_ = variance ** 0.5 if variance > 0 else 1.0
        else:
            self.mean_ = 0.0
            self.std_ = 1.0
        
        # Set threshold
        scores = self.score_samples(self.ts_train_)
        sorted_scores = sorted(scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        self.threshold_ = sorted_scores[-n_outliers] if len(sorted_scores) > n_outliers else sorted_scores[-1]
        
        return self
        
    def predict(self, ts: Any) -> List[int]:
        """
        Predict anomalies in time series.
        
        Args:
            ts: Time series data
            
        Returns:
            Anomaly labels
        """
        scores = self.score_samples(ts)
        threshold = self.threshold_ if hasattr(self, 'threshold_') else 3.0 * self.std_
        return [1 if score > threshold else 0 for score in scores]
        
    def score_samples(self, ts: Any) -> List[float]:
        """Compute anomaly scores"""
        # Convert to list
        if hasattr(ts, 'tolist'):
            ts_list = ts.tolist()
        elif isinstance(ts, list):
            ts_list = ts
        else:
            ts_list = list(ts)
        
        # Sliding window anomaly scores
        scores = []
        for i in range(len(ts_list)):
            # Get window
            start = max(0, i - self.window_size)
            window = ts_list[start:i+1]
            
            if len(window) == 0:
                scores.append(0.0)
                continue
            
            # Compute local statistics
            window_mean = sum(window) / len(window)
            window_var = sum((x - window_mean) ** 2 for x in window) / len(window)
            window_std = window_var ** 0.5 if window_var > 0 else 1.0
            
            # Z-score for current point
            z_score = abs((ts_list[i] - window_mean) / window_std) if window_std > 0 else 0.0
            scores.append(z_score)
        
        return scores


@dataclass
class ChangePointDetection:
    """
    Change Point Detection.
    
    Identifies points where statistical properties of
    time series change abruptly.
    """
    method: str = "pelt"  # 'pelt', 'binary_segmentation', 'window'
    penalty: float = 1.0
    min_size: int = 2
    
    def detect(self, ts: Any) -> List[int]:
        """
        Detect change points.
        
        Args:
            ts: Time series
            
        Returns:
            Indices of change points
        """
        if self.method == "pelt":
            return self.pelt_algorithm(ts)
        elif self.method == "binary_segmentation":
            return self.binary_segmentation(ts)
        else:
            return self.window_based(ts)
        
    def pelt_algorithm(self, ts: Any) -> List[int]:
        """
        PELT (Pruned Exact Linear Time) algorithm.
        
        Args:
            ts: Time series
            
        Returns:
            Change point indices
        """
        # Convert to list
        if hasattr(ts, 'tolist'):
            ts_list = ts.tolist()
        elif isinstance(ts, list):
            ts_list = ts
        else:
            ts_list = list(ts)
        
        n = len(ts_list)
        if n < 2 * self.min_size:
            return []
        
        # Simplified PELT: find points with maximum change in mean
        change_points = []
        
        # Sliding window to detect mean changes
        for i in range(self.min_size, n - self.min_size):
            # Compare means before and after
            before = ts_list[max(0, i - self.min_size):i]
            after = ts_list[i:min(n, i + self.min_size)]
            
            mean_before = sum(before) / len(before) if before else 0
            mean_after = sum(after) / len(after) if after else 0
            
            # Change score
            change_score = abs(mean_after - mean_before)
            
            # If change exceeds threshold, mark as change point
            if change_score > self.penalty:
                change_points.append(i)
        
        return change_points
        
    def binary_segmentation(self, ts: Any) -> List[int]:
        """Binary segmentation algorithm"""
        # Convert to list
        if hasattr(ts, 'tolist'):
            ts_list = ts.tolist()
        elif isinstance(ts, list):
            ts_list = ts
        else:
            ts_list = list(ts)
        
        change_points = []
        
        def find_best_split(segment, start_idx):
            if len(segment) < 2 * self.min_size:
                return None
            
            best_split = None
            best_score = 0
            
            for i in range(self.min_size, len(segment) - self.min_size):
                left = segment[:i]
                right = segment[i:]
                
                mean_left = sum(left) / len(left)
                mean_right = sum(right) / len(right)
                
                score = abs(mean_right - mean_left)
                
                if score > best_score:
                    best_score = score
                    best_split = start_idx + i
            
            if best_score > self.penalty:
                return best_split
            return None
        
        # Recursively split
        def recursive_split(segment, start_idx):
            split = find_best_split(segment, start_idx)
            if split is not None:
                change_points.append(split)
                mid = split - start_idx
                recursive_split(segment[:mid], start_idx)
                recursive_split(segment[mid:], split)
        
        recursive_split(ts_list, 0)
        return sorted(change_points)
    
    def window_based(self, ts: Any) -> List[int]:
        """Simple window-based change detection"""
        if hasattr(ts, 'tolist'):
            ts_list = ts.tolist()
        elif isinstance(ts, list):
            ts_list = ts
        else:
            ts_list = list(ts)
        
        change_points = []
        window = self.min_size
        
        for i in range(window, len(ts_list) - window):
            before = ts_list[i-window:i]
            after = ts_list[i:i+window]
            
            mean_before = sum(before) / len(before)
            mean_after = sum(after) / len(after)
            
            if abs(mean_after - mean_before) > self.penalty:
                change_points.append(i)
        
        return change_points


@dataclass
class SeasonalHybridESD:
    """
    Seasonal Hybrid ESD (S-H-ESD).
    
    Extension of Generalized ESD for seasonal time series.
    Decomposes series, applies ESD to residuals.
    """
    max_anomalies: int = 10
    alpha: float = 0.05
    seasonal_period: Optional[int] = None
    
    def fit_predict(self, ts: Any) -> List[int]:
        """
        Detect anomalies in seasonal time series.
        
        Args:
            ts: Time series
            
        Returns:
            Anomaly indices
        """
        # Convert to list
        if hasattr(ts, 'tolist'):
            ts_list = ts.tolist()
        elif isinstance(ts, list):
            ts_list = ts
        else:
            ts_list = list(ts)
        
        if len(ts_list) == 0:
            return []
        
        # Decompose time series
        trend, seasonal, residual = self.decompose(ts_list)
        
        # Apply ESD to residuals
        outlier_indices = []
        working_residuals = residual[:]
        original_indices = list(range(len(residual)))
        
        for _ in range(min(self.max_anomalies, len(residual) - 2)):
            if len(working_residuals) < 3:
                break
            
            # Compute mean and std
            mean = sum(working_residuals) / len(working_residuals)
            variance = sum((x - mean) ** 2 for x in working_residuals) / len(working_residuals)
            std = variance ** 0.5 if variance > 0 else 1e-10
            
            # Find point with maximum deviation
            max_dev = 0
            max_idx = 0
            for i, r in enumerate(working_residuals):
                dev = abs(r - mean)
                if dev > max_dev:
                    max_dev = dev
                    max_idx = i
            
            # Test statistic
            R = max_dev / std
            
            # Critical value (simplified)
            n = len(working_residuals)
            critical = 3.0  # Simplified threshold
            
            if R > critical:
                original_idx = original_indices[max_idx]
                outlier_indices.append(original_idx)
                working_residuals.pop(max_idx)
                original_indices.pop(max_idx)
            else:
                break
        
        # Convert to binary labels
        labels = [1 if i in outlier_indices else 0 for i in range(len(ts_list))]
        return labels
        
    def decompose(self, ts: Any) -> Tuple[Any, Any, Any]:
        """
        Decompose time series.
        
        Args:
            ts: Time series
            
        Returns:
            (trend, seasonal, residual)
        """
        # Simple moving average decomposition
        n = len(ts)
        
        # Determine period
        if self.seasonal_period is None:
            period = max(2, n // 10)  # Guess period
        else:
            period = self.seasonal_period
        
        # Trend: moving average
        trend = []
        for i in range(n):
            start = max(0, i - period // 2)
            end = min(n, i + period // 2 + 1)
            window = ts[start:end]
            trend.append(sum(window) / len(window))
        
        # Detrended
        detrended = [ts[i] - trend[i] for i in range(n)]
        
        # Seasonal: average by period
        seasonal = [0.0] * n
        if period > 0:
            for i in range(period):
                values = [detrended[j] for j in range(i, n, period)]
                avg = sum(values) / len(values) if values else 0
                for j in range(i, n, period):
                    seasonal[j] = avg
        
        # Residual
        residual = [ts[i] - trend[i] - seasonal[i] for i in range(n)]
        
        return trend, seasonal, residual


@dataclass
class ARIMA_Anomaly:
    """
    ARIMA-based anomaly detection.
    
    Fits ARIMA model and identifies points with
    large prediction errors as anomalies.
    """
    order: Tuple[int, int, int] = (1, 0, 1)  # (p, d, q)
    seasonal_order: Optional[Tuple[int, int, int, int]] = None
    threshold: float = 3.0  # Std devs for anomaly
    
    def fit(self, ts: Any) -> 'ARIMA_Anomaly':
        """
        Fit ARIMA model.
        
        Args:
            ts: Training time series
            
        Returns:
            Fitted detector
        """
        # Convert to list
        if hasattr(ts, 'tolist'):
            self.ts_train_ = ts.tolist()
        elif isinstance(ts, list):
            self.ts_train_ = ts
        else:
            self.ts_train_ = list(ts)
        
        # Simplified ARIMA: use moving average as prediction
        # In production, use statsmodels.tsa.arima.model.ARIMA
        p, d, q = self.order
        
        # Store parameters
        self.p_ = p
        self.d_ = d
        self.q_ = q
        
        # Compute statistics for threshold
        errors = self.prediction_error(self.ts_train_)
        if errors:
            mean_error = sum(errors) / len(errors)
            var_error = sum((e - mean_error) ** 2 for e in errors) / len(errors)
            self.error_std_ = var_error ** 0.5 if var_error > 0 else 1.0
        else:
            self.error_std_ = 1.0
        
        return self
        
    def predict(self, ts: Any) -> List[int]:
        """
        Detect anomalies.
        
        Args:
            ts: Time series to analyze
            
        Returns:
            Anomaly labels
        """
        errors = self.prediction_error(ts)
        threshold = self.threshold * self.error_std_ if hasattr(self, 'error_std_') else self.threshold
        return [1 if abs(e) > threshold else 0 for e in errors]
        
    def prediction_error(self, ts: Any) -> List[float]:
        """
        Compute prediction errors.
        
        Args:
            ts: Time series
            
        Returns:
            Prediction errors
        """
        # Convert to list
        if hasattr(ts, 'tolist'):
            ts_list = ts.tolist()
        elif isinstance(ts, list):
            ts_list = ts
        else:
            ts_list = list(ts)
        
        if len(ts_list) == 0:
            return []
        
        # Simplified AR prediction: use moving average
        p = self.p_ if hasattr(self, 'p_') else self.order[0]
        errors = []
        
        for i in range(len(ts_list)):
            if i < p:
                # Not enough history, use mean
                if i > 0:
                    prediction = sum(ts_list[:i]) / i
                else:
                    prediction = ts_list[0]
            else:
                # AR prediction: weighted average of past p values
                prediction = sum(ts_list[i-p:i]) / p
            
            error = ts_list[i] - prediction
            errors.append(error)
        
        return errors


@dataclass
class STLDecompositionAnomaly:
    """
    STL Decomposition-based anomaly detection.
    
    Uses STL to decompose series, identifies anomalies
    in residuals.
    """
    seasonal_period: int = 12
    seasonal_deg: int = 1
    trend_deg: int = 1
    threshold: float = 3.0
    
    def fit_predict(self, ts: Any) -> List[int]:
        """
        Detect anomalies using STL decomposition.
        
        Args:
            ts: Time series
            
        Returns:
            Anomaly labels
        """
        # Convert to list
        if hasattr(ts, 'tolist'):
            ts_list = ts.tolist()
        elif isinstance(ts, list):
            ts_list = ts
        else:
            ts_list = list(ts)
        
        # Decompose
        trend, seasonal, residual = self.decompose(ts_list)
        
        # Detect anomalies in residuals
        return self.detect_residual_anomalies(residual)
        
    def decompose(self, ts: Any) -> Tuple[Any, Any, Any]:
        """
        STL decomposition.
        
        Args:
            ts: Time series
            
        Returns:
            (trend, seasonal, residual)
        """
        # Simplified STL: use LOESS-like smoothing
        # In production, use statsmodels.tsa.seasonal.STL
        n = len(ts)
        period = self.seasonal_period
        
        # Trend: moving average with larger window
        trend_window = max(period * 2 + 1, 7)
        trend = []
        for i in range(n):
            start = max(0, i - trend_window // 2)
            end = min(n, i + trend_window // 2 + 1)
            window = ts[start:end]
            trend.append(sum(window) / len(window))
        
        # Detrended
        detrended = [ts[i] - trend[i] for i in range(n)]
        
        # Seasonal component: cycle-subseries means
        seasonal = [0.0] * n
        for i in range(period):
            # Get all values at this phase
            phase_values = [detrended[j] for j in range(i, n, period)]
            phase_mean = sum(phase_values) / len(phase_values) if phase_values else 0
            
            # Assign to all points at this phase
            for j in range(i, n, period):
                seasonal[j] = phase_mean
        
        # Center seasonal component
        seasonal_mean = sum(seasonal) / n if n > 0 else 0
        seasonal = [s - seasonal_mean for s in seasonal]
        
        # Residual
        residual = [ts[i] - trend[i] - seasonal[i] for i in range(n)]
        
        return trend, seasonal, residual
        
    def detect_residual_anomalies(self, residuals: Any) -> List[int]:
        """Detect anomalies in residuals"""
        # Convert to list
        if hasattr(residuals, 'tolist'):
            res_list = residuals.tolist()
        elif isinstance(residuals, list):
            res_list = residuals
        else:
            res_list = list(residuals)
        
        if len(res_list) == 0:
            return []
        
        # Compute statistics
        mean = sum(res_list) / len(res_list)
        variance = sum((r - mean) ** 2 for r in res_list) / len(res_list)
        std = variance ** 0.5 if variance > 0 else 1e-10
        
        # Threshold-based detection
        labels = []
        for r in res_list:
            z_score = abs(r - mean) / std
            labels.append(1 if z_score > self.threshold else 0)
        
        return labels

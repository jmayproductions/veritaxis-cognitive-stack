"""
Core Anomaly Detection Module
==============================

Fundamental concepts for anomaly and outlier detection.
"""

from typing import List, Optional, Any, Dict
from dataclasses import dataclass
from enum import Enum


class AnomalyType(Enum):
    """Types of anomalies"""
    POINT = "point"  # Individual anomalous data point
    CONTEXTUAL = "contextual"  # Anomalous in specific context
    COLLECTIVE = "collective"  # Group of points anomalous together


class AnomalyLabel(Enum):
    """Anomaly classification labels"""
    NORMAL = 0
    ANOMALY = 1
    NOVELTY = 2  # New pattern not seen in training


@dataclass
class Anomaly:
    """
    Detected anomaly.
    """
    index: int  # Index of anomalous point
    score: float  # Anomaly score (higher = more anomalous)
    label: AnomalyLabel = AnomalyLabel.ANOMALY
    type: AnomalyType = AnomalyType.POINT
    explanation: Optional[str] = None
    
    @property
    def is_outlier(self) -> bool:
        """Check if this is an outlier"""
        return self.label == AnomalyLabel.ANOMALY
    
    @property
    def is_novel(self) -> bool:
        """Check if this is a novelty"""
        return self.label == AnomalyLabel.NOVELTY


@dataclass
class AnomalyScore:
    """
    Anomaly scores for dataset.
    """
    scores: List[float]  # Anomaly score for each point
    threshold: Optional[float] = None
    
    def get_anomalies(self, threshold: Optional[float] = None) -> List[int]:
        """
        Get indices of anomalies above threshold.
        
        Args:
            threshold: Score threshold (uses self.threshold if None)
            
        Returns:
            Indices of anomalies
        """
        thresh = threshold if threshold is not None else self.threshold
        if thresh is None:
            raise ValueError("No threshold specified")
        return [i for i, score in enumerate(self.scores) if score > thresh]
    
    @property
    def max_score(self) -> float:
        """Maximum anomaly score"""
        return max(self.scores) if self.scores else 0.0
    
    @property
    def min_score(self) -> float:
        """Minimum anomaly score"""
        return min(self.scores) if self.scores else 0.0


class OutlierDetector:
    """
    Base class for outlier detection algorithms.
    
    Outlier detection: identify abnormal points in the training data.
    """
    
    def __init__(self, contamination: float = 0.1):
        """
        Initialize outlier detector.
        
        Args:
            contamination: Expected proportion of outliers
        """
        self.contamination = contamination
        self.threshold_ = None
        
    def fit(self, X: Any) -> 'OutlierDetector':
        """
        Fit detector on data.
        
        Args:
            X: Training data
            
        Returns:
            Fitted detector
        """
        # Default implementation: compute scores and set threshold
        scores = self.score_samples(X)
        sorted_scores = sorted(scores.scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        self.threshold_ = sorted_scores[-n_outliers] if len(sorted_scores) > n_outliers else sorted_scores[-1]
        return self
        
    def predict(self, X: Any) -> List[int]:
        """
        Predict outliers (1 = outlier, 0 = normal).
        
        Args:
            X: Data to predict
            
        Returns:
            Outlier labels
        """
        scores = self.score_samples(X)
        threshold = self.threshold_ if self.threshold_ is not None else scores.max_score * 0.9
        return [1 if score > threshold else 0 for score in scores.scores]
        
    def fit_predict(self, X: Any) -> List[int]:
        """Fit and predict"""
        self.fit(X)
        return self.predict(X)
        
    def score_samples(self, X: Any) -> AnomalyScore:
        """
        Compute anomaly scores.
        
        Args:
            X: Data points
            
        Returns:
            Anomaly scores
        """
        # Default: return zeros (subclasses should override)
        if hasattr(X, '__len__'):
            n = len(X)
        else:
            n = 0
        return AnomalyScore(scores=[0.0] * n, threshold=self.threshold_)


class NoveltyDetector:
    """
    Base class for novelty detection algorithms.
    
    Novelty detection: identify new patterns in test data
    that weren't present in training data.
    """
    
    def __init__(self, nu: float = 0.1):
        """
        Initialize novelty detector.
        
        Args:
            nu: Upper bound on fraction of training errors
        """
        self.nu = nu
        self.fitted = False
        
    def fit(self, X: Any) -> 'NoveltyDetector':
        """
        Fit detector on normal data.
        
        Args:
            X: Normal training data (no anomalies)
            
        Returns:
            Fitted detector
        """
        # Default implementation
        self.fitted = True
        return self
        
    def predict(self, X: Any) -> List[int]:
        """
        Predict novelties (1 = novelty, 0 = normal).
        
        Args:
            X: New data to test
            
        Returns:
            Novelty labels
        """
        if not self.fitted:
            raise RuntimeError("Detector must be fitted before prediction")
        
        scores = self.score_samples(X)
        threshold = scores.threshold if scores.threshold is not None else scores.max_score * 0.9
        return [1 if score > threshold else 0 for score in scores.scores]
        
    def score_samples(self, X: Any) -> AnomalyScore:
        """Compute novelty scores"""
        # Default: return zeros
        if hasattr(X, '__len__'):
            n = len(X)
        else:
            n = 0
        return AnomalyScore(scores=[0.0] * n)


class AnomalyDetectionModule:
    """
    Main module for anomaly detection operations.
    
    Provides unified interface for:
    - Statistical outlier detection
    - Proximity-based methods (LOF, KNN)
    - Projection-based methods (PCA, One-Class SVM)
    - Ensemble methods (Isolation Forest)
    - Time series anomaly detection
    """
    
    def __init__(self):
        """Initialize anomaly detection module"""
        self.detectors: Dict[str, Any] = {}
        
    def detect_anomalies(
        self,
        data: Any,
        method: str = "isolation_forest",
        contamination: float = 0.1,
        **kwargs
    ) -> List[Anomaly]:
        """
        Detect anomalies using specified method.
        
        Args:
            data: Data to analyze
            method: Detection method
            contamination: Expected anomaly proportion
            **kwargs: Method-specific parameters
            
        Returns:
            List of detected anomalies
        """
        # Import detector based on method
        detector = None
        
        if method == "isolation_forest":
            from .ensemble import IsolationForest
            detector = IsolationForest(contamination=contamination, **kwargs)
        elif method == "lof":
            from .proximity import LocalOutlierFactor
            detector = LocalOutlierFactor(contamination=contamination, **kwargs)
        elif method == "knn":
            from .proximity import KNNOutlierDetection
            detector = KNNOutlierDetection(contamination=contamination, **kwargs)
        elif method == "pca":
            from .projection import PCAOutlierDetection
            detector = PCAOutlierDetection(contamination=contamination, **kwargs)
        elif method == "one_class_svm":
            from .projection import OneClassSVM
            detector = OneClassSVM(**kwargs)
        elif method == "zscore":
            from .statistical import ZScore
            detector = ZScore(**kwargs)
        elif method == "iqr":
            from .statistical import IQRMethod
            detector = IQRMethod(**kwargs)
        else:
            raise ValueError(f"Unknown method: {method}")
        
        # Fit and predict
        predictions = detector.fit_predict(data)
        
        # Get scores if available
        if hasattr(detector, 'score_samples'):
            scores = detector.score_samples(data)
            if isinstance(scores, AnomalyScore):
                score_list = scores.scores
            elif hasattr(scores, '__iter__'):
                score_list = list(scores)
            else:
                score_list = [float(s) for s in predictions]
        else:
            score_list = [float(p) for p in predictions]
        
        # Create Anomaly objects
        anomalies = []
        for i, (pred, score) in enumerate(zip(predictions, score_list)):
            if pred == 1 or pred == -1:  # Anomaly
                anomaly = Anomaly(
                    index=i,
                    score=score,
                    label=AnomalyLabel.ANOMALY,
                    type=AnomalyType.POINT,
                    explanation=f"Detected by {method}"
                )
                anomalies.append(anomaly)
        
        return anomalies
        
    def evaluate_detector(
        self,
        predictions: List[int],
        ground_truth: List[int]
    ) -> Dict[str, float]:
        """
        Evaluate detector performance.
        
        Args:
            predictions: Predicted labels
            ground_truth: True labels
            
        Returns:
            Metrics (precision, recall, F1, AUC)
        """
        # Convert to binary (1 = anomaly, 0 = normal)
        pred_binary = [1 if p != 0 else 0 for p in predictions]
        gt_binary = [1 if g != 0 else 0 for g in ground_truth]
        
        # Compute confusion matrix elements
        tp = sum(1 for p, g in zip(pred_binary, gt_binary) if p == 1 and g == 1)
        fp = sum(1 for p, g in zip(pred_binary, gt_binary) if p == 1 and g == 0)
        tn = sum(1 for p, g in zip(pred_binary, gt_binary) if p == 0 and g == 0)
        fn = sum(1 for p, g in zip(pred_binary, gt_binary) if p == 0 and g == 1)
        
        # Compute metrics
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        accuracy = (tp + tn) / len(predictions) if len(predictions) > 0 else 0.0
        
        return {
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "accuracy": accuracy,
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn
        }
        
    def calibrate_threshold(
        self,
        scores: List[float],
        contamination: float
    ) -> float:
        """
        Calibrate decision threshold.
        
        Args:
            scores: Anomaly scores
            contamination: Target contamination rate
            
        Returns:
            Optimal threshold
        """
        if not scores:
            return 0.0
        
        # Sort scores
        sorted_scores = sorted(scores)
        
        # Find threshold at contamination percentile
        n_outliers = max(1, int(contamination * len(sorted_scores)))
        threshold_idx = len(sorted_scores) - n_outliers
        
        if threshold_idx >= len(sorted_scores):
            threshold_idx = len(sorted_scores) - 1
        if threshold_idx < 0:
            threshold_idx = 0
        
        return sorted_scores[threshold_idx]

"""
Ensemble Anomaly Detection Module
===================================

Ensemble methods for robust anomaly detection.
"""

from typing import Optional, Any, List
from dataclasses import dataclass


@dataclass
class IsolationForest:
    """
    Isolation Forest.
    
    Isolates anomalies by randomly selecting features and
    split values. Anomalies are easier to isolate (require
    fewer splits).
    """
    n_estimators: int = 100
    max_samples: int = 256
    contamination: float = 0.1
    max_features: float = 1.0
    bootstrap: bool = False
    random_state: Optional[int] = None
    
    # Fitted attributes
    estimators_: Optional[List[Any]] = None
    
    def fit(self, X: Any) -> 'IsolationForest':
        """
        Fit Isolation Forest.
        
        Args:
            X: Training data
            
        Returns:
            Fitted detector
        """
        import random
        
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if self.random_state is not None:
            random.seed(self.random_state)
        
        # Build isolation trees
        self.estimators_ = []
        n_samples = len(X_list)
        sample_size = min(self.max_samples, n_samples)
        
        for _ in range(self.n_estimators):
            # Sample data
            if self.bootstrap:
                sample = random.choices(X_list, k=sample_size)
            else:
                sample = random.sample(X_list, min(sample_size, n_samples))
            
            # Build isolation tree
            tree = self._build_tree(sample, depth=0, max_depth=int(2 ** 0.5 * sample_size))
            self.estimators_.append(tree)
        
        # Compute threshold
        scores = self.score_samples(X_list)
        sorted_scores = sorted(scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        self.threshold_ = sorted_scores[n_outliers] if len(sorted_scores) > n_outliers else sorted_scores[0]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """
        Predict outliers.
        
        Args:
            X: Data to predict
            
        Returns:
            Labels (1 = normal, -1 = outlier)
        """
        scores = self.score_samples(X)
        threshold = self.threshold_ if hasattr(self, 'threshold_') else sum(scores) / len(scores)
        return [-1 if score < threshold else 1 for score in scores]
        
    def score_samples(self, X: Any) -> List[float]:
        """
        Compute anomaly scores.
        
        Args:
            X: Data points
            
        Returns:
            Anomaly scores (lower = more anomalous)
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if not self.estimators_:
            return [0.0] * len(X_list)
        
        # Compute average path length for each point
        scores = []
        for point in X_list:
            path_lengths = [self.path_length(point, tree) for tree in self.estimators_]
            avg_path_length = sum(path_lengths) / len(path_lengths)
            
            # Normalize by expected path length
            # Anomaly score: shorter paths = more anomalous
            # Return negative so lower = more anomalous
            scores.append(-avg_path_length)
        
        return scores
        
    def decision_function(self, X: Any) -> List[float]:
        """
        Compute decision function.
        
        Args:
            X: Data points
            
        Returns:
            Decision values (negative = outlier)
        """
        return self.score_samples(X)
        
    def path_length(self, x: Any, tree: Any) -> float:
        """
        Compute path length for a point in a tree.
        
        Args:
            x: Data point
            tree: Isolation tree
            
        Returns:
            Path length
        """
        if not isinstance(tree, dict):
            return 0.0
        
        # Traverse tree
        depth = 0
        node = tree
        
        while 'feature' in node:
            depth += 1
            feature_idx = node['feature']
            split_value = node['split_value']
            
            if x[feature_idx] < split_value:
                node = node.get('left', {})
            else:
                node = node.get('right', {})
            
            if not isinstance(node, dict) or 'feature' not in node:
                break
        
        return depth
    
    def _build_tree(self, X: List[Any], depth: int, max_depth: int) -> dict:
        """Build an isolation tree recursively"""
        import random
        
        if depth >= max_depth or len(X) <= 1:
            return {'size': len(X)}
        
        # Select random feature
        n_features = len(X[0])
        feature_idx = random.randint(0, n_features - 1)
        
        # Get min and max values for this feature
        feature_values = [point[feature_idx] for point in X]
        min_val = min(feature_values)
        max_val = max(feature_values)
        
        if min_val == max_val:
            return {'size': len(X)}
        
        # Random split value
        split_value = random.uniform(min_val, max_val)
        
        # Split data
        left = [point for point in X if point[feature_idx] < split_value]
        right = [point for point in X if point[feature_idx] >= split_value]
        
        return {
            'feature': feature_idx,
            'split_value': split_value,
            'left': self._build_tree(left, depth + 1, max_depth),
            'right': self._build_tree(right, depth + 1, max_depth)
        }


@dataclass
class FeatureBagging:
    """
    Feature Bagging for outlier detection.
    
    Combines multiple outlier detectors trained on
    different feature subsets.
    """
    base_estimator: Optional[Any] = None
    n_estimators: int = 10
    max_features: float = 1.0
    contamination: float = 0.1
    random_state: Optional[int] = None
    
    def fit(self, X: Any) -> 'FeatureBagging':
        """
        Fit feature bagging ensemble.
        
        Args:
            X: Training data
            
        Returns:
            Fitted detector
        """
        import random
        
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if self.random_state is not None:
            random.seed(self.random_state)
        
        n_features = len(X_list[0]) if X_list else 0
        n_features_per_estimator = max(1, int(self.max_features * n_features))
        
        self.estimators_ = []
        self.feature_subsets_ = []
        
        # Create simplified detectors (using distance-based outlier detection)
        for _ in range(self.n_estimators):
            # Select random feature subset
            feature_subset = random.sample(range(n_features), n_features_per_estimator)
            self.feature_subsets_.append(feature_subset)
            
            # Extract features
            X_subset = [[point[i] for i in feature_subset] for point in X_list]
            
            # Fit base estimator (simplified: use distance-based)
            # In production, use actual base_estimator
            estimator = self._create_base_estimator()
            estimator.fit(X_subset)
            self.estimators_.append(estimator)
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers"""
        scores = self.score_samples(X)
        
        # Threshold based on contamination
        sorted_scores = sorted(scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        threshold = sorted_scores[-n_outliers] if len(sorted_scores) > n_outliers else sorted_scores[-1]
        
        return [1 if score >= threshold else 0 for score in scores]
        
    def score_samples(self, X: Any) -> List[float]:
        """Compute ensemble anomaly scores"""
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if not self.estimators_:
            return [0.0] * len(X_list)
        
        # Average scores from all estimators
        n_samples = len(X_list)
        ensemble_scores = [0.0] * n_samples
        
        for estimator, feature_subset in zip(self.estimators_, self.feature_subsets_):
            # Extract features
            X_subset = [[point[i] for i in feature_subset] for point in X_list]
            
            # Get scores from estimator
            scores = estimator.score(X_subset)
            
            # Add to ensemble
            for i in range(n_samples):
                ensemble_scores[i] += scores[i]
        
        # Average
        return [s / len(self.estimators_) for s in ensemble_scores]
    
    def _create_base_estimator(self):
        """Create a simple base estimator"""
        class SimpleOutlierDetector:
            def fit(self, X):
                self.X_train_ = X
                # Compute center
                n = len(X)
                d = len(X[0]) if X else 0
                self.center_ = [sum(X[i][j] for i in range(n)) / n for j in range(d)]
                return self
            
            def score(self, X):
                # Distance from center
                scores = []
                for point in X:
                    dist = sum((point[i] - self.center_[i]) ** 2 for i in range(len(point))) ** 0.5
                    scores.append(dist)
                return scores
        
        return SimpleOutlierDetector()


@dataclass
class LSCP:
    """
    Locally Selective Combination in Parallel (LSCP).
    
    Selects best detectors for each test instance based
    on local region performance.
    """
    detector_list: List[Any] = None
    n_bins: int = 10
    contamination: float = 0.1
    
    def __post_init__(self):
        if self.detector_list is None:
            self.detector_list = []
    
    def fit(self, X: Any) -> 'LSCP':
        """
        Fit LSCP ensemble.
        
        Args:
            X: Training data
            
        Returns:
            Fitted ensemble
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            self.X_train_ = X.tolist()
        else:
            self.X_train_ = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Fit all detectors
        for detector in self.detector_list:
            detector.fit(self.X_train_)
        
        # Compute local regions (simplified binning)
        n_features = len(self.X_train_[0]) if self.X_train_ else 0
        
        # Create bins for each feature
        self.bins_ = []
        for j in range(n_features):
            feature_values = sorted([point[j] for point in self.X_train_])
            bin_size = len(feature_values) // self.n_bins
            bins = [feature_values[i * bin_size] for i in range(self.n_bins)]
            bins.append(feature_values[-1] + 1)  # Upper bound
            self.bins_.append(bins)
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers"""
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        predictions = []
        for point in X_list:
            # Select best detectors for this point
            selected_detectors = self.select_detectors(point)
            
            # Average predictions
            if selected_detectors:
                votes = [d.predict([point])[0] for d in selected_detectors]
                # Majority vote
                prediction = 1 if sum(votes) > len(votes) / 2 else 0
            else:
                prediction = 0
            
            predictions.append(prediction)
        
        return predictions
        
    def select_detectors(self, x: Any) -> List[Any]:
        """
        Select best detectors for a point.
        
        Args:
            x: Test point
            
        Returns:
            Selected detectors
        """
        # Find local region
        # Simplified: select detectors based on feature bins
        
        # For simplicity, select top 50% of detectors
        # In production, evaluate detector performance in local region
        n_select = max(1, len(self.detector_list) // 2)
        
        # Score detectors by their performance (simplified)
        # For now, just return first n_select detectors
        return self.detector_list[:n_select]


class AnomalyEnsemble:
    """
    Generic anomaly detection ensemble.
    """
    
    def __init__(self, detectors: List[Any], combination: str = "average"):
        """
        Initialize ensemble.
        
        Args:
            detectors: List of base detectors
            combination: 'average', 'max', 'weighted_average'
        """
        self.detectors = detectors
        self.combination = combination
        
    def fit(self, X: Any) -> 'AnomalyEnsemble':
        """
        Fit all detectors.
        
        Args:
            X: Training data
            
        Returns:
            Fitted ensemble
        """
        for detector in self.detectors:
            detector.fit(X)
        return self
        
    def predict(self, X: Any) -> List[int]:
        """
        Combine predictions.
        
        Args:
            X: Data to predict
            
        Returns:
            Combined predictions
        """
        # Get all predictions
        all_predictions = [detector.predict(X) for detector in self.detectors]
        
        # Combine based on strategy
        n_samples = len(all_predictions[0]) if all_predictions else 0
        combined = []
        
        for i in range(n_samples):
            votes = [pred[i] for pred in all_predictions]
            
            if self.combination == "average" or self.combination == "weighted_average":
                # Majority vote
                combined.append(1 if sum(votes) > len(votes) / 2 else 0)
            elif self.combination == "max":
                # Any detector says outlier
                combined.append(1 if any(v == 1 for v in votes) else 0)
            else:
                # Default: majority vote
                combined.append(1 if sum(votes) > len(votes) / 2 else 0)
        
        return combined
        
    def score_samples(self, X: Any) -> List[float]:
        """
        Combine anomaly scores.
        
        Args:
            X: Data points
            
        Returns:
            Combined scores
        """
        # Get all scores
        all_scores = []
        for detector in self.detectors:
            if hasattr(detector, 'score_samples'):
                scores = detector.score_samples(X)
            elif hasattr(detector, 'decision_function'):
                scores = detector.decision_function(X)
            else:
                # Use predictions as scores
                preds = detector.predict(X)
                scores = [float(p) for p in preds]
            all_scores.append(scores)
        
        # Combine based on strategy
        n_samples = len(all_scores[0]) if all_scores else 0
        combined = []
        
        for i in range(n_samples):
            sample_scores = [scores[i] for scores in all_scores]
            
            if self.combination == "average":
                combined.append(sum(sample_scores) / len(sample_scores))
            elif self.combination == "max":
                combined.append(max(sample_scores))
            elif self.combination == "weighted_average":
                # Equal weights for now
                combined.append(sum(sample_scores) / len(sample_scores))
            else:
                combined.append(sum(sample_scores) / len(sample_scores))
        
        return combined

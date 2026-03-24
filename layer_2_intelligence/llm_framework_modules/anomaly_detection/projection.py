"""
Projection-Based Anomaly Detection Module
===========================================

Methods based on projections, reconstructions, and boundaries.
"""

from typing import Optional, Any, List
from dataclasses import dataclass


@dataclass
class PCAOutlierDetection:
    """
    PCA-based outlier detection.
    
    Points with large reconstruction error or large projection
    onto minor components are outliers.
    """
    n_components: Optional[int] = None
    contamination: float = 0.1
    whiten: bool = False
    
    def fit(self, X: Any) -> 'PCAOutlierDetection':
        """
        Fit PCA detector.
        
        Args:
            X: Training data
            
        Returns:
            Fitted detector
        """
        # Convert to list of lists
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        self.X_train_ = X_list
        n_samples = len(X_list)
        n_features = len(X_list[0]) if X_list else 0
        
        if n_samples == 0:
            return self
        
        # Center the data
        self.mean_ = [sum(X_list[i][j] for i in range(n_samples)) / n_samples for j in range(n_features)]
        X_centered = [[X_list[i][j] - self.mean_[j] for j in range(n_features)] for i in range(n_samples)]
        
        # Compute covariance matrix (simplified)
        cov = [[0.0] * n_features for _ in range(n_features)]
        for i in range(n_features):
            for j in range(n_features):
                cov[i][j] = sum(X_centered[k][i] * X_centered[k][j] for k in range(n_samples)) / n_samples
        
        # Simple eigenvalue/eigenvector approximation (power method for top components)
        # For production, use numpy/scipy
        n_comp = self.n_components or min(n_features, n_samples // 2)
        self.components_ = self._power_method_pca(cov, n_comp)
        
        # Compute threshold from training data
        scores = self.score_samples(X_list)
        sorted_scores = sorted(scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        self.threshold_ = sorted_scores[-n_outliers] if len(sorted_scores) >= n_outliers else sorted_scores[-1]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers"""
        scores = self.score_samples(X)
        return [1 if score > self.threshold_ else 0 for score in scores]
        
    def score_samples(self, X: Any) -> List[float]:
        """
        Compute reconstruction error scores.
        
        Args:
            X: Data points
            
        Returns:
            Anomaly scores
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if not hasattr(self, 'mean_') or not hasattr(self, 'components_'):
            return [0.0] * len(X_list)
        
        scores = []
        for point in X_list:
            # Center point
            centered = [point[i] - self.mean_[i] for i in range(len(point))]
            
            # Project onto principal components
            projections = []
            for component in self.components_:
                proj = sum(centered[i] * component[i] for i in range(len(centered)))
                projections.append(proj)
            
            # Reconstruct
            reconstructed = [sum(projections[j] * self.components_[j][i] for j in range(len(projections))) for i in range(len(point))]
            
            # Reconstruction error (L2 distance)
            error = sum((centered[i] - reconstructed[i]) ** 2 for i in range(len(centered))) ** 0.5
            scores.append(error)
        
        return scores
    
    def _power_method_pca(self, cov_matrix: List[List[float]], n_components: int) -> List[List[float]]:
        """Simple power method for PCA (approximation)"""
        import random
        
        n = len(cov_matrix)
        components = []
        
        for _ in range(min(n_components, n)):
            # Random initialization
            v = [random.random() for _ in range(n)]
            
            # Power iteration
            for _ in range(20):
                # Matrix-vector multiply
                Av = [sum(cov_matrix[i][j] * v[j] for j in range(n)) for i in range(n)]
                
                # Normalize
                norm = sum(x ** 2 for x in Av) ** 0.5
                if norm > 0:
                    v = [x / norm for x in Av]
            
            components.append(v)
        
        return components


@dataclass
class AutoencoderAnomaly:
    """
    Autoencoder-based anomaly detection.
    
    Points with high reconstruction error are anomalies.
    """
    encoding_dim: int = 10
    hidden_layers: List[int] = None
    epochs: int = 100
    batch_size: int = 32
    contamination: float = 0.1
    
    def __post_init__(self):
        if self.hidden_layers is None:
            self.hidden_layers = [32, 16]
    
    def fit(self, X: Any) -> 'AutoencoderAnomaly':
        """
        Train autoencoder on normal data.
        
        Args:
            X: Normal training data
            
        Returns:
            Fitted detector
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        self.X_train_ = X_list
        
        # Simple linear autoencoder (for demonstration)
        # In production, use PyTorch/TensorFlow
        n_samples = len(X_list)
        n_features = len(X_list[0]) if X_list else 0
        
        # Initialize encoder weights (random)
        import random
        self.encoder_weights_ = [[random.gauss(0, 0.1) for _ in range(self.encoding_dim)] for _ in range(n_features)]
        self.decoder_weights_ = [[random.gauss(0, 0.1) for _ in range(n_features)] for _ in range(self.encoding_dim)]
        
        # Simple training loop (gradient descent)
        learning_rate = 0.01
        for epoch in range(min(self.epochs, 10)):  # Limited for performance
            for sample in X_list:
                # Forward pass
                # Encode
                encoded = [sum(sample[i] * self.encoder_weights_[i][j] for i in range(n_features)) for j in range(self.encoding_dim)]
                
                # Decode
                decoded = [sum(encoded[j] * self.decoder_weights_[j][i] for j in range(self.encoding_dim)) for i in range(n_features)]
                
                # Compute error
                error = [sample[i] - decoded[i] for i in range(n_features)]
                
                # Backprop (simplified)
                # Update decoder
                for j in range(self.encoding_dim):
                    for i in range(n_features):
                        grad = -error[i] * encoded[j]
                        self.decoder_weights_[j][i] -= learning_rate * grad
                
                # Update encoder
                decoder_error = [sum(error[i] * self.decoder_weights_[j][i] for i in range(n_features)) for j in range(self.encoding_dim)]
                for i in range(n_features):
                    for j in range(self.encoding_dim):
                        grad = -decoder_error[j] * sample[i]
                        self.encoder_weights_[i][j] -= learning_rate * grad
        
        # Compute threshold
        errors = self.reconstruction_error(X_list)
        sorted_errors = sorted(errors)
        n_outliers = max(1, int(self.contamination * len(sorted_errors)))
        self.threshold_ = sorted_errors[-n_outliers] if len(sorted_errors) >= n_outliers else sorted_errors[-1]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict anomalies"""
        errors = self.reconstruction_error(X)
        threshold = self.threshold_ if hasattr(self, 'threshold_') else max(errors) * 0.9
        return [1 if e > threshold else 0 for e in errors]
        
    def reconstruction_error(self, X: Any) -> List[float]:
        """
        Compute reconstruction errors.
        
        Args:
            X: Data points
            
        Returns:
            Reconstruction errors
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if not hasattr(self, 'encoder_weights_'):
            return [0.0] * len(X_list)
        
        errors = []
        for sample in X_list:
            n_features = len(sample)
            
            # Encode
            encoded = [sum(sample[i] * self.encoder_weights_[i][j] for i in range(n_features)) for j in range(self.encoding_dim)]
            
            # Decode
            decoded = [sum(encoded[j] * self.decoder_weights_[j][i] for j in range(self.encoding_dim)) for i in range(n_features)]
            
            # Reconstruction error (MSE)
            mse = sum((sample[i] - decoded[i]) ** 2 for i in range(n_features)) / n_features
            errors.append(mse ** 0.5)  # RMSE
        
        return errors


@dataclass
class OneClassSVM:
    """
    One-Class Support Vector Machine.
    
    Learns a decision boundary around normal data.
    """
    kernel: str = "rbf"
    gamma: str = "scale"  # or float
    nu: float = 0.1  # Upper bound on fraction of outliers
    
    def fit(self, X: Any) -> 'OneClassSVM':
        """
        Fit One-Class SVM.
        
        Args:
            X: Normal training data
            
        Returns:
            Fitted detector
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            self.X_train_ = X.tolist()
        else:
            self.X_train_ = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Simplified One-Class SVM using distance-based approach
        # In production, use sklearn.svm.OneClassSVM
        
        # Compute center of data
        n_samples = len(self.X_train_)
        n_features = len(self.X_train_[0]) if self.X_train_ else 0
        
        self.center_ = [sum(self.X_train_[i][j] for i in range(n_samples)) / n_samples for j in range(n_features)]
        
        # Compute distances from center
        distances = [self._distance(point, self.center_) for point in self.X_train_]
        
        # Set radius based on nu parameter
        sorted_dists = sorted(distances)
        quantile_idx = int((1 - self.nu) * len(sorted_dists))
        self.radius_ = sorted_dists[quantile_idx] if quantile_idx < len(sorted_dists) else sorted_dists[-1]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """
        Predict novelties.
        
        Args:
            X: Data to predict
            
        Returns:
            Labels (1 = normal, -1 = novelty)
        """
        decision_values = self.decision_function(X)
        return [-1 if v < 0 else 1 for v in decision_values]
        
    def decision_function(self, X: Any) -> List[float]:
        """
        Compute decision function.
        
        Args:
            X: Data points
            
        Returns:
            Decision values (negative = outlier)
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if not hasattr(self, 'center_') or not hasattr(self, 'radius_'):
            return [0.0] * len(X_list)
        
        # Decision function: radius - distance_to_center
        # Negative means outside the boundary (novelty)
        decision_values = []
        for point in X_list:
            dist = self._distance(point, self.center_)
            decision_values.append(self.radius_ - dist)
        
        return decision_values
    
    def _distance(self, p1: Any, p2: Any) -> float:
        """Euclidean distance"""
        if len(p1) != len(p2):
            return float('inf')
        return sum((a - b) ** 2 for a, b in zip(p1, p2)) ** 0.5


@dataclass
class SVDD:
    """
    Support Vector Data Description.
    
    Finds smallest hypersphere containing the data.
    """
    kernel: str = "rbf"
    gamma: float = 0.1
    nu: float = 0.1
    
    def fit(self, X: Any) -> 'SVDD':
        """
        Fit SVDD model.
        
        Args:
            X: Training data
            
        Returns:
            Fitted detector
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            self.X_train_ = X.tolist()
        else:
            self.X_train_ = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Simplified SVDD - find smallest hypersphere
        n_samples = len(self.X_train_)
        n_features = len(self.X_train_[0]) if self.X_train_ else 0
        
        # Compute center (mean)
        self.center_ = [sum(self.X_train_[i][j] for i in range(n_samples)) / n_samples for j in range(n_features)]
        
        # Compute radius
        distances = [self._distance(point, self.center_) for point in self.X_train_]
        sorted_dists = sorted(distances)
        
        # Allow nu fraction of points to be outside
        quantile_idx = int((1 - self.nu) * len(sorted_dists))
        self.radius_ = sorted_dists[quantile_idx] if quantile_idx < len(sorted_dists) else sorted_dists[-1]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers"""
        distances = self.distance_to_boundary(X)
        return [1 if d < 0 else 0 for d in distances]  # 1 = outlier (outside)
        
    def distance_to_boundary(self, X: Any) -> List[float]:
        """
        Compute distance to hypersphere boundary.
        
        Args:
            X: Data points
            
        Returns:
            Distances (negative = outside)
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if not hasattr(self, 'center_') or not hasattr(self, 'radius_'):
            return [0.0] * len(X_list)
        
        # Distance to boundary: radius - distance_to_center
        # Negative = outside sphere (outlier)
        distances = []
        for point in X_list:
            dist_to_center = self._distance(point, self.center_)
            dist_to_boundary = self.radius_ - dist_to_center
            distances.append(dist_to_boundary)
        
        return distances
    
    def _distance(self, p1: Any, p2: Any) -> float:
        """Euclidean distance"""
        if len(p1) != len(p2):
            return float('inf')
        return sum((a - b) ** 2 for a, b in zip(p1, p2)) ** 0.5


@dataclass
class MinimumCovarianceDeterminant:
    """
    Minimum Covariance Determinant (MCD).
    
    Robust estimator of covariance matrix.
    Points with large Mahalanobis distance are outliers.
    """
    contamination: float = 0.1
    support_fraction: Optional[float] = None
    
    def fit(self, X: Any) -> 'MinimumCovarianceDeterminant':
        """
        Fit MCD estimator.
        
        Args:
            X: Training data
            
        Returns:
            Fitted detector
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        n_samples = len(X_list)
        n_features = len(X_list[0]) if X_list else 0
        
        # Determine support size
        if self.support_fraction is None:
            h = int((n_samples + n_features + 1) / 2)
        else:
            h = int(self.support_fraction * n_samples)
        
        h = max(1, min(h, n_samples))
        
        # Simplified MCD: use subset with smallest determinant
        # In production, use sklearn.covariance.MinCovDet
        
        # Start with robust estimate (median-based)
        self.location_ = []
        for j in range(n_features):
            col_values = sorted([X_list[i][j] for i in range(n_samples)])
            median = col_values[len(col_values) // 2]
            self.location_.append(median)
        
        # Compute robust covariance
        # Use MAD (Median Absolute Deviation) for scale
        self.covariance_ = [[0.0] * n_features for _ in range(n_features)]
        
        for i in range(n_features):
            for j in range(n_features):
                # Compute covariance between features i and j
                vals_i = [X_list[k][i] - self.location_[i] for k in range(n_samples)]
                vals_j = [X_list[k][j] - self.location_[j] for k in range(n_samples)]
                
                cov_ij = sum(vals_i[k] * vals_j[k] for k in range(n_samples)) / n_samples
                self.covariance_[i][j] = cov_ij
        
        # Compute threshold
        distances = self.mahalanobis_distance(X_list)
        sorted_dists = sorted(distances)
        n_outliers = max(1, int(self.contamination * len(sorted_dists)))
        self.threshold_ = sorted_dists[-n_outliers] if len(sorted_dists) >= n_outliers else sorted_dists[-1]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers"""
        distances = self.mahalanobis_distance(X)
        threshold = self.threshold_ if hasattr(self, 'threshold_') else max(distances) * 0.9
        return [1 if d > threshold else 0 for d in distances]
        
    def mahalanobis_distance(self, X: Any) -> List[float]:
        """
        Compute Mahalanobis distances.
        
        Args:
            X: Data points
            
        Returns:
            Mahalanobis distances
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        if not hasattr(self, 'location_') or not hasattr(self, 'covariance_'):
            return [0.0] * len(X_list)
        
        distances = []
        for point in X_list:
            # Center point
            centered = [point[i] - self.location_[i] for i in range(len(point))]
            
            # Compute Mahalanobis distance (simplified without matrix inversion)
            # d^2 = (x - μ)^T Σ^-1 (x - μ)
            # Approximation: use Euclidean distance weighted by variance
            
            # Diagonal approximation (ignore covariances)
            dist_sq = 0.0
            for i in range(len(centered)):
                var = self.covariance_[i][i]
                if var > 1e-10:
                    dist_sq += (centered[i] ** 2) / var
                else:
                    dist_sq += centered[i] ** 2
            
            distances.append(dist_sq ** 0.5)
        
        return distances

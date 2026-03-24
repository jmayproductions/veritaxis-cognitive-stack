"""K-means implementation helper"""

import numpy as np
from typing import Any, List, Optional


class KMeansClustering:
    """Simplified K-means for clustering module"""
    
    def __init__(self, n_clusters: int = 8, max_iter: int = 300, tol: float = 1e-4, random_state: Optional[int] = None):
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state
        self.cluster_centers_ = None
        self.labels_ = None
        self.inertia_ = 0.0
        self.n_iter_ = 0
        
    def fit(self, X: Any) -> 'KMeansClustering':
        """Fit K-means model"""
        X = np.array(X)
        n_samples, n_features = X.shape
        
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        # Initialize centroids using k-means++
        self.cluster_centers_ = self._kmeans_plusplus_init(X)
        
        # Iterate
        for iteration in range(self.max_iter):
            # Assign points to nearest centroid
            labels = self._assign_labels(X)
            
            # Update centroids
            new_centers = np.array([
                X[labels == k].mean(axis=0) if np.any(labels == k) else self.cluster_centers_[k]
                for k in range(self.n_clusters)
            ])
            
            # Check convergence
            center_shift = np.linalg.norm(new_centers - self.cluster_centers_)
            self.cluster_centers_ = new_centers
            self.n_iter_ = iteration + 1
            
            if center_shift < self.tol:
                break
        
        # Final assignment
        self.labels_ = self._assign_labels(X)
        
        # Compute inertia
        self.inertia_ = self._compute_inertia(X, self.labels_)
        
        return self
    
    def predict(self, X: Any) -> np.ndarray:
        """Predict cluster labels"""
        X = np.array(X)
        return self._assign_labels(X)
    
    def fit_predict(self, X: Any) -> np.ndarray:
        """Fit and predict"""
        self.fit(X)
        return self.labels_
    
    def _kmeans_plusplus_init(self, X: np.ndarray) -> np.ndarray:
        """K-means++ initialization"""
        n_samples = len(X)
        centers = []
        
        # Choose first center randomly
        centers.append(X[np.random.randint(n_samples)])
        
        # Choose remaining centers
        for _ in range(1, self.n_clusters):
            # Compute distances to nearest center
            distances = np.array([
                min(np.linalg.norm(x - c) for c in centers)
                for x in X
            ])
            
            # Choose next center with probability proportional to distance squared
            probs = distances ** 2
            probs /= probs.sum()
            next_center_idx = np.random.choice(n_samples, p=probs)
            centers.append(X[next_center_idx])
        
        return np.array(centers)
    
    def _assign_labels(self, X: np.ndarray) -> np.ndarray:
        """Assign each point to nearest centroid"""
        distances = np.array([
            [np.linalg.norm(x - center) for center in self.cluster_centers_]
            for x in X
        ])
        return np.argmin(distances, axis=1)
    
    def _compute_inertia(self, X: np.ndarray, labels: np.ndarray) -> float:
        """Compute within-cluster sum of squares"""
        inertia = 0.0
        for k in range(self.n_clusters):
            cluster_points = X[labels == k]
            if len(cluster_points) > 0:
                center = self.cluster_centers_[k]
                inertia += np.sum((cluster_points - center) ** 2)
        return inertia

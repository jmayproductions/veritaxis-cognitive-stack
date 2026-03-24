"""Simplified clustering implementations"""

import numpy as np
from typing import Any, Optional, List


class AgglomerativeClustering:
    """Agglomerative hierarchical clustering"""
    
    def __init__(self, n_clusters: int = 2, linkage: str = 'ward'):
        self.n_clusters = n_clusters
        self.linkage = linkage
        self.labels_ = None
        
    def fit(self, X: Any) -> 'AgglomerativeClustering':
        """Fit agglomerative clustering"""
        X = np.array(X)
        n_samples = len(X)
        
        # Start with each point in its own cluster
        labels = np.arange(n_samples)
        
        # Merge clusters until we have n_clusters
        while len(np.unique(labels)) > self.n_clusters:
            # Find two closest clusters
            unique_labels = np.unique(labels)
            min_dist = float('inf')
            merge_pair = (0, 1)
            
            for i, label_i in enumerate(unique_labels):
                for label_j in unique_labels[i+1:]:
                    cluster_i = X[labels == label_i]
                    cluster_j = X[labels == label_j]
                    
                    # Compute linkage distance
                    if self.linkage == 'single':
                        # Minimum distance between any two points
                        dist = min(np.linalg.norm(pi - pj) 
                                 for pi in cluster_i for pj in cluster_j)
                    elif self.linkage == 'complete':
                        # Maximum distance
                        dist = max(np.linalg.norm(pi - pj)
                                 for pi in cluster_i for pj in cluster_j)
                    else:  # ward or average
                        # Average distance
                        dist = np.mean([np.linalg.norm(pi - pj)
                                      for pi in cluster_i for pj in cluster_j])
                    
                    if dist < min_dist:
                        min_dist = dist
                        merge_pair = (label_i, label_j)
            
            # Merge clusters
            labels[labels == merge_pair[1]] = merge_pair[0]
            
            # Relabel to be contiguous
            unique_labels = np.unique(labels)
            for new_label, old_label in enumerate(unique_labels):
                labels[labels == old_label] = new_label
        
        self.labels_ = labels
        return self
    
    def fit_predict(self, X: Any) -> np.ndarray:
        """Fit and predict"""
        self.fit(X)
        return self.labels_


class DBSCAN:
    """Density-based spatial clustering"""
    
    def __init__(self, eps: float = 0.5, min_samples: int = 5):
        self.eps = eps
        self.min_samples = min_samples
        self.labels_ = None
        
    def fit(self, X: Any) -> 'DBSCAN':
        """Fit DBSCAN"""
        X = np.array(X)
        n_samples = len(X)
        
        labels = np.full(n_samples, -1)  # -1 = noise
        cluster_id = 0
        
        for i in range(n_samples):
            if labels[i] != -1:
                continue
            
            # Find neighbors
            neighbors = self._find_neighbors(X, i)
            
            if len(neighbors) < self.min_samples:
                # Mark as noise (will be reassigned if reached from core point)
                continue
            
            # Start new cluster
            labels[i] = cluster_id
            
            # Expand cluster
            seed_set = list(neighbors)
            while seed_set:
                j = seed_set.pop(0)
                
                if labels[j] == -1:
                    labels[j] = cluster_id
                elif labels[j] >= 0:
                    continue
                
                labels[j] = cluster_id
                
                # Check if j is core point
                j_neighbors = self._find_neighbors(X, j)
                if len(j_neighbors) >= self.min_samples:
                    seed_set.extend([n for n in j_neighbors if n not in seed_set])
            
            cluster_id += 1
        
        self.labels_ = labels
        return self
    
    def fit_predict(self, X: Any) -> np.ndarray:
        """Fit and predict"""
        self.fit(X)
        return self.labels_
    
    def _find_neighbors(self, X: np.ndarray, point_idx: int) -> List[int]:
        """Find neighbors within eps"""
        point = X[point_idx]
        neighbors = []
        for i, other in enumerate(X):
            if np.linalg.norm(point - other) <= self.eps:
                neighbors.append(i)
        return neighbors


class GaussianMixture:
    """Gaussian Mixture Model clustering"""
    
    def __init__(self, n_components: int = 1, max_iter: int = 100):
        self.n_components = n_components
        self.max_iter = max_iter
        self.means_ = None
        self.covariances_ = None
        self.weights_ = None
        self.labels_ = None
        
    def fit(self, X: Any) -> 'GaussianMixture':
        """Fit GMM using simplified EM algorithm"""
        X = np.array(X)
        n_samples, n_features = X.shape
        
        # Initialize parameters
        from ._kmeans_impl import KMeansClustering
        kmeans = KMeansClustering(n_clusters=self.n_components)
        kmeans.fit(X)
        
        self.means_ = kmeans.cluster_centers_
        self.covariances_ = [np.eye(n_features) for _ in range(self.n_components)]
        self.weights_ = np.ones(self.n_components) / self.n_components
        
        # EM iterations (simplified - just use final k-means labels)
        self.labels_ = kmeans.labels_
        
        return self
    
    def fit_predict(self, X: Any) -> np.ndarray:
        """Fit and predict"""
        self.fit(X)
        return self.labels_
    
    def predict(self, X: Any) -> np.ndarray:
        """Predict cluster labels"""
        X = np.array(X)
        # Assign to nearest mean
        distances = np.array([
            [np.linalg.norm(x - mean) for mean in self.means_]
            for x in X
        ])
        return np.argmin(distances, axis=1)


class SpectralClustering:
    """Spectral clustering using graph Laplacian"""
    
    def __init__(self, n_clusters: int = 8, affinity: str = 'rbf'):
        self.n_clusters = n_clusters
        self.affinity = affinity
        self.labels_ = None
        
    def fit(self, X: Any) -> 'SpectralClustering':
        """Fit spectral clustering"""
        X = np.array(X)
        n_samples = len(X)
        
        # Compute affinity matrix
        if self.affinity == 'rbf':
            gamma = 1.0
            affinity_matrix = np.exp(-gamma * np.array([
                [np.linalg.norm(X[i] - X[j]) ** 2 
                 for j in range(n_samples)]
                for i in range(n_samples)
            ]))
        else:
            # Nearest neighbor
            affinity_matrix = np.zeros((n_samples, n_samples))
            for i in range(n_samples):
                distances = [np.linalg.norm(X[i] - X[j]) for j in range(n_samples)]
                nearest = np.argsort(distances)[1:11]  # 10 nearest neighbors
                affinity_matrix[i, nearest] = 1.0
        
        # Compute Laplacian
        D = np.diag(affinity_matrix.sum(axis=1))
        L = D - affinity_matrix
        
        # Compute eigenvectors
        eigenvalues, eigenvectors = np.linalg.eigh(L)
        
        # Use first k eigenvectors
        embedding = eigenvectors[:, :self.n_clusters]
        
        # Run K-means on embedding
        from ._kmeans_impl import KMeansClustering
        kmeans = KMeansClustering(n_clusters=self.n_clusters)
        self.labels_ = kmeans.fit_predict(embedding)
        
        return self
    
    def fit_predict(self, X: Any) -> np.ndarray:
        """Fit and predict"""
        self.fit(X)
        return self.labels_

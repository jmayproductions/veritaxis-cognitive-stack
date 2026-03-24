"""
Core Clustering Module
=======================

Fundamental concepts for clustering algorithms.
"""

from typing import List, Optional, Any, Dict
from dataclasses import dataclass
from enum import Enum


class ClusteringMethod(Enum):
    """Clustering algorithm types"""
    KMEANS = "kmeans"
    HIERARCHICAL = "hierarchical"
    DBSCAN = "dbscan"
    GMM = "gaussian_mixture"
    SPECTRAL = "spectral"
    AFFINITY_PROPAGATION = "affinity_propagation"


@dataclass
class Cluster:
    """
    A single cluster of data points.
    """
    id: int
    members: List[int]  # Indices of points in cluster
    centroid: Optional[Any] = None
    size: Optional[int] = None
    
    def __post_init__(self):
        if self.size is None:
            self.size = len(self.members)
    
    @property
    def is_empty(self) -> bool:
        """Check if cluster is empty"""
        return len(self.members) == 0


@dataclass
class ClusterAssignment:
    """
    Assignment of data points to clusters.
    """
    labels: List[int]  # Cluster label for each point (-1 for noise)
    n_clusters: int
    noise_points: Optional[List[int]] = None
    
    def __post_init__(self):
        if self.noise_points is None:
            self.noise_points = [i for i, label in enumerate(self.labels) if label == -1]
    
    def get_cluster_members(self, cluster_id: int) -> List[int]:
        """Get indices of points in specified cluster"""
        return [i for i, label in enumerate(self.labels) if label == cluster_id]
    
    @property
    def n_noise(self) -> int:
        """Number of noise points"""
        return len(self.noise_points)


@dataclass
class Centroid:
    """
    Cluster centroid (center point).
    """
    coordinates: Any  # Centroid coordinates
    cluster_id: int
    
    def distance_to(self, point: Any) -> float:
        """
        Compute distance to point.
        
        Args:
            point: Data point
            
        Returns:
            Distance to centroid
        """
        import numpy as np
        
        # Convert to numpy arrays
        coords = np.array(self.coordinates)
        pt = np.array(point)
        
        # Euclidean distance
        return float(np.sqrt(np.sum((coords - pt) ** 2)))


@dataclass
class SilhouetteScore:
    """
    Silhouette score for clustering quality.
    
    Score ranges from -1 to 1:
    - 1: Perfectly separated clusters
    - 0: Overlapping clusters
    - -1: Wrong clustering
    """
    overall_score: float
    per_cluster_scores: Optional[List[float]] = None
    per_sample_scores: Optional[List[float]] = None
    
    @property
    def is_good_clustering(self) -> bool:
        """Check if clustering is good (score > 0.5)"""
        return self.overall_score > 0.5


@dataclass
class DaviesBouldinIndex:
    """
    Davies-Bouldin Index for clustering quality.
    
    Lower values indicate better clustering.
    Measures average similarity between clusters.
    """
    score: float
    per_cluster_scores: Optional[List[float]] = None
    
    @property
    def is_good_clustering(self) -> bool:
        """Check if clustering is good (score < 1.0)"""
        return self.score < 1.0


class ClusteringMetrics:
    """
    Metrics for evaluating clustering quality.
    """
    
    @staticmethod
    def silhouette_score(X: Any, labels: List[int]) -> SilhouetteScore:
        """
        Compute silhouette score.
        
        Args:
            X: Data points
            labels: Cluster assignments
            
        Returns:
            Silhouette score
        """
        import numpy as np
        
        X = np.array(X)
        labels = np.array(labels)
        n_samples = len(X)
        
        # Get unique clusters (excluding noise -1)
        unique_labels = np.unique(labels)
        unique_labels = unique_labels[unique_labels != -1]
        
        if len(unique_labels) < 2:
            return SilhouetteScore(overall_score=0.0)
        
        silhouette_vals = []
        per_cluster = {}
        
        for i in range(n_samples):
            if labels[i] == -1:  # Skip noise
                continue
                
            # Points in same cluster
            same_cluster = X[labels == labels[i]]
            if len(same_cluster) > 1:
                a = np.mean([np.linalg.norm(X[i] - pt) for pt in same_cluster if not np.array_equal(pt, X[i])])
            else:
                a = 0.0
            
            # Minimum average distance to other clusters
            b = float('inf')
            for label in unique_labels:
                if label != labels[i]:
                    other_cluster = X[labels == label]
                    if len(other_cluster) > 0:
                        dist = np.mean([np.linalg.norm(X[i] - pt) for pt in other_cluster])
                        b = min(b, dist)
            
            # Silhouette coefficient
            if b == float('inf'):
                s = 0.0
            else:
                s = (b - a) / max(a, b) if max(a, b) > 0 else 0.0
            
            silhouette_vals.append(s)
            if labels[i] not in per_cluster:
                per_cluster[labels[i]] = []
            per_cluster[labels[i]].append(s)
        
        overall = np.mean(silhouette_vals) if silhouette_vals else 0.0
        cluster_scores = [np.mean(per_cluster[label]) for label in sorted(per_cluster.keys())]
        
        return SilhouetteScore(
            overall_score=float(overall),
            per_cluster_scores=cluster_scores,
            per_sample_scores=silhouette_vals
        )
    
    @staticmethod
    def davies_bouldin_index(X: Any, labels: List[int]) -> DaviesBouldinIndex:
        """
        Compute Davies-Bouldin index.
        
        Args:
            X: Data points
            labels: Cluster assignments
            
        Returns:
            Davies-Bouldin index
        """
        import numpy as np
        
        X = np.array(X)
        labels = np.array(labels)
        
        unique_labels = np.unique(labels)
        unique_labels = unique_labels[unique_labels != -1]
        
        if len(unique_labels) < 2:
            return DaviesBouldinIndex(score=0.0)
        
        # Compute centroids
        centroids = {}
        for label in unique_labels:
            cluster_points = X[labels == label]
            centroids[label] = np.mean(cluster_points, axis=0)
        
        # Compute intra-cluster distances (scatter)
        scatter = {}
        for label in unique_labels:
            cluster_points = X[labels == label]
            centroid = centroids[label]
            distances = [np.linalg.norm(pt - centroid) for pt in cluster_points]
            scatter[label] = np.mean(distances) if distances else 0.0
        
        # Compute Davies-Bouldin index
        db_values = []
        for i in unique_labels:
            max_ratio = 0.0
            for j in unique_labels:
                if i != j:
                    # Distance between centroids
                    centroid_dist = np.linalg.norm(centroids[i] - centroids[j])
                    if centroid_dist > 0:
                        ratio = (scatter[i] + scatter[j]) / centroid_dist
                        max_ratio = max(max_ratio, ratio)
            db_values.append(max_ratio)
        
        db_score = np.mean(db_values) if db_values else 0.0
        
        return DaviesBouldinIndex(
            score=float(db_score),
            per_cluster_scores=db_values
        )
    
    @staticmethod
    def calinski_harabasz_score(X: Any, labels: List[int]) -> float:
        """
        Compute Calinski-Harabasz score (variance ratio).
        Higher is better.
        
        Args:
            X: Data points
            labels: Cluster assignments
            
        Returns:
            CH score
        """
        import numpy as np
        
        X = np.array(X)
        labels = np.array(labels)
        
        unique_labels = np.unique(labels)
        unique_labels = unique_labels[unique_labels != -1]
        
        n_samples = len(X)
        n_clusters = len(unique_labels)
        
        if n_clusters < 2 or n_samples < 2:
            return 0.0
        
        # Overall centroid
        overall_centroid = np.mean(X, axis=0)
        
        # Between-cluster dispersion
        between_dispersion = 0.0
        for label in unique_labels:
            cluster_points = X[labels == label]
            n_points = len(cluster_points)
            centroid = np.mean(cluster_points, axis=0)
            between_dispersion += n_points * np.sum((centroid - overall_centroid) ** 2)
        
        # Within-cluster dispersion
        within_dispersion = 0.0
        for label in unique_labels:
            cluster_points = X[labels == label]
            centroid = np.mean(cluster_points, axis=0)
            for point in cluster_points:
                within_dispersion += np.sum((point - centroid) ** 2)
        
        # CH score
        if within_dispersion == 0.0:
            return 0.0
        
        ch_score = (between_dispersion / within_dispersion) * ((n_samples - n_clusters) / (n_clusters - 1))
        return float(ch_score)
    
    @staticmethod
    def dunn_index(X: Any, labels: List[int]) -> float:
        """
        Compute Dunn index.
        Higher is better.
        
        Args:
            X: Data points
            labels: Cluster assignments
            
        Returns:
            Dunn index
        """
        import numpy as np
        
        X = np.array(X)
        labels = np.array(labels)
        
        unique_labels = np.unique(labels)
        unique_labels = unique_labels[unique_labels != -1]
        
        if len(unique_labels) < 2:
            return 0.0
        
        # Minimum inter-cluster distance
        min_inter_dist = float('inf')
        for i, label_i in enumerate(unique_labels):
            cluster_i = X[labels == label_i]
            for label_j in unique_labels[i+1:]:
                cluster_j = X[labels == label_j]
                # Minimum distance between any two points in different clusters
                for pt_i in cluster_i:
                    for pt_j in cluster_j:
                        dist = np.linalg.norm(pt_i - pt_j)
                        min_inter_dist = min(min_inter_dist, dist)
        
        # Maximum intra-cluster distance (diameter)
        max_intra_dist = 0.0
        for label in unique_labels:
            cluster_points = X[labels == label]
            if len(cluster_points) > 1:
                for i, pt_i in enumerate(cluster_points):
                    for pt_j in cluster_points[i+1:]:
                        dist = np.linalg.norm(pt_i - pt_j)
                        max_intra_dist = max(max_intra_dist, dist)
        
        # Dunn index
        if max_intra_dist == 0.0:
            return 0.0
        
        return float(min_inter_dist / max_intra_dist)


class ClusteringModule:
    """
    Main module for clustering operations.
    
    Provides unified interface for:
    - Partitioning methods (K-means, K-medoids)
    - Hierarchical clustering
    - Density-based clustering (DBSCAN)
    - Model-based clustering (GMM)
    - Graph-based clustering (Spectral)
    """
    
    def __init__(self):
        """Initialize clustering module"""
        self.models: Dict[str, Any] = {}
        
    def cluster(
        self,
        data: Any,
        method: str = "kmeans",
        n_clusters: Optional[int] = None,
        **kwargs
    ) -> ClusterAssignment:
        """
        Cluster data using specified method.
        
        Args:
            data: Data to cluster
            method: Clustering method
            n_clusters: Number of clusters (if applicable)
            **kwargs: Method-specific parameters
            
        Returns:
            Cluster assignments
        """
        import numpy as np
        
        data = np.array(data)
        
        if method == "kmeans":
            from .partitioning import KMeansClustering
            if n_clusters is None:
                n_clusters = min(8, len(data) // 10 + 1)
            model = KMeansClustering(n_clusters=n_clusters, **kwargs)
            labels = model.fit_predict(data)
            
        elif method == "hierarchical":
            from .hierarchical import AgglomerativeClustering
            if n_clusters is None:
                n_clusters = min(5, len(data) // 20 + 1)
            model = AgglomerativeClustering(n_clusters=n_clusters, **kwargs)
            labels = model.fit_predict(data)
            
        elif method == "dbscan":
            from .density import DBSCAN
            model = DBSCAN(**kwargs)
            labels = model.fit_predict(data)
            n_clusters = len(np.unique(labels[labels != -1]))
            
        elif method == "gmm" or method == "gaussian_mixture":
            from .model_based import GaussianMixture
            if n_clusters is None:
                n_clusters = min(5, len(data) // 20 + 1)
            model = GaussianMixture(n_components=n_clusters, **kwargs)
            labels = model.fit_predict(data)
            
        elif method == "spectral":
            from .graph_based import SpectralClustering
            if n_clusters is None:
                n_clusters = min(5, len(data) // 20 + 1)
            model = SpectralClustering(n_clusters=n_clusters, **kwargs)
            labels = model.fit_predict(data)
            
        else:
            raise ValueError(f"Unknown clustering method: {method}")
        
        self.models[method] = model
        
        return ClusterAssignment(
            labels=labels.tolist() if hasattr(labels, 'tolist') else list(labels),
            n_clusters=n_clusters
        )
        
    def evaluate_clustering(
        self,
        data: Any,
        labels: List[int]
    ) -> Dict[str, float]:
        """
        Evaluate clustering quality.
        
        Args:
            data: Data points
            labels: Cluster assignments
            
        Returns:
            Dictionary of metrics
        """
        metrics = {}
        
        # Silhouette score
        silhouette = ClusteringMetrics.silhouette_score(data, labels)
        metrics['silhouette_score'] = silhouette.overall_score
        
        # Davies-Bouldin index
        db_index = ClusteringMetrics.davies_bouldin_index(data, labels)
        metrics['davies_bouldin_index'] = db_index.score
        
        # Calinski-Harabasz score
        ch_score = ClusteringMetrics.calinski_harabasz_score(data, labels)
        metrics['calinski_harabasz_score'] = ch_score
        
        # Dunn index
        dunn = ClusteringMetrics.dunn_index(data, labels)
        metrics['dunn_index'] = dunn
        
        return metrics
        
    def find_optimal_k(
        self,
        data: Any,
        k_range: range,
        method: str = "elbow"
    ) -> int:
        """
        Find optimal number of clusters.
        
        Args:
            data: Data to cluster
            k_range: Range of k values to try
            method: 'elbow', 'silhouette', or 'gap_statistic'
            
        Returns:
            Optimal k
        """
        import numpy as np
        from .partitioning import KMeansClustering
        
        data = np.array(data)
        scores = []
        
        for k in k_range:
            if k < 2 or k >= len(data):
                continue
                
            if method == "elbow":
                # Inertia (within-cluster sum of squares)
                model = KMeansClustering(n_clusters=k)
                model.fit(data)
                scores.append((k, model.inertia_))
                
            elif method == "silhouette":
                # Silhouette score
                model = KMeansClustering(n_clusters=k)
                labels = model.fit_predict(data)
                sil = ClusteringMetrics.silhouette_score(data, labels.tolist())
                scores.append((k, sil.overall_score))
                
            elif method == "gap_statistic":
                # Gap statistic (simplified)
                model = KMeansClustering(n_clusters=k)
                model.fit(data)
                actual_inertia = model.inertia_
                
                # Generate random reference data
                random_data = np.random.uniform(
                    low=data.min(axis=0),
                    high=data.max(axis=0),
                    size=data.shape
                )
                random_model = KMeansClustering(n_clusters=k)
                random_model.fit(random_data)
                random_inertia = random_model.inertia_
                
                gap = np.log(random_inertia) - np.log(actual_inertia)
                scores.append((k, gap))
        
        if not scores:
            return min(k_range)
        
        # Find optimal k
        if method == "elbow":
            # Find elbow using second derivative
            if len(scores) < 3:
                return scores[0][0]
            
            k_vals, inertias = zip(*scores)
            diffs = np.diff(inertias)
            diffs2 = np.diff(diffs)
            optimal_idx = np.argmax(diffs2) + 1
            return k_vals[optimal_idx]
            
        elif method == "silhouette" or method == "gap_statistic":
            # Maximum score
            optimal_k = max(scores, key=lambda x: x[1])[0]
            return optimal_k
        
        return min(k_range)

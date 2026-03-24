"""
Proximity-Based Anomaly Detection Module
==========================================

Distance and density-based outlier detection methods.
"""

from typing import Optional, Any, List
from dataclasses import dataclass


@dataclass
class LocalOutlierFactor:
    """
    Local Outlier Factor (LOF).
    
    Measures local deviation of density of a point
    with respect to its neighbors.
    """
    n_neighbors: int = 20
    contamination: float = 0.1
    metric: str = "euclidean"
    novelty: bool = False  # If True, use for novelty detection
    
    # Fitted attributes
    negative_outlier_factor_: Optional[List[float]] = None
    offset_: Optional[float] = None
    
    def fit(self, X: Any) -> 'LocalOutlierFactor':
        """
        Fit LOF detector.
        
        Args:
            X: Training data
            
        Returns:
            Fitted detector
        """
        # Convert to list of lists
        if hasattr(X, 'tolist'):
            self.X_train_ = X.tolist()
        else:
            self.X_train_ = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Compute LOF scores for training data
        scores = self.score_samples(self.X_train_)
        self.negative_outlier_factor_ = [-s for s in scores]
        
        # Compute offset for decision function
        sorted_scores = sorted(scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        self.offset_ = sorted_scores[-n_outliers] if len(sorted_scores) >= n_outliers else sorted_scores[-1]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers/novelties"""
        scores = self.score_samples(X)
        return [1 if score > self.offset_ else 0 for score in scores]
        
    def fit_predict(self, X: Any) -> List[int]:
        """Fit and predict"""
        self.fit(X)
        return self.predict(X)
        
    def score_samples(self, X: Any) -> List[float]:
        """
        Compute LOF scores.
        
        Args:
            X: Data points
            
        Returns:
            LOF scores (higher = more anomalous)
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Use training data if available, otherwise use X
        ref_data = self.X_train_ if hasattr(self, 'X_train_') else X_list
        
        lof_scores = []
        for point in X_list:
            # Find k-nearest neighbors
            neighbors, _ = self._find_knn(point, ref_data, self.n_neighbors)
            
            if len(neighbors) == 0:
                lof_scores.append(1.0)
                continue
            
            # Compute LRD for point
            lrd_point = self.local_reachability_density(point, neighbors)
            
            # Compute average LRD of neighbors
            lrd_neighbors = []
            for neighbor in neighbors:
                neighbor_neighbors, _ = self._find_knn(neighbor, ref_data, self.n_neighbors)
                if len(neighbor_neighbors) > 0:
                    lrd_neighbors.append(self.local_reachability_density(neighbor, neighbor_neighbors))
            
            if len(lrd_neighbors) == 0 or lrd_point == 0:
                lof_scores.append(1.0)
            else:
                avg_lrd_neighbors = sum(lrd_neighbors) / len(lrd_neighbors)
                lof = avg_lrd_neighbors / lrd_point
                lof_scores.append(lof)
        
        return lof_scores
        
    def local_reachability_density(self, point: Any, neighbors: List[Any]) -> float:
        """
        Compute local reachability density.
        
        Args:
            point: Point to analyze
            neighbors: K-nearest neighbors
            
        Returns:
            Local reachability density
        """
        if len(neighbors) == 0:
            return 1.0
        
        # Compute reachability distances
        reach_dists = []
        for neighbor in neighbors:
            # Distance to neighbor
            dist = self._distance(point, neighbor)
            
            # k-distance of neighbor (distance to its k-th neighbor)
            _, neighbor_dists = self._find_knn(neighbor, neighbors, min(self.n_neighbors, len(neighbors)))
            k_dist = max(neighbor_dists) if neighbor_dists else 0
            
            # Reachability distance
            reach_dist = max(dist, k_dist)
            reach_dists.append(reach_dist)
        
        # LRD is inverse of average reachability distance
        avg_reach_dist = sum(reach_dists) / len(reach_dists)
        return 1.0 / avg_reach_dist if avg_reach_dist > 0 else 1.0
    
    def _find_knn(self, point: Any, X: List[Any], k: int) -> tuple:
        """Find k nearest neighbors and their distances"""
        distances = []
        for i, x in enumerate(X):
            if x != point:  # Exclude the point itself
                dist = self._distance(point, x)
                distances.append((x, dist, i))
        
        # Sort by distance and take k nearest
        distances.sort(key=lambda x: x[1])
        k = min(k, len(distances))
        neighbors = [d[0] for d in distances[:k]]
        dists = [d[1] for d in distances[:k]]
        
        return neighbors, dists
    
    def _distance(self, p1: Any, p2: Any) -> float:
        """Compute distance between two points"""
        # Ensure both are lists
        if not isinstance(p1, list):
            p1 = [p1] if not hasattr(p1, '__iter__') or isinstance(p1, str) else list(p1)
        if not isinstance(p2, list):
            p2 = [p2] if not hasattr(p2, '__iter__') or isinstance(p2, str) else list(p2)
        
        if len(p1) != len(p2):
            return float('inf')
        
        # Euclidean distance
        return sum((a - b) ** 2 for a, b in zip(p1, p2)) ** 0.5


@dataclass
class KNNOutlierDetection:
    """
    K-Nearest Neighbors outlier detection.
    
    Points with large distance to their k-th nearest neighbor
    are considered outliers.
    """
    n_neighbors: int = 5
    contamination: float = 0.1
    metric: str = "euclidean"
    
    def fit(self, X: Any) -> 'KNNOutlierDetection':
        """Fit KNN detector"""
        # Store training data
        if hasattr(X, 'tolist'):
            self.X_train_ = X.tolist()
        else:
            self.X_train_ = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Compute KNN distances for all training points
        distances = [self.knn_distance(point, self.X_train_) for point in self.X_train_]
        
        # Determine threshold based on contamination
        sorted_dists = sorted(distances)
        n_outliers = max(1, int(self.contamination * len(sorted_dists)))
        self.threshold_ = sorted_dists[-n_outliers] if len(sorted_dists) >= n_outliers else sorted_dists[-1]
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers"""
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Compute KNN distance for each point
        ref_data = self.X_train_ if hasattr(self, 'X_train_') else X_list
        distances = [self.knn_distance(point, ref_data) for point in X_list]
        
        # Classify based on threshold
        threshold = self.threshold_ if hasattr(self, 'threshold_') else max(distances) * 0.9
        return [1 if d > threshold else 0 for d in distances]
        
    def fit_predict(self, X: Any) -> List[int]:
        """Fit and predict"""
        self.fit(X)
        return self.predict(X)
        
    def knn_distance(self, point: Any, X: Any) -> float:
        """
        Compute distance to k-th nearest neighbor.
        
        Args:
            point: Query point
            X: Data points
            
        Returns:
            Distance to k-th neighbor
        """
        # Ensure point is a list
        if not isinstance(point, list):
            point = [point] if not hasattr(point, '__iter__') or isinstance(point, str) else list(point)
        
        # Compute distances to all points
        distances = []
        for x in X:
            if not isinstance(x, list):
                x = [x] if not hasattr(x, '__iter__') or isinstance(x, str) else list(x)
            
            if x != point:  # Exclude self
                dist = self._distance(point, x)
                distances.append(dist)
        
        if len(distances) == 0:
            return 0.0
        
        # Sort and return k-th distance
        distances.sort()
        k_idx = min(self.n_neighbors - 1, len(distances) - 1)
        return distances[k_idx]
    
    def _distance(self, p1: List[float], p2: List[float]) -> float:
        """Euclidean distance"""
        if len(p1) != len(p2):
            return float('inf')
        return sum((a - b) ** 2 for a, b in zip(p1, p2)) ** 0.5


@dataclass
class DistanceBasedOutlier:
    """
    Distance-Based Outlier Detection.
    
    A point is an outlier if at least fraction p of points
    have distance greater than d from it.
    """
    distance_threshold: float = 1.0
    fraction: float = 0.1
    metric: str = "euclidean"
    
    def fit_predict(self, X: Any) -> List[int]:
        """
        Detect distance-based outliers.
        
        Args:
            X: Data matrix
            
        Returns:
            Outlier labels
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        n = len(X_list)
        labels = []
        
        for i, point in enumerate(X_list):
            # Count points with distance > threshold
            far_count = 0
            
            for j, other in enumerate(X_list):
                if i != j:
                    dist = self._distance(point, other)
                    if dist > self.distance_threshold:
                        far_count += 1
            
            # Check if fraction of far points exceeds threshold
            far_fraction = far_count / (n - 1) if n > 1 else 0
            labels.append(1 if far_fraction >= self.fraction else 0)
        
        return labels
    
    def _distance(self, p1: Any, p2: Any) -> float:
        """Euclidean distance"""
        if not isinstance(p1, list):
            p1 = [p1] if not hasattr(p1, '__iter__') or isinstance(p1, str) else list(p1)
        if not isinstance(p2, list):
            p2 = [p2] if not hasattr(p2, '__iter__') or isinstance(p2, str) else list(p2)
        
        if len(p1) != len(p2):
            return float('inf')
        
        return sum((a - b) ** 2 for a, b in zip(p1, p2)) ** 0.5


@dataclass
class CBLOF:
    """
    Cluster-Based Local Outlier Factor.
    
    Uses clustering to identify outliers based on cluster
    membership and distance to nearest cluster.
    """
    n_clusters: int = 8
    contamination: float = 0.1
    clustering_estimator: Optional[Any] = None
    alpha: float = 0.9  # Cluster size threshold
    beta: float = 5  # Outlier score threshold
    
    def fit(self, X: Any) -> 'CBLOF':
        """
        Fit CBLOF detector.
        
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
        
        # Simple k-means clustering (basic implementation)
        self.cluster_centers_, self.labels_ = self._simple_kmeans(self.X_train_, self.n_clusters)
        
        # Compute cluster sizes
        cluster_sizes = [0] * self.n_clusters
        for label in self.labels_:
            cluster_sizes[label] += 1
        
        # Separate large and small clusters
        sorted_sizes = sorted(enumerate(cluster_sizes), key=lambda x: x[1], reverse=True)
        n_large = int(self.alpha * len(self.X_train_))
        
        cumsum = 0
        self.large_clusters_ = set()
        for cluster_idx, size in sorted_sizes:
            cumsum += size
            self.large_clusters_.add(cluster_idx)
            if cumsum >= n_large:
                break
        
        return self
        
    def predict(self, X: Any) -> List[int]:
        """Predict outliers"""
        scores = self.score_samples(X)
        
        # Determine threshold
        sorted_scores = sorted(scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        threshold = sorted_scores[-n_outliers] if len(sorted_scores) >= n_outliers else sorted_scores[-1]
        
        return [1 if score >= threshold else 0 for score in scores]
        
    def score_samples(self, X: Any) -> List[float]:
        """Compute CBLOF scores"""
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        scores = []
        for point in X_list:
            # Find nearest cluster
            min_dist = float('inf')
            nearest_cluster = 0
            
            for i, center in enumerate(self.cluster_centers_):
                dist = self._distance(point, center)
                if dist < min_dist:
                    min_dist = dist
                    nearest_cluster = i
            
            # Compute CBLOF score
            if nearest_cluster in self.large_clusters_:
                # Point in large cluster: score = distance to center * cluster size
                cluster_size = sum(1 for label in self.labels_ if label == nearest_cluster)
                score = min_dist * cluster_size
            else:
                # Point in small cluster: score = distance to nearest large cluster
                min_large_dist = float('inf')
                for i in self.large_clusters_:
                    dist = self._distance(point, self.cluster_centers_[i])
                    min_large_dist = min(min_large_dist, dist)
                score = min_large_dist
            
            scores.append(score)
        
        return scores
    
    def _simple_kmeans(self, X: List[Any], k: int, max_iters: int = 10) -> tuple:
        """Simple k-means clustering"""
        import random
        
        n = len(X)
        if n == 0:
            return [], []
        
        # Initialize centers randomly
        centers = random.sample(X, min(k, n))
        labels = [0] * n
        
        for _ in range(max_iters):
            # Assign points to nearest center
            for i, point in enumerate(X):
                min_dist = float('inf')
                best_cluster = 0
                
                for j, center in enumerate(centers):
                    dist = self._distance(point, center)
                    if dist < min_dist:
                        min_dist = dist
                        best_cluster = j
                
                labels[i] = best_cluster
            
            # Update centers
            new_centers = []
            for j in range(len(centers)):
                cluster_points = [X[i] for i in range(n) if labels[i] == j]
                if cluster_points:
                    # Compute mean
                    dim = len(cluster_points[0])
                    mean = [sum(p[d] for p in cluster_points) / len(cluster_points) for d in range(dim)]
                    new_centers.append(mean)
                else:
                    new_centers.append(centers[j])
            
            centers = new_centers
        
        return centers, labels
    
    def _distance(self, p1: Any, p2: Any) -> float:
        """Euclidean distance"""
        if not isinstance(p1, list):
            p1 = [p1] if not hasattr(p1, '__iter__') or isinstance(p1, str) else list(p1)
        if not isinstance(p2, list):
            p2 = [p2] if not hasattr(p2, '__iter__') or isinstance(p2, str) else list(p2)
        
        if len(p1) != len(p2):
            return float('inf')
        
        return sum((a - b) ** 2 for a, b in zip(p1, p2)) ** 0.5


@dataclass
class LDOF:
    """
    Local Distance-Based Outlier Factor.
    
    Ratio of average distance to k-nearest neighbors
    to average distance of neighbors to their neighbors.
    """
    n_neighbors: int = 20
    contamination: float = 0.1
    
    def fit_predict(self, X: Any) -> List[int]:
        """
        Detect outliers using LDOF.
        
        Args:
            X: Data matrix
            
        Returns:
            Outlier labels
        """
        # Convert to list
        if hasattr(X, 'tolist'):
            X_list = X.tolist()
        else:
            X_list = [list(row) if hasattr(row, '__iter__') and not isinstance(row, str) else [row] for row in X]
        
        # Compute LDOF scores for all points
        ldof_scores = []
        for point in X_list:
            # Find k-nearest neighbors
            neighbors, _ = self._find_knn(point, X_list, self.n_neighbors)
            ldof = self.compute_ldof(point, neighbors, X_list)
            ldof_scores.append(ldof)
        
        # Determine threshold based on contamination
        sorted_scores = sorted(ldof_scores)
        n_outliers = max(1, int(self.contamination * len(sorted_scores)))
        threshold = sorted_scores[-n_outliers] if len(sorted_scores) >= n_outliers else sorted_scores[-1]
        
        return [1 if score >= threshold else 0 for score in ldof_scores]
        
    def compute_ldof(self, point: Any, neighbors: List[Any], X: Any) -> float:
        """
        Compute LDOF score.
        
        Args:
            point: Point to analyze
            neighbors: K-nearest neighbors
            X: All data points
            
        Returns:
            LDOF score
        """
        if len(neighbors) == 0:
            return 1.0
        
        # Average distance from point to its neighbors
        dist_point = sum(self._distance(point, n) for n in neighbors) / len(neighbors)
        
        # Average distance from neighbors to their neighbors
        neighbor_dists = []
        for neighbor in neighbors:
            neighbor_neighbors, _ = self._find_knn(neighbor, X, self.n_neighbors)
            if len(neighbor_neighbors) > 0:
                avg_dist = sum(self._distance(neighbor, nn) for nn in neighbor_neighbors) / len(neighbor_neighbors)
                neighbor_dists.append(avg_dist)
        
        if len(neighbor_dists) == 0:
            return 1.0
        
        avg_neighbor_dist = sum(neighbor_dists) / len(neighbor_dists)
        
        # LDOF is the ratio
        if avg_neighbor_dist > 0:
            return dist_point / avg_neighbor_dist
        else:
            return 1.0
    
    def _find_knn(self, point: Any, X: List[Any], k: int) -> tuple:
        """Find k nearest neighbors"""
        if not isinstance(point, list):
            point = [point] if not hasattr(point, '__iter__') or isinstance(point, str) else list(point)
        
        distances = []
        for x in X:
            if not isinstance(x, list):
                x = [x] if not hasattr(x, '__iter__') or isinstance(x, str) else list(x)
            
            if x != point:
                dist = self._distance(point, x)
                distances.append((x, dist))
        
        distances.sort(key=lambda x: x[1])
        k = min(k, len(distances))
        neighbors = [d[0] for d in distances[:k]]
        dists = [d[1] for d in distances[:k]]
        
        return neighbors, dists
    
    def _distance(self, p1: Any, p2: Any) -> float:
        """Euclidean distance"""
        if not isinstance(p1, list):
            p1 = [p1] if not hasattr(p1, '__iter__') or isinstance(p1, str) else list(p1)
        if not isinstance(p2, list):
            p2 = [p2] if not hasattr(p2, '__iter__') or isinstance(p2, str) else list(p2)
        
        if len(p1) != len(p2):
            return float('inf')
        
        return sum((a - b) ** 2 for a, b in zip(p1, p2)) ** 0.5

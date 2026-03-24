"""
Module 99: Clustering & Segmentation
=====================================

Comprehensive clustering module for unsupervised learning,
data segmentation, and pattern discovery.

Categories:
-----------
- Core Clustering: Fundamental clustering concepts
- Partitioning: K-means, K-medoids, K-modes
- Hierarchical: Agglomerative, divisive clustering
- Density-Based: DBSCAN, OPTICS, HDBSCAN
- Model-Based: Gaussian Mixture Models, EM algorithm
- Graph-Based: Spectral clustering, community detection
"""

# Core clustering
from .core import (
    ClusteringModule,
    Cluster,
    ClusterAssignment,
    Centroid,
    ClusteringMetrics,
    SilhouetteScore,
    DaviesBouldinIndex,
)

# Partitioning methods
from .partitioning import (
    KMeans,
    KMeansPlusPlus,
    MiniBatchKMeans,
    KMedoids,
    KModes,
    FuzzyCMeans,
)

# Hierarchical clustering
from .hierarchical import (
    AgglomerativeClustering,
    DivisiveClustering,
    Dendrogram,
    Linkage,
    SingleLinkage,
    CompleteLinkage,
    AverageLinkage,
    WardLinkage,
)

# Density-based clustering
from .density import (
    DBSCAN,
    OPTICS,
    HDBSCAN,
    DensityEstimator,
    EpsilonNeighborhood,
    CorePoint,
    BorderPoint,
)

# Model-based clustering
from .model_based import (
    GaussianMixture,
    ExpectationMaximization,
    BayesianGaussianMixture,
    MixtureComponent,
    ResponsibilityMatrix,
)

# Graph-based clustering
from .graph_based import (
    SpectralClustering,
    AffinityPropagation,
    CommunityDetection,
    Modularity,
    GraphPartition,
)

__all__ = [
    # Core clustering (7 exports)
    'ClusteringModule',
    'Cluster',
    'ClusterAssignment',
    'Centroid',
    'ClusteringMetrics',
    'SilhouetteScore',
    'DaviesBouldinIndex',
    
    # Partitioning methods (6 exports)
    'KMeans',
    'KMeansPlusPlus',
    'MiniBatchKMeans',
    'KMedoids',
    'KModes',
    'FuzzyCMeans',
    
    # Hierarchical clustering (8 exports)
    'AgglomerativeClustering',
    'DivisiveClustering',
    'Dendrogram',
    'Linkage',
    'SingleLinkage',
    'CompleteLinkage',
    'AverageLinkage',
    'WardLinkage',
    
    # Density-based clustering (7 exports)
    'DBSCAN',
    'OPTICS',
    'HDBSCAN',
    'DensityEstimator',
    'EpsilonNeighborhood',
    'CorePoint',
    'BorderPoint',
    
    # Model-based clustering (5 exports)
    'GaussianMixture',
    'ExpectationMaximization',
    'BayesianGaussianMixture',
    'MixtureComponent',
    'ResponsibilityMatrix',
    
    # Graph-based clustering (5 exports)
    'SpectralClustering',
    'AffinityPropagation',
    'CommunityDetection',
    'Modularity',
    'GraphPartition',
]

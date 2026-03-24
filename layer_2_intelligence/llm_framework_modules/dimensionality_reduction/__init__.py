"""
Module 98: Dimensionality Reduction
====================================

Comprehensive dimensionality reduction module for embedding visualization,
feature extraction, and high-dimensional data analysis.

Categories:
-----------
- Core Reduction: Fundamental dimensionality reduction concepts
- Linear Methods: PCA, SVD, Factor Analysis
- Manifold Learning: t-SNE, UMAP, Isomap, LLE
- Matrix Factorization: NMF, ICA, Sparse Coding
- Autoencoders: Variational, Denoising autoencoders
"""

# Core reduction
from .core import (
    DimensionalityReductionModule,
    Embedding,
    DimensionReduction,
    ProjectionMatrix,
    VarianceExplained,
    ReconstructionError,
)

# Linear methods
from .linear import (
    PCA,
    IncrementalPCA,
    KernelPCA,
    SparsePCA,
    SVD,
    TruncatedSVD,
    FactorAnalysis,
)

# Manifold learning
from .manifold import (
    TSNE,
    UMAP,
    Isomap,
    LocallyLinearEmbedding,
    SpectralEmbedding,
    MDS,
    ManifoldLearner,
)

# Matrix factorization
from .factorization import (
    NMF,
    ICA,
    FastICA,
    DictionaryLearning,
    SparseCoding,
    LatentDirichletAllocation,
)

# Autoencoders
from .autoencoders import (
    Autoencoder,
    VariationalAutoencoder,
    DenoisingAutoencoder,
    SparseAutoencoder,
    ContractiveAutoencoder,
)

__all__ = [
    # Core reduction (6 exports)
    'DimensionalityReductionModule',
    'Embedding',
    'DimensionReduction',
    'ProjectionMatrix',
    'VarianceExplained',
    'ReconstructionError',
    
    # Linear methods (7 exports)
    'PCA',
    'IncrementalPCA',
    'KernelPCA',
    'SparsePCA',
    'SVD',
    'TruncatedSVD',
    'FactorAnalysis',
    
    # Manifold learning (7 exports)
    'TSNE',
    'UMAP',
    'Isomap',
    'LocallyLinearEmbedding',
    'SpectralEmbedding',
    'MDS',
    'ManifoldLearner',
    
    # Matrix factorization (6 exports)
    'NMF',
    'ICA',
    'FastICA',
    'DictionaryLearning',
    'SparseCoding',
    'LatentDirichletAllocation',
    
    # Autoencoders (5 exports)
    'Autoencoder',
    'VariationalAutoencoder',
    'DenoisingAutoencoder',
    'SparseAutoencoder',
    'ContractiveAutoencoder',
]

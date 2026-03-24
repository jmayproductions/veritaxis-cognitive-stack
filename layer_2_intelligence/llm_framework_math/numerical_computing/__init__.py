"""
Numerical Computing Module - Complete NumPy-equivalent functionality

This module provides comprehensive numerical computing capabilities including:
- Multi-dimensional arrays with advanced indexing and broadcasting
- Mathematical operations (arithmetic, trigonometric, exponential, logarithmic)
- Statistical analysis (descriptive statistics, aggregations)
- Linear algebra (matrix operations, solving systems, decompositions)
- Array manipulation (reshaping, concatenation, splitting)
- Random number generation and probability distributions
- Synthetic data generation for testing and simulation

Modules:
    array_operations: Array creation, indexing, broadcasting, dtype management
    numerical_computations: Mathematical operations, statistics, aggregations
    matrix_operations: Linear algebra operations and decompositions
    advanced_manipulation: Array reshaping, concatenation, memory management
    data_generation: Random generation, distributions, synthetic data patterns
"""

# Module 153: Array Operations
from .array_operations import (
    # Core Array Class
    NumericalArray,
    
    # Array Creation and Management
    ArrayCreator,
    ArrayIndexer,
    ArrayBroadcaster,
    DTypeManager,
    
    # Enumerations
    ArrayCreationMethod,
    DType,
    IndexingType,
    
    # Helper Functions
    create_array,
    zeros,
    ones,
    arange,
    linspace,
)

# Module 154: Numerical Computations
from .numerical_computations import (
    # Mathematical Operations
    NumericalOperator,
    StatisticalAnalyzer,
    Aggregator,
    UniversalFunction,
    
    # Enumerations
    MathOperation,
    StatFunction,
    AggregationType,
    
    # Helper Functions
    add,
    subtract,
    multiply,
    divide,
    mean,
    std,
    sum_array,
)

# Module 155: Matrix Operations
from .matrix_operations import (
    # Linear Algebra Classes
    MatrixOperator,
    LinearAlgebraSolver,
    MatrixDecomposition,
    
    # Enumerations
    MatrixOperation,
    DecompositionMethod,
    SolverMethod,
    
    # Helper Functions
    dot,
    transpose,
    solve,
    inv,
    det,
)

# Module 156: Advanced Manipulation
from .advanced_manipulation import (
    # Manipulation Classes
    ArrayConcatenator,
    ArraySplitter,
    ArrayReshaper,
    MemoryOptimizer,
    
    # Enumerations
    ConcatenationAxis,
    SplitMethod,
    MemoryOrder,
    ReshapeMode,
    
    # Helper Functions
    concatenate,
    vstack,
    hstack,
    split,
    reshape,
    flatten,
)

# Module 157: Data Generation
from .data_generation import (
    # Random and Synthetic Data
    RandomGenerator,
    DistributionSampler,
    SyntheticDataCreator,
    
    # Enumerations
    Distribution,
    SampleMethod,
    DataPattern,
    
    # Helper Functions
    set_seed,
    rand,
    randn,
    randint,
)

# Version and metadata
__version__ = "1.0.0"
__author__ = "Veritaxis Development Team"
__all__ = [
    # Module 153: Array Operations
    "NumericalArray",
    "ArrayCreator",
    "ArrayIndexer",
    "ArrayBroadcaster",
    "DTypeManager",
    "ArrayCreationMethod",
    "DType",
    "IndexingType",
    "create_array",
    "zeros",
    "ones",
    "arange",
    "linspace",
    
    # Module 154: Numerical Computations
    "NumericalOperator",
    "StatisticalAnalyzer",
    "Aggregator",
    "UniversalFunction",
    "MathOperation",
    "StatFunction",
    "AggregationType",
    "add",
    "subtract",
    "multiply",
    "divide",
    "mean",
    "std",
    "sum_array",
    
    # Module 155: Matrix Operations
    "MatrixOperator",
    "LinearAlgebraSolver",
    "MatrixDecomposition",
    "MatrixOperation",
    "DecompositionMethod",
    "SolverMethod",
    "dot",
    "transpose",
    "solve",
    "inv",
    "det",
    
    # Module 156: Advanced Manipulation
    "ArrayConcatenator",
    "ArraySplitter",
    "ArrayReshaper",
    "MemoryOptimizer",
    "ConcatenationAxis",
    "SplitMethod",
    "MemoryOrder",
    "ReshapeMode",
    "concatenate",
    "vstack",
    "hstack",
    "split",
    "reshape",
    "flatten",
    
    # Module 157: Data Generation
    "RandomGenerator",
    "DistributionSampler",
    "SyntheticDataCreator",
    "Distribution",
    "SampleMethod",
    "DataPattern",
    "set_seed",
    "rand",
    "randn",
    "randint",
]

"""
Data Generation Module

Comprehensive random number generation, statistical distributions, and synthetic data creation.
Provides seeded randomness and various probability distributions.

Based on NumPy-style random generation without external dependencies.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Union
import random
import math

from .array_operations import NumericalArray, DType, ArrayCreator

# Enumerations

class Distribution(Enum):
    """Probability distributions"""
    UNIFORM = "uniform"
    NORMAL = "normal"
    EXPONENTIAL = "exponential"
    BINOMIAL = "binomial"
    POISSON = "poisson"
    GAMMA = "gamma"
    BETA = "beta"
    LOGNORMAL = "lognormal"
    WEIBULL = "weibull"
    PARETO = "pareto"

class SampleMethod(Enum):
    """Sampling methods"""
    RANDOM = "random"
    STRATIFIED = "stratified"
    SYSTEMATIC = "systematic"
    WEIGHTED = "weighted"

class DataPattern(Enum):
    """Synthetic data patterns"""
    LINEAR = "linear"
    QUADRATIC = "quadratic"
    SINUSOIDAL = "sinusoidal"
    EXPONENTIAL = "exponential"
    RANDOM = "random"
    STEP = "step"

# Classes

@dataclass
class RandomGenerator:
    """
    Random number generator with seed management
    
    Provides seeded random number generation for reproducibility
    """
    seed: Optional[int] = None
    _rng: random.Random = field(default_factory=random.Random, init=False)
    
    def __post_init__(self):
        """Initialize random number generator"""
        if self.seed is not None:
            self._rng.seed(self.seed)
    
    def set_seed(self, seed: int):
        """
        Set random seed
        
        Args:
            seed: Random seed value
        """
        self.seed = seed
        self._rng.seed(seed)
    
    def random(self, size: Optional[Union[int, Tuple[int, ...]]] = None) -> Union[float, NumericalArray]:
        """
        Generate random floats in [0, 1)
        
        Args:
            size: Output shape (None for scalar)
            
        Returns:
            Random value(s)
        """
        if size is None:
            return self._rng.random()
        
        if isinstance(size, int):
            size = (size,)
        
        # Generate flat array
        n = 1
        for dim in size:
            n *= dim
        
        values = [self._rng.random() for _ in range(n)]
        
        # Reshape if needed
        if len(size) == 1:
            return NumericalArray(data=values, shape=size, dtype=DType.FLOAT64)
        
        # Build nested structure
        def build_nested(vals, shape):
            if len(shape) == 1:
                return vals[:shape[0]]
            
            result = []
            stride = 1
            for s in shape[1:]:
                stride *= s
            
            for i in range(shape[0]):
                result.append(build_nested(vals[i*stride:(i+1)*stride], shape[1:]))
            return result
        
        data = build_nested(values, size)
        return NumericalArray(data=data, shape=size, dtype=DType.FLOAT64)
    
    def randint(self, low: int, high: int, size: Optional[Union[int, Tuple[int, ...]]] = None) -> Union[int, NumericalArray]:
        """
        Generate random integers in [low, high)
        
        Args:
            low: Lower bound (inclusive)
            high: Upper bound (exclusive)
            size: Output shape
            
        Returns:
            Random integer(s)
        """
        if size is None:
            return self._rng.randint(low, high - 1)
        
        if isinstance(size, int):
            values = [self._rng.randint(low, high - 1) for _ in range(size)]
            return NumericalArray(data=values, shape=(size,), dtype=DType.INT64)
        
        # Multi-dimensional
        n = 1
        for dim in size:
            n *= dim
        
        values = [self._rng.randint(low, high - 1) for _ in range(n)]
        
        if len(size) == 1:
            return NumericalArray(data=values, shape=size, dtype=DType.INT64)
        
        # Reshape for 2D
        if len(size) == 2:
            rows, cols = size
            data = [values[i*cols:(i+1)*cols] for i in range(rows)]
            return NumericalArray(data=data, shape=size, dtype=DType.INT64)
        
        return NumericalArray(data=values, shape=(n,), dtype=DType.INT64)
    
    def choice(self, a: List, size: Optional[int] = None, replace: bool = True, 
               p: Optional[List[float]] = None) -> Union[any, NumericalArray]:
        """
        Random choice from array
        
        Args:
            a: Input array to choose from
            size: Number of samples
            replace: Sample with replacement
            p: Probabilities for each element
            
        Returns:
            Random sample(s)
        """
        if size is None:
            if p is None:
                return self._rng.choice(a)
            else:
                return self._rng.choices(a, weights=p, k=1)[0]
        
        if p is None:
            if replace:
                samples = [self._rng.choice(a) for _ in range(size)]
            else:
                samples = self._rng.sample(a, size)
        else:
            samples = self._rng.choices(a, weights=p, k=size)
        
        return NumericalArray(data=samples, shape=(size,), dtype=DType.OBJECT)
    
    def shuffle(self, arr: NumericalArray) -> NumericalArray:
        """
        Shuffle array in-place
        
        Args:
            arr: Array to shuffle
            
        Returns:
            Shuffled array
        """
        shuffled = arr.data[:]
        self._rng.shuffle(shuffled)
        return NumericalArray(data=shuffled, shape=arr.shape, dtype=arr.dtype)
    
    def permutation(self, n: int) -> NumericalArray:
        """
        Random permutation of integers 0 to n-1
        
        Args:
            n: Upper bound
            
        Returns:
            Permuted array
        """
        perm = list(range(n))
        self._rng.shuffle(perm)
        return NumericalArray(data=perm, shape=(n,), dtype=DType.INT64)

@dataclass
class DistributionSampler:
    """
    Statistical distribution sampling
    
    Provides sampling from various probability distributions
    """
    generator: RandomGenerator = field(default_factory=RandomGenerator)
    
    def uniform(self, low: float = 0.0, high: float = 1.0, 
                size: Optional[Union[int, Tuple[int, ...]]] = None) -> Union[float, NumericalArray]:
        """
        Uniform distribution
        
        Args:
            low: Lower bound
            high: Upper bound
            size: Output shape
            
        Returns:
            Uniform random samples
        """
        if size is None:
            return self.generator._rng.uniform(low, high)
        
        if isinstance(size, int):
            values = [self.generator._rng.uniform(low, high) for _ in range(size)]
            return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)
        
        # Multi-dimensional
        n = 1
        for dim in size:
            n *= dim
        
        values = [self.generator._rng.uniform(low, high) for _ in range(n)]
        
        if len(size) == 2:
            rows, cols = size
            data = [values[i*cols:(i+1)*cols] for i in range(rows)]
            return NumericalArray(data=data, shape=size, dtype=DType.FLOAT64)
        
        return NumericalArray(data=values, shape=(n,), dtype=DType.FLOAT64)
    
    def normal(self, mean: float = 0.0, std: float = 1.0, 
               size: Optional[Union[int, Tuple[int, ...]]] = None) -> Union[float, NumericalArray]:
        """
        Normal (Gaussian) distribution
        
        Args:
            mean: Mean (mu)
            std: Standard deviation (sigma)
            size: Output shape
            
        Returns:
            Normal random samples
        """
        if size is None:
            return self.generator._rng.gauss(mean, std)
        
        if isinstance(size, int):
            values = [self.generator._rng.gauss(mean, std) for _ in range(size)]
            return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)
        
        n = 1
        for dim in size:
            n *= dim
        
        values = [self.generator._rng.gauss(mean, std) for _ in range(n)]
        
        if len(size) == 2:
            rows, cols = size
            data = [values[i*cols:(i+1)*cols] for i in range(rows)]
            return NumericalArray(data=data, shape=size, dtype=DType.FLOAT64)
        
        return NumericalArray(data=values, shape=(n,), dtype=DType.FLOAT64)
    
    def exponential(self, scale: float = 1.0, 
                    size: Optional[Union[int, Tuple[int, ...]]] = None) -> Union[float, NumericalArray]:
        """
        Exponential distribution
        
        Args:
            scale: Scale parameter (1/lambda)
            size: Output shape
            
        Returns:
            Exponential random samples
        """
        if size is None:
            return self.generator._rng.expovariate(1.0 / scale)
        
        if isinstance(size, int):
            values = [self.generator._rng.expovariate(1.0 / scale) for _ in range(size)]
            return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)
        
        n = 1
        for dim in size:
            n *= dim
        
        values = [self.generator._rng.expovariate(1.0 / scale) for _ in range(n)]
        return NumericalArray(data=values, shape=(n,), dtype=DType.FLOAT64)
    
    def binomial(self, n: int, p: float, size: Optional[int] = None) -> Union[int, NumericalArray]:
        """
        Binomial distribution
        
        Args:
            n: Number of trials
            p: Probability of success
            size: Number of samples
            
        Returns:
            Binomial random samples
        """
        def _binomial_sample():
            return sum(1 for _ in range(n) if self.generator._rng.random() < p)
        
        if size is None:
            return _binomial_sample()
        
        values = [_binomial_sample() for _ in range(size)]
        return NumericalArray(data=values, shape=(size,), dtype=DType.INT64)
    
    def poisson(self, lam: float, size: Optional[int] = None) -> Union[int, NumericalArray]:
        """
        Poisson distribution
        
        Args:
            lam: Expected number of events (lambda)
            size: Number of samples
            
        Returns:
            Poisson random samples
        """
        def _poisson_sample():
            # Knuth algorithm
            L = math.exp(-lam)
            k = 0
            p = 1.0
            
            while p > L:
                k += 1
                p *= self.generator._rng.random()
            
            return k - 1
        
        if size is None:
            return _poisson_sample()
        
        values = [_poisson_sample() for _ in range(size)]
        return NumericalArray(data=values, shape=(size,), dtype=DType.INT64)
    
    def gamma(self, shape: float, scale: float = 1.0, size: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Gamma distribution
        
        Args:
            shape: Shape parameter (k)
            scale: Scale parameter (theta)
            size: Number of samples
            
        Returns:
            Gamma random samples
        """
        if size is None:
            return self.generator._rng.gammavariate(shape, scale)
        
        values = [self.generator._rng.gammavariate(shape, scale) for _ in range(size)]
        return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)
    
    def beta(self, alpha: float, beta: float, size: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Beta distribution
        
        Args:
            alpha: Alpha parameter
            beta: Beta parameter
            size: Number of samples
            
        Returns:
            Beta random samples
        """
        if size is None:
            return self.generator._rng.betavariate(alpha, beta)
        
        values = [self.generator._rng.betavariate(alpha, beta) for _ in range(size)]
        return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)
    
    def lognormal(self, mean: float = 0.0, sigma: float = 1.0, 
                  size: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Log-normal distribution
        
        Args:
            mean: Mean of underlying normal
            sigma: Sigma of underlying normal
            size: Number of samples
            
        Returns:
            Log-normal random samples
        """
        if size is None:
            return self.generator._rng.lognormvariate(mean, sigma)
        
        values = [self.generator._rng.lognormvariate(mean, sigma) for _ in range(size)]
        return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)
    
    def pareto(self, alpha: float, size: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Pareto distribution
        
        Args:
            alpha: Shape parameter
            size: Number of samples
            
        Returns:
            Pareto random samples
        """
        if size is None:
            return self.generator._rng.paretovariate(alpha)
        
        values = [self.generator._rng.paretovariate(alpha) for _ in range(size)]
        return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)
    
    def weibull(self, alpha: float, size: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Weibull distribution
        
        Args:
            alpha: Shape parameter
            size: Number of samples
            
        Returns:
            Weibull random samples
        """
        if size is None:
            return self.generator._rng.weibullvariate(1.0, alpha)
        
        values = [self.generator._rng.weibullvariate(1.0, alpha) for _ in range(size)]
        return NumericalArray(data=values, shape=(size,), dtype=DType.FLOAT64)

@dataclass
class SyntheticDataCreator:
    """
    Synthetic data generation
    
    Creates test datasets with specified properties and patterns
    """
    generator: RandomGenerator = field(default_factory=RandomGenerator)
    
    def linear_data(self, n: int, slope: float = 1.0, intercept: float = 0.0, 
                    noise: float = 0.0) -> Tuple[NumericalArray, NumericalArray]:
        """
        Generate linear data with optional noise
        
        Args:
            n: Number of points
            slope: Line slope
            intercept: Y-intercept
            noise: Gaussian noise standard deviation
            
        Returns:
            Tuple of (x, y) arrays
        """
        creator = ArrayCreator()
        x = creator.linspace(0, 10, n)
        
        y_values = [slope * x.data[i] + intercept for i in range(n)]
        
        if noise > 0:
            y_values = [y + self.generator._rng.gauss(0, noise) for y in y_values]
        
        y = NumericalArray(data=y_values, shape=(n,), dtype=DType.FLOAT64)
        
        return x, y
    
    def polynomial_data(self, n: int, coefficients: List[float], 
                       noise: float = 0.0) -> Tuple[NumericalArray, NumericalArray]:
        """
        Generate polynomial data
        
        Args:
            n: Number of points
            coefficients: Polynomial coefficients [a0, a1, a2, ...] for a0 + a1*x + a2*x^2 + ...
            noise: Gaussian noise standard deviation
            
        Returns:
            Tuple of (x, y) arrays
        """
        creator = ArrayCreator()
        x = creator.linspace(0, 10, n)
        
        y_values = []
        for i in range(n):
            xi = x.data[i]
            yi = sum(coef * (xi ** power) for power, coef in enumerate(coefficients))
            if noise > 0:
                yi += self.generator._rng.gauss(0, noise)
            y_values.append(yi)
        
        y = NumericalArray(data=y_values, shape=(n,), dtype=DType.FLOAT64)
        
        return x, y
    
    def sinusoidal_data(self, n: int, amplitude: float = 1.0, frequency: float = 1.0, 
                       phase: float = 0.0, noise: float = 0.0) -> Tuple[NumericalArray, NumericalArray]:
        """
        Generate sinusoidal data
        
        Args:
            n: Number of points
            amplitude: Wave amplitude
            frequency: Wave frequency
            phase: Phase shift
            noise: Gaussian noise standard deviation
            
        Returns:
            Tuple of (x, y) arrays
        """
        creator = ArrayCreator()
        x = creator.linspace(0, 4 * math.pi, n)
        
        y_values = []
        for i in range(n):
            xi = x.data[i]
            yi = amplitude * math.sin(frequency * xi + phase)
            if noise > 0:
                yi += self.generator._rng.gauss(0, noise)
            y_values.append(yi)
        
        y = NumericalArray(data=y_values, shape=(n,), dtype=DType.FLOAT64)
        
        return x, y
    
    def exponential_data(self, n: int, base: float = math.e, scale: float = 1.0, 
                        noise: float = 0.0) -> Tuple[NumericalArray, NumericalArray]:
        """
        Generate exponential data
        
        Args:
            n: Number of points
            base: Exponential base
            scale: Scaling factor
            noise: Gaussian noise standard deviation
            
        Returns:
            Tuple of (x, y) arrays
        """
        creator = ArrayCreator()
        x = creator.linspace(0, 5, n)
        
        y_values = []
        for i in range(n):
            xi = x.data[i]
            yi = scale * (base ** xi)
            if noise > 0:
                yi += self.generator._rng.gauss(0, noise)
            y_values.append(yi)
        
        y = NumericalArray(data=y_values, shape=(n,), dtype=DType.FLOAT64)
        
        return x, y
    
    def step_data(self, n: int, n_steps: int = 5, noise: float = 0.0) -> Tuple[NumericalArray, NumericalArray]:
        """
        Generate step function data
        
        Args:
            n: Number of points
            n_steps: Number of steps
            noise: Gaussian noise standard deviation
            
        Returns:
            Tuple of (x, y) arrays
        """
        creator = ArrayCreator()
        x = creator.linspace(0, 10, n)
        
        step_size = 10.0 / n_steps
        
        y_values = []
        for i in range(n):
            xi = x.data[i]
            step_level = int(xi / step_size)
            yi = float(step_level)
            if noise > 0:
                yi += self.generator._rng.gauss(0, noise)
            y_values.append(yi)
        
        y = NumericalArray(data=y_values, shape=(n,), dtype=DType.FLOAT64)
        
        return x, y
    
    def clustered_data(self, n_clusters: int, points_per_cluster: int, 
                      cluster_std: float = 1.0) -> Tuple[NumericalArray, NumericalArray]:
        """
        Generate clustered 2D data
        
        Args:
            n_clusters: Number of clusters
            points_per_cluster: Points per cluster
            cluster_std: Standard deviation within clusters
            
        Returns:
            Tuple of (x, y) coordinates
        """
        sampler = DistributionSampler(self.generator)
        
        # Generate cluster centers
        centers_x = [self.generator._rng.uniform(-10, 10) for _ in range(n_clusters)]
        centers_y = [self.generator._rng.uniform(-10, 10) for _ in range(n_clusters)]
        
        x_values = []
        y_values = []
        
        for i in range(n_clusters):
            for _ in range(points_per_cluster):
                x_values.append(centers_x[i] + self.generator._rng.gauss(0, cluster_std))
                y_values.append(centers_y[i] + self.generator._rng.gauss(0, cluster_std))
        
        total_points = n_clusters * points_per_cluster
        x = NumericalArray(data=x_values, shape=(total_points,), dtype=DType.FLOAT64)
        y = NumericalArray(data=y_values, shape=(total_points,), dtype=DType.FLOAT64)
        
        return x, y

# Helper functions

def set_seed(seed: int):
    """Set global random seed"""
    random.seed(seed)

def rand(size: Optional[Union[int, Tuple[int, ...]]] = None) -> Union[float, NumericalArray]:
    """Random floats in [0, 1)"""
    gen = RandomGenerator()
    return gen.random(size)

def randn(size: Optional[Union[int, Tuple[int, ...]]] = None) -> Union[float, NumericalArray]:
    """Standard normal random samples"""
    sampler = DistributionSampler()
    return sampler.normal(0, 1, size)

def randint(low: int, high: int, size: Optional[int] = None) -> Union[int, NumericalArray]:
    """Random integers in [low, high)"""
    gen = RandomGenerator()
    return gen.randint(low, high, size)

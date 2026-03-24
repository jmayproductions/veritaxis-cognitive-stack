"""
Numerical Computations Module

Comprehensive mathematical operations, statistical analysis, and aggregations.
Provides element-wise operations and reductions along axes.

Based on NumPy-style numerical computing without external dependencies.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Union, Any, Callable
import math

from .array_operations import NumericalArray, DType

# Enumerations

class MathOperation(Enum):
    """Mathematical operations"""
    ADD = "add"
    SUBTRACT = "subtract"
    MULTIPLY = "multiply"
    DIVIDE = "divide"
    POWER = "power"
    SQRT = "sqrt"
    EXP = "exp"
    LOG = "log"
    LOG10 = "log10"
    SIN = "sin"
    COS = "cos"
    TAN = "tan"
    ARCSIN = "arcsin"
    ARCCOS = "arccos"
    ARCTAN = "arctan"
    ABS = "abs"
    FLOOR = "floor"
    CEIL = "ceil"
    ROUND = "round"

class StatFunction(Enum):
    """Statistical functions"""
    MEAN = "mean"
    MEDIAN = "median"
    STD = "std"
    VAR = "var"
    MIN = "min"
    MAX = "max"
    PERCENTILE = "percentile"
    QUANTILE = "quantile"
    MODE = "mode"
    RANGE = "range"
    IQR = "iqr"

class AggregationType(Enum):
    """Aggregation methods"""
    SUM = "sum"
    PROD = "prod"
    MEAN = "mean"
    MIN = "min"
    MAX = "max"
    CUMSUM = "cumsum"
    CUMPROD = "cumprod"
    DIFF = "diff"
    ALL = "all"
    ANY = "any"

# Classes

@dataclass
class NumericalOperator:
    """
    Mathematical operations on arrays
    
    Provides element-wise and universal function operations
    """
    
    def add(self, arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
        """Element-wise addition"""
        return self._binary_op(arr1, arr2, lambda x, y: x + y)
    
    def subtract(self, arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
        """Element-wise subtraction"""
        return self._binary_op(arr1, arr2, lambda x, y: x - y)
    
    def multiply(self, arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
        """Element-wise multiplication"""
        return self._binary_op(arr1, arr2, lambda x, y: x * y)
    
    def divide(self, arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
        """Element-wise division"""
        return self._binary_op(arr1, arr2, lambda x, y: x / y if y != 0 else float('inf'))
    
    def power(self, arr: NumericalArray, exponent: float) -> NumericalArray:
        """Element-wise power"""
        return self._unary_op(arr, lambda x: x ** exponent)
    
    def sqrt(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise square root"""
        return self._unary_op(arr, lambda x: math.sqrt(x) if x >= 0 else float('nan'))
    
    def exp(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise exponential"""
        return self._unary_op(arr, lambda x: math.exp(x))
    
    def log(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise natural logarithm"""
        return self._unary_op(arr, lambda x: math.log(x) if x > 0 else float('nan'))
    
    def log10(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise base-10 logarithm"""
        return self._unary_op(arr, lambda x: math.log10(x) if x > 0 else float('nan'))
    
    def sin(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise sine"""
        return self._unary_op(arr, math.sin)
    
    def cos(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise cosine"""
        return self._unary_op(arr, math.cos)
    
    def tan(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise tangent"""
        return self._unary_op(arr, math.tan)
    
    def arcsin(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise arcsine"""
        return self._unary_op(arr, lambda x: math.asin(x) if -1 <= x <= 1 else float('nan'))
    
    def arccos(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise arccosine"""
        return self._unary_op(arr, lambda x: math.acos(x) if -1 <= x <= 1 else float('nan'))
    
    def arctan(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise arctangent"""
        return self._unary_op(arr, math.atan)
    
    def arctan2(self, y: NumericalArray, x: NumericalArray) -> NumericalArray:
        """Element-wise two-argument arctangent"""
        return self._binary_op(y, x, math.atan2)
    
    def abs(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise absolute value"""
        return self._unary_op(arr, abs)
    
    def floor(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise floor"""
        return self._unary_op(arr, math.floor)
    
    def ceil(self, arr: NumericalArray) -> NumericalArray:
        """Element-wise ceiling"""
        return self._unary_op(arr, math.ceil)
    
    def round(self, arr: NumericalArray, decimals: int = 0) -> NumericalArray:
        """Element-wise rounding"""
        return self._unary_op(arr, lambda x: round(x, decimals))
    
    def clip(self, arr: NumericalArray, min_val: float, max_val: float) -> NumericalArray:
        """Clip values to range"""
        return self._unary_op(arr, lambda x: max(min_val, min(max_val, x)))
    
    def _unary_op(self, arr: NumericalArray, func: Callable) -> NumericalArray:
        """Apply unary operation element-wise"""
        def apply_nested(data):
            if isinstance(data, list):
                return [apply_nested(item) for item in data]
            return func(data)
        
        result_data = apply_nested(arr.data)
        return NumericalArray(data=result_data, shape=arr.shape, dtype=arr.dtype)
    
    def _binary_op(self, arr1: NumericalArray, arr2: Union[NumericalArray, float], 
                   func: Callable) -> NumericalArray:
        """Apply binary operation element-wise"""
        # Handle scalar
        if not isinstance(arr2, NumericalArray):
            return self._unary_op(arr1, lambda x: func(x, arr2))
        
        # Handle array-array operation
        def apply_nested(data1, data2):
            if isinstance(data1, list) and isinstance(data2, list):
                return [apply_nested(d1, d2) for d1, d2 in zip(data1, data2)]
            return func(data1, data2)
        
        result_data = apply_nested(arr1.data, arr2.data)
        return NumericalArray(data=result_data, shape=arr1.shape, dtype=arr1.dtype)

@dataclass
class StatisticalAnalyzer:
    """
    Statistical analysis operations
    
    Provides descriptive statistics and distribution measures
    """
    
    def mean(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Calculate mean
        
        Args:
            arr: Input array
            axis: Axis along which to compute (None for all)
            
        Returns:
            Mean value or array
        """
        if axis is None:
            flat = arr.flatten()
            return sum(flat) / len(flat)
        
        # Axis-specific mean
        return self._reduce_along_axis(arr, axis, lambda x: sum(x) / len(x))
    
    def median(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Calculate median
        
        Args:
            arr: Input array
            axis: Axis along which to compute (None for all)
            
        Returns:
            Median value or array
        """
        if axis is None:
            flat = sorted(arr.flatten())
            n = len(flat)
            if n % 2 == 0:
                return (flat[n//2 - 1] + flat[n//2]) / 2
            return flat[n//2]
        
        def _median(x):
            sorted_x = sorted(x)
            n = len(sorted_x)
            if n % 2 == 0:
                return (sorted_x[n//2 - 1] + sorted_x[n//2]) / 2
            return sorted_x[n//2]
        
        return self._reduce_along_axis(arr, axis, _median)
    
    def std(self, arr: NumericalArray, axis: Optional[int] = None, ddof: int = 0) -> Union[float, NumericalArray]:
        """
        Calculate standard deviation
        
        Args:
            arr: Input array
            axis: Axis along which to compute (None for all)
            ddof: Delta degrees of freedom
            
        Returns:
            Standard deviation
        """
        variance = self.var(arr, axis, ddof)
        
        if isinstance(variance, NumericalArray):
            op = NumericalOperator()
            return op.sqrt(variance)
        return math.sqrt(variance)
    
    def var(self, arr: NumericalArray, axis: Optional[int] = None, ddof: int = 0) -> Union[float, NumericalArray]:
        """
        Calculate variance
        
        Args:
            arr: Input array
            axis: Axis along which to compute (None for all)
            ddof: Delta degrees of freedom
            
        Returns:
            Variance
        """
        if axis is None:
            flat = arr.flatten()
            mean_val = sum(flat) / len(flat)
            variance = sum((x - mean_val) ** 2 for x in flat) / (len(flat) - ddof)
            return variance
        
        def _var(x):
            mean_val = sum(x) / len(x)
            return sum((val - mean_val) ** 2 for val in x) / (len(x) - ddof)
        
        return self._reduce_along_axis(arr, axis, _var)
    
    def min(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """Calculate minimum"""
        if axis is None:
            return min(arr.flatten())
        
        return self._reduce_along_axis(arr, axis, min)
    
    def max(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """Calculate maximum"""
        if axis is None:
            return max(arr.flatten())
        
        return self._reduce_along_axis(arr, axis, max)
    
    def percentile(self, arr: NumericalArray, q: float, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Calculate percentile
        
        Args:
            arr: Input array
            q: Percentile (0-100)
            axis: Axis along which to compute
            
        Returns:
            Percentile value
        """
        if axis is None:
            flat = sorted(arr.flatten())
            n = len(flat)
            k = (n - 1) * q / 100
            f = math.floor(k)
            c = math.ceil(k)
            if f == c:
                return flat[int(k)]
            return flat[int(f)] * (c - k) + flat[int(c)] * (k - f)
        
        def _percentile(x):
            sorted_x = sorted(x)
            n = len(sorted_x)
            k = (n - 1) * q / 100
            f = math.floor(k)
            c = math.ceil(k)
            if f == c:
                return sorted_x[int(k)]
            return sorted_x[int(f)] * (c - k) + sorted_x[int(c)] * (k - f)
        
        return self._reduce_along_axis(arr, axis, _percentile)
    
    def quantile(self, arr: NumericalArray, q: float, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """Calculate quantile (percentile in 0-1 range)"""
        return self.percentile(arr, q * 100, axis)
    
    def mode(self, arr: NumericalArray) -> float:
        """Calculate mode (most frequent value)"""
        from collections import Counter
        flat = arr.flatten()
        counts = Counter(flat)
        return counts.most_common(1)[0][0]
    
    def range(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """Calculate range (max - min)"""
        if axis is None:
            return max(arr.flatten()) - min(arr.flatten())
        
        return self._reduce_along_axis(arr, axis, lambda x: max(x) - min(x))
    
    def iqr(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """Calculate interquartile range (Q3 - Q1)"""
        q75 = self.percentile(arr, 75, axis)
        q25 = self.percentile(arr, 25, axis)
        
        if isinstance(q75, NumericalArray):
            op = NumericalOperator()
            return op.subtract(q75, q25)
        return q75 - q25
    
    def _reduce_along_axis(self, arr: NumericalArray, axis: int, func: Callable) -> NumericalArray:
        """Apply reduction function along axis"""
        if arr.ndim == 1:
            return func(arr.data)
        
        if axis == 0:
            # Reduce along first axis (across rows)
            if arr.ndim == 2:
                result = []
                for col in range(arr.shape[1]):
                    column_data = [arr.data[row][col] for row in range(arr.shape[0])]
                    result.append(func(column_data))
                return NumericalArray(data=result, shape=(arr.shape[1],), dtype=arr.dtype)
        
        elif axis == 1:
            # Reduce along second axis (across columns)
            if arr.ndim == 2:
                result = [func(row) for row in arr.data]
                return NumericalArray(data=result, shape=(arr.shape[0],), dtype=arr.dtype)
        
        return arr

@dataclass
class Aggregator:
    """
    Aggregation operations
    
    Provides sum, product, cumulative operations
    """
    
    def sum(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Sum array elements
        
        Args:
            arr: Input array
            axis: Axis along which to sum (None for all)
            
        Returns:
            Sum value or array
        """
        if axis is None:
            return sum(arr.flatten())
        
        analyzer = StatisticalAnalyzer()
        return analyzer._reduce_along_axis(arr, axis, sum)
    
    def prod(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
        """
        Product of array elements
        
        Args:
            arr: Input array
            axis: Axis along which to compute (None for all)
            
        Returns:
            Product value or array
        """
        def _prod(x):
            result = 1
            for val in x:
                result *= val
            return result
        
        if axis is None:
            return _prod(arr.flatten())
        
        analyzer = StatisticalAnalyzer()
        return analyzer._reduce_along_axis(arr, axis, _prod)
    
    def cumsum(self, arr: NumericalArray) -> NumericalArray:
        """
        Cumulative sum
        
        Args:
            arr: Input array
            
        Returns:
            Array of cumulative sums
        """
        flat = arr.flatten()
        cumulative = []
        total = 0
        for val in flat:
            total += val
            cumulative.append(total)
        
        return NumericalArray(data=cumulative, shape=(len(cumulative),), dtype=arr.dtype)
    
    def cumprod(self, arr: NumericalArray) -> NumericalArray:
        """
        Cumulative product
        
        Args:
            arr: Input array
            
        Returns:
            Array of cumulative products
        """
        flat = arr.flatten()
        cumulative = []
        total = 1
        for val in flat:
            total *= val
            cumulative.append(total)
        
        return NumericalArray(data=cumulative, shape=(len(cumulative),), dtype=arr.dtype)
    
    def diff(self, arr: NumericalArray, n: int = 1) -> NumericalArray:
        """
        Calculate n-th discrete difference
        
        Args:
            arr: Input array
            n: Number of times to difference
            
        Returns:
            Array of differences
        """
        flat = arr.flatten()
        
        for _ in range(n):
            flat = [flat[i+1] - flat[i] for i in range(len(flat) - 1)]
        
        return NumericalArray(data=flat, shape=(len(flat),), dtype=arr.dtype)
    
    def all(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[bool, NumericalArray]:
        """Check if all elements are True"""
        if axis is None:
            return all(arr.flatten())
        
        analyzer = StatisticalAnalyzer()
        return analyzer._reduce_along_axis(arr, axis, all)
    
    def any(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[bool, NumericalArray]:
        """Check if any element is True"""
        if axis is None:
            return any(arr.flatten())
        
        analyzer = StatisticalAnalyzer()
        return analyzer._reduce_along_axis(arr, axis, any)
    
    def argmin(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[int, NumericalArray]:
        """Index of minimum value"""
        if axis is None:
            flat = arr.flatten()
            return flat.index(min(flat))
        
        analyzer = StatisticalAnalyzer()
        return analyzer._reduce_along_axis(arr, axis, lambda x: x.index(min(x)))
    
    def argmax(self, arr: NumericalArray, axis: Optional[int] = None) -> Union[int, NumericalArray]:
        """Index of maximum value"""
        if axis is None:
            flat = arr.flatten()
            return flat.index(max(flat))
        
        analyzer = StatisticalAnalyzer()
        return analyzer._reduce_along_axis(arr, axis, lambda x: x.index(max(x)))

@dataclass
class UniversalFunction:
    """
    Universal function wrapper
    
    Provides ufunc-style operations
    """
    operator: NumericalOperator = field(default_factory=NumericalOperator)
    
    def apply(self, arr: NumericalArray, func_name: str, *args) -> NumericalArray:
        """
        Apply universal function
        
        Args:
            arr: Input array
            func_name: Function name
            *args: Additional arguments
            
        Returns:
            Result array
        """
        func = getattr(self.operator, func_name, None)
        if func is None:
            raise ValueError(f"Unknown function: {func_name}")
        
        return func(arr, *args)
    
    def vectorize(self, func: Callable) -> Callable:
        """
        Vectorize a scalar function
        
        Args:
            func: Scalar function
            
        Returns:
            Vectorized function
        """
        def vectorized(arr: NumericalArray) -> NumericalArray:
            return self.operator._unary_op(arr, func)
        
        return vectorized

# Helper functions

def add(arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
    """Add arrays or array and scalar"""
    op = NumericalOperator()
    return op.add(arr1, arr2)

def subtract(arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
    """Subtract arrays or array and scalar"""
    op = NumericalOperator()
    return op.subtract(arr1, arr2)

def multiply(arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
    """Multiply arrays or array and scalar"""
    op = NumericalOperator()
    return op.multiply(arr1, arr2)

def divide(arr1: NumericalArray, arr2: Union[NumericalArray, float]) -> NumericalArray:
    """Divide arrays or array and scalar"""
    op = NumericalOperator()
    return op.divide(arr1, arr2)

def mean(arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
    """Calculate mean"""
    analyzer = StatisticalAnalyzer()
    return analyzer.mean(arr, axis)

def std(arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
    """Calculate standard deviation"""
    analyzer = StatisticalAnalyzer()
    return analyzer.std(arr, axis)

def sum_array(arr: NumericalArray, axis: Optional[int] = None) -> Union[float, NumericalArray]:
    """Sum array elements"""
    agg = Aggregator()
    return agg.sum(arr, axis)

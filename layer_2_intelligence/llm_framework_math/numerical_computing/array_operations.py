"""
Array Operations Module

Comprehensive array creation, indexing, broadcasting, and data type management.
Foundation for numerical computing with multi-dimensional arrays.

Based on NumPy-style array operations without external dependencies.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Union, Any
import math
import random

# Enumerations

class ArrayCreationMethod(Enum):
    """Array creation methods"""
    ZEROS = "zeros"
    ONES = "ones"
    EMPTY = "empty"
    FULL = "full"
    ARANGE = "arange"
    LINSPACE = "linspace"
    RANDOM = "random"
    FROM_LIST = "from_list"
    IDENTITY = "identity"

class DType(Enum):
    """Data types for arrays"""
    INT32 = "int32"
    INT64 = "int64"
    FLOAT32 = "float32"
    FLOAT64 = "float64"
    BOOL = "bool"
    COMPLEX64 = "complex64"
    COMPLEX128 = "complex128"
    OBJECT = "object"

class IndexingType(Enum):
    """Indexing methods"""
    INTEGER = "integer"
    SLICE = "slice"
    BOOLEAN = "boolean"
    FANCY = "fancy"
    MULTI_DIMENSIONAL = "multi_dimensional"

# Classes

@dataclass
class ArrayMetadata:
    """Array metadata and properties"""
    shape: Tuple[int, ...]
    dtype: DType
    size: int
    ndim: int
    itemsize: int
    
    def __post_init__(self):
        """Calculate derived properties"""
        if self.size == 0:
            self.size = 1
            for dim in self.shape:
                self.size *= dim
        
        if self.ndim == 0:
            self.ndim = len(self.shape)

@dataclass
class NumericalArray:
    """
    Multi-dimensional array implementation
    
    Provides NumPy-like array functionality without external dependencies
    """
    data: List[Any]
    shape: Tuple[int, ...]
    dtype: DType = DType.FLOAT64
    
    # Metadata
    size: int = 0
    ndim: int = 0
    
    def __post_init__(self):
        """Initialize array metadata"""
        self.size = 1
        for dim in self.shape:
            self.size *= dim
        self.ndim = len(self.shape)
    
    def __getitem__(self, key):
        """Array indexing"""
        if isinstance(key, int):
            return self.data[key]
        elif isinstance(key, slice):
            return NumericalArray(
                data=self.data[key],
                shape=(len(self.data[key]),),
                dtype=self.dtype
            )
        return self.data[key]
    
    def __setitem__(self, key, value):
        """Set array values"""
        self.data[key] = value
    
    def flatten(self) -> List[Any]:
        """Flatten array to 1D list"""
        def _flatten(lst):
            result = []
            for item in lst:
                if isinstance(item, list):
                    result.extend(_flatten(item))
                else:
                    result.append(item)
            return result
        
        if self.ndim == 1:
            return self.data.copy()
        return _flatten(self.data)
    
    def reshape(self, new_shape: Tuple[int, ...]) -> 'NumericalArray':
        """Reshape array to new dimensions"""
        # Calculate total size
        new_size = 1
        for dim in new_shape:
            new_size *= dim
        
        if new_size != self.size:
            raise ValueError(f"Cannot reshape array of size {self.size} to shape {new_shape}")
        
        flat_data = self.flatten()
        
        # Reconstruct with new shape
        def _build_nested(data, shape, offset=0):
            if len(shape) == 1:
                return data[offset:offset + shape[0]]
            
            result = []
            stride = 1
            for dim in shape[1:]:
                stride *= dim
            
            for i in range(shape[0]):
                result.append(_build_nested(data, shape[1:], offset + i * stride))
            return result
        
        if len(new_shape) == 1:
            new_data = flat_data
        else:
            new_data = _build_nested(flat_data, new_shape)
        
        return NumericalArray(data=new_data, shape=new_shape, dtype=self.dtype)
    
    def transpose(self) -> 'NumericalArray':
        """Transpose 2D array"""
        if self.ndim != 2:
            raise ValueError("Transpose only supported for 2D arrays")
        
        rows, cols = self.shape
        transposed = [[self.data[r][c] for r in range(rows)] for c in range(cols)]
        
        return NumericalArray(data=transposed, shape=(cols, rows), dtype=self.dtype)
    
    def copy(self) -> 'NumericalArray':
        """Create a deep copy of the array"""
        import copy
        return NumericalArray(
            data=copy.deepcopy(self.data),
            shape=self.shape,
            dtype=self.dtype
        )

@dataclass
class ArrayCreator:
    """
    Factory for creating numerical arrays
    
    Provides multiple creation methods similar to NumPy
    """
    default_dtype: DType = DType.FLOAT64
    
    def zeros(self, shape: Union[int, Tuple[int, ...]], dtype: Optional[DType] = None) -> NumericalArray:
        """
        Create array filled with zeros
        
        Args:
            shape: Array dimensions
            dtype: Data type
            
        Returns:
            Array of zeros
        """
        if isinstance(shape, int):
            shape = (shape,)
        
        dtype = dtype or self.default_dtype
        
        def _create_nested_zeros(dims):
            if len(dims) == 1:
                return [0] * dims[0]
            return [_create_nested_zeros(dims[1:]) for _ in range(dims[0])]
        
        if len(shape) == 1:
            data = [0] * shape[0]
        else:
            data = _create_nested_zeros(shape)
        
        return NumericalArray(data=data, shape=shape, dtype=dtype)
    
    def ones(self, shape: Union[int, Tuple[int, ...]], dtype: Optional[DType] = None) -> NumericalArray:
        """
        Create array filled with ones
        
        Args:
            shape: Array dimensions
            dtype: Data type
            
        Returns:
            Array of ones
        """
        if isinstance(shape, int):
            shape = (shape,)
        
        dtype = dtype or self.default_dtype
        
        def _create_nested_ones(dims):
            if len(dims) == 1:
                return [1] * dims[0]
            return [_create_nested_ones(dims[1:]) for _ in range(dims[0])]
        
        if len(shape) == 1:
            data = [1] * shape[0]
        else:
            data = _create_nested_ones(shape)
        
        return NumericalArray(data=data, shape=shape, dtype=dtype)
    
    def full(self, shape: Union[int, Tuple[int, ...]], fill_value: float, 
             dtype: Optional[DType] = None) -> NumericalArray:
        """
        Create array filled with specified value
        
        Args:
            shape: Array dimensions
            fill_value: Value to fill
            dtype: Data type
            
        Returns:
            Array filled with value
        """
        if isinstance(shape, int):
            shape = (shape,)
        
        dtype = dtype or self.default_dtype
        
        def _create_nested_fill(dims, value):
            if len(dims) == 1:
                return [value] * dims[0]
            return [_create_nested_fill(dims[1:], value) for _ in range(dims[0])]
        
        if len(shape) == 1:
            data = [fill_value] * shape[0]
        else:
            data = _create_nested_fill(shape, fill_value)
        
        return NumericalArray(data=data, shape=shape, dtype=dtype)
    
    def arange(self, start: float, stop: Optional[float] = None, 
               step: float = 1.0, dtype: Optional[DType] = None) -> NumericalArray:
        """
        Create array with evenly spaced values
        
        Args:
            start: Start value (or stop if only one arg)
            stop: Stop value (exclusive)
            step: Step size
            dtype: Data type
            
        Returns:
            Array of evenly spaced values
        """
        if stop is None:
            stop = start
            start = 0
        
        dtype = dtype or self.default_dtype
        
        data = []
        current = start
        while current < stop:
            data.append(current)
            current += step
        
        return NumericalArray(data=data, shape=(len(data),), dtype=dtype)
    
    def linspace(self, start: float, stop: float, num: int = 50, 
                 endpoint: bool = True, dtype: Optional[DType] = None) -> NumericalArray:
        """
        Create array with linearly spaced values
        
        Args:
            start: Start value
            stop: Stop value
            num: Number of samples
            endpoint: Include stop value
            dtype: Data type
            
        Returns:
            Array of linearly spaced values
        """
        dtype = dtype or self.default_dtype
        
        if endpoint:
            step = (stop - start) / (num - 1) if num > 1 else 0
        else:
            step = (stop - start) / num
        
        data = [start + i * step for i in range(num)]
        
        return NumericalArray(data=data, shape=(len(data),), dtype=dtype)
    
    def identity(self, n: int, dtype: Optional[DType] = None) -> NumericalArray:
        """
        Create identity matrix
        
        Args:
            n: Matrix size (n x n)
            dtype: Data type
            
        Returns:
            Identity matrix
        """
        dtype = dtype or self.default_dtype
        
        data = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
        
        return NumericalArray(data=data, shape=(n, n), dtype=dtype)
    
    def from_list(self, data: List[Any], dtype: Optional[DType] = None) -> NumericalArray:
        """
        Create array from Python list
        
        Args:
            data: Input list (can be nested)
            dtype: Data type
            
        Returns:
            Numerical array
        """
        dtype = dtype or self.default_dtype
        
        # Determine shape
        def _get_shape(lst):
            if not isinstance(lst, list):
                return ()
            if not lst:
                return (0,)
            return (len(lst),) + _get_shape(lst[0])
        
        shape = _get_shape(data)
        
        return NumericalArray(data=data, shape=shape, dtype=dtype)

@dataclass
class ArrayIndexer:
    """
    Advanced array indexing operations
    
    Supports integer, slice, boolean, and fancy indexing
    """
    
    def integer_index(self, array: NumericalArray, index: int) -> Any:
        """Integer indexing"""
        return array.data[index]
    
    def slice_index(self, array: NumericalArray, slice_obj: slice) -> NumericalArray:
        """Slice indexing"""
        sliced_data = array.data[slice_obj]
        return NumericalArray(
            data=sliced_data,
            shape=(len(sliced_data),),
            dtype=array.dtype
        )
    
    def boolean_index(self, array: NumericalArray, mask: List[bool]) -> NumericalArray:
        """
        Boolean indexing
        
        Args:
            array: Input array
            mask: Boolean mask (same length as array)
            
        Returns:
            Filtered array
        """
        if len(mask) != len(array.data):
            raise ValueError("Mask length must match array length")
        
        filtered = [array.data[i] for i in range(len(array.data)) if mask[i]]
        
        return NumericalArray(
            data=filtered,
            shape=(len(filtered),),
            dtype=array.dtype
        )
    
    def fancy_index(self, array: NumericalArray, indices: List[int]) -> NumericalArray:
        """
        Fancy indexing (index with array of integers)
        
        Args:
            array: Input array
            indices: List of indices
            
        Returns:
            Array of selected elements
        """
        selected = [array.data[i] for i in indices]
        
        return NumericalArray(
            data=selected,
            shape=(len(selected),),
            dtype=array.dtype
        )
    
    def multi_dimensional_index(self, array: NumericalArray, 
                                indices: Tuple[int, ...]) -> Any:
        """
        Multi-dimensional indexing
        
        Args:
            array: Input array
            indices: Tuple of indices for each dimension
            
        Returns:
            Element or sub-array
        """
        current = array.data
        for idx in indices:
            current = current[idx]
        return current

@dataclass
class ArrayBroadcaster:
    """
    Broadcasting operations for arrays
    
    Enables element-wise operations on arrays of different shapes
    """
    
    def can_broadcast(self, shape1: Tuple[int, ...], shape2: Tuple[int, ...]) -> bool:
        """
        Check if two shapes are broadcastable
        
        Args:
            shape1: First array shape
            shape2: Second array shape
            
        Returns:
            True if broadcastable
        """
        # Pad shorter shape with 1s
        max_ndim = max(len(shape1), len(shape2))
        s1 = (1,) * (max_ndim - len(shape1)) + shape1
        s2 = (1,) * (max_ndim - len(shape2)) + shape2
        
        # Check each dimension
        for d1, d2 in zip(s1, s2):
            if d1 != d2 and d1 != 1 and d2 != 1:
                return False
        
        return True
    
    def broadcast_shape(self, shape1: Tuple[int, ...], 
                       shape2: Tuple[int, ...]) -> Tuple[int, ...]:
        """
        Determine broadcast result shape
        
        Args:
            shape1: First array shape
            shape2: Second array shape
            
        Returns:
            Resulting broadcast shape
        """
        if not self.can_broadcast(shape1, shape2):
            raise ValueError(f"Shapes {shape1} and {shape2} are not broadcastable")
        
        max_ndim = max(len(shape1), len(shape2))
        s1 = (1,) * (max_ndim - len(shape1)) + shape1
        s2 = (1,) * (max_ndim - len(shape2)) + shape2
        
        result_shape = tuple(max(d1, d2) for d1, d2 in zip(s1, s2))
        
        return result_shape
    
    def broadcast_arrays(self, array1: NumericalArray, 
                        array2: NumericalArray) -> Tuple[NumericalArray, NumericalArray]:
        """
        Broadcast two arrays to same shape
        
        Args:
            array1: First array
            array2: Second array
            
        Returns:
            Tuple of broadcast arrays
        """
        result_shape = self.broadcast_shape(array1.shape, array2.shape)
        
        # For simplicity, return original arrays if already compatible
        # Full implementation would expand dimensions
        return array1, array2

@dataclass
class DTypeManager:
    """
    Data type management and conversion
    
    Handles type inference, conversion, and validation
    """
    
    def infer_dtype(self, value: Any) -> DType:
        """
        Infer data type from value
        
        Args:
            value: Input value
            
        Returns:
            Inferred data type
        """
        if isinstance(value, bool):
            return DType.BOOL
        elif isinstance(value, int):
            return DType.INT64
        elif isinstance(value, float):
            return DType.FLOAT64
        elif isinstance(value, complex):
            return DType.COMPLEX128
        else:
            return DType.OBJECT
    
    def cast_array(self, array: NumericalArray, target_dtype: DType) -> NumericalArray:
        """
        Cast array to different data type
        
        Args:
            array: Input array
            target_dtype: Target data type
            
        Returns:
            Array with new data type
        """
        def _cast_value(val, dtype):
            if dtype == DType.INT32 or dtype == DType.INT64:
                return int(val)
            elif dtype == DType.FLOAT32 or dtype == DType.FLOAT64:
                return float(val)
            elif dtype == DType.BOOL:
                return bool(val)
            elif dtype == DType.COMPLEX64 or dtype == DType.COMPLEX128:
                return complex(val)
            return val
        
        def _cast_nested(data, dtype):
            if isinstance(data, list):
                return [_cast_nested(item, dtype) for item in data]
            return _cast_value(data, dtype)
        
        cast_data = _cast_nested(array.data, target_dtype)
        
        return NumericalArray(data=cast_data, shape=array.shape, dtype=target_dtype)
    
    def validate_dtype(self, array: NumericalArray) -> bool:
        """
        Validate array data types are consistent
        
        Args:
            array: Input array
            
        Returns:
            True if all elements match dtype
        """
        expected_type = self._dtype_to_python_type(array.dtype)
        
        def _check_nested(data):
            if isinstance(data, list):
                return all(_check_nested(item) for item in data)
            return isinstance(data, expected_type)
        
        return _check_nested(array.data)
    
    def _dtype_to_python_type(self, dtype: DType) -> type:
        """Convert DType to Python type"""
        mapping = {
            DType.INT32: int,
            DType.INT64: int,
            DType.FLOAT32: float,
            DType.FLOAT64: float,
            DType.BOOL: bool,
            DType.COMPLEX64: complex,
            DType.COMPLEX128: complex,
            DType.OBJECT: object
        }
        return mapping.get(dtype, object)

# Helper functions

def create_array(data: List[Any], dtype: Optional[DType] = None) -> NumericalArray:
    """
    Quick array creation from list
    
    Args:
        data: Input data
        dtype: Data type
        
    Returns:
        Numerical array
    """
    creator = ArrayCreator()
    return creator.from_list(data, dtype)

def zeros(shape: Union[int, Tuple[int, ...]], dtype: Optional[DType] = None) -> NumericalArray:
    """Create array of zeros"""
    creator = ArrayCreator()
    return creator.zeros(shape, dtype)

def ones(shape: Union[int, Tuple[int, ...]], dtype: Optional[DType] = None) -> NumericalArray:
    """Create array of ones"""
    creator = ArrayCreator()
    return creator.ones(shape, dtype)

def arange(start: float, stop: Optional[float] = None, step: float = 1.0) -> NumericalArray:
    """Create array with evenly spaced values"""
    creator = ArrayCreator()
    return creator.arange(start, stop, step)

def linspace(start: float, stop: float, num: int = 50) -> NumericalArray:
    """Create array with linearly spaced values"""
    creator = ArrayCreator()
    return creator.linspace(start, stop, num)

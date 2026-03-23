"""
Advanced Array Manipulation Module

Comprehensive array concatenation, splitting, reshaping, and memory management.
Provides advanced manipulation operations for multi-dimensional arrays.

Based on NumPy-style array manipulation without external dependencies.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple, Union, Any
import copy

from .array_operations import NumericalArray, DType, ArrayCreator

# Enumerations

class ConcatenationAxis(Enum):
    """Concatenation axes"""
    AXIS_0 = 0
    AXIS_1 = 1
    AXIS_2 = 2
    VERTICAL = "vertical"
    HORIZONTAL = "horizontal"
    DEPTH = "depth"

class SplitMethod(Enum):
    """Array splitting methods"""
    EQUAL = "equal"
    INDICES = "indices"
    SECTIONS = "sections"

class MemoryOrder(Enum):
    """Memory layout order"""
    C_ORDER = "c"  # Row-major (C-style)
    F_ORDER = "f"  # Column-major (Fortran-style)
    ANY = "any"

class ReshapeMode(Enum):
    """Reshape operation modes"""
    COPY = "copy"
    VIEW = "view"
    INFER = "infer"

# Classes

@dataclass
class ArrayConcatenator:
    """
    Array concatenation operations
    
    Provides methods to join arrays along different axes
    """
    
    def concatenate(self, arrays: List[NumericalArray], axis: int = 0) -> NumericalArray:
        """
        Concatenate arrays along specified axis
        
        Args:
            arrays: List of arrays to concatenate
            axis: Axis along which to concatenate
            
        Returns:
            Concatenated array
        """
        if not arrays:
            raise ValueError("Need at least one array to concatenate")
        
        if len(arrays) == 1:
            return arrays[0]
        
        # Check dimensionality
        ndim = arrays[0].ndim
        if not all(arr.ndim == ndim for arr in arrays):
            raise ValueError("All arrays must have same number of dimensions")
        
        # 1D concatenation
        if ndim == 1:
            result = []
            for arr in arrays:
                result.extend(arr.data)
            return NumericalArray(data=result, shape=(len(result),), dtype=arrays[0].dtype)
        
        # 2D concatenation
        if ndim == 2:
            if axis == 0:
                # Vertical stack (row concatenation)
                result = []
                for arr in arrays:
                    result.extend(arr.data)
                return NumericalArray(
                    data=result,
                    shape=(len(result), arrays[0].shape[1]),
                    dtype=arrays[0].dtype
                )
            elif axis == 1:
                # Horizontal stack (column concatenation)
                if not all(arr.shape[0] == arrays[0].shape[0] for arr in arrays):
                    raise ValueError("All arrays must have same number of rows")
                
                result = []
                for i in range(arrays[0].shape[0]):
                    row = []
                    for arr in arrays:
                        row.extend(arr.data[i])
                    result.append(row)
                
                total_cols = sum(arr.shape[1] for arr in arrays)
                return NumericalArray(
                    data=result,
                    shape=(arrays[0].shape[0], total_cols),
                    dtype=arrays[0].dtype
                )
        
        raise ValueError(f"Concatenation not supported for axis {axis} with ndim {ndim}")
    
    def vstack(self, arrays: List[NumericalArray]) -> NumericalArray:
        """
        Stack arrays vertically (row-wise)
        
        Args:
            arrays: Arrays to stack
            
        Returns:
            Vertically stacked array
        """
        # Convert 1D to 2D
        arrays_2d = []
        for arr in arrays:
            if arr.ndim == 1:
                arrays_2d.append(NumericalArray(
                    data=[arr.data],
                    shape=(1, arr.shape[0]),
                    dtype=arr.dtype
                ))
            else:
                arrays_2d.append(arr)
        
        return self.concatenate(arrays_2d, axis=0)
    
    def hstack(self, arrays: List[NumericalArray]) -> NumericalArray:
        """
        Stack arrays horizontally (column-wise)
        
        Args:
            arrays: Arrays to stack
            
        Returns:
            Horizontally stacked array
        """
        # For 1D arrays, concatenate normally
        if arrays[0].ndim == 1:
            return self.concatenate(arrays, axis=0)
        
        # For 2D arrays, concatenate along axis 1
        return self.concatenate(arrays, axis=1)
    
    def dstack(self, arrays: List[NumericalArray]) -> NumericalArray:
        """
        Stack arrays depth-wise (along third axis)
        
        Args:
            arrays: Arrays to stack
            
        Returns:
            Depth-stacked array
        """
        # Simplified 3D stacking
        if not all(arr.shape == arrays[0].shape for arr in arrays):
            raise ValueError("All arrays must have same shape for dstack")
        
        # Create 3D structure
        result = [arr.data for arr in arrays]
        
        if arrays[0].ndim == 1:
            new_shape = (1, arrays[0].shape[0], len(arrays))
        elif arrays[0].ndim == 2:
            new_shape = (arrays[0].shape[0], arrays[0].shape[1], len(arrays))
        else:
            raise ValueError("dstack only supports 1D and 2D arrays")
        
        return NumericalArray(data=result, shape=new_shape, dtype=arrays[0].dtype)
    
    def column_stack(self, arrays: List[NumericalArray]) -> NumericalArray:
        """
        Stack 1D arrays as columns into 2D array
        
        Args:
            arrays: 1D arrays to stack as columns
            
        Returns:
            2D array with arrays as columns
        """
        if not all(arr.ndim == 1 for arr in arrays):
            raise ValueError("column_stack requires 1D arrays")
        
        if not all(arr.shape[0] == arrays[0].shape[0] for arr in arrays):
            raise ValueError("All arrays must have same length")
        
        rows = arrays[0].shape[0]
        cols = len(arrays)
        
        result = [[arrays[j].data[i] for j in range(cols)] for i in range(rows)]
        
        return NumericalArray(data=result, shape=(rows, cols), dtype=arrays[0].dtype)
    
    def row_stack(self, arrays: List[NumericalArray]) -> NumericalArray:
        """
        Stack arrays as rows (same as vstack)
        
        Args:
            arrays: Arrays to stack as rows
            
        Returns:
            Stacked array
        """
        return self.vstack(arrays)

@dataclass
class ArraySplitter:
    """
    Array splitting operations
    
    Provides methods to split arrays into multiple sub-arrays
    """
    
    def split(self, arr: NumericalArray, indices_or_sections: Union[int, List[int]], 
              axis: int = 0) -> List[NumericalArray]:
        """
        Split array into multiple sub-arrays
        
        Args:
            arr: Array to split
            indices_or_sections: Number of equal sections or list of indices
            axis: Axis along which to split
            
        Returns:
            List of sub-arrays
        """
        if isinstance(indices_or_sections, int):
            return self._split_equal(arr, indices_or_sections, axis)
        else:
            return self._split_indices(arr, indices_or_sections, axis)
    
    def _split_equal(self, arr: NumericalArray, sections: int, axis: int) -> List[NumericalArray]:
        """Split into equal sections"""
        if arr.ndim == 1:
            if axis != 0:
                raise ValueError("Invalid axis for 1D array")
            
            n = arr.shape[0]
            if n % sections != 0:
                raise ValueError("Array cannot be divided into equal sections")
            
            size = n // sections
            result = []
            
            for i in range(sections):
                start = i * size
                end = start + size
                sub_data = arr.data[start:end]
                result.append(NumericalArray(data=sub_data, shape=(size,), dtype=arr.dtype))
            
            return result
        
        if arr.ndim == 2:
            if axis == 0:
                # Split rows
                n = arr.shape[0]
                if n % sections != 0:
                    raise ValueError("Array cannot be divided into equal sections")
                
                size = n // sections
                result = []
                
                for i in range(sections):
                    start = i * size
                    end = start + size
                    sub_data = arr.data[start:end]
                    result.append(NumericalArray(
                        data=sub_data,
                        shape=(size, arr.shape[1]),
                        dtype=arr.dtype
                    ))
                
                return result
            
            elif axis == 1:
                # Split columns
                n = arr.shape[1]
                if n % sections != 0:
                    raise ValueError("Array cannot be divided into equal sections")
                
                size = n // sections
                result = []
                
                for i in range(sections):
                    start = i * size
                    end = start + size
                    sub_data = [row[start:end] for row in arr.data]
                    result.append(NumericalArray(
                        data=sub_data,
                        shape=(arr.shape[0], size),
                        dtype=arr.dtype
                    ))
                
                return result
        
        raise ValueError(f"Split not supported for axis {axis} with ndim {arr.ndim}")
    
    def _split_indices(self, arr: NumericalArray, indices: List[int], 
                      axis: int) -> List[NumericalArray]:
        """Split at specified indices"""
        if arr.ndim == 1:
            result = []
            prev = 0
            
            for idx in indices:
                sub_data = arr.data[prev:idx]
                result.append(NumericalArray(data=sub_data, shape=(len(sub_data),), dtype=arr.dtype))
                prev = idx
            
            # Last section
            sub_data = arr.data[prev:]
            result.append(NumericalArray(data=sub_data, shape=(len(sub_data),), dtype=arr.dtype))
            
            return result
        
        raise ValueError("Index splitting only implemented for 1D arrays")
    
    def hsplit(self, arr: NumericalArray, indices_or_sections: Union[int, List[int]]) -> List[NumericalArray]:
        """Split array horizontally (column-wise)"""
        if arr.ndim == 1:
            return self.split(arr, indices_or_sections, axis=0)
        return self.split(arr, indices_or_sections, axis=1)
    
    def vsplit(self, arr: NumericalArray, indices_or_sections: Union[int, List[int]]) -> List[NumericalArray]:
        """Split array vertically (row-wise)"""
        return self.split(arr, indices_or_sections, axis=0)

@dataclass
class ArrayReshaper:
    """
    Array reshaping operations
    
    Provides methods to change array shape and dimensions
    """
    
    def reshape(self, arr: NumericalArray, new_shape: Tuple[int, ...]) -> NumericalArray:
        """
        Reshape array to new dimensions
        
        Args:
            arr: Input array
            new_shape: Target shape (can contain -1 for auto-inference)
            
        Returns:
            Reshaped array
        """
        # Handle -1 in shape (auto-infer dimension)
        if -1 in new_shape:
            known_dims = [d for d in new_shape if d != -1]
            known_size = 1
            for d in known_dims:
                known_size *= d
            
            inferred_dim = arr.size // known_size
            new_shape = tuple(inferred_dim if d == -1 else d for d in new_shape)
        
        # Use array's reshape method
        return arr.reshape(new_shape)
    
    def flatten(self, arr: NumericalArray) -> NumericalArray:
        """
        Flatten array to 1D
        
        Args:
            arr: Input array
            
        Returns:
            Flattened 1D array
        """
        flat_data = arr.flatten()
        return NumericalArray(data=flat_data, shape=(len(flat_data),), dtype=arr.dtype)
    
    def ravel(self, arr: NumericalArray) -> NumericalArray:
        """
        Return flattened array (same as flatten)
        
        Args:
            arr: Input array
            
        Returns:
            Flattened array
        """
        return self.flatten(arr)
    
    def expand_dims(self, arr: NumericalArray, axis: int) -> NumericalArray:
        """
        Expand array dimensions
        
        Args:
            arr: Input array
            axis: Position to insert new axis
            
        Returns:
            Array with expanded dimensions
        """
        if arr.ndim == 1:
            if axis == 0:
                # Add dimension at front: (n,) -> (1, n)
                new_data = [arr.data]
                return NumericalArray(data=new_data, shape=(1, arr.shape[0]), dtype=arr.dtype)
            elif axis == 1:
                # Add dimension at end: (n,) -> (n, 1)
                new_data = [[x] for x in arr.data]
                return NumericalArray(data=new_data, shape=(arr.shape[0], 1), dtype=arr.dtype)
        
        raise ValueError("expand_dims only supports 1D to 2D expansion")
    
    def squeeze(self, arr: NumericalArray, axis: Optional[int] = None) -> NumericalArray:
        """
        Remove single-dimensional entries
        
        Args:
            arr: Input array
            axis: Specific axis to squeeze (None for all)
            
        Returns:
            Squeezed array
        """
        if axis is not None:
            # Remove specific axis if dimension is 1
            if arr.shape[axis] != 1:
                raise ValueError(f"Cannot squeeze axis {axis} with size {arr.shape[axis]}")
            
            if arr.ndim == 2:
                if axis == 0 and arr.shape[0] == 1:
                    # (1, n) -> (n,)
                    return NumericalArray(data=arr.data[0], shape=(arr.shape[1],), dtype=arr.dtype)
                elif axis == 1 and arr.shape[1] == 1:
                    # (n, 1) -> (n,)
                    flat = [row[0] for row in arr.data]
                    return NumericalArray(data=flat, shape=(arr.shape[0],), dtype=arr.dtype)
        else:
            # Remove all dimensions of size 1
            if arr.ndim == 2:
                if arr.shape[0] == 1:
                    return NumericalArray(data=arr.data[0], shape=(arr.shape[1],), dtype=arr.dtype)
                elif arr.shape[1] == 1:
                    flat = [row[0] for row in arr.data]
                    return NumericalArray(data=flat, shape=(arr.shape[0],), dtype=arr.dtype)
        
        return arr
    
    def transpose_dims(self, arr: NumericalArray, axes: Optional[Tuple[int, ...]] = None) -> NumericalArray:
        """
        Permute array dimensions
        
        Args:
            arr: Input array
            axes: Permutation of axes (None for reverse)
            
        Returns:
            Transposed array
        """
        if axes is None:
            # Reverse all axes
            return arr.transpose()
        
        # Custom axis permutation (only 2D supported)
        if arr.ndim == 2 and axes == (1, 0):
            return arr.transpose()
        
        return arr
    
    def moveaxis(self, arr: NumericalArray, source: int, destination: int) -> NumericalArray:
        """
        Move axes to new positions
        
        Args:
            arr: Input array
            source: Original axis position
            destination: Destination axis position
            
        Returns:
            Array with moved axis
        """
        if arr.ndim == 2 and source != destination:
            return arr.transpose()
        
        return arr

@dataclass
class MemoryOptimizer:
    """
    Memory optimization and view operations
    
    Provides control over array memory layout and copying
    """
    
    def copy(self, arr: NumericalArray) -> NumericalArray:
        """
        Create deep copy of array
        
        Args:
            arr: Input array
            
        Returns:
            Independent copy
        """
        return arr.copy()
    
    def view(self, arr: NumericalArray) -> NumericalArray:
        """
        Create view of array (shallow copy)
        
        Args:
            arr: Input array
            
        Returns:
            View of array
        """
        # In Python, we create a new array with same data reference
        return NumericalArray(data=arr.data, shape=arr.shape, dtype=arr.dtype)
    
    def ascontiguousarray(self, arr: NumericalArray) -> NumericalArray:
        """
        Return contiguous C-order array
        
        Args:
            arr: Input array
            
        Returns:
            C-contiguous array
        """
        # Already contiguous in our implementation
        return self.copy(arr)
    
    def asfortranarray(self, arr: NumericalArray) -> NumericalArray:
        """
        Return Fortran-order array (column-major)
        
        Args:
            arr: Input array
            
        Returns:
            Fortran-contiguous array
        """
        # Transpose for column-major order
        if arr.ndim == 2:
            return arr.transpose()
        return arr
    
    def shares_memory(self, arr1: NumericalArray, arr2: NumericalArray) -> bool:
        """
        Check if arrays share memory
        
        Args:
            arr1: First array
            arr2: Second array
            
        Returns:
            True if arrays share underlying data
        """
        # Check if same data object
        return arr1.data is arr2.data
    
    def memory_info(self, arr: NumericalArray) -> dict:
        """
        Get array memory information
        
        Args:
            arr: Input array
            
        Returns:
            Dictionary with memory info
        """
        import sys
        
        return {
            'shape': arr.shape,
            'size': arr.size,
            'ndim': arr.ndim,
            'dtype': arr.dtype.value,
            'itemsize': 8,  # Approximate for float64
            'nbytes': arr.size * 8,
            'contiguous': True
        }

# Helper functions

def concatenate(arrays: List[NumericalArray], axis: int = 0) -> NumericalArray:
    """Concatenate arrays along axis"""
    concat = ArrayConcatenator()
    return concat.concatenate(arrays, axis)

def vstack(arrays: List[NumericalArray]) -> NumericalArray:
    """Stack arrays vertically"""
    concat = ArrayConcatenator()
    return concat.vstack(arrays)

def hstack(arrays: List[NumericalArray]) -> NumericalArray:
    """Stack arrays horizontally"""
    concat = ArrayConcatenator()
    return concat.hstack(arrays)

def split(arr: NumericalArray, indices_or_sections: Union[int, List[int]], 
         axis: int = 0) -> List[NumericalArray]:
    """Split array into sub-arrays"""
    splitter = ArraySplitter()
    return splitter.split(arr, indices_or_sections, axis)

def reshape(arr: NumericalArray, new_shape: Tuple[int, ...]) -> NumericalArray:
    """Reshape array"""
    reshaper = ArrayReshaper()
    return reshaper.reshape(arr, new_shape)

def flatten(arr: NumericalArray) -> NumericalArray:
    """Flatten array to 1D"""
    reshaper = ArrayReshaper()
    return reshaper.flatten(arr)

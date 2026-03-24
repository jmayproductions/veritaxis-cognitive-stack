"""
Array Operations Module
======================

NumPy array operations from Veritaxis Chapter 2.
Includes array creation, broadcasting, matrix operations, and transformations.
"""

from typing import Any, Dict, List, Optional, Union, Tuple
import numpy as np
from ..base_module import BaseModule

class ArrayOpsModule(BaseModule):
    """NumPy array operations and mathematical computations"""
    
    def __init__(self):
        super().__init__(
            name="array_operations",
            version="1.0.0",
            category="data_science"
        )
        self.description = "NumPy array operations: creation, broadcasting, matrix ops, transformations"
        self.required_inputs = ["operation"]
        self.dependencies = ["numpy"]
        self.tags = ["numpy", "arrays", "matrix", "broadcasting", "linear-algebra"]
        
        # Supported operations
        self.operations = {
            "create_array": self._operation_create_array,
            "array_info": self._operation_array_info,
            "element_wise": self._operation_element_wise,
            "matrix_multiply": self._operation_matrix_multiply,
            "broadcasting": self._operation_broadcasting,
            "reshape": self._operation_reshape,
            "statistical": self._operation_statistical,
            "random_array": self._operation_random_array,
            "array_comparison": self._operation_array_comparison,
            "advanced_indexing": self._operation_advanced_indexing
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute array operation"""
        try:
            operation = inputs["operation"]
            config = config or {}
            
            if operation not in self.operations:
                raise ValueError(f"Operation '{operation}' not supported. Available: {list(self.operations.keys())}")
            
            # Execute the requested operation
            operation_func = self.operations[operation]
            result = operation_func(inputs, config)
            
            output = {
                "operation": operation,
                "result": result,
                "array_metadata": self._get_array_metadata(result),
                "config_used": config
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "operation": inputs.get("operation", "unknown")}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _operation_create_array(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Create NumPy arrays"""
        creation_type = config.get("type", "from_list")
        
        if creation_type == "from_list":
            data = inputs.get("data", [1, 2, 3])
            array = np.array(data)
            
        elif creation_type == "zeros":
            shape = config.get("shape", (3, 3))
            array = np.zeros(shape)
            
        elif creation_type == "ones":
            shape = config.get("shape", (3, 3))
            array = np.ones(shape)
            
        elif creation_type == "arange":
            start = config.get("start", 0)
            stop = config.get("stop", 10)
            step = config.get("step", 1)
            array = np.arange(start, stop, step)
            
        elif creation_type == "linspace":
            start = config.get("start", 0)
            stop = config.get("stop", 10)
            num = config.get("num", 50)
            array = np.linspace(start, stop, num)
            
        elif creation_type == "eye":
            n = config.get("n", 3)
            array = np.eye(n)
            
        else:
            raise ValueError(f"Unknown creation type: {creation_type}")
        
        return {
            "array": array,
            "creation_type": creation_type,
            "shape": array.shape,
            "ndim": array.ndim,
            "size": array.size,
            "dtype": str(array.dtype)
        }
    
    def _operation_array_info(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Get comprehensive array information"""
        array = inputs.get("array")
        if array is None:
            raise ValueError("Array info operation requires 'array' in inputs")
        
        array = np.array(array)
        
        info = {
            "shape": array.shape,
            "ndim": array.ndim,
            "size": array.size,
            "dtype": str(array.dtype),
            "itemsize": array.itemsize,
            "nbytes": array.nbytes
        }
        
        # Statistical information for numeric arrays
        if array.dtype.kind in ['i', 'f', 'c']:  # integer, float, complex
            info.update({
                "min": float(np.min(array)),
                "max": float(np.max(array)),
                "mean": float(np.mean(array)),
                "std": float(np.std(array)),
                "sum": float(np.sum(array))
            })
        
        # Memory layout
        info["memory_layout"] = {
            "c_contiguous": array.flags.c_contiguous,
            "f_contiguous": array.flags.f_contiguous,
            "owndata": array.flags.owndata
        }
        
        return info
    
    def _operation_element_wise(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Element-wise operations"""
        array = np.array(inputs.get("array", [1, 2, 3]))
        operation = config.get("op", "add")
        operand = config.get("operand", 1)
        
        if operation == "add":
            result = array + operand
        elif operation == "subtract":
            result = array - operand
        elif operation == "multiply":
            result = array * operand
        elif operation == "divide":
            result = array / operand
        elif operation == "power":
            result = array ** operand
        elif operation == "sqrt":
            result = np.sqrt(array)
        elif operation == "square":
            result = np.square(array)
        elif operation == "abs":
            result = np.abs(array)
        elif operation == "sin":
            result = np.sin(array)
        elif operation == "cos":
            result = np.cos(array)
        elif operation == "exp":
            result = np.exp(array)
        elif operation == "log":
            result = np.log(array)
        else:
            raise ValueError(f"Unknown element-wise operation: {operation}")
        
        return {
            "original_array": array,
            "operation": operation,
            "operand": operand,
            "result": result,
            "shape_preserved": array.shape == result.shape
        }
    
    def _operation_matrix_multiply(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Matrix multiplication operations"""
        matrix1 = np.array(inputs.get("matrix1", [[1, 2], [3, 4]]))
        matrix2 = np.array(inputs.get("matrix2", [[5, 6], [7, 8]]))
        
        operation = config.get("op", "dot")
        
        if operation == "dot":
            result = np.dot(matrix1, matrix2)
        elif operation == "matmul":
            result = np.matmul(matrix1, matrix2)
        elif operation == "outer":
            # Flatten for outer product
            result = np.outer(matrix1.flatten(), matrix2.flatten())
        elif operation == "inner":
            result = np.inner(matrix1.flatten(), matrix2.flatten())
        elif operation == "cross" and matrix1.shape[-1] == 3 and matrix2.shape[-1] == 3:
            result = np.cross(matrix1, matrix2)
        else:
            raise ValueError(f"Unknown or incompatible matrix operation: {operation}")
        
        return {
            "matrix1": matrix1,
            "matrix2": matrix2,
            "operation": operation,
            "result": result,
            "input_shapes": (matrix1.shape, matrix2.shape),
            "result_shape": result.shape
        }
    
    def _operation_broadcasting(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Broadcasting operations"""
        array1 = np.array(inputs.get("array1", [1, 2, 3]))
        array2 = np.array(inputs.get("array2", [[1], [2], [3]]))
        operation = config.get("op", "add")
        
        # Check if broadcasting is possible
        try:
            broadcast_shape = np.broadcast_shapes(array1.shape, array2.shape)
        except ValueError as e:
            return {
                "error": f"Broadcasting not possible: {str(e)}",
                "array1_shape": array1.shape,
                "array2_shape": array2.shape
            }
        
        # Perform operation
        if operation == "add":
            result = array1 + array2
        elif operation == "multiply":
            result = array1 * array2
        elif operation == "subtract":
            result = array1 - array2
        elif operation == "divide":
            result = array1 / array2
        else:
            raise ValueError(f"Unknown broadcasting operation: {operation}")
        
        return {
            "array1": array1,
            "array2": array2,
            "operation": operation,
            "result": result,
            "broadcast_shape": broadcast_shape,
            "input_shapes": (array1.shape, array2.shape),
            "result_shape": result.shape
        }
    
    def _operation_reshape(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Array reshaping operations"""
        array = np.array(inputs.get("array", np.arange(12)))
        new_shape = config.get("shape")
        
        if new_shape is None:
            # Auto-reshape to 2D if not specified
            if len(array.shape) == 1:
                # Try to make a square-ish matrix
                size = array.size
                sqrt_size = int(np.sqrt(size))
                if sqrt_size * sqrt_size == size:
                    new_shape = (sqrt_size, sqrt_size)
                else:
                    new_shape = (size // 2, 2) if size % 2 == 0 else (size, 1)
            else:
                new_shape = (-1,)  # Flatten
        
        try:
            reshaped = array.reshape(new_shape)
        except ValueError as e:
            return {
                "error": f"Cannot reshape {array.shape} to {new_shape}: {str(e)}",
                "original_shape": array.shape,
                "target_shape": new_shape,
                "original_size": array.size
            }
        
        return {
            "original_array": array,
            "reshaped_array": reshaped,
            "original_shape": array.shape,
            "new_shape": reshaped.shape,
            "size_preserved": array.size == reshaped.size
        }
    
    def _operation_statistical(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Statistical operations on arrays"""
        array = np.array(inputs.get("array", np.random.randn(100)))
        axis = config.get("axis", None)
        
        stats = {
            "mean": float(np.mean(array, axis=axis)) if axis is None else np.mean(array, axis=axis).tolist(),
            "median": float(np.median(array, axis=axis)) if axis is None else np.median(array, axis=axis).tolist(),
            "std": float(np.std(array, axis=axis)) if axis is None else np.std(array, axis=axis).tolist(),
            "var": float(np.var(array, axis=axis)) if axis is None else np.var(array, axis=axis).tolist(),
            "min": float(np.min(array, axis=axis)) if axis is None else np.min(array, axis=axis).tolist(),
            "max": float(np.max(array, axis=axis)) if axis is None else np.max(array, axis=axis).tolist(),
            "sum": float(np.sum(array, axis=axis)) if axis is None else np.sum(array, axis=axis).tolist(),
            "argmin": int(np.argmin(array, axis=axis)) if axis is None else np.argmin(array, axis=axis).tolist(),
            "argmax": int(np.argmax(array, axis=axis)) if axis is None else np.argmax(array, axis=axis).tolist()
        }
        
        # Percentiles
        percentiles = config.get("percentiles", [25, 50, 75, 90, 95, 99])
        stats["percentiles"] = {
            f"p{p}": float(np.percentile(array, p, axis=axis)) if axis is None 
                    else np.percentile(array, p, axis=axis).tolist()
            for p in percentiles
        }
        
        return {
            "array_shape": array.shape,
            "statistics": stats,
            "axis": axis
        }
    
    def _operation_random_array(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Generate random arrays"""
        distribution = config.get("distribution", "normal")
        shape = config.get("shape", (10,))
        seed = config.get("seed")
        
        if seed is not None:
            np.random.seed(seed)
        
        if distribution == "normal":
            loc = config.get("loc", 0.0)
            scale = config.get("scale", 1.0)
            array = np.random.normal(loc, scale, shape)
            
        elif distribution == "uniform":
            low = config.get("low", 0.0)
            high = config.get("high", 1.0)
            array = np.random.uniform(low, high, shape)
            
        elif distribution == "integers":
            low = config.get("low", 0)
            high = config.get("high", 10)
            array = np.random.randint(low, high, shape)
            
        elif distribution == "exponential":
            scale = config.get("scale", 1.0)
            array = np.random.exponential(scale, shape)
            
        elif distribution == "binomial":
            n = config.get("n", 10)
            p = config.get("p", 0.5)
            array = np.random.binomial(n, p, shape)
            
        else:
            raise ValueError(f"Unknown distribution: {distribution}")
        
        return {
            "array": array,
            "distribution": distribution,
            "shape": shape,
            "parameters": {k: v for k, v in config.items() if k not in ["distribution", "shape", "seed"]},
            "statistics": {
                "mean": float(np.mean(array)),
                "std": float(np.std(array)),
                "min": float(np.min(array)),
                "max": float(np.max(array))
            }
        }
    
    def _operation_array_comparison(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Array comparison operations"""
        array1 = np.array(inputs.get("array1", [1, 2, 3]))
        array2 = inputs.get("array2")
        
        if array2 is not None:
            array2 = np.array(array2)
            
            return {
                "arrays_equal": bool(np.array_equal(array1, array2)),
                "allclose": bool(np.allclose(array1, array2)),
                "element_wise_equal": (array1 == array2).tolist(),
                "element_wise_greater": (array1 > array2).tolist(),
                "element_wise_less": (array1 < array2).tolist(),
                "shapes_equal": array1.shape == array2.shape
            }
        else:
            # Single array comparisons
            threshold = config.get("threshold", 0)
            
            return {
                "greater_than_threshold": (array1 > threshold).tolist(),
                "less_than_threshold": (array1 < threshold).tolist(),
                "equal_to_threshold": (array1 == threshold).tolist(),
                "count_greater": int(np.sum(array1 > threshold)),
                "count_less": int(np.sum(array1 < threshold)),
                "count_equal": int(np.sum(array1 == threshold))
            }
    
    def _operation_advanced_indexing(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Advanced indexing operations"""
        array = np.array(inputs.get("array", np.arange(20).reshape(4, 5)))
        indexing_type = config.get("type", "boolean")
        
        if indexing_type == "boolean":
            condition = config.get("condition", "greater_than")
            threshold = config.get("threshold", 10)
            
            if condition == "greater_than":
                mask = array > threshold
            elif condition == "less_than":
                mask = array < threshold
            elif condition == "equal":
                mask = array == threshold
            else:
                mask = array > threshold
                
            result = array[mask]
            
            return {
                "original_array": array,
                "mask": mask.tolist(),
                "filtered_result": result.tolist(),
                "condition": f"{condition} {threshold}",
                "elements_selected": len(result)
            }
            
        elif indexing_type == "fancy":
            indices = config.get("indices", [0, 2, -1])
            if array.ndim == 1:
                result = array[indices]
            else:
                # For 2D arrays, index rows
                result = array[indices]
                
            return {
                "original_array": array,
                "indices": indices,
                "result": result.tolist(),
                "result_shape": result.shape
            }
        
        else:
            raise ValueError(f"Unknown indexing type: {indexing_type}")
    
    def _get_array_metadata(self, result: Any) -> Dict[str, Any]:
        """Generate metadata about array results"""
        if isinstance(result, dict) and "array" in result:
            array = result["array"]
        elif isinstance(result, dict) and "result" in result:
            array = result["result"]
        elif isinstance(result, np.ndarray):
            array = result
        else:
            return {"type": "non_array"}
        
        if isinstance(array, np.ndarray):
            return {
                "shape": array.shape,
                "dtype": str(array.dtype),
                "size": int(array.size),
                "ndim": int(array.ndim),
                "memory_usage_bytes": int(array.nbytes)
            }
        else:
            return {"type": type(array).__name__}
    
    def list_operations(self) -> List[str]:
        """List all available operations"""
        return list(self.operations.keys())
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "operation": {"type": "string"},
                "result": {"type": "any"},
                "array_metadata": {"type": "object"},
                "config_used": {"type": "object"}
            },
            "required": ["operation", "result", "array_metadata"]
        }
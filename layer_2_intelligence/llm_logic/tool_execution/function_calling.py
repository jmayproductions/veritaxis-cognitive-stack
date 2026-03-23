"""
Function Calling

Structured function calling with schema validation.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ParameterType(Enum):
    """Parameter types"""
    STRING = "string"
    NUMBER = "number"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"


@dataclass
class ParameterSchema:
    """Schema for function parameter"""
    name: str
    param_type: ParameterType
    description: str
    required: bool = False
    default: Any = None
    enum: Optional[List[Any]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None


@dataclass
class FunctionSchema:
    """Schema for function definition"""
    name: str
    description: str
    parameters: List[ParameterSchema] = field(default_factory=list)
    return_type: str = "string"
    
    def to_openai_format(self) -> Dict[str, Any]:
        """Convert to OpenAI function calling format"""
        properties = {}
        required = []
        
        for param in self.parameters:
            properties[param.name] = {
                'type': param.param_type.value,
                'description': param.description
            }
            
            if param.enum:
                properties[param.name]['enum'] = param.enum
            
            if param.required:
                required.append(param.name)
        
        return {
            'name': self.name,
            'description': self.description,
            'parameters': {
                'type': 'object',
                'properties': properties,
                'required': required
            }
        }


@dataclass
class FunctionResult:
    """Result from function execution"""
    function_name: str
    success: bool
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class FunctionCaller:
    """
    Structured function caller with schema validation.
    
    Features:
    - Schema-based function definitions
    - Parameter type validation
    - OpenAI function calling format
    - Error handling and logging
    """
    
    def __init__(self):
        self.functions: Dict[str, Callable] = {}
        self.schemas: Dict[str, FunctionSchema] = {}
        self.call_history: List[FunctionResult] = []
    
    def register_function(
        self,
        name: str,
        function: Callable,
        schema: FunctionSchema
    ) -> None:
        """Register a function with schema"""
        self.functions[name] = function
        self.schemas[name] = schema
    
    def call_function(
        self,
        name: str,
        arguments: Dict[str, Any]
    ) -> FunctionResult:
        """Call function with arguments"""
        import time
        start_time = time.time()
        
        if name not in self.functions:
            return FunctionResult(
                function_name=name,
                success=False,
                error=f"Function {name} not found"
            )
        
        # Validate arguments
        if name in self.schemas:
            validation_error = self._validate_arguments(
                self.schemas[name],
                arguments
            )
            if validation_error:
                return FunctionResult(
                    function_name=name,
                    success=False,
                    error=validation_error
                )
        
        # Execute function
        try:
            result = self.functions[name](**arguments)
            execution_time = time.time() - start_time
            
            function_result = FunctionResult(
                function_name=name,
                success=True,
                result=result,
                execution_time=execution_time
            )
            
            self.call_history.append(function_result)
            return function_result
        
        except Exception as e:
            execution_time = time.time() - start_time
            
            function_result = FunctionResult(
                function_name=name,
                success=False,
                error=str(e),
                execution_time=execution_time
            )
            
            self.call_history.append(function_result)
            return function_result
    
    def _validate_arguments(
        self,
        schema: FunctionSchema,
        arguments: Dict[str, Any]
    ) -> Optional[str]:
        """Validate arguments against schema"""
        # Check required parameters
        for param in schema.parameters:
            if param.required and param.name not in arguments:
                return f"Missing required parameter: {param.name}"
        
        # Validate each argument
        for arg_name, arg_value in arguments.items():
            # Find parameter schema
            param_schema = None
            for param in schema.parameters:
                if param.name == arg_name:
                    param_schema = param
                    break
            
            if not param_schema:
                continue
            
            # Type validation
            if param_schema.param_type == ParameterType.STRING:
                if not isinstance(arg_value, str):
                    return f"Parameter {arg_name} must be string"
            
            elif param_schema.param_type == ParameterType.NUMBER:
                if not isinstance(arg_value, (int, float)):
                    return f"Parameter {arg_name} must be number"
            
            elif param_schema.param_type == ParameterType.INTEGER:
                if not isinstance(arg_value, int):
                    return f"Parameter {arg_name} must be integer"
            
            elif param_schema.param_type == ParameterType.BOOLEAN:
                if not isinstance(arg_value, bool):
                    return f"Parameter {arg_name} must be boolean"
            
            elif param_schema.param_type == ParameterType.ARRAY:
                if not isinstance(arg_value, list):
                    return f"Parameter {arg_name} must be array"
            
            elif param_schema.param_type == ParameterType.OBJECT:
                if not isinstance(arg_value, dict):
                    return f"Parameter {arg_name} must be object"
            
            # Enum validation
            if param_schema.enum and arg_value not in param_schema.enum:
                return f"Parameter {arg_name} must be one of {param_schema.enum}"
            
            # Range validation
            if isinstance(arg_value, (int, float)):
                if param_schema.min_value is not None and arg_value < param_schema.min_value:
                    return f"Parameter {arg_name} must be >= {param_schema.min_value}"
                if param_schema.max_value is not None and arg_value > param_schema.max_value:
                    return f"Parameter {arg_name} must be <= {param_schema.max_value}"
        
        return None
    
    def get_function_schemas(self, format: str = "standard") -> List[Dict[str, Any]]:
        """Get all function schemas in specified format"""
        if format == "openai":
            return [schema.to_openai_format() for schema in self.schemas.values()]
        else:
            return [
                {
                    'name': schema.name,
                    'description': schema.description,
                    'parameters': [
                        {
                            'name': param.name,
                            'type': param.param_type.value,
                            'description': param.description,
                            'required': param.required
                        }
                        for param in schema.parameters
                    ]
                }
                for schema in self.schemas.values()
            ]

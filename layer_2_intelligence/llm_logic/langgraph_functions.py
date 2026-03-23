"""
🔧 LangGraph Function Calling Framework
Production-grade function execution system with schema validation, error handling, and parallel execution

Based on: Oshin M. Learning LangChain 2025 (Function calling and tool execution patterns)
Function #5 from LangChain/LangGraph 2025
"""

import asyncio
import logging
import json
import inspect
import time
from typing import Dict, List, Any, Optional, Callable, Union, get_type_hints
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from abc import ABC, abstractmethod
import traceback

logger = logging.getLogger(__name__)


class FunctionCategory(Enum):
    """Categories of functions"""
    SEARCH = "search"
    COMPUTATION = "computation"
    DATA_ACCESS = "data_access"
    COMMUNICATION = "communication"
    FILE_OPERATION = "file_operation"
    API_CALL = "api_call"
    ANALYSIS = "analysis"
    GENERATION = "generation"
    UTILITY = "utility"


class CallStatus(Enum):
    """Status of function execution"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class ParamType(Enum):
    """Parameter types for schema validation"""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"
    ANY = "any"


@dataclass
class ParamSchema:
    """Schema for a function parameter"""
    name: str
    param_type: ParamType
    description: str
    required: bool = True
    default: Any = None
    enum: Optional[List[Any]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    pattern: Optional[str] = None
    
    def validate(self, value: Any) -> tuple[bool, Optional[str]]:
        """
        Validate a parameter value
        
        Returns:
            (is_valid, error_message)
        """
        # Check required
        if value is None:
            if self.required:
                return False, f"Parameter '{self.name}' is required"
            return True, None
        
        # Type validation
        if self.param_type == ParamType.STRING:
            if not isinstance(value, str):
                return False, f"Parameter '{self.name}' must be a string"
        elif self.param_type == ParamType.INTEGER:
            if not isinstance(value, int):
                return False, f"Parameter '{self.name}' must be an integer"
        elif self.param_type == ParamType.FLOAT:
            if not isinstance(value, (int, float)):
                return False, f"Parameter '{self.name}' must be a number"
        elif self.param_type == ParamType.BOOLEAN:
            if not isinstance(value, bool):
                return False, f"Parameter '{self.name}' must be a boolean"
        elif self.param_type == ParamType.ARRAY:
            if not isinstance(value, list):
                return False, f"Parameter '{self.name}' must be an array"
        elif self.param_type == ParamType.OBJECT:
            if not isinstance(value, dict):
                return False, f"Parameter '{self.name}' must be an object"
        
        # Enum validation
        if self.enum and value not in self.enum:
            return False, f"Parameter '{self.name}' must be one of {self.enum}"
        
        # Range validation
        if self.min_value is not None and isinstance(value, (int, float)):
            if value < self.min_value:
                return False, f"Parameter '{self.name}' must be >= {self.min_value}"
        
        if self.max_value is not None and isinstance(value, (int, float)):
            if value > self.max_value:
                return False, f"Parameter '{self.name}' must be <= {self.max_value}"
        
        return True, None


@dataclass
class FunctionSchema:
    """Schema defining a function's interface"""
    name: str
    description: str
    category: FunctionCategory
    parameters: List[ParamSchema] = field(default_factory=list)
    returns: Optional[str] = None
    examples: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_openai_function(self) -> Dict[str, Any]:
        """Convert to OpenAI function calling format"""
        properties = {}
        required = []
        
        for param in self.parameters:
            properties[param.name] = {
                "type": param.param_type.value,
                "description": param.description
            }
            
            if param.enum:
                properties[param.name]["enum"] = param.enum
            
            if param.required:
                required.append(param.name)
        
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }
    
    def validate_arguments(self, arguments: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """
        Validate function arguments against schema
        
        Returns:
            (is_valid, error_message)
        """
        for param in self.parameters:
            value = arguments.get(param.name)
            is_valid, error = param.validate(value)
            if not is_valid:
                return False, error
        
        return True, None


@dataclass
class CallResult:
    """Result of function execution"""
    function_name: str
    status: CallStatus
    result: Any = None
    error: Optional[str] = None
    execution_time_seconds: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "function_name": self.function_name,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
            "execution_time_seconds": self.execution_time_seconds,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }


class LangGraphFunction(ABC):
    """Abstract base class for LangGraph functions"""
    
    def __init__(self, schema: FunctionSchema):
        self.schema = schema
        self.call_count = 0
        self.total_execution_time = 0.0
        self.success_count = 0
        self.failure_count = 0
    
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """Execute the function"""
        pass
    
    async def __call__(self, **kwargs) -> CallResult:
        """
        Execute function with validation and error handling
        
        Returns:
            CallResult containing execution outcome
        """
        start_time = time.time()
        self.call_count += 1
        
        # Validate arguments
        is_valid, error = self.schema.validate_arguments(kwargs)
        if not is_valid:
            logger.error(f"Function {self.schema.name} validation failed: {error}")
            return CallResult(
                function_name=self.schema.name,
                status=CallStatus.FAILED,
                error=error,
                execution_time_seconds=time.time() - start_time
            )
        
        # Execute
        try:
            result = await self.execute(**kwargs)
            execution_time = time.time() - start_time
            
            self.success_count += 1
            self.total_execution_time += execution_time
            
            return CallResult(
                function_name=self.schema.name,
                status=CallStatus.SUCCESS,
                result=result,
                execution_time_seconds=execution_time
            )
        
        except Exception as e:
            execution_time = time.time() - start_time
            self.failure_count += 1
            self.total_execution_time += execution_time
            
            error_msg = f"{type(e).__name__}: {str(e)}"
            logger.error(f"Function {self.schema.name} failed: {error_msg}")
            logger.debug(traceback.format_exc())
            
            return CallResult(
                function_name=self.schema.name,
                status=CallStatus.FAILED,
                error=error_msg,
                execution_time_seconds=execution_time
            )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get function execution statistics"""
        return {
            "function_name": self.schema.name,
            "call_count": self.call_count,
            "success_count": self.success_count,
            "failure_count": self.failure_count,
            "success_rate": self.success_count / self.call_count if self.call_count > 0 else 0,
            "total_execution_time": self.total_execution_time,
            "average_execution_time": self.total_execution_time / self.call_count if self.call_count > 0 else 0
        }


class CallableFunction(LangGraphFunction):
    """Function wrapper for Python callables"""
    
    def __init__(self, func: Callable, schema: Optional[FunctionSchema] = None):
        self.func = func
        
        # Auto-generate schema if not provided
        if schema is None:
            schema = self._generate_schema_from_function(func)
        
        super().__init__(schema)
    
    def _generate_schema_from_function(self, func: Callable) -> FunctionSchema:
        """Auto-generate schema from function signature"""
        sig = inspect.signature(func)
        doc = inspect.getdoc(func) or f"Execute {func.__name__}"
        
        parameters = []
        for param_name, param in sig.parameters.items():
            # Skip self/cls
            if param_name in ['self', 'cls']:
                continue
            
            # Infer type
            param_type = ParamType.ANY
            if param.annotation != inspect.Parameter.empty:
                if param.annotation == str:
                    param_type = ParamType.STRING
                elif param.annotation == int:
                    param_type = ParamType.INTEGER
                elif param.annotation == float:
                    param_type = ParamType.FLOAT
                elif param.annotation == bool:
                    param_type = ParamType.BOOLEAN
                elif param.annotation == list:
                    param_type = ParamType.ARRAY
                elif param.annotation == dict:
                    param_type = ParamType.OBJECT
            
            # Check if required
            required = param.default == inspect.Parameter.empty
            default = None if required else param.default
            
            parameters.append(ParamSchema(
                name=param_name,
                param_type=param_type,
                description=f"Parameter {param_name}",
                required=required,
                default=default
            ))
        
        return FunctionSchema(
            name=func.__name__,
            description=doc,
            category=FunctionCategory.UTILITY,
            parameters=parameters
        )
    
    async def execute(self, **kwargs) -> Any:
        """Execute the wrapped function"""
        if asyncio.iscoroutinefunction(self.func):
            return await self.func(**kwargs)
        else:
            # Run sync function in executor
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, lambda: self.func(**kwargs))


class FunctionRegistry:
    """
    Central registry for functions
    
    Features:
    - Function registration and lookup
    - Category-based filtering
    - Function discovery
    """
    
    def __init__(self):
        self.functions: Dict[str, LangGraphFunction] = {}
        self.categories: Dict[FunctionCategory, List[str]] = {cat: [] for cat in FunctionCategory}
    
    def register(self, function: LangGraphFunction) -> None:
        """Register a function"""
        self.functions[function.schema.name] = function
        self.categories[function.schema.category].append(function.schema.name)
        logger.info(f"Registered function: {function.schema.name} ({function.schema.category.value})")
    
    def register_callable(
        self,
        func: Callable,
        name: Optional[str] = None,
        description: Optional[str] = None,
        category: FunctionCategory = FunctionCategory.UTILITY
    ) -> LangGraphFunction:
        """
        Register a Python callable as a function
        
        Returns:
            Created LangGraphFunction instance
        """
        # Create schema
        schema = FunctionSchema(
            name=name or func.__name__,
            description=description or inspect.getdoc(func) or f"Execute {func.__name__}",
            category=category
        )
        
        # Create function
        function = CallableFunction(func, schema)
        self.register(function)
        
        return function
    
    def get(self, name: str) -> Optional[LangGraphFunction]:
        """Get function by name"""
        return self.functions.get(name)
    
    def list_functions(
        self,
        category: Optional[FunctionCategory] = None
    ) -> List[FunctionSchema]:
        """List available functions"""
        if category:
            func_names = self.categories[category]
            return [self.functions[name].schema for name in func_names]
        else:
            return [func.schema for func in self.functions.values()]
    
    def get_openai_functions(
        self,
        category: Optional[FunctionCategory] = None
    ) -> List[Dict[str, Any]]:
        """Get functions in OpenAI function calling format"""
        schemas = self.list_functions(category)
        return [schema.to_openai_function() for schema in schemas]


class FunctionExecutor:
    """
    High-level function execution engine
    
    Features:
    - Sequential and parallel execution
    - Timeout handling
    - Retry logic
    - Execution tracking
    """
    
    def __init__(
        self,
        registry: FunctionRegistry,
        default_timeout_seconds: float = 30.0,
        max_retries: int = 0
    ):
        self.registry = registry
        self.default_timeout_seconds = default_timeout_seconds
        self.max_retries = max_retries
        
        # Execution history
        self.execution_history: List[CallResult] = []
    
    async def execute(
        self,
        function_name: str,
        arguments: Dict[str, Any],
        timeout_seconds: Optional[float] = None
    ) -> CallResult:
        """
        Execute a single function
        
        Args:
            function_name: Name of the function to execute
            arguments: Function arguments
            timeout_seconds: Execution timeout (uses default if None)
            
        Returns:
            CallResult
        """
        function = self.registry.get(function_name)
        
        if not function:
            return CallResult(
                function_name=function_name,
                status=CallStatus.FAILED,
                error=f"Function '{function_name}' not found"
            )
        
        timeout = timeout_seconds or self.default_timeout_seconds
        
        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                function(**arguments),
                timeout=timeout
            )
            
            # Track execution
            self.execution_history.append(result)
            
            return result
        
        except asyncio.TimeoutError:
            result = CallResult(
                function_name=function_name,
                status=CallStatus.TIMEOUT,
                error=f"Execution timed out after {timeout} seconds"
            )
            self.execution_history.append(result)
            return result
        
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            result = CallResult(
                function_name=function_name,
                status=CallStatus.FAILED,
                error=error_msg
            )
            self.execution_history.append(result)
            return result
    
    async def execute_batch(
        self,
        calls: List[tuple[str, Dict[str, Any]]],
        parallel: bool = False,
        fail_fast: bool = False
    ) -> List[CallResult]:
        """
        Execute multiple function calls
        
        Args:
            calls: List of (function_name, arguments) tuples
            parallel: Execute in parallel if True, sequential if False
            fail_fast: Stop on first failure if True
            
        Returns:
            List of CallResults
        """
        if parallel:
            # Parallel execution
            tasks = [
                self.execute(function_name, args)
                for function_name, args in calls
            ]
            results = await asyncio.gather(*tasks, return_exceptions=False)
            return results
        else:
            # Sequential execution
            results = []
            for function_name, args in calls:
                result = await self.execute(function_name, args)
                results.append(result)
                
                if fail_fast and result.status != CallStatus.SUCCESS:
                    logger.warning(f"Stopping batch execution due to failure: {function_name}")
                    break
            
            return results
    
    async def execute_with_retry(
        self,
        function_name: str,
        arguments: Dict[str, Any],
        max_retries: Optional[int] = None
    ) -> CallResult:
        """Execute function with retry logic"""
        retries = max_retries if max_retries is not None else self.max_retries
        
        for attempt in range(retries + 1):
            result = await self.execute(function_name, arguments)
            
            if result.status == CallStatus.SUCCESS:
                return result
            
            if attempt < retries:
                wait_time = 2 ** attempt  # Exponential backoff
                logger.info(f"Retrying {function_name} (attempt {attempt + 1}/{retries}) "
                          f"after {wait_time}s")
                await asyncio.sleep(wait_time)
        
        return result
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all executions"""
        total = len(self.execution_history)
        
        if total == 0:
            return {"total_executions": 0}
        
        successful = sum(1 for r in self.execution_history if r.status == CallStatus.SUCCESS)
        failed = sum(1 for r in self.execution_history if r.status == CallStatus.FAILED)
        timeouts = sum(1 for r in self.execution_history if r.status == CallStatus.TIMEOUT)
        
        total_time = sum(r.execution_time_seconds for r in self.execution_history)
        
        return {
            "total_executions": total,
            "successful": successful,
            "failed": failed,
            "timeouts": timeouts,
            "success_rate": successful / total,
            "total_execution_time": total_time,
            "average_execution_time": total_time / total
        }


# Helper functions

def function_decorator(
    name: Optional[str] = None,
    description: Optional[str] = None,
    category: FunctionCategory = FunctionCategory.UTILITY
):
    """
    Decorator to convert a callable into a LangGraph function
    
    Usage:
        @function_decorator(name="search", category=FunctionCategory.SEARCH)
        def search_documents(query: str, limit: int = 10):
            ...
    """
    def decorator(func: Callable) -> CallableFunction:
        schema = FunctionSchema(
            name=name or func.__name__,
            description=description or inspect.getdoc(func) or f"Execute {func.__name__}",
            category=category
        )
        return CallableFunction(func, schema)
    
    return decorator


if __name__ == "__main__":
    # Example usage
    async def main():
        print("=" * 80)
        print("LANGGRAPH FUNCTION CALLING FRAMEWORK - EXAMPLES")
        print("=" * 80)
        
        # Create registry
        registry = FunctionRegistry()
        
        # Example 1: Define simple functions
        print("\n1. Registering functions...")
        
        def calculate_sum(a: int, b: int) -> int:
            """Add two numbers together"""
            return a + b
        
        def search_files(query: str, max_results: int = 10) -> List[str]:
            """Search for files matching a query"""
            # Simulated search
            return [f"file_{i}.txt" for i in range(min(max_results, 5))]
        
        # Register functions
        registry.register_callable(
            calculate_sum,
            category=FunctionCategory.COMPUTATION
        )
        
        registry.register_callable(
            search_files,
            category=FunctionCategory.SEARCH
        )
        
        print(f"   ✅ Registered {len(registry.functions)} functions")
        
        # Example 2: Execute functions
        print("\n2. Executing functions...")
        executor = FunctionExecutor(registry)
        
        result1 = await executor.execute("calculate_sum", {"a": 5, "b": 3})
        print(f"   Sum: {result1.result} (status: {result1.status.value})")
        
        result2 = await executor.execute("search_files", {"query": "report", "max_results": 3})
        print(f"   Found files: {result2.result} (time: {result2.execution_time_seconds:.4f}s)")
        
        # Example 3: Batch execution
        print("\n3. Batch execution...")
        
        calls = [
            ("calculate_sum", {"a": 10, "b": 20}),
            ("calculate_sum", {"a": 5, "b": 15}),
            ("search_files", {"query": "evidence"}),
        ]
        
        results = await executor.execute_batch(calls, parallel=True)
        print(f"   ✅ Executed {len(results)} functions in parallel")
        for r in results:
            print(f"      - {r.function_name}: {r.result}")
        
        # Example 4: OpenAI function format
        print("\n4. OpenAI function format:")
        functions = registry.get_openai_functions()
        print(f"   Available functions: {len(functions)}")
        for func in functions:
            print(f"   - {func['name']}: {func['description']}")
        
        # Example 5: Statistics
        print("\n5. Execution Statistics:")
        summary = executor.get_execution_summary()
        for key, value in summary.items():
            print(f"   {key}: {value}")
        
        print("\n✅ Function calling examples completed!")
    
    asyncio.run(main())

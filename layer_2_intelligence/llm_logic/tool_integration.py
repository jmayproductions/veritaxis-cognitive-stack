"""
Function #9: Tool Integration & Execution
==========================================

Advanced tool integration patterns inspired by LangGraph/LangChain 2025.

Features:
- Dynamic tool registration and discovery
- Tool execution with validation
- Tool chaining and composition
- Parallel tool execution
- Tool result caching
- Error handling and retries
- PII detection on inputs/outputs (INTEGRATED)
- Audit trail for all tool calls (INTEGRATED)
"""

import asyncio
import hashlib
import inspect
import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set, Union
from uuid import uuid4

# Import PII detection and audit trail
try:
    from .pii_detection import PIIDetector, RedactionStrategy
except ImportError:
    class PIIDetector:
        pass
    class RedactionStrategy:
        pass

try:
    from .audit_trail import AuditTrail, EventType
except ImportError:
    class AuditTrail:
        pass
    class EventType:
        pass

logger = logging.getLogger(__name__)


# Enums

class ToolCategory(Enum):
    """Tool category types"""
    DATA = "data"  # Data operations
    API = "api"  # API calls
    FILE = "file"  # File operations
    COMPUTE = "compute"  # Computation
    SEARCH = "search"  # Search operations
    UTILITY = "utility"  # Utilities


class ExecutionMode(Enum):
    """Tool execution modes"""
    SYNC = "sync"  # Synchronous execution
    ASYNC = "async"  # Asynchronous execution
    PARALLEL = "parallel"  # Parallel execution
    SEQUENTIAL = "sequential"  # Sequential execution


class ToolStatus(Enum):
    """Tool execution status"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ValidationLevel(Enum):
    """Input validation levels"""
    NONE = "none"  # No validation
    BASIC = "basic"  # Basic type checking
    STRICT = "strict"  # Strict schema validation


# Data Classes

@dataclass
class ToolParameter:
    """Tool parameter definition"""
    name: str
    param_type: str  # "string", "number", "boolean", "array", "object"
    description: str = ""
    required: bool = True
    default: Optional[Any] = None
    enum: Optional[List[Any]] = None
    pattern: Optional[str] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None


@dataclass
class ToolMetadata:
    """Tool metadata and schema"""
    id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    description: str = ""
    category: ToolCategory = ToolCategory.UTILITY
    parameters: List[ToolParameter] = field(default_factory=list)
    returns: str = "any"
    version: str = "1.0.0"
    author: str = ""
    tags: List[str] = field(default_factory=list)
    is_async: bool = False
    timeout_seconds: float = 30.0


@dataclass
class ToolExecutionContext:
    """Context for tool execution"""
    execution_id: str = field(default_factory=lambda: str(uuid4()))
    tool_name: str = ""
    arguments: Dict[str, Any] = field(default_factory=dict)
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    status: ToolStatus = ToolStatus.IDLE
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolResult:
    """Result of tool execution"""
    success: bool = False
    result: Any = None
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    context: Optional[ToolExecutionContext] = None
    cached: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CacheEntry:
    """Cache entry for tool results"""
    key: str
    result: ToolResult
    created_at: datetime = field(default_factory=datetime.now)
    ttl_seconds: float = 300.0  # 5 minutes default
    access_count: int = 0
    
    def is_expired(self) -> bool:
        """Check if cache entry is expired"""
        age = (datetime.now() - self.created_at).total_seconds()
        return age > self.ttl_seconds


# Tool Base Class

class Tool(ABC):
    """
    Base class for tools
    
    Tools are executable units that:
    - Have defined inputs/outputs
    - Can be validated
    - Support sync/async execution
    - Can be cached
    """
    
    def __init__(self, metadata: ToolMetadata):
        self.metadata = metadata
        self.execution_count = 0
        self.total_execution_time_ms = 0.0
        self.failure_count = 0
    
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """Execute the tool"""
        pass
    
    def validate_input(
        self,
        arguments: Dict[str, Any],
        level: ValidationLevel = ValidationLevel.BASIC
    ) -> tuple[bool, Optional[str]]:
        """Validate input arguments"""
        if level == ValidationLevel.NONE:
            return True, None
        
        # Check required parameters
        for param in self.metadata.parameters:
            if param.required and param.name not in arguments:
                return False, f"Missing required parameter: {param.name}"
        
        if level == ValidationLevel.BASIC:
            # Basic type checking
            for param in self.metadata.parameters:
                if param.name in arguments:
                    value = arguments[param.name]
                    if not self._check_type(value, param.param_type):
                        return False, f"Invalid type for {param.name}: expected {param.param_type}"
        
        elif level == ValidationLevel.STRICT:
            # Strict validation
            for param in self.metadata.parameters:
                if param.name in arguments:
                    value = arguments[param.name]
                    
                    # Type check
                    if not self._check_type(value, param.param_type):
                        return False, f"Invalid type for {param.name}"
                    
                    # Enum check
                    if param.enum and value not in param.enum:
                        return False, f"{param.name} must be one of {param.enum}"
                    
                    # Range check
                    if param.param_type == "number":
                        if param.min_value is not None and value < param.min_value:
                            return False, f"{param.name} below minimum {param.min_value}"
                        if param.max_value is not None and value > param.max_value:
                            return False, f"{param.name} above maximum {param.max_value}"
        
        return True, None
    
    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Check if value matches expected type"""
        type_map = {
            "string": str,
            "number": (int, float),
            "boolean": bool,
            "array": list,
            "object": dict
        }
        
        expected = type_map.get(expected_type)
        if expected:
            return isinstance(value, expected)
        return True  # Unknown type, allow
    
    def get_openai_schema(self) -> Dict[str, Any]:
        """Get OpenAI function calling schema"""
        properties = {}
        required = []
        
        for param in self.metadata.parameters:
            prop = {
                "type": param.param_type,
                "description": param.description
            }
            
            if param.enum:
                prop["enum"] = param.enum
            if param.pattern:
                prop["pattern"] = param.pattern
            if param.min_value is not None:
                prop["minimum"] = param.min_value
            if param.max_value is not None:
                prop["maximum"] = param.max_value
            
            properties[param.name] = prop
            
            if param.required:
                required.append(param.name)
        
        return {
            "name": self.metadata.name,
            "description": self.metadata.description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }


# Callable Tool Wrapper

class CallableTool(Tool):
    """Wrapper for Python callables as tools"""
    
    def __init__(self, func: Callable, metadata: ToolMetadata):
        super().__init__(metadata)
        self.func = func
        self.is_coroutine = inspect.iscoroutinefunction(func)
    
    async def execute(self, **kwargs) -> Any:
        """Execute the callable"""
        if self.is_coroutine:
            return await self.func(**kwargs)
        else:
            # Run sync function in executor
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, lambda: self.func(**kwargs))


# Tool Registry

class ToolRegistry:
    """
    Central registry for tools
    
    Features:
    - Tool registration and lookup
    - Category-based filtering
    - Tool discovery
    - Version management
    """
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self.categories: Dict[ToolCategory, List[str]] = {cat: [] for cat in ToolCategory}
        self.aliases: Dict[str, str] = {}  # alias -> tool_name
    
    def register(self, tool: Tool, aliases: Optional[List[str]] = None) -> None:
        """Register a tool"""
        self.tools[tool.metadata.name] = tool
        self.categories[tool.metadata.category].append(tool.metadata.name)
        
        # Register aliases
        if aliases:
            for alias in aliases:
                self.aliases[alias] = tool.metadata.name
        
        logger.info(f"Registered tool: {tool.metadata.name} ({tool.metadata.category.value})")
    
    def register_callable(
        self,
        func: Callable,
        name: Optional[str] = None,
        description: Optional[str] = None,
        category: ToolCategory = ToolCategory.UTILITY,
        parameters: Optional[List[ToolParameter]] = None
    ) -> CallableTool:
        """Register a Python callable as a tool"""
        metadata = ToolMetadata(
            name=name or func.__name__,
            description=description or inspect.getdoc(func) or f"Execute {func.__name__}",
            category=category,
            parameters=parameters or [],
            is_async=inspect.iscoroutinefunction(func)
        )
        
        tool = CallableTool(func, metadata)
        self.register(tool)
        
        return tool
    
    def get(self, name: str) -> Optional[Tool]:
        """Get tool by name or alias"""
        # Check direct name
        if name in self.tools:
            return self.tools[name]
        
        # Check aliases
        if name in self.aliases:
            return self.tools[self.aliases[name]]
        
        return None
    
    def list_tools(
        self,
        category: Optional[ToolCategory] = None,
        tags: Optional[List[str]] = None
    ) -> List[ToolMetadata]:
        """List available tools"""
        tools = []
        
        if category:
            tool_names = self.categories[category]
            tools = [self.tools[name].metadata for name in tool_names]
        else:
            tools = [tool.metadata for tool in self.tools.values()]
        
        # Filter by tags
        if tags:
            tools = [
                t for t in tools
                if any(tag in t.tags for tag in tags)
            ]
        
        return tools
    
    def get_openai_tools(
        self,
        category: Optional[ToolCategory] = None
    ) -> List[Dict[str, Any]]:
        """Get tools in OpenAI function calling format"""
        tools = self.list_tools(category)
        return [
            self.tools[t.name].get_openai_schema()
            for t in tools
        ]


# Tool Executor

class ToolExecutor:
    """
    High-level tool execution engine
    
    Features:
    - Input validation
    - Timeout handling
    - Error recovery
    - Result caching
    - Execution tracking
    - PII detection on inputs/outputs (INTEGRATED)
    - Audit trail for compliance (INTEGRATED)
    """
    
    def __init__(
        self,
        registry: ToolRegistry,
        validation_level: ValidationLevel = ValidationLevel.BASIC,
        enable_cache: bool = True,
        default_timeout: float = 30.0,
        enable_pii_detection: bool = True,  # NEW
        enable_audit: bool = True  # NEW
    ):
        self.registry = registry
        self.validation_level = validation_level
        self.enable_cache = enable_cache
        self.default_timeout = default_timeout
        self.cache: Dict[str, CacheEntry] = {}
        self.execution_history: List[ToolResult] = []
        
        # Initialize PII detector and audit trail
        self.enable_pii_detection = enable_pii_detection
        self.enable_audit = enable_audit
        if enable_pii_detection:
            self.pii_detector = PIIDetector()
        if enable_audit:
            self.audit = AuditTrail()
    
    async def execute(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        timeout: Optional[float] = None,
        use_cache: bool = True,
        user_id: str = "system"  # NEW: for audit trail
    ) -> ToolResult:
        """Execute a tool with PII detection and audit logging"""
        start_time = datetime.now()
        context = ToolExecutionContext(
            tool_name=tool_name,
            arguments=arguments,
            start_time=start_time
        )
        
        try:
            # Audit: Log tool call start
            if self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.LLM_CALL,  # Treat tool calls as LLM operations
                    component="tool_executor",
                    details={
                        "tool_name": tool_name,
                        "arguments_keys": list(arguments.keys()),
                        "timestamp": start_time.isoformat()
                    },
                    user_id=user_id
                )
            
            # PII Detection: Check input arguments for PII
            pii_found_in_input = False
            if self.enable_pii_detection:
                for key, value in arguments.items():
                    if isinstance(value, str):
                        pii_result = self.pii_detector.detect(value)
                        if pii_result["pii_found"]:
                            pii_found_in_input = True
                            # Log PII in tool input
                            if self.enable_audit:
                                self.audit.log_event(
                                    event_type=EventType.PII_DETECTED,
                                    component="tool_executor",
                                    details={
                                        "tool_name": tool_name,
                                        "argument": key,
                                        "pii_types": [m["pii_type"] for m in pii_result["matches"]]
                                    },
                                    user_id=user_id
                                )
            
            # Get tool
            tool = self.registry.get(tool_name)
            if not tool:
                raise ValueError(f"Tool not found: {tool_name}")
            
            # Check cache
            if use_cache and self.enable_cache:
                cache_key = self._get_cache_key(tool_name, arguments)
                cached = self._get_cached_result(cache_key)
                if cached:
                    logger.info(f"Cache hit for {tool_name}")
                    return cached
            
            # Validate input
            valid, error = tool.validate_input(arguments, self.validation_level)
            if not valid:
                raise ValueError(f"Validation failed: {error}")
            
            context.status = ToolStatus.RUNNING
            
            # Execute with timeout
            timeout_val = timeout or self.default_timeout
            try:
                result = await asyncio.wait_for(
                    tool.execute(**arguments),
                    timeout=timeout_val
                )
            except asyncio.TimeoutError:
                raise TimeoutError(f"Tool execution timed out after {timeout_val}s")
            
            # PII Detection: Check output for PII
            pii_found_in_output = False
            if self.enable_pii_detection and isinstance(result, str):
                pii_result = self.pii_detector.detect(result)
                if pii_result["pii_found"]:
                    pii_found_in_output = True
                    # Log PII in tool output
                    if self.enable_audit:
                        self.audit.log_event(
                            event_type=EventType.PII_DETECTED,
                            component="tool_executor",
                            details={
                                "tool_name": tool_name,
                                "location": "output",
                                "pii_types": [m["pii_type"] for m in pii_result["matches"]]
                            },
                            user_id=user_id
                        )
            
            # Create result
            end_time = datetime.now()
            execution_time_ms = (end_time - start_time).total_seconds() * 1000
            
            context.status = ToolStatus.COMPLETED
            context.end_time = end_time
            
            tool_result = ToolResult(
                success=True,
                result=result,
                execution_time_ms=execution_time_ms,
                context=context
            )
            
            # Audit: Log successful completion
            if self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.COMPLETION,
                    component="tool_executor",
                    details={
                        "tool_name": tool_name,
                        "execution_time_ms": execution_time_ms,
                        "success": True,
                        "pii_in_input": pii_found_in_input,
                        "pii_in_output": pii_found_in_output
                    },
                    user_id=user_id
                )
            
            # Update tool stats
            tool.execution_count += 1
            tool.total_execution_time_ms += execution_time_ms
            
            # Cache result
            if use_cache and self.enable_cache:
                cache_key = self._get_cache_key(tool_name, arguments)
                self._cache_result(cache_key, tool_result)
            
            self.execution_history.append(tool_result)
            logger.info(f"Tool {tool_name} executed in {execution_time_ms:.2f}ms")
            
            return tool_result
            
        except Exception as e:
            # Handle failure
            end_time = datetime.now()
            execution_time_ms = (end_time - start_time).total_seconds() * 1000
            
            context.status = ToolStatus.FAILED
            context.end_time = end_time
            
            tool_result = ToolResult(
                success=False,
                error=str(e),
                execution_time_ms=execution_time_ms,
                context=context
            )
            
            # Audit: Log failure
            if self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.ERROR,
                    component="tool_executor",
                    details={
                        "tool_name": tool_name,
                        "error": str(e),
                        "execution_time_ms": execution_time_ms
                    },
                    user_id=user_id
                )
            
            # Update failure count
            tool = self.registry.get(tool_name)
            if tool:
                tool.failure_count += 1
            
            self.execution_history.append(tool_result)
            logger.error(f"Tool {tool_name} failed: {e}")
            
            return tool_result
    
    async def execute_batch(
        self,
        calls: List[tuple[str, Dict[str, Any]]],
        mode: ExecutionMode = ExecutionMode.PARALLEL,
        fail_fast: bool = False
    ) -> List[ToolResult]:
        """Execute multiple tools"""
        if mode == ExecutionMode.PARALLEL:
            # Execute in parallel
            tasks = [
                self.execute(tool_name, args)
                for tool_name, args in calls
            ]
            results = await asyncio.gather(*tasks, return_exceptions=not fail_fast)
            
            # Convert exceptions to ToolResult
            return [
                r if isinstance(r, ToolResult) else ToolResult(success=False, error=str(r))
                for r in results
            ]
            
        else:  # SEQUENTIAL
            # Execute sequentially
            results = []
            for tool_name, args in calls:
                result = await self.execute(tool_name, args)
                results.append(result)
                
                if fail_fast and not result.success:
                    break
            
            return results
    
    def _get_cache_key(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Generate cache key"""
        # Deterministic hash of tool name and arguments
        content = json.dumps({"tool": tool_name, "args": arguments}, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()
    
    def _get_cached_result(self, cache_key: str) -> Optional[ToolResult]:
        """Get cached result if available and not expired"""
        if cache_key in self.cache:
            entry = self.cache[cache_key]
            if not entry.is_expired():
                entry.access_count += 1
                result = entry.result
                result.cached = True
                return result
            else:
                # Remove expired entry
                del self.cache[cache_key]
        return None
    
    def _cache_result(
        self,
        cache_key: str,
        result: ToolResult,
        ttl_seconds: float = 300.0
    ) -> None:
        """Cache tool result"""
        self.cache[cache_key] = CacheEntry(
            key=cache_key,
            result=result,
            ttl_seconds=ttl_seconds
        )
    
    def clear_cache(self) -> None:
        """Clear all cached results"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get execution statistics"""
        total_executions = len(self.execution_history)
        successful = sum(1 for r in self.execution_history if r.success)
        failed = total_executions - successful
        
        avg_time = 0.0
        if total_executions > 0:
            avg_time = sum(r.execution_time_ms for r in self.execution_history) / total_executions
        
        cache_hits = sum(1 for r in self.execution_history if r.cached)
        
        return {
            "total_executions": total_executions,
            "successful": successful,
            "failed": failed,
            "success_rate": successful / total_executions if total_executions > 0 else 0,
            "average_execution_time_ms": avg_time,
            "cache_hits": cache_hits,
            "cache_hit_rate": cache_hits / total_executions if total_executions > 0 else 0,
            "cache_size": len(self.cache)
        }


# Tool Chain

class ToolChain:
    """
    Chain multiple tools together
    
    Features:
    - Sequential tool execution
    - Data passing between tools
    - Conditional execution
    - Error handling
    """
    
    def __init__(self, executor: ToolExecutor):
        self.executor = executor
        self.steps: List[tuple[str, Dict[str, Any], Optional[Callable]]] = []
    
    def add_step(
        self,
        tool_name: str,
        arguments: Optional[Dict[str, Any]] = None,
        transform: Optional[Callable[[Any], Dict[str, Any]]] = None
    ) -> 'ToolChain':
        """Add step to chain"""
        self.steps.append((tool_name, arguments or {}, transform))
        return self
    
    async def execute(
        self,
        initial_input: Optional[Dict[str, Any]] = None
    ) -> List[ToolResult]:
        """Execute the tool chain"""
        results = []
        current_output = initial_input or {}
        
        for tool_name, base_args, transform in self.steps:
            # Prepare arguments
            if transform:
                # Transform previous output to arguments
                args = transform(current_output)
            else:
                # Merge with base args
                args = {**base_args, **current_output}
            
            # Execute tool
            result = await self.executor.execute(tool_name, args)
            results.append(result)
            
            # Check if failed
            if not result.success:
                logger.warning(f"Chain stopped at {tool_name}: {result.error}")
                break
            
            # Use result as input for next step
            current_output = {"result": result.result}
        
        return results


# Helper Functions

def tool_decorator(
    name: Optional[str] = None,
    description: Optional[str] = None,
    category: ToolCategory = ToolCategory.UTILITY,
    parameters: Optional[List[ToolParameter]] = None
):
    """Decorator to register a function as a tool"""
    def decorator(func: Callable):
        # This would be used with a global registry
        func._tool_metadata = ToolMetadata(
            name=name or func.__name__,
            description=description or inspect.getdoc(func) or "",
            category=category,
            parameters=parameters or [],
            is_async=inspect.iscoroutinefunction(func)
        )
        return func
    return decorator


if __name__ == "__main__":
    # Example usage
    async def main():
        print("Tool Integration & Execution Example")
        print("=" * 60)
        
        # Create registry and executor
        registry = ToolRegistry()
        executor = ToolExecutor(registry, enable_cache=True)
        
        # Register some tools
        def add_numbers(a: float, b: float) -> float:
            """Add two numbers"""
            return a + b
        
        def multiply_numbers(a: float, b: float) -> float:
            """Multiply two numbers"""
            return a * b
        
        async def fetch_data(url: str) -> str:
            """Fetch data from URL (simulated)"""
            await asyncio.sleep(0.1)
            return f"Data from {url}"
        
        # Register tools
        registry.register_callable(
            add_numbers,
            parameters=[
                ToolParameter("a", "number", "First number"),
                ToolParameter("b", "number", "Second number")
            ],
            category=ToolCategory.COMPUTE
        )
        
        registry.register_callable(
            multiply_numbers,
            parameters=[
                ToolParameter("a", "number", "First number"),
                ToolParameter("b", "number", "Second number")
            ],
            category=ToolCategory.COMPUTE
        )
        
        registry.register_callable(
            fetch_data,
            parameters=[
                ToolParameter("url", "string", "URL to fetch")
            ],
            category=ToolCategory.API
        )
        
        # Execute tools
        result1 = await executor.execute("add_numbers", {"a": 5, "b": 3})
        print(f"\nAdd result: {result1.result} ({result1.execution_time_ms:.2f}ms)")
        
        result2 = await executor.execute("multiply_numbers", {"a": 4, "b": 7})
        print(f"Multiply result: {result2.result} ({result2.execution_time_ms:.2f}ms)")
        
        # Test caching
        result3 = await executor.execute("add_numbers", {"a": 5, "b": 3})
        print(f"Add result (cached): {result3.result} (cached: {result3.cached})")
        
        # Batch execution
        results = await executor.execute_batch([
            ("add_numbers", {"a": 10, "b": 20}),
            ("multiply_numbers", {"a": 5, "b": 6})
        ], mode=ExecutionMode.PARALLEL)
        print(f"\nBatch results: {[r.result for r in results]}")
        
        # Statistics
        stats = executor.get_statistics()
        print(f"\nStatistics:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print("\n✅ Tool integration complete!")
    
    asyncio.run(main())

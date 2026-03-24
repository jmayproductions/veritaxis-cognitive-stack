# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Base Tool
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation class for tool implementations. Supports schema validation,
# sandboxing, and full observability.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import json
import logging
import time
import uuid
from abc import abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import (
    Any,
    Callable,
    ClassVar,
    Dict,
    Generic,
    List,
    Optional,
    Set,
    TypeVar,
)

from .base_module import BaseModule
from .protocols import Tool
from .types import Result, Ok, Err, ExecutionContext
from .exceptions import (
    ToolError,
    ToolExecutionError,
    ToolValidationError,
    ToolTimeoutError,
    ErrorCode,
)

# ═══════════════════════════════════════════════════════════════════════════════
# TYPE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

T = TypeVar('T')
InputT = TypeVar('InputT')
OutputT = TypeVar('OutputT')


class ToolCategory(Enum):
    """Categories of tools."""
    CORE = "core"
    FILESYSTEM = "filesystem"
    WEB = "web"
    CODE = "code"
    SYSTEM = "system"
    EXTERNAL = "external"
    CUSTOM = "custom"


class ToolRiskLevel(Enum):
    """Risk level for tool operations."""
    LOW = auto()       # Read-only, no side effects
    MEDIUM = auto()    # Controlled side effects
    HIGH = auto()      # Significant side effects
    CRITICAL = auto()  # Destructive or irreversible


@dataclass
class ToolParameter:
    """Definition of a tool parameter."""
    name: str
    type: str  # string, number, boolean, array, object
    description: str
    required: bool = True
    default: Any = None
    enum: Optional[List[Any]] = None
    pattern: Optional[str] = None
    minimum: Optional[float] = None
    maximum: Optional[float] = None


@dataclass
class ToolSchema:
    """Schema definition for a tool."""
    name: str
    description: str
    parameters: List[ToolParameter] = field(default_factory=list)
    returns: Optional[str] = None
    examples: List[Dict[str, Any]] = field(default_factory=list)
    # Optional metadata (for backward compatibility)
    category: Optional['ToolCategory'] = None
    risk_level: Optional['ToolRiskLevel'] = None
    
    def to_openai_format(self) -> Dict[str, Any]:
        """Convert to OpenAI function calling format."""
        properties = {}
        required = []
        
        for param in self.parameters:
            prop: Dict[str, Any] = {
                "type": param.type,
                "description": param.description,
            }
            if param.enum:
                prop["enum"] = param.enum
            if param.pattern:
                prop["pattern"] = param.pattern
            if param.minimum is not None:
                prop["minimum"] = param.minimum
            if param.maximum is not None:
                prop["maximum"] = param.maximum
                
            properties[param.name] = prop
            if param.required:
                required.append(param.name)
        
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }


@dataclass
class ToolResult:
    """Result from tool execution."""
    tool_name: str
    success: bool
    output: Any = None
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_message(self) -> str:
        """Convert result to message format for LLM."""
        if self.success:
            if isinstance(self.output, (dict, list)):
                return json.dumps(self.output, indent=2)
            return str(self.output)
        return f"Error: {self.error}"


@dataclass
class ToolConfig:
    """Configuration for a tool."""
    name: str
    description: str = ""
    category: ToolCategory = ToolCategory.CUSTOM
    risk_level: ToolRiskLevel = ToolRiskLevel.LOW
    timeout_seconds: float = 30.0
    requires_confirmation: bool = False
    sandbox_enabled: bool = False
    allowed_users: Optional[List[str]] = None
    rate_limit_per_minute: int = 60


@dataclass
class ToolMetrics:
    """Metrics for tool usage."""
    invocation_count: int = 0
    success_count: int = 0
    error_count: int = 0
    total_execution_time_ms: float = 0.0
    last_invocation: Optional[datetime] = None
    last_error: Optional[str] = None
    
    @property
    def success_rate(self) -> float:
        if self.invocation_count == 0:
            return 1.0
        return self.success_count / self.invocation_count
    
    @property
    def average_execution_time_ms(self) -> float:
        if self.success_count == 0:
            return 0.0
        return self.total_execution_time_ms / self.success_count


# ═══════════════════════════════════════════════════════════════════════════════
# BASE TOOL IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

class BaseTool(BaseModule[Dict[str, Any], Any], Generic[OutputT]):
    """
    Foundation base class for all mayskull.core tools.
    
    Provides:
    - Schema-based parameter validation
    - Timeout handling
    - Sandboxed execution (optional)
    - Rate limiting
    - Full observability
    
    Subclasses must implement:
    - _run: Execute the tool logic
    
    Example:
        class CalculatorTool(BaseTool[float]):
            def __init__(self):
                super().__init__(
                    tool_config=ToolConfig(name="calculator"),
                    schema=ToolSchema(
                        name="calculator",
                        description="Perform arithmetic",
                        parameters=[
                            ToolParameter(name="expression", type="string", description="Math expression"),
                        ],
                    ),
                )
            
            async def _run(self, expression: str, **kwargs) -> float:
                return eval(expression)  # Simplified example
    """
    
    MODULE_NAME: ClassVar[str] = "BaseTool"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"tool"}
    
    def __init__(
        self,
        tool_config: ToolConfig,
        schema: ToolSchema,
        **kwargs,
    ):
        """
        Initialize the tool.
        
        Args:
            tool_config: Tool configuration
            schema: Tool schema definition
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(module_id=f"tool-{tool_config.name}", **kwargs)
        
        self._tool_config = tool_config
        self._schema = schema
        self._tool_metrics = ToolMetrics()
        
        # Rate limiting
        self._last_invocations: List[float] = []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROPERTIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def name(self) -> str:
        """Get the tool name."""
        return self._tool_config.name
    
    @property
    def description(self) -> str:
        """Get the tool description."""
        return self._schema.description
    
    @property
    def schema(self) -> ToolSchema:
        """Get the tool schema."""
        return self._schema
    
    @property
    def tool_config(self) -> ToolConfig:
        """Get the tool configuration."""
        return self._tool_config
    
    @property
    def tool_metrics(self) -> ToolMetrics:
        """Get tool metrics."""
        return self._tool_metrics
    
    @property
    def risk_level(self) -> ToolRiskLevel:
        """Get the tool risk level."""
        return self._tool_config.risk_level
    
    # ═══════════════════════════════════════════════════════════════════════════
    # SCHEMA METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def to_openai_format(self) -> Dict[str, Any]:
        """Get tool definition in OpenAI format."""
        return self._schema.to_openai_format()
    
    def get_parameters(self) -> List[ToolParameter]:
        """Get the list of parameters."""
        return self._schema.parameters.copy()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # VALIDATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _validate_input(self, input: Dict[str, Any]) -> Result[None, Exception]:
        """Validate input against schema."""
        errors = []
        
        for param in self._schema.parameters:
            value = input.get(param.name)
            
            # Check required
            if param.required and value is None:
                if param.default is None:
                    errors.append(f"Missing required parameter: {param.name}")
                continue
            
            if value is None:
                continue
            
            # Type checking
            expected_type = param.type
            if expected_type == "string" and not isinstance(value, str):
                errors.append(f"Parameter '{param.name}' must be a string")
            elif expected_type == "number" and not isinstance(value, (int, float)):
                errors.append(f"Parameter '{param.name}' must be a number")
            elif expected_type == "boolean" and not isinstance(value, bool):
                errors.append(f"Parameter '{param.name}' must be a boolean")
            elif expected_type == "array" and not isinstance(value, list):
                errors.append(f"Parameter '{param.name}' must be an array")
            elif expected_type == "object" and not isinstance(value, dict):
                errors.append(f"Parameter '{param.name}' must be an object")
            
            # Enum validation
            if param.enum and value not in param.enum:
                errors.append(f"Parameter '{param.name}' must be one of: {param.enum}")
            
            # Range validation for numbers
            if isinstance(value, (int, float)):
                if param.minimum is not None and value < param.minimum:
                    errors.append(f"Parameter '{param.name}' must be >= {param.minimum}")
                if param.maximum is not None and value > param.maximum:
                    errors.append(f"Parameter '{param.name}' must be <= {param.maximum}")
        
        if errors:
            return Err(ToolValidationError(
                f"Validation failed: {'; '.join(errors)}",
                error_code=ErrorCode.TOOL_VALIDATION_ERROR,
            ))
        
        return Ok(None)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # RATE LIMITING
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _check_rate_limit(self) -> bool:
        """Check if rate limit allows execution."""
        now = time.time()
        window_start = now - 60  # 1 minute window
        
        # Remove old invocations
        self._last_invocations = [
            t for t in self._last_invocations if t > window_start
        ]
        
        if len(self._last_invocations) >= self._tool_config.rate_limit_per_minute:
            return False
        
        self._last_invocations.append(now)
        return True
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MAIN EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute(
        self,
        input: Dict[str, Any],
        context: ExecutionContext,
    ) -> Result[OutputT, Exception]:
        """
        Execute the tool with the given input.
        
        Args:
            input: Tool input parameters
            context: Execution context
            
        Returns:
            Result containing the output or an error
        """
        # Check rate limit
        if not self._check_rate_limit():
            return Err(ToolError(
                f"Rate limit exceeded for tool '{self.name}'",
                error_code=ErrorCode.TOOL_RATE_LIMITED,
            ))
        
        # Track metrics
        self._tool_metrics.invocation_count += 1
        self._tool_metrics.last_invocation = datetime.utcnow()
        start_time = time.perf_counter()
        
        try:
            # Apply defaults
            for param in self._schema.parameters:
                if param.name not in input and param.default is not None:
                    input[param.name] = param.default
            
            # Execute with timeout
            async with asyncio.timeout(self._tool_config.timeout_seconds):
                if self._tool_config.sandbox_enabled:
                    output = await self._run_sandboxed(input, context)
                else:
                    output = await self._run(**input)
            
            # Track success
            execution_time_ms = (time.perf_counter() - start_time) * 1000
            self._tool_metrics.success_count += 1
            self._tool_metrics.total_execution_time_ms += execution_time_ms
            
            await self._emit_event("tool_executed", {
                "tool_name": self.name,
                "execution_time_ms": execution_time_ms,
                "success": True,
            })
            
            return Ok(output)
            
        except asyncio.TimeoutError:
            self._tool_metrics.error_count += 1
            self._tool_metrics.last_error = "Timeout"
            return Err(ToolTimeoutError(
                f"Tool '{self.name}' timed out after {self._tool_config.timeout_seconds}s"
            ))
            
        except Exception as e:
            self._tool_metrics.error_count += 1
            self._tool_metrics.last_error = str(e)
            
            await self._emit_event("tool_error", {
                "tool_name": self.name,
                "error": str(e),
            })
            
            return Err(ToolExecutionError(
                f"Tool '{self.name}' failed: {e}",
                cause=e,
            ))
    
    async def _run_sandboxed(
        self,
        input: Dict[str, Any],
        context: ExecutionContext,
    ) -> OutputT:
        """
        Execute the tool in a sandboxed environment.
        
        Override this method to implement custom sandboxing.
        
        Args:
            input: Tool input parameters
            context: Execution context
            
        Returns:
            The tool output
        """
        # Default: just run normally (subclasses can implement sandboxing)
        return await self._run(**input)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROTOCOL METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def execute(self, arguments: Dict[str, Any]) -> Any:
        """
        Execute the tool (implements Tool protocol).
        
        Args:
            arguments: Tool arguments
            
        Returns:
            Tool output
            
        Raises:
            Exception on failure
        """
        context = ExecutionContext(
            request_id=str(uuid.uuid4()),
            correlation_id=str(uuid.uuid4()),
            timestamp=datetime.utcnow(),
        )
        
        result = await self._execute(arguments, context)
        
        if isinstance(result, Err):
            raise result.error
        
        return result.value
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ABSTRACT METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    @abstractmethod
    async def _run(self, **kwargs) -> OutputT:
        """
        Execute the tool's core logic.
        
        This method must be implemented by subclasses.
        
        Args:
            **kwargs: Tool parameters
            
        Returns:
            The tool output
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# BUILT-IN TOOLS
# ═══════════════════════════════════════════════════════════════════════════════

class CalculatorTool(BaseTool[float]):
    """Simple calculator tool for basic arithmetic."""
    
    def __init__(self):
        super().__init__(
            tool_config=ToolConfig(
                name="calculator",
                description="Perform basic arithmetic calculations",
                category=ToolCategory.CORE,
                risk_level=ToolRiskLevel.LOW,
            ),
            schema=ToolSchema(
                name="calculator",
                description="Evaluate a mathematical expression and return the result",
                parameters=[
                    ToolParameter(
                        name="expression",
                        type="string",
                        description="The mathematical expression to evaluate (e.g., '2 + 2 * 3')",
                    ),
                ],
                returns="The numerical result of the expression",
            ),
        )
    
    async def _run(self, expression: str, **kwargs) -> float:
        """Evaluate the expression safely."""
        # Whitelist allowed characters
        allowed = set("0123456789+-*/().^ ")
        if not all(c in allowed for c in expression):
            raise ValueError("Expression contains invalid characters")
        
        # Replace ^ with ** for exponentiation
        expression = expression.replace("^", "**")
        
        # Evaluate
        result = eval(expression, {"__builtins__": {}}, {})
        return float(result)


class CurrentTimeTool(BaseTool[str]):
    """Tool to get the current date and time."""
    
    def __init__(self):
        super().__init__(
            tool_config=ToolConfig(
                name="current_time",
                description="Get the current date and time",
                category=ToolCategory.CORE,
                risk_level=ToolRiskLevel.LOW,
            ),
            schema=ToolSchema(
                name="current_time",
                description="Get the current date and time in the specified format",
                parameters=[
                    ToolParameter(
                        name="format",
                        type="string",
                        description="Output format (iso, date, time, datetime)",
                        required=False,
                        default="iso",
                        enum=["iso", "date", "time", "datetime"],
                    ),
                ],
                returns="The current date/time as a string",
            ),
        )
    
    async def _run(self, format: str = "iso", **kwargs) -> str:
        """Get current time in the specified format."""
        now = datetime.utcnow()
        
        if format == "iso":
            return now.isoformat() + "Z"
        elif format == "date":
            return now.strftime("%Y-%m-%d")
        elif format == "time":
            return now.strftime("%H:%M:%S")
        elif format == "datetime":
            return now.strftime("%Y-%m-%d %H:%M:%S UTC")
        else:
            return now.isoformat() + "Z"

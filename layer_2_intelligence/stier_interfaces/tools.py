"""
Tool Interfaces - Protocol Definitions
========================================

Defines protocols (interfaces) for tool/function calling systems.

These protocols enable:
- Type-safe contracts for tool implementations
- Tool registration and discovery
- Tool execution with validation
- Schema-based tool definitions

Protocols defined:
1. ITool - Individual tool/function definition
2. IToolExecutor - Tool execution engine
3. IToolRegistry - Tool registration and discovery

Usage:
    from S_TIER_LLM_CORE.interfaces import ITool
    
    class MyTool:
        def get_schema(self) -> ToolSchema:
            # Implementation
            pass
    
    # Type checking ensures protocol compliance
    tool: ITool = MyTool()
"""

from typing import Protocol, Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════
# Enums
# ═══════════════════════════════════════════════════════════════════════════

class ToolCategory(Enum):
    """Tool category classification"""
    SEARCH = "search"  # Web search, database queries
    COMPUTATION = "computation"  # Math, data processing
    COMMUNICATION = "communication"  # Email, messaging, notifications
    FILE_SYSTEM = "file_system"  # File I/O operations
    API = "api"  # External API calls
    DATABASE = "database"  # Database operations
    SYSTEM = "system"  # System commands, shell execution
    AI_MODEL = "ai_model"  # LLM calls, embeddings
    UTILITY = "utility"  # General utilities


class ParameterType(Enum):
    """Tool parameter data types"""
    STRING = "string"
    INTEGER = "integer"
    NUMBER = "number"  # Float/double
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"
    NULL = "null"


class ToolStatus(Enum):
    """Tool execution status"""
    IDLE = "idle"
    EXECUTING = "executing"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class ValidationLevel(Enum):
    """Input validation strictness"""
    NONE = "none"  # No validation
    BASIC = "basic"  # Type checking only
    SCHEMA = "schema"  # Full schema validation
    STRICT = "strict"  # Schema + custom validators


# ═══════════════════════════════════════════════════════════════════════════
# Data Structures
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class ParameterSchema:
    """Schema for a tool parameter"""
    name: str
    type: ParameterType
    description: str
    required: bool = True
    default: Optional[Any] = None
    enum: Optional[List[Any]] = None  # Allowed values
    minimum: Optional[float] = None  # For numbers
    maximum: Optional[float] = None  # For numbers
    pattern: Optional[str] = None  # Regex for strings
    items: Optional['ParameterSchema'] = None  # For arrays
    properties: Optional[Dict[str, 'ParameterSchema']] = None  # For objects
    
    def validate(self, value: Any) -> bool:
        """Validate a parameter value against this schema"""
        # Type validation
        if self.type == ParameterType.STRING and not isinstance(value, str):
            return False
        elif self.type == ParameterType.INTEGER and not isinstance(value, int):
            return False
        elif self.type == ParameterType.NUMBER and not isinstance(value, (int, float)):
            return False
        elif self.type == ParameterType.BOOLEAN and not isinstance(value, bool):
            return False
        elif self.type == ParameterType.ARRAY and not isinstance(value, list):
            return False
        elif self.type == ParameterType.OBJECT and not isinstance(value, dict):
            return False
        
        # Enum validation
        if self.enum and value not in self.enum:
            return False
        
        # Range validation
        if self.minimum is not None and value < self.minimum:
            return False
        if self.maximum is not None and value > self.maximum:
            return False
        
        return True


@dataclass
class ToolSchema:
    """Complete schema for a tool"""
    name: str
    description: str
    parameters: List[ParameterSchema]
    category: ToolCategory = ToolCategory.UTILITY
    returns: Optional[ParameterSchema] = None
    examples: List[Dict[str, Any]] = field(default_factory=list)
    requires_auth: bool = False
    is_async: bool = False
    timeout_seconds: float = 30.0
    retry_count: int = 0
    tags: List[str] = field(default_factory=list)
    version: str = "1.0.0"


@dataclass
class ToolCall:
    """A request to execute a tool"""
    tool_name: str
    arguments: Dict[str, Any]
    call_id: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ToolResult:
    """Result of a tool execution"""
    call_id: Optional[str]
    tool_name: str
    status: ToolStatus
    output: Any
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ToolExecutionContext:
    """Context for tool execution"""
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    permissions: List[str] = field(default_factory=list)
    environment: Dict[str, Any] = field(default_factory=dict)
    max_execution_time: float = 30.0
    validation_level: ValidationLevel = ValidationLevel.SCHEMA


@dataclass
class ToolMetrics:
    """Metrics for tool usage"""
    tool_name: str
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    total_execution_time_ms: float = 0.0
    average_execution_time_ms: float = 0.0
    last_called: Optional[datetime] = None
    error_rate: float = 0.0


# ═══════════════════════════════════════════════════════════════════════════
# Protocols
# ═══════════════════════════════════════════════════════════════════════════

class ITool(Protocol):
    """
    Protocol for individual tools/functions.
    
    Defines the contract for tools that can be called by LLMs or agents.
    Supports both sync and async execution, parameter validation, and
    schema-based definitions.
    
    Example:
        class SearchTool:
            def get_schema(self) -> ToolSchema:
                return ToolSchema(
                    name="web_search",
                    description="Search the web",
                    parameters=[
                        ParameterSchema(
                            name="query",
                            type=ParameterType.STRING,
                            description="Search query"
                        )
                    ]
                )
            
            async def execute(self, arguments: Dict[str, Any]) -> Any:
                query = arguments["query"]
                # Perform search
                return {"results": [...]}
    """
    
    def get_schema(self) -> ToolSchema:
        """
        Get the schema definition for this tool.
        
        Returns:
            ToolSchema with complete tool definition
        """
        ...
    
    async def execute(
        self,
        arguments: Dict[str, Any],
        context: Optional[ToolExecutionContext] = None,
    ) -> Any:
        """
        Execute the tool with given arguments.
        
        Args:
            arguments: Tool parameters as key-value pairs
            context: Execution context (permissions, user info, etc.)
        
        Returns:
            Tool execution result
        
        Raises:
            ValueError: Invalid arguments
            PermissionError: Insufficient permissions
            TimeoutError: Execution timeout
        """
        ...
    
    def validate_arguments(
        self,
        arguments: Dict[str, Any],
    ) -> bool:
        """
        Validate arguments against the tool schema.
        
        Args:
            arguments: Arguments to validate
        
        Returns:
            True if arguments are valid
        """
        ...
    
    def get_examples(self) -> List[Dict[str, Any]]:
        """
        Get example invocations of this tool.
        
        Returns:
            List of example calls with arguments and expected outputs
        """
        ...


class IToolExecutor(Protocol):
    """
    Protocol for tool execution engines.
    
    Manages tool execution with validation, timeout handling, error recovery,
    and metrics tracking. Supports batch execution and parallel tool calls.
    
    Example:
        executor = MyToolExecutor()
        executor.register_tool(search_tool)
        
        result = await executor.execute_tool(
            "web_search",
            {"query": "Python tutorials"}
        )
    """
    
    def register_tool(
        self,
        tool: ITool,
        override: bool = False,
    ) -> None:
        """
        Register a tool for execution.
        
        Args:
            tool: Tool to register
            override: Allow overriding existing tool with same name
        
        Raises:
            ValueError: Tool already registered (if override=False)
        """
        ...
    
    def unregister_tool(
        self,
        tool_name: str,
    ) -> bool:
        """
        Unregister a tool.
        
        Args:
            tool_name: Name of tool to unregister
        
        Returns:
            True if tool was unregistered
        """
        ...
    
    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        context: Optional[ToolExecutionContext] = None,
    ) -> ToolResult:
        """
        Execute a single tool.
        
        Args:
            tool_name: Name of tool to execute
            arguments: Tool arguments
            context: Execution context
        
        Returns:
            ToolResult with execution outcome
        """
        ...
    
    async def execute_batch(
        self,
        calls: List[ToolCall],
        parallel: bool = False,
        context: Optional[ToolExecutionContext] = None,
    ) -> List[ToolResult]:
        """
        Execute multiple tools.
        
        Args:
            calls: List of tool calls to execute
            parallel: Execute in parallel if True
            context: Execution context for all calls
        
        Returns:
            List of ToolResults in same order as calls
        """
        ...
    
    def get_available_tools(
        self,
        category: Optional[ToolCategory] = None,
    ) -> List[ToolSchema]:
        """
        Get schemas for all available tools.
        
        Args:
            category: Filter by category (optional)
        
        Returns:
            List of tool schemas
        """
        ...
    
    def get_tool_metrics(
        self,
        tool_name: str,
    ) -> Optional[ToolMetrics]:
        """
        Get usage metrics for a tool.
        
        Args:
            tool_name: Name of tool
        
        Returns:
            ToolMetrics if tool exists, None otherwise
        """
        ...
    
    def set_validation_level(
        self,
        level: ValidationLevel,
    ) -> None:
        """
        Set the validation level for tool execution.
        
        Args:
            level: Validation strictness level
        """
        ...


class IToolRegistry(Protocol):
    """
    Protocol for tool discovery and registration.
    
    Provides centralized tool management with discovery by category,
    tags, and capabilities. Supports dynamic tool loading and unloading.
    
    Example:
        registry = MyToolRegistry()
        
        # Discover search tools
        search_tools = registry.find_by_category(ToolCategory.SEARCH)
        
        # Find tools by tag
        web_tools = registry.find_by_tag("web")
        
        # Check if tool exists
        if registry.has_tool("web_search"):
            schema = registry.get_tool_schema("web_search")
    """
    
    def register(
        self,
        tool: ITool,
        override: bool = False,
    ) -> None:
        """
        Register a tool in the registry.
        
        Args:
            tool: Tool to register
            override: Allow overriding existing tool
        
        Raises:
            ValueError: Tool already registered (if override=False)
        """
        ...
    
    def unregister(
        self,
        tool_name: str,
    ) -> bool:
        """
        Unregister a tool.
        
        Args:
            tool_name: Name of tool to unregister
        
        Returns:
            True if tool was unregistered
        """
        ...
    
    def get_tool(
        self,
        tool_name: str,
    ) -> Optional[ITool]:
        """
        Get a tool by name.
        
        Args:
            tool_name: Name of tool
        
        Returns:
            Tool instance if found, None otherwise
        """
        ...
    
    def get_tool_schema(
        self,
        tool_name: str,
    ) -> Optional[ToolSchema]:
        """
        Get schema for a tool.
        
        Args:
            tool_name: Name of tool
        
        Returns:
            ToolSchema if tool exists, None otherwise
        """
        ...
    
    def has_tool(
        self,
        tool_name: str,
    ) -> bool:
        """
        Check if a tool is registered.
        
        Args:
            tool_name: Name of tool
        
        Returns:
            True if tool is registered
        """
        ...
    
    def find_by_category(
        self,
        category: ToolCategory,
    ) -> List[ITool]:
        """
        Find all tools in a category.
        
        Args:
            category: Tool category
        
        Returns:
            List of tools in the category
        """
        ...
    
    def find_by_tag(
        self,
        tag: str,
    ) -> List[ITool]:
        """
        Find all tools with a specific tag.
        
        Args:
            tag: Tag to search for
        
        Returns:
            List of tools with the tag
        """
        ...
    
    def list_all(self) -> List[str]:
        """
        List all registered tool names.
        
        Returns:
            List of tool names
        """
        ...
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get registry statistics.
        
        Returns:
            Dict with statistics (total_tools, tools_by_category, etc.)
        """
        ...
    
    def clear(self) -> int:
        """
        Clear all registered tools.
        
        Returns:
            Number of tools removed
        """
        ...

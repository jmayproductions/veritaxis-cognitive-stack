"""
Tool Execution & Function Calling Module

Dynamic tool/function calling for LLM agents:
- Tool registry and management
- Function calling with schema validation
- ReAct-style tool execution
- Tool result parsing and error handling
- Multi-tool orchestration
"""

from .core import (
    ToolExecutionModule,
    Tool,
    ToolCall,
    ToolResult,
    ToolSchema,
    ExecutionMode
)
from .function_calling import (
    FunctionCaller,
    FunctionSchema,
    ParameterSchema,
    FunctionResult
)
from .tool_registry import (
    ToolRegistry,
    ToolCategory,
    ToolMetadata
)
from .execution_engine import (
    ToolExecutionEngine,
    ExecutionStrategy,
    ParallelExecutor,
    SequentialExecutor
)

__all__ = [
    'ToolExecutionModule',
    'Tool',
    'ToolCall',
    'ToolResult',
    'ToolSchema',
    'ExecutionMode',
    'FunctionCaller',
    'FunctionSchema',
    'ParameterSchema',
    'FunctionResult',
    'ToolRegistry',
    'ToolCategory',
    'ToolMetadata',
    'ToolExecutionEngine',
    'ExecutionStrategy',
    'ParallelExecutor',
    'SequentialExecutor'
]

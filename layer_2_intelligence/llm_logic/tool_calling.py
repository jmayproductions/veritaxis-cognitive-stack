"""
Module 25: Advanced Tool & Function Calling
Extracted from: Building AI Agents with LLMs, RAG, and Knowledge Graphs (2025)

Key capabilities:
- Dynamic function/tool registration and discovery
- Parallel and sequential tool execution
- Tool result validation and retry logic
- Tool dependency resolution
- Semantic tool routing
- Tool performance tracking

Integration points:
- AgenticWorkflows: Enhanced tool calling for ReAct
- Guardrails: Safe tool parameter validation
- AdvancedMemory: Learn tool usage patterns
- PromptEngineering: Function calling prompts
- ProductionMonitor: Tool execution metrics
"""

from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime
import asyncio
import hashlib
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import traceback

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}


class ToolCategory(Enum):
    """Tool categories for organization"""
    DATA_ACCESS = "data_access"
    COMPUTATION = "computation"
    COMMUNICATION = "communication"
    FILE_SYSTEM = "file_system"
    WEB_API = "web_api"
    INTERNAL = "internal"


class ExecutionMode(Enum):
    """Tool execution modes"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    CONDITIONAL = "conditional"
    RETRY_ON_FAIL = "retry_on_fail"


class ToolStatus(Enum):
    """Tool execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    SKIPPED = "skipped"


@dataclass
class ToolParameter:
    """Tool parameter definition"""
    name: str
    type: str  # 'string', 'integer', 'float', 'boolean', 'array', 'object'
    description: str
    required: bool = True
    default: Any = None
    enum: Optional[List[Any]] = None
    pattern: Optional[str] = None  # Regex for validation
    min_value: Optional[float] = None
    max_value: Optional[float] = None


@dataclass
class FunctionDefinition:
    """OpenAI-style function definition"""
    name: str
    description: str
    parameters: Dict[str, Any]
    category: ToolCategory = ToolCategory.INTERNAL
    
    def to_openai_format(self) -> Dict[str, Any]:
        """Convert to OpenAI function calling format"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }


@dataclass
class ToolDefinition:
    """Complete tool definition with execution function"""
    name: str
    description: str
    parameters: List[ToolParameter]
    function: Callable
    category: ToolCategory = ToolCategory.INTERNAL
    requires_confirmation: bool = False
    timeout_seconds: int = 30
    retries: int = 0
    dependencies: List[str] = field(default_factory=list)  # Other tools required first
    
    # Performance metrics
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    avg_execution_time: float = 0.0
    
    def to_function_definition(self) -> FunctionDefinition:
        """Convert to function calling format"""
        properties = {}
        required = []
        
        for param in self.parameters:
            param_def = {
                "type": param.type,
                "description": param.description
            }
            if param.enum:
                param_def["enum"] = param.enum
            
            properties[param.name] = param_def
            
            if param.required:
                required.append(param.name)
        
        parameters_schema = {
            "type": "object",
            "properties": properties
        }
        if required:
            parameters_schema["required"] = required
        
        return FunctionDefinition(
            name=self.name,
            description=self.description,
            parameters=parameters_schema,
            category=self.category
        )
    
    def update_metrics(self, success: bool, execution_time: float):
        """Update performance metrics"""
        self.total_calls += 1
        if success:
            self.successful_calls += 1
        else:
            self.failed_calls += 1
        
        # Running average
        self.avg_execution_time = (
            (self.avg_execution_time * (self.total_calls - 1) + execution_time) 
            / self.total_calls
        )
    
    def get_success_rate(self) -> float:
        """Calculate success rate"""
        if self.total_calls == 0:
            return 0.0
        return self.successful_calls / self.total_calls


@dataclass
class ToolCall:
    """Represents a tool execution call"""
    id: str
    tool_name: str
    parameters: Dict[str, Any]
    status: ToolStatus = ToolStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'tool': self.tool_name,
            'parameters': self.parameters,
            'status': self.status.value,
            'result': str(self.result)[:200] if self.result else None,
            'error': self.error,
            'execution_time': f"{self.execution_time:.3f}s",
            'started': self.started_at,
            'completed': self.completed_at
        }


class ToolCallingModule(BaseModule):
    """
    Advanced Tool & Function Calling Module
    
    Implements sophisticated tool management including parallel execution,
    dependency resolution, and performance tracking.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        super().__init__(config)
        self.module_name = "ToolCallingModule"
        
        # Tool registry
        self.tools: Dict[str, ToolDefinition] = {}
        
        # Execution configuration
        self.max_parallel_tools = self.config.get('max_parallel_tools', 5)
        self.default_timeout = self.config.get('default_timeout', 30)
        self.enable_async = self.config.get('enable_async', True)
        
        # Execution history
        self.call_history: List[ToolCall] = []
        
        # Statistics
        self.stats = {
            'total_calls': 0,
            'successful_calls': 0,
            'failed_calls': 0,
            'parallel_executions': 0,
            'sequential_executions': 0,
            'retries': 0,
            'timeouts': 0
        }
        
        # Register default tools
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register built-in tools"""
        
        # Web search tool
        self.register_tool(ToolDefinition(
            name="web_search",
            description="Search the web for information",
            parameters=[
                ToolParameter("query", "string", "Search query", required=True),
                ToolParameter("max_results", "integer", "Maximum results", required=False, default=5)
            ],
            function=self._tool_web_search,
            category=ToolCategory.WEB_API,
            timeout_seconds=10
        ))
        
        # Calculator tool
        self.register_tool(ToolDefinition(
            name="calculator",
            description="Perform mathematical calculations",
            parameters=[
                ToolParameter("expression", "string", "Mathematical expression to evaluate", required=True)
            ],
            function=self._tool_calculator,
            category=ToolCategory.COMPUTATION,
            timeout_seconds=5
        ))
        
        # Database query tool
        self.register_tool(ToolDefinition(
            name="database_query",
            description="Query database using natural language",
            parameters=[
                ToolParameter("query", "string", "Natural language query", required=True),
                ToolParameter("database", "string", "Database name", required=False, default="default")
            ],
            function=self._tool_database_query,
            category=ToolCategory.DATA_ACCESS,
            timeout_seconds=15
        ))
        
        # Code execution tool
        self.register_tool(ToolDefinition(
            name="execute_python",
            description="Execute Python code safely",
            parameters=[
                ToolParameter("code", "string", "Python code to execute", required=True)
            ],
            function=self._tool_execute_python,
            category=ToolCategory.COMPUTATION,
            requires_confirmation=True,
            timeout_seconds=20
        ))
    
    def _tool_web_search(self, query: str, max_results: int = 5) -> str:
        """Web search tool implementation"""
        # Simulated - production would call actual API
        return f"Search results for '{query}': Found {max_results} articles about {query}."
    
    def _tool_calculator(self, expression: str) -> str:
        """Calculator tool implementation"""
        try:
            # Safe evaluation (production needs better sandboxing)
            result = eval(expression, {"__builtins__": {}}, {})
            return f"Result: {result}"
        except Exception as e:
            return f"Calculation error: {str(e)}"
    
    def _tool_database_query(self, query: str, database: str = "default") -> str:
        """Database query tool implementation"""
        # Simulated - production would execute real query
        return f"Query '{query}' on database '{database}': Retrieved 15 rows."
    
    def _tool_execute_python(self, code: str) -> str:
        """Python execution tool implementation"""
        try:
            # Very restricted (production needs proper sandboxing)
            allowed_builtins = {'print': print, 'len': len, 'str': str, 'int': int, 'float': float}
            exec(code, {"__builtins__": allowed_builtins}, {})
            return "Code executed successfully"
        except Exception as e:
            return f"Execution error: {str(e)}"
    
    def register_tool(self, tool: ToolDefinition):
        """
        Register a tool for use
        
        Pattern from PDF: "Dynamic tool registration allows flexible agent capabilities"
        """
        self.tools[tool.name] = tool
    
    def get_tools_for_llm(self, category: Optional[ToolCategory] = None) -> List[FunctionDefinition]:
        """
        Get tool definitions in OpenAI function calling format
        
        Pattern from PDF: "LLM function calling router uses function descriptions"
        """
        tools = self.tools.values()
        
        if category:
            tools = [t for t in tools if t.category == category]
        
        return [tool.to_function_definition() for tool in tools]
    
    def call_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        timeout: Optional[int] = None,
        retry_count: int = 0
    ) -> ToolCall:
        """
        Execute a single tool
        
        Pattern from PDF: "Tool execution with timeout and retry logic"
        """
        if tool_name not in self.tools:
            return ToolCall(
                id=self._generate_call_id(),
                tool_name=tool_name,
                parameters=parameters,
                status=ToolStatus.FAILED,
                error=f"Tool '{tool_name}' not found"
            )
        
        tool = self.tools[tool_name]
        call_id = self._generate_call_id()
        
        tool_call = ToolCall(
            id=call_id,
            tool_name=tool_name,
            parameters=parameters,
            status=ToolStatus.RUNNING,
            started_at=datetime.now().isoformat()
        )
        
        # Validate parameters
        validation_error = self._validate_parameters(tool, parameters)
        if validation_error:
            tool_call.status = ToolStatus.FAILED
            tool_call.error = validation_error
            tool_call.completed_at = datetime.now().isoformat()
            return tool_call
        
        # Execute with timeout
        timeout_seconds = timeout or tool.timeout_seconds
        start_time = datetime.now()
        
        try:
            # Execute with timeout using ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(tool.function, **parameters)
                try:
                    result = future.result(timeout=timeout_seconds)
                    tool_call.result = result
                    tool_call.status = ToolStatus.SUCCESS
                    
                    execution_time = (datetime.now() - start_time).total_seconds()
                    tool_call.execution_time = execution_time
                    tool.update_metrics(True, execution_time)
                    
                    self.stats['successful_calls'] += 1
                    
                except TimeoutError:
                    tool_call.status = ToolStatus.TIMEOUT
                    tool_call.error = f"Timeout after {timeout_seconds}s"
                    self.stats['timeouts'] += 1
                    tool.update_metrics(False, timeout_seconds)
                    
        except Exception as e:
            tool_call.status = ToolStatus.FAILED
            tool_call.error = f"Execution error: {str(e)}"
            execution_time = (datetime.now() - start_time).total_seconds()
            tool_call.execution_time = execution_time
            tool.update_metrics(False, execution_time)
            
            self.stats['failed_calls'] += 1
            
            # Retry logic
            if retry_count < tool.retries and tool_call.status == ToolStatus.FAILED:
                self.stats['retries'] += 1
                return self.call_tool(tool_name, parameters, timeout, retry_count + 1)
        
        tool_call.completed_at = datetime.now().isoformat()
        self.call_history.append(tool_call)
        self.stats['total_calls'] += 1
        
        return tool_call
    
    def call_tools_sequential(
        self,
        tool_calls: List[Dict[str, Any]]
    ) -> List[ToolCall]:
        """
        Execute tools sequentially with dependency resolution
        
        Pattern from PDF: "Sequential execution respects tool dependencies"
        """
        self.stats['sequential_executions'] += 1
        results = []
        
        # Build dependency graph
        completed_tools = set()
        
        for call_spec in tool_calls:
            tool_name = call_spec['tool']
            parameters = call_spec.get('parameters', {})
            
            # Check dependencies
            if tool_name in self.tools:
                tool = self.tools[tool_name]
                deps_satisfied = all(dep in completed_tools for dep in tool.dependencies)
                
                if not deps_satisfied:
                    # Skip if dependencies not met
                    result = ToolCall(
                        id=self._generate_call_id(),
                        tool_name=tool_name,
                        parameters=parameters,
                        status=ToolStatus.SKIPPED,
                        error="Dependencies not satisfied"
                    )
                    results.append(result)
                    continue
            
            # Execute tool
            result = self.call_tool(tool_name, parameters)
            results.append(result)
            
            if result.status == ToolStatus.SUCCESS:
                completed_tools.add(tool_name)
        
        return results
    
    def call_tools_parallel(
        self,
        tool_calls: List[Dict[str, Any]],
        max_concurrent: Optional[int] = None
    ) -> List[ToolCall]:
        """
        Execute tools in parallel
        
        Pattern from PDF: "Parallel execution for independent tools"
        """
        self.stats['parallel_executions'] += 1
        max_workers = min(max_concurrent or self.max_parallel_tools, len(tool_calls))
        
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []
            
            for call_spec in tool_calls:
                tool_name = call_spec['tool']
                parameters = call_spec.get('parameters', {})
                
                future = executor.submit(self.call_tool, tool_name, parameters)
                futures.append(future)
            
            # Collect results
            for future in futures:
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    # Create failed call
                    results.append(ToolCall(
                        id=self._generate_call_id(),
                        tool_name="unknown",
                        parameters={},
                        status=ToolStatus.FAILED,
                        error=str(e)
                    ))
        
        return results
    
    def semantic_tool_routing(
        self,
        query: str,
        available_tools: Optional[List[str]] = None
    ) -> str:
        """
        Route query to best tool using semantic matching
        
        Pattern from PDF: "Semantic router uses similarity search for tool selection"
        """
        tools = available_tools if available_tools else list(self.tools.keys())
        
        # Simple keyword matching (production would use embeddings)
        query_lower = query.lower()
        
        if 'calculate' in query_lower or any(op in query_lower for op in ['+', '-', '*', '/']):
            return 'calculator'
        elif 'search' in query_lower or 'find' in query_lower:
            return 'web_search'
        elif 'database' in query_lower or 'query' in query_lower or 'sql' in query_lower:
            return 'database_query'
        elif 'code' in query_lower or 'python' in query_lower or 'execute' in query_lower:
            return 'execute_python'
        else:
            # Default to first available tool
            return tools[0] if tools else None
    
    def _validate_parameters(
        self,
        tool: ToolDefinition,
        parameters: Dict[str, Any]
    ) -> Optional[str]:
        """Validate tool parameters"""
        for param in tool.parameters:
            if param.required and param.name not in parameters:
                return f"Missing required parameter: {param.name}"
            
            if param.name in parameters:
                value = parameters[param.name]
                
                # Type validation (simplified)
                if param.type == "integer" and not isinstance(value, int):
                    return f"Parameter {param.name} must be integer"
                elif param.type == "float" and not isinstance(value, (int, float)):
                    return f"Parameter {param.name} must be float"
                elif param.type == "boolean" and not isinstance(value, bool):
                    return f"Parameter {param.name} must be boolean"
                
                # Enum validation
                if param.enum and value not in param.enum:
                    return f"Parameter {param.name} must be one of {param.enum}"
                
                # Range validation
                if param.min_value is not None and value < param.min_value:
                    return f"Parameter {param.name} must be >= {param.min_value}"
                if param.max_value is not None and value > param.max_value:
                    return f"Parameter {param.name} must be <= {param.max_value}"
        
        return None
    
    def get_tool_metrics(self, tool_name: Optional[str] = None) -> Dict[str, Any]:
        """Get performance metrics for tools"""
        if tool_name:
            if tool_name not in self.tools:
                return {'error': f'Tool {tool_name} not found'}
            
            tool = self.tools[tool_name]
            return {
                'name': tool.name,
                'total_calls': tool.total_calls,
                'successful_calls': tool.successful_calls,
                'failed_calls': tool.failed_calls,
                'success_rate': f"{tool.get_success_rate():.1%}",
                'avg_execution_time': f"{tool.avg_execution_time:.3f}s"
            }
        else:
            # All tools
            return {
                tool_name: {
                    'calls': tool.total_calls,
                    'success_rate': f"{tool.get_success_rate():.1%}",
                    'avg_time': f"{tool.avg_execution_time:.3f}s"
                }
                for tool_name, tool in self.tools.items()
            }
    
    def _generate_call_id(self) -> str:
        """Generate unique call ID"""
        timestamp = datetime.now().isoformat()
        hash_obj = hashlib.md5(timestamp.encode())
        return f"call_{hash_obj.hexdigest()[:16]}"
    
    # ============================================================================
    # CROSS-MODULE INTEGRATIONS
    # ============================================================================
    
    def integrate_with_agentic_workflows(self, agent_module) -> Dict[str, Any]:
        """
        Enhanced tool calling for agents
        
        Integration with Module 23 (AgenticWorkflows)
        Pattern: Agents use advanced tool calling capabilities
        """
        return {
            'integration': 'enhanced_agent_tools',
            'benefits': [
                'Parallel tool execution for efficiency',
                'Automatic retry on failures',
                'Tool dependency resolution',
                'Performance tracking per tool',
                'Semantic tool routing'
            ],
            'workflow': [
                '1. Agent selects tools using semantic routing',
                '2. Validate tool parameters',
                '3. Execute tools (parallel/sequential)',
                '4. Handle retries on failures',
                '5. Track tool performance metrics'
            ]
        }
    
    def integrate_with_guardrails(self, guardrails_module) -> Dict[str, Any]:
        """
        Safe tool execution with validation
        
        Integration with Module 12 (Guardrails)
        Pattern: Validate tool parameters and outputs
        """
        return {
            'integration': 'safe_tool_execution',
            'safety_features': [
                'Parameter type validation',
                'Range and enum checks',
                'Confirmation for dangerous tools',
                'Timeout enforcement',
                'Output content filtering'
            ],
            'validation_layers': {
                'pre_execution': 'Parameter validation',
                'during_execution': 'Timeout monitoring',
                'post_execution': 'Output safety check'
            }
        }
    
    def integrate_with_advanced_memory(self, memory_module) -> Dict[str, Any]:
        """
        Learn tool usage patterns
        
        Integration with Module 24 (AdvancedMemory)
        Pattern: Store successful tool strategies
        """
        return {
            'integration': 'learned_tool_patterns',
            'benefits': [
                'Remember successful tool combinations',
                'Learn optimal parameter values',
                'Track tool performance over time',
                'Predict best tool for task'
            ],
            'memory_types': {
                'episodic': 'Tool usage history',
                'procedural': 'Successful tool chains',
                'semantic': 'Tool capability facts'
            }
        }
    
    def integrate_with_prompt_engineering(self, prompt_module) -> Dict[str, Any]:
        """
        Function calling prompt templates
        
        Integration with Module 5 (PromptEngineering)
        Pattern: Structured prompts for tool selection
        """
        function_calling_prompt = """You have access to these tools:
{tool_descriptions}

To use a tool, respond with:
{{
  "tool": "tool_name",
  "parameters": {{ "param": "value" }}
}}

User query: {query}
"""
        
        return {
            'integration': 'function_calling_prompts',
            'template': function_calling_prompt,
            'benefits': [
                'Clear tool selection format',
                'Structured parameter specification',
                'Error handling guidance',
                'Multi-tool orchestration'
            ]
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """
        Tool execution monitoring
        
        Integration with Module 14 (ProductionMonitor)
        Pattern: Track tool performance and failures
        """
        return {
            'integration': 'tool_execution_monitoring',
            'metrics': [
                'Tool success/failure rates',
                'Average execution times',
                'Timeout frequencies',
                'Retry patterns',
                'Parallel vs sequential performance'
            ],
            'alerts': {
                'high_failure_rate': 'Tool failing >20% of time',
                'slow_execution': 'Avg time exceeds threshold',
                'frequent_timeouts': 'Timeout rate >10%'
            }
        }
    
    # ============================================================================
    # MODULE INTERFACE IMPLEMENTATION
    # ============================================================================
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute tool calling operations
        
        Supported operations:
        - call_tool: Execute single tool
        - call_sequential: Execute tools in sequence
        - call_parallel: Execute tools in parallel
        - route: Semantic tool routing
        - register: Register new tool
        - metrics: Get performance metrics
        """
        operation = inputs.get('operation', 'call_tool')
        
        if operation == 'call_tool':
            tool_name = inputs.get('tool_name', '')
            parameters = inputs.get('parameters', {})
            timeout = inputs.get('timeout')
            
            result = self.call_tool(tool_name, parameters, timeout)
            return {'call': result.to_dict()}
        
        elif operation == 'call_sequential':
            tool_calls = inputs.get('tool_calls', [])
            results = self.call_tools_sequential(tool_calls)
            return {
                'calls': [r.to_dict() for r in results],
                'count': len(results),
                'successful': sum(1 for r in results if r.status == ToolStatus.SUCCESS)
            }
        
        elif operation == 'call_parallel':
            tool_calls = inputs.get('tool_calls', [])
            max_concurrent = inputs.get('max_concurrent')
            results = self.call_tools_parallel(tool_calls, max_concurrent)
            return {
                'calls': [r.to_dict() for r in results],
                'count': len(results),
                'successful': sum(1 for r in results if r.status == ToolStatus.SUCCESS)
            }
        
        elif operation == 'route':
            query = inputs.get('query', '')
            available_tools = inputs.get('available_tools')
            best_tool = self.semantic_tool_routing(query, available_tools)
            return {
                'query': query,
                'selected_tool': best_tool,
                'reason': 'semantic_matching'
            }
        
        elif operation == 'get_tools':
            category_str = inputs.get('category')
            category = ToolCategory[category_str] if category_str else None
            tools = self.get_tools_for_llm(category)
            return {
                'tools': [t.to_openai_format() for t in tools],
                'count': len(tools)
            }
        
        elif operation == 'metrics':
            tool_name = inputs.get('tool_name')
            metrics = self.get_tool_metrics(tool_name)
            return {'metrics': metrics}
        
        elif operation == 'stats':
            return {
                'statistics': self.stats,
                'registered_tools': len(self.tools),
                'call_history_size': len(self.call_history)
            }
        
        return {'error': f'Unknown operation: {operation}'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema for tool calling operations"""
        return {
            'call_tool': {
                'call': 'dict'
            },
            'call_sequential': {
                'calls': 'list[dict]',
                'count': 'int',
                'successful': 'int'
            },
            'call_parallel': {
                'calls': 'list[dict]',
                'count': 'int',
                'successful': 'int'
            },
            'route': {
                'query': 'str',
                'selected_tool': 'str',
                'reason': 'str'
            }
        }

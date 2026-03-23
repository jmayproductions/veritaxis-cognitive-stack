"""
Core Tool Execution Module

Tool/function calling orchestration for LLM agents.
"""

from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time
import json

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for tool_execution"""
            def __init__(self):
                pass


class ExecutionMode(Enum):
    """Tool execution modes"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    CONDITIONAL = "conditional"
    RETRY = "retry"


@dataclass
class ToolSchema:
    """Schema definition for a tool"""
    name: str
    description: str
    parameters: Dict[str, Any]
    required_params: List[str] = field(default_factory=list)
    return_type: str = "string"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format"""
        return {
            'name': self.name,
            'description': self.description,
            'parameters': self.parameters,
            'required': self.required_params,
            'return_type': self.return_type
        }


@dataclass
class Tool:
    """Tool definition with execution function"""
    tool_id: str
    name: str
    description: str
    function: Callable
    schema: ToolSchema
    category: str = "general"
    enabled: bool = True
    
    # Tracking
    execution_count: int = 0
    success_count: int = 0
    error_count: int = 0
    total_execution_time: float = 0.0
    
    def execute(self, **kwargs) -> Any:
        """Execute tool with parameters"""
        start_time = time.time()
        
        try:
            result = self.function(**kwargs)
            self.execution_count += 1
            self.success_count += 1
            self.total_execution_time += time.time() - start_time
            return result
        except Exception as e:
            self.execution_count += 1
            self.error_count += 1
            self.total_execution_time += time.time() - start_time
            raise e


@dataclass
class ToolCall:
    """Request to call a tool"""
    call_id: str
    tool_name: str
    parameters: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolResult:
    """Result from tool execution"""
    call_id: str
    tool_name: str
    success: bool
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class ToolExecutionModule(BaseModule):
    """
    Tool execution and function calling framework.
    
    Features:
    - Dynamic tool registration and discovery
    - Schema-based parameter validation
    - Multiple execution modes (sequential, parallel, conditional)
    - Error handling and retry logic
    - Execution tracking and analytics
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.tools: Dict[str, Tool] = {}
        self.tool_calls: List[ToolCall] = []
        self.tool_results: List[ToolResult] = []
        
        # Configuration
        self.default_mode = ExecutionMode[config.get('default_mode', 'SEQUENTIAL')] if config else ExecutionMode.SEQUENTIAL
        self.max_retries = config.get('max_retries', 3) if config else 3
        self.timeout = config.get('timeout', 30.0) if config else 30.0
        
        # Statistics
        self.stats = {
            'total_tool_calls': 0,
            'successful_calls': 0,
            'failed_calls': 0,
            'total_execution_time': 0.0,
            'by_tool': {},
            'by_category': {}
        }
        
        # Register default tools
        self._register_default_tools()
    
    def _register_default_tools(self) -> None:
        """Register commonly used tools"""
        # Calculator tool
        self.register_tool(
            tool_id='calculator',
            name='calculator',
            description='Evaluate mathematical expressions',
            function=lambda expression: eval(expression),  # Note: Use safer eval in production
            parameters={
                'expression': {'type': 'string', 'description': 'Math expression to evaluate'}
            },
            required_params=['expression'],
            category='math'
        )
        
        # String manipulation tool
        self.register_tool(
            tool_id='string_transform',
            name='string_transform',
            description='Transform string (upper, lower, reverse)',
            function=lambda text, operation: {
                'upper': text.upper(),
                'lower': text.lower(),
                'reverse': text[::-1]
            }.get(operation, text),
            parameters={
                'text': {'type': 'string', 'description': 'Text to transform'},
                'operation': {'type': 'string', 'description': 'Operation: upper, lower, reverse'}
            },
            required_params=['text', 'operation'],
            category='text'
        )
    
    def register_tool(
        self,
        tool_id: str,
        name: str,
        description: str,
        function: Callable,
        parameters: Dict[str, Any],
        required_params: Optional[List[str]] = None,
        category: str = "general",
        return_type: str = "string"
    ) -> Tool:
        """Register a new tool"""
        schema = ToolSchema(
            name=name,
            description=description,
            parameters=parameters,
            required_params=required_params or [],
            return_type=return_type
        )
        
        tool = Tool(
            tool_id=tool_id,
            name=name,
            description=description,
            function=function,
            schema=schema,
            category=category
        )
        
        self.tools[tool_id] = tool
        return tool
    
    def call_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        retry_on_error: bool = True
    ) -> ToolResult:
        """Execute a single tool call"""
        call_id = f"call_{tool_name}_{int(time.time() * 1000)}"
        
        # Create tool call record
        tool_call = ToolCall(
            call_id=call_id,
            tool_name=tool_name,
            parameters=parameters
        )
        self.tool_calls.append(tool_call)
        
        # Find tool
        tool = None
        for t in self.tools.values():
            if t.name == tool_name:
                tool = t
                break
        
        if not tool:
            result = ToolResult(
                call_id=call_id,
                tool_name=tool_name,
                success=False,
                error=f"Tool {tool_name} not found"
            )
            self.tool_results.append(result)
            self._update_stats(result, None)
            return result
        
        # Check if tool is enabled
        if not tool.enabled:
            result = ToolResult(
                call_id=call_id,
                tool_name=tool_name,
                success=False,
                error=f"Tool {tool_name} is disabled"
            )
            self.tool_results.append(result)
            self._update_stats(result, tool.category)
            return result
        
        # Validate parameters
        validation_error = self._validate_parameters(tool.schema, parameters)
        if validation_error:
            result = ToolResult(
                call_id=call_id,
                tool_name=tool_name,
                success=False,
                error=validation_error
            )
            self.tool_results.append(result)
            self._update_stats(result, tool.category)
            return result
        
        # Execute with retry logic
        retries = 0
        last_error = None
        
        while retries <= (self.max_retries if retry_on_error else 0):
            start_time = time.time()
            
            try:
                result_value = tool.execute(**parameters)
                execution_time = time.time() - start_time
                
                result = ToolResult(
                    call_id=call_id,
                    tool_name=tool_name,
                    success=True,
                    result=result_value,
                    execution_time=execution_time
                )
                
                self.tool_results.append(result)
                self._update_stats(result, tool.category)
                return result
            
            except Exception as e:
                last_error = str(e)
                retries += 1
                
                if retries > self.max_retries:
                    execution_time = time.time() - start_time
                    
                    result = ToolResult(
                        call_id=call_id,
                        tool_name=tool_name,
                        success=False,
                        error=last_error,
                        execution_time=execution_time
                    )
                    
                    self.tool_results.append(result)
                    self._update_stats(result, tool.category)
                    return result
        
        # Should not reach here
        return ToolResult(
            call_id=call_id,
            tool_name=tool_name,
            success=False,
            error="Unknown error"
        )
    
    def call_multiple_tools(
        self,
        tool_calls: List[Dict[str, Any]],
        mode: Optional[ExecutionMode] = None
    ) -> List[ToolResult]:
        """Execute multiple tool calls"""
        mode = mode or self.default_mode
        results = []
        
        if mode == ExecutionMode.SEQUENTIAL:
            # Execute one by one
            for call in tool_calls:
                result = self.call_tool(
                    call['tool_name'],
                    call.get('parameters', {})
                )
                results.append(result)
        
        elif mode == ExecutionMode.PARALLEL:
            # Execute all (simplified - real parallel would use threading/async)
            for call in tool_calls:
                result = self.call_tool(
                    call['tool_name'],
                    call.get('parameters', {})
                )
                results.append(result)
        
        elif mode == ExecutionMode.CONDITIONAL:
            # Execute based on previous results
            for call in tool_calls:
                # Check if should execute based on previous results
                condition = call.get('condition')
                should_execute = True
                
                if condition and results:
                    # Simple condition check
                    last_result = results[-1]
                    should_execute = last_result.success
                
                if should_execute:
                    result = self.call_tool(
                        call['tool_name'],
                        call.get('parameters', {})
                    )
                    results.append(result)
        
        return results
    
    def _validate_parameters(
        self,
        schema: ToolSchema,
        parameters: Dict[str, Any]
    ) -> Optional[str]:
        """Validate tool parameters against schema"""
        # Check required parameters
        for param in schema.required_params:
            if param not in parameters:
                return f"Missing required parameter: {param}"
        
        # Check parameter types (simplified)
        for param_name, param_value in parameters.items():
            if param_name in schema.parameters:
                expected_type = schema.parameters[param_name].get('type')
                
                # Basic type checking
                if expected_type == 'string' and not isinstance(param_value, str):
                    return f"Parameter {param_name} should be string"
                elif expected_type == 'number' and not isinstance(param_value, (int, float)):
                    return f"Parameter {param_name} should be number"
                elif expected_type == 'boolean' and not isinstance(param_value, bool):
                    return f"Parameter {param_name} should be boolean"
        
        return None
    
    def _update_stats(self, result: ToolResult, category: Optional[str]) -> None:
        """Update statistics"""
        self.stats['total_tool_calls'] += 1
        
        if result.success:
            self.stats['successful_calls'] += 1
        else:
            self.stats['failed_calls'] += 1
        
        self.stats['total_execution_time'] += result.execution_time
        
        # By tool
        if result.tool_name not in self.stats['by_tool']:
            self.stats['by_tool'][result.tool_name] = {
                'total': 0,
                'successful': 0,
                'failed': 0
            }
        
        self.stats['by_tool'][result.tool_name]['total'] += 1
        if result.success:
            self.stats['by_tool'][result.tool_name]['successful'] += 1
        else:
            self.stats['by_tool'][result.tool_name]['failed'] += 1
        
        # By category
        if category:
            if category not in self.stats['by_category']:
                self.stats['by_category'][category] = {
                    'total': 0,
                    'successful': 0,
                    'failed': 0
                }
            
            self.stats['by_category'][category]['total'] += 1
            if result.success:
                self.stats['by_category'][category]['successful'] += 1
            else:
                self.stats['by_category'][category]['failed'] += 1
    
    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """Get schemas for all tools"""
        return [tool.schema.to_dict() for tool in self.tools.values() if tool.enabled]
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tool framework"""
        action = inputs.get('action', 'call_tool')
        
        if action == 'call_tool':
            tool_name = inputs.get('tool_name')
            parameters = inputs.get('parameters', {})
            
            result = self.call_tool(tool_name, parameters)
            return {'result': result}
        
        elif action == 'call_multiple':
            tool_calls = inputs.get('tool_calls', [])
            mode = inputs.get('mode')
            
            results = self.call_multiple_tools(tool_calls, mode)
            return {'results': results}
        
        elif action == 'get_schemas':
            schemas = self.get_tool_schemas()
            return {'schemas': schemas}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'result': 'ToolResult',
            'results': 'List[ToolResult]',
            'schemas': 'List[Dict[str, Any]]',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_agentic_workflows(self, agentic_module) -> Dict[str, Any]:
        """Integration with Agentic Workflows"""
        return {
            'provide_agent_tools': lambda agent_id: self.get_tool_schemas(),
            'execute_agent_action': lambda tool_name, params: self.call_tool(tool_name, params),
            'track_agent_tool_usage': lambda agent_id: [
                r for r in self.tool_results
                if r.metadata.get('agent_id') == agent_id
            ],
            'register_agent_specific_tools': lambda agent_id, tools: [
                self.register_tool(**tool) for tool in tools
            ]
        }
    
    def integrate_with_callback_events(self, callback_module) -> Dict[str, Any]:
        """Integration with Callback & Event System"""
        return {
            'on_tool_call': lambda tool_name, params: callback_module.on_tool_start(
                tool_name,
                str(params)
            ),
            'on_tool_result': lambda result: callback_module.on_tool_end(
                result.tool_name,
                str(result.result)
            ),
            'stream_tool_execution': lambda: callback_module.create_event_stream(
                'tool_execution_stream'
            ),
            'emit_tool_events': lambda call_id: callback_module.emit_event(
                callback_module.EventType.TOOL_START,
                {'call_id': call_id}
            )
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_tool_execution': lambda tool_name: observability_module.create_trace(
                f"tool_{tool_name}",
                metadata={'type': 'tool_execution'}
            ),
            'log_tool_calls': lambda result: observability_module.log_event({
                'event_type': 'tool_executed',
                'tool_name': result.tool_name,
                'success': result.success
            }),
            'track_tool_metrics': lambda: observability_module.record_metrics({
                'total_tool_calls': self.stats['total_tool_calls'],
                'tool_success_rate': self.stats['successful_calls'] / max(self.stats['total_tool_calls'], 1)
            }),
            'alert_on_tool_failure': lambda result: observability_module.create_alert(
                f"Tool {result.tool_name} failed: {result.error}"
            ) if not result.success else None
        }
    
    def integrate_with_guardrails(self, guardrails_module) -> Dict[str, Any]:
        """Integration with Guardrails Module"""
        return {
            'validate_tool_input': lambda tool_name, params: guardrails_module.validate_input(
                params
            ),
            'sanitize_tool_output': lambda result: guardrails_module.sanitize_output(
                result.result
            ),
            'check_tool_safety': lambda tool_name: guardrails_module.check_safety(
                f"Executing tool: {tool_name}"
            ),
            'apply_output_constraints': lambda result, constraints: guardrails_module.apply_constraints(
                result.result,
                constraints
            )
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """Integration with Production Monitor"""
        return {
            'monitor_tool_health': lambda tool_name: monitor_module.track_metric(
                f"tool_{tool_name}_health",
                self.tools[tool_name].success_count / max(self.tools[tool_name].execution_count, 1)
            ) if tool_name in self.tools else None,
            'track_tool_latency': lambda result: monitor_module.track_metric(
                f"tool_{result.tool_name}_latency",
                result.execution_time
            ),
            'alert_on_repeated_failures': lambda tool_name, threshold: monitor_module.create_alert(
                f"Tool {tool_name} failure rate exceeded threshold"
            ) if tool_name in self.stats['by_tool'] and 
                self.stats['by_tool'][tool_name]['failed'] > threshold else None,
            'track_tool_usage_trends': lambda: monitor_module.analyze_trends(
                self.stats['by_tool']
            )
        }

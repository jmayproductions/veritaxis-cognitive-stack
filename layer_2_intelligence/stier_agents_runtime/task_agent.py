# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Task Agent
# ═══════════════════════════════════════════════════════════════════════════════
# Task-oriented agent with tool calling capabilities.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseAgent,
    AgentConfig,
    AgentAction,
    BaseTool,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreAgentError,
)
from ..providers import BaseProvider, ChatRequest, ChatResponse, Message, ToolCall


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class TaskStep:
    """A step in task execution."""
    step_number: int
    action: str
    tool_name: Optional[str] = None
    tool_input: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class TaskAgentConfig(AgentConfig):
    """Configuration for task agent."""
    system_prompt: str = """You are a task-oriented AI assistant with access to tools.

When you need to use a tool, respond with a function call.
After getting tool results, synthesize them into a helpful response.

Always think step by step and use tools when they would be helpful."""
    
    max_tool_calls: int = 10
    temperature: float = 0.3  # Lower for more deterministic tool use
    tool_choice: str = "auto"  # auto, none, required


# ═══════════════════════════════════════════════════════════════════════════════
# TASK AGENT
# ═══════════════════════════════════════════════════════════════════════════════

class TaskAgent(BaseAgent):
    """
    Task-oriented agent with tool calling.
    
    Features:
    - Automatic tool selection and execution
    - Multi-step task completion
    - Tool result synthesis
    - Error recovery
    
    Example:
        agent = TaskAgent(
            provider=provider,
            tools=[CalculatorTool(), WebSearchTool()]
        )
        
        async with agent.lifecycle() as a:
            result = await a.execute_task(
                "What is 25% of 1500, and what's the current weather in NYC?"
            )
    """
    
    MODULE_NAME: ClassVar[str] = "TaskAgent"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"agent", "task", "tool_calling"}
    
    def __init__(
        self,
        provider: BaseProvider,
        tools: Optional[List[BaseTool]] = None,
        config: Optional[TaskAgentConfig] = None,
        **kwargs,
    ):
        """
        Initialize the task agent.
        
        Args:
            provider: LLM provider for generation
            tools: List of available tools
            config: Agent configuration
            **kwargs: Additional BaseAgent arguments
        """
        agent_config = config or TaskAgentConfig()
        super().__init__(config=agent_config, **kwargs)
        
        self._provider = provider
        self._task_config = agent_config
        self._tools_list = tools or []
        self._task_steps: List[TaskStep] = []
        
        # Register tools
        for tool in self._tools_list:
            self.register_tool(tool)
    
    @property
    def task_steps(self) -> List[TaskStep]:
        """Get the steps taken in the current task."""
        return self._task_steps.copy()
    
    def reset_task(self) -> None:
        """Reset task state for a new task."""
        self._task_steps.clear()
    
    async def execute_task(
        self,
        task: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Result[str, Exception]:
        """
        Execute a task using available tools.
        
        Args:
            task: Task description
            context: Optional additional context
            
        Returns:
            Result containing the final response or error
        """
        self.reset_task()
        
        messages: List[Message] = [
            Message(role="system", content=self._task_config.system_prompt),
            Message(role="user", content=task),
        ]
        
        tool_call_count = 0
        
        while tool_call_count < self._task_config.max_tool_calls:
            try:
                # Build tool schemas for the provider
                tools_schema = self._build_tools_schema()
                
                # Create request
                request = ChatRequest(
                    messages=messages,
                    model=self._task_config.default_model,
                    temperature=self._task_config.temperature,
                    tools=tools_schema if tools_schema else None,
                )
                
                # Get response
                result = await self._provider.chat(request)
                
                if result.is_err():
                    return Err(result.error)
                
                response = result.value
                
                # Check for tool calls
                if response.tool_calls:
                    # Execute tools
                    tool_results = await self._execute_tool_calls(response.tool_calls)
                    
                    # Add assistant message with tool calls
                    messages.append(Message(
                        role="assistant",
                        content=response.content or "",
                        tool_calls=[
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.name,
                                    "arguments": json.dumps(tc.arguments),
                                },
                            }
                            for tc in response.tool_calls
                        ],
                    ))
                    
                    # Add tool results
                    for tc, tr in zip(response.tool_calls, tool_results):
                        messages.append(Message(
                            role="tool",
                            content=json.dumps(tr) if isinstance(tr, dict) else str(tr),
                            tool_call_id=tc.id,
                        ))
                    
                    tool_call_count += len(response.tool_calls)
                    continue
                
                # No tool calls - we have a final response
                return Ok(response.content)
                
            except Exception as e:
                return Err(CoreAgentError(f"Task execution failed: {e}", cause=e))
        
        # Max tool calls reached
        return Err(CoreAgentError(
            f"Max tool calls ({self._task_config.max_tool_calls}) exceeded"
        ))
    
    def _build_tools_schema(self) -> Optional[List[Dict[str, Any]]]:
        """Build OpenAI-style tools schema."""
        if not self._tools:
            return None
        
        schemas = []
        for name, tool in self._tools.items():
            schemas.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": tool.schema.description,
                    "parameters": {
                        "type": "object",
                        "properties": {
                            param.name: {
                                "type": param.type,
                                "description": param.description,
                            }
                            for param in tool.schema.parameters
                        },
                        "required": [
                            param.name for param in tool.schema.parameters
                            if param.required
                        ],
                    },
                },
            })
        
        return schemas
    
    async def _execute_tool_calls(
        self,
        tool_calls: List[ToolCall],
    ) -> List[Any]:
        """Execute a list of tool calls."""
        results = []
        
        for tc in tool_calls:
            step = TaskStep(
                step_number=len(self._task_steps) + 1,
                action="tool_call",
                tool_name=tc.name,
                tool_input=tc.arguments,
            )
            
            try:
                result = await self.call_tool(tc.name, tc.arguments)
                
                if result.is_ok():
                    step.result = result.value
                    results.append(result.value)
                else:
                    step.error = str(result.error)
                    results.append({"error": str(result.error)})
                    
            except Exception as e:
                step.error = str(e)
                results.append({"error": str(e)})
            
            self._task_steps.append(step)
        
        return results
    
    # ═══════════════════════════════════════════════════════════════════════════
    # BASE AGENT IMPLEMENTATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _decide_action(self, context: ExecutionContext) -> AgentAction:
        """Decide next action based on context."""
        task = context.inputs.get("task", "")
        return AgentAction(
            action_type="execute_task",
            parameters={"task": task},
        )
    
    async def _execute_action(
        self,
        action: AgentAction,
        context: ExecutionContext,
    ) -> Result[Dict[str, Any], Exception]:
        """Execute an action."""
        if action.action_type == "execute_task":
            task = action.parameters.get("task", "")
            result = await self.execute_task(task)
            
            if result.is_ok():
                return Ok({
                    "response": result.value,
                    "steps": [
                        {
                            "step": s.step_number,
                            "tool": s.tool_name,
                            "input": s.tool_input,
                            "result": s.result,
                            "error": s.error,
                        }
                        for s in self._task_steps
                    ],
                })
            return Err(result.error)
        
        return Err(CoreAgentError(f"Unknown action type: {action.action_type}"))
    
    async def _on_initialize(self) -> None:
        """Initialize provider and tools."""
        if hasattr(self._provider, 'initialize'):
            await self._provider.initialize()
        
        for tool in self._tools.values():
            if hasattr(tool, 'initialize'):
                await tool.initialize()
    
    async def _on_shutdown(self) -> None:
        """Clean up."""
        if hasattr(self._provider, 'shutdown'):
            await self._provider.shutdown()
        
        for tool in self._tools.values():
            if hasattr(tool, 'shutdown'):
                await tool.shutdown()

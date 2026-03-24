# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Base Agent
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation class for ALL agent implementations. Supports goals, tools, memory,
# and multi-step reasoning with full observability.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import logging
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

from .base_module import BaseModule, ModuleStatus
from .protocols import Agent, Tool, MemoryStore, LLMProvider
from .types import Result, Ok, Err, ExecutionContext, ConfidenceEnvelope
from .exceptions import AgentError, AgentExecutionError, AgentTimeoutError, ErrorCode

# ═══════════════════════════════════════════════════════════════════════════════
# TYPE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

T = TypeVar('T')


class AgentStatus(Enum):
    """Agent execution status."""
    IDLE = auto()
    THINKING = auto()
    PLANNING = auto()
    ACTING = auto()
    TOOL_CALLING = auto()
    WAITING = auto()
    REFLECTING = auto()
    COMPLETE = auto()
    ERROR = auto()


class ActionType(Enum):
    """Types of actions an agent can take."""
    THINK = "think"
    SPEAK = "speak"
    TOOL_CALL = "tool_call"
    DELEGATE = "delegate"
    COMPLETE = "complete"
    ERROR = "error"


@dataclass
class AgentGoal:
    """Represents a goal for the agent to achieve."""
    goal_id: str
    description: str
    priority: int = 1
    deadline: Optional[datetime] = None
    completed: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentAction:
    """Represents an action taken by the agent."""
    action_id: str
    action_type: ActionType
    content: Any
    reasoning: Optional[str] = None
    confidence: float = 1.0
    tool_name: Optional[str] = None
    tool_args: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    duration_ms: float = 0.0


@dataclass
class AgentStep:
    """Represents a complete step in agent execution."""
    step_number: int
    action: AgentAction
    result: Optional[Any] = None
    error: Optional[str] = None
    observations: List[str] = field(default_factory=list)


@dataclass
class AgentState:
    """Complete state of an agent at any point in time."""
    agent_id: str
    status: AgentStatus
    current_goal: Optional[AgentGoal] = None
    goals: List[AgentGoal] = field(default_factory=list)
    steps: List[AgentStep] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    token_budget: int = 100000
    tokens_used: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    @property
    def remaining_tokens(self) -> int:
        """Calculate remaining token budget."""
        return max(0, self.token_budget - self.tokens_used)
    
    @property
    def step_count(self) -> int:
        """Get the number of steps taken."""
        return len(self.steps)


@dataclass
class AgentConfig:
    """Configuration for an agent instance."""
    name: str = "Agent"
    role: str = "general"
    system_prompt: Optional[str] = None
    max_steps: int = 50
    max_tokens: int = 100000
    timeout_seconds: float = 300.0
    temperature: float = 0.7
    reflection_enabled: bool = True
    tool_confirmation: bool = False
    allowed_tools: Optional[List[str]] = None
    forbidden_tools: Optional[List[str]] = None


# ═══════════════════════════════════════════════════════════════════════════════
# BASE AGENT IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

class BaseAgent(BaseModule[str, str], Generic[T]):
    """
    Foundation base class for all mayskull.core agents.
    
    Provides:
    - Goal management
    - Tool integration
    - Memory access
    - Multi-step reasoning loop
    - Reflection and self-correction
    - Full observability
    
    Subclasses must implement:
    - _decide_action: Decide what action to take
    - _execute_action: Execute the decided action
    
    Example:
        class ChatAgent(BaseAgent):
            async def _decide_action(self, state, context):
                # Decide based on goal and history
                return AgentAction(action_type=ActionType.SPEAK, ...)
                
            async def _execute_action(self, action, state, context):
                # Execute the action
                return "Response text"
    """
    
    MODULE_NAME: ClassVar[str] = "BaseAgent"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"agent", "reasoning"}
    
    def __init__(
        self,
        agent_config: Optional[AgentConfig] = None,
        llm_provider: Optional[LLMProvider] = None,
        tools: Optional[List[Tool]] = None,
        memory: Optional[MemoryStore] = None,
        **kwargs,
    ):
        """
        Initialize the agent.
        
        Args:
            agent_config: Agent configuration
            llm_provider: LLM provider for reasoning
            tools: Available tools for the agent
            memory: Memory store for context
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._agent_config = agent_config or AgentConfig()
        self._llm_provider = llm_provider
        self._tools: Dict[str, Tool] = {t.name: t for t in (tools or [])}
        self._memory = memory
        
        # Agent state
        self._state = AgentState(
            agent_id=self.module_id,
            status=AgentStatus.IDLE,
            token_budget=self._agent_config.max_tokens,
        )
        
        # Step hooks
        self._pre_step_hooks: List[Callable[[AgentState], None]] = []
        self._post_step_hooks: List[Callable[[AgentState, AgentStep], None]] = []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROPERTIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def state(self) -> AgentState:
        """Get the current agent state."""
        return self._state
    
    @property
    def agent_config(self) -> AgentConfig:
        """Get the agent configuration."""
        return self._agent_config
    
    @property
    def available_tools(self) -> List[str]:
        """Get list of available tool names."""
        allowed = set(self._tools.keys())
        if self._agent_config.allowed_tools:
            allowed &= set(self._agent_config.allowed_tools)
        if self._agent_config.forbidden_tools:
            allowed -= set(self._agent_config.forbidden_tools)
        return list(allowed)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # GOAL MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_goal(self, description: str, priority: int = 1, **metadata) -> AgentGoal:
        """
        Add a goal for the agent to achieve.
        
        Args:
            description: Goal description
            priority: Priority level (lower = higher priority)
            **metadata: Additional goal metadata
            
        Returns:
            The created goal
        """
        goal = AgentGoal(
            goal_id=str(uuid.uuid4()),
            description=description,
            priority=priority,
            metadata=metadata,
        )
        self._state.goals.append(goal)
        self._state.goals.sort(key=lambda g: g.priority)
        
        if self._state.current_goal is None:
            self._state.current_goal = goal
            
        return goal
    
    def complete_goal(self, goal_id: str) -> bool:
        """
        Mark a goal as completed.
        
        Args:
            goal_id: The goal ID to complete
            
        Returns:
            True if the goal was found and marked complete
        """
        for goal in self._state.goals:
            if goal.goal_id == goal_id:
                goal.completed = True
                if self._state.current_goal and self._state.current_goal.goal_id == goal_id:
                    # Move to next incomplete goal
                    self._state.current_goal = next(
                        (g for g in self._state.goals if not g.completed),
                        None
                    )
                return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TOOL MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════
    
    def register_tool(self, tool: Tool) -> None:
        """Register a tool for the agent to use."""
        self._tools[tool.name] = tool
        self._logger.debug(f"Registered tool: {tool.name}")
    
    def unregister_tool(self, tool_name: str) -> bool:
        """Unregister a tool."""
        if tool_name in self._tools:
            del self._tools[tool_name]
            return True
        return False
    
    async def call_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        context: ExecutionContext,
    ) -> Result[Any, Exception]:
        """
        Call a registered tool.
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments
            context: Execution context
            
        Returns:
            Result containing the tool output or an error
        """
        if tool_name not in self._tools:
            return Err(AgentError(
                f"Tool '{tool_name}' not found",
                error_code=ErrorCode.AGENT_TOOL_ERROR,
            ))
        
        if tool_name not in self.available_tools:
            return Err(AgentError(
                f"Tool '{tool_name}' is not allowed for this agent",
                error_code=ErrorCode.AGENT_PERMISSION_DENIED,
            ))
        
        tool = self._tools[tool_name]
        
        try:
            result = await tool.execute(arguments)
            return Ok(result)
        except Exception as e:
            return Err(AgentError(
                f"Tool '{tool_name}' execution failed: {e}",
                error_code=ErrorCode.AGENT_TOOL_ERROR,
                cause=e,
            ))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MAIN EXECUTION LOOP
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute(
        self,
        input: str,
        context: ExecutionContext,
    ) -> Result[str, Exception]:
        """
        Execute the agent's main reasoning loop.
        
        Args:
            input: The input task or query
            context: Execution context
            
        Returns:
            Result containing the final response or an error
        """
        # Reset state for new execution
        self._state.status = AgentStatus.THINKING
        self._state.steps = []
        self._state.updated_at = datetime.utcnow()
        
        # Add input as initial goal if no goals
        if not self._state.goals:
            self.add_goal(input)
        
        try:
            # Main agent loop
            final_response = await self._run_agent_loop(input, context)
            self._state.status = AgentStatus.COMPLETE
            return Ok(final_response)
            
        except asyncio.TimeoutError:
            self._state.status = AgentStatus.ERROR
            return Err(AgentTimeoutError(
                f"Agent execution timed out after {self._agent_config.timeout_seconds}s"
            ))
            
        except Exception as e:
            self._state.status = AgentStatus.ERROR
            return Err(AgentExecutionError(f"Agent execution failed: {e}", cause=e))
    
    async def _run_agent_loop(
        self,
        input: str,
        context: ExecutionContext,
    ) -> str:
        """
        Run the main agent reasoning loop.
        
        Args:
            input: The input task
            context: Execution context
            
        Returns:
            The final response string
        """
        max_steps = self._agent_config.max_steps
        timeout = self._agent_config.timeout_seconds
        
        async with asyncio.timeout(timeout):
            for step_number in range(1, max_steps + 1):
                # Check resource limits
                if self._state.remaining_tokens <= 0:
                    self._logger.warning("Token budget exhausted")
                    break
                
                # Pre-step hooks
                for hook in self._pre_step_hooks:
                    hook(self._state)
                
                # Decide on action
                self._state.status = AgentStatus.THINKING
                action = await self._decide_action(self._state, context)
                
                # Execute action
                self._state.status = AgentStatus.ACTING
                step_result, observations = await self._execute_step(action, context)
                
                # Record step
                step = AgentStep(
                    step_number=step_number,
                    action=action,
                    result=step_result,
                    observations=observations,
                )
                self._state.steps.append(step)
                self._state.updated_at = datetime.utcnow()
                
                # Post-step hooks
                for hook in self._post_step_hooks:
                    hook(self._state, step)
                
                # Emit step event
                await self._emit_event("step_completed", {
                    "step_number": step_number,
                    "action_type": action.action_type.value,
                    "has_result": step_result is not None,
                })
                
                # Check for completion
                if action.action_type == ActionType.COMPLETE:
                    return str(step_result or action.content)
                
                if action.action_type == ActionType.ERROR:
                    raise AgentExecutionError(f"Agent error: {action.content}")
                
                # Optional reflection
                if self._agent_config.reflection_enabled and step_number % 5 == 0:
                    self._state.status = AgentStatus.REFLECTING
                    await self._reflect(self._state, context)
            
            # Max steps reached - synthesize final response
            return await self._synthesize_final_response(self._state, context)
    
    async def _execute_step(
        self,
        action: AgentAction,
        context: ExecutionContext,
    ) -> tuple[Any, List[str]]:
        """
        Execute a single step based on the action.
        
        Args:
            action: The action to execute
            context: Execution context
            
        Returns:
            Tuple of (result, observations)
        """
        observations: List[str] = []
        result = None
        
        if action.action_type == ActionType.TOOL_CALL:
            self._state.status = AgentStatus.TOOL_CALLING
            tool_result = await self.call_tool(
                action.tool_name,
                action.tool_args or {},
                context,
            )
            if isinstance(tool_result, Ok):
                result = tool_result.value
                observations.append(f"Tool '{action.tool_name}' returned: {result}")
            else:
                result = str(tool_result.error)
                observations.append(f"Tool '{action.tool_name}' failed: {result}")
                
        elif action.action_type == ActionType.DELEGATE:
            # Delegation to sub-agents would be handled here
            observations.append(f"Delegated: {action.content}")
            result = action.content
            
        else:
            result = await self._execute_action(action, self._state, context)
            
        return result, observations
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HOOKS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_pre_step_hook(self, hook: Callable[[AgentState], None]) -> None:
        """Add a hook that runs before each step."""
        self._pre_step_hooks.append(hook)
    
    def add_post_step_hook(self, hook: Callable[[AgentState, AgentStep], None]) -> None:
        """Add a hook that runs after each step."""
        self._post_step_hooks.append(hook)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ABSTRACT METHODS - TO BE IMPLEMENTED BY SUBCLASSES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @abstractmethod
    async def _decide_action(
        self,
        state: AgentState,
        context: ExecutionContext,
    ) -> AgentAction:
        """
        Decide what action to take based on current state.
        
        This method must be implemented by subclasses.
        
        Args:
            state: Current agent state
            context: Execution context
            
        Returns:
            The action to take
        """
        ...
    
    @abstractmethod
    async def _execute_action(
        self,
        action: AgentAction,
        state: AgentState,
        context: ExecutionContext,
    ) -> Any:
        """
        Execute a non-tool action.
        
        This method must be implemented by subclasses.
        
        Args:
            action: The action to execute
            state: Current agent state
            context: Execution context
            
        Returns:
            The action result
        """
        ...
    
    async def _reflect(
        self,
        state: AgentState,
        context: ExecutionContext,
    ) -> None:
        """
        Reflect on progress and potentially adjust strategy.
        
        Override this method to add custom reflection logic.
        
        Args:
            state: Current agent state
            context: Execution context
        """
        # Default: log progress
        self._logger.debug(
            f"Reflection after {state.step_count} steps, "
            f"{state.remaining_tokens} tokens remaining"
        )
    
    async def _synthesize_final_response(
        self,
        state: AgentState,
        context: ExecutionContext,
    ) -> str:
        """
        Synthesize a final response when max steps reached.
        
        Override this method to customize final response generation.
        
        Args:
            state: Current agent state
            context: Execution context
            
        Returns:
            The final response string
        """
        # Default: return last action content
        if state.steps:
            last_step = state.steps[-1]
            return str(last_step.result or last_step.action.content)
        return "Agent completed without generating a response."

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Agent Sandbox
# ═══════════════════════════════════════════════════════════════════════════════
# Sandboxed execution environment for agents.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import BaseAgent, Result, Ok, Err, CoreException
from .sandbox import Sandbox, SandboxConfig, SandboxPolicy, IsolationViolation


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class AgentSandboxConfig(SandboxConfig):
    """Configuration specific to agent sandboxing."""
    max_tool_calls: int = 50
    max_llm_calls: int = 20
    max_tokens_per_call: int = 4000
    max_total_tokens: int = 50000
    allowed_tools: Set[str] = field(default_factory=set)
    blocked_tools: Set[str] = field(default_factory=set)
    max_reasoning_steps: int = 10
    timeout_per_step: timedelta = field(default_factory=lambda: timedelta(seconds=30))


@dataclass
class AgentExecutionMetrics:
    """Metrics from sandboxed agent execution."""
    tool_calls: int = 0
    llm_calls: int = 0
    tokens_used: int = 0
    reasoning_steps: int = 0
    execution_time: timedelta = field(default_factory=lambda: timedelta())
    tool_call_details: List[Dict[str, Any]] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT SANDBOX
# ═══════════════════════════════════════════════════════════════════════════════

class AgentSandbox(Sandbox):
    """
    Sandbox for agent execution.
    
    Provides:
    - Tool call limiting
    - LLM call limiting
    - Token budget enforcement
    - Reasoning step limits
    - Tool allowlisting/blocklisting
    
    Example:
        config = AgentSandboxConfig(
            max_tool_calls=10,
            allowed_tools={"web_search", "calculator"},
        )
        
        sandbox = AgentSandbox(config=config)
        
        async with sandbox:
            result = await sandbox.run_agent(agent, task)
    """
    
    MODULE_NAME: ClassVar[str] = "AgentSandbox"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    
    def __init__(
        self,
        config: Optional[AgentSandboxConfig] = None,
        **kwargs,
    ):
        """Initialize agent sandbox."""
        super().__init__(config=config or AgentSandboxConfig(), **kwargs)
        
        self._agent_config: AgentSandboxConfig = self._config  # type: ignore
        self._agent_metrics = AgentExecutionMetrics()
        self._wrapped_agent: Optional[BaseAgent] = None
    
    @property
    def agent_metrics(self) -> AgentExecutionMetrics:
        """Get agent-specific metrics."""
        return self._agent_metrics
    
    async def enter(self) -> None:
        """Enter the agent sandbox."""
        self._is_active = True
        self._agent_metrics = AgentExecutionMetrics()
        self._logger.info(f"Agent sandbox {self._sandbox_id} activated")
    
    async def exit(self) -> None:
        """Exit the agent sandbox."""
        self._is_active = False
        self._logger.info(
            f"Agent sandbox {self._sandbox_id} deactivated - "
            f"tool_calls={self._agent_metrics.tool_calls}, "
            f"llm_calls={self._agent_metrics.llm_calls}"
        )
    
    async def execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> Result[T, Exception]:
        """Execute a function in the agent sandbox."""
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        try:
            result = func(*args, **kwargs)
            if hasattr(result, '__await__'):
                result = await result
            return Ok(result)
        except Exception as e:
            return Err(e)
    
    def check_tool_call(self, tool_name: str) -> Result[bool, IsolationViolation]:
        """
        Check if a tool call is allowed.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Result indicating if call is allowed
        """
        # Check tool call limit
        if self._agent_metrics.tool_calls >= self._agent_config.max_tool_calls:
            violation = self._record_violation("tool_call_limit", {
                "tool": tool_name,
                "count": self._agent_metrics.tool_calls,
                "limit": self._agent_config.max_tool_calls,
            })
            if self._agent_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check blocklist
        if tool_name in self._agent_config.blocked_tools:
            violation = self._record_violation("blocked_tool", {
                "tool": tool_name,
            })
            if self._agent_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check allowlist
        if self._agent_config.allowed_tools:
            if tool_name not in self._agent_config.allowed_tools:
                violation = self._record_violation("tool_not_allowed", {
                    "tool": tool_name,
                    "allowed": list(self._agent_config.allowed_tools),
                })
                if self._agent_config.policy == SandboxPolicy.RESTRICTIVE:
                    return Err(violation)
        
        return Ok(True)
    
    def record_tool_call(
        self,
        tool_name: str,
        success: bool = True,
        duration_ms: float = 0.0,
    ) -> None:
        """Record a tool call."""
        self._agent_metrics.tool_calls += 1
        self._agent_metrics.tool_call_details.append({
            "tool": tool_name,
            "success": success,
            "duration_ms": duration_ms,
            "timestamp": datetime.utcnow().isoformat(),
        })
    
    def check_llm_call(self, estimated_tokens: int = 0) -> Result[bool, IsolationViolation]:
        """
        Check if an LLM call is allowed.
        
        Args:
            estimated_tokens: Estimated token count
            
        Returns:
            Result indicating if call is allowed
        """
        # Check LLM call limit
        if self._agent_metrics.llm_calls >= self._agent_config.max_llm_calls:
            violation = self._record_violation("llm_call_limit", {
                "count": self._agent_metrics.llm_calls,
                "limit": self._agent_config.max_llm_calls,
            })
            if self._agent_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check per-call token limit
        if estimated_tokens > self._agent_config.max_tokens_per_call:
            violation = self._record_violation("token_per_call_limit", {
                "tokens": estimated_tokens,
                "limit": self._agent_config.max_tokens_per_call,
            })
            if self._agent_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check total token budget
        if self._agent_metrics.tokens_used + estimated_tokens > self._agent_config.max_total_tokens:
            violation = self._record_violation("total_token_limit", {
                "used": self._agent_metrics.tokens_used,
                "requested": estimated_tokens,
                "limit": self._agent_config.max_total_tokens,
            })
            if self._agent_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        return Ok(True)
    
    def record_llm_call(self, tokens_used: int) -> None:
        """Record an LLM call."""
        self._agent_metrics.llm_calls += 1
        self._agent_metrics.tokens_used += tokens_used
    
    def check_reasoning_step(self) -> Result[bool, IsolationViolation]:
        """Check if another reasoning step is allowed."""
        if self._agent_metrics.reasoning_steps >= self._agent_config.max_reasoning_steps:
            violation = self._record_violation("reasoning_step_limit", {
                "steps": self._agent_metrics.reasoning_steps,
                "limit": self._agent_config.max_reasoning_steps,
            })
            if self._agent_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        return Ok(True)
    
    def record_reasoning_step(self) -> None:
        """Record a reasoning step."""
        self._agent_metrics.reasoning_steps += 1
    
    async def run_agent(
        self,
        agent: BaseAgent,
        task: str,
        timeout: Optional[timedelta] = None,
    ) -> Result[str, Exception]:
        """
        Run an agent in the sandbox.
        
        Args:
            agent: Agent to run
            task: Task for the agent
            timeout: Optional timeout override
            
        Returns:
            Result containing agent output
        """
        if not self._is_active:
            await self.enter()
        
        timeout = timeout or self._agent_config.limits.max_execution_time
        start_time = datetime.utcnow()
        
        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                self._execute_agent(agent, task),
                timeout=timeout.total_seconds(),
            )
            
            self._agent_metrics.execution_time = datetime.utcnow() - start_time
            return result
            
        except asyncio.TimeoutError:
            violation = self._record_violation("execution_timeout", {
                "timeout": str(timeout),
            })
            return Err(violation)
            
        except Exception as e:
            return Err(e)
    
    async def _execute_agent(
        self,
        agent: BaseAgent,
        task: str,
    ) -> Result[str, Exception]:
        """Execute agent with monitoring."""
        # This would hook into the agent's execution to monitor
        # For now, delegate to agent
        try:
            # In a real implementation, we'd wrap the agent's methods
            # to enforce sandbox policies
            if hasattr(agent, 'run'):
                result = await agent.run(task)
                return Ok(result)
            else:
                return Err(CoreException("Agent does not have run method"))
        except Exception as e:
            return Err(e)

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - ReAct Agent
# ═══════════════════════════════════════════════════════════════════════════════
# Reasoning and Acting pattern agent with explicit thought chains.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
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
from ..providers import BaseProvider, ChatRequest, Message


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class ReActStepType(Enum):
    """Types of ReAct steps."""
    THOUGHT = auto()
    ACTION = auto()
    OBSERVATION = auto()
    ANSWER = auto()


@dataclass
class ReActStep:
    """A single ReAct step."""
    step_type: ReActStepType
    content: str
    tool_name: Optional[str] = None
    tool_input: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReActAgentConfig(AgentConfig):
    """Configuration for ReAct agent."""
    system_prompt: str = """You are a reasoning agent that solves problems step by step.

Use this format:
Thought: [Your reasoning about what to do next]
Action: [tool_name]
Action Input: [JSON input for the tool]

After getting an observation, continue with:
Thought: [Your reasoning based on the observation]
...

When you have the final answer:
Thought: [Final reasoning]
Answer: [Your final answer to the question]

Available tools:
{tools}

Always think before acting. Be precise with action inputs."""
    
    max_iterations: int = 10
    temperature: float = 0.2  # Low for more focused reasoning


# ═══════════════════════════════════════════════════════════════════════════════
# REACT AGENT
# ═══════════════════════════════════════════════════════════════════════════════

class ReActAgent(BaseAgent):
    """
    ReAct (Reasoning and Acting) pattern agent.
    
    Implements the ReAct paradigm where the agent explicitly:
    1. Thinks about the problem
    2. Takes an action (uses a tool)
    3. Observes the result
    4. Repeats until solved
    
    Example:
        agent = ReActAgent(
            provider=provider,
            tools=[SearchTool(), CalculatorTool()]
        )
        
        async with agent.lifecycle() as a:
            result = await a.solve(
                "What is the population of France divided by the area in km²?"
            )
    """
    
    MODULE_NAME: ClassVar[str] = "ReActAgent"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"agent", "react", "reasoning"}
    
    def __init__(
        self,
        provider: BaseProvider,
        tools: Optional[List[BaseTool]] = None,
        config: Optional[ReActAgentConfig] = None,
        **kwargs,
    ):
        """
        Initialize the ReAct agent.
        
        Args:
            provider: LLM provider for generation
            tools: List of available tools
            config: Agent configuration
            **kwargs: Additional BaseAgent arguments
        """
        agent_config = config or ReActAgentConfig()
        super().__init__(config=agent_config, **kwargs)
        
        self._provider = provider
        self._react_config = agent_config
        self._tools_list = tools or []
        self._steps: List[ReActStep] = []
        
        # Register tools
        for tool in self._tools_list:
            self.register_tool(tool)
    
    @property
    def steps(self) -> List[ReActStep]:
        """Get the reasoning steps."""
        return self._steps.copy()
    
    def reset(self) -> None:
        """Reset for a new problem."""
        self._steps.clear()
    
    async def solve(
        self,
        question: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Result[str, Exception]:
        """
        Solve a problem using ReAct pattern.
        
        Args:
            question: The problem/question to solve
            context: Optional additional context
            
        Returns:
            Result containing the answer or error
        """
        self.reset()
        
        # Build system prompt with tools
        tools_desc = self._build_tools_description()
        system_prompt = self._react_config.system_prompt.format(tools=tools_desc)
        
        messages: List[Message] = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=f"Question: {question}"),
        ]
        
        iteration = 0
        while iteration < self._react_config.max_iterations:
            iteration += 1
            
            try:
                # Get next thought/action from LLM
                request = ChatRequest(
                    messages=messages,
                    model=self._react_config.default_model,
                    temperature=self._react_config.temperature,
                    stop=["Observation:"],  # Stop before we add observation
                )
                
                result = await self._provider.chat(request)
                
                if result.is_err():
                    return Err(result.error)
                
                response = result.value.content
                
                # Parse the response
                parsed = self._parse_response(response)
                
                if parsed is None:
                    # Couldn't parse - add as thought and continue
                    self._steps.append(ReActStep(
                        step_type=ReActStepType.THOUGHT,
                        content=response,
                    ))
                    messages.append(Message(role="assistant", content=response))
                    continue
                
                step_type, content, tool_name, tool_input = parsed
                
                # Record the step
                self._steps.append(ReActStep(
                    step_type=step_type,
                    content=content,
                    tool_name=tool_name,
                    tool_input=tool_input,
                ))
                
                if step_type == ReActStepType.ANSWER:
                    # We have the final answer
                    return Ok(content)
                
                if step_type == ReActStepType.ACTION and tool_name:
                    # Execute the tool
                    observation = await self._execute_tool(tool_name, tool_input or {})
                    
                    # Record observation
                    self._steps.append(ReActStep(
                        step_type=ReActStepType.OBSERVATION,
                        content=observation,
                    ))
                    
                    # Add to messages
                    messages.append(Message(role="assistant", content=response))
                    messages.append(Message(
                        role="user",
                        content=f"Observation: {observation}",
                    ))
                else:
                    # Just a thought - add and continue
                    messages.append(Message(role="assistant", content=response))
                    
            except Exception as e:
                return Err(CoreAgentError(f"ReAct iteration failed: {e}", cause=e))
        
        # Max iterations reached
        return Err(CoreAgentError(
            f"Max iterations ({self._react_config.max_iterations}) reached without answer"
        ))
    
    def _build_tools_description(self) -> str:
        """Build tools description for prompt."""
        if not self._tools:
            return "No tools available."
        
        lines = []
        for name, tool in self._tools.items():
            params = ", ".join(
                f"{p.name}: {p.type}" for p in tool.schema.parameters
            )
            lines.append(f"- {name}({params}): {tool.schema.description}")
        
        return "\n".join(lines)
    
    def _parse_response(
        self,
        response: str,
    ) -> Optional[tuple]:
        """
        Parse ReAct-formatted response.
        
        Returns:
            Tuple of (step_type, content, tool_name, tool_input) or None
        """
        # Check for Answer
        answer_match = re.search(r"Answer:\s*(.+)", response, re.DOTALL | re.IGNORECASE)
        if answer_match:
            return (ReActStepType.ANSWER, answer_match.group(1).strip(), None, None)
        
        # Check for Action
        action_match = re.search(
            r"Action:\s*(\w+)\s*\n.*?Action Input:\s*(.+?)(?=\n\n|\Z)",
            response,
            re.DOTALL | re.IGNORECASE,
        )
        if action_match:
            tool_name = action_match.group(1).strip()
            action_input_str = action_match.group(2).strip()
            
            # Parse action input as JSON
            try:
                tool_input = json.loads(action_input_str)
            except json.JSONDecodeError:
                # Try to extract key-value pairs
                tool_input = {"input": action_input_str}
            
            # Extract thought if present
            thought_match = re.search(
                r"Thought:\s*(.+?)(?=Action:)",
                response,
                re.DOTALL | re.IGNORECASE,
            )
            thought = thought_match.group(1).strip() if thought_match else ""
            
            return (ReActStepType.ACTION, thought, tool_name, tool_input)
        
        # Check for just Thought
        thought_match = re.search(r"Thought:\s*(.+)", response, re.DOTALL | re.IGNORECASE)
        if thought_match:
            return (ReActStepType.THOUGHT, thought_match.group(1).strip(), None, None)
        
        return None
    
    async def _execute_tool(
        self,
        tool_name: str,
        tool_input: Dict[str, Any],
    ) -> str:
        """Execute a tool and return observation string."""
        try:
            result = await self.call_tool(tool_name, tool_input)
            
            if result.is_ok():
                value = result.value
                if isinstance(value, dict):
                    return json.dumps(value, indent=2)
                return str(value)
            else:
                return f"Error: {result.error}"
                
        except Exception as e:
            return f"Error executing tool: {e}"
    
    # ═══════════════════════════════════════════════════════════════════════════
    # BASE AGENT IMPLEMENTATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _decide_action(self, context: ExecutionContext) -> AgentAction:
        """Decide next action."""
        question = context.inputs.get("question", "")
        return AgentAction(
            action_type="solve",
            parameters={"question": question},
        )
    
    async def _execute_action(
        self,
        action: AgentAction,
        context: ExecutionContext,
    ) -> Result[Dict[str, Any], Exception]:
        """Execute an action."""
        if action.action_type == "solve":
            question = action.parameters.get("question", "")
            result = await self.solve(question)
            
            if result.is_ok():
                return Ok({
                    "answer": result.value,
                    "steps": [
                        {
                            "type": s.step_type.name,
                            "content": s.content,
                            "tool": s.tool_name,
                            "input": s.tool_input,
                        }
                        for s in self._steps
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

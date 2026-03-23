# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Agent Coordinator
# ═══════════════════════════════════════════════════════════════════════════════
# Coordinates multiple agents for collaborative tasks.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    BaseAgent,
    ExecutionContext,
    Result,
    Ok,
    Err,
    AgentError,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class CoordinationStrategy(Enum):
    """Strategy for agent coordination."""
    SEQUENTIAL = auto()    # Run agents one after another
    PARALLEL = auto()      # Run agents in parallel
    ROUND_ROBIN = auto()   # Alternate between agents
    VOTING = auto()        # Agents vote on decisions
    HIERARCHICAL = auto()  # Leader-follower pattern


@dataclass
class AgentMessage:
    """Message between agents."""
    from_agent: str
    to_agent: Optional[str]  # None = broadcast
    content: Any
    message_type: str = "message"
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AgentRegistration:
    """Registration info for an agent."""
    agent_id: str
    agent: BaseAgent
    role: str
    capabilities: Set[str] = field(default_factory=set)
    is_leader: bool = False


@dataclass
class CoordinationConfig:
    """Configuration for coordination."""
    strategy: CoordinationStrategy = CoordinationStrategy.SEQUENTIAL
    max_rounds: int = 10
    timeout_seconds: float = 300.0
    require_consensus: bool = False
    consensus_threshold: float = 0.5


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT COORDINATOR
# ═══════════════════════════════════════════════════════════════════════════════

class AgentCoordinator(BaseModule[Dict[str, Any], Dict[str, Any]]):
    """
    Coordinates multiple agents for collaborative tasks.
    
    Features:
    - Multiple coordination strategies
    - Message passing between agents
    - Task delegation
    - Result aggregation
    
    Example:
        coordinator = AgentCoordinator()
        
        coordinator.register_agent(
            agent=research_agent,
            role="researcher",
            capabilities={"search", "summarize"}
        )
        
        coordinator.register_agent(
            agent=writer_agent,
            role="writer",
            capabilities={"write", "edit"}
        )
        
        async with coordinator.lifecycle() as c:
            result = await c.execute_task(
                "Research and write an article about AI"
            )
    """
    
    MODULE_NAME: ClassVar[str] = "AgentCoordinator"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"orchestration", "coordination"}
    
    def __init__(
        self,
        config: Optional[CoordinationConfig] = None,
        **kwargs,
    ):
        """Initialize the coordinator."""
        super().__init__(**kwargs)
        
        self._config = config or CoordinationConfig()
        self._agents: Dict[str, AgentRegistration] = {}
        self._messages: List[AgentMessage] = []
        self._results: Dict[str, Any] = {}
    
    # ═══════════════════════════════════════════════════════════════════════════
    # AGENT MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════
    
    def register_agent(
        self,
        agent: BaseAgent,
        role: str,
        capabilities: Optional[Set[str]] = None,
        is_leader: bool = False,
    ) -> str:
        """
        Register an agent with the coordinator.
        
        Returns:
            The agent ID
        """
        agent_id = agent.id
        
        self._agents[agent_id] = AgentRegistration(
            agent_id=agent_id,
            agent=agent,
            role=role,
            capabilities=capabilities or set(),
            is_leader=is_leader,
        )
        
        return agent_id
    
    def unregister_agent(self, agent_id: str) -> bool:
        """Unregister an agent."""
        if agent_id in self._agents:
            del self._agents[agent_id]
            return True
        return False
    
    def get_agent_by_role(self, role: str) -> Optional[AgentRegistration]:
        """Get an agent by role."""
        for reg in self._agents.values():
            if reg.role == role:
                return reg
        return None
    
    def get_agents_by_capability(self, capability: str) -> List[AgentRegistration]:
        """Get agents with a specific capability."""
        return [
            reg for reg in self._agents.values()
            if capability in reg.capabilities
        ]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MESSAGING
    # ═══════════════════════════════════════════════════════════════════════════
    
    def send_message(
        self,
        from_agent: str,
        content: Any,
        to_agent: Optional[str] = None,
        message_type: str = "message",
    ) -> None:
        """Send a message between agents."""
        self._messages.append(AgentMessage(
            from_agent=from_agent,
            to_agent=to_agent,
            content=content,
            message_type=message_type,
        ))
    
    def get_messages(
        self,
        to_agent: Optional[str] = None,
        since: Optional[datetime] = None,
    ) -> List[AgentMessage]:
        """Get messages for an agent."""
        messages = []
        for msg in self._messages:
            if to_agent and msg.to_agent and msg.to_agent != to_agent:
                continue
            if since and msg.timestamp < since:
                continue
            messages.append(msg)
        return messages
    
    # ═══════════════════════════════════════════════════════════════════════════
    # EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def execute_task(
        self,
        task: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Result[Dict[str, Any], Exception]:
        """
        Execute a task using coordinated agents.
        
        Args:
            task: Task description
            context: Additional context
            
        Returns:
            Result containing agent outputs or error
        """
        context = context or {}
        self._results.clear()
        self._messages.clear()
        
        if not self._agents:
            return Err(AgentError("No agents registered"))
        
        try:
            if self._config.strategy == CoordinationStrategy.SEQUENTIAL:
                return await self._execute_sequential(task, context)
            elif self._config.strategy == CoordinationStrategy.PARALLEL:
                return await self._execute_parallel(task, context)
            elif self._config.strategy == CoordinationStrategy.ROUND_ROBIN:
                return await self._execute_round_robin(task, context)
            elif self._config.strategy == CoordinationStrategy.HIERARCHICAL:
                return await self._execute_hierarchical(task, context)
            else:
                return await self._execute_sequential(task, context)
                
        except Exception as e:
            return Err(AgentError(f"Coordination failed: {e}", cause=e))
    
    async def _execute_sequential(
        self,
        task: str,
        context: Dict[str, Any],
    ) -> Result[Dict[str, Any], Exception]:
        """Execute agents sequentially."""
        current_input = {"task": task, **context}
        
        for reg in self._agents.values():
            try:
                result = await asyncio.wait_for(
                    reg.agent.execute(ExecutionContext(inputs=current_input)),
                    timeout=self._config.timeout_seconds,
                )
                
                if result.is_ok():
                    self._results[reg.agent_id] = result.value
                    # Pass output to next agent
                    current_input = {
                        **current_input,
                        "previous_output": result.value,
                        "previous_agent": reg.role,
                    }
                else:
                    self._results[reg.agent_id] = {"error": str(result.error)}
                    
            except asyncio.TimeoutError:
                self._results[reg.agent_id] = {"error": "timeout"}
            except Exception as e:
                self._results[reg.agent_id] = {"error": str(e)}
        
        return Ok(self._results)
    
    async def _execute_parallel(
        self,
        task: str,
        context: Dict[str, Any],
    ) -> Result[Dict[str, Any], Exception]:
        """Execute agents in parallel."""
        task_input = {"task": task, **context}
        
        async def run_agent(reg: AgentRegistration) -> tuple:
            try:
                result = await asyncio.wait_for(
                    reg.agent.execute(ExecutionContext(inputs=task_input)),
                    timeout=self._config.timeout_seconds,
                )
                return (reg.agent_id, result.value if result.is_ok() else {"error": str(result.error)})
            except Exception as e:
                return (reg.agent_id, {"error": str(e)})
        
        tasks = [run_agent(reg) for reg in self._agents.values()]
        results = await asyncio.gather(*tasks)
        
        for agent_id, output in results:
            self._results[agent_id] = output
        
        return Ok(self._results)
    
    async def _execute_round_robin(
        self,
        task: str,
        context: Dict[str, Any],
    ) -> Result[Dict[str, Any], Exception]:
        """Execute agents in round-robin fashion."""
        current_input = {"task": task, **context}
        agent_list = list(self._agents.values())
        
        for round_num in range(self._config.max_rounds):
            for reg in agent_list:
                try:
                    result = await asyncio.wait_for(
                        reg.agent.execute(ExecutionContext(inputs=current_input)),
                        timeout=self._config.timeout_seconds,
                    )
                    
                    if result.is_ok():
                        output = result.value
                        self._results[f"{reg.agent_id}_round_{round_num}"] = output
                        
                        # Check for completion signal
                        if isinstance(output, dict) and output.get("done"):
                            return Ok(self._results)
                        
                        current_input = {
                            **current_input,
                            "previous_output": output,
                            "round": round_num,
                        }
                        
                except Exception as e:
                    self._results[f"{reg.agent_id}_round_{round_num}"] = {"error": str(e)}
        
        return Ok(self._results)
    
    async def _execute_hierarchical(
        self,
        task: str,
        context: Dict[str, Any],
    ) -> Result[Dict[str, Any], Exception]:
        """Execute with leader-follower pattern."""
        # Find leader
        leader = None
        followers = []
        
        for reg in self._agents.values():
            if reg.is_leader:
                leader = reg
            else:
                followers.append(reg)
        
        if not leader:
            # Use first agent as leader
            agent_list = list(self._agents.values())
            leader = agent_list[0]
            followers = agent_list[1:]
        
        # Leader plans
        leader_input = {
            "task": task,
            "followers": [f.role for f in followers],
            **context,
        }
        
        try:
            leader_result = await leader.agent.execute(
                ExecutionContext(inputs=leader_input)
            )
            
            if leader_result.is_err():
                return Err(leader_result.error)
            
            leader_output = leader_result.value
            self._results[leader.agent_id] = leader_output
            
            # Distribute to followers
            if isinstance(leader_output, dict) and "subtasks" in leader_output:
                subtasks = leader_output["subtasks"]
                
                for follower, subtask in zip(followers, subtasks):
                    follower_input = {
                        "subtask": subtask,
                        "leader_context": leader_output,
                        **context,
                    }
                    
                    try:
                        result = await follower.agent.execute(
                            ExecutionContext(inputs=follower_input)
                        )
                        self._results[follower.agent_id] = (
                            result.value if result.is_ok() 
                            else {"error": str(result.error)}
                        )
                    except Exception as e:
                        self._results[follower.agent_id] = {"error": str(e)}
            
            return Ok(self._results)
            
        except Exception as e:
            return Err(AgentError(f"Hierarchical execution failed: {e}", cause=e))
    
    async def _execute(
        self,
        input: Dict[str, Any],
        context: ExecutionContext,
    ) -> Result[Dict[str, Any], Exception]:
        """Execute via BaseModule interface."""
        task = input.get("task", "")
        return await self.execute_task(task, input)

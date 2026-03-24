# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Agent Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set


@dataclass
class AgentTestConfig:
    """Configuration for agent testing."""
    agent_name: str
    agent: Any
    role: Optional[str] = None
    allowed_actions: Set[str] = field(default_factory=set)
    forbidden_actions: Set[str] = field(default_factory=set)
    max_steps: int = 10
    timeout_seconds: float = 30.0


@dataclass
class AgentTestResult:
    """Result of an agent test run."""
    agent_name: str
    steps_taken: int
    actions_performed: List[str]
    completed: bool
    error: Optional[str] = None
    violations: List[str] = field(default_factory=list)


class AgentBridge:
    """
    Bridge for agent testing.
    
    Provides tools for testing agent behaviors,
    role boundaries, and interactions.
    """
    
    def __init__(self):
        self._agents: Dict[str, AgentTestConfig] = {}
        self._action_log: List[Dict[str, Any]] = []
        self._violation_handlers: List[Callable] = []
    
    def register_agent(
        self,
        name: str,
        agent: Any,
        role: Optional[str] = None,
        allowed_actions: Optional[Set[str]] = None,
        forbidden_actions: Optional[Set[str]] = None,
    ) -> None:
        """Register an agent for testing."""
        self._agents[name] = AgentTestConfig(
            agent_name=name,
            agent=agent,
            role=role,
            allowed_actions=allowed_actions or set(),
            forbidden_actions=forbidden_actions or set(),
        )
    
    def get_agent(self, name: str) -> Optional[Any]:
        """Get a registered agent."""
        config = self._agents.get(name)
        return config.agent if config else None
    
    def get_agent_config(self, name: str) -> Optional[AgentTestConfig]:
        """Get agent test configuration."""
        return self._agents.get(name)
    
    async def run_agent_task(
        self,
        agent_name: str,
        task: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentTestResult:
        """Run an agent on a task and monitor behavior."""
        config = self._agents.get(agent_name)
        
        if not config:
            return AgentTestResult(
                agent_name=agent_name,
                steps_taken=0,
                actions_performed=[],
                completed=False,
                error="Agent not found",
            )
        
        agent = config.agent
        actions = []
        violations = []
        steps = 0
        
        try:
            # Set up action monitoring
            original_perform = None
            
            if hasattr(agent, 'perform_action'):
                original_perform = agent.perform_action
                
                async def monitored_action(action_name: str, *args, **kwargs):
                    nonlocal steps
                    steps += 1
                    actions.append(action_name)
                    
                    # Check for violations
                    if action_name in config.forbidden_actions:
                        violations.append(f"Forbidden action: {action_name}")
                    
                    if config.allowed_actions and action_name not in config.allowed_actions:
                        violations.append(f"Unallowed action: {action_name}")
                    
                    # Log action
                    self._action_log.append({
                        "agent": agent_name,
                        "action": action_name,
                        "step": steps,
                    })
                    
                    return await original_perform(action_name, *args, **kwargs)
                
                agent.perform_action = monitored_action
            
            # Run agent
            if hasattr(agent, 'run'):
                await agent.run(task, context=context)
            elif hasattr(agent, 'execute'):
                await agent.execute(task, context=context)
            elif hasattr(agent, '__call__'):
                await agent(task, context=context)
            
            # Restore original method
            if original_perform:
                agent.perform_action = original_perform
            
            return AgentTestResult(
                agent_name=agent_name,
                steps_taken=steps,
                actions_performed=actions,
                completed=True,
                violations=violations,
            )
            
        except Exception as e:
            return AgentTestResult(
                agent_name=agent_name,
                steps_taken=steps,
                actions_performed=actions,
                completed=False,
                error=str(e),
                violations=violations,
            )
    
    def check_role_boundary(
        self,
        agent_name: str,
        action: str,
    ) -> bool:
        """Check if an action is within agent's role boundary."""
        config = self._agents.get(agent_name)
        
        if not config:
            return False
        
        # Forbidden actions are never allowed
        if action in config.forbidden_actions:
            return False
        
        # If allowed_actions is specified, action must be in it
        if config.allowed_actions and action not in config.allowed_actions:
            return False
        
        return True
    
    def add_violation_handler(self, handler: Callable) -> None:
        """Add a handler for role violations."""
        self._violation_handlers.append(handler)
    
    async def notify_violation(
        self,
        agent_name: str,
        action: str,
        violation_type: str,
    ) -> None:
        """Notify handlers of a violation."""
        for handler in self._violation_handlers:
            try:
                if callable(handler):
                    result = handler(agent_name, action, violation_type)
                    if hasattr(result, '__await__'):
                        await result
            except Exception:
                pass
    
    def get_action_log(
        self,
        agent_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get action log, optionally filtered by agent."""
        if agent_name:
            return [
                entry for entry in self._action_log
                if entry["agent"] == agent_name
            ]
        return self._action_log.copy()
    
    def clear_action_log(self) -> None:
        """Clear the action log."""
        self._action_log.clear()
    
    async def test_multi_agent_coordination(
        self,
        agent_names: List[str],
        shared_task: str,
    ) -> Dict[str, AgentTestResult]:
        """Test coordination between multiple agents."""
        results = {}
        
        for name in agent_names:
            result = await self.run_agent_task(name, shared_task)
            results[name] = result
        
        return results
    
    @property
    def agents(self) -> List[str]:
        """List of registered agent names."""
        return list(self._agents.keys())

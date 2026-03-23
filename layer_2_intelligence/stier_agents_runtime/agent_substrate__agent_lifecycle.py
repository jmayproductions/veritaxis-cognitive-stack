"""
Agent Lifecycle Management System

State machine for agent lifecycle transitions.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from collections import defaultdict
import logging

from .schemas import (
    AgentState,
    AgentConfiguration,
    LifecycleEvent,
)


class AgentLifecycleSystem:
    """
    Lifecycle state machine for agents.
    
    Features:
    - State transitions (spawn → activate → idle → suspend → evolve → retire → terminate)
    - Lifecycle event tracking
    - State validation
    - Transition hooks
    - Configuration management
    - State history
    - Automatic state cleanup
    - Resource management
    
    State Flow:
    CREATED → INITIALIZING → ACTIVE ⇄ IDLE
                                ↓
                            SUSPENDED ⇄ EVOLVING
                                ↓
                            RETIRING → RETIRED → TERMINATED
    
    Usage:
        lifecycle = AgentLifecycleSystem()
        
        # Create agent
        await lifecycle.spawn_agent(
            agent_id="agent_123",
            agent_type="specialist",
            config=AgentConfiguration(...),
        )
        
        # Activate
        await lifecycle.activate(agent_id="agent_123")
        
        # Transition states
        await lifecycle.suspend(agent_id="agent_123")
        await lifecycle.resume(agent_id="agent_123")
        
        # Terminate
        await lifecycle.terminate(agent_id="agent_123")
    """
    
    def __init__(self):
        """Initialize lifecycle system."""
        # Agent states
        self._agent_states: Dict[str, AgentState] = {}
        
        # Agent configurations
        self._agent_configs: Dict[str, AgentConfiguration] = {}
        
        # Lifecycle events
        self._lifecycle_events: Dict[str, List[LifecycleEvent]] = defaultdict(list)
        
        # Transition hooks
        self._transition_hooks: Dict[str, List[Callable]] = defaultdict(list)
        
        # Statistics
        self._stats = {
            "total_agents": 0,
            "created": 0,
            "active": 0,
            "idle": 0,
            "suspended": 0,
            "retired": 0,
            "terminated": 0,
        }
        
        # Valid state transitions
        self._valid_transitions = {
            AgentState.CREATED: [AgentState.INITIALIZING, AgentState.TERMINATED],
            AgentState.INITIALIZING: [AgentState.ACTIVE, AgentState.TERMINATED],
            AgentState.ACTIVE: [AgentState.IDLE, AgentState.SUSPENDED, AgentState.EVOLVING, AgentState.RETIRING],
            AgentState.IDLE: [AgentState.ACTIVE, AgentState.SUSPENDED, AgentState.RETIRING],
            AgentState.SUSPENDED: [AgentState.ACTIVE, AgentState.EVOLVING, AgentState.RETIRING],
            AgentState.EVOLVING: [AgentState.ACTIVE, AgentState.SUSPENDED],
            AgentState.RETIRING: [AgentState.RETIRED],
            AgentState.RETIRED: [AgentState.TERMINATED],
            AgentState.TERMINATED: [],  # Terminal state
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def spawn_agent(
        self,
        agent_id: str,
        agent_type: str,
        config: AgentConfiguration,
    ) -> Dict[str, Any]:
        """
        Spawn new agent.
        
        Args:
            agent_id: Agent identifier
            agent_type: Agent type
            config: Agent configuration
            
        Returns:
            Spawn result
        """
        # Check if agent exists
        if agent_id in self._agent_states:
            return {
                "success": False,
                "reason": "Agent already exists",
            }
        
        async with self._lock:
            # Set initial state
            self._agent_states[agent_id] = AgentState.CREATED
            self._agent_configs[agent_id] = config
            
            # Record event
            event = LifecycleEvent(
                event_id=f"evt_{len(self._lifecycle_events[agent_id])}",
                agent_id=agent_id,
                from_state=None,
                to_state=AgentState.CREATED,
                timestamp=datetime.utcnow(),
                triggered_by="system",
                metadata={"agent_type": agent_type},
            )
            self._lifecycle_events[agent_id].append(event)
            
            # Update statistics
            self._stats["total_agents"] += 1
            self._stats["created"] += 1
        
        self._logger.info(f"Spawned agent {agent_id} of type {agent_type}")
        
        return {
            "success": True,
            "agent_id": agent_id,
            "state": AgentState.CREATED.value,
        }
    
    async def activate(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Activate agent (CREATED → INITIALIZING → ACTIVE).
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Activation result
        """
        current_state = self._agent_states.get(agent_id)
        if not current_state:
            return {
                "success": False,
                "reason": "Agent not found",
            }
        
        # Transition through INITIALIZING
        if current_state == AgentState.CREATED:
            await self._transition_state(
                agent_id=agent_id,
                to_state=AgentState.INITIALIZING,
                triggered_by="system",
            )
        
        # Transition to ACTIVE
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.ACTIVE,
            triggered_by="system",
        )
        
        if result["success"]:
            async with self._lock:
                self._stats["active"] += 1
        
        return result
    
    async def suspend(
        self,
        agent_id: str,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Suspend agent.
        
        Args:
            agent_id: Agent identifier
            reason: Suspension reason
            
        Returns:
            Suspension result
        """
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.SUSPENDED,
            triggered_by="system",
            metadata={"reason": reason} if reason else None,
        )
        
        if result["success"]:
            async with self._lock:
                self._stats["suspended"] += 1
                if AgentState.ACTIVE in self._valid_transitions.get(AgentState.SUSPENDED, []):
                    self._stats["active"] -= 1
        
        return result
    
    async def resume(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Resume suspended agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Resume result
        """
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.ACTIVE,
            triggered_by="system",
        )
        
        if result["success"]:
            async with self._lock:
                self._stats["active"] += 1
                self._stats["suspended"] -= 1
        
        return result
    
    async def set_idle(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Set agent to idle.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Idle result
        """
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.IDLE,
            triggered_by="system",
        )
        
        if result["success"]:
            async with self._lock:
                self._stats["idle"] += 1
                self._stats["active"] -= 1
        
        return result
    
    async def evolve(
        self,
        agent_id: str,
        evolution_type: str,
    ) -> Dict[str, Any]:
        """
        Evolve agent (capability upgrade).
        
        Args:
            agent_id: Agent identifier
            evolution_type: Type of evolution
            
        Returns:
            Evolution result
        """
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.EVOLVING,
            triggered_by="system",
            metadata={"evolution_type": evolution_type},
        )
        
        return result
    
    async def retire(
        self,
        agent_id: str,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Retire agent (graceful shutdown).
        
        Args:
            agent_id: Agent identifier
            reason: Retirement reason
            
        Returns:
            Retirement result
        """
        # Transition to RETIRING
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.RETIRING,
            triggered_by="system",
            metadata={"reason": reason} if reason else None,
        )
        
        if not result["success"]:
            return result
        
        # Transition to RETIRED
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.RETIRED,
            triggered_by="system",
        )
        
        if result["success"]:
            async with self._lock:
                self._stats["retired"] += 1
        
        return result
    
    async def terminate(
        self,
        agent_id: str,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Terminate agent (immediate shutdown).
        
        Args:
            agent_id: Agent identifier
            reason: Termination reason
            
        Returns:
            Termination result
        """
        result = await self._transition_state(
            agent_id=agent_id,
            to_state=AgentState.TERMINATED,
            triggered_by="system",
            metadata={"reason": reason} if reason else None,
        )
        
        if result["success"]:
            async with self._lock:
                self._stats["terminated"] += 1
        
        return result
    
    async def get_state(
        self,
        agent_id: str,
    ) -> Optional[AgentState]:
        """
        Get agent state.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Current state or None
        """
        return self._agent_states.get(agent_id)
    
    async def get_history(
        self,
        agent_id: str,
    ) -> List[LifecycleEvent]:
        """
        Get lifecycle history.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            List of lifecycle events
        """
        return self._lifecycle_events.get(agent_id, [])
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get lifecycle statistics."""
        async with self._lock:
            return dict(self._stats)
    
    async def _transition_state(
        self,
        agent_id: str,
        to_state: AgentState,
        triggered_by: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Transition agent state.
        
        Args:
            agent_id: Agent identifier
            to_state: Target state
            triggered_by: Who triggered transition
            metadata: Optional metadata
            
        Returns:
            Transition result
        """
        current_state = self._agent_states.get(agent_id)
        if not current_state:
            return {
                "success": False,
                "reason": "Agent not found",
            }
        
        # Check if transition is valid
        valid_next_states = self._valid_transitions.get(current_state, [])
        if to_state not in valid_next_states:
            return {
                "success": False,
                "reason": f"Invalid transition: {current_state.value} → {to_state.value}",
            }
        
        async with self._lock:
            # Update state
            self._agent_states[agent_id] = to_state
            
            # Record event
            event = LifecycleEvent(
                event_id=f"evt_{len(self._lifecycle_events[agent_id])}",
                agent_id=agent_id,
                from_state=current_state,
                to_state=to_state,
                timestamp=datetime.utcnow(),
                triggered_by=triggered_by,
                metadata=metadata or {},
            )
            self._lifecycle_events[agent_id].append(event)
        
        # Execute hooks
        hook_key = f"{current_state.value}:{to_state.value}"
        if hook_key in self._transition_hooks:
            for hook in self._transition_hooks[hook_key]:
                try:
                    await hook(agent_id, current_state, to_state)
                except Exception as e:
                    self._logger.error(f"Hook error: {e}")
        
        self._logger.info(
            f"Agent {agent_id} transitioned: {current_state.value} → {to_state.value}"
        )
        
        return {
            "success": True,
            "agent_id": agent_id,
            "from_state": current_state.value,
            "to_state": to_state.value,
        }
    
    def register_hook(
        self,
        from_state: AgentState,
        to_state: AgentState,
        hook: Callable,
    ) -> None:
        """
        Register transition hook.
        
        Args:
            from_state: Source state
            to_state: Target state
            hook: Hook function
        """
        hook_key = f"{from_state.value}:{to_state.value}"
        self._transition_hooks[hook_key].append(hook)

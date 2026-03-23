"""
Agent Registry

Central directory for all agents in the system.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Set, Any
from collections import defaultdict
import logging

from .schemas import (
    AgentIdentity,
    AgentState,
    AgentRole,
    AgentConfiguration,
    AgentStatistics,
)


class AgentRegistry:
    """
    Central agent directory and discovery service.
    
    Features:
    - Agent registration
    - Agent discovery
    - Agent status tracking
    - Agent search by capabilities
    - Agent search by role
    - Agent health monitoring
    - Agent hierarchy tracking
    
    Usage:
        registry = AgentRegistry()
        
        # Register agent
        await registry.register_agent(
            identity=identity,
            config=config,
        )
        
        # Find agents by role
        agents = await registry.find_by_role(
            role=AgentRole.SPECIALIST,
        )
        
        # Find agents by capability
        agents = await registry.find_by_capability(
            capability="code_generation",
        )
    """
    
    def __init__(self):
        """Initialize agent registry."""
        # Agent storage
        self._agents: Dict[str, Dict[str, Any]] = {}
        
        # State tracking
        self._states: Dict[str, AgentState] = {}
        
        # Configuration storage
        self._configs: Dict[str, AgentConfiguration] = {}
        
        # Capability index
        self._capability_index: Dict[str, Set[str]] = defaultdict(set)
        
        # Role index
        self._role_index: Dict[AgentRole, Set[str]] = defaultdict(set)
        
        # Type index
        self._type_index: Dict[str, Set[str]] = defaultdict(set)
        
        # Hierarchy tracking
        self._children: Dict[str, Set[str]] = defaultdict(set)
        
        # Statistics
        self._stats = {
            "total_agents": 0,
            "active_agents": 0,
            "idle_agents": 0,
            "suspended_agents": 0,
            "retired_agents": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def register_agent(
        self,
        identity: AgentIdentity,
        config: AgentConfiguration,
        initial_state: AgentState = AgentState.CREATED,
    ) -> Dict[str, Any]:
        """
        Register new agent.
        
        Args:
            identity: Agent identity
            config: Agent configuration
            initial_state: Initial state
            
        Returns:
            Registration result
        """
        agent_id = identity.agent_id
        
        # Check if already registered
        if agent_id in self._agents:
            return {
                "success": False,
                "reason": "Agent already registered",
            }
        
        # Create agent record
        agent_record = {
            "identity": identity,
            "state": initial_state,
            "config": config,
            "registered_at": datetime.utcnow(),
            "last_seen": datetime.utcnow(),
            "health_status": "healthy",
            "metrics": {
                "tasks_completed": 0,
                "tasks_failed": 0,
                "uptime_seconds": 0,
            },
        }
        
        async with self._lock:
            # Store agent
            self._agents[agent_id] = agent_record
            self._states[agent_id] = initial_state
            self._configs[agent_id] = config
            
            # Index by capabilities
            for capability in config.capabilities:
                self._capability_index[capability].add(agent_id)
            
            # Index by roles
            for role_str in config.roles:
                try:
                    role = AgentRole(role_str)
                    self._role_index[role].add(agent_id)
                except ValueError:
                    pass
            
            # Index by type
            self._type_index[identity.agent_type].add(agent_id)
            
            # Track hierarchy
            if identity.parent_id:
                self._children[identity.parent_id].add(agent_id)
            
            # Update statistics
            self._stats["total_agents"] += 1
            if initial_state == AgentState.ACTIVE:
                self._stats["active_agents"] += 1
        
        self._logger.info(f"Registered agent: {agent_id} (type={identity.agent_type})")
        
        return {
            "success": True,
            "agent_id": agent_id,
            "state": initial_state.value,
        }
    
    async def unregister_agent(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Unregister agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Unregistration result
        """
        if agent_id not in self._agents:
            return {
                "success": False,
                "reason": "Agent not found",
            }
        
        agent_record = self._agents[agent_id]
        config = self._configs[agent_id]
        identity = agent_record["identity"]
        
        async with self._lock:
            # Remove from indexes
            for capability in config.capabilities:
                self._capability_index[capability].discard(agent_id)
            
            for role_str in config.roles:
                try:
                    role = AgentRole(role_str)
                    self._role_index[role].discard(agent_id)
                except ValueError:
                    pass
            
            self._type_index[identity.agent_type].discard(agent_id)
            
            # Remove from hierarchy
            if identity.parent_id:
                self._children[identity.parent_id].discard(agent_id)
            
            # Remove agent
            del self._agents[agent_id]
            del self._states[agent_id]
            del self._configs[agent_id]
            
            # Update statistics
            self._stats["total_agents"] -= 1
        
        self._logger.info(f"Unregistered agent: {agent_id}")
        
        return {
            "success": True,
            "agent_id": agent_id,
        }
    
    async def update_state(
        self,
        agent_id: str,
        new_state: AgentState,
    ) -> Dict[str, Any]:
        """
        Update agent state.
        
        Args:
            agent_id: Agent identifier
            new_state: New state
            
        Returns:
            Update result
        """
        if agent_id not in self._agents:
            return {
                "success": False,
                "reason": "Agent not found",
            }
        
        old_state = self._states[agent_id]
        
        async with self._lock:
            self._states[agent_id] = new_state
            self._agents[agent_id]["state"] = new_state
            self._agents[agent_id]["last_seen"] = datetime.utcnow()
            
            # Update statistics
            if old_state == AgentState.ACTIVE:
                self._stats["active_agents"] -= 1
            elif old_state == AgentState.IDLE:
                self._stats["idle_agents"] -= 1
            elif old_state == AgentState.SUSPENDED:
                self._stats["suspended_agents"] -= 1
            elif old_state == AgentState.RETIRED:
                self._stats["retired_agents"] -= 1
            
            if new_state == AgentState.ACTIVE:
                self._stats["active_agents"] += 1
            elif new_state == AgentState.IDLE:
                self._stats["idle_agents"] += 1
            elif new_state == AgentState.SUSPENDED:
                self._stats["suspended_agents"] += 1
            elif new_state == AgentState.RETIRED:
                self._stats["retired_agents"] += 1
        
        return {
            "success": True,
            "agent_id": agent_id,
            "old_state": old_state.value,
            "new_state": new_state.value,
        }
    
    async def get_agent(
        self,
        agent_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Get agent record."""
        return self._agents.get(agent_id)
    
    async def get_state(
        self,
        agent_id: str,
    ) -> Optional[AgentState]:
        """Get agent state."""
        return self._states.get(agent_id)
    
    async def find_by_role(
        self,
        role: AgentRole,
        state_filter: Optional[AgentState] = None,
    ) -> List[str]:
        """
        Find agents by role.
        
        Args:
            role: Agent role
            state_filter: Optional state filter
            
        Returns:
            List of agent IDs
        """
        agent_ids = self._role_index.get(role, set())
        
        if state_filter:
            agent_ids = {
                aid for aid in agent_ids
                if self._states.get(aid) == state_filter
            }
        
        return list(agent_ids)
    
    async def find_by_capability(
        self,
        capability: str,
        state_filter: Optional[AgentState] = None,
    ) -> List[str]:
        """
        Find agents by capability.
        
        Args:
            capability: Capability name
            state_filter: Optional state filter
            
        Returns:
            List of agent IDs
        """
        agent_ids = self._capability_index.get(capability, set())
        
        if state_filter:
            agent_ids = {
                aid for aid in agent_ids
                if self._states.get(aid) == state_filter
            }
        
        return list(agent_ids)
    
    async def find_by_type(
        self,
        agent_type: str,
        state_filter: Optional[AgentState] = None,
    ) -> List[str]:
        """
        Find agents by type.
        
        Args:
            agent_type: Agent type
            state_filter: Optional state filter
            
        Returns:
            List of agent IDs
        """
        agent_ids = self._type_index.get(agent_type, set())
        
        if state_filter:
            agent_ids = {
                aid for aid in agent_ids
                if self._states.get(aid) == state_filter
            }
        
        return list(agent_ids)
    
    async def get_children(
        self,
        agent_id: str,
    ) -> List[str]:
        """Get child agents."""
        return list(self._children.get(agent_id, set()))
    
    async def heartbeat(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Record agent heartbeat.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Heartbeat acknowledgment
        """
        if agent_id not in self._agents:
            return {
                "success": False,
                "reason": "Agent not found",
            }
        
        async with self._lock:
            self._agents[agent_id]["last_seen"] = datetime.utcnow()
        
        return {
            "success": True,
            "agent_id": agent_id,
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    async def get_statistics(self) -> AgentStatistics:
        """Get registry statistics."""
        async with self._lock:
            # Calculate averages (would integrate with trust/reputation in full system)
            return AgentStatistics(
                total_agents=self._stats["total_agents"],
                active_agents=self._stats["active_agents"],
                suspended_agents=self._stats["suspended_agents"],
                retired_agents=self._stats["retired_agents"],
                total_roles=len(self._role_index),
                total_permissions=0,  # Would be tracked
                total_collaborations=0,  # Would be tracked
                average_trust_score=0.0,  # Would be calculated
                average_reputation_score=0.0,  # Would be calculated
            )
    
    async def list_agents(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """
        List agents with pagination.
        
        Args:
            limit: Maximum number of agents
            offset: Offset for pagination
            
        Returns:
            List of agent summaries
        """
        agent_ids = list(self._agents.keys())[offset:offset + limit]
        
        summaries = []
        for agent_id in agent_ids:
            agent_record = self._agents[agent_id]
            summaries.append({
                "agent_id": agent_id,
                "agent_type": agent_record["identity"].agent_type,
                "state": agent_record["state"].value,
                "registered_at": agent_record["registered_at"].isoformat(),
                "roles": list(self._configs[agent_id].roles),
                "capabilities": list(self._configs[agent_id].capabilities),
            })
        
        return summaries

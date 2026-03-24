#!/usr/bin/env python3
"""
MemoryCore - Agent Memory
=========================

Per-agent isolated memory with trust boundaries.
"""

from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional
import uuid

from .schemas import (
    MemoryEntry,
    MemoryMetadata,
    MemoryType,
    MemoryScope,
    MemoryPriority,
    PermissionLevel,
)


class AgentMemory:
    """
    Agent-scoped memory implementation.
    
    Features:
    - Per-agent isolation
    - Trust boundaries
    - Agent state persistence
    - Knowledge retention
    - Experience tracking
    - Agent-to-agent sharing (with permissions)
    """
    
    def __init__(self):
        """Initialize agent memory."""
        # Agent storage
        self._agent_memories: Dict[str, Dict[str, MemoryEntry]] = defaultdict(dict)
        
        # Agent metadata
        self._agent_info: Dict[str, Dict] = {}
        
        # Shared memory (agent_id -> shared_to -> entries)
        self._shared_memories: Dict[str, Dict[str, Dict[str, MemoryEntry]]] = defaultdict(
            lambda: defaultdict(dict)
        )
        
        # Agent groups
        self._agent_groups: Dict[str, List[str]] = defaultdict(list)
    
    async def register_agent(
        self,
        agent_id: Optional[str] = None,
        agent_name: Optional[str] = None,
        agent_type: str = "assistant",
        metadata: Optional[Dict] = None,
    ) -> str:
        """
        Register an agent.
        
        Args:
            agent_id: Optional agent ID
            agent_name: Agent name
            agent_type: Agent type
            metadata: Optional metadata
            
        Returns:
            Agent ID
        """
        if not agent_id:
            agent_id = str(uuid.uuid4())
        
        self._agent_info[agent_id] = {
            "agent_id": agent_id,
            "agent_name": agent_name or f"Agent-{agent_id[:8]}",
            "agent_type": agent_type,
            "created_at": datetime.utcnow(),
            "metadata": metadata or {},
        }
        
        return agent_id
    
    async def store(
        self,
        agent_id: str,
        key: str,
        content: any,
        priority: MemoryPriority = MemoryPriority.MEDIUM,
        shareable: bool = False,
        **kwargs
    ) -> MemoryEntry:
        """
        Store entry in agent memory.
        
        Args:
            agent_id: Agent identifier
            key: Memory key
            content: Content to store
            priority: Memory priority
            shareable: Whether memory can be shared
            
        Returns:
            Created memory entry
        """
        if agent_id not in self._agent_info:
            await self.register_agent(agent_id)
        
        metadata = MemoryMetadata(
            memory_type=MemoryType.AGENT,
            scope=MemoryScope.AGENT if not shareable else MemoryScope.SYSTEM,
            priority=priority,
            agent_id=agent_id,
            owner_id=agent_id,
        )
        
        entry = MemoryEntry(
            metadata=metadata,
            content=content,
            **kwargs
        )
        
        self._agent_memories[agent_id][key] = entry
        
        return entry
    
    async def retrieve(
        self,
        agent_id: str,
        key: str,
    ) -> Optional[MemoryEntry]:
        """
        Retrieve entry from agent memory.
        
        Args:
            agent_id: Agent identifier
            key: Memory key
            
        Returns:
            Memory entry if found
        """
        if agent_id not in self._agent_memories:
            return None
        
        entry = self._agent_memories[agent_id].get(key)
        
        if entry:
            entry.metadata.accessed_at = datetime.utcnow()
            entry.metadata.access_count += 1
        
        return entry
    
    async def share_memory(
        self,
        from_agent_id: str,
        to_agent_id: str,
        key: str,
        permission: PermissionLevel = PermissionLevel.READ,
    ) -> bool:
        """
        Share memory between agents.
        
        Args:
            from_agent_id: Source agent
            to_agent_id: Target agent
            key: Memory key to share
            permission: Permission level
            
        Returns:
            True if shared successfully
        """
        # Get source entry
        entry = await self.retrieve(from_agent_id, key)
        
        if not entry:
            return False
        
        # Check if shareable
        if entry.metadata.scope != MemoryScope.SYSTEM:
            return False
        
        # Share
        self._shared_memories[from_agent_id][to_agent_id][key] = entry
        
        return True
    
    async def get_shared_memory(
        self,
        agent_id: str,
        from_agent_id: str,
        key: str,
    ) -> Optional[MemoryEntry]:
        """
        Retrieve shared memory.
        
        Args:
            agent_id: Requesting agent
            from_agent_id: Source agent
            key: Memory key
            
        Returns:
            Shared memory entry
        """
        if from_agent_id not in self._shared_memories:
            return None
        
        if agent_id not in self._shared_memories[from_agent_id]:
            return None
        
        return self._shared_memories[from_agent_id][agent_id].get(key)
    
    async def get_all_agent_memories(
        self,
        agent_id: str,
        include_shared: bool = True,
    ) -> Dict[str, MemoryEntry]:
        """
        Get all memories for an agent.
        
        Args:
            agent_id: Agent identifier
            include_shared: Include shared memories
            
        Returns:
            Dictionary of memories
        """
        memories = dict(self._agent_memories.get(agent_id, {}))
        
        if include_shared:
            # Add shared memories from other agents
            for from_agent_id, shared_to in self._shared_memories.items():
                if agent_id in shared_to:
                    for key, entry in shared_to[agent_id].items():
                        # Prefix with source agent
                        shared_key = f"__shared__{from_agent_id}__{key}"
                        memories[shared_key] = entry
        
        return memories
    
    async def create_agent_group(
        self,
        group_id: str,
        agent_ids: List[str],
    ):
        """
        Create agent group for shared memory.
        
        Args:
            group_id: Group identifier
            agent_ids: List of agent IDs
        """
        self._agent_groups[group_id] = agent_ids
    
    async def share_to_group(
        self,
        from_agent_id: str,
        group_id: str,
        key: str,
    ) -> int:
        """
        Share memory to all agents in group.
        
        Args:
            from_agent_id: Source agent
            group_id: Target group
            key: Memory key
            
        Returns:
            Number of agents shared to
        """
        if group_id not in self._agent_groups:
            return 0
        
        count = 0
        for agent_id in self._agent_groups[group_id]:
            if agent_id != from_agent_id:
                success = await self.share_memory(
                    from_agent_id,
                    agent_id,
                    key
                )
                if success:
                    count += 1
        
        return count
    
    async def clear_agent(self, agent_id: str) -> int:
        """
        Clear all memories for an agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Number of entries cleared
        """
        count = 0
        
        if agent_id in self._agent_memories:
            count = len(self._agent_memories[agent_id])
            del self._agent_memories[agent_id]
        
        if agent_id in self._agent_info:
            del self._agent_info[agent_id]
        
        # Clear shared memories
        if agent_id in self._shared_memories:
            del self._shared_memories[agent_id]
        
        return count
    
    def get_statistics(self) -> Dict:
        """Get agent memory statistics."""
        total_entries = sum(
            len(memories) for memories in self._agent_memories.values()
        )
        
        total_shared = sum(
            len(shared_to[agent_id])
            for shared_to in self._shared_memories.values()
            for agent_id in shared_to
        )
        
        return {
            "total_agents": len(self._agent_info),
            "total_entries": total_entries,
            "total_shared": total_shared,
            "total_groups": len(self._agent_groups),
        }

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Agent Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


@dataclass
class AgentSnapshot:
    """Snapshot of agent state."""
    snapshot_id: str
    agent_id: str
    captured_at: datetime
    state: Dict[str, Any]
    memory_state: Dict[str, Any]
    tool_state: Dict[str, Any]


class AgentBridge:
    """
    Bridge for agent integration.
    
    Provides:
    - Agent state capture
    - Execution wrapping
    - Decision tracking
    """
    
    def __init__(self):
        self._agents: Dict[str, Any] = {}
        self._snapshots: Dict[str, List[AgentSnapshot]] = {}
        self._decision_log: List[Dict[str, Any]] = []
    
    def register_agent(
        self,
        agent_id: str,
        agent_instance: Any,
    ) -> None:
        """Register an agent for tracking."""
        self._agents[agent_id] = agent_instance
        self._snapshots[agent_id] = []
    
    def unregister_agent(self, agent_id: str) -> bool:
        """Unregister an agent."""
        if agent_id in self._agents:
            del self._agents[agent_id]
            return True
        return False
    
    def capture_state(self, agent_id: str) -> Optional[AgentSnapshot]:
        """Capture agent state."""
        if agent_id not in self._agents:
            return None
        
        agent = self._agents[agent_id]
        
        # Capture various state components
        state = {}
        memory_state = {}
        tool_state = {}
        
        # Try to get state from agent
        if hasattr(agent, "get_state"):
            state = agent.get_state()
        if hasattr(agent, "memory") and hasattr(agent.memory, "get_state"):
            memory_state = agent.memory.get_state()
        if hasattr(agent, "tools"):
            tool_state = {"tools": list(agent.tools.keys()) if isinstance(agent.tools, dict) else []}
        
        snapshot = AgentSnapshot(
            snapshot_id=str(uuid.uuid4()),
            agent_id=agent_id,
            captured_at=datetime.now(),
            state=state,
            memory_state=memory_state,
            tool_state=tool_state,
        )
        
        self._snapshots[agent_id].append(snapshot)
        return snapshot
    
    def restore_state(
        self,
        agent_id: str,
        snapshot_id: str,
    ) -> bool:
        """Restore agent state from snapshot."""
        if agent_id not in self._agents:
            return False
        
        # Find snapshot
        snapshot = None
        for s in self._snapshots.get(agent_id, []):
            if s.snapshot_id == snapshot_id:
                snapshot = s
                break
        
        if not snapshot:
            return False
        
        agent = self._agents[agent_id]
        
        # Restore state
        if hasattr(agent, "set_state"):
            agent.set_state(snapshot.state)
        if hasattr(agent, "memory") and hasattr(agent.memory, "set_state"):
            agent.memory.set_state(snapshot.memory_state)
        
        return True
    
    def log_decision(
        self,
        agent_id: str,
        decision_type: str,
        inputs: Dict[str, Any],
        output: Any,
        reasoning: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Log an agent decision."""
        entry = {
            "decision_id": str(uuid.uuid4()),
            "agent_id": agent_id,
            "decision_type": decision_type,
            "timestamp": datetime.now().isoformat(),
            "inputs": inputs,
            "output": output,
            "reasoning": reasoning,
        }
        
        self._decision_log.append(entry)
        return entry
    
    def get_decisions(
        self,
        agent_id: Optional[str] = None,
        decision_type: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get decision log entries."""
        entries = self._decision_log
        
        if agent_id:
            entries = [e for e in entries if e["agent_id"] == agent_id]
        if decision_type:
            entries = [e for e in entries if e["decision_type"] == decision_type]
        
        return entries[-limit:]
    
    def get_snapshots(
        self,
        agent_id: str,
        limit: int = 50,
    ) -> List[AgentSnapshot]:
        """Get snapshots for an agent."""
        return self._snapshots.get(agent_id, [])[-limit:]
    
    def wrap_action(
        self,
        agent_id: str,
        action: callable,
    ) -> callable:
        """Wrap an agent action for tracking."""
        async def wrapped(*args, **kwargs):
            # Capture before state
            before_snapshot = self.capture_state(agent_id)
            
            # Execute action
            import asyncio
            if asyncio.iscoroutinefunction(action):
                result = await action(*args, **kwargs)
            else:
                result = action(*args, **kwargs)
            
            # Capture after state
            after_snapshot = self.capture_state(agent_id)
            
            # Log decision
            self.log_decision(
                agent_id=agent_id,
                decision_type="action",
                inputs={"args": args, "kwargs": kwargs},
                output=result,
            )
            
            return result
        
        return wrapped
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        return {
            "registered_agents": len(self._agents),
            "total_snapshots": sum(len(s) for s in self._snapshots.values()),
            "total_decisions": len(self._decision_log),
        }

# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Chain of Command
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class CommandType(str, Enum):
    """Types of commands."""
    DIRECTIVE = "directive"
    POLICY = "policy"
    TASK = "task"
    EMERGENCY = "emergency"
    ADVISORY = "advisory"


@dataclass
class CommandLink:
    """A link in the command chain."""
    link_id: str
    from_agent: str
    to_agent: str
    authority_level: int
    can_delegate: bool = True
    can_override: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CommandChain:
    """A chain of command for a specific scope."""
    chain_id: str
    scope: str
    links: List[CommandLink]
    established_at: datetime
    is_active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Command:
    """A command issued through the chain."""
    command_id: str
    chain_id: str
    command_type: CommandType
    issuer: str
    target: str
    content: str
    priority: int
    issued_at: datetime
    acknowledged: bool = False
    executed: bool = False


class ChainOfCommand:
    """
    Chain of command management.
    
    Provides:
    - Command chain definition
    - Command propagation
    - Authority validation
    """
    
    def __init__(self):
        self._chains: Dict[str, CommandChain] = {}
        self._links: Dict[str, List[CommandLink]] = {}  # agent -> links where agent is from
        self._commands: Dict[str, Command] = {}
        self._authority_levels: Dict[str, int] = {}
    
    def set_authority_level(self, agent_id: str, level: int) -> None:
        """Set authority level for an agent."""
        self._authority_levels[agent_id] = level
    
    def create_chain(
        self,
        scope: str,
        agents: List[str],
    ) -> CommandChain:
        """Create a chain of command."""
        links = []
        
        for i in range(len(agents) - 1):
            from_agent = agents[i]
            to_agent = agents[i + 1]
            
            link = CommandLink(
                link_id=str(uuid.uuid4()),
                from_agent=from_agent,
                to_agent=to_agent,
                authority_level=self._authority_levels.get(from_agent, len(agents) - i),
            )
            links.append(link)
            
            if from_agent not in self._links:
                self._links[from_agent] = []
            self._links[from_agent].append(link)
        
        chain = CommandChain(
            chain_id=str(uuid.uuid4()),
            scope=scope,
            links=links,
            established_at=datetime.now(),
        )
        
        self._chains[chain.chain_id] = chain
        return chain
    
    def issue_command(
        self,
        chain_id: str,
        issuer: str,
        target: str,
        content: str,
        command_type: CommandType = CommandType.DIRECTIVE,
        priority: int = 50,
    ) -> Optional[Command]:
        """Issue a command through the chain."""
        if chain_id not in self._chains:
            return None
        
        chain = self._chains[chain_id]
        
        # Validate authority
        if not self._validate_authority(chain, issuer, target):
            return None
        
        command = Command(
            command_id=str(uuid.uuid4()),
            chain_id=chain_id,
            command_type=command_type,
            issuer=issuer,
            target=target,
            content=content,
            priority=priority,
            issued_at=datetime.now(),
        )
        
        self._commands[command.command_id] = command
        return command
    
    def _validate_authority(
        self,
        chain: CommandChain,
        issuer: str,
        target: str,
    ) -> bool:
        """Validate issuer has authority over target."""
        issuer_level = self._authority_levels.get(issuer, 0)
        target_level = self._authority_levels.get(target, 0)
        
        if issuer_level <= target_level:
            return False
        
        # Check if path exists in chain
        current = issuer
        for link in chain.links:
            if link.from_agent == current:
                if link.to_agent == target:
                    return True
                current = link.to_agent
        
        return False
    
    def acknowledge_command(self, command_id: str) -> bool:
        """Acknowledge a command."""
        if command_id not in self._commands:
            return False
        
        self._commands[command_id].acknowledged = True
        return True
    
    def execute_command(self, command_id: str) -> bool:
        """Mark command as executed."""
        if command_id not in self._commands:
            return False
        
        self._commands[command_id].executed = True
        return True
    
    def get_chain_for_scope(self, scope: str) -> Optional[CommandChain]:
        """Get chain for a scope."""
        for chain in self._chains.values():
            if chain.scope == scope and chain.is_active:
                return chain
        return None
    
    def get_subordinates_in_chain(
        self,
        chain_id: str,
        agent_id: str,
    ) -> List[str]:
        """Get all subordinates in chain."""
        if chain_id not in self._chains:
            return []
        
        chain = self._chains[chain_id]
        subordinates = []
        
        current = agent_id
        for link in chain.links:
            if link.from_agent == current:
                subordinates.append(link.to_agent)
                current = link.to_agent
        
        return subordinates
    
    def get_superior_in_chain(
        self,
        chain_id: str,
        agent_id: str,
    ) -> Optional[str]:
        """Get immediate superior in chain."""
        if chain_id not in self._chains:
            return None
        
        chain = self._chains[chain_id]
        
        for link in chain.links:
            if link.to_agent == agent_id:
                return link.from_agent
        
        return None
    
    def can_issue_command(
        self,
        chain_id: str,
        issuer: str,
        target: str,
    ) -> bool:
        """Check if issuer can command target."""
        if chain_id not in self._chains:
            return False
        return self._validate_authority(self._chains[chain_id], issuer, target)
    
    def get_pending_commands(self, agent_id: str) -> List[Command]:
        """Get pending commands for an agent."""
        return [
            c for c in self._commands.values()
            if c.target == agent_id and not c.executed
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get chain of command statistics."""
        by_type = {}
        for c in self._commands.values():
            t = c.command_type.value
            by_type[t] = by_type.get(t, 0) + 1
        
        return {
            "total_chains": len(self._chains),
            "total_commands": len(self._commands),
            "pending_commands": sum(1 for c in self._commands.values() if not c.executed),
            "by_type": by_type,
        }

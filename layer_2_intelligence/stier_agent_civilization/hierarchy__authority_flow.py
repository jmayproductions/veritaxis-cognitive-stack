# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Authority Flow
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class FlowDirection(str, Enum):
    """Direction of authority flow."""
    DOWNWARD = "downward"
    UPWARD = "upward"
    LATERAL = "lateral"
    DELEGATED = "delegated"


class FlowType(str, Enum):
    """Types of authority flow."""
    COMMAND = "command"
    APPROVAL = "approval"
    INFORMATION = "information"
    ESCALATION = "escalation"
    DELEGATION = "delegation"


@dataclass
class AuthorityPath:
    """A path for authority flow."""
    path_id: str
    source: str
    destination: str
    direction: FlowDirection
    flow_type: FlowType
    intermediaries: List[str] = field(default_factory=list)
    max_hops: int = 10
    is_active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthorityFlowEvent:
    """An event in authority flow."""
    event_id: str
    path_id: str
    from_agent: str
    to_agent: str
    content: str
    direction: FlowDirection
    occurred_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class AuthorityFlow:
    """
    Authority flow management.
    
    Provides:
    - Path definition
    - Flow propagation
    - Authority tracking
    """
    
    def __init__(self):
        self._paths: Dict[str, AuthorityPath] = {}
        self._events: List[AuthorityFlowEvent] = []
        self._authority_grants: Dict[str, Dict[str, Set[str]]] = {}  # from -> to -> permissions
        self._flow_rules: Dict[FlowType, List[str]] = {}
    
    def create_path(
        self,
        source: str,
        destination: str,
        direction: FlowDirection,
        flow_type: FlowType,
        intermediaries: Optional[List[str]] = None,
    ) -> AuthorityPath:
        """Create an authority path."""
        path = AuthorityPath(
            path_id=str(uuid.uuid4()),
            source=source,
            destination=destination,
            direction=direction,
            flow_type=flow_type,
            intermediaries=intermediaries or [],
        )
        
        self._paths[path.path_id] = path
        return path
    
    def grant_authority(
        self,
        from_agent: str,
        to_agent: str,
        permissions: List[str],
    ) -> None:
        """Grant authority from one agent to another."""
        if from_agent not in self._authority_grants:
            self._authority_grants[from_agent] = {}
        if to_agent not in self._authority_grants[from_agent]:
            self._authority_grants[from_agent][to_agent] = set()
        
        self._authority_grants[from_agent][to_agent].update(permissions)
    
    def revoke_authority(
        self,
        from_agent: str,
        to_agent: str,
        permissions: Optional[List[str]] = None,
    ) -> None:
        """Revoke authority."""
        if from_agent not in self._authority_grants:
            return
        if to_agent not in self._authority_grants[from_agent]:
            return
        
        if permissions:
            for p in permissions:
                self._authority_grants[from_agent][to_agent].discard(p)
        else:
            del self._authority_grants[from_agent][to_agent]
    
    def has_authority(
        self,
        from_agent: str,
        to_agent: str,
        permission: str,
    ) -> bool:
        """Check if authority exists."""
        if from_agent not in self._authority_grants:
            return False
        if to_agent not in self._authority_grants[from_agent]:
            return False
        
        return permission in self._authority_grants[from_agent][to_agent]
    
    def flow(
        self,
        path_id: str,
        from_agent: str,
        to_agent: str,
        content: str,
    ) -> Optional[AuthorityFlowEvent]:
        """Record an authority flow event."""
        if path_id not in self._paths:
            return None
        
        path = self._paths[path_id]
        
        event = AuthorityFlowEvent(
            event_id=str(uuid.uuid4()),
            path_id=path_id,
            from_agent=from_agent,
            to_agent=to_agent,
            content=content,
            direction=path.direction,
            occurred_at=datetime.now(),
        )
        
        self._events.append(event)
        return event
    
    def propagate_downward(
        self,
        source: str,
        content: str,
        targets: List[str],
    ) -> List[AuthorityFlowEvent]:
        """Propagate authority downward."""
        events = []
        
        for target in targets:
            path = self.create_path(
                source, target, FlowDirection.DOWNWARD, FlowType.COMMAND
            )
            
            event = self.flow(path.path_id, source, target, content)
            if event:
                events.append(event)
        
        return events
    
    def escalate_upward(
        self,
        source: str,
        content: str,
        chain: List[str],
    ) -> List[AuthorityFlowEvent]:
        """Escalate through the chain upward."""
        events = []
        
        current = source
        for next_agent in chain:
            path = self.create_path(
                current, next_agent, FlowDirection.UPWARD, FlowType.ESCALATION
            )
            
            event = self.flow(path.path_id, current, next_agent, content)
            if event:
                events.append(event)
            
            current = next_agent
        
        return events
    
    def delegate(
        self,
        from_agent: str,
        to_agent: str,
        permissions: List[str],
        content: str,
    ) -> AuthorityFlowEvent:
        """Delegate authority."""
        self.grant_authority(from_agent, to_agent, permissions)
        
        path = self.create_path(
            from_agent, to_agent, FlowDirection.DELEGATED, FlowType.DELEGATION
        )
        
        event = self.flow(path.path_id, from_agent, to_agent, content)
        return event
    
    def get_paths_for_agent(
        self,
        agent_id: str,
        as_source: bool = True,
        as_destination: bool = True,
    ) -> List[AuthorityPath]:
        """Get paths involving an agent."""
        paths = []
        
        for path in self._paths.values():
            if as_source and path.source == agent_id:
                paths.append(path)
            elif as_destination and path.destination == agent_id:
                paths.append(path)
        
        return paths
    
    def get_flow_history(
        self,
        agent_id: Optional[str] = None,
        direction: Optional[FlowDirection] = None,
    ) -> List[AuthorityFlowEvent]:
        """Get flow history."""
        events = self._events
        
        if agent_id:
            events = [
                e for e in events
                if e.from_agent == agent_id or e.to_agent == agent_id
            ]
        
        if direction:
            events = [e for e in events if e.direction == direction]
        
        return events
    
    def get_stats(self) -> Dict[str, Any]:
        """Get authority flow statistics."""
        by_direction = {}
        by_type = {}
        
        for event in self._events:
            by_direction[event.direction.value] = by_direction.get(event.direction.value, 0) + 1
        
        for path in self._paths.values():
            by_type[path.flow_type.value] = by_type.get(path.flow_type.value, 0) + 1
        
        return {
            "total_paths": len(self._paths),
            "total_events": len(self._events),
            "by_direction": by_direction,
            "by_type": by_type,
        }

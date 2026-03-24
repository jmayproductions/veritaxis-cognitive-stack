# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Hierarchy Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from enum import Enum
import uuid


class HierarchyLevel(str, Enum):
    """Standard hierarchy levels."""
    EXECUTIVE = "executive"
    STRATEGIC = "strategic"
    TACTICAL = "tactical"
    OPERATIONAL = "operational"
    SUPPORT = "support"


@dataclass
class HierarchyNode:
    """A node in the hierarchy."""
    node_id: str
    agent_id: str
    level: HierarchyLevel
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)
    authority_scope: List[str] = field(default_factory=list)
    responsibility: List[str] = field(default_factory=list)


@dataclass
class AuthorityChain:
    """A chain of command."""
    chain_id: str
    from_agent: str
    to_agent: str
    path: List[str]
    distance: int


class HierarchyEngine:
    """
    Manages agent hierarchy and chain of command.
    
    Provides:
    - Hierarchy graph
    - Authority flow
    - Chain of command
    - Responsibility mapping
    """
    
    def __init__(self):
        self._nodes: Dict[str, HierarchyNode] = {}
        self._agent_to_node: Dict[str, str] = {}  # agent_id -> node_id
        self._roots: Set[str] = set()  # node_ids with no parent
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Node Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_node(
        self,
        agent_id: str,
        level: HierarchyLevel,
        parent_agent_id: Optional[str] = None,
        authority_scope: Optional[List[str]] = None,
        responsibility: Optional[List[str]] = None,
    ) -> HierarchyNode:
        """Add an agent to the hierarchy."""
        node = HierarchyNode(
            node_id=str(uuid.uuid4()),
            agent_id=agent_id,
            level=level,
            authority_scope=authority_scope or [],
            responsibility=responsibility or [],
        )
        
        # Link to parent
        if parent_agent_id and parent_agent_id in self._agent_to_node:
            parent_node_id = self._agent_to_node[parent_agent_id]
            node.parent_id = parent_node_id
            self._nodes[parent_node_id].children_ids.append(node.node_id)
        else:
            self._roots.add(node.node_id)
        
        self._nodes[node.node_id] = node
        self._agent_to_node[agent_id] = node.node_id
        
        return node
    
    def remove_node(self, agent_id: str) -> bool:
        """Remove an agent from the hierarchy."""
        if agent_id not in self._agent_to_node:
            return False
        
        node_id = self._agent_to_node[agent_id]
        node = self._nodes[node_id]
        
        # Reparent children to this node's parent
        for child_id in node.children_ids:
            child = self._nodes[child_id]
            child.parent_id = node.parent_id
            if node.parent_id:
                self._nodes[node.parent_id].children_ids.append(child_id)
            else:
                self._roots.add(child_id)
        
        # Remove from parent's children
        if node.parent_id:
            self._nodes[node.parent_id].children_ids.remove(node_id)
        else:
            self._roots.discard(node_id)
        
        del self._nodes[node_id]
        del self._agent_to_node[agent_id]
        
        return True
    
    def move_node(
        self,
        agent_id: str,
        new_parent_agent_id: Optional[str],
    ) -> bool:
        """Move an agent to a new position in hierarchy."""
        if agent_id not in self._agent_to_node:
            return False
        
        node_id = self._agent_to_node[agent_id]
        node = self._nodes[node_id]
        
        # Remove from old parent
        if node.parent_id:
            self._nodes[node.parent_id].children_ids.remove(node_id)
        else:
            self._roots.discard(node_id)
        
        # Add to new parent
        if new_parent_agent_id and new_parent_agent_id in self._agent_to_node:
            new_parent_node_id = self._agent_to_node[new_parent_agent_id]
            node.parent_id = new_parent_node_id
            self._nodes[new_parent_node_id].children_ids.append(node_id)
        else:
            node.parent_id = None
            self._roots.add(node_id)
        
        return True
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Chain of Command
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_chain_of_command(self, agent_id: str) -> List[str]:
        """Get chain of command from agent to root."""
        if agent_id not in self._agent_to_node:
            return []
        
        chain = [agent_id]
        current_node_id = self._agent_to_node[agent_id]
        
        while self._nodes[current_node_id].parent_id:
            parent_id = self._nodes[current_node_id].parent_id
            parent_agent = self._nodes[parent_id].agent_id
            chain.append(parent_agent)
            current_node_id = parent_id
        
        return chain
    
    def get_authority_path(
        self,
        from_agent: str,
        to_agent: str,
    ) -> Optional[AuthorityChain]:
        """Get authority path between two agents."""
        if from_agent not in self._agent_to_node:
            return None
        if to_agent not in self._agent_to_node:
            return None
        
        # Get chains for both
        from_chain = self.get_chain_of_command(from_agent)
        to_chain = self.get_chain_of_command(to_agent)
        
        # Find common ancestor
        from_set = set(from_chain)
        common = None
        for agent in to_chain:
            if agent in from_set:
                common = agent
                break
        
        if not common:
            return None
        
        # Build path
        from_idx = from_chain.index(common)
        to_idx = to_chain.index(common)
        
        path = from_chain[:from_idx + 1] + to_chain[:to_idx][::-1]
        
        return AuthorityChain(
            chain_id=str(uuid.uuid4()),
            from_agent=from_agent,
            to_agent=to_agent,
            path=path,
            distance=len(path) - 1,
        )
    
    def has_authority_over(
        self,
        superior_agent: str,
        subordinate_agent: str,
    ) -> bool:
        """Check if one agent has authority over another."""
        chain = self.get_chain_of_command(subordinate_agent)
        return superior_agent in chain[1:]  # Exclude self
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Hierarchy Queries
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_direct_reports(self, agent_id: str) -> List[str]:
        """Get direct reports of an agent."""
        if agent_id not in self._agent_to_node:
            return []
        
        node_id = self._agent_to_node[agent_id]
        node = self._nodes[node_id]
        
        return [self._nodes[c].agent_id for c in node.children_ids]
    
    def get_all_reports(self, agent_id: str) -> List[str]:
        """Get all agents under an agent (recursive)."""
        if agent_id not in self._agent_to_node:
            return []
        
        reports = []
        node_id = self._agent_to_node[agent_id]
        
        def collect(nid: str):
            for child_id in self._nodes[nid].children_ids:
                reports.append(self._nodes[child_id].agent_id)
                collect(child_id)
        
        collect(node_id)
        return reports
    
    def get_supervisor(self, agent_id: str) -> Optional[str]:
        """Get direct supervisor of an agent."""
        if agent_id not in self._agent_to_node:
            return None
        
        node_id = self._agent_to_node[agent_id]
        node = self._nodes[node_id]
        
        if node.parent_id:
            return self._nodes[node.parent_id].agent_id
        return None
    
    def get_agents_at_level(self, level: HierarchyLevel) -> List[str]:
        """Get all agents at a hierarchy level."""
        return [
            n.agent_id for n in self._nodes.values()
            if n.level == level
        ]
    
    def get_roots(self) -> List[str]:
        """Get root agents (no supervisor)."""
        return [self._nodes[r].agent_id for r in self._roots]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Authority & Responsibility
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_authority_scope(
        self,
        agent_id: str,
        scope: List[str],
    ) -> bool:
        """Set authority scope for an agent."""
        if agent_id not in self._agent_to_node:
            return False
        
        node_id = self._agent_to_node[agent_id]
        self._nodes[node_id].authority_scope = scope
        return True
    
    def set_responsibility(
        self,
        agent_id: str,
        responsibility: List[str],
    ) -> bool:
        """Set responsibilities for an agent."""
        if agent_id not in self._agent_to_node:
            return False
        
        node_id = self._agent_to_node[agent_id]
        self._nodes[node_id].responsibility = responsibility
        return True
    
    def get_authority_scope(self, agent_id: str) -> List[str]:
        """Get authority scope for an agent."""
        if agent_id not in self._agent_to_node:
            return []
        
        node_id = self._agent_to_node[agent_id]
        return self._nodes[node_id].authority_scope.copy()
    
    def get_responsibility(self, agent_id: str) -> List[str]:
        """Get responsibilities for an agent."""
        if agent_id not in self._agent_to_node:
            return []
        
        node_id = self._agent_to_node[agent_id]
        return self._nodes[node_id].responsibility.copy()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Visualization
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_hierarchy_tree(self) -> Dict[str, Any]:
        """Get hierarchy as a tree structure."""
        def build_tree(node_id: str) -> Dict[str, Any]:
            node = self._nodes[node_id]
            return {
                "agent_id": node.agent_id,
                "level": node.level.value,
                "children": [
                    build_tree(c) for c in node.children_ids
                ],
            }
        
        return {
            "roots": [build_tree(r) for r in self._roots]
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hierarchy statistics."""
        level_counts = {}
        for node in self._nodes.values():
            l = node.level.value
            level_counts[l] = level_counts.get(l, 0) + 1
        
        # Calculate depth
        max_depth = 0
        for agent_id in self._agent_to_node:
            depth = len(self.get_chain_of_command(agent_id))
            max_depth = max(max_depth, depth)
        
        return {
            "total_nodes": len(self._nodes),
            "root_count": len(self._roots),
            "level_distribution": level_counts,
            "max_depth": max_depth,
        }

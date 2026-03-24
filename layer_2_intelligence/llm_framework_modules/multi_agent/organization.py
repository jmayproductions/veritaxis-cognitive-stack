"""
Agent Organization
==================

Organizational structures for multi-agent systems.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class OrganizationType(Enum):
    """Types of organization"""
    FLAT = "flat"  # No hierarchy
    HIERARCHICAL = "hierarchical"  # Tree structure
    MATRIX = "matrix"  # Multiple reporting lines
    NETWORK = "network"  # Interconnected
    HOLACRACY = "holacracy"  # Self-organizing circles


@dataclass
class Team:
    """Team of agents"""
    team_id: str
    name: str
    
    # Members
    members: Set[str] = field(default_factory=set)
    
    # Leader
    leader: Optional[str] = None
    
    # Purpose
    purpose: str = ""
    goals: List[str] = field(default_factory=list)
    
    # Resources
    shared_resources: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_member(self, agent_id: str):
        """Add member to team"""
        self.members.add(agent_id)
    
    def remove_member(self, agent_id: str):
        """Remove member from team"""
        self.members.discard(agent_id)
    
    def set_leader(self, agent_id: str):
        """Set team leader"""
        if agent_id in self.members:
            self.leader = agent_id


@dataclass
class Hierarchy:
    """Hierarchical organization structure"""
    
    # Hierarchy tree
    parent_map: Dict[str, str] = field(default_factory=dict)  # {agent: parent}
    children_map: Dict[str, Set[str]] = field(default_factory=dict)  # {agent: children}
    
    # Root (top of hierarchy)
    root: Optional[str] = None
    
    # Levels
    levels: Dict[str, int] = field(default_factory=dict)  # {agent: level}
    
    def add_agent(self, agent_id: str, parent: Optional[str] = None):
        """Add agent to hierarchy"""
        if parent is None:
            # Root agent
            self.root = agent_id
            self.levels[agent_id] = 0
        else:
            # Add under parent
            self.parent_map[agent_id] = parent
            
            if parent not in self.children_map:
                self.children_map[parent] = set()
            self.children_map[parent].add(agent_id)
            
            # Set level
            parent_level = self.levels.get(parent, 0)
            self.levels[agent_id] = parent_level + 1
    
    def get_parent(self, agent_id: str) -> Optional[str]:
        """Get parent of agent"""
        return self.parent_map.get(agent_id)
    
    def get_children(self, agent_id: str) -> Set[str]:
        """Get children of agent"""
        return self.children_map.get(agent_id, set())
    
    def get_ancestors(self, agent_id: str) -> List[str]:
        """Get all ancestors (up to root)"""
        ancestors = []
        current = agent_id
        
        while current in self.parent_map:
            parent = self.parent_map[current]
            ancestors.append(parent)
            current = parent
        
        return ancestors
    
    def get_descendants(self, agent_id: str) -> Set[str]:
        """Get all descendants"""
        descendants = set()
        
        def traverse(node: str):
            children = self.get_children(node)
            for child in children:
                descendants.add(child)
                traverse(child)
        
        traverse(agent_id)
        
        return descendants
    
    def get_level(self, agent_id: str) -> int:
        """Get level in hierarchy"""
        return self.levels.get(agent_id, -1)
    
    def is_subordinate(self, agent_id: str, manager_id: str) -> bool:
        """Check if agent is subordinate of manager"""
        ancestors = self.get_ancestors(agent_id)
        return manager_id in ancestors


@dataclass
class Coalition:
    """Coalition of agents for specific goal"""
    coalition_id: str
    
    # Members
    members: Set[str] = field(default_factory=set)
    
    # Goal
    goal: str = ""
    
    # Formation
    formed_at: datetime = field(default_factory=datetime.now)
    
    # Status
    is_active: bool = True
    
    # Contributions
    contributions: Dict[str, Any] = field(default_factory=dict)
    
    def add_member(self, agent_id: str):
        """Add member to coalition"""
        self.members.add(agent_id)
    
    def record_contribution(self, agent_id: str, contribution: Any):
        """Record agent contribution"""
        if agent_id not in self.contributions:
            self.contributions[agent_id] = []
        self.contributions[agent_id].append(contribution)
    
    def dissolve(self):
        """Dissolve coalition"""
        self.is_active = False


class OrganizationStructure:
    """
    Organization structure manager
    
    Manages hierarchies, teams, and coalitions
    """
    
    def __init__(self, org_type: OrganizationType = OrganizationType.HIERARCHICAL):
        self.org_type = org_type
        
        # Components
        self.hierarchy: Optional[Hierarchy] = None
        if org_type == OrganizationType.HIERARCHICAL:
            self.hierarchy = Hierarchy()
        
        self.teams: Dict[str, Team] = {}
        self.coalitions: Dict[str, Coalition] = {}
        
        # Agent memberships
        self.agent_teams: Dict[str, Set[str]] = {}  # {agent: team_ids}
        self.agent_coalitions: Dict[str, Set[str]] = {}  # {agent: coalition_ids}
    
    def add_to_hierarchy(
        self,
        agent_id: str,
        parent: Optional[str] = None
    ):
        """Add agent to hierarchy"""
        if self.hierarchy:
            self.hierarchy.add_agent(agent_id, parent)
    
    def create_team(
        self,
        name: str,
        members: List[str],
        leader: Optional[str] = None,
        purpose: str = ""
    ) -> Team:
        """Create team"""
        team = Team(
            team_id=f"team_{uuid.uuid4().hex[:8]}",
            name=name,
            leader=leader,
            purpose=purpose
        )
        
        for member in members:
            team.add_member(member)
            
            # Track membership
            if member not in self.agent_teams:
                self.agent_teams[member] = set()
            self.agent_teams[member].add(team.team_id)
        
        self.teams[team.team_id] = team
        
        return team
    
    def form_coalition(
        self,
        members: List[str],
        goal: str
    ) -> Coalition:
        """Form coalition"""
        coalition = Coalition(
            coalition_id=f"coalition_{uuid.uuid4().hex[:8]}",
            goal=goal
        )
        
        for member in members:
            coalition.add_member(member)
            
            # Track membership
            if member not in self.agent_coalitions:
                self.agent_coalitions[member] = set()
            self.agent_coalitions[member].add(coalition.coalition_id)
        
        self.coalitions[coalition.coalition_id] = coalition
        
        return coalition
    
    def get_agent_teams(self, agent_id: str) -> List[Team]:
        """Get teams agent belongs to"""
        team_ids = self.agent_teams.get(agent_id, set())
        return [self.teams[tid] for tid in team_ids if tid in self.teams]
    
    def get_agent_coalitions(self, agent_id: str) -> List[Coalition]:
        """Get coalitions agent belongs to"""
        coalition_ids = self.agent_coalitions.get(agent_id, set())
        return [
            self.coalitions[cid] for cid in coalition_ids
            if cid in self.coalitions
        ]
    
    def get_reporting_chain(self, agent_id: str) -> List[str]:
        """Get reporting chain (up hierarchy)"""
        if self.hierarchy:
            return self.hierarchy.get_ancestors(agent_id)
        return []
    
    def get_subordinates(self, agent_id: str) -> Set[str]:
        """Get all subordinates"""
        if self.hierarchy:
            return self.hierarchy.get_descendants(agent_id)
        return set()


class AgentOrganization:
    """
    Agent organization system
    
    Complete organizational management
    """
    
    def __init__(self, org_type: OrganizationType = OrganizationType.HIERARCHICAL):
        self.structure = OrganizationStructure(org_type)
        
        # Agents in organization
        self.agents: Set[str] = set()
        
        # Roles
        self.roles: Dict[str, str] = {}  # {agent_id: role}
        
        # Policies
        self.policies: Dict[str, Any] = {}
        
        # Statistics
        self.stats = {
            'total_agents': 0,
            'total_teams': 0,
            'total_coalitions': 0
        }
    
    def add_agent(
        self,
        agent_id: str,
        role: str = "member",
        manager: Optional[str] = None
    ):
        """Add agent to organization"""
        self.agents.add(agent_id)
        self.roles[agent_id] = role
        
        # Add to hierarchy if hierarchical
        if self.structure.org_type == OrganizationType.HIERARCHICAL:
            self.structure.add_to_hierarchy(agent_id, manager)
        
        self.stats['total_agents'] = len(self.agents)
    
    def create_team(
        self,
        name: str,
        members: List[str],
        **kwargs
    ) -> Team:
        """Create team"""
        team = self.structure.create_team(name, members, **kwargs)
        
        self.stats['total_teams'] = len(self.structure.teams)
        
        return team
    
    def form_coalition(
        self,
        members: List[str],
        goal: str
    ) -> Coalition:
        """Form coalition"""
        coalition = self.structure.form_coalition(members, goal)
        
        self.stats['total_coalitions'] = len(self.structure.coalitions)
        
        return coalition
    
    def set_policy(self, policy_name: str, policy: Any):
        """Set organizational policy"""
        self.policies[policy_name] = policy
    
    def get_policy(self, policy_name: str) -> Optional[Any]:
        """Get policy"""
        return self.policies.get(policy_name)
    
    def get_agent_context(self, agent_id: str) -> Dict[str, Any]:
        """Get agent's organizational context"""
        return {
            'agent_id': agent_id,
            'role': self.roles.get(agent_id),
            'teams': [
                {'team_id': t.team_id, 'name': t.name}
                for t in self.structure.get_agent_teams(agent_id)
            ],
            'coalitions': [
                {'coalition_id': c.coalition_id, 'goal': c.goal}
                for c in self.structure.get_agent_coalitions(agent_id)
            ],
            'reporting_chain': self.structure.get_reporting_chain(agent_id),
            'subordinates': len(self.structure.get_subordinates(agent_id))
        }
    
    def get_organization_chart(self) -> Dict[str, Any]:
        """Get organization chart"""
        if self.structure.hierarchy:
            return {
                'type': self.structure.org_type.value,
                'root': self.structure.hierarchy.root,
                'levels': self._build_level_chart(),
                'total_agents': len(self.agents),
                'total_teams': len(self.structure.teams),
                'total_coalitions': len(self.structure.coalitions)
            }
        
        return {
            'type': self.structure.org_type.value,
            'total_agents': len(self.agents),
            'total_teams': len(self.structure.teams),
            'total_coalitions': len(self.structure.coalitions)
        }
    
    def _build_level_chart(self) -> Dict[int, List[str]]:
        """Build chart by levels"""
        if not self.structure.hierarchy:
            return {}
        
        levels: Dict[int, List[str]] = {}
        
        for agent_id, level in self.structure.hierarchy.levels.items():
            if level not in levels:
                levels[level] = []
            levels[level].append(agent_id)
        
        return levels
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get organization statistics"""
        return {
            **self.stats,
            'organization_type': self.structure.org_type.value,
            'active_coalitions': sum(
                1 for c in self.structure.coalitions.values()
                if c.is_active
            )
        }

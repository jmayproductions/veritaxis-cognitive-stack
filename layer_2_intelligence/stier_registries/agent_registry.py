"""
Agent Registry - Centralized Agent Catalog
===========================================

Programmatic registry for agent types, roles, and coordination patterns.

Features:
- Load from agent_registry.yaml
- Runtime agent registration
- Capability-based discovery
- Role-based filtering
- Coordination pattern selection
- Policy management

Usage:
    from S_TIER_LLM_CORE.registries import AgentRegistry, get_agent_registry
    
    # Get singleton registry
    registry = get_agent_registry()
    
    # Find agents by capability
    coding_agents = registry.find_by_capability("code_generation")
    
    # Get agent by role
    coordinators = registry.find_by_role("coordinator")
    
    # Get predefined agent
    agent = registry.get_agent("coding_agent")
"""

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import yaml
import logging

from S_TIER_LLM_CORE.registries.base import Registry

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Agent architectural type"""
    REACTIVE = "reactive"           # Stimulus-response, stateless
    DELIBERATIVE = "deliberative"   # Planning-based, goal-oriented
    HYBRID = "hybrid"              # Combined reactive + deliberative
    COGNITIVE = "cognitive"        # Advanced reasoning + reflection
    COLLABORATIVE = "collaborative" # Multi-agent coordination


class AgentRole(Enum):
    """Agent role in coordination"""
    COORDINATOR = "coordinator"     # Orchestrates others
    EXECUTOR = "executor"          # Executes tasks
    SPECIALIST = "specialist"      # Domain expert
    MONITOR = "monitor"           # Observes and reports
    ADVISOR = "advisor"           # Provides recommendations
    SUPERVISOR = "supervisor"     # Human-in-the-loop


class AuthorityLevel(Enum):
    """Agent authority level"""
    CRITICAL = "critical"  # Requires human approval
    HIGH = "high"         # Can delegate and supervise
    MEDIUM = "medium"     # Standard execution
    LOW = "low"          # Limited permissions


@dataclass
class AgentTypeInfo:
    """Agent type definition"""
    type_id: str
    description: str
    characteristics: List[str]
    use_cases: List[str]


@dataclass
class AgentRoleInfo:
    """Agent role definition"""
    role_id: str
    description: str
    authority_level: AuthorityLevel
    can_delegate: bool = False
    can_supervise: bool = False
    domains_required: bool = False
    read_only: bool = False
    advisory_only: bool = False
    requires_human: bool = False


@dataclass
class AgentInfo:
    """Comprehensive agent information"""
    agent_id: str
    type: AgentType
    role: AgentRole
    description: str
    capabilities: Set[str]
    domains: List[str] = field(default_factory=list)
    tools: List[str] = field(default_factory=list)
    model_preference: Optional[str] = None
    max_supervised_agents: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def matches_requirements(
        self,
        required_capabilities: Optional[Set[str]] = None,
        agent_type: Optional[AgentType] = None,
        agent_role: Optional[AgentRole] = None,
        required_tools: Optional[Set[str]] = None,
        required_domains: Optional[Set[str]] = None
    ) -> bool:
        """Check if agent meets requirements"""
        
        # Check capabilities
        if required_capabilities and not required_capabilities.issubset(self.capabilities):
            return False
        
        # Check type
        if agent_type and self.type != agent_type:
            return False
        
        # Check role
        if agent_role and self.role != agent_role:
            return False
        
        # Check tools
        if required_tools:
            agent_tools = set(self.tools)
            if not required_tools.issubset(agent_tools):
                return False
        
        # Check domains
        if required_domains:
            agent_domains = set(self.domains)
            if not required_domains.issubset(agent_domains):
                return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "agent_id": self.agent_id,
            "type": self.type.value,
            "role": self.role.value,
            "description": self.description,
            "capabilities": list(self.capabilities),
            "domains": self.domains,
            "tools": self.tools,
            "model_preference": self.model_preference,
            "max_supervised_agents": self.max_supervised_agents,
            "metadata": self.metadata
        }


@dataclass
class CoordinationPattern:
    """Coordination pattern definition"""
    pattern_id: str
    description: str
    topology: str  # tree, mesh, linear, star
    communication: str  # top_down, broadcast, sequential, shared_state
    decision_making: str  # centralized, consensus, local, opportunistic


@dataclass
class AgentPolicies:
    """Agent execution policies"""
    max_tokens_per_turn: int = 8000
    max_tool_calls_per_turn: int = 10
    max_turns: int = 50
    timeout_seconds: int = 300
    require_tool_confirmation: bool = False
    dangerous_tools_require_approval: bool = True
    max_concurrent_tools: int = 3
    confidence_threshold: float = 0.3
    escalate_on_failure: bool = True
    max_retries_before_escalation: int = 3


class AgentRegistry:
    """
    Centralized registry of all available agents.
    
    Provides:
    - Agent discovery and search
    - Capability-based filtering
    - Role-based selection
    - Coordination pattern management
    - Policy configuration
    """
    
    def __init__(self, yaml_path: Optional[Path] = None):
        """
        Initialize agent registry.
        
        Args:
            yaml_path: Optional path to agent_registry.yaml (auto-detected if None)
        """
        self._agents: Registry[AgentInfo] = Registry(
            name="agents",
            factory=self._agent_from_dict
        )
        self._agent_types: Dict[str, AgentTypeInfo] = {}
        self._agent_roles: Dict[str, AgentRoleInfo] = {}
        self._coordination_patterns: Dict[str, CoordinationPattern] = {}
        self._policies: Optional[AgentPolicies] = None
        
        # Load from YAML
        if yaml_path is None:
            yaml_path = Path(__file__).parent / "agent_registry.yaml"
        
        if yaml_path.exists():
            self.load_from_yaml(yaml_path)
        else:
            logger.warning(f"Agent registry YAML not found: {yaml_path}")
    
    def _agent_from_dict(self, data: Dict[str, Any]) -> AgentInfo:
        """Factory function to create AgentInfo from dict/YAML"""
        # Parse type
        type_str = data.get("type", "hybrid")
        try:
            agent_type = AgentType(type_str)
        except ValueError:
            agent_type = AgentType.HYBRID
            logger.warning(f"Unknown agent type '{type_str}', using HYBRID")
        
        # Parse role
        role_str = data.get("role", "executor")
        try:
            agent_role = AgentRole(role_str)
        except ValueError:
            agent_role = AgentRole.EXECUTOR
            logger.warning(f"Unknown agent role '{role_str}', using EXECUTOR")
        
        # Parse capabilities
        capabilities = set(data.get("capabilities", []))
        
        return AgentInfo(
            agent_id=data.get("name", data.get("agent_id", "unknown")),
            type=agent_type,
            role=agent_role,
            description=data.get("description", ""),
            capabilities=capabilities,
            domains=data.get("domains", []),
            tools=data.get("tools", []),
            model_preference=data.get("model_preference"),
            max_supervised_agents=data.get("max_supervised_agents"),
            metadata=data.get("metadata", {})
        )
    
    def load_from_yaml(self, yaml_path: Path) -> int:
        """Load agents, types, roles, patterns from YAML file"""
        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        loaded = 0
        
        # Load agent types
        agent_types = data.get("agent_types", {})
        for type_id, type_data in agent_types.items():
            self._agent_types[type_id] = AgentTypeInfo(
                type_id=type_id,
                description=type_data.get("description", ""),
                characteristics=type_data.get("characteristics", []),
                use_cases=type_data.get("use_cases", [])
            )
        
        # Load agent roles
        agent_roles = data.get("agent_roles", {})
        for role_id, role_data in agent_roles.items():
            # Parse authority level
            auth_str = role_data.get("authority_level", "medium")
            try:
                authority = AuthorityLevel(auth_str)
            except ValueError:
                authority = AuthorityLevel.MEDIUM
            
            self._agent_roles[role_id] = AgentRoleInfo(
                role_id=role_id,
                description=role_data.get("description", ""),
                authority_level=authority,
                can_delegate=role_data.get("can_delegate", False),
                can_supervise=role_data.get("can_supervise", False),
                domains_required=role_data.get("domains_required", False),
                read_only=role_data.get("read_only", False),
                advisory_only=role_data.get("advisory_only", False),
                requires_human=role_data.get("requires_human", False)
            )
        
        # Load predefined agents
        predefined = data.get("predefined_agents", {})
        for agent_id, agent_data in predefined.items():
            agent_data["name"] = agent_id  # Ensure agent_id is set
            try:
                agent_info = self._agent_from_dict(agent_data)
                # Tag with type and role
                tags = [agent_info.type.value, agent_info.role.value]
                self._agents.register(agent_id, agent_info, overwrite=True, tags=tags)
                loaded += 1
            except Exception as e:
                logger.error(f"Failed to load agent '{agent_id}': {e}")
        
        # Load coordination patterns
        patterns = data.get("coordination_patterns", {})
        for pattern_id, pattern_data in patterns.items():
            self._coordination_patterns[pattern_id] = CoordinationPattern(
                pattern_id=pattern_id,
                description=pattern_data.get("description", ""),
                topology=pattern_data.get("topology", ""),
                communication=pattern_data.get("communication", ""),
                decision_making=pattern_data.get("decision_making", "")
            )
        
        # Load policies
        policies_data = data.get("policies", {})
        if policies_data:
            resource_limits = policies_data.get("resource_limits", {})
            safety = policies_data.get("safety", {})
            escalation = policies_data.get("escalation", {})
            
            self._policies = AgentPolicies(
                max_tokens_per_turn=resource_limits.get("max_tokens_per_turn", 8000),
                max_tool_calls_per_turn=resource_limits.get("max_tool_calls_per_turn", 10),
                max_turns=resource_limits.get("max_turns", 50),
                timeout_seconds=resource_limits.get("timeout_seconds", 300),
                require_tool_confirmation=safety.get("require_tool_confirmation", False),
                dangerous_tools_require_approval=safety.get("dangerous_tools_require_approval", True),
                max_concurrent_tools=safety.get("max_concurrent_tools", 3),
                confidence_threshold=escalation.get("confidence_threshold", 0.3),
                escalate_on_failure=escalation.get("escalate_on_failure", True),
                max_retries_before_escalation=escalation.get("max_retries_before_escalation", 3)
            )
        
        logger.info(f"Loaded {loaded} agents from {yaml_path}")
        return loaded
    
    def register_agent(
        self,
        agent_info: AgentInfo,
        overwrite: bool = False
    ) -> None:
        """
        Register an agent at runtime.
        
        Args:
            agent_info: AgentInfo instance
            overwrite: If True, allows overwriting existing agent
        """
        tags = [agent_info.type.value, agent_info.role.value]
        self._agents.register(
            agent_info.agent_id,
            agent_info,
            overwrite=overwrite,
            tags=tags
        )
    
    def get_agent(self, agent_id: str) -> Optional[AgentInfo]:
        """Get agent by ID"""
        return self._agents.get(agent_id)
    
    def list_agents(
        self,
        agent_type: Optional[AgentType] = None,
        agent_role: Optional[AgentRole] = None
    ) -> List[str]:
        """
        List all agent IDs, optionally filtered.
        
        Args:
            agent_type: Filter by agent type
            agent_role: Filter by agent role
        
        Returns:
            List of agent IDs
        """
        tags = []
        if agent_type:
            tags.append(agent_type.value)
        if agent_role:
            tags.append(agent_role.value)
        
        return self._agents.list(tags=tags if tags else None)
    
    def find_by_capability(
        self,
        *capabilities: str,
        agent_type: Optional[AgentType] = None,
        agent_role: Optional[AgentRole] = None
    ) -> List[AgentInfo]:
        """
        Find agents with specific capabilities.
        
        Args:
            *capabilities: Required capabilities (AND logic)
            agent_type: Optional type filter
            agent_role: Optional role filter
        
        Returns:
            List of matching AgentInfo objects
        """
        required_caps = set(capabilities)
        
        results = []
        for agent_id, agent in self._agents.items():
            # Check capabilities
            if required_caps and not required_caps.issubset(agent.capabilities):
                continue
            
            # Check type
            if agent_type and agent.type != agent_type:
                continue
            
            # Check role
            if agent_role and agent.role != agent_role:
                continue
            
            results.append(agent)
        
        return results
    
    def find_by_role(self, role: AgentRole) -> List[AgentInfo]:
        """Find all agents with a specific role"""
        return [
            agent for agent_id, agent in self._agents.items()
            if agent.role == role
        ]
    
    def find_by_domain(self, domain: str) -> List[AgentInfo]:
        """Find agents specialized in a domain"""
        return [
            agent for agent_id, agent in self._agents.items()
            if domain in agent.domains
        ]
    
    def get_agent_type_info(self, type_id: str) -> Optional[AgentTypeInfo]:
        """Get agent type definition"""
        return self._agent_types.get(type_id)
    
    def get_agent_role_info(self, role_id: str) -> Optional[AgentRoleInfo]:
        """Get agent role definition"""
        return self._agent_roles.get(role_id)
    
    def get_coordination_pattern(self, pattern_id: str) -> Optional[CoordinationPattern]:
        """Get coordination pattern"""
        return self._coordination_patterns.get(pattern_id)
    
    def list_coordination_patterns(self) -> List[str]:
        """List all coordination pattern IDs"""
        return list(self._coordination_patterns.keys())
    
    def get_policies(self) -> Optional[AgentPolicies]:
        """Get agent execution policies"""
        return self._policies
    
    def export_summary(self) -> Dict[str, Any]:
        """Export registry summary"""
        return {
            "total_agents": len(self._agents),
            "total_types": len(self._agent_types),
            "total_roles": len(self._agent_roles),
            "total_patterns": len(self._coordination_patterns),
            "types": {
                agent_type.value: len(self.list_agents(agent_type=agent_type))
                for agent_type in AgentType
            },
            "roles": {
                agent_role.value: len(self.list_agents(agent_role=agent_role))
                for agent_role in AgentRole
            },
            "patterns": list(self._coordination_patterns.keys()),
            "policies_configured": self._policies is not None
        }


# Singleton accessor
_agent_registry_instance: Optional[AgentRegistry] = None


def get_agent_registry(yaml_path: Optional[Path] = None) -> AgentRegistry:
    """
    Get the singleton AgentRegistry instance.
    
    Args:
        yaml_path: Optional path to agent_registry.yaml (only used on first call)
    
    Returns:
        AgentRegistry singleton
    """
    global _agent_registry_instance
    if _agent_registry_instance is None:
        _agent_registry_instance = AgentRegistry(yaml_path=yaml_path)
    return _agent_registry_instance


def reset_agent_registry() -> None:
    """Reset singleton instance (for testing)"""
    global _agent_registry_instance
    _agent_registry_instance = None

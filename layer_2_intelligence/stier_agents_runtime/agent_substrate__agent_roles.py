"""
Agent Roles System

Role-based capability and authority management.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Set, Any
import logging

from .schemas import AgentRole, RoleDefinition, AgentCapability


class AgentRolesSystem:
    """
    Role taxonomy and capability management system.
    
    Features:
    - Role definitions with capabilities
    - Role assignment
    - Role revocation
    - Capability verification
    - Authority level management
    - Resource limit enforcement
    - Role hierarchy
    
    Built-in Roles:
    - ORCHESTRATOR: Highest authority, coordination
    - SPECIALIST: Domain expert, specific tasks
    - RESEARCHER: Information gathering, analysis
    - EXECUTOR: Task execution, implementation
    - VALIDATOR: Quality assurance, verification
    - MONITOR: System monitoring, observability
    - COORDINATOR: Multi-agent coordination
    - ANALYST: Data analysis, insights
    - PLANNER: Planning, strategy
    - RESPONDER: Real-time response
    
    Usage:
        roles_system = AgentRolesSystem()
        
        # Assign role
        await roles_system.assign_role(
            agent_id="agent_123",
            role_type=AgentRole.SPECIALIST,
        )
        
        # Check capability
        has_capability = await roles_system.has_capability(
            agent_id="agent_123",
            capability="code_generation",
        )
    """
    
    def __init__(self):
        """Initialize roles system."""
        # Define built-in roles
        self._role_definitions = self._create_builtin_roles()
        
        # Agent role assignments
        self._agent_roles: Dict[str, Set[str]] = {}  # agent_id -> role_ids
        
        # Agent capabilities
        self._agent_capabilities: Dict[str, Dict[str, AgentCapability]] = {}
        
        # Custom role definitions
        self._custom_roles: Dict[str, RoleDefinition] = {}
        
        # Statistics
        self._stats = {
            "total_roles": len(self._role_definitions),
            "total_assignments": 0,
            "total_custom_roles": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def assign_role(
        self,
        agent_id: str,
        role_type: AgentRole,
        custom_role_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Assign role to agent.
        
        Args:
            agent_id: Agent identifier
            role_type: Role type
            custom_role_id: Custom role ID if role_type is CUSTOM
            
        Returns:
            Assignment result
        """
        # Get role definition
        if role_type == AgentRole.CUSTOM and custom_role_id:
            if custom_role_id not in self._custom_roles:
                return {
                    "success": False,
                    "reason": "Custom role not found",
                }
            role_def = self._custom_roles[custom_role_id]
        else:
            role_def = self._role_definitions.get(role_type)
            if not role_def:
                return {
                    "success": False,
                    "reason": "Role not found",
                }
        
        async with self._lock:
            if agent_id not in self._agent_roles:
                self._agent_roles[agent_id] = set()
            
            self._agent_roles[agent_id].add(role_def.role_id)
            self._stats["total_assignments"] += 1
        
        self._logger.info(f"Assigned role {role_def.name} to agent {agent_id}")
        
        return {
            "success": True,
            "agent_id": agent_id,
            "role_id": role_def.role_id,
            "capabilities": list(role_def.capabilities),
            "authority_level": role_def.authority_level,
        }
    
    async def revoke_role(
        self,
        agent_id: str,
        role_id: str,
    ) -> Dict[str, Any]:
        """
        Revoke role from agent.
        
        Args:
            agent_id: Agent identifier
            role_id: Role identifier
            
        Returns:
            Revocation result
        """
        if agent_id not in self._agent_roles:
            return {
                "success": False,
                "reason": "Agent has no roles",
            }
        
        async with self._lock:
            if role_id in self._agent_roles[agent_id]:
                self._agent_roles[agent_id].remove(role_id)
                self._stats["total_assignments"] -= 1
                
                self._logger.info(f"Revoked role {role_id} from agent {agent_id}")
                
                return {
                    "success": True,
                    "agent_id": agent_id,
                    "role_id": role_id,
                }
            else:
                return {
                    "success": False,
                    "reason": "Agent does not have this role",
                }
    
    async def get_roles(
        self,
        agent_id: str,
    ) -> List[RoleDefinition]:
        """
        Get all roles for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            List of role definitions
        """
        if agent_id not in self._agent_roles:
            return []
        
        roles = []
        for role_id in self._agent_roles[agent_id]:
            # Check builtin roles
            for role_def in self._role_definitions.values():
                if role_def.role_id == role_id:
                    roles.append(role_def)
                    break
            else:
                # Check custom roles
                if role_id in self._custom_roles:
                    roles.append(self._custom_roles[role_id])
        
        return roles
    
    async def has_capability(
        self,
        agent_id: str,
        capability: str,
    ) -> bool:
        """
        Check if agent has capability.
        
        Args:
            agent_id: Agent identifier
            capability: Capability name
            
        Returns:
            Whether agent has capability
        """
        roles = await self.get_roles(agent_id)
        
        for role in roles:
            if capability in role.capabilities:
                return True
        
        # Check individual capabilities
        if agent_id in self._agent_capabilities:
            if capability in self._agent_capabilities[agent_id]:
                return True
        
        return False
    
    async def get_authority_level(
        self,
        agent_id: str,
    ) -> int:
        """
        Get maximum authority level for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Maximum authority level (0-10)
        """
        roles = await self.get_roles(agent_id)
        
        if not roles:
            return 0
        
        return max(role.authority_level for role in roles)
    
    async def add_capability(
        self,
        agent_id: str,
        capability: AgentCapability,
    ) -> Dict[str, Any]:
        """
        Add individual capability to agent.
        
        Args:
            agent_id: Agent identifier
            capability: Capability definition
            
        Returns:
            Addition result
        """
        async with self._lock:
            if agent_id not in self._agent_capabilities:
                self._agent_capabilities[agent_id] = {}
            
            self._agent_capabilities[agent_id][capability.capability_id] = capability
        
        self._logger.info(
            f"Added capability {capability.name} to agent {agent_id} "
            f"(proficiency={capability.proficiency:.2f})"
        )
        
        return {
            "success": True,
            "agent_id": agent_id,
            "capability_id": capability.capability_id,
        }
    
    async def verify_capability(
        self,
        agent_id: str,
        capability_id: str,
    ) -> Dict[str, Any]:
        """
        Mark capability as verified.
        
        Args:
            agent_id: Agent identifier
            capability_id: Capability identifier
            
        Returns:
            Verification result
        """
        if agent_id not in self._agent_capabilities:
            return {
                "success": False,
                "reason": "Agent has no capabilities",
            }
        
        if capability_id not in self._agent_capabilities[agent_id]:
            return {
                "success": False,
                "reason": "Capability not found",
            }
        
        async with self._lock:
            capability = self._agent_capabilities[agent_id][capability_id]
            capability.verified = True
        
        return {
            "success": True,
            "agent_id": agent_id,
            "capability_id": capability_id,
        }
    
    async def create_custom_role(
        self,
        role_definition: RoleDefinition,
    ) -> Dict[str, Any]:
        """
        Create custom role definition.
        
        Args:
            role_definition: Role definition
            
        Returns:
            Creation result
        """
        async with self._lock:
            self._custom_roles[role_definition.role_id] = role_definition
            self._stats["total_custom_roles"] += 1
            self._stats["total_roles"] += 1
        
        self._logger.info(f"Created custom role: {role_definition.name}")
        
        return {
            "success": True,
            "role_id": role_definition.role_id,
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get roles system statistics."""
        async with self._lock:
            return dict(self._stats)
    
    def _create_builtin_roles(self) -> Dict[AgentRole, RoleDefinition]:
        """Create built-in role definitions."""
        roles = {
            AgentRole.ORCHESTRATOR: RoleDefinition(
                role_id="role_orchestrator",
                role_type=AgentRole.ORCHESTRATOR,
                name="Orchestrator",
                description="Highest authority agent for coordination and control",
                capabilities={
                    "agent_spawn", "agent_control", "resource_allocation",
                    "task_delegation", "system_oversight", "policy_enforcement",
                },
                authority_level=10,
                resource_limits={"memory": "unlimited", "compute": "unlimited"},
            ),
            AgentRole.SPECIALIST: RoleDefinition(
                role_id="role_specialist",
                role_type=AgentRole.SPECIALIST,
                name="Specialist",
                description="Domain expert for specific tasks",
                capabilities={
                    "task_execution", "problem_solving", "domain_expertise",
                    "optimization", "quality_assurance",
                },
                authority_level=7,
                resource_limits={"memory": "10GB", "compute": "high"},
            ),
            AgentRole.RESEARCHER: RoleDefinition(
                role_id="role_researcher",
                role_type=AgentRole.RESEARCHER,
                name="Researcher",
                description="Information gathering and analysis",
                capabilities={
                    "web_search", "data_collection", "analysis", "synthesis",
                    "knowledge_extraction", "literature_review",
                },
                authority_level=5,
                resource_limits={"memory": "5GB", "compute": "medium"},
            ),
            AgentRole.EXECUTOR: RoleDefinition(
                role_id="role_executor",
                role_type=AgentRole.EXECUTOR,
                name="Executor",
                description="Task execution and implementation",
                capabilities={
                    "task_execution", "implementation", "automation",
                    "scripting", "tool_usage",
                },
                authority_level=6,
                resource_limits={"memory": "5GB", "compute": "medium"},
            ),
            AgentRole.VALIDATOR: RoleDefinition(
                role_id="role_validator",
                role_type=AgentRole.VALIDATOR,
                name="Validator",
                description="Quality assurance and verification",
                capabilities={
                    "validation", "testing", "verification", "quality_check",
                    "compliance_check", "error_detection",
                },
                authority_level=6,
                resource_limits={"memory": "3GB", "compute": "medium"},
            ),
            AgentRole.MONITOR: RoleDefinition(
                role_id="role_monitor",
                role_type=AgentRole.MONITOR,
                name="Monitor",
                description="System monitoring and observability",
                capabilities={
                    "monitoring", "metrics_collection", "alerting",
                    "log_analysis", "health_check", "performance_tracking",
                },
                authority_level=5,
                resource_limits={"memory": "2GB", "compute": "low"},
            ),
            AgentRole.COORDINATOR: RoleDefinition(
                role_id="role_coordinator",
                role_type=AgentRole.COORDINATOR,
                name="Coordinator",
                description="Multi-agent coordination",
                capabilities={
                    "coordination", "communication", "consensus_building",
                    "conflict_resolution", "workflow_management",
                },
                authority_level=8,
                resource_limits={"memory": "5GB", "compute": "medium"},
            ),
            AgentRole.ANALYST: RoleDefinition(
                role_id="role_analyst",
                role_type=AgentRole.ANALYST,
                name="Analyst",
                description="Data analysis and insights",
                capabilities={
                    "data_analysis", "statistical_analysis", "visualization",
                    "insight_generation", "pattern_recognition",
                },
                authority_level=6,
                resource_limits={"memory": "5GB", "compute": "high"},
            ),
            AgentRole.PLANNER: RoleDefinition(
                role_id="role_planner",
                role_type=AgentRole.PLANNER,
                name="Planner",
                description="Planning and strategy",
                capabilities={
                    "planning", "strategy", "goal_setting", "path_finding",
                    "optimization", "scenario_analysis",
                },
                authority_level=7,
                resource_limits={"memory": "5GB", "compute": "medium"},
            ),
            AgentRole.RESPONDER: RoleDefinition(
                role_id="role_responder",
                role_type=AgentRole.RESPONDER,
                name="Responder",
                description="Real-time response",
                capabilities={
                    "response_generation", "real_time_processing",
                    "user_interaction", "query_handling",
                },
                authority_level=5,
                resource_limits={"memory": "3GB", "compute": "medium"},
            ),
        }
        
        return roles

"""
Core Agent Supervision Module

Multi-agent orchestration and supervision framework.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time

# Handle relative import for BaseModule - try both patterns
try:
    from ...base_module import BaseModule
except (ImportError, ValueError):
    # If relative import fails, try absolute
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except ImportError:
        # Fallback: create minimal BaseModule
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class SupervisionStrategy(Enum):
    """Supervision strategies"""
    HIERARCHICAL = "hierarchical"
    DEMOCRATIC = "democratic"
    ROUND_ROBIN = "round_robin"
    CAPABILITY_BASED = "capability_based"
    WORKLOAD_BALANCED = "workload_balanced"


class AgentStatus(Enum):
    """Agent operational status"""
    IDLE = "idle"
    BUSY = "busy"
    WAITING = "waiting"
    FAILED = "failed"
    OFFLINE = "offline"


@dataclass
class AgentAssignment:
    """Task assignment to agent"""
    agent_id: str
    task_id: str
    task_description: str
    priority: int = 1
    assigned_at: datetime = field(default_factory=datetime.now)
    deadline: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_overdue(self) -> bool:
        """Check if assignment is overdue"""
        if self.deadline:
            return datetime.now() > self.deadline
        return False


@dataclass
class CoordinationResult:
    """Result of agent coordination"""
    task_id: str
    agents_involved: List[str]
    primary_agent: str
    result: Any
    success: bool
    execution_time: float
    handoffs: int = 0
    timestamp: datetime = field(default_factory=datetime.now)


class SupervisorAgent:
    """
    Supervisor agent for coordinating multiple sub-agents.
    
    Features:
    - Agent registration and tracking
    - Task distribution
    - Status monitoring
    - Result aggregation
    """
    
    def __init__(
        self,
        supervisor_id: str,
        strategy: SupervisionStrategy = SupervisionStrategy.CAPABILITY_BASED
    ):
        self.supervisor_id = supervisor_id
        self.strategy = strategy
        
        # Agent registry
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.agent_status: Dict[str, AgentStatus] = {}
        self.agent_capabilities: Dict[str, List[str]] = {}
        
        # Task management
        self.active_assignments: Dict[str, AgentAssignment] = {}
        self.completed_tasks: List[CoordinationResult] = []
        
        # Statistics
        self.stats = {
            'total_tasks': 0,
            'successful_tasks': 0,
            'failed_tasks': 0,
            'total_handoffs': 0,
            'by_agent': {}
        }
    
    def register_agent(
        self,
        agent_id: str,
        capabilities: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Register agent with supervisor"""
        self.agents[agent_id] = {
            'capabilities': capabilities,
            'metadata': metadata or {},
            'registered_at': datetime.now()
        }
        self.agent_status[agent_id] = AgentStatus.IDLE
        self.agent_capabilities[agent_id] = capabilities
        
        # Initialize agent stats
        self.stats['by_agent'][agent_id] = {
            'tasks_completed': 0,
            'tasks_failed': 0,
            'total_execution_time': 0.0
        }
    
    def assign_task(
        self,
        task_id: str,
        task_description: str,
        required_capability: Optional[str] = None,
        priority: int = 1
    ) -> Optional[AgentAssignment]:
        """Assign task to appropriate agent"""
        # Select agent based on strategy
        agent_id = self._select_agent(required_capability)
        
        if not agent_id:
            return None
        
        # Create assignment
        assignment = AgentAssignment(
            agent_id=agent_id,
            task_id=task_id,
            task_description=task_description,
            priority=priority
        )
        
        self.active_assignments[task_id] = assignment
        self.agent_status[agent_id] = AgentStatus.BUSY
        self.stats['total_tasks'] += 1
        
        return assignment
    
    def _select_agent(self, required_capability: Optional[str] = None) -> Optional[str]:
        """Select agent based on supervision strategy"""
        if self.strategy == SupervisionStrategy.CAPABILITY_BASED:
            return self._select_by_capability(required_capability)
        elif self.strategy == SupervisionStrategy.WORKLOAD_BALANCED:
            return self._select_by_workload()
        elif self.strategy == SupervisionStrategy.ROUND_ROBIN:
            return self._select_round_robin()
        else:
            # Default to first available
            return self._select_first_available()
    
    def _select_by_capability(self, capability: Optional[str]) -> Optional[str]:
        """Select agent with matching capability"""
        if not capability:
            return self._select_first_available()
        
        # Find agents with capability
        candidates = [
            agent_id for agent_id, caps in self.agent_capabilities.items()
            if capability in caps and self.agent_status[agent_id] == AgentStatus.IDLE
        ]
        
        return candidates[0] if candidates else None
    
    def _select_by_workload(self) -> Optional[str]:
        """Select agent with lowest workload"""
        # Count active tasks per agent
        workload = {agent_id: 0 for agent_id in self.agents}
        
        for assignment in self.active_assignments.values():
            workload[assignment.agent_id] = workload.get(assignment.agent_id, 0) + 1
        
        # Select agent with minimum workload
        available = [
            agent_id for agent_id in self.agents
            if self.agent_status[agent_id] == AgentStatus.IDLE
        ]
        
        if available:
            return min(available, key=lambda x: workload[x])
        
        return None
    
    def _select_round_robin(self) -> Optional[str]:
        """Select agent in round-robin fashion"""
        idle_agents = [
            agent_id for agent_id in self.agents
            if self.agent_status[agent_id] == AgentStatus.IDLE
        ]
        
        if idle_agents:
            # Simple rotation based on total tasks
            index = self.stats['total_tasks'] % len(idle_agents)
            return idle_agents[index]
        
        return None
    
    def _select_first_available(self) -> Optional[str]:
        """Select first available agent"""
        for agent_id, status in self.agent_status.items():
            if status == AgentStatus.IDLE:
                return agent_id
        return None
    
    def complete_task(
        self,
        task_id: str,
        result: Any,
        success: bool = True
    ) -> None:
        """Mark task as completed"""
        if task_id not in self.active_assignments:
            return
        
        assignment = self.active_assignments[task_id]
        agent_id = assignment.agent_id
        
        # Calculate execution time
        execution_time = (datetime.now() - assignment.assigned_at).total_seconds()
        
        # Create result
        coord_result = CoordinationResult(
            task_id=task_id,
            agents_involved=[agent_id],
            primary_agent=agent_id,
            result=result,
            success=success,
            execution_time=execution_time
        )
        
        self.completed_tasks.append(coord_result)
        
        # Update agent status
        self.agent_status[agent_id] = AgentStatus.IDLE
        
        # Update stats
        if success:
            self.stats['successful_tasks'] += 1
            self.stats['by_agent'][agent_id]['tasks_completed'] += 1
        else:
            self.stats['failed_tasks'] += 1
            self.stats['by_agent'][agent_id]['tasks_failed'] += 1
        
        self.stats['by_agent'][agent_id]['total_execution_time'] += execution_time
        
        # Remove from active
        del self.active_assignments[task_id]
    
    def get_agent_status(self, agent_id: str) -> Optional[AgentStatus]:
        """Get current status of agent"""
        return self.agent_status.get(agent_id)
    
    def get_supervision_summary(self) -> Dict[str, Any]:
        """Get supervision statistics"""
        return {
            'supervisor_id': self.supervisor_id,
            'strategy': self.strategy.value,
            'total_agents': len(self.agents),
            'active_tasks': len(self.active_assignments),
            'completed_tasks': len(self.completed_tasks),
            'stats': self.stats
        }


class AgentSupervisionModule(BaseModule):
    """
    Agent supervision and coordination framework.
    
    Features:
    - Multi-agent orchestration
    - Supervisor patterns (hierarchical, democratic, round-robin)
    - Task distribution and workload balancing
    - Agent handoff coordination
    - Interrupt handling
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Configuration
        self.default_strategy = SupervisionStrategy[config.get('default_strategy', 'CAPABILITY_BASED')] if config else SupervisionStrategy.CAPABILITY_BASED
        self.enable_handoffs = config.get('enable_handoffs', True) if config else True
        self.max_concurrent_tasks = config.get('max_concurrent_tasks', 10) if config else 10
        
        # Supervisors
        self.supervisors: Dict[str, SupervisorAgent] = {}
        
        # Global statistics
        self.stats = {
            'total_supervisors': 0,
            'total_coordinated_tasks': 0,
            'total_handoffs': 0,
            'average_execution_time': 0.0
        }
    
    def create_supervisor(
        self,
        supervisor_id: str,
        strategy: Optional[SupervisionStrategy] = None
    ) -> SupervisorAgent:
        """Create new supervisor agent"""
        strategy = strategy or self.default_strategy
        
        supervisor = SupervisorAgent(supervisor_id, strategy)
        self.supervisors[supervisor_id] = supervisor
        
        self.stats['total_supervisors'] += 1
        
        return supervisor
    
    def register_agent(
        self,
        supervisor_id: str,
        agent_id: str,
        capabilities: List[str]
    ) -> bool:
        """Register agent with supervisor"""
        supervisor = self.supervisors.get(supervisor_id)
        
        if supervisor:
            supervisor.register_agent(agent_id, capabilities)
            return True
        
        return False
    
    def coordinate_task(
        self,
        supervisor_id: str,
        task_id: str,
        task_description: str,
        required_capability: Optional[str] = None
    ) -> Optional[AgentAssignment]:
        """Coordinate task through supervisor"""
        supervisor = self.supervisors.get(supervisor_id)
        
        if supervisor:
            assignment = supervisor.assign_task(
                task_id,
                task_description,
                required_capability
            )
            
            if assignment:
                self.stats['total_coordinated_tasks'] += 1
            
            return assignment
        
        return None
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute supervision operations"""
        action = inputs.get('action', 'create_supervisor')
        
        if action == 'create_supervisor':
            supervisor_id = inputs.get('supervisor_id', f"supervisor_{int(time.time())}")
            strategy = SupervisionStrategy[inputs.get('strategy', 'CAPABILITY_BASED')]
            
            supervisor = self.create_supervisor(supervisor_id, strategy)
            return {'supervisor': supervisor, 'supervisor_id': supervisor_id}
        
        elif action == 'register_agent':
            supervisor_id = inputs.get('supervisor_id')
            agent_id = inputs.get('agent_id')
            capabilities = inputs.get('capabilities', [])
            
            success = self.register_agent(supervisor_id, agent_id, capabilities)
            return {'success': success}
        
        elif action == 'assign_task':
            supervisor_id = inputs.get('supervisor_id')
            task_id = inputs.get('task_id')
            task_description = inputs.get('task_description', '')
            capability = inputs.get('required_capability')
            
            assignment = self.coordinate_task(
                supervisor_id,
                task_id,
                task_description,
                capability
            )
            return {'assignment': assignment}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'supervisor': 'SupervisorAgent',
            'supervisor_id': 'str',
            'assignment': 'AgentAssignment',
            'success': 'bool',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_agentic_workflows(self, agentic_module) -> Dict[str, Any]:
        """Integration with Agentic Workflows"""
        return {
            'supervise_agents': lambda agents: self.create_supervisor(
                f"workflow_supervisor_{int(time.time())}"
            ),
            'coordinate_workflow': lambda workflow_id, agents: [
                self.register_agent(workflow_id, agent['id'], agent['capabilities'])
                for agent in agents
            ],
            'distribute_tasks': lambda supervisor_id, tasks: [
                self.coordinate_task(supervisor_id, task['id'], task['description'])
                for task in tasks
            ],
            'monitor_execution': lambda supervisor_id: self.supervisors.get(supervisor_id).get_supervision_summary() if supervisor_id in self.supervisors else None
        }
    
    def integrate_with_state_machine(self, state_machine_module) -> Dict[str, Any]:
        """Integration with State Machine"""
        return {
            'supervise_graph_execution': lambda graph_id: self.create_supervisor(
                f"graph_{graph_id}"
            ),
            'coordinate_nodes': lambda supervisor_id, nodes: [
                self.register_agent(supervisor_id, node['id'], node['capabilities'])
                for node in nodes
            ],
            'route_to_agent': lambda supervisor_id, node_id, task: self.coordinate_task(
                supervisor_id,
                f"{node_id}_{task['id']}",
                task['description']
            ),
            'track_execution_flow': lambda supervisor_id: self.supervisors[supervisor_id].completed_tasks if supervisor_id in self.supervisors else []
        }
    
    def integrate_with_tool_execution(self, tool_module) -> Dict[str, Any]:
        """Integration with Tool Execution"""
        return {
            'supervise_tool_calls': lambda tools: self.create_supervisor(
                f"tool_supervisor_{int(time.time())}"
            ),
            'assign_tool_execution': lambda supervisor_id, tool_id, task: self.coordinate_task(
                supervisor_id,
                f"tool_{tool_id}",
                f"Execute: {task}"
            ),
            'balance_tool_load': lambda supervisor_id: self.supervisors.get(supervisor_id),
            'track_tool_usage': lambda supervisor_id: self.supervisors[supervisor_id].stats if supervisor_id in self.supervisors else {}
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability"""
        return {
            'trace_supervision': lambda supervisor_id: observability_module.create_trace(
                f"supervisor_{supervisor_id}"
            ),
            'log_assignments': lambda assignment: observability_module.log_event({
                'type': 'agent_assignment',
                'agent_id': assignment.agent_id,
                'task_id': assignment.task_id
            }),
            'monitor_coordination': lambda: observability_module.record_metrics(self.stats),
            'track_agent_health': lambda supervisor_id: [
                observability_module.record_metrics({
                    f'agent_{agent_id}_status': status.value
                })
                for agent_id, status in self.supervisors[supervisor_id].agent_status.items()
            ] if supervisor_id in self.supervisors else []
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """Integration with Production Monitor"""
        return {
            'monitor_supervisors': lambda: monitor_module.track_components(
                list(self.supervisors.keys())
            ),
            'alert_on_failures': lambda supervisor_id: monitor_module.create_alert(
                f"Supervisor {supervisor_id} has failed tasks"
            ) if supervisor_id in self.supervisors and self.supervisors[supervisor_id].stats['failed_tasks'] > 0 else None,
            'track_performance': lambda supervisor_id: monitor_module.record_metrics({
                'tasks_per_second': self.supervisors[supervisor_id].stats['successful_tasks'] / max(1, len(self.supervisors[supervisor_id].completed_tasks))
            }) if supervisor_id in self.supervisors else None,
            'health_check': lambda supervisor_id: all(
                status != AgentStatus.FAILED
                for status in self.supervisors[supervisor_id].agent_status.values()
            ) if supervisor_id in self.supervisors else False
        }

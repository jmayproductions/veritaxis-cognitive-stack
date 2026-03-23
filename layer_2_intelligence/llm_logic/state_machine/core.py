"""
Core State Machine & Graph Execution Module

Graph-based workflow orchestration with state management.
"""

from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for state_machine"""
            def __init__(self):
                pass


class GraphState(Enum):
    """Graph execution states"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


@dataclass
class StateReducer:
    """State reducer function definition"""
    reducer_id: str
    field_name: str
    reducer_function: Callable[[Any, Any], Any]
    
    def apply(self, current_value: Any, new_value: Any) -> Any:
        """Apply reducer to combine values"""
        return self.reducer_function(current_value, new_value)


@dataclass
class GraphNode:
    """Node in the state graph"""
    node_id: str
    name: str
    node_function: Callable
    node_type: str = "action"  # action, conditional, transform
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Execution tracking
    execution_count: int = 0
    total_execution_time: float = 0.0
    last_execution: Optional[datetime] = None


@dataclass
class GraphEdge:
    """Edge connecting nodes in graph"""
    edge_id: str
    source_node: str
    target_node: str
    condition: Optional[Callable] = None  # For conditional edges
    weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionResult:
    """Result from graph execution"""
    execution_id: str
    graph_id: str
    start_time: datetime
    end_time: Optional[datetime]
    state: GraphState
    final_state: Dict[str, Any]
    nodes_executed: List[str]
    execution_path: List[str]
    errors: List[str] = field(default_factory=list)
    checkpoints: List[str] = field(default_factory=list)


class StateGraph:
    """
    State graph for workflow execution.
    
    Features:
    - Node-based execution with state management
    - Conditional edges and routing
    - State reducers for value combination
    - Execution tracking and checkpointing
    """
    
    def __init__(
        self,
        graph_id: str,
        state_schema: Dict[str, type],
        reducers: Optional[Dict[str, StateReducer]] = None
    ):
        self.graph_id = graph_id
        self.state_schema = state_schema
        self.reducers = reducers or {}
        
        # Graph structure
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []
        self.entry_point: Optional[str] = None
        self.finish_nodes: List[str] = []
        
        # Current state
        self.current_state: Dict[str, Any] = {
            key: None for key in state_schema.keys()
        }
        
        # Execution tracking
        self.execution_history: List[ExecutionResult] = []
    
    def add_node(
        self,
        node_id: str,
        name: str,
        node_function: Callable,
        node_type: str = "action"
    ) -> GraphNode:
        """Add node to graph"""
        node = GraphNode(
            node_id=node_id,
            name=name,
            node_function=node_function,
            node_type=node_type
        )
        
        self.nodes[node_id] = node
        return node
    
    def add_edge(
        self,
        source_node: str,
        target_node: str,
        condition: Optional[Callable] = None
    ) -> GraphEdge:
        """Add edge between nodes"""
        edge = GraphEdge(
            edge_id=f"{source_node}_to_{target_node}",
            source_node=source_node,
            target_node=target_node,
            condition=condition
        )
        
        self.edges.append(edge)
        return edge
    
    def set_entry_point(self, node_id: str) -> None:
        """Set entry point node"""
        if node_id in self.nodes:
            self.entry_point = node_id
    
    def set_finish_node(self, node_id: str) -> None:
        """Mark node as finish node"""
        if node_id in self.nodes and node_id not in self.finish_nodes:
            self.finish_nodes.append(node_id)
    
    def execute(
        self,
        initial_state: Optional[Dict[str, Any]] = None,
        max_iterations: int = 100
    ) -> ExecutionResult:
        """Execute graph from entry point"""
        execution_id = f"exec_{self.graph_id}_{int(time.time())}"
        start_time = datetime.now()
        
        # Initialize state
        if initial_state:
            self.current_state.update(initial_state)
        
        # Tracking
        nodes_executed = []
        execution_path = []
        errors = []
        
        # Start from entry point
        current_node_id = self.entry_point
        iterations = 0
        
        while current_node_id and iterations < max_iterations:
            if current_node_id not in self.nodes:
                errors.append(f"Node {current_node_id} not found")
                break
            
            # Execute node
            node = self.nodes[current_node_id]
            try:
                node_start = time.time()
                
                # Execute node function with current state
                node_output = node.node_function(self.current_state)
                
                # Update state using reducers
                if isinstance(node_output, dict):
                    for key, value in node_output.items():
                        if key in self.reducers:
                            # Apply reducer
                            reducer = self.reducers[key]
                            current_value = self.current_state.get(key)
                            self.current_state[key] = reducer.apply(current_value, value)
                        else:
                            # Direct assignment
                            self.current_state[key] = value
                
                # Track execution
                node.execution_count += 1
                node.total_execution_time += time.time() - node_start
                node.last_execution = datetime.now()
                
                nodes_executed.append(current_node_id)
                execution_path.append(current_node_id)
                
                # Check if finish node
                if current_node_id in self.finish_nodes:
                    break
                
                # Find next node
                current_node_id = self._get_next_node(current_node_id, self.current_state)
                
            except Exception as e:
                errors.append(f"Error in node {current_node_id}: {str(e)}")
                break
            
            iterations += 1
        
        # Create result
        end_time = datetime.now()
        state = GraphState.COMPLETED if not errors else GraphState.FAILED
        
        result = ExecutionResult(
            execution_id=execution_id,
            graph_id=self.graph_id,
            start_time=start_time,
            end_time=end_time,
            state=state,
            final_state=self.current_state.copy(),
            nodes_executed=nodes_executed,
            execution_path=execution_path,
            errors=errors
        )
        
        self.execution_history.append(result)
        return result
    
    def _get_next_node(
        self,
        current_node_id: str,
        state: Dict[str, Any]
    ) -> Optional[str]:
        """Get next node based on edges and conditions"""
        # Find outgoing edges
        for edge in self.edges:
            if edge.source_node == current_node_id:
                # Check condition if exists
                if edge.condition:
                    try:
                        if edge.condition(state):
                            return edge.target_node
                    except Exception:
                        continue
                else:
                    # No condition - take edge
                    return edge.target_node
        
        return None
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get graph execution statistics"""
        total_executions = len(self.execution_history)
        successful = sum(1 for r in self.execution_history if r.state == GraphState.COMPLETED)
        
        # Node stats
        node_stats = {}
        for node_id, node in self.nodes.items():
            avg_time = 0.0
            if node.execution_count > 0:
                avg_time = node.total_execution_time / node.execution_count
            
            node_stats[node_id] = {
                'execution_count': node.execution_count,
                'total_time': node.total_execution_time,
                'avg_time': avg_time,
                'last_execution': node.last_execution
            }
        
        return {
            'graph_id': self.graph_id,
            'total_executions': total_executions,
            'successful_executions': successful,
            'failed_executions': total_executions - successful,
            'success_rate': successful / total_executions if total_executions > 0 else 0.0,
            'node_count': len(self.nodes),
            'edge_count': len(self.edges),
            'node_stats': node_stats
        }


class StateMachineModule(BaseModule):
    """
    State machine and graph execution framework.
    
    Features:
    - State graph creation and management
    - Node-based workflow execution
    - State reducers for value combination
    - Conditional routing and branching
    - Execution tracking and analytics
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.graphs: Dict[str, StateGraph] = {}
        self.reducers: Dict[str, StateReducer] = {}
        
        # Configuration
        self.max_iterations = config.get('max_iterations', 100) if config else 100
        self.enable_checkpointing = config.get('enable_checkpointing', True) if config else True
        
        # Statistics
        self.stats = {
            'total_graphs': 0,
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'total_nodes_executed': 0
        }
        
        # Register common reducers
        self._register_common_reducers()
    
    def _register_common_reducers(self) -> None:
        """Register commonly used reducers"""
        # Append reducer (for lists)
        self.register_reducer(
            'append',
            'messages',
            lambda current, new: (current or []) + ([new] if not isinstance(new, list) else new)
        )
        
        # Add reducer (for numbers)
        self.register_reducer(
            'add',
            'count',
            lambda current, new: (current or 0) + new
        )
        
        # Replace reducer (default)
        self.register_reducer(
            'replace',
            'value',
            lambda current, new: new
        )
    
    def register_reducer(
        self,
        reducer_id: str,
        field_name: str,
        reducer_function: Callable
    ) -> StateReducer:
        """Register a state reducer"""
        reducer = StateReducer(
            reducer_id=reducer_id,
            field_name=field_name,
            reducer_function=reducer_function
        )
        
        self.reducers[reducer_id] = reducer
        return reducer
    
    def create_graph(
        self,
        graph_id: str,
        state_schema: Dict[str, type],
        reducer_ids: Optional[List[str]] = None
    ) -> StateGraph:
        """Create a new state graph"""
        # Get reducers
        graph_reducers = {}
        if reducer_ids:
            for reducer_id in reducer_ids:
                if reducer_id in self.reducers:
                    reducer = self.reducers[reducer_id]
                    graph_reducers[reducer.field_name] = reducer
        
        graph = StateGraph(
            graph_id=graph_id,
            state_schema=state_schema,
            reducers=graph_reducers
        )
        
        self.graphs[graph_id] = graph
        self.stats['total_graphs'] += 1
        
        return graph
    
    def execute_graph(
        self,
        graph_id: str,
        initial_state: Optional[Dict[str, Any]] = None
    ) -> ExecutionResult:
        """Execute a state graph"""
        if graph_id not in self.graphs:
            raise ValueError(f"Graph {graph_id} not found")
        
        graph = self.graphs[graph_id]
        result = graph.execute(initial_state, self.max_iterations)
        
        # Update stats
        self.stats['total_executions'] += 1
        self.stats['total_nodes_executed'] += len(result.nodes_executed)
        
        if result.state == GraphState.COMPLETED:
            self.stats['successful_executions'] += 1
        else:
            self.stats['failed_executions'] += 1
        
        return result
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute state machine framework"""
        action = inputs.get('action', 'execute_graph')
        
        if action == 'execute_graph':
            graph_id = inputs.get('graph_id')
            initial_state = inputs.get('initial_state')
            
            result = self.execute_graph(graph_id, initial_state)
            return {
                'execution_result': result,
                'final_state': result.final_state
            }
        
        elif action == 'get_stats':
            graph_id = inputs.get('graph_id')
            if graph_id and graph_id in self.graphs:
                return {'stats': self.graphs[graph_id].get_execution_stats()}
            return {'stats': self.stats}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'execution_result': 'ExecutionResult',
            'final_state': 'Dict[str, Any]',
            'stats': 'Dict[str, Any]',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_agentic_workflows(self, agentic_module) -> Dict[str, Any]:
        """Integration with Agentic Workflows"""
        return {
            'create_agent_graph': lambda agent_id, tasks: self.create_graph(
                f"agent_{agent_id}",
                {'tasks': list, 'results': list, 'current_task': str}
            ),
            'execute_agent_workflow': lambda graph_id, tasks: self.execute_graph(
                graph_id,
                {'tasks': tasks, 'results': [], 'current_task': tasks[0] if tasks else None}
            ),
            'track_agent_state': lambda graph_id: self.graphs[graph_id].current_state,
            'checkpoint_agent_progress': lambda graph_id: self.graphs[graph_id].execution_history
        }
    
    def integrate_with_callback_events(self, callback_module) -> Dict[str, Any]:
        """Integration with Callback & Event System"""
        return {
            'emit_node_events': lambda node_id, event_type: callback_module.emit_event(
                event_type,
                {'node_id': node_id, 'graph_id': self.graphs.get(node_id)}
            ),
            'track_graph_execution': lambda graph_id: callback_module.create_event_stream(
                f"graph_{graph_id}_stream"
            ),
            'on_node_start': lambda graph_id, node_id: callback_module.on_chain_start(
                f"{graph_id}::{node_id}",
                self.graphs[graph_id].current_state
            ) if graph_id in self.graphs else None,
            'on_node_end': lambda graph_id, node_id, output: callback_module.on_chain_end(
                f"{graph_id}::{node_id}",
                output
            )
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_graph_execution': lambda graph_id: observability_module.create_trace(
                f"graph_{graph_id}",
                metadata={'type': 'state_graph'}
            ),
            'log_state_transitions': lambda graph_id, node_id: observability_module.log_event({
                'event_type': 'state_transition',
                'graph_id': graph_id,
                'node_id': node_id
            }),
            'track_execution_metrics': lambda: observability_module.record_metrics({
                'total_graph_executions': self.stats['total_executions'],
                'graph_success_rate': self.stats['successful_executions'] / max(self.stats['total_executions'], 1)
            }),
            'visualize_execution_path': lambda result: observability_module.create_visualization(
                result.execution_path
            )
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """Integration with Production Monitor"""
        return {
            'monitor_graph_health': lambda graph_id: monitor_module.track_metric(
                f"graph_{graph_id}_health",
                1.0
            ) if graph_id in self.graphs else None,
            'track_execution_time': lambda result: monitor_module.track_metric(
                'graph_execution_time',
                (result.end_time - result.start_time).total_seconds()
            ) if result.end_time else None,
            'alert_on_graph_failure': lambda result: monitor_module.create_alert(
                f"Graph execution failed: {result.graph_id}"
            ) if result.state == GraphState.FAILED else None,
            'detect_infinite_loops': lambda result: monitor_module.create_alert(
                f"Possible infinite loop in graph {result.graph_id}"
            ) if len(result.nodes_executed) > 50 else None
        }
    
    def integrate_with_advanced_reasoning(self, reasoning_module) -> Dict[str, Any]:
        """Integration with Advanced Reasoning"""
        return {
            'reason_over_graph_state': lambda graph_id: reasoning_module.analyze_state(
                self.graphs[graph_id].current_state
            ) if graph_id in self.graphs else None,
            'plan_execution_path': lambda graph_id, goal: reasoning_module.plan_steps(
                self.graphs[graph_id].current_state,
                goal
            ),
            'optimize_graph_structure': lambda graph_id: reasoning_module.suggest_optimizations(
                self.graphs[graph_id].get_execution_stats()
            ),
            'explain_execution_path': lambda result: reasoning_module.explain_reasoning(
                result.execution_path
            )
        }

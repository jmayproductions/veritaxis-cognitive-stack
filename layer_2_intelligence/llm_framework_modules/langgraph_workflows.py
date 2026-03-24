"""
🕸️ LangGraph-Inspired StateGraph Workflow Engine
State-based graph workflows with conditional routing, checkpointing, and human-in-the-loop

Based on: Oshin M. Learning LangChain 2025
"""

import asyncio
import logging
import json
import uuid
from typing import Dict, List, Any, Optional, Callable, Union, Set, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
import pickle
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class NodeStatus(Enum):
    """Status of a graph node execution"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    WAITING_HUMAN = "waiting_human"


class EdgeType(Enum):
    """Type of edge connection between nodes"""
    NORMAL = "normal"              # Standard sequential edge
    CONDITIONAL = "conditional"    # Conditional routing based on state
    PARALLEL = "parallel"          # Parallel execution branch
    MERGE = "merge"               # Merge point for parallel branches


class CheckpointStrategy(Enum):
    """When to save checkpoints"""
    NEVER = "never"
    AFTER_NODE = "after_node"
    AFTER_PHASE = "after_phase"
    ON_ERROR = "on_error"
    ALWAYS = "always"


@dataclass
class WorkflowState:
    """Persistent state that flows through the graph"""
    state_id: str
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    history: List[str] = field(default_factory=list)  # Node execution history
    errors: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def update(self, key: str, value: Any) -> None:
        """Update state data"""
        self.data[key] = value
        self.updated_at = datetime.now()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get state data"""
        return self.data.get(key, default)
    
    def add_history(self, node_id: str) -> None:
        """Add node to execution history"""
        self.history.append(f"{node_id}@{datetime.now().isoformat()}")
        self.updated_at = datetime.now()
    
    def add_error(self, node_id: str, error: str) -> None:
        """Add error to state"""
        self.errors.append({
            "node_id": node_id,
            "error": error,
            "timestamp": datetime.now().isoformat()
        })
        self.updated_at = datetime.now()


@dataclass
class GraphNode:
    """A node in the workflow graph"""
    node_id: str
    name: str
    node_type: str  # "process", "decision", "human_review", "merge"
    function: Optional[Callable] = None
    description: str = ""
    retry_count: int = 0
    max_retries: int = 3
    timeout_seconds: Optional[int] = None
    requires_human: bool = False
    parallel_safe: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    async def execute(self, state: WorkflowState) -> WorkflowState:
        """Execute the node's function"""
        if self.function is None:
            raise ValueError(f"Node {self.node_id} has no function")
        
        try:
            if asyncio.iscoroutinefunction(self.function):
                result = await self.function(state)
            else:
                result = self.function(state)
            
            return result if isinstance(result, WorkflowState) else state
            
        except Exception as e:
            logger.error(f"Node {self.node_id} execution failed: {e}")
            state.add_error(self.node_id, str(e))
            raise


@dataclass
class GraphEdge:
    """An edge connecting two nodes"""
    edge_id: str
    source: str  # Source node ID
    target: str  # Target node ID
    edge_type: EdgeType = EdgeType.NORMAL
    condition: Optional[Callable[[WorkflowState], bool]] = None
    priority: int = 0  # For sorting parallel edges
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def should_traverse(self, state: WorkflowState) -> bool:
        """Check if this edge should be traversed"""
        if self.condition is None:
            return True
        
        try:
            return self.condition(state)
        except Exception as e:
            logger.error(f"Edge condition failed: {e}")
            return False


@dataclass
class Checkpoint:
    """A saved checkpoint of workflow state"""
    checkpoint_id: str
    workflow_id: str
    state: WorkflowState
    current_node: Optional[str]
    completed_nodes: Set[str]
    pending_nodes: Set[str]
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        state_dict = {
            "state_id": self.state.state_id,
            "data": self.state.data,
            "metadata": self.state.metadata,
            "history": self.state.history,
            "errors": self.state.errors,
            "created_at": self.state.created_at.isoformat(),
            "updated_at": self.state.updated_at.isoformat()
        }
        return {
            "checkpoint_id": self.checkpoint_id,
            "workflow_id": self.workflow_id,
            "state": state_dict,
            "current_node": self.current_node,
            "completed_nodes": list(self.completed_nodes),
            "pending_nodes": list(self.pending_nodes),
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Checkpoint':
        """Create checkpoint from dictionary"""
        state_data = data["state"]
        state = WorkflowState(
            state_id=state_data["state_id"],
            data=state_data["data"],
            metadata=state_data["metadata"],
            history=state_data["history"],
            errors=state_data["errors"],
            created_at=datetime.fromisoformat(state_data["created_at"]),
            updated_at=datetime.fromisoformat(state_data["updated_at"])
        )
        
        return cls(
            checkpoint_id=data["checkpoint_id"],
            workflow_id=data["workflow_id"],
            state=state,
            current_node=data["current_node"],
            completed_nodes=set(data["completed_nodes"]),
            pending_nodes=set(data["pending_nodes"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            metadata=data["metadata"]
        )


class StateGraph:
    """
    State-based workflow graph with conditional routing and checkpointing
    
    Features:
    - Conditional edges based on state
    - Parallel execution with merge points
    - State persistence and checkpointing
    - Human-in-the-loop interrupts
    - Error handling and retries
    """
    
    def __init__(
        self,
        graph_id: str,
        name: str = "",
        checkpoint_strategy: CheckpointStrategy = CheckpointStrategy.AFTER_NODE,
        checkpoint_dir: Optional[Path] = None
    ):
        self.graph_id = graph_id
        self.name = name or graph_id
        self.checkpoint_strategy = checkpoint_strategy
        self.checkpoint_dir = checkpoint_dir or Path("checkpoints")
        self.checkpoint_dir.mkdir(exist_ok=True)
        
        # Graph structure
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []
        self.start_node: Optional[str] = None
        self.end_nodes: Set[str] = set()
        
        # Execution tracking
        self.current_workflow_id: Optional[str] = None
        self.completed_nodes: Set[str] = set()
        self.pending_nodes: Set[str] = set()
        self.failed_nodes: Set[str] = set()
        
        # Callbacks
        self.on_node_start: List[Callable] = []
        self.on_node_complete: List[Callable] = []
        self.on_checkpoint: List[Callable] = []
        
    def add_node(
        self,
        node_id: str,
        function: Callable,
        name: str = "",
        node_type: str = "process",
        requires_human: bool = False,
        **kwargs
    ) -> 'StateGraph':
        """Add a node to the graph"""
        node = GraphNode(
            node_id=node_id,
            name=name or node_id,
            node_type=node_type,
            function=function,
            requires_human=requires_human,
            **kwargs
        )
        self.nodes[node_id] = node
        return self
    
    def add_edge(
        self,
        source: str,
        target: str,
        edge_type: EdgeType = EdgeType.NORMAL,
        condition: Optional[Callable[[WorkflowState], bool]] = None
    ) -> 'StateGraph':
        """Add an edge between nodes"""
        edge = GraphEdge(
            edge_id=f"{source}->{target}",
            source=source,
            target=target,
            edge_type=edge_type,
            condition=condition
        )
        self.edges.append(edge)
        return self
    
    def add_conditional_edge(
        self,
        source: str,
        condition_map: Dict[str, Callable[[WorkflowState], bool]]
    ) -> 'StateGraph':
        """
        Add conditional edges from a source node
        
        Args:
            source: Source node ID
            condition_map: Dict mapping target node IDs to condition functions
        """
        for target, condition in condition_map.items():
            self.add_edge(source, target, EdgeType.CONDITIONAL, condition)
        return self
    
    def set_entry_point(self, node_id: str) -> 'StateGraph':
        """Set the starting node"""
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} not found")
        self.start_node = node_id
        return self
    
    def set_finish_point(self, node_id: str) -> 'StateGraph':
        """Mark a node as a valid end point"""
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} not found")
        self.end_nodes.add(node_id)
        return self
    
    async def run(
        self,
        initial_state: Optional[Dict[str, Any]] = None,
        resume_from: Optional[str] = None
    ) -> WorkflowState:
        """
        Execute the workflow graph
        
        Args:
            initial_state: Initial state data
            resume_from: Checkpoint ID to resume from
            
        Returns:
            Final workflow state
        """
        # Initialize or resume state
        if resume_from:
            state = await self._load_checkpoint(resume_from)
            logger.info(f"Resumed workflow from checkpoint {resume_from}")
        else:
            state = WorkflowState(
                state_id=str(uuid.uuid4()),
                data=initial_state or {}
            )
            self.current_workflow_id = str(uuid.uuid4())
            self.completed_nodes.clear()
            self.pending_nodes.clear()
            self.failed_nodes.clear()
        
        if not self.start_node:
            raise ValueError("No entry point set. Call set_entry_point() first.")
        
        # Execute graph
        try:
            current_nodes = [self.start_node]
            iteration = 0
            max_iterations = 100  # Prevent infinite loops
            
            while current_nodes and iteration < max_iterations:
                iteration += 1
                logger.debug(f"Iteration {iteration}: Processing nodes {current_nodes}")
                
                # Execute current batch of nodes (parallel execution possible)
                next_nodes = []
                
                for node_id in current_nodes:
                    if node_id in self.completed_nodes:
                        logger.debug(f"Skipping already completed node: {node_id}")
                        continue
                    
                    if node_id not in self.nodes:
                        logger.warning(f"Node {node_id} not found in graph")
                        continue
                    
                    node = self.nodes[node_id]
                    
                    # Check if requires human review
                    if node.requires_human and not state.get(f"human_approved_{node_id}"):
                        logger.info(f"Node {node_id} requires human review")
                        await self._save_checkpoint(state, node_id)
                        state.update(f"waiting_human_{node_id}", True)
                        # In real implementation, this would trigger UI/notification
                        # For now, we'll simulate approval
                        state.update(f"human_approved_{node_id}", True)
                    
                    # Execute node
                    try:
                        logger.info(f"Executing node: {node_id}")
                        
                        # Trigger callbacks
                        for callback in self.on_node_start:
                            if asyncio.iscoroutinefunction(callback):
                                await callback(node_id, state)
                            else:
                                callback(node_id, state)
                        
                        # Execute
                        state = await node.execute(state)
                        state.add_history(node_id)
                        self.completed_nodes.add(node_id)
                        logger.debug(f"Node {node_id} completed successfully")
                        
                        # Trigger callbacks
                        for callback in self.on_node_complete:
                            if asyncio.iscoroutinefunction(callback):
                                await callback(node_id, state)
                            else:
                                callback(node_id, state)
                        
                        # Save checkpoint if needed
                        if self._should_checkpoint():
                            await self._save_checkpoint(state, node_id)
                        
                        # Find next nodes
                        next_from_node = self._get_next_nodes(node_id, state)
                        logger.debug(f"Next nodes from {node_id}: {next_from_node}")
                        next_nodes.extend(next_from_node)
                        
                    except Exception as e:
                        logger.error(f"Node {node_id} failed: {e}")
                        self.failed_nodes.add(node_id)
                        state.add_error(node_id, str(e))
                        
                        # Handle retries
                        if node.retry_count < node.max_retries:
                            node.retry_count += 1
                            logger.info(f"Retrying node {node_id} ({node.retry_count}/{node.max_retries})")
                            next_nodes.append(node_id)
                        else:
                            # Save error checkpoint
                            await self._save_checkpoint(state, node_id)
                            raise
                
                # Remove duplicates and already completed nodes
                current_nodes = list(set(next_nodes) - self.completed_nodes)
                
                # Check if we've reached an end node
                if not current_nodes:
                    break
                
                if all(n in self.end_nodes for n in current_nodes if n in self.completed_nodes):
                    # Execute remaining end nodes
                    pass
            
            if iteration >= max_iterations:
                logger.warning(f"Workflow stopped after {max_iterations} iterations")
            
            logger.info(f"Workflow {self.graph_id} completed successfully")
            return state
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            if self.checkpoint_strategy in [CheckpointStrategy.ON_ERROR, CheckpointStrategy.ALWAYS]:
                await self._save_checkpoint(state, None)
            raise
    
    def _get_next_nodes(self, current_node: str, state: WorkflowState) -> List[str]:
        """Get next nodes to execute based on edges and conditions"""
        next_nodes = []
        
        for edge in self.edges:
            if edge.source == current_node and edge.should_traverse(state):
                next_nodes.append(edge.target)
        
        return next_nodes
    
    def _should_checkpoint(self) -> bool:
        """Determine if checkpoint should be saved"""
        return self.checkpoint_strategy in [
            CheckpointStrategy.AFTER_NODE,
            CheckpointStrategy.ALWAYS
        ]
    
    async def _save_checkpoint(self, state: WorkflowState, current_node: Optional[str]) -> str:
        """Save a checkpoint"""
        checkpoint = Checkpoint(
            checkpoint_id=str(uuid.uuid4()),
            workflow_id=self.current_workflow_id or str(uuid.uuid4()),
            state=state,
            current_node=current_node,
            completed_nodes=self.completed_nodes.copy(),
            pending_nodes=self.pending_nodes.copy(),
            metadata={"graph_id": self.graph_id}
        )
        
        # Save to disk
        checkpoint_path = self.checkpoint_dir / f"{checkpoint.checkpoint_id}.pkl"
        with open(checkpoint_path, 'wb') as f:
            pickle.dump(checkpoint, f)
        
        # Save JSON version for readability
        json_path = self.checkpoint_dir / f"{checkpoint.checkpoint_id}.json"
        with open(json_path, 'w') as f:
            json.dump(checkpoint.to_dict(), f, indent=2)
        
        logger.info(f"Checkpoint saved: {checkpoint.checkpoint_id}")
        
        # Trigger callbacks
        for callback in self.on_checkpoint:
            await callback(checkpoint)
        
        return checkpoint.checkpoint_id
    
    async def _load_checkpoint(self, checkpoint_id: str) -> WorkflowState:
        """Load a checkpoint"""
        checkpoint_path = self.checkpoint_dir / f"{checkpoint_id}.pkl"
        
        if not checkpoint_path.exists():
            raise FileNotFoundError(f"Checkpoint {checkpoint_id} not found")
        
        with open(checkpoint_path, 'rb') as f:
            checkpoint = pickle.load(f)
        
        # Restore execution state
        self.current_workflow_id = checkpoint.workflow_id
        self.completed_nodes = checkpoint.completed_nodes
        self.pending_nodes = checkpoint.pending_nodes
        
        return checkpoint.state
    
    def visualize(self) -> str:
        """Generate a text visualization of the graph"""
        lines = [f"StateGraph: {self.name} ({self.graph_id})", "=" * 60]
        
        lines.append(f"\nNodes ({len(self.nodes)}):")
        for node_id, node in self.nodes.items():
            marker = "→" if node_id == self.start_node else "○"
            marker = "■" if node_id in self.end_nodes else marker
            human = " [HUMAN REVIEW]" if node.requires_human else ""
            lines.append(f"  {marker} {node_id}: {node.name}{human}")
        
        lines.append(f"\nEdges ({len(self.edges)}):")
        for edge in self.edges:
            edge_symbol = "~~>" if edge.edge_type == EdgeType.CONDITIONAL else "-->"
            condition = " [CONDITIONAL]" if edge.condition else ""
            lines.append(f"  {edge.source} {edge_symbol} {edge.target}{condition}")
        
        return "\n".join(lines)


class WorkflowBuilder:
    """Fluent API for building complex workflows"""
    
    @staticmethod
    def create(graph_id: str, name: str = "") -> StateGraph:
        """Create a new workflow graph"""
        return StateGraph(graph_id, name)
    
    @staticmethod
    def sequential_workflow(
        workflow_id: str,
        steps: List[Tuple[str, Callable]],
        name: str = ""
    ) -> StateGraph:
        """Create a simple sequential workflow"""
        graph = StateGraph(workflow_id, name)
        
        previous_id = None
        for i, (step_name, step_func) in enumerate(steps):
            node_id = f"step_{i}_{step_name}"
            graph.add_node(node_id, step_func, name=step_name)
            
            if i == 0:
                graph.set_entry_point(node_id)
            else:
                graph.add_edge(previous_id, node_id)
            
            if i == len(steps) - 1:
                graph.set_finish_point(node_id)
            
            previous_id = node_id
        
        return graph
    
    @staticmethod
    def parallel_workflow(
        workflow_id: str,
        parallel_steps: List[List[Tuple[str, Callable]]],
        merge_func: Callable,
        name: str = ""
    ) -> StateGraph:
        """Create a workflow with parallel branches that merge"""
        graph = StateGraph(workflow_id, name)
        
        # Add start node
        start_id = "start"
        graph.add_node(start_id, lambda s: s, name="Start")
        graph.set_entry_point(start_id)
        
        # Add parallel branches
        branch_ends = []
        for branch_idx, branch_steps in enumerate(parallel_steps):
            previous_id = start_id
            
            for step_idx, (step_name, step_func) in enumerate(branch_steps):
                node_id = f"branch_{branch_idx}_step_{step_idx}_{step_name}"
                graph.add_node(node_id, step_func, name=step_name)
                graph.add_edge(previous_id, node_id, EdgeType.PARALLEL)
                previous_id = node_id
            
            branch_ends.append(previous_id)
        
        # Add merge node
        merge_id = "merge"
        graph.add_node(merge_id, merge_func, name="Merge", node_type="merge")
        
        for branch_end in branch_ends:
            graph.add_edge(branch_end, merge_id, EdgeType.MERGE)
        
        graph.set_finish_point(merge_id)
        
        return graph


# Example helper functions for common patterns

def create_decision_node(
    decision_func: Callable[[WorkflowState], str],
    branches: Dict[str, str]
) -> Tuple[Callable, Dict[str, Callable]]:
    """
    Create a decision node with conditional routing
    
    Args:
        decision_func: Function that returns branch key based on state
        branches: Dict mapping branch keys to target node IDs
        
    Returns:
        Tuple of (node_function, condition_map)
    """
    async def node_function(state: WorkflowState) -> WorkflowState:
        decision = decision_func(state)
        state.update("last_decision", decision)
        return state
    
    condition_map = {}
    for branch_key, target_node in branches.items():
        condition_map[target_node] = lambda s, key=branch_key: s.get("last_decision") == key
    
    return node_function, condition_map


def create_retry_wrapper(
    func: Callable,
    max_retries: int = 3,
    backoff_multiplier: float = 2.0
) -> Callable:
    """Wrap a function with retry logic"""
    async def wrapper(state: WorkflowState) -> WorkflowState:
        last_error = None
        
        for attempt in range(max_retries):
            try:
                if asyncio.iscoroutinefunction(func):
                    return await func(state)
                else:
                    return func(state)
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    wait_time = backoff_multiplier ** attempt
                    logger.warning(f"Attempt {attempt + 1} failed, retrying in {wait_time}s: {e}")
                    await asyncio.sleep(wait_time)
        
        raise last_error
    
    return wrapper


# Example: Forensic Investigation Workflow

def create_forensic_investigation_workflow() -> StateGraph:
    """Example: Multi-phase forensic investigation with conditional routing"""
    
    graph = StateGraph("forensic_investigation", "Forensic Investigation Workflow")
    
    # Phase 1: Evidence Collection
    async def collect_evidence(state: WorkflowState) -> WorkflowState:
        evidence_items = state.get("evidence_items", [])
        state.update("collected_count", len(evidence_items))
        state.update("collection_complete", True)
        return state
    
    # Phase 2: Initial Triage
    async def triage_evidence(state: WorkflowState) -> WorkflowState:
        collected = state.get("collected_count", 0)
        if collected > 10:
            state.update("case_complexity", "high")
        elif collected > 5:
            state.update("case_complexity", "medium")
        else:
            state.update("case_complexity", "low")
        return state
    
    # Phase 3a: Deep Analysis (for complex cases)
    async def deep_analysis(state: WorkflowState) -> WorkflowState:
        state.update("analysis_type", "deep")
        state.update("analysis_complete", True)
        return state
    
    # Phase 3b: Quick Analysis (for simple cases)
    async def quick_analysis(state: WorkflowState) -> WorkflowState:
        state.update("analysis_type", "quick")
        state.update("analysis_complete", True)
        return state
    
    # Phase 4: Report Generation
    async def generate_report(state: WorkflowState) -> WorkflowState:
        state.update("report_generated", True)
        return state
    
    # Build graph
    graph.add_node("collect", collect_evidence, name="Collect Evidence")
    graph.add_node("triage", triage_evidence, name="Triage Evidence")
    graph.add_node("deep_analysis", deep_analysis, name="Deep Analysis", requires_human=True)
    graph.add_node("quick_analysis", quick_analysis, name="Quick Analysis")
    graph.add_node("report", generate_report, name="Generate Report")
    
    # Add edges
    graph.set_entry_point("collect")
    graph.add_edge("collect", "triage")
    
    # Conditional routing based on complexity
    graph.add_conditional_edge("triage", {
        "deep_analysis": lambda s: s.get("case_complexity") in ["high", "medium"],
        "quick_analysis": lambda s: s.get("case_complexity") == "low"
    })
    
    graph.add_edge("deep_analysis", "report")
    graph.add_edge("quick_analysis", "report")
    graph.set_finish_point("report")
    
    return graph


if __name__ == "__main__":
    # Example usage
    async def main():
        # Create workflow
        workflow = create_forensic_investigation_workflow()
        
        print(workflow.visualize())
        print()
        
        # Run workflow
        initial_state = {
            "evidence_items": ["item_" + str(i) for i in range(12)],
            "case_id": "CASE-2025-001"
        }
        
        final_state = await workflow.run(initial_state)
        
        print("\nFinal State:")
        print(json.dumps(final_state.data, indent=2))
        print(f"\nExecution History: {final_state.history}")
    
    asyncio.run(main())

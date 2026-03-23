"""
Topology Builder — constructs a DAG execution plan from selected agents.

Node type assignment:
  extraction   → extractor
  analysis     → analyzer
  classification → analyzer
  construction → transformer
  transformation → transformer
  validation   → validator
  synthesis    → synthesizer
  simulation   → analyzer
  ranking      → analyzer

DAG ordering uses action_type depth levels so the graph is always acyclic.
Parallel batches are nodes at the same depth.
"""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any, Dict, List, Set, Tuple

from ..models import (
    AgentCandidate,
    ExecutionStrategy,
    NodeType,
    SubTask,
    SwarmEdge,
    SwarmNode,
    SwarmPlan,
)

# ── Depth levels drive execution order ───────────────────────────────────────

_DEPTH: dict[str, int] = {
    "extraction":     0,
    "analysis":       1,
    "classification": 1,
    "simulation":     1,
    "ranking":        1,
    "construction":   2,
    "transformation": 2,
    "synthesis":      3,
    "validation":     4,
}

_NODE_TYPE: dict[str, NodeType] = {
    "extraction":     NodeType.EXTRACTOR,
    "analysis":       NodeType.ANALYZER,
    "classification": NodeType.ANALYZER,
    "simulation":     NodeType.ANALYZER,
    "ranking":        NodeType.ANALYZER,
    "construction":   NodeType.TRANSFORMER,
    "transformation": NodeType.TRANSFORMER,
    "synthesis":      NodeType.SYNTHESIZER,
    "validation":     NodeType.VALIDATOR,
}

_ROLE_LABELS = ["primary", "fallback", "ensemble", "ensemble-2", "ensemble-3"]


def _agent_name(agent: Any) -> str:
    if isinstance(agent, dict):
        return agent.get("agent_name", "unknown")
    return getattr(agent, "agent_name", "unknown")


class TopologyBuilder:
    """Build a DAG SwarmPlan from (task, candidates) selections."""

    def build(
        self,
        selections: List[Tuple[SubTask, List[AgentCandidate]]],
        strategy: ExecutionStrategy = ExecutionStrategy.HYBRID,
    ) -> SwarmPlan:
        """
        Construct the swarm execution graph.

        Returns a SwarmPlan with nodes, edges, and topological batches.
        """
        if not selections:
            return self._empty_plan(strategy)

        nodes: List[SwarmNode] = []
        node_counter = 1

        # Group nodes by depth for edge construction
        depth_to_node_ids: Dict[int, List[str]] = defaultdict(list)

        for task, candidates in selections:
            depth = _DEPTH.get(task.action_type, 2)
            node_type = _NODE_TYPE.get(task.action_type, NodeType.GENERALIST)

            for i, cand in enumerate(candidates):
                node_id = f"A{node_counter}"
                node_counter += 1
                role = _ROLE_LABELS[i] if i < len(_ROLE_LABELS) else f"ensemble-{i}"

                node = SwarmNode(
                    node_id=node_id,
                    agent_name=_agent_name(cand.agent),
                    agent=cand.agent,
                    node_type=node_type,
                    task_id=task.task_id,
                    role=role,
                )
                nodes.append(node)
                depth_to_node_ids[depth].append(node_id)

        edges = self._build_edges(depth_to_node_ids)
        exec_order = self._topological_batches(nodes, edges)

        return SwarmPlan(
            nodes=nodes,
            edges=edges,
            execution_order=exec_order,
            strategy=strategy,
        )

    def _build_edges(
        self, depth_map: Dict[int, List[str]]
    ) -> List[SwarmEdge]:
        """Connect each depth level's nodes to the next depth's nodes."""
        edges: List[SwarmEdge] = []
        sorted_depths = sorted(depth_map.keys())

        for i in range(len(sorted_depths) - 1):
            current_depth = sorted_depths[i]
            next_depth = sorted_depths[i + 1]
            for src in depth_map[current_depth]:
                for dst in depth_map[next_depth]:
                    edges.append(SwarmEdge(from_node=src, to_node=dst))

        return edges

    def _topological_batches(
        self, nodes: List[SwarmNode], edges: List[SwarmEdge]
    ) -> List[List[str]]:
        """
        Compute topological sort grouped into parallel batches.
        Each batch = set of nodes with no unresolved dependencies.
        """
        in_degree: Dict[str, int] = {n.node_id: 0 for n in nodes}
        successors: Dict[str, List[str]] = defaultdict(list)

        for edge in edges:
            in_degree[edge.to_node] = in_degree.get(edge.to_node, 0) + 1
            successors[edge.from_node].append(edge.to_node)

        queue: deque[str] = deque(
            nid for nid, deg in in_degree.items() if deg == 0
        )
        batches: List[List[str]] = []

        while queue:
            batch = list(queue)
            batches.append(batch)
            queue.clear()
            next_candidates: Set[str] = set()
            for node_id in batch:
                for succ in successors[node_id]:
                    in_degree[succ] -= 1
                    if in_degree[succ] == 0:
                        next_candidates.add(succ)
            queue.extend(sorted(next_candidates))

        return batches

    def detect_cycles(self, plan: SwarmPlan) -> bool:
        """Return True if the plan contains a cycle (invalid DAG)."""
        all_batched = {nid for batch in plan.execution_order for nid in batch}
        all_nodes = {n.node_id for n in plan.nodes}
        return len(all_batched) != len(all_nodes)

    def _empty_plan(self, strategy: ExecutionStrategy) -> SwarmPlan:
        return SwarmPlan(nodes=[], edges=[], execution_order=[], strategy=strategy)

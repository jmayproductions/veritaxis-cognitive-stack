"""
Execution Engine — runs the swarm DAG.

Modes:
  sequential — one node at a time in topological order
  parallel   — all nodes in the same batch run concurrently (simulated)
  hybrid     — parallel within depth levels, sequential across levels

The default executor is a structured dry-run that produces annotated outputs
based on agent rules and injected context.  For real LLM execution, pass a
custom executor callable: executor(node, input_data) → Dict[str, Any].
"""
from __future__ import annotations

import time
from collections import defaultdict
from typing import Any, Callable, Dict, List, Optional

from ..models import ExecutionStrategy, SwarmNode, SwarmPlan

_DEFAULT_TIMEOUT_MS = 5_000


def _agent_name(agent: Any) -> str:
    if isinstance(agent, dict):
        return agent.get("agent_name", "unknown")
    return getattr(agent, "agent_name", "unknown")


def _agent_rules(agent: Any) -> List[str]:
    if isinstance(agent, dict):
        return agent.get("rules", [])
    return getattr(agent, "rules", [])


def _agent_confidence(agent: Any) -> float:
    if isinstance(agent, dict):
        return float(agent.get("confidence", 0.75))
    return float(getattr(agent, "confidence", 0.75))


class ExecutionEngine:
    """Execute a SwarmPlan and return per-node outputs + trace."""

    def __init__(
        self,
        executor: Optional[Callable[[SwarmNode, Dict[str, Any]], Dict[str, Any]]] = None,
        timeout_ms: int = _DEFAULT_TIMEOUT_MS,
    ) -> None:
        self._executor = executor or self._dry_run_executor
        self._timeout_ms = timeout_ms

    def run(
        self,
        plan: SwarmPlan,
        initial_input: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Execute the plan and return an execution trace (one entry per node).

        Args:
            plan:          SwarmPlan from TopologyBuilder + ContextInjector
            initial_input: Data to pass to the first batch of nodes

        Returns:
            List of execution trace entries with node_id, output, latency, status.
        """
        if not plan.nodes:
            return []

        trace: List[Dict[str, Any]] = []
        node_outputs: Dict[str, Dict[str, Any]] = {}
        successor_map = self._build_successor_map(plan)
        predecessor_map = self._build_predecessor_map(plan)

        for batch in plan.execution_order:
            batch_results = self._run_batch(
                batch,
                plan.node_index,
                node_outputs,
                predecessor_map,
                initial_input or {},
                plan.strategy,
            )
            for entry in batch_results:
                trace.append(entry)
                node_id = entry["node_id"]
                if entry["status"] == "done":
                    node_outputs[node_id] = entry["output"]

        return trace

    def _run_batch(
        self,
        batch: List[str],
        node_index: Dict[str, SwarmNode],
        node_outputs: Dict[str, Dict[str, Any]],
        predecessor_map: Dict[str, List[str]],
        initial_input: Dict[str, Any],
        strategy: ExecutionStrategy,
    ) -> List[Dict[str, Any]]:
        results = []
        for node_id in batch:
            node = node_index.get(node_id)
            if node is None:
                continue
            # Collect input: merge upstream outputs
            preds = predecessor_map.get(node_id, [])
            input_data: Dict[str, Any] = {**initial_input}
            for pred_id in preds:
                upstream = node_outputs.get(pred_id, {})
                input_data.update(upstream)

            entry = self._execute_node(node, input_data)
            results.append(entry)
        return results

    def _execute_node(
        self, node: SwarmNode, input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        node.execution_status = "running"
        t0 = time.perf_counter()

        try:
            output = self._executor(node, input_data)
            latency_ms = (time.perf_counter() - t0) * 1000
            node.execution_output = output
            node.execution_status = "done"
            node.latency_ms = round(latency_ms, 2)
            return {
                "node_id": node.node_id,
                "agent_name": node.agent_name,
                "node_type": node.node_type.value,
                "role": node.role,
                "status": "done",
                "latency_ms": round(latency_ms, 2),
                "output": output,
            }
        except Exception as exc:
            latency_ms = (time.perf_counter() - t0) * 1000
            node.execution_status = "failed"
            node.latency_ms = round(latency_ms, 2)
            return {
                "node_id": node.node_id,
                "agent_name": node.agent_name,
                "node_type": node.node_type.value,
                "role": node.role,
                "status": "failed",
                "latency_ms": round(latency_ms, 2),
                "output": {},
                "error": str(exc),
            }

    def _dry_run_executor(
        self, node: SwarmNode, input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Default executor: structured annotation without LLM.

        Produces output that describes what the agent would do, based on
        its rules and injected context.  Swap this for a real LLM caller
        in production.
        """
        ctx = node.injected_context
        rules = _agent_rules(node.agent)
        confidence = _agent_confidence(node.agent)
        query_kws = ctx.get("query_keywords", [])

        applied_rules = []
        for rule in rules[:5]:
            relevant = any(kw in rule.lower() for kw in query_kws) if query_kws else True
            if relevant:
                applied_rules.append(rule)

        return {
            "agent": node.agent_name,
            "node_type": node.node_type.value,
            "applied_rules": applied_rules or rules[:3],
            "query_context": ctx.get("original_query", "")[:120],
            "confidence": confidence,
            "upstream_inputs_received": list(input_data.keys()),
            "output_summary": (
                f"{node.agent_name} ({node.role}) processed "
                f"{len(str(input_data))} chars of upstream data. "
                f"Applied {len(applied_rules)} rules. "
                f"Confidence: {confidence:.2f}."
            ),
            "structured_output": {
                "status": "processed",
                "agent": node.agent_name,
                "rules_fired": applied_rules or rules[:3],
                "confidence": confidence,
            },
        }

    def _build_successor_map(
        self, plan: SwarmPlan
    ) -> Dict[str, List[str]]:
        m: Dict[str, List[str]] = defaultdict(list)
        for edge in plan.edges:
            m[edge.from_node].append(edge.to_node)
        return dict(m)

    def _build_predecessor_map(
        self, plan: SwarmPlan
    ) -> Dict[str, List[str]]:
        m: Dict[str, List[str]] = defaultdict(list)
        for edge in plan.edges:
            m[edge.to_node].append(edge.from_node)
        return dict(m)

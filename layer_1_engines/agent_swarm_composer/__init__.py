"""
Agent Swarm Composer (ASC v1.0)

Domain: Dynamic Agent Orchestration

Selects, adapts, and assembles mined agents into optimized execution swarms
based on query intent, nuance, and available agent capabilities.

Usage:
    from layer_1_engines.agent_swarm_composer import AgentSwarmComposer
    from layer_1_engines.agent_mining_engine import AgentMiningEngine

    ame = AgentMiningEngine()
    result = ame.run("document.md")

    asc = AgentSwarmComposer()
    swarm = asc.compose(
        query="Extract all pricing strategies and build a SaaS pricing engine",
        agent_pool=result.agents,
        mode="balanced",
    )
    print(swarm.final_output)
"""
from __future__ import annotations

import logging
import time
from typing import Any, Callable, Dict, List, Optional

from .models import (
    ExecutionMode,
    ExecutionStrategy,
    SwarmPlan,
    SwarmResult,
)
from .core import (
    AgentSelector,
    CapabilityMapper,
    ContextInjector,
    ExecutionEngine,
    IntentDecomposer,
    OutputSynthesizer,
    SemanticMatcher,
    SwarmMemory,
    TopologyBuilder,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)

# Re-export models for convenience
from .models import SubTask, SwarmNode, SwarmEdge  # noqa: E402


class AgentSwarmComposer:
    """
    7-stage Agent Orchestration pipeline.

    Stages:
        1. Intent Decomposition  — break query into atomic sub-tasks
        2. Capability Mapping    — score agents per task
        3. Agent Selection       — pick optimal agents within constraints
        4. Topology Building     — assemble DAG execution plan
        5. Context Injection     — adapt agents to query nuance
        6. Execution Engine      — run swarm (dry-run or real LLM)
        7. Output Synthesis      — merge outputs into final result
    """

    def __init__(
        self,
        max_agents: int = 8,
        synthesis_strategy: str = "hierarchical",
        memory_path: Optional[str] = None,
        executor: Optional[Callable] = None,
        semantic_model: str = "all-MiniLM-L6-v2",
    ) -> None:
        self._max_agents = max_agents
        self._synthesis_strategy = synthesis_strategy
        self._executor = executor

        self.matcher = SemanticMatcher(model_name=semantic_model)
        self.decomposer = IntentDecomposer()
        self.mapper = CapabilityMapper(matcher=self.matcher)
        self.selector = AgentSelector()
        self.topology = TopologyBuilder()
        self.injector = ContextInjector()
        self.engine = ExecutionEngine(executor=executor)
        self.synthesizer = OutputSynthesizer()
        self.memory = SwarmMemory(persist_path=memory_path)

    def compose(
        self,
        query: str,
        agent_pool: List[Any],
        mode: str = "balanced",
        context: Optional[Dict[str, Any]] = None,
        max_agents: Optional[int] = None,
    ) -> SwarmResult:
        """
        Run the full ASC pipeline for a query.

        Args:
            query:      Natural language request
            agent_pool: List of AgentSpec objects (from AME) or compatible dicts
            mode:       "fast" | "balanced" | "deep"
            context:    Optional metadata (domain, constraints, output_format)
            max_agents: Override instance max_agents

        Returns:
            SwarmResult with swarm plan, trace, and final output
        """
        t0 = time.perf_counter()
        exec_mode = ExecutionMode(mode) if mode in ExecutionMode._value2member_map_ else ExecutionMode.BALANCED
        limit = max_agents or self._max_agents

        logger.info(
            "ASC: composing swarm query='%s...' mode=%s backend=%s",
            query[:60], mode, self.mapper.backend,
        )

        # Guard: empty agent pool → dead swarm fallback
        if not agent_pool:
            return self._dead_swarm_result(query, t0)

        # Stage 1: Intent Decomposition
        tasks = self.decomposer.decompose(query)
        logger.debug("ASC S1: %d sub-tasks detected", len(tasks))

        # Stage 2: Capability Mapping
        ranked = self.mapper.map(tasks, agent_pool)

        # Stage 3: Agent Selection
        selections = self.selector.select(tasks, ranked, mode=exec_mode, max_agents=limit)
        selections = self.selector.apply_constraints(selections, limit)

        # Determine execution strategy from mode
        strategy_map = {
            ExecutionMode.FAST: ExecutionStrategy.SEQUENTIAL,
            ExecutionMode.BALANCED: ExecutionStrategy.HYBRID,
            ExecutionMode.DEEP: ExecutionStrategy.PARALLEL,
        }
        strategy = strategy_map.get(exec_mode, ExecutionStrategy.HYBRID)

        # Stage 4: Topology Building
        plan = self.topology.build(selections, strategy=strategy)
        if self.topology.detect_cycles(plan):
            logger.warning("ASC S4: cycle detected — rebuilding with sequential strategy")
            plan = self.topology.build(selections, strategy=ExecutionStrategy.SEQUENTIAL)

        # Stage 5: Context Injection
        plan = self.injector.inject(plan, query, context=context, memory=self.memory.to_dict())

        # Stage 6: Execution
        initial_input = {"query": query, **(context or {})}
        trace = self.engine.run(plan, initial_input=initial_input)

        # Stage 7: Output Synthesis
        final_output = self.synthesizer.synthesize(trace, strategy=self._synthesis_strategy)

        # Record to memory
        success = final_output.get("status") == "synthesized"
        self.memory.record_swarm(query, trace, success)

        duration_ms = int((time.perf_counter() - t0) * 1000)

        selected_names = [n.agent_name for n in plan.nodes]
        routing_map = self._build_routing_map(plan)

        stats = {
            "duration_ms": duration_ms,
            "sub_tasks": len(tasks),
            "agents_selected": len(selected_names),
            "nodes": len(plan.nodes),
            "edges": len(plan.edges),
            "execution_batches": len(plan.execution_order),
            "mode": mode,
            "strategy": strategy.value,
        }

        logger.info(
            "ASC: complete in %dms — %d agents, %d nodes, %d trace entries",
            duration_ms, len(selected_names), len(plan.nodes), len(trace),
        )

        return SwarmResult(
            query=query,
            swarm_plan=plan,
            selected_agents=selected_names,
            routing_map=routing_map,
            final_output=final_output,
            execution_trace=trace,
            stats=stats,
        )

    def compose_from_doc(
        self,
        query: str,
        document_path: str,
        mode: str = "balanced",
        context: Optional[Dict[str, Any]] = None,
        ame_threshold: float = 0.65,
    ) -> SwarmResult:
        """
        Mine agents from a document, then compose a swarm — all in one call.

        Requires layer_1_engines.agent_mining_engine to be installed.
        """
        from layer_1_engines.agent_mining_engine import AgentMiningEngine
        ame = AgentMiningEngine(confidence_threshold=ame_threshold)
        mine_result = ame.run(document_path)
        logger.info(
            "ASC.compose_from_doc: mined %d agents from %s",
            len(mine_result.agents), document_path,
        )
        return self.compose(query, mine_result.agents, mode=mode, context=context)

    def _dead_swarm_result(self, query: str, t0: float) -> SwarmResult:
        """Fallback when no agents are available."""
        logger.warning("ASC: dead swarm — no agents in pool, returning fallback")
        from .models import ExecutionStrategy, SwarmPlan
        empty_plan = SwarmPlan(
            nodes=[], edges=[], execution_order=[], strategy=ExecutionStrategy.SEQUENTIAL
        )
        return SwarmResult(
            query=query,
            swarm_plan=empty_plan,
            selected_agents=[],
            routing_map={},
            final_output={
                "status": "dead_swarm",
                "reason": "No agents available in pool",
                "fallback": "Use AgentMiningEngine to generate agents first",
            },
            execution_trace=[],
            stats={"duration_ms": int((time.perf_counter() - t0) * 1000), "agents_selected": 0},
        )

    def _build_routing_map(self, plan: SwarmPlan) -> Dict[str, List[str]]:
        """Build node_id → downstream node_ids map."""
        routing: Dict[str, List[str]] = {n.node_id: [] for n in plan.nodes}
        for edge in plan.edges:
            routing[edge.from_node].append(edge.to_node)
        return routing

    def render_plan(self, result: SwarmResult) -> str:
        """Render the swarm plan as a human-readable DAG string."""
        plan = result.swarm_plan
        lines = [f"SWARM PLAN — '{result.query[:60]}'", ""]

        lines.append("NODES:")
        for node in plan.nodes:
            lines.append(
                f"  [{node.node_id}] {node.agent_name} "
                f"({node.node_type.value} / {node.role})"
            )

        lines.append("\nEDGES:")
        for edge in plan.edges:
            lines.append(f"  {edge.from_node} → {edge.to_node}")

        lines.append("\nEXECUTION ORDER (batches):")
        for i, batch in enumerate(plan.execution_order):
            lines.append(f"  Batch {i+1}: {' ∥ '.join(batch)}")

        lines.append(f"\nSTATS: {result.stats}")
        return "\n".join(lines)


__all__ = [
    "AgentSwarmComposer",
    "ExecutionMode",
    "SemanticMatcher",
    "SwarmResult",
    "SwarmPlan",
    "SubTask",
    "SwarmNode",
    "SwarmEdge",
]


def get_asc_agent() -> Dict[str, Any]:
    return {
        "id": "agent_swarm_composer",
        "name": "Agent Swarm Composer",
        "version": __version__,
        "capabilities": [
            "intent_decomposition",
            "capability_mapping",
            "dag_construction",
            "swarm_execution",
            "output_synthesis",
        ],
        "engine": AgentSwarmComposer,
    }

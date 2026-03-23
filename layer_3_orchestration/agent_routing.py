"""
RoutingEngine — Capability matching, dependency resolution, and plan construction.

Usage:
    from layer_3_orchestration.agent_routing import RoutingEngine

    engine = RoutingEngine()
    plan   = engine.route(
        required_capabilities=["reasoning", "contradiction_detection"],
        optional_capabilities=["verification"],
        domain="reasoning",
    )
    for step in plan.steps:
        print(step.step_id, step.agent_id, f"score={step.relevance_score:.2f}")
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from .agent_registry import AgentRegistry, AgentSpec, AgentStatus, LAYER_ORDER

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Output types
# ---------------------------------------------------------------------------

@dataclass
class CapabilityMatch:
    agent_spec:       AgentSpec
    relevance_score:  float          # 0.0 – 1.0
    required_met:     int
    optional_met:     int
    domain_match:     bool


@dataclass
class RoutingStep:
    step_id:              int
    agent_id:             str
    agent_spec:           AgentSpec
    depends_on:           List[int]  # step_ids that must complete first
    parallelizable_with:  List[int]  # step_ids that can run concurrently
    relevance_score:      float


@dataclass
class RoutingPlan:
    steps:                List[RoutingStep]
    total_agents:         int
    parallelizable_steps: int
    estimated_latency_ms: int
    feasible:             bool
    warnings:             List[str] = field(default_factory=list)

    def print_plan(self) -> None:
        """Pretty-print the routing plan to stdout."""
        status = "✓ FEASIBLE" if self.feasible else "✗ INFEASIBLE"
        print(f"\nRouting Plan  [{status}]  {self.total_agents} agents")
        print(f"  Parallel groups: {self.parallelizable_steps} | "
              f"Est. latency: {self.estimated_latency_ms}ms")
        for step in self.steps:
            deps = f"← {step.depends_on}" if step.depends_on else ""
            par  = f"∥ {step.parallelizable_with}" if step.parallelizable_with else ""
            print(
                f"  [{step.step_id:02d}] {step.agent_id:<40s} "
                f"score={step.relevance_score:.2f}  {deps}{par}"
            )
        if self.warnings:
            print("  Warnings:")
            for w in self.warnings:
                print(f"    ⚠  {w}")


# ---------------------------------------------------------------------------
# Capability scorer (v2.0 — 6-component weighted formula)
# ---------------------------------------------------------------------------

class CapabilityMatcher:
    """
    Score agents against a query using a weighted multi-factor formula.

    Score formula:
        score = 0.45 * cap  + 0.30 * domain + 0.15 * layer
              + 0.05 * dep_health + 0.05 * bonus
    where:
        cap        — fraction of required capability tags matched (+ optional bonus)
        domain     — 1.0 if category matches query domain, 0.4 otherwise
        layer      — earlier layers score higher: 1 - (layer_order / 60)
        dep_health — penalised if agent has broken hard dependencies
        bonus      — small boost if agent has many optional caps too
    """

    MIN_SCORE = 0.30   # Agents below this are excluded from results

    def __init__(self, registry: AgentRegistry) -> None:
        self.registry = registry

    def score(
        self,
        spec:      AgentSpec,
        required:  List[str],
        optional:  List[str],
        domain:    str,
    ) -> Optional[CapabilityMatch]:
        """Return a CapabilityMatch or None if the agent is excluded."""

        # Hard exclude: inactive agents
        if spec.status not in (AgentStatus.ACTIVE, AgentStatus.EXPERIMENTAL):
            return None

        tags = set(spec.capability_tags)

        # Required capability match
        req_met = sum(1 for c in required if c in tags)
        if required and req_met == 0:
            return None  # Must match at least one required cap

        opt_met = sum(1 for c in optional if c in tags)

        # 1. Capability component (0.45)
        req_ratio  = req_met / max(len(required), 1)
        opt_ratio  = opt_met / max(len(optional), 1) if optional else 0.0
        cap_score  = req_ratio * 0.8 + opt_ratio * 0.2
        cap_comp   = 0.45 * cap_score

        # 2. Domain component (0.30)
        domain_match  = spec.category == domain or spec.layer_name == domain
        domain_score  = 1.0 if domain_match else 0.4
        domain_comp   = 0.30 * domain_score

        # 3. Layer component (0.15) — earlier = better
        layer_score = max(0.0, 1.0 - (spec.layer_order / 60.0))
        layer_comp  = 0.15 * layer_score

        # 4. Dependency health (0.05)
        broken     = len(spec.broken_deps)
        dep_health = max(0.0, 1.0 - broken * 0.25)
        dep_comp   = 0.05 * dep_health

        # 5. Optional bonus (0.05)
        bonus_comp = 0.05 * opt_ratio

        total = cap_comp + domain_comp + layer_comp + dep_comp + bonus_comp

        if total < self.MIN_SCORE:
            return None

        return CapabilityMatch(
            agent_spec      = spec,
            relevance_score = round(min(total, 1.0), 4),
            required_met    = req_met,
            optional_met    = opt_met,
            domain_match    = domain_match,
        )

    def select(
        self,
        required:   List[str],
        optional:   List[str],
        domain:     str,
        max_agents: int = 12,
    ) -> List[CapabilityMatch]:
        """Return top-N agents sorted by relevance (descending)."""
        matches = []
        for spec in self.registry.agents.values():
            m = self.score(spec, required, optional, domain)
            if m is not None:
                matches.append(m)

        matches.sort(key=lambda m: m.relevance_score, reverse=True)
        return matches[:max_agents]


# ---------------------------------------------------------------------------
# Dependency resolver + DAG builder
# ---------------------------------------------------------------------------

class DependencyResolver:
    """
    Topological sort + parallelisation analysis for a set of agents.
    """

    def __init__(self, registry: AgentRegistry) -> None:
        self.registry = registry

    def resolve(
        self,
        agents: List[AgentSpec],
    ) -> Tuple[List[AgentSpec], List[str]]:
        """
        Return (sorted_agents, warnings).

        Sorted so that any agent's hard dependencies appear before it.
        Agents not in the selection set are ignored for ordering purposes.
        """
        id_set  = {a.id for a in agents}
        id_map  = {a.id: a for a in agents}
        warnings: List[str] = []

        # Build adjacency: agent → [hard_deps that are in selection]
        adj: Dict[str, List[str]] = {}
        for agent in agents:
            in_sel_deps = [d for d in agent.dependencies if d in id_set]
            adj[agent.id] = in_sel_deps

        # Kahn's algorithm (topological sort)
        # Compute in-degree: how many things depend on me
        in_degree: Dict[str, int] = {a.id: 0 for a in agents}
        for agent_id, deps in adj.items():
            for dep in deps:
                in_degree[agent_id] = in_degree.get(agent_id, 0)  # dep must run first

        # Reverse: for each dep we need, we're waiting on it
        in_degree = {a.id: 0 for a in agents}
        for agent_id, deps in adj.items():
            for dep in deps:
                in_degree[agent_id] += 1   # agent_id depends on dep

        # Sort first by layer_order, then Kahn
        # Start with agents that have no in-selection deps
        queue: List[AgentSpec] = sorted(
            [a for a in agents if in_degree[a.id] == 0],
            key=lambda a: (a.layer_order, a.id),
        )
        sorted_agents: List[AgentSpec] = []
        visited: Set[str] = set()

        while queue:
            current = queue.pop(0)
            if current.id in visited:
                continue
            visited.add(current.id)
            sorted_agents.append(current)

            # After processing current, see if any agents are now unblocked
            for candidate in agents:
                if candidate.id in visited:
                    continue
                remaining_deps = [
                    d for d in candidate.dependencies
                    if d in id_set and d not in visited
                ]
                if not remaining_deps:
                    queue.append(candidate)

            queue.sort(key=lambda a: (a.layer_order, a.id))

        # If we didn't sort all, there's a cycle
        unsorted = [a for a in agents if a.id not in visited]
        if unsorted:
            warnings.append(
                f"Possible dependency cycle; {len(unsorted)} agents placed last: "
                + ", ".join(a.id for a in unsorted)
            )
            sorted_agents.extend(unsorted)

        return sorted_agents, warnings

    @staticmethod
    def compute_parallel_groups(
        sorted_agents: List[AgentSpec],
        selected_ids:  Set[str],
    ) -> List[List[str]]:
        """
        Group agents into parallel buckets.

        Two agents can run in parallel if the second has no hard dependency
        on the first (within the selected set).
        Returns a list of groups; agents within a group can run concurrently.
        """
        groups: List[List[str]] = []
        placed: Set[str]        = set()

        for agent in sorted_agents:
            blocking_deps = {
                d for d in agent.dependencies
                if d in selected_ids and d not in placed
            }
            if not blocking_deps and groups:
                # Can join current group (last group)
                groups[-1].append(agent.id)
            else:
                # Needs its own new group
                groups.append([agent.id])

            placed.add(agent.id)

        return groups


# ---------------------------------------------------------------------------
# Routing engine
# ---------------------------------------------------------------------------

class RoutingEngine:
    """
    Main entry point: query → RoutingPlan.

    Example:
        engine = RoutingEngine()
        plan   = engine.route(
            required_capabilities=["reasoning"],
            domain="reasoning",
        )
        plan.print_plan()
    """

    BASE_LATENCY_PER_STEP_MS = 80   # rough estimate per agent
    PARALLEL_FACTOR           = 0.4  # parallel agents take ~40% longer than single

    def __init__(self, repo_root: Optional[Path] = None) -> None:
        self.registry = AgentRegistry(repo_root)
        self.matcher  = CapabilityMatcher(self.registry)
        self.resolver = DependencyResolver(self.registry)

    # ------------------------------------------------------------------

    def route(
        self,
        required_capabilities: List[str],
        optional_capabilities: Optional[List[str]] = None,
        domain:                str  = "reasoning",
        max_agents:            int  = 12,
    ) -> RoutingPlan:
        """
        Build a RoutingPlan for the given capability query.

        Steps (mirrors CapabilityRouter.md spec):
        1. Capability matching — score + rank all agents
        2. Dependency resolution — topological sort
        3. Parallel group identification
        4. DAG step construction
        5. Feasibility check
        """
        optional = optional_capabilities or []
        warnings: List[str] = []

        # 1. Capability matching
        matches = self.matcher.select(required_capabilities, optional, domain, max_agents)

        if not matches:
            return RoutingPlan(
                steps=[], total_agents=0,
                parallelizable_steps=0, estimated_latency_ms=0,
                feasible=False,
                warnings=["No agents match the given capability requirements."],
            )

        # Carry relevance scores forward
        score_map: Dict[str, float] = {
            m.agent_spec.id: m.relevance_score for m in matches
        }
        selected = [m.agent_spec for m in matches]

        # 2. Dependency resolution
        sorted_agents, dep_warnings = self.resolver.resolve(selected)
        warnings.extend(dep_warnings)

        # 3. Parallel groups
        selected_ids = {a.id for a in sorted_agents}
        groups = self.resolver.compute_parallel_groups(sorted_agents, selected_ids)

        # Build step_id lookup: agent_id → step_id
        step_id_map: Dict[str, int] = {}
        for i, agent in enumerate(sorted_agents):
            step_id_map[agent.id] = i

        # Build group membership lookup: step_id → group_id
        group_of: Dict[int, int] = {}
        for g_idx, group in enumerate(groups):
            for agent_id in group:
                group_of[step_id_map[agent_id]] = g_idx

        # 4. DAG step construction
        steps: List[RoutingStep] = []
        for i, agent in enumerate(sorted_agents):
            # Hard deps that are in selection
            dep_step_ids = [
                step_id_map[d]
                for d in agent.dependencies
                if d in step_id_map
            ]

            # Agents in the same parallel group
            my_group = group_of.get(i, -1)
            parallel_with = [
                step_id_map[aid]
                for gid, group in enumerate(groups)
                if gid == my_group
                for aid in group
                if step_id_map[aid] != i
            ]

            steps.append(RoutingStep(
                step_id             = i,
                agent_id            = agent.id,
                agent_spec          = agent,
                depends_on          = dep_step_ids,
                parallelizable_with = parallel_with,
                relevance_score     = score_map.get(agent.id, 0.0),
            ))

        # 5. Feasibility warnings
        broken_in_plan = [
            a for a in sorted_agents if a.broken_deps
        ]
        if broken_in_plan:
            for a in broken_in_plan:
                warnings.append(
                    f"Agent '{a.id}' has unresolved deps: {a.broken_deps}"
                )

        # Count parallelisable steps (those in groups of size > 1)
        parallel_count = sum(
            1 for g in groups if len(g) > 1
        ) if groups else 0

        # Estimate latency: sequential groups × per-agent latency, with parallelism discount
        seq_latency = len(groups) * self.BASE_LATENCY_PER_STEP_MS
        estimated   = int(seq_latency + parallel_count * self.PARALLEL_FACTOR * self.BASE_LATENCY_PER_STEP_MS)

        return RoutingPlan(
            steps                = steps,
            total_agents         = len(steps),
            parallelizable_steps = parallel_count,
            estimated_latency_ms = estimated,
            feasible             = len(warnings) == 0,
            warnings             = warnings,
        )

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    def route_by_agent_ids(self, agent_ids: List[str]) -> RoutingPlan:
        """Build a plan for an explicit list of agent IDs (no capability matching)."""
        selected = [
            self.registry.get_agent(aid)
            for aid in agent_ids
            if self.registry.get_agent(aid) is not None
        ]
        missing = [aid for aid in agent_ids if self.registry.get_agent(aid) is None]
        if not selected:
            return RoutingPlan(steps=[], total_agents=0,
                               parallelizable_steps=0, estimated_latency_ms=0,
                               feasible=False,
                               warnings=[f"Requested agents not found: {agent_ids}"])

        score_map = {a.id: 1.0 for a in selected}
        sorted_agents, dep_warnings = self.resolver.resolve(selected)
        selected_ids = {a.id for a in sorted_agents}
        groups = self.resolver.compute_parallel_groups(sorted_agents, selected_ids)

        step_id_map = {agent.id: i for i, agent in enumerate(sorted_agents)}
        group_of: Dict[int, int] = {}
        for g_idx, group in enumerate(groups):
            for agent_id in group:
                group_of[step_id_map[agent_id]] = g_idx

        steps = []
        for i, agent in enumerate(sorted_agents):
            dep_step_ids = [
                step_id_map[d] for d in agent.dependencies if d in step_id_map
            ]
            my_group = group_of.get(i, -1)
            parallel_with = [
                step_id_map[aid]
                for gid, group in enumerate(groups)
                if gid == my_group
                for aid in group
                if step_id_map[aid] != i
            ]
            steps.append(RoutingStep(
                step_id=i, agent_id=agent.id, agent_spec=agent,
                depends_on=dep_step_ids,
                parallelizable_with=parallel_with,
                relevance_score=1.0,
            ))

        warnings = list(dep_warnings)
        if missing:
            warnings.append(f"Requested agents not found: {missing}")

        return RoutingPlan(
            steps=steps, total_agents=len(steps),
            parallelizable_steps=sum(1 for g in groups if len(g) > 1),
            estimated_latency_ms=len(groups) * self.BASE_LATENCY_PER_STEP_MS,
            feasible=not missing and not dep_warnings,
            warnings=warnings,
        )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.WARNING)

    caps     = sys.argv[1].split(",") if len(sys.argv) > 1 else ["reasoning"]
    opt_caps = sys.argv[2].split(",") if len(sys.argv) > 2 else []
    domain   = sys.argv[3] if len(sys.argv) > 3 else "reasoning"

    engine = RoutingEngine()
    plan   = engine.route(
        required_capabilities=caps,
        optional_capabilities=opt_caps,
        domain=domain,
    )
    plan.print_plan()

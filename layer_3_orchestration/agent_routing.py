from __future__ import annotations
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from .agent_registry import AgentRegistry, AgentSpec, AgentStatus

log = logging.getLogger(__name__)


@dataclass
class CapabilityMatch:
    agent_spec: AgentSpec
    relevance_score: float
    required_met: int
    optional_met: int
    domain_match: bool


@dataclass
class RoutingStep:
    step_id: int
    agent_id: str
    agent_spec: AgentSpec
    depends_on: List[int]
    parallelizable_with: List[int]
    relevance_score: float


@dataclass
class RoutingPlan:
    steps: List[RoutingStep]
    total_agents: int
    parallelizable_steps: int
    estimated_latency_ms: int
    feasible: bool
    warnings: List[str] = field(default_factory=list)

    def print_plan(self):
        tag = "FEASIBLE" if self.feasible else "INFEASIBLE"
        print(f"\nRouting Plan [{tag}] {self.total_agents} agents est={self.estimated_latency_ms}ms")
        for s in self.steps:
            dep = f"<-{s.depends_on}" if s.depends_on else ""
            print(f"  [{s.step_id:02d}] {s.agent_id:<40} score={s.relevance_score:.2f} {dep}")
        for w in self.warnings:
            print(f"  WARN: {w}")


class CapabilityMatcher:
    MIN_SCORE = 0.30

    def __init__(self, registry: AgentRegistry):
        self.registry = registry

    def score(
        self,
        spec: AgentSpec,
        required: List[str],
        optional: List[str],
        domain: str,
    ) -> Optional[CapabilityMatch]:
        if spec.status not in (AgentStatus.ACTIVE, AgentStatus.EXPERIMENTAL):
            return None
        tags = set(spec.capability_tags)
        def _matches(cap: str) -> bool:
            return cap in tags or any(cap in t for t in tags)
        req_met = sum(1 for c in required if _matches(c))
        if required and req_met == 0:
            return None
        opt_met = sum(1 for c in optional if _matches(c))
        req_ratio = req_met / max(len(required), 1)
        opt_ratio = opt_met / max(len(optional), 1) if optional else 0.0
        cap_comp = 0.45 * (req_ratio * 0.8 + opt_ratio * 0.2)
        domain_match = spec.category == domain or spec.layer_name == domain
        domain_comp = 0.30 * (1.0 if domain_match else 0.4)
        layer_comp = 0.15 * max(0.0, 1.0 - spec.layer_order / 60.0)
        dep_comp = 0.05 * max(0.0, 1.0 - len(spec.broken_deps) * 0.25)
        bonus_comp = 0.05 * opt_ratio
        total = cap_comp + domain_comp + layer_comp + dep_comp + bonus_comp
        if total < self.MIN_SCORE:
            return None
        return CapabilityMatch(
            agent_spec=spec,
            relevance_score=round(min(total, 1.0), 4),
            required_met=req_met,
            optional_met=opt_met,
            domain_match=domain_match,
        )

    def select(
        self,
        required: List[str],
        optional: List[str],
        domain: str,
        max_agents: int = 12,
    ) -> List[CapabilityMatch]:
        matches = [
            m
            for s in self.registry.agents.values()
            for m in [self.score(s, required, optional, domain)]
            if m
        ]
        matches.sort(key=lambda m: m.relevance_score, reverse=True)
        return matches[:max_agents]


class DependencyResolver:
    def __init__(self, registry: AgentRegistry):
        self.registry = registry

    def resolve(self, agents: List[AgentSpec]):
        id_set = {a.id for a in agents}
        adj: Dict[str, List[str]] = {
            a.id: [d for d in a.dependencies if d in id_set] for a in agents
        }
        remaining = list(agents)
        result: List[AgentSpec] = []
        visited: Set[str] = set()
        warnings: List[str] = []

        for _ in range(len(agents) + 1):
            if not remaining:
                break
            ready = [a for a in remaining if all(d in visited for d in adj[a.id])]
            if not ready:
                cycle_count = len(remaining)
                warnings.append(
                    f"Possible cycle; {cycle_count} agents placed in layer order"
                )
                remaining.sort(key=lambda a: (a.layer_order, a.id))
                result.extend(remaining)
                break
            ready.sort(key=lambda a: (a.layer_order, a.id))
            for a in ready:
                result.append(a)
                visited.add(a.id)
                remaining.remove(a)

        return result, warnings

    @staticmethod
    def compute_parallel_groups(
        sorted_agents: List[AgentSpec], selected_ids: Set[str]
    ) -> List[List[str]]:
        groups: List[List[str]] = []
        placed: Set[str] = set()
        for agent in sorted_agents:
            blocking = {
                d for d in agent.dependencies if d in selected_ids and d not in placed
            }
            if not blocking and groups:
                groups[-1].append(agent.id)
            else:
                groups.append([agent.id])
            placed.add(agent.id)
        return groups


class RoutingEngine:
    BASE_MS = 80
    PAR_FACTOR = 0.4

    def __init__(self, repo_root=None):
        self.registry = AgentRegistry(repo_root)
        self.matcher = CapabilityMatcher(self.registry)
        self.resolver = DependencyResolver(self.registry)

    def route(
        self,
        required_capabilities: List[str],
        optional_capabilities: Optional[List[str]] = None,
        domain: str = "reasoning",
        max_agents: int = 12,
    ) -> RoutingPlan:
        optional = optional_capabilities or []
        warnings: List[str] = []
        matches = self.matcher.select(required_capabilities, optional, domain, max_agents)
        if not matches:
            return RoutingPlan(
                steps=[],
                total_agents=0,
                parallelizable_steps=0,
                estimated_latency_ms=0,
                feasible=False,
                warnings=["No agents match the given capability requirements."],
            )
        score_map = {m.agent_spec.id: m.relevance_score for m in matches}
        sorted_ag, dep_warn = self.resolver.resolve([m.agent_spec for m in matches])
        warnings.extend(dep_warn)
        sel_ids = {a.id for a in sorted_ag}
        groups = self.resolver.compute_parallel_groups(sorted_ag, sel_ids)
        step_id_map = {a.id: i for i, a in enumerate(sorted_ag)}
        group_of: Dict[int, int] = {
            step_id_map[aid]: g for g, grp in enumerate(groups) for aid in grp
        }
        steps: List[RoutingStep] = []
        for i, agent in enumerate(sorted_ag):
            dep_steps = [step_id_map[d] for d in agent.dependencies if d in step_id_map]
            my_g = group_of.get(i, -1)
            par = [
                step_id_map[aid]
                for g2, grp in enumerate(groups)
                if g2 == my_g
                for aid in grp
                if step_id_map[aid] != i
            ]
            steps.append(
                RoutingStep(
                    step_id=i,
                    agent_id=agent.id,
                    agent_spec=agent,
                    depends_on=dep_steps,
                    parallelizable_with=par,
                    relevance_score=score_map.get(agent.id, 0.0),
                )
            )
        for a in [ag for ag in sorted_ag if ag.broken_deps]:
            broken_list = list(a.broken_deps)
            warnings.append(f"Agent {a.id!r} has unresolved deps: {broken_list}")
        par_count = sum(1 for g in groups if len(g) > 1)
        latency = int(len(groups) * self.BASE_MS + par_count * self.PAR_FACTOR * self.BASE_MS)
        return RoutingPlan(
            steps=steps,
            total_agents=len(steps),
            parallelizable_steps=par_count,
            estimated_latency_ms=latency,
            feasible=len(warnings) == 0,
            warnings=warnings,
        )

    def route_by_agent_ids(self, agent_ids: List[str]) -> RoutingPlan:
        selected = [s for aid in agent_ids for s in [self.registry.get_agent(aid)] if s]
        missing = [aid for aid in agent_ids if not self.registry.get_agent(aid)]
        if not selected:
            return RoutingPlan(
                steps=[],
                total_agents=0,
                parallelizable_steps=0,
                estimated_latency_ms=0,
                feasible=False,
                warnings=[f"Agents not found: {agent_ids}"],
            )
        sorted_ag, dep_warn = self.resolver.resolve(selected)
        sel_ids = {a.id for a in sorted_ag}
        groups = self.resolver.compute_parallel_groups(sorted_ag, sel_ids)
        step_id_map = {a.id: i for i, a in enumerate(sorted_ag)}
        group_of: Dict[int, int] = {
            step_id_map[aid]: g for g, grp in enumerate(groups) for aid in grp
        }
        steps: List[RoutingStep] = []
        for i, agent in enumerate(sorted_ag):
            dep_steps = [step_id_map[d] for d in agent.dependencies if d in step_id_map]
            my_g = group_of.get(i, -1)
            par = [
                step_id_map[aid]
                for g2, grp in enumerate(groups)
                if g2 == my_g
                for aid in grp
                if step_id_map[aid] != i
            ]
            steps.append(
                RoutingStep(
                    step_id=i,
                    agent_id=agent.id,
                    agent_spec=agent,
                    depends_on=dep_steps,
                    parallelizable_with=par,
                    relevance_score=1.0,
                )
            )
        warnings = list(dep_warn)
        if missing:
            warnings.append(f"Requested agents not found: {missing}")
        return RoutingPlan(
            steps=steps,
            total_agents=len(steps),
            parallelizable_steps=sum(1 for g in groups if len(g) > 1),
            estimated_latency_ms=len(groups) * self.BASE_MS,
            feasible=not missing and not dep_warn,
            warnings=warnings,
        )
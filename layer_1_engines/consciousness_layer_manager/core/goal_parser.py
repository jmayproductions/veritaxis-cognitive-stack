"""
Goal Parser — Stage 1.

Decomposes a mission (string, list, or dict) into structured primary goals
and sub-goals with success metrics.

Domain expansion maps recognise common mission keywords and auto-generate
standard sub-goals (e.g. "SaaS" → pricing, onboarding, UX, infrastructure).
"""
from __future__ import annotations

import re
import uuid
from typing import Any, Dict, List, Optional

from ..models import Goal, GoalStatus

# ── Domain-specific sub-goal templates ────────────────────────────────────────

_DOMAIN_SUBGOALS: Dict[str, List[Dict]] = {
    "saas": [
        {"description": "Build pricing model",       "metrics": ["pricing tiers defined", "revenue model validated"]},
        {"description": "Build onboarding flow",     "metrics": ["user can register", "first-run experience complete"]},
        {"description": "Build core UI",             "metrics": ["key screens implemented", "responsive design"]},
        {"description": "Set up infrastructure",     "metrics": ["deployment pipeline live", "monitoring active"]},
        {"description": "Marketing + acquisition",   "metrics": ["landing page live", "first 10 users acquired"]},
    ],
    "app": [
        {"description": "Design frontend",           "metrics": ["wireframes approved", "UI implemented"]},
        {"description": "Build backend API",         "metrics": ["endpoints documented", "API tests passing"]},
        {"description": "Set up database",           "metrics": ["schema designed", "migrations applied"]},
        {"description": "Write tests",               "metrics": ["80% coverage", "CI passing"]},
    ],
    "model": [
        {"description": "Collect and prepare data",  "metrics": ["dataset assembled", "data cleaned"]},
        {"description": "Train baseline model",      "metrics": ["baseline accuracy established"]},
        {"description": "Evaluate and iterate",      "metrics": ["target metric achieved"]},
        {"description": "Deploy model",              "metrics": ["model API live", "latency within budget"]},
    ],
    "pipeline": [
        {"description": "Define data ingestion",     "metrics": ["ingestion running", "data validated"]},
        {"description": "Build processing stages",   "metrics": ["each stage tested", "error handling"]},
        {"description": "Monitoring and alerting",   "metrics": ["alerts configured", "dashboards live"]},
    ],
    "agent": [
        {"description": "Mine source documents",     "metrics": ["agents extracted", "index built"]},
        {"description": "Compose agent swarm",       "metrics": ["swarm executes correctly"]},
        {"description": "Evolve and optimise",       "metrics": ["performance baseline exceeded"]},
    ],
    "analysis": [
        {"description": "Collect source data",       "metrics": ["data gathered", "sources verified"]},
        {"description": "Perform analysis",          "metrics": ["findings documented"]},
        {"description": "Produce report",            "metrics": ["report reviewed and accepted"]},
    ],
}

_METRIC_TEMPLATES = {
    "build":    ["{desc} implemented", "{desc} tested"],
    "research": ["{desc} documented", "{desc} validated"],
    "optimize": ["{desc} performance improved", "{desc} benchmarked"],
    "test":     ["{desc} test coverage ≥ 80%", "zero critical failures"],
    "deploy":   ["{desc} deployed to production", "uptime ≥ 99.5%"],
}


def _new_id() -> str:
    return str(uuid.uuid4())[:8]


def _infer_metrics(description: str, verb: str = "build") -> List[str]:
    tmpl = _METRIC_TEMPLATES.get(verb, ["{desc} complete"])
    return [t.format(desc=description[:40]) for t in tmpl]


def _detect_domain(text: str) -> Optional[str]:
    t = text.lower()
    for domain in _DOMAIN_SUBGOALS:
        if domain in t:
            return domain
    return None


class GoalParser:
    """Decompose a mission into primary goals and sub-goals."""

    def parse(
        self,
        mission_objectives: Any,
        context: Dict[str, Any] = None,
    ) -> List[Goal]:
        """
        Args:
            mission_objectives:
                str  → single mission statement
                list → each element is a goal string
                dict → {mission: str, goals: list[str]}

        Returns:
            List[Goal] — primary goals first, then sub-goals
        """
        ctx = context or {}
        if isinstance(mission_objectives, str):
            return self._parse_string(mission_objectives, ctx)
        if isinstance(mission_objectives, list):
            return self._parse_list(mission_objectives, ctx)
        if isinstance(mission_objectives, dict):
            return self._parse_dict(mission_objectives, ctx)
        # Fallback
        return self._parse_string(str(mission_objectives), ctx)

    # ── Parsers ───────────────────────────────────────────────────────────────

    def _parse_string(self, mission: str, ctx: Dict) -> List[Goal]:
        primary_id = _new_id()
        metrics    = _infer_metrics(mission, "build")
        primary    = Goal(
            goal_id=primary_id,
            description=mission,
            success_metrics=metrics,
            parent_id=None,
            priority=1.0,
        )
        goals = [primary]

        # Expand with domain sub-goals if a domain is detected
        domain = _detect_domain(mission)
        if domain and _DOMAIN_SUBGOALS.get(domain):
            for i, sg_tmpl in enumerate(_DOMAIN_SUBGOALS[domain]):
                goals.append(Goal(
                    goal_id=_new_id(),
                    description=sg_tmpl["description"],
                    success_metrics=sg_tmpl["metrics"],
                    parent_id=primary_id,
                    priority=round(1.0 - i * 0.05, 2),
                ))
        return goals

    def _parse_list(self, items: list, ctx: Dict) -> List[Goal]:
        goals = []
        for i, item in enumerate(items):
            if isinstance(item, str):
                g = Goal(
                    goal_id=_new_id(),
                    description=item,
                    success_metrics=_infer_metrics(item),
                    parent_id=None,
                    priority=round(1.0 - i * 0.05, 2),
                )
            elif isinstance(item, dict):
                g = Goal(
                    goal_id=item.get("goal_id", _new_id()),
                    description=item.get("description", str(item)),
                    success_metrics=item.get("metrics", item.get("success_metrics",
                                              _infer_metrics(str(item)))),
                    parent_id=item.get("parent_id"),
                    priority=float(item.get("priority", round(1.0 - i * 0.05, 2))),
                )
            else:
                continue
            goals.append(g)
        return goals

    def _parse_dict(self, d: dict, ctx: Dict) -> List[Goal]:
        mission = d.get("mission", d.get("description", ""))
        goals   = []
        if mission:
            goals.extend(self._parse_string(mission, ctx))
        raw_goals = d.get("goals", [])
        if raw_goals:
            # Replace sub-goals with explicit ones if provided
            parent_id = goals[0].goal_id if goals else None
            for i, rg in enumerate(raw_goals):
                desc = rg if isinstance(rg, str) else rg.get("description", str(rg))
                goals.append(Goal(
                    goal_id=_new_id(),
                    description=desc,
                    success_metrics=_infer_metrics(desc),
                    parent_id=parent_id,
                    priority=round(1.0 - i * 0.05, 2),
                ))
        return goals

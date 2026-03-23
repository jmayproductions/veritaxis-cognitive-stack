"""
Context Injector — adapts swarm nodes to the specific query context.

Injects: query keywords, domain, constraints, and optional memory
into each node's injected_context so the execution engine can use them.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from ..models import SwarmNode, SwarmPlan


class ContextInjector:
    """Inject query context into each SwarmNode before execution."""

    def inject(
        self,
        plan: SwarmPlan,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        memory: Optional[Dict[str, Any]] = None,
    ) -> SwarmPlan:
        """
        Mutate each node in the plan by adding injected_context.

        Args:
            plan:    SwarmPlan from TopologyBuilder
            query:   Original user query
            context: Optional extra metadata (domain, constraints, format)
            memory:  Optional past swarm memory / agent performance data

        Returns:
            The same SwarmPlan with nodes updated in place.
        """
        shared = self._build_shared_context(query, context, memory)

        for node in plan.nodes:
            node.injected_context = {
                **shared,
                "node_role": node.role,
                "node_type": node.node_type.value,
                "task_id": node.task_id,
                "agent_rules": self._get_rules(node.agent)[:5],
                "system_prompt": self._build_prompt(node, shared),
            }

        return plan

    def _build_shared_context(
        self,
        query: str,
        context: Optional[Dict[str, Any]],
        memory: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        keywords = re.findall(r"\b[a-zA-Z]{3,}\b", query)
        stop = {"and", "the", "from", "with", "into", "that", "this", "for"}
        keywords = list(dict.fromkeys(
            w.lower() for w in keywords if w.lower() not in stop
        ))[:12]

        ctx: Dict[str, Any] = {
            "original_query": query,
            "query_keywords": keywords,
            "domain": (context or {}).get("domain", "general"),
            "constraints": (context or {}).get("constraints", []),
            "output_format": (context or {}).get("output_format", "structured"),
            "tone": (context or {}).get("tone", "analytical"),
        }

        if memory:
            ctx["memory"] = {
                "past_swarm_count": memory.get("swarm_count", 0),
                "top_agents": memory.get("top_agents", [])[:3],
            }

        return ctx

    def _build_prompt(
        self, node: SwarmNode, ctx: Dict[str, Any]
    ) -> str:
        rules = self._get_rules(node.agent)
        rules_text = "\n".join(f"  - {r}" for r in rules[:5])
        kws = ", ".join(ctx.get("query_keywords", [])[:6])
        return (
            f"You are the {node.agent_name} ({node.node_type.value}).\n"
            f"Query context: {ctx['original_query'][:200]}\n"
            f"Keywords: {kws}\n"
            f"Your rules:\n{rules_text}\n"
            f"Domain: {ctx['domain']} | Format: {ctx['output_format']}"
        )

    def _get_rules(self, agent: Any) -> List[str]:
        if isinstance(agent, dict):
            return agent.get("rules", [])
        return getattr(agent, "rules", [])

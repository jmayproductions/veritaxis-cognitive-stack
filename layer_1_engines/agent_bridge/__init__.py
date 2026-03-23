"""
AgentBridge v1.0 — Unified Agent Discovery Layer

Merges the Veritaxis stack (204 agents from layer_3_agents/) with
CodeSkull/Parmenion (211 agents from agent_configs.json) into a single
queryable registry of 415 agents.

Usage::

    from layer_1_engines.agent_bridge import AgentBridge

    bridge = AgentBridge()
    bridge.load()

    # Route by capability keyword
    agents = bridge.route("fastapi")
    agents = bridge.route("machine_learning", source="codeskull", limit=5)

    # Find a specific agent
    agent = bridge.get("veritaxis:critical_reasoning_agent")

    # List all agents with a capability tag
    debuggers = bridge.find_by_cap("debugging")

    # Get agents by source
    ours   = bridge.list_by_source("veritaxis")
    theirs = bridge.list_by_source("codeskull")

    # Stats
    print(bridge.report())
"""
from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any, Dict, List, Optional

from .models import AgentSource, BridgeStats, RoutingResult, UnifiedAgent
from .core   import load_codeskull_agents, load_veritaxis_agents

__version__ = "1.0.0"
logger = logging.getLogger(__name__)


class AgentBridge:
    """
    Unified discovery and routing across both agent ecosystems.

    Index structure:
      _agents         : agent_id → UnifiedAgent
      _cap_index      : capability_tag → [agent_id]
      _source_index   : AgentSource → [agent_id]
      _category_index : category → [agent_id]
      _name_index     : name.lower() → [agent_id]
    """

    def __init__(
        self,
        veritaxis_root:    Optional[str] = None,
        codeskull_configs: Optional[str] = None,
        auto_load:         bool          = True,
    ) -> None:
        self._veritaxis_root    = veritaxis_root
        self._codeskull_configs = codeskull_configs
        self._agents:          Dict[str, UnifiedAgent]       = {}
        self._cap_index:       Dict[str, List[str]]          = defaultdict(list)
        self._source_index:    Dict[AgentSource, List[str]]  = defaultdict(list)
        self._category_index:  Dict[str, List[str]]          = defaultdict(list)
        self._name_index:      Dict[str, List[str]]          = defaultdict(list)
        self._loaded           = False

        if auto_load:
            self.load()

    # ── Loading ───────────────────────────────────────────────────────────────

    def load(
        self,
        include_veritaxis: bool = True,
        include_codeskull:  bool = True,
    ) -> "AgentBridge":
        """Load and index agents from both registries."""
        all_agents: List[UnifiedAgent] = []

        if include_veritaxis:
            try:
                va = load_veritaxis_agents(self._veritaxis_root)
                all_agents.extend(va)
            except Exception as e:
                logger.error("Veritaxis load failed: %s", e)

        if include_codeskull:
            try:
                ca = load_codeskull_agents(self._codeskull_configs)
                all_agents.extend(ca)
            except Exception as e:
                logger.error("CodeSkull load failed: %s", e)

        for agent in all_agents:
            self._index(agent)

        self._loaded = True
        logger.info(
            "AgentBridge loaded — total=%d  veritaxis=%d  codeskull=%d",
            len(self._agents),
            len(self._source_index.get(AgentSource.VERITAXIS, [])),
            len(self._source_index.get(AgentSource.CODESKULL, [])),
        )
        return self

    def reload(self) -> "AgentBridge":
        """Clear and re-load everything."""
        self._agents.clear()
        self._cap_index.clear()
        self._source_index.clear()
        self._category_index.clear()
        self._name_index.clear()
        self._loaded = False
        return self.load()

    # ── Query API ─────────────────────────────────────────────────────────────

    def route(
        self,
        query:    str,
        source:   Optional[str]  = None,
        category: Optional[str]  = None,
        tier:     Optional[int]  = None,
        limit:    int            = 10,
    ) -> RoutingResult:
        """
        Find agents matching a capability query.

        Args:
            query:    Keyword to match against capability_tags, name, category.
            source:   "veritaxis" | "codeskull" | None (both).
            category: Filter by category.
            tier:     Filter by tier (0=system, 1=specialized, 2=support).
            limit:    Max results.

        Returns:
            RoutingResult with ranked agent list.
        """
        q = query.lower().strip()

        # Build candidate set: capability match (primary) + name/category fallback
        candidate_ids: List[str] = []
        seen = set()

        # Direct capability match (highest confidence)
        for cap, ids in self._cap_index.items():
            if q in cap.lower():
                for aid in ids:
                    if aid not in seen:
                        candidate_ids.append(aid)
                        seen.add(aid)

        # Name / category match (fallback)
        for name_lower, ids in self._name_index.items():
            if q in name_lower:
                for aid in ids:
                    if aid not in seen:
                        candidate_ids.append(aid)
                        seen.add(aid)

        for cat, ids in self._category_index.items():
            if q in cat.lower():
                for aid in ids:
                    if aid not in seen:
                        candidate_ids.append(aid)
                        seen.add(aid)

        # Apply filters
        results: List[UnifiedAgent] = []
        for aid in candidate_ids:
            agent = self._agents.get(aid)
            if not agent:
                continue
            if source and agent.source.value != source:
                continue
            if category and agent.category != category:
                continue
            if tier is not None and agent.tier != tier:
                continue
            results.append(agent)

        # Sort: lower tier first (system before specialized), then alphabetical
        results.sort(key=lambda a: (a.tier, a.name.lower()))
        results = results[:limit]

        source_counts: Dict[str, int] = {}
        for a in results:
            source_counts[a.source.value] = source_counts.get(a.source.value, 0) + 1

        return RoutingResult(
            query       = query,
            agents      = results,
            total_found = len(results),
            sources     = source_counts,
        )

    def get(self, agent_id: str) -> Optional[UnifiedAgent]:
        """Retrieve a specific agent by its full agent_id."""
        return self._agents.get(agent_id)

    def find_by_cap(
        self,
        capability: str,
        source:     Optional[str] = None,
    ) -> List[UnifiedAgent]:
        """Return all agents that have exactly this capability tag."""
        ids = self._cap_index.get(capability.lower(), [])
        agents = [self._agents[i] for i in ids if i in self._agents]
        if source:
            agents = [a for a in agents if a.source.value == source]
        return sorted(agents, key=lambda a: (a.tier, a.name.lower()))

    def list_by_source(self, source: str) -> List[UnifiedAgent]:
        """List all agents from a given source."""
        src = AgentSource(source)
        ids = self._source_index.get(src, [])
        return [self._agents[i] for i in ids if i in self._agents]

    def list_by_category(self, category: str) -> List[UnifiedAgent]:
        """List all agents in a category."""
        ids = self._category_index.get(category.lower(), [])
        return [self._agents[i] for i in ids if i in self._agents]

    def all_capabilities(self) -> List[str]:
        """Return sorted list of all known capability tags."""
        return sorted(self._cap_index.keys())

    def shared_capabilities(self) -> List[str]:
        """Capabilities that appear in BOTH Veritaxis and CodeSkull agents."""
        v_caps: set = set()
        c_caps: set = set()
        for aid, agent in self._agents.items():
            caps_set = set(agent.capability_tags)
            if agent.source == AgentSource.VERITAXIS:
                v_caps |= caps_set
            else:
                c_caps |= caps_set
        return sorted(v_caps & c_caps)

    def stats(self) -> BridgeStats:
        v_count = len(self._source_index.get(AgentSource.VERITAXIS, []))
        c_count = len(self._source_index.get(AgentSource.CODESKULL, []))
        return BridgeStats(
            veritaxis_count      = v_count,
            codeskull_count      = c_count,
            total_count          = len(self._agents),
            total_capabilities   = len(self._cap_index),
            shared_capabilities  = self.shared_capabilities(),
        )

    def report(self) -> str:
        s = self.stats()
        lines = [
            f"AgentBridge v{__version__}",
            f"",
            f"TOTAL AGENTS:  {s.total_count}",
            f"  Veritaxis:   {s.veritaxis_count}  (our stack)",
            f"  CodeSkull:   {s.codeskull_count}  (Parmenion)",
            f"",
            f"CAPABILITIES:  {s.total_capabilities} unique tags",
            f"SHARED:        {len(s.shared_capabilities)} capabilities in both systems",
        ]
        if s.shared_capabilities:
            shared_preview = ", ".join(s.shared_capabilities[:12])
            lines.append(f"               {shared_preview}{'...' if len(s.shared_capabilities) > 12 else ''}")

        # Category breakdown
        cats: Dict[str, int] = {}
        for ids in self._category_index.values():
            pass  # already have the index
        cat_counts: Dict[str, int] = {}
        for cat, ids in self._category_index.items():
            cat_counts[cat] = len(ids)
        top_cats = sorted(cat_counts.items(), key=lambda x: -x[1])[:8]
        if top_cats:
            lines += ["", "TOP CATEGORIES:"]
            for cat, count in top_cats:
                lines.append(f"  {cat:20s}: {count}")

        return "\n".join(lines)

    # ── Internal ──────────────────────────────────────────────────────────────

    def _index(self, agent: UnifiedAgent) -> None:
        """Add agent to all indexes."""
        aid = agent.agent_id
        if aid in self._agents:
            return  # de-duplicate

        self._agents[aid] = agent
        self._source_index[agent.source].append(aid)
        self._category_index[agent.category.lower()].append(aid)
        self._name_index[agent.name.lower()].append(aid)

        for cap in agent.capability_tags:
            self._cap_index[cap.lower()].append(aid)


def get_agent_bridge_agent() -> Dict[str, Any]:
    return {
        "id":      "agent_bridge",
        "name":    "Agent Bridge",
        "version": __version__,
        "capabilities": [
            "unified_agent_discovery",
            "cross_registry_routing",
            "capability_mapping",
            "veritaxis_integration",
            "codeskull_integration",
        ],
        "engine": AgentBridge,
    }


__all__ = ["AgentBridge", "get_agent_bridge_agent"]

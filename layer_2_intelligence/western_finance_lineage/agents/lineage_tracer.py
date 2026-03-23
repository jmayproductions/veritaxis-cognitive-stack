"""
LineageTracerAgent (WFLS-008 / Agent 1)
=========================================
Traces wealth lineage and dynastic chains through the WFLSRegistry,
following successor/predecessor relationships and DynasticChain structures.

Primary task:
  Given a starting entity (or era), walk the lineage forward or backward
  in time, returning the full chain of power transfer with evidence.

Veritaxis integration hook: runs as a sub-agent under any WFLS analysis task,
providing the temporal narrative layer.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import (
    DynasticChain,
    FinancialEntity,
    FinancialEra,
    WFLSRegistry,
)


@dataclass
class LineageTraceResult:
    """Result from a lineage trace operation."""
    start_entity_id: str
    direction: str  # 'forward' | 'backward' | 'full'
    chain: List[FinancialEntity]          # ordered by time
    transitions_taken: List[str]          # transition IDs traversed
    era_sequence: List[FinancialEra]
    span_years: int
    continuity_score: float               # 0–1: how direct is the lineage
    narrative: str                        # human-readable summary

    @property
    def chain_ids(self) -> List[str]:
        return [e.id for e in self.chain]


class LineageTracerAgent:
    """
    Traces historical lineage chains for western financial power.

    Follows successor_ids / predecessor_ids on FinancialEntity objects
    and uses pre-built DynasticChain structures for fast path lookup.

    Usage:
        agent = LineageTracerAgent(registry)
        result = agent.trace("catholic_church_medieval", direction="forward")
    """

    name = "LineageTracerAgent"
    description = (
        "Traces wealth and power lineage across time using dynastic chains "
        "and successor/predecessor entity relationships in the WFLS registry."
    )
    data_sources = [
        "WFLSRegistry.entities",
        "WFLSRegistry.chains",
        "WFLSRegistry.transitions",
    ]

    def __init__(self, registry: WFLSRegistry) -> None:
        self.registry = registry
        # Build quick lookup: entity_id → entity
        self._entity_map: Dict[str, FinancialEntity] = registry.entities

    # ── Public API ─────────────────────────────────────

    def trace(
        self,
        start_entity_id: str,
        direction: str = "forward",
        max_hops: int = 20,
    ) -> LineageTraceResult:
        """
        Trace lineage from a starting entity.

        Args:
            start_entity_id: ID of the entity to start from.
            direction: 'forward' (follow successors), 'backward' (follow predecessors),
                       or 'full' (bidirectional, entity in context of full chain).
            max_hops: Safety limit on traversal depth.

        Returns:
            LineageTraceResult with ordered chain and narrative.
        """
        start = self._resolve_entity(start_entity_id)

        if direction == "forward":
            chain = self._walk(start, use_successors=True, max_hops=max_hops)
        elif direction == "backward":
            chain = self._walk(start, use_successors=False, max_hops=max_hops)
        else:  # 'full' — try to find the chain that contains this entity
            chain = self._full_chain_containing(start_entity_id, max_hops)

        era_seq = [e.era for e in chain]
        transitions_taken = self._find_transitions_along(chain)
        span = self._compute_span(chain)
        continuity = self._continuity(chain)
        narrative = self._build_narrative(chain, direction)

        return LineageTraceResult(
            start_entity_id=start_entity_id,
            direction=direction,
            chain=chain,
            transitions_taken=transitions_taken,
            era_sequence=era_seq,
            span_years=span,
            continuity_score=continuity,
            narrative=narrative,
        )

    def trace_by_era(
        self,
        era: FinancialEra,
        direction: str = "forward",
    ) -> List[LineageTraceResult]:
        """
        Find all entities in a given era and trace their lineage.
        Returns one result per entity in that era.
        """
        era_entities = self.registry.get_by_era(era)
        return [self.trace(e.id, direction) for e in era_entities]

    def find_ancestor(
        self,
        entity_id: str,
        target_era: FinancialEra,
    ) -> Optional[FinancialEntity]:
        """Walk backward until an entity in target_era is found."""
        current = self._resolve_entity(entity_id)
        visited: set = set()
        while current:
            if current.era == target_era:
                return current
            if not current.predecessor_ids or current.id in visited:
                break
            visited.add(current.id)
            current = self._entity_map.get(current.predecessor_ids[0])
        return None

    def summarise_chain(self, chain_id: str) -> str:
        """Return a human-readable summary of a pre-built DynasticChain."""
        chain = self.registry.chains.get(chain_id)
        if not chain:
            return f"Chain '{chain_id}' not found in registry."
        entities = [
            self._entity_map.get(eid)
            for eid in chain.entity_ids
            if self._entity_map.get(eid)
        ]
        steps = " → ".join(e.name for e in entities)
        return (
            f"{chain.name} ({chain.total_span_years} years)\n"
            f"Dominant mechanism: {chain.dominant_mechanism.value}\n"
            f"Power continuity score: {chain.power_continuity_score:.0%}\n"
            f"Chain: {steps}"
        )

    # ── Veritaxis module hook ──────────────────────────

    def to_veritaxis_module(self) -> dict:
        """Emit metadata for Veritaxis module registration."""
        return {
            "agent_id": "wfls_lineage_tracer",
            "name": self.name,
            "description": self.description,
            "capabilities": ["trace_lineage", "find_ancestor", "era_walk"],
            "output_types": ["LineageTraceResult", "DynasticChain"],
            "layer": "layer_2_intelligence.western_finance_lineage",
        }

    # ── Private helpers ────────────────────────────────

    def _resolve_entity(self, entity_id: str) -> FinancialEntity:
        e = self._entity_map.get(entity_id)
        if e is None:
            raise ValueError(f"Entity '{entity_id}' not in registry — load data first.")
        return e

    def _walk(
        self,
        start: FinancialEntity,
        use_successors: bool,
        max_hops: int,
    ) -> List[FinancialEntity]:
        chain: List[FinancialEntity] = [start]
        visited: set = {start.id}
        current = start
        for _ in range(max_hops):
            next_ids = current.successor_ids if use_successors else current.predecessor_ids
            if not next_ids:
                break
            next_entity = self._entity_map.get(next_ids[0])
            if next_entity is None or next_entity.id in visited:
                break
            chain.append(next_entity)
            visited.add(next_entity.id)
            current = next_entity
        return chain

    def _full_chain_containing(self, entity_id: str, max_hops: int) -> List[FinancialEntity]:
        """Find a pre-built chain that contains this entity, or walk both directions."""
        for chain in self.registry.chains.values():
            if entity_id in chain.entity_ids:
                return [
                    self._entity_map[eid]
                    for eid in chain.entity_ids
                    if eid in self._entity_map
                ]
        # Fallback: walk both directions
        start = self._resolve_entity(entity_id)
        backward = self._walk(start, use_successors=False, max_hops=max_hops // 2)[::-1]
        forward = self._walk(start, use_successors=True, max_hops=max_hops // 2)[1:]
        return backward + forward

    def _find_transitions_along(self, chain: List[FinancialEntity]) -> List[str]:
        ids = {e.id for e in chain}
        return [
            t.id
            for t in self.registry.transitions.values()
            if t.from_entity_id in ids and t.to_entity_id in ids
        ]

    @staticmethod
    def _compute_span(chain: List[FinancialEntity]) -> int:
        if not chain:
            return 0
        years = [e.active_period[0] for e in chain] + [
            e.active_period[1] for e in chain if e.active_period[1] != 9999
        ]
        if not years:
            return 0
        return max(years) - min(years)

    @staticmethod
    def _continuity(chain: List[FinancialEntity]) -> float:
        """
        Simple continuity score: fraction of consecutive pairs with
        direct successor/predecessor links.
        """
        if len(chain) <= 1:
            return 1.0
        direct_links = sum(
            1 for i in range(len(chain) - 1)
            if chain[i + 1].id in chain[i].successor_ids
        )
        return round(direct_links / (len(chain) - 1), 3)

    @staticmethod
    def _build_narrative(chain: List[FinancialEntity], direction: str) -> str:
        if not chain:
            return "No lineage found."
        names = [e.name for e in chain]
        eras = [e.era.value for e in chain]
        steps = " → ".join(f"{n} [{era}]" for n, era in zip(names, eras))
        return (
            f"Lineage trace ({direction}): {steps}. "
            f"Total entities: {len(chain)}."
        )

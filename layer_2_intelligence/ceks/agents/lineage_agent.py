"""LineageAgent — traces capital and institutional lineage (CEKS-007)."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..models import CEKSRegistry, CapitalFlowEdge


@dataclass
class LineageReport:
    start_node:       str
    end_node:         Optional[str]
    path:             List[str]
    total_flow_usd_b: float
    eras_spanned:     List[str]
    mechanisms:       List[str]
    continuity_score: float   # 0–100: how unbroken the lineage is
    flags:            List[str]


class LineageAgent:
    """Traces capital flow paths and institutional lineage across eras."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry
        self._graph: Dict[str, List[CapitalFlowEdge]] = {}
        self._build_graph()

    def _build_graph(self) -> None:
        for flow in self._r.capital_flows:
            self._graph.setdefault(flow.source_id, []).append(flow)

    def trace(self, source: str, target: Optional[str] = None) -> LineageReport:
        """BFS from source; stops at target if provided."""
        if source not in self._graph and source not in self._r.capital_flows:
            flows_out = [f for f in self._r.capital_flows if f.source_id == source]
        else:
            flows_out = self._graph.get(source, [])

        if not flows_out:
            return LineageReport(
                start_node=source, end_node=target, path=[source],
                total_flow_usd_b=0.0, eras_spanned=[], mechanisms=[],
                continuity_score=0.0, flags=["NO_OUTFLOW_DATA"],
            )

        visited = {source}
        path = [source]
        total = 0.0
        eras: List[str] = []
        mechs: List[str] = []
        queue = list(flows_out)

        while queue:
            edge = queue.pop(0)
            if edge.target_id in visited:
                continue
            visited.add(edge.target_id)
            path.append(edge.target_id)
            total += edge.magnitude_usd_b
            eras.append(edge.era.value)
            mechs.append(edge.flow_type)
            if target and edge.target_id == target:
                break
            next_flows = self._graph.get(edge.target_id, [])
            queue.extend(next_flows)

        era_count = len(set(eras))
        continuity = min(100.0, era_count * 20.0 + (len(path) - 1) * 10.0)

        flags: List[str] = []
        if era_count >= 3:
            flags.append("MULTI_ERA_LINEAGE")
        if total > 1_000_000:
            flags.append("TRILLION_SCALE_TRANSFER")
        if "debt_repayment" in mechs:
            flags.append("DEBT_LINEAGE")

        return LineageReport(
            start_node=source, end_node=target if target else path[-1],
            path=path, total_flow_usd_b=total,
            eras_spanned=sorted(set(eras)), mechanisms=sorted(set(mechs)),
            continuity_score=round(continuity, 2), flags=flags,
        )

    def top_source_lineages(self, n: int = 5) -> List[Tuple[str, float]]:
        """Rank source nodes by total outflow."""
        totals: Dict[str, float] = {}
        for flow in self._r.capital_flows:
            totals[flow.source_id] = totals.get(flow.source_id, 0.0) + flow.magnitude_usd_b
        return sorted(totals.items(), key=lambda x: x[1], reverse=True)[:n]

    def institutional_successors(self, empire_id: str) -> List[str]:
        """Return entities that have capital flows from regions historically controlled by empire."""
        colonies_of = [
            c.entity_id for c in self._r.colonies.values()
            if empire_id in c.controlling_empire_ids
        ]
        successors: List[str] = []
        for cid in colonies_of:
            for flow in self._r.capital_flows:
                if flow.source_id == cid and flow.target_id != empire_id:
                    successors.append(flow.target_id)
        return list(set(successors))

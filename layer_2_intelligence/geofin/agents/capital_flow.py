"""
GEOFIN Agent 1: Capital Flow Graph Analysis (GEOFIN-008).

Tracks cross-border capital flows and builds directed influence graphs.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import GEOFINRegistry, CapitalFlowEdge, ImperialEra


@dataclass
class FlowNode:
    """A node in the capital flow graph."""
    node_id:  str
    outflows: List[CapitalFlowEdge] = field(default_factory=list)
    inflows:  List[CapitalFlowEdge] = field(default_factory=list)

    @property
    def net_flow_usd_b(self) -> float:
        """Positive = net recipient. Negative = net extractor."""
        return (
            sum(f.magnitude_usd_b for f in self.inflows)
            - sum(f.magnitude_usd_b for f in self.outflows)
        )

    @property
    def total_extracted_usd_b(self) -> float:
        return sum(
            f.magnitude_usd_b for f in self.outflows if f.flow_type == "extraction"
        )

    @property
    def total_debt_received_usd_b(self) -> float:
        return sum(
            f.magnitude_usd_b
            for f in self.inflows
            if f.flow_type in ("debt", "loan_conditional", "development_loan")
        )


@dataclass
class CapitalFlowResult:
    """Result of capital flow graph analysis."""
    graph:          Dict[str, FlowNode]
    top_extractors: List[str]           # Node IDs with highest extraction outflow
    top_targets:    List[str]           # Node IDs with highest extraction + debt burden
    net_flow_map:   Dict[str, float]    # node_id → net flow (B USD)
    era_filter:     Optional[ImperialEra] = None


class CapitalFlowAgent:
    """
    GEOFIN-008 Agent 1: Capital Flow Graph Analysis.

    Builds directed graph of capital flows and identifies extraction patterns.
    """

    def __init__(self, registry: GEOFINRegistry) -> None:
        self.registry = registry

    def build_graph(self, era: Optional[ImperialEra] = None) -> Dict[str, FlowNode]:
        """Build a capital flow graph from registry edges."""
        flows = (
            [f for f in self.registry.capital_flows if f.era == era]
            if era else self.registry.capital_flows
        )
        graph: Dict[str, FlowNode] = {}
        for flow in flows:
            if flow.source_id not in graph:
                graph[flow.source_id] = FlowNode(node_id=flow.source_id)
            if flow.target_id not in graph:
                graph[flow.target_id] = FlowNode(node_id=flow.target_id)
            graph[flow.source_id].outflows.append(flow)
            graph[flow.target_id].inflows.append(flow)
        return graph

    def analyze(self, era: Optional[ImperialEra] = None, top_n: int = 5) -> CapitalFlowResult:
        """Full capital flow analysis."""
        graph = self.build_graph(era)
        net_flow_map = {nid: node.net_flow_usd_b for nid, node in graph.items()}

        top_extractors = sorted(
            graph,
            key=lambda nid: sum(
                f.magnitude_usd_b for f in graph[nid].outflows if f.flow_type == "extraction"
            ),
            reverse=True,
        )[:top_n]

        top_targets = sorted(
            graph,
            key=lambda nid: (
                graph[nid].total_extracted_usd_b + graph[nid].total_debt_received_usd_b
            ),
            reverse=True,
        )[:top_n]

        return CapitalFlowResult(
            graph=graph,
            top_extractors=top_extractors,
            top_targets=top_targets,
            net_flow_map=net_flow_map,
            era_filter=era,
        )

    def total_extraction_from(self, nation_id: str) -> float:
        """Total value extracted from a nation (USD Billions)."""
        return sum(
            f.magnitude_usd_b
            for f in self.registry.get_flows_from(nation_id)
            if f.flow_type == "extraction"
        )

    def debt_imposed_on(self, nation_id: str) -> float:
        """Total conditional debt imposed on a nation (USD Billions)."""
        return sum(
            f.magnitude_usd_b
            for f in self.registry.get_flows_to(nation_id)
            if f.flow_type in ("debt", "loan_conditional", "development_loan")
        )

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "geofin_capital_flow",
            "name": "Capital Flow Graph Analyst",
            "layer": "layer_2_intelligence",
            "module": "geofin",
            "primary_method": "analyze",
            "output_type": "CapitalFlowResult",
        }

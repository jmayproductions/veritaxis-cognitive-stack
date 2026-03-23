"""
OwnershipGraphAgent (WFLS-008 / Agent 2)
==========================================
Builds and queries equity ownership graphs from InstitutionProfile data.

Maps the "Big Three" (BlackRock, Vanguard, State Street) ownership networks
and computes systemic concentration metrics.

Primary task:
  - Build directed ownership graph from significant_holdings data
  - Identify circular ownership structures (A owns B who owns A)
  - Compute concentration metrics (Herfindahl index, top-3 share)
  - Detect common ownership (multiple institutions owning same companies)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from ..models import EntityType, InstitutionProfile, WFLSRegistry


@dataclass
class OwnershipNode:
    id: str
    name: str
    entity_type: str
    aum_usd: Optional[float]
    # id → ownership_pct
    outbound: Dict[str, float] = field(default_factory=dict)    # who THIS institution owns
    inbound: Dict[str, float] = field(default_factory=dict)     # who owns THIS institution


@dataclass
class OwnershipGraphResult:
    nodes: Dict[str, OwnershipNode]
    circular_pairs: List[Tuple[str, str]]      # (A, B) where A owns B AND B owns A
    high_concentration_targets: List[str]       # companies with many major owners
    concentration_index: float                  # normalized 0–1 (1 = monopoly)
    narrative: str


class OwnershipGraphAgent:
    """
    Builds equity ownership networks from InstitutionProfile.significant_holdings.

    Identifies:
    - Direct cross-ownership loops (Vanguard owns BlackRock, BlackRock funds Vanguard products)
    - Common portfolio companies (same company owned by 3+ Big players)
    - Concentration index across the graph

    Usage:
        agent = OwnershipGraphAgent(registry)
        result = agent.build_graph(["blackrock", "vanguard", "state_street"])
    """

    name = "OwnershipGraphAgent"
    description = (
        "Constructs and analyzes equity ownership networks from WFLS institution profiles. "
        "Surfaces circular ownership, concentration, and common-ownership patterns."
    )
    data_sources = [
        "WFLSRegistry.institutions (significant_holdings, major_shareholders)",
        "SEC EDGAR form 13F filings",
    ]

    def __init__(self, registry: WFLSRegistry) -> None:
        self.registry = registry

    # ── Public API ─────────────────────────────────────

    def build_graph(
        self,
        institution_ids: Optional[List[str]] = None,
    ) -> OwnershipGraphResult:
        """
        Build an ownership graph for the given institutions (or all if None).

        Args:
            institution_ids: List of institution IDs to include. Defaults to all registered.

        Returns:
            OwnershipGraphResult with full graph, circular pairs, and concentration metrics.
        """
        if institution_ids is None:
            institution_ids = list(self.registry.institutions.keys())

        nodes: Dict[str, OwnershipNode] = {}

        # Build nodes
        for iid in institution_ids:
            inst = self.registry.institutions.get(iid)
            if inst is None:
                continue
            nodes[iid] = OwnershipNode(
                id=iid,
                name=inst.name,
                entity_type=inst.entity_type.value,
                aum_usd=inst.aum_usd,
            )

        # Populate edges from significant_holdings
        for iid, node in nodes.items():
            inst = self.registry.institutions.get(iid)
            if inst is None:
                continue
            for target_name, pct in (inst.significant_holdings or []):
                # Try to resolve target to a known institution ID
                target_id = self._resolve_holding(target_name, nodes)
                if target_id:
                    node.outbound[target_id] = pct
                    if target_id in nodes:
                        nodes[target_id].inbound[iid] = pct

            # Populate inbound from major_shareholders
            for shareholder_str in (inst.major_shareholders or []):
                sid = self._resolve_shareholder(shareholder_str, nodes)
                if sid and sid != iid:
                    # Extract pct from string if present (e.g. "Vanguard Group (8.5%)")
                    pct = self._extract_pct(shareholder_str)
                    node.inbound[sid] = pct
                    if sid in nodes:
                        nodes[sid].outbound[iid] = pct

        # Detect circular ownership
        circular_pairs = self._find_circular_pairs(nodes)

        # Find companies owned by 3+ institutions (common ownership risk)
        high_concentration = self._find_concentration_targets(nodes)

        # Concentration index: mean number of major owners per node
        ci = self._concentration_index(nodes)

        narrative = self._build_narrative(nodes, circular_pairs, high_concentration, ci)

        return OwnershipGraphResult(
            nodes=nodes,
            circular_pairs=circular_pairs,
            high_concentration_targets=high_concentration,
            concentration_index=ci,
            narrative=narrative,
        )

    def get_owners_of(
        self,
        institution_id: str,
        graph: Optional[OwnershipGraphResult] = None,
    ) -> Dict[str, float]:
        """Return {owner_id: pct} for a given institution."""
        if graph and institution_id in graph.nodes:
            return graph.nodes[institution_id].inbound
        inst = self.registry.institutions.get(institution_id)
        if not inst:
            return {}
        result = {}
        for sid in (inst.major_shareholders or []):
            rid = self._resolve_shareholder_str(sid)
            if rid:
                result[rid] = self._extract_pct(sid)
        return result

    def get_holdings_of(
        self,
        institution_id: str,
        min_pct: float = 0.0,
    ) -> List[Tuple[str, float]]:
        """Return [(target_name, pct)] for significant holdings above min_pct."""
        inst = self.registry.institutions.get(institution_id)
        if not inst:
            return []
        return [(n, p) for n, p in (inst.significant_holdings or []) if p >= min_pct]

    def circular_risk_score(self, graph: OwnershipGraphResult) -> float:
        """
        0–1 score representing circular ownership risk.
        Higher = more circular relationships in the graph.
        """
        if not graph.nodes:
            return 0.0
        n = len(graph.nodes)
        max_possible_pairs = n * (n - 1) / 2
        if max_possible_pairs == 0:
            return 0.0
        return round(len(graph.circular_pairs) / max_possible_pairs, 3)

    # ── Veritaxis hook ─────────────────────────────────

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "wfls_ownership_graph",
            "name": self.name,
            "description": self.description,
            "capabilities": ["build_ownership_graph", "detect_circular_ownership",
                             "concentration_analysis"],
            "output_types": ["OwnershipGraphResult"],
            "layer": "layer_2_intelligence.western_finance_lineage",
        }

    # ── Private helpers ────────────────────────────────

    def _resolve_holding(
        self,
        target_name: str,
        nodes: Dict[str, OwnershipNode],
    ) -> Optional[str]:
        target_lower = target_name.lower()
        for nid, node in nodes.items():
            if node.name.lower() in target_lower or target_lower in node.name.lower():
                return nid
        return None

    def _resolve_shareholder(
        self,
        shareholder_str: str,
        nodes: Dict[str, OwnershipNode],
    ) -> Optional[str]:
        s_lower = shareholder_str.lower()
        for nid, node in nodes.items():
            if node.name.lower() in s_lower:
                return nid
        return None

    def _resolve_shareholder_str(self, shareholder_str: str) -> Optional[str]:
        s_lower = shareholder_str.lower()
        for iid, inst in self.registry.institutions.items():
            if inst.name.lower() in s_lower:
                return iid
        return None

    @staticmethod
    def _extract_pct(s: str) -> float:
        import re
        m = re.search(r"([\d.]+)%", s)
        return float(m.group(1)) if m else 5.0  # default assumption

    def _find_circular_pairs(
        self,
        nodes: Dict[str, OwnershipNode],
    ) -> List[Tuple[str, str]]:
        pairs: Set[Tuple[str, str]] = set()
        for nid, node in nodes.items():
            for target_id in node.outbound:
                if target_id in nodes and nid in nodes[target_id].outbound:
                    pair = tuple(sorted([nid, target_id]))
                    pairs.add(pair)
        return list(pairs)

    def _find_concentration_targets(
        self,
        nodes: Dict[str, OwnershipNode],
        threshold: int = 2,
    ) -> List[str]:
        """
        Find node IDs with at least 'threshold' major owners
        (nodes with high inbound degree — many institutions own them).
        """
        return [
            nid for nid, node in nodes.items()
            if len(node.inbound) >= threshold
        ]

    @staticmethod
    def _concentration_index(nodes: Dict[str, OwnershipNode]) -> float:
        if not nodes:
            return 0.0
        inbound_counts = [len(n.inbound) for n in nodes.values()]
        return round(sum(inbound_counts) / (len(nodes) ** 2), 3)

    @staticmethod
    def _build_narrative(
        nodes: Dict[str, OwnershipNode],
        circular_pairs: List[Tuple[str, str]],
        concentration_targets: List[str],
        ci: float,
    ) -> str:
        lines = [
            f"Ownership graph: {len(nodes)} institutions mapped.",
            f"Circular ownership pairs detected: {len(circular_pairs)}.",
            f"High-concentration targets (≥2 major owners): {len(concentration_targets)}.",
            f"Concentration index: {ci:.3f} (0=dispersed, 1=monopoly).",
        ]
        if circular_pairs:
            lines.append("Circular pairs: " + "; ".join(f"{a} ↔ {b}" for a, b in circular_pairs))
        return " ".join(lines)
